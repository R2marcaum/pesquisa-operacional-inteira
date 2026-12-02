"""Ponto de entrada do programa de Pesquisa Operacional."""

import sys

from branch_bound import resolver_branch_bound
from exibicao import formatar_resultado_branch_bound
from leitura import ler_problema


def executar_programa(caminho_arquivo, mostrar_intermediarios=True):
    """Lê o TXT, executa o Branch-and-Bound e apresenta o resultado."""
    problema = ler_problema(caminho_arquivo)
    resultado = resolver_branch_bound(problema)
    print(formatar_resultado_branch_bound(resultado, mostrar_intermediarios))
    return resultado


def main(argumentos=None):
    """Interpreta os argumentos do terminal e inicia o programa."""
    if argumentos is None:
        argumentos = sys.argv[1:]

    if not argumentos:
        print("Erro: informe o caminho do arquivo TXT.")
        return 1

    caminho_arquivo = argumentos[0]
    opcoes = argumentos[1:]

    for opcao in opcoes:
        if opcao != "--resumido":
            print(f"Erro: opção desconhecida '{opcao}'.")
            return 1

    mostrar_intermediarios = "--resumido" not in opcoes

    try:
        executar_programa(caminho_arquivo, mostrar_intermediarios)
    except (FileNotFoundError, ValueError, RuntimeError) as erro:
        print(f"Erro: {erro}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
