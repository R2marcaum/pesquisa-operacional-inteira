"""Testes da leitura do arquivo sem bibliotecas externas."""

import os
import tempfile
import unittest

from leitura import ler_problema
from modelos import ProblemaLinear, Restricao


class TesteLeitura(unittest.TestCase):
    def criar_arquivo_temporario(self, conteudo):
        """Cria um TXT descartável para testar entradas diferentes."""
        arquivo = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".txt", delete=False
        )
        arquivo.write(conteudo)
        arquivo.close()
        self.addCleanup(os.remove, arquivo.name)
        return arquivo.name

    def test_leitura_do_exemplo(self):
        caminho = self.criar_arquivo_temporario(
            "5 4 3\n"
            "2 1 3 <= 18\n"
            "1 2 1 >= 10\n"
            "3 1 2 <= 15\n"
        )

        problema = ler_problema(caminho)

        self.assertIsInstance(problema, ProblemaLinear)
        self.assertEqual(problema.coeficientes_objetivo, [5.0, 4.0, 3.0])
        self.assertEqual(problema.quantidade_variaveis, 3)
        self.assertEqual(len(problema.restricoes), 3)
        self.assertIsInstance(problema.restricoes[0], Restricao)
        self.assertEqual(problema.restricoes[1].operador, ">=")
        self.assertEqual(problema.restricoes[2].termo_independente, 15.0)

    def test_rejeita_quantidade_incorreta_de_coeficientes(self):
        caminho = self.criar_arquivo_temporario(
            "5 4 3\n"
            "2 1 <= 18\n"
        )

        with self.assertRaisesRegex(ValueError, "esperados 3 coeficientes"):
            ler_problema(caminho)

    def test_rejeita_operador_desconhecido(self):
        caminho = self.criar_arquivo_temporario(
            "5 4 3\n"
            "2 1 3 = 18\n"
        )

        with self.assertRaisesRegex(ValueError, "operador deve ser"):
            ler_problema(caminho)

    def test_rejeita_valor_nao_numerico(self):
        caminho = self.criar_arquivo_temporario(
            "5 quatro 3\n"
            "2 1 3 <= 18\n"
        )

        with self.assertRaisesRegex(ValueError, "não é um número válido"):
            ler_problema(caminho)


if __name__ == "__main__":
    unittest.main(verbosity=2)
