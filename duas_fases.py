"""Preparação e execução do Método das Duas Fases."""

from modelos import Restricao
from simplex import resolver_simplex
from tableau import (
    TOLERANCIA,
    Tableau,
    ajustar_valor_numerico,
    criar_nomes_variaveis,
    pivotear,
)


class PreparacaoDuasFases:
    """Guarda o tableau da Fase I e os dados necessários para a Fase II."""

    def __init__(
        self,
        tableau_fase_um,
        nomes_artificiais,
        coeficientes_objetivo_original,
    ):
        self.tableau_fase_um = tableau_fase_um
        self.nomes_artificiais = list(nomes_artificiais)
        self.coeficientes_objetivo_original = list(
            coeficientes_objetivo_original
        )


class ResultadoFaseUm:
    """Guarda a execução da Fase I e a conclusão de viabilidade."""

    def __init__(self, resultado_simplex, valor_z_artificial, viavel):
        self.resultado_simplex = resultado_simplex
        self.valor_z_artificial = valor_z_artificial
        self.viavel = viavel


def normalizar_restricao(restricao):
    """Transforma um lado direito negativo em positivo."""
    if restricao.termo_independente >= 0:
        return Restricao(
            restricao.coeficientes,
            restricao.operador,
            restricao.termo_independente,
        )

    coeficientes_invertidos = []
    for coeficiente in restricao.coeficientes:
        coeficientes_invertidos.append(-coeficiente)

    if restricao.operador == "<=":
        operador_invertido = ">="
    else:
        operador_invertido = "<="

    return Restricao(
        coeficientes_invertidos,
        operador_invertido,
        -restricao.termo_independente,
    )


def preparar_duas_fases(problema):
    """Cria o tableau inicial da Fase I com excesso e artificiais."""
    restricoes = []
    for restricao in problema.restricoes:
        restricoes.append(normalizar_restricao(restricao))

    nomes_decisao = criar_nomes_variaveis(
        "x", problema.quantidade_variaveis
    )
    nomes_folga = []
    nomes_excesso = []
    nomes_artificiais = []

    for numero, restricao in enumerate(restricoes, start=1):
        if restricao.operador == "<=":
            nomes_folga.append(f"f{numero}")
        elif restricao.operador == ">=":
            nomes_excesso.append(f"e{numero}")
            nomes_artificiais.append(f"a{numero}")
        else:
            raise ValueError(
                f"Restrição {numero}: operador não suportado."
            )

    nomes_colunas_sem_ld = (
        nomes_decisao
        + nomes_folga
        + nomes_excesso
        + nomes_artificiais
    )
    nomes_colunas = nomes_colunas_sem_ld + ["LD"]

    indice_por_nome = {}
    for indice, nome in enumerate(nomes_colunas_sem_ld):
        indice_por_nome[nome] = indice

    linhas = []
    variaveis_basicas = []

    for numero, restricao in enumerate(restricoes, start=1):
        linha = [0.0] * len(nomes_colunas_sem_ld)

        for indice, coeficiente in enumerate(restricao.coeficientes):
            linha[indice] = coeficiente

        if restricao.operador == "<=":
            nome_folga = f"f{numero}"
            linha[indice_por_nome[nome_folga]] = 1.0
            variaveis_basicas.append(nome_folga)
        else:
            nome_excesso = f"e{numero}"
            nome_artificial = f"a{numero}"
            linha[indice_por_nome[nome_excesso]] = -1.0
            linha[indice_por_nome[nome_artificial]] = 1.0
            variaveis_basicas.append(nome_artificial)

        linha.append(restricao.termo_independente)
        linhas.append(linha)

    # Zart é o Z artificial  a maximizar -W.
    # Se W = a1 + a2 + ..., então Zart = -a1 - a2 - ...
    linha_z_artificial = [0.0] * len(nomes_colunas)
    for nome_artificial in nomes_artificiais:
        indice_artificial = indice_por_nome[nome_artificial]
        linha_z_artificial[indice_artificial] = 1.0

    # Zera em Zart as variáveis artificiais que começam na base.
    for indice_linha, nome_basica in enumerate(variaveis_basicas):
        if nome_basica not in nomes_artificiais:
            continue

        linha_basica = linhas[indice_linha]
        for indice_coluna in range(len(linha_z_artificial)):
            novo_valor = (
                linha_z_artificial[indice_coluna]
                - linha_basica[indice_coluna]
            )
            linha_z_artificial[indice_coluna] = (
                ajustar_valor_numerico(novo_valor)
            )

    linhas.append(linha_z_artificial)
    tableau_fase_um = Tableau(
        nomes_colunas,
        linhas,
        variaveis_basicas,
        nome_objetivo="Zart (-W)",
    )

    return PreparacaoDuasFases(
        tableau_fase_um,
        nomes_artificiais,
        problema.coeficientes_objetivo,
    )


