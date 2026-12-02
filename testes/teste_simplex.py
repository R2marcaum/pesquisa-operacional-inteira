"""Testes das decisões de uma iteração do Simplex."""

import unittest

from modelos import ProblemaLinear, Restricao
from simplex import (
    escolher_coluna_entrada,
    escolher_linha_saida,
    executar_iteracao_simplex,
    extrair_solucao,
    resolver_simplex,
)
from tableau import Tableau, construir_tableau_inicial


class TesteSimplex(unittest.TestCase):
    def criar_tableau_exemplo(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([2.0, 1.0], "<=", 6.0),
                Restricao([1.0, 1.0], "<=", 4.0),
            ],
        )
        return construir_tableau_inicial(problema)

    def test_escolhe_coeficiente_mais_negativo_para_entrada(self):
        tableau = self.criar_tableau_exemplo()

        indice_coluna = escolher_coluna_entrada(tableau)

        self.assertEqual(indice_coluna, 0)
        self.assertEqual(tableau.nomes_colunas[indice_coluna], "x1")

    def test_escolhe_menor_razao_positiva_para_saida(self):
        tableau = self.criar_tableau_exemplo()

        indice_linha = escolher_linha_saida(tableau, 0)

        self.assertEqual(indice_linha, 0)
        self.assertEqual(tableau.variaveis_basicas[indice_linha], "f1")

    def test_executa_uma_iteracao_completa(self):
        tableau_zero = self.criar_tableau_exemplo()

        resultado = executar_iteracao_simplex(tableau_zero)

        self.assertEqual(resultado.variavel_que_entra, "x1")
        self.assertEqual(resultado.variavel_que_sai, "f1")
        self.assertEqual(resultado.indice_coluna_pivo, 0)
        self.assertEqual(resultado.indice_linha_pivo, 0)
        self.assertEqual(resultado.tableau.variaveis_basicas, ["x1", "f2"])

    def test_retorna_none_quando_o_tableau_ja_e_otimo(self):
        tableau_otimo = Tableau(
            ["x1", "f1", "LD"],
            [[1.0, 1.0, 4.0], [0.0, 2.0, 12.0]],
            ["x1"],
        )

        resultado = executar_iteracao_simplex(tableau_otimo)

        self.assertIsNone(resultado)

    def test_detecta_solucao_ilimitada(self):
        tableau = Tableau(
            ["x1", "f1", "LD"],
            [[-1.0, 1.0, 4.0], [-2.0, 0.0, 0.0]],
            ["f1"],
        )

        with self.assertRaisesRegex(ValueError, "Solução ilimitada"):
            executar_iteracao_simplex(tableau)

    def test_repete_iteracoes_ate_o_tableau_otimo(self):
        tableau_zero = self.criar_tableau_exemplo()

        resultado = resolver_simplex(tableau_zero)

        self.assertEqual(len(resultado.iteracoes), 2)
        self.assertEqual(
            [iteracao.variavel_que_entra for iteracao in resultado.iteracoes],
            ["x1", "x2"],
        )
        self.assertEqual(
            [iteracao.variavel_que_sai for iteracao in resultado.iteracoes],
            ["f1", "f2"],
        )
        self.assertEqual(resultado.tableau_otimo.variaveis_basicas, ["x1", "x2"])
        self.assertEqual(
            resultado.tableau_otimo.linhas,
            [
                [1.0, 0.0, 1.0, -1.0, 2.0],
                [0.0, 1.0, -1.0, 2.0, 2.0],
                [0.0, 0.0, 1.0, 1.0, 10.0],
            ],
        )

    def test_nao_itera_quando_tableau_inicial_ja_e_otimo(self):
        tableau_otimo = Tableau(
            ["x1", "f1", "LD"],
            [[1.0, 1.0, 4.0], [0.0, 2.0, 12.0]],
            ["x1"],
        )

        resultado = resolver_simplex(tableau_otimo)

        self.assertEqual(resultado.iteracoes, [])
        self.assertIs(resultado.tableau_otimo, tableau_otimo)

    def test_interrompe_se_atingir_limite_de_iteracoes(self):
        tableau_zero = self.criar_tableau_exemplo()

        with self.assertRaisesRegex(RuntimeError, "limite máximo"):
            resolver_simplex(tableau_zero, limite_iteracoes=1)

    def test_extrai_solucao_do_tableau_otimo(self):
        tableau_zero = self.criar_tableau_exemplo()
        resultado = resolver_simplex(tableau_zero)

        self.assertEqual(
            resultado.solucao.valores_variaveis,
            {"x1": 2.0, "x2": 2.0},
        )
        self.assertEqual(resultado.solucao.valor_objetivo, 10.0)

    def test_variavel_de_decisao_fora_da_base_recebe_zero(self):
        tableau_otimo = Tableau(
            ["x1", "f1", "LD"],
            [[1.0, 1.0, 4.0], [0.0, 2.0, 12.0]],
            ["f1"],
        )

        solucao = extrair_solucao(tableau_otimo)

        self.assertEqual(solucao.valores_variaveis, {"x1": 0.0})
        self.assertEqual(solucao.valor_objetivo, 12.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
