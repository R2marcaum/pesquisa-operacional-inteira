"""Construção e armazenamento dos tableaux do Método Simplex."""


TOLERANCIA = 1e-9


class Tableau:
    """Armazena as colunas, as linhas e a base atual de um tableau."""

    def __init__(
        self,
        nomes_colunas,
        linhas,
        variaveis_basicas,
        nome_objetivo="Z",
    ):
        self.nomes_colunas = list(nomes_colunas)
        self.linhas = []
        for linha in linhas:
            self.linhas.append(list(linha))
        self.variaveis_basicas = list(variaveis_basicas)
        self.nome_objetivo = nome_objetivo


def criar_nomes_variaveis(prefixo, quantidade):
    """Cria nomes sequenciais, como x1, x2, x3 ou f1, f2, f3."""
    nomes = []
    for numero in range(1, quantidade + 1):
        nomes.append(f"{prefixo}{numero}")
    return nomes


def validar_problema_para_tableau_basico(problema):
    """Verifica as condições desta primeira versão do tableau."""
    for numero, restricao in enumerate(problema.restricoes, start=1):
        if restricao.operador != "<=":
            raise ValueError(
                f"Restrição {numero}: o tableau básico aceita apenas '<='."
            )

        if restricao.termo_independente < 0:
            raise ValueError(
                f"Restrição {numero}: o lado direito deve ser não negativo."
            )

        if len(restricao.coeficientes) != problema.quantidade_variaveis:
            raise ValueError(
                f"Restrição {numero}: quantidade incorreta de coeficientes."
            )


def construir_tableau_inicial(problema):
    """Constrói o tableau inicial de um problema formado apenas por '<='."""
    validar_problema_para_tableau_basico(problema)

    quantidade_restricoes = len(problema.restricoes)
    nomes_decisao = criar_nomes_variaveis(
        "x", problema.quantidade_variaveis
    )
    nomes_folga = criar_nomes_variaveis("f", quantidade_restricoes)
    nomes_colunas = nomes_decisao + nomes_folga + ["LD"]

    linhas = []
    variaveis_basicas = []

    for indice, restricao in enumerate(problema.restricoes):
        linha = list(restricao.coeficientes)

        coeficientes_folga = [0.0] * quantidade_restricoes
        coeficientes_folga[indice] = 1.0

        linha.extend(coeficientes_folga)
        linha.append(restricao.termo_independente)
        linhas.append(linha)

        variaveis_basicas.append(nomes_folga[indice])

    linha_objetivo = []
    for coeficiente in problema.coeficientes_objetivo:
        linha_objetivo.append(-coeficiente)

    linha_objetivo.extend([0.0] * quantidade_restricoes)
    linha_objetivo.append(0.0)
    linhas.append(linha_objetivo)

    return Tableau(nomes_colunas, linhas, variaveis_basicas)


def ajustar_valor_numerico(valor):
    """Troca resíduos numéricos muito pequenos por zero."""
    if abs(valor) < TOLERANCIA:
        return 0.0
    return valor


def validar_posicao_pivo(tableau, indice_linha, indice_coluna):
    """Confere se a linha e a coluna podem formar uma posição pivô."""
    quantidade_restricoes = len(tableau.variaveis_basicas)
    quantidade_colunas_sem_ld = len(tableau.nomes_colunas) - 1

    if indice_linha < 0 or indice_linha >= quantidade_restricoes:
        raise IndexError("A linha pivô deve pertencer a uma restrição.")

    if indice_coluna < 0 or indice_coluna >= quantidade_colunas_sem_ld:
        raise IndexError("A coluna pivô não pode ser a coluna LD.")

    elemento_pivo = tableau.linhas[indice_linha][indice_coluna]
    if abs(elemento_pivo) < TOLERANCIA:
        raise ValueError("O elemento pivô não pode ser zero.")


def pivotear(tableau, indice_linha, indice_coluna):
    """Cria um novo tableau usando a linha e a coluna pivô informadas."""
    validar_posicao_pivo(tableau, indice_linha, indice_coluna)

    novo_tableau = Tableau(
        tableau.nomes_colunas,
        tableau.linhas,
        tableau.variaveis_basicas,
        tableau.nome_objetivo,
    )

    linha_pivo = novo_tableau.linhas[indice_linha]
    elemento_pivo = linha_pivo[indice_coluna]

    # Primeiro, transforma o elemento pivô em 1.
    for coluna in range(len(linha_pivo)):
        novo_valor = linha_pivo[coluna] / elemento_pivo
        linha_pivo[coluna] = ajustar_valor_numerico(novo_valor)

    # Depois, transforma os demais valores da coluna pivô em 0.
    for indice_linha_atual, linha_atual in enumerate(novo_tableau.linhas):
        if indice_linha_atual == indice_linha:
            continue

        fator = linha_atual[indice_coluna]
        for coluna in range(len(linha_atual)):
            novo_valor = linha_atual[coluna] - fator * linha_pivo[coluna]
            linha_atual[coluna] = ajustar_valor_numerico(novo_valor)

    variavel_que_entra = novo_tableau.nomes_colunas[indice_coluna]
    novo_tableau.variaveis_basicas[indice_linha] = variavel_que_entra

    return novo_tableau
