"""Testes das classes que representam o problema."""

import unittest

from modelos import ProblemaLinear, Restricao


class TesteModelos(unittest.TestCase):
    def test_cria_restricao(self):
        restricao = Restricao([2.0, 1.0, 3.0], "<=", 18.0)

        self.assertEqual(restricao.coeficientes, [2.0, 1.0, 3.0])
        self.assertEqual(restricao.operador, "<=")
        self.assertEqual(restricao.termo_independente, 18.0)

    def test_cria_problema_linear(self):
        restricoes = [Restricao([2.0, 1.0], "<=", 8.0)]
        problema = ProblemaLinear([3.0, 4.0], restricoes)

        self.assertEqual(problema.coeficientes_objetivo, [3.0, 4.0])
        self.assertEqual(problema.restricoes, restricoes)
        self.assertEqual(problema.quantidade_variaveis, 2)

    def test_problema_mantem_copia_da_lista_do_objetivo(self):
        objetivo_original = [5.0, 4.0]
        problema = ProblemaLinear(objetivo_original, [])

        objetivo_original[0] = 100.0

        self.assertEqual(problema.coeficientes_objetivo, [5.0, 4.0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
