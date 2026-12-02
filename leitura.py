"""Leitura e validação do arquivo de entrada do problema."""

from math import isfinite

from modelos import ProblemaLinear, Restricao


def converter_para_numero(texto, numero_linha):
    """Converte um texto para número e informa a linha em caso de erro."""
    try:
        valor = float(texto)
    except ValueError as erro:
        raise ValueError(
            f"Linha {numero_linha}: '{texto}' não é um número válido."
        ) from erro

    if not isfinite(valor):
        raise ValueError(
            f"Linha {numero_linha}: '{texto}' não é um número finito."
        )

    return valor


def ler_funcao_objetivo(linha):
    """Lê os coeficientes da função objetivo na primeira linha."""
    partes = linha.split()

    if not partes:
        raise ValueError("A função objetivo não possui coeficientes.")

    coeficientes = []
    for parte in partes:
        coeficientes.append(converter_para_numero(parte, 1))

    return coeficientes


def ler_restricao(linha, numero_linha, quantidade_variaveis):
    """Lê uma restrição e separa coeficientes, operador e lado direito."""
    partes = linha.split()

    if len(partes) < 3:
        raise ValueError(
            f"Linha {numero_linha}: a restrição está incompleta."
        )

    operador = partes[-2]
    if operador not in ("<=", ">="):
        raise ValueError(
            f"Linha {numero_linha}: o operador deve ser '<=' ou '>='."
        )

    textos_coeficientes = partes[:-2]
    if len(textos_coeficientes) != quantidade_variaveis:
        raise ValueError(
            f"Linha {numero_linha}: eram esperados "
            f"{quantidade_variaveis} coeficientes, mas foram encontrados "
            f"{len(textos_coeficientes)}."
        )

    coeficientes = []
    for texto in textos_coeficientes:
        coeficientes.append(converter_para_numero(texto, numero_linha))

    termo_independente = converter_para_numero(partes[-1], numero_linha)

    return Restricao(coeficientes, operador, termo_independente)


def ler_problema(caminho_arquivo):
    """Lê o arquivo completo e devolve objetivo e restrições validados."""
    with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
        linhas = []
        for linha in arquivo:
            linha_sem_espacos = linha.strip()
            if linha_sem_espacos:
                linhas.append(linha_sem_espacos)

    if not linhas:
        raise ValueError("O arquivo está vazio.")

    if len(linhas) == 1:
        raise ValueError("O arquivo precisa possuir pelo menos uma restrição.")

    funcao_objetivo = ler_funcao_objetivo(linhas[0])
    quantidade_variaveis = len(funcao_objetivo)

    restricoes = []
    for indice in range(1, len(linhas)):
        numero_linha = indice + 1
        restricao = ler_restricao(
            linhas[indice], numero_linha, quantidade_variaveis
        )
        restricoes.append(restricao)

    return ProblemaLinear(funcao_objetivo, restricoes)
