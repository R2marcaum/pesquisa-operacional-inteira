"""Testes do controle automático da Relaxação Linear."""

import unittest

from modelos import ProblemaLinear, Restricao
from relaxacao import precisa_duas_fases, resolver_relaxacao_linear


class TesteRelaxacao(unittest.TestCase):
    def test_escolhe_simplex_direto_para_restricoes_menor_igual(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([2.0, 1.0], "<=", 6.0),
                Restricao([1.0, 1.0], "<=", 4.0),
            ],
        )

        resultado = resolver_relaxacao_linear(problema)

        self.assertTrue(resultado.viavel)
        self.assertFalse(resultado.usou_duas_fases)
        self.assertIsNone(resultado.resultado_fase_um)
        self.assertEqual(
            resultado.solucao.valores_variaveis,
            {"x1": 2.0, "x2": 2.0},
        )
        self.assertEqual(resultado.solucao.valor_objetivo, 10.0)

    def test_escolhe_duas_fases_quando_existe_maior_igual(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([1.0, 1.0], ">=", 4.0),
                Restricao([1.0, 2.0], "<=", 8.0),
            ],
        )

        resultado = resolver_relaxacao_linear(problema)

        self.assertTrue(resultado.viavel)
        self.assertTrue(resultado.usou_duas_fases)
        self.assertIsNotNone(resultado.resultado_fase_um)
        self.assertEqual(resultado.solucao.valor_objetivo, 24.0)

    def test_interrompe_quando_fase_um_indica_inviabilidade(self):
        problema = ProblemaLinear(
            [1.0],
            [
                Restricao([1.0], ">=", 2.0),
                Restricao([1.0], "<=", 1.0),
            ],
        )

        resultado = resolver_relaxacao_linear(problema)

        self.assertFalse(resultado.viavel)
        self.assertTrue(resultado.usou_duas_fases)
        self.assertIsNone(resultado.resultado_simplex)
        self.assertIsNone(resultado.solucao)

    def test_decide_depois_de_normalizar_lado_direito(self):
        problema = ProblemaLinear(
            [1.0],
            [
                Restricao([-1.0], ">=", -5.0),
            ],
        )

        self.assertFalse(precisa_duas_fases(problema))

        resultado = resolver_relaxacao_linear(problema)
        self.assertFalse(resultado.usou_duas_fases)
        self.assertEqual(resultado.solucao.valor_objetivo, 5.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
