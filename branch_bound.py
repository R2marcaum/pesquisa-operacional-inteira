"""Criação e análise dos nós do algoritmo Branch-and-Bound."""

from math import ceil, floor

from modelos import ProblemaLinear, Restricao
from relaxacao import resolver_relaxacao_linear
from tableau import TOLERANCIA


class NoBranchBound:
    """Representa um subproblema da árvore do Branch-and-Bound."""

    def __init__(
        self,
        numero,
        problema,
        numero_pai=None,
        profundidade=0,
        restricao_origem=None,
    ):
        self.numero = numero
        self.problema = problema
        self.numero_pai = numero_pai
        self.profundidade = profundidade
        self.restricao_origem = restricao_origem
        self.resultado_relaxacao = None
        self.limitante_superior = None
        self.status = "pendente"
        self.justificativa = ""
        self.variavel_ramificacao = None
        self.valor_ramificacao = None
        self.filhos = []


class ResultadoBranchBound:
    """Guarda os nós explorados e a melhor solução inteira."""

    def __init__(self, raiz, nos_explorados, melhor_no):
        self.raiz = raiz
        self.nos_explorados = list(nos_explorados)
        self.melhor_no = melhor_no

        if melhor_no is None:
            self.solucao_otima = None
            self.valor_otimo = None
        else:
            self.solucao_otima = melhor_no.resultado_relaxacao.solucao
            self.valor_otimo = self.solucao_otima.valor_objetivo


def valor_inteiro(valor):
    """Verifica integralidade considerando a tolerância numérica."""
    return abs(valor - round(valor)) < TOLERANCIA


def encontrar_variavel_fracionaria(solucao):
    """Devolve a primeira variável de decisão com valor fracionário."""
    for nome, valor in solucao.valores_variaveis.items():
        if not valor_inteiro(valor):
            return nome, valor

    return None


def resolver_no(no):
    """Resolve a Relaxação Linear e classifica o resultado do nó."""
    resultado = resolver_relaxacao_linear(no.problema)
    no.resultado_relaxacao = resultado

    if not resultado.viavel:
        no.status = "podado_por_inviabilidade"
        no.justificativa = "A Relaxação Linear do nó é inviável."
        return no

    no.limitante_superior = resultado.solucao.valor_objetivo
    variavel_fracionaria = encontrar_variavel_fracionaria(
        resultado.solucao
    )

    if variavel_fracionaria is None:
        no.status = "solucao_inteira"
        no.justificativa = "Todas as variáveis de decisão são inteiras."
        return no

    no.status = "ramificar"
    no.variavel_ramificacao = variavel_fracionaria[0]
    no.valor_ramificacao = variavel_fracionaria[1]
    no.justificativa = (
        f"{no.variavel_ramificacao} = {no.valor_ramificacao} é fracionária."
    )
    return no


def adicionar_restricao(problema, restricao):
    """Cria um novo problema contendo uma restrição adicional."""
    novas_restricoes = list(problema.restricoes)
    novas_restricoes.append(restricao)
    return ProblemaLinear(
        problema.coeficientes_objetivo,
        novas_restricoes,
    )


def criar_restricao_ramificacao(
    nome_variavel,
    quantidade_variaveis,
    operador,
    termo_independente,
):
    """Cria uma restrição que envolve somente a variável ramificada."""
    indice_variavel = int(nome_variavel[1:]) - 1
    coeficientes = [0.0] * quantidade_variaveis
    coeficientes[indice_variavel] = 1.0
    return Restricao(coeficientes, operador, termo_independente)


def criar_filhos(no, numero_primeiro_filho):
    """Cria os dois subproblemas gerados por uma solução fracionária."""
    if no.status != "ramificar":
        raise ValueError("O nó não possui uma solução fracionária para ramificar.")

    limite_inferior = floor(no.valor_ramificacao)
    limite_superior = ceil(no.valor_ramificacao)
    quantidade_variaveis = no.problema.quantidade_variaveis

    restricao_esquerda = criar_restricao_ramificacao(
        no.variavel_ramificacao,
        quantidade_variaveis,
        "<=",
        limite_inferior,
    )
    restricao_direita = criar_restricao_ramificacao(
        no.variavel_ramificacao,
        quantidade_variaveis,
        ">=",
        limite_superior,
    )

    filho_esquerdo = NoBranchBound(
        numero_primeiro_filho,
        adicionar_restricao(no.problema, restricao_esquerda),
        numero_pai=no.numero,
        profundidade=no.profundidade + 1,
        restricao_origem=restricao_esquerda,
    )
    filho_direito = NoBranchBound(
        numero_primeiro_filho + 1,
        adicionar_restricao(no.problema, restricao_direita),
        numero_pai=no.numero,
        profundidade=no.profundidade + 1,
        restricao_origem=restricao_direita,
    )

    no.filhos = [filho_esquerdo, filho_direito]
    return no.filhos


def resolver_branch_bound(problema):
    """Explora a árvore até encontrar a melhor solução inteira."""
    raiz = NoBranchBound(0, problema)
    fila = [raiz]
    nos_explorados = []
    proximo_numero = 1
    melhor_no = None

    while fila:
        no = fila.pop(0)
        resolver_no(no)
        nos_explorados.append(no)

        if no.status == "podado_por_inviabilidade":
            continue

        if (
            melhor_no is not None
            and no.limitante_superior
            <= melhor_no.limitante_superior + TOLERANCIA
        ):
            no.status = "podado_por_limite"
            no.justificativa = (
                f"LS = {no.limitante_superior} não supera a solução inteira "
                f"atual = {melhor_no.limitante_superior}."
            )
            continue

        if no.status == "solucao_inteira":
            melhor_no = no
            no.status = "podado_por_integralidade"
            no.justificativa = (
                "Solução inteira encontrada e registrada como a melhor atual."
            )
            continue

        filhos = criar_filhos(no, proximo_numero)
        proximo_numero += 2
        fila.extend(filhos)
        no.status = "ramificado"
        no.justificativa = (
            f"Ramificação em {no.variavel_ramificacao} = "
            f"{no.valor_ramificacao}."
        )

    return ResultadoBranchBound(raiz, nos_explorados, melhor_no)
