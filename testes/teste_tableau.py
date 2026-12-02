"""Testes da construção manual do tableau inicial."""

import unittest

from modelos import ProblemaLinear, Restricao
from tableau import (
    Tableau,
    construir_tableau_inicial,
    criar_nomes_variaveis,
    pivotear,
)


class TesteTableau(unittest.TestCase):
    def test_cria_nomes_das_variaveis(self):
        self.assertEqual(criar_nomes_variaveis("x", 3), ["x1", "x2", "x3"])
        self.assertEqual(criar_nomes_variaveis("f", 2), ["f1", "f2"])

    def test_constroi_tableau_com_duas_restricoes(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([1.0, 1.0], "<=", 4.0),
                Restricao([1.0, 0.0], "<=", 2.0),
            ],
        )

        tableau = construir_tableau_inicial(problema)

        self.assertEqual(tableau.nomes_colunas, ["x1", "x2", "f1", "f2", "LD"])
        self.assertEqual(tableau.variaveis_basicas, ["f1", "f2"])
        self.assertEqual(
            tableau.linhas,
            [
                [1.0, 1.0, 1.0, 0.0, 4.0],
                [1.0, 0.0, 0.0, 1.0, 2.0],
                [-3.0, -2.0, 0.0, 0.0, 0.0],
            ],
        )

    def test_rejeita_restricao_maior_ou_igual_nesta_etapa(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [Restricao([1.0, 1.0], ">=", 4.0)],
        )

        with self.assertRaisesRegex(ValueError, "aceita apenas '<='"):
            construir_tableau_inicial(problema)

    def test_rejeita_lado_direito_negativo_nesta_etapa(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [Restricao([1.0, 1.0], "<=", -4.0)],
        )

        with self.assertRaisesRegex(ValueError, "deve ser não negativo"):
            construir_tableau_inicial(problema)

    def test_pivoteia_e_atualiza_a_base(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([2.0, 1.0], "<=", 6.0),
                Restricao([1.0, 1.0], "<=", 4.0),
            ],
        )
        tableau_zero = construir_tableau_inicial(problema)

        tableau_um = pivotear(tableau_zero, 0, 0)

        self.assertEqual(tableau_um.variaveis_basicas, ["x1", "f2"])
        self.assertEqual(
            tableau_um.linhas,
            [
                [1.0, 0.5, 0.5, 0.0, 3.0],
                [0.0, 0.5, -0.5, 1.0, 1.0],
                [0.0, -0.5, 1.5, 0.0, 9.0],
            ],
        )

    def test_pivoteamento_preserva_o_tableau_anterior(self):
        tableau_zero = Tableau(
            ["x1", "f1", "LD"],
            [[2.0, 1.0, 8.0], [-4.0, 0.0, 0.0]],
            ["f1"],
        )

        pivotear(tableau_zero, 0, 0)

        self.assertEqual(
            tableau_zero.linhas,
            [[2.0, 1.0, 8.0], [-4.0, 0.0, 0.0]],
        )
        self.assertEqual(tableau_zero.variaveis_basicas, ["f1"])

    def test_rejeita_elemento_pivo_zero(self):
        tableau = Tableau(
            ["x1", "f1", "LD"],
            [[0.0, 1.0, 8.0], [-4.0, 0.0, 0.0]],
            ["f1"],
        )

        with self.assertRaisesRegex(ValueError, "não pode ser zero"):
            pivotear(tableau, 0, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
