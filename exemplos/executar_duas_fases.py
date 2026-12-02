"""Executa um exemplo pequeno para acompanhar as duas fases."""

from duas_fases import (
    executar_fase_dois,
    executar_fase_um,
    preparar_duas_fases,
)
from exibicao import formatar_resultado_simplex
from modelos import ProblemaLinear, Restricao


problema = ProblemaLinear(
    [3.0, 2.0],
    [
        Restricao([1.0, 1.0], ">=", 4.0),
        Restricao([1.0, 2.0], "<=", 8.0),
    ],
)

preparacao = preparar_duas_fases(problema)
fase_um = executar_fase_um(preparacao)

print("========== FASE I ==========")
print(formatar_resultado_simplex(fase_um.resultado_simplex, True))
print(f"Problema viável: {fase_um.viavel}")

if fase_um.viavel:
    fase_dois = executar_fase_dois(preparacao, fase_um)
    print("\n========== FASE II ==========")
    print(formatar_resultado_simplex(fase_dois, True))
else:
    print("A Fase II não será executada porque o problema é inviável.")
