"""Controle da solução de uma Relaxação Linear."""

from duas_fases import (
    executar_fase_dois,
    executar_fase_um,
    normalizar_restricao,
    preparar_duas_fases,
)
from modelos import ProblemaLinear
from simplex import resolver_simplex
from tableau import construir_tableau_inicial


class ResultadoRelaxacaoLinear:
    """Reúne o caminho usado e o resultado da Relaxação Linear."""

    def __init__(
        self,
        viavel,
        usou_duas_fases,
        resultado_simplex=None,
        resultado_fase_um=None,
    ):
        self.viavel = viavel
        self.usou_duas_fases = usou_duas_fases
        self.resultado_simplex = resultado_simplex
        self.resultado_fase_um = resultado_fase_um

        if resultado_simplex is None:
            self.solucao = None
        else:
            self.solucao = resultado_simplex.solucao


def normalizar_problema(problema):
    """Normaliza os lados direitos de todas as restrições."""
    restricoes_normalizadas = []
    for restricao in problema.restricoes:
        restricoes_normalizadas.append(normalizar_restricao(restricao))

    return ProblemaLinear(
        problema.coeficientes_objetivo,
        restricoes_normalizadas,
    )


def precisa_duas_fases(problema):
    """Informa se alguma restrição normalizada exige artificial."""
    problema_normalizado = normalizar_problema(problema)

    for restricao in problema_normalizado.restricoes:
        if restricao.operador == ">=":
            return True

    return False


def resolver_relaxacao_linear(problema):
    """Escolhe automaticamente entre Simplex direto e Duas Fases."""
    problema_normalizado = normalizar_problema(problema)

    if not precisa_duas_fases(problema_normalizado):
        tableau = construir_tableau_inicial(problema_normalizado)
        resultado_simplex = resolver_simplex(tableau)
        return ResultadoRelaxacaoLinear(
            viavel=True,
            usou_duas_fases=False,
            resultado_simplex=resultado_simplex,
        )

    preparacao = preparar_duas_fases(problema_normalizado)
    resultado_fase_um = executar_fase_um(preparacao)

    if not resultado_fase_um.viavel:
        return ResultadoRelaxacaoLinear(
            viavel=False,
            usou_duas_fases=True,
            resultado_fase_um=resultado_fase_um,
        )

    resultado_fase_dois = executar_fase_dois(
        preparacao,
        resultado_fase_um,
    )
    return ResultadoRelaxacaoLinear(
        viavel=True,
        usou_duas_fases=True,
        resultado_simplex=resultado_fase_dois,
        resultado_fase_um=resultado_fase_um,
    )
