"""Testes da formatação dos resultados do Simplex."""

import unittest

from branch_bound import resolver_branch_bound
from exibicao import (
    formatar_modelo,
    formatar_numero,
    formatar_resultado_branch_bound,
    formatar_resultado_simplex,
    formatar_tableau,
)
from duas_fases import executar_fase_um, preparar_duas_fases
from modelos import ProblemaLinear, Restricao
from simplex import resolver_simplex
from tableau import construir_tableau_inicial


class TesteExibicao(unittest.TestCase):
    def criar_resultado_exemplo(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([2.0, 1.0], "<=", 6.0),
                Restricao([1.0, 1.0], "<=", 4.0),
            ],
        )
        tableau = construir_tableau_inicial(problema)
        return resolver_simplex(tableau)

    def test_formata_numeros(self):
        self.assertEqual(formatar_numero(2.0), "2")
        self.assertEqual(formatar_numero(0.5), "0.5")
        self.assertEqual(formatar_numero(-0.125), "-0.125")

    def test_formata_tableau_com_cabecalho_e_base(self):
        resultado = self.criar_resultado_exemplo()

        texto = formatar_tableau(resultado.tableau_inicial, "Tableau T0")

        self.assertIn("Tableau T0", texto)
        self.assertIn("Base", texto)
        self.assertIn("x1", texto)
        self.assertIn("f1", texto)
        self.assertIn("LD", texto)

    def test_exibicao_com_todos_os_tableaux(self):
        resultado = self.criar_resultado_exemplo()

        texto = formatar_resultado_simplex(resultado, mostrar_intermediarios=True)

        self.assertIn("Tableau T0 (inicial)", texto)
        self.assertIn("Iteração 1:", texto)
        self.assertIn("Tableau T1", texto)
        self.assertIn("Iteração 2:", texto)
        self.assertIn("Tableau T2 (ótimo)", texto)
        self.assertIn("x1 = 2; x2 = 2", texto)
        self.assertIn("Zmax = 10", texto)

    def test_exibicao_resumida_omite_tableaux_intermediarios(self):
        resultado = self.criar_resultado_exemplo()

        texto = formatar_resultado_simplex(resultado, mostrar_intermediarios=False)

        self.assertIn("Tableau T0 (inicial)", texto)
        self.assertNotIn("Iteração 1:", texto)
        self.assertNotIn("Tableau T1\n", texto)
        self.assertIn("Tableau T2 (ótimo)", texto)

    def test_exibicao_da_fase_um_usa_z_artificial(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([1.0, 1.0], ">=", 4.0),
                Restricao([1.0, 2.0], "<=", 8.0),
            ],
        )
        fase_um = executar_fase_um(preparar_duas_fases(problema))

        texto = formatar_resultado_simplex(fase_um.resultado_simplex)

        self.assertIn("Resultado da Fase I:", texto)
        self.assertIn("Zart = 0", texto)
        self.assertNotIn("Zmax", texto)

    def test_formata_modelo_matematico(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [Restricao([2.0, 1.0], "<=", 6.0)],
        )

        texto = formatar_modelo(problema)

        self.assertIn("max Z = 3x1 + 2x2", texto)
        self.assertIn("2x1 + x2 <= 6", texto)

    def test_formata_arvore_branch_bound(self):
        problema = ProblemaLinear(
            [1.0],
            [Restricao([1.0], "<=", 1.5)],
        )
        resultado = resolver_branch_bound(problema)

        texto = formatar_resultado_branch_bound(resultado, False)

        self.assertIn("NÓ 0", texto)
        self.assertIn("NÓ 1", texto)
        self.assertIn("NÓ 2", texto)
        self.assertIn("poda por inviabilidade", texto)
        self.assertIn("SOLUÇÃO ÓTIMA INTEIRA", texto)
        self.assertIn("x1 = 1", texto)


if __name__ == "__main__":
    unittest.main(verbosity=2)
