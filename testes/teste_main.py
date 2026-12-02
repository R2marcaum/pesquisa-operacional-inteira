"""Testes do ponto de entrada do programa."""

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from main import main


class TesteMain(unittest.TestCase):
    def criar_arquivo_temporario(self, conteudo):
        arquivo = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".txt", delete=False
        )
        arquivo.write(conteudo)
        arquivo.close()
        self.addCleanup(os.remove, arquivo.name)
        return arquivo.name

    def executar_main(self, argumentos):
        saida = io.StringIO()
        with redirect_stdout(saida):
            codigo_saida = main(argumentos)
        return codigo_saida, saida.getvalue()

    def test_executa_simplex_direto_a_partir_do_txt(self):
        caminho = self.criar_arquivo_temporario(
            "3 2\n"
            "2 1 <= 6\n"
            "1 1 <= 4\n"
        )

        codigo, saida = self.executar_main([caminho, "--resumido"])

        self.assertEqual(codigo, 0)
        self.assertIn("NÓ 0", saida)
        self.assertIn("SIMPLEX DIRETO", saida)
        self.assertIn("poda por integralidade", saida)
        self.assertIn("x1 = 2; x2 = 2", saida)
        self.assertIn("Zmax = 10", saida)

    def test_executa_duas_fases_a_partir_do_txt(self):
        caminho = self.criar_arquivo_temporario(
            "3 2\n"
            "1 1 >= 4\n"
            "1 2 <= 8\n"
        )

        codigo, saida = self.executar_main([caminho, "--resumido"])

        self.assertEqual(codigo, 0)
        self.assertIn("NÓ 0", saida)
        self.assertIn("FASE I - Zart", saida)
        self.assertIn("FASE II - Z ORIGINAL", saida)
        self.assertIn("x1 = 8; x2 = 0", saida)
        self.assertIn("Zmax = 24", saida)

    def test_informa_arquivo_inexistente(self):
        codigo, saida = self.executar_main(["arquivo_que_nao_existe.txt"])

        self.assertEqual(codigo, 1)
        self.assertIn("Erro:", saida)

    def test_pede_o_arquivo_sem_argumentos(self):
        codigo, saida = self.executar_main([])

        self.assertEqual(codigo, 1)
        self.assertIn("informe o caminho do arquivo TXT", saida)


if __name__ == "__main__":
    unittest.main(verbosity=2)
