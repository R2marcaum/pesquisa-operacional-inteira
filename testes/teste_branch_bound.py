"""Testes da criação e classificação dos nós."""

import unittest

from branch_bound import (
    NoBranchBound,
    criar_filhos,
    resolver_branch_bound,
    resolver_no,
)
from modelos import ProblemaLinear, Restricao


class TesteBranchBound(unittest.TestCase):
    def criar_problema_com_solucao_fracionaria(self):
        return ProblemaLinear(
            [1.0, 1.0],
            [
                Restricao([2.0, 1.0], "<=", 4.0),
                Restricao([1.0, 2.0], "<=", 4.0),
            ],
        )

    def test_identifica_solucao_fracionaria(self):
        no = NoBranchBound(0, self.criar_problema_com_solucao_fracionaria())

        resolver_no(no)

        self.assertEqual(no.status, "ramificar")
        self.assertEqual(no.variavel_ramificacao, "x1")
        self.assertAlmostEqual(no.valor_ramificacao, 4.0 / 3.0)
        self.assertAlmostEqual(no.limitante_superior, 8.0 / 3.0)

    def test_cria_dois_filhos_com_as_restricoes_corretas(self):
        problema = self.criar_problema_com_solucao_fracionaria()
        no = resolver_no(NoBranchBound(0, problema))

        filho_esquerdo, filho_direito = criar_filhos(no, 1)

        self.assertEqual(filho_esquerdo.numero, 1)
        self.assertEqual(filho_direito.numero, 2)
        self.assertEqual(filho_esquerdo.numero_pai, 0)
        self.assertEqual(filho_direito.numero_pai, 0)
        self.assertEqual(filho_esquerdo.profundidade, 1)
        self.assertEqual(filho_direito.profundidade, 1)
        self.assertEqual(len(problema.restricoes), 2)

        restricao_esquerda = filho_esquerdo.problema.restricoes[-1]
        self.assertEqual(restricao_esquerda.coeficientes, [1.0, 0.0])
        self.assertEqual(restricao_esquerda.operador, "<=")
        self.assertEqual(restricao_esquerda.termo_independente, 1)

        restricao_direita = filho_direito.problema.restricoes[-1]
        self.assertEqual(restricao_direita.coeficientes, [1.0, 0.0])
        self.assertEqual(restricao_direita.operador, ">=")
        self.assertEqual(restricao_direita.termo_independente, 2)

    def test_identifica_solucao_inteira(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([2.0, 1.0], "<=", 6.0),
                Restricao([1.0, 1.0], "<=", 4.0),
            ],
        )

        no = resolver_no(NoBranchBound(0, problema))

        self.assertEqual(no.status, "solucao_inteira")
        self.assertEqual(no.limitante_superior, 10.0)

    def test_identifica_no_inviavel(self):
        problema = ProblemaLinear(
            [1.0],
            [
                Restricao([1.0], ">=", 2.0),
                Restricao([1.0], "<=", 1.0),
            ],
        )

        no = resolver_no(NoBranchBound(0, problema))

        self.assertEqual(no.status, "podado_por_inviabilidade")
        self.assertIsNone(no.limitante_superior)

    def test_resolve_arvore_com_poda_por_inviabilidade(self):
        problema = ProblemaLinear(
            [1.0],
            [Restricao([1.0], "<=", 1.5)],
        )

        resultado = resolver_branch_bound(problema)

        self.assertEqual(
            [no.numero for no in resultado.nos_explorados],
            [0, 1, 2],
        )
        self.assertEqual(resultado.nos_explorados[0].status, "ramificado")
        self.assertEqual(
            resultado.nos_explorados[1].status,
            "podado_por_integralidade",
        )
        self.assertEqual(
            resultado.nos_explorados[2].status,
            "podado_por_inviabilidade",
        )
        self.assertEqual(resultado.solucao_otima.valores_variaveis, {"x1": 1.0})
        self.assertEqual(resultado.valor_otimo, 1.0)

    def test_aplica_poda_por_limite(self):
        resultado = resolver_branch_bound(
            self.criar_problema_com_solucao_fracionaria()
        )

        status = [no.status for no in resultado.nos_explorados]
        self.assertIn("podado_por_integralidade", status)
        self.assertIn("podado_por_limite", status)
        self.assertEqual(resultado.valor_otimo, 2.0)

    def test_encerra_na_raiz_quando_solucao_ja_e_inteira(self):
        problema = ProblemaLinear(
            [3.0, 2.0],
            [
                Restricao([2.0, 1.0], "<=", 6.0),
                Restricao([1.0, 1.0], "<=", 4.0),
            ],
        )

        resultado = resolver_branch_bound(problema)

        self.assertEqual(len(resultado.nos_explorados), 1)
        self.assertEqual(
            resultado.raiz.status,
            "podado_por_integralidade",
        )
        self.assertEqual(resultado.valor_otimo, 10.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