def executar_fase_um(preparacao):
    """Executa o Simplex com Zart e verifica a viabilidade do problema."""
    resultado_simplex = resolver_simplex(preparacao.tableau_fase_um)
    valor_z_artificial = resultado_simplex.solucao.valor_objetivo
    viavel = abs(valor_z_artificial) < TOLERANCIA

    return ResultadoFaseUm(
        resultado_simplex,
        valor_z_artificial,
        viavel,
    )


def retirar_artificiais_da_base(tableau, nomes_artificiais):
    """Retira da base artificiais de valor zero ao final da Fase I."""
    tableau_atual = Tableau(
        tableau.nomes_colunas,
        tableau.linhas,
        tableau.variaveis_basicas,
        tableau.nome_objetivo,
    )

    indice_linha = 0
    while indice_linha < len(tableau_atual.variaveis_basicas):
        nome_basica = tableau_atual.variaveis_basicas[indice_linha]
        if nome_basica not in nomes_artificiais:
            indice_linha += 1
            continue

        indice_coluna_pivo = None
        linha = tableau_atual.linhas[indice_linha]

        for indice_coluna, nome_coluna in enumerate(
            tableau_atual.nomes_colunas[:-1]
        ):
            if nome_coluna in nomes_artificiais:
                continue
            if nome_coluna in tableau_atual.variaveis_basicas:
                continue
            if abs(linha[indice_coluna]) > TOLERANCIA:
                indice_coluna_pivo = indice_coluna
                break

        if indice_coluna_pivo is not None:
            tableau_atual = pivotear(
                tableau_atual,
                indice_linha,
                indice_coluna_pivo,
            )
            indice_linha += 1
            continue

        del tableau_atual.linhas[indice_linha]
        del tableau_atual.variaveis_basicas[indice_linha]

    return tableau_atual


def preparar_fase_dois(preparacao, resultado_fase_um):
    """Remove artificiais e restaura a função objetivo original."""
    if not resultado_fase_um.viavel:
        raise ValueError(
            "Não é possível iniciar a Fase II: o problema é inviável."
        )

    tableau_fase_um = resultado_fase_um.resultado_simplex.tableau_otimo
    tableau_sem_artificiais_basicas = retirar_artificiais_da_base(
        tableau_fase_um,
        preparacao.nomes_artificiais,
    )

    indices_mantidos = []
    novos_nomes_colunas = []
    for indice, nome in enumerate(
        tableau_sem_artificiais_basicas.nomes_colunas
    ):
        if nome in preparacao.nomes_artificiais:
            continue
        indices_mantidos.append(indice)
        novos_nomes_colunas.append(nome)

    novas_linhas = []
    for linha in tableau_sem_artificiais_basicas.linhas[:-1]:
        nova_linha = []
        for indice in indices_mantidos:
            nova_linha.append(linha[indice])
        novas_linhas.append(nova_linha)

    linha_objetivo_original = [0.0] * len(novos_nomes_colunas)
    for indice, coeficiente in enumerate(
        preparacao.coeficientes_objetivo_original
    ):
        linha_objetivo_original[indice] = -coeficiente

    for indice_linha, nome_basica in enumerate(
        tableau_sem_artificiais_basicas.variaveis_basicas
    ):
        indice_coluna_basica = novos_nomes_colunas.index(nome_basica)
        fator = linha_objetivo_original[indice_coluna_basica]

        if abs(fator) < TOLERANCIA:
            continue

        linha_basica = novas_linhas[indice_linha]
        for indice_coluna in range(len(linha_objetivo_original)):
            novo_valor = (
                linha_objetivo_original[indice_coluna]
                - fator * linha_basica[indice_coluna]
            )
            linha_objetivo_original[indice_coluna] = (
                ajustar_valor_numerico(novo_valor)
            )

    novas_linhas.append(linha_objetivo_original)
    return Tableau(
        novos_nomes_colunas,
        novas_linhas,
        tableau_sem_artificiais_basicas.variaveis_basicas,
        nome_objetivo="Z",
    )


def executar_fase_dois(preparacao, resultado_fase_um):
    """Prepara e resolve a Fase II com a função objetivo original."""
    tableau_fase_dois = preparar_fase_dois(
        preparacao,
        resultado_fase_um,
    )
    return resolver_simplex(tableau_fase_dois)
