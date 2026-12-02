"""Testes da preparação do Método das Duas Fases."""

import unittest

from duas_fases import (
    executar_fase_dois,
    executar_fase_um,
    normalizar_restricao,
    preparar_fase_dois,
    preparar_duas_fases,
)
from modelos import ProblemaLinear, Restricao


class TesteDuasFases(unittest.TestCase):
    def test_normaliza_lado_direito_negativo(self):
        restricao = Restricao([-1.0, 2.0], "<=", -4.0)

        normalizada = normalizar_restricao(restricao)

        self.assertEqual(normalizada.coeficientes, [1.0, -2.0])
        self.assertEqual(normalizada.operador, ">=")
        self.assertEqual(normalizada.termo_independente, 4.0)

    def test_prepara_tableau_da_fase_um(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([1.0, 1.0], ">=", 4.0),
                Restricao([1.0, 2.0], "<=", 8.0),
            ],
        )

        preparacao = preparar_duas_fases(problema)
        tableau = preparacao.tableau_fase_um

        self.assertEqual(
            tableau.nomes_colunas,
            ["x1", "x2", "f2", "e1", "a1", "LD"],
        )
        self.assertEqual(tableau.variaveis_basicas, ["a1", "f2"])
        self.assertEqual(tableau.nome_objetivo, "Zart (-W)")
        self.assertEqual(preparacao.nomes_artificiais, ["a1"])
        self.assertEqual(preparacao.coeficientes_objetivo_original, [3.0, 2.0])
        self.assertEqual(
            tableau.linhas,
            [
                [1.0, 1.0, 0.0, -1.0, 1.0, 4.0],
                [1.0, 2.0, 1.0, 0.0, 0.0, 8.0],
                [-1.0, -1.0, 0.0, 1.0, 0.0, -4.0],
            ],
        )

    def test_fase_um_identifica_problema_viavel(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([1.0, 1.0], ">=", 4.0),
                Restricao([1.0, 2.0], "<=", 8.0),
            ],
        )

        resultado = executar_fase_um(preparar_duas_fases(problema))

        self.assertTrue(resultado.viavel)
        self.assertEqual(resultado.valor_z_artificial, 0.0)
        self.assertEqual(
            resultado.resultado_simplex.tableau_otimo.nome_objetivo,
            "Zart (-W)",
        )

    def test_fase_um_identifica_problema_inviavel(self):
        problema = ProblemaLinear(
            [1.0],
            [
                Restricao([1.0], ">=", 2.0),
                Restricao([1.0], "<=", 1.0),
            ],
        )

        resultado = executar_fase_um(preparar_duas_fases(problema))

        self.assertFalse(resultado.viavel)
        self.assertEqual(resultado.valor_z_artificial, -1.0)

    def test_prepara_fase_dois_sem_coluna_artificial(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([1.0, 1.0], ">=", 4.0),
                Restricao([1.0, 2.0], "<=", 8.0),
            ],
        )
        preparacao = preparar_duas_fases(problema)
        fase_um = executar_fase_um(preparacao)

        tableau_fase_dois = preparar_fase_dois(preparacao, fase_um)

        self.assertEqual(
            tableau_fase_dois.nomes_colunas,
            ["x1", "x2", "f2", "e1", "LD"],
        )
        self.assertNotIn("a1", tableau_fase_dois.nomes_colunas)
        self.assertEqual(tableau_fase_dois.nome_objetivo, "Z")
        self.assertEqual(tableau_fase_dois.variaveis_basicas, ["x1", "f2"])
        self.assertEqual(
            tableau_fase_dois.linhas,
            [
                [1.0, 1.0, 0.0, -1.0, 4.0],
                [0.0, 1.0, 1.0, 1.0, 4.0],
                [0.0, 1.0, 0.0, -3.0, 12.0],
            ],
        )

    def test_executa_fase_dois_com_objetivo_original(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([1.0, 1.0], ">=", 4.0),
                Restricao([1.0, 2.0], "<=", 8.0),
            ],
        )
        preparacao = preparar_duas_fases(problema)
        fase_um = executar_fase_um(preparacao)

        fase_dois = executar_fase_dois(preparacao, fase_um)

        self.assertEqual(
            fase_dois.solucao.valores_variaveis,
            {"x1": 8.0, "x2": 0.0},
        )
        self.assertEqual(fase_dois.solucao.valor_objetivo, 24.0)

    def test_impede_fase_dois_quando_problema_e_inviavel(self):
        problema = ProblemaLinear(
            [1.0],
            [
                Restricao([1.0], ">=", 2.0),
                Restricao([1.0], "<=", 1.0),
            ],
        )
        preparacao = preparar_duas_fases(problema)
        fase_um = executar_fase_um(preparacao)

        with self.assertRaisesRegex(ValueError, "problema é inviável"):
            preparar_fase_dois(preparacao, fase_um)


if __name__ == "__main__":
    unittest.main(verbosity=2)
