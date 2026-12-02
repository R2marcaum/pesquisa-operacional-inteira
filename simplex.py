"""Decisões e iterações do Método Simplex."""

from tableau import TOLERANCIA, pivotear


class ResultadoIteracaoSimplex:
    """Guarda o resultado e as decisões tomadas em uma iteração."""

    def __init__(
        self,
        tableau,
        variavel_que_entra,
        variavel_que_sai,
        indice_linha_pivo,
        indice_coluna_pivo,
    ):
        self.tableau = tableau
        self.variavel_que_entra = variavel_que_entra
        self.variavel_que_sai = variavel_que_sai
        self.indice_linha_pivo = indice_linha_pivo
        self.indice_coluna_pivo = indice_coluna_pivo


class ResultadoSimplex:
    """Guarda o tableau inicial, as iterações e o tableau ótimo."""

    def __init__(self, tableau_inicial, iteracoes, tableau_otimo, solucao):
        self.tableau_inicial = tableau_inicial
        self.iteracoes = list(iteracoes)
        self.tableau_otimo = tableau_otimo
        self.solucao = solucao


class SolucaoSimplex:
    """Guarda os valores das variáveis de decisão e da função objetivo."""

    def __init__(self, valores_variaveis, valor_objetivo):
        self.valores_variaveis = dict(valores_variaveis)
        self.valor_objetivo = valor_objetivo


def escolher_coluna_entrada(tableau):
    """Escolhe a coluna com o coeficiente mais negativo na linha de Z."""
    linha_objetivo = tableau.linhas[-1]
    indice_escolhido = None
    menor_coeficiente = -TOLERANCIA

    # A última coluna é o lado direito e não pode entrar na base.
    for indice_coluna in range(len(tableau.nomes_colunas) - 1):
        coeficiente = linha_objetivo[indice_coluna]
        if coeficiente < menor_coeficiente:
            menor_coeficiente = coeficiente
            indice_escolhido = indice_coluna

    return indice_escolhido


def escolher_linha_saida(tableau, indice_coluna_entrada):
    """Aplica o teste da razão e devolve a linha que sai da base."""
    indice_coluna_ld = len(tableau.nomes_colunas) - 1
    indice_escolhido = None
    menor_razao = None

    for indice_linha in range(len(tableau.variaveis_basicas)):
        linha = tableau.linhas[indice_linha]
        coeficiente = linha[indice_coluna_entrada]

        # Apenas coeficientes positivos participam do teste da razão.
        if coeficiente <= TOLERANCIA:
            continue

        lado_direito = linha[indice_coluna_ld]
        razao = lado_direito / coeficiente

        if razao < -TOLERANCIA:
            continue

        if menor_razao is None or razao < menor_razao - TOLERANCIA:
            menor_razao = razao
            indice_escolhido = indice_linha

    if indice_escolhido is None:
        raise ValueError(
            "Solução ilimitada: nenhuma linha pode sair da base."
        )

    return indice_escolhido


def executar_iteracao_simplex(tableau):
    """Escolhe entrada e saída e produz o tableau da próxima iteração."""
    indice_coluna = escolher_coluna_entrada(tableau)

    if indice_coluna is None:
        return None

    indice_linha = escolher_linha_saida(tableau, indice_coluna)
    variavel_que_entra = tableau.nomes_colunas[indice_coluna]
    variavel_que_sai = tableau.variaveis_basicas[indice_linha]

    novo_tableau = pivotear(tableau, indice_linha, indice_coluna)

    return ResultadoIteracaoSimplex(
        novo_tableau,
        variavel_que_entra,
        variavel_que_sai,
        indice_linha,
        indice_coluna,
    )


def extrair_solucao(tableau_otimo):
    """Lê os valores das variáveis de decisão no tableau ótimo."""
    indice_coluna_ld = len(tableau_otimo.nomes_colunas) - 1
    valores_variaveis = {}

    for nome_coluna in tableau_otimo.nomes_colunas[:-1]:
        if not nome_coluna.startswith("x"):
            continue

        valor = 0.0
        if nome_coluna in tableau_otimo.variaveis_basicas:
            indice_linha = tableau_otimo.variaveis_basicas.index(nome_coluna)
            valor = tableau_otimo.linhas[indice_linha][indice_coluna_ld]

        valores_variaveis[nome_coluna] = valor

    valor_objetivo = tableau_otimo.linhas[-1][indice_coluna_ld]
    return SolucaoSimplex(valores_variaveis, valor_objetivo)


def resolver_simplex(tableau_inicial, limite_iteracoes=1000):
    """Repete as iterações até encontrar o tableau ótimo."""
    tableau_atual = tableau_inicial
    iteracoes = []

    while True:
        resultado_iteracao = executar_iteracao_simplex(tableau_atual)

        if resultado_iteracao is None:
            break

        iteracoes.append(resultado_iteracao)
        tableau_atual = resultado_iteracao.tableau

        if len(iteracoes) >= limite_iteracoes:
            ainda_precisa_iterar = escolher_coluna_entrada(tableau_atual)
            if ainda_precisa_iterar is not None:
                raise RuntimeError(
                    "O Simplex atingiu o limite máximo de iterações."
                )

    solucao = extrair_solucao(tableau_atual)
    return ResultadoSimplex(
        tableau_inicial,
        iteracoes,
        tableau_atual,
        solucao,
    )
