"""Formatação das informações exibidas durante a execução."""

from tableau import TOLERANCIA


def formatar_numero(valor):
    """Exibe inteiros sem casas decimais e reduz zeros desnecessários."""
    inteiro_mais_proximo = round(valor)
    if abs(valor - inteiro_mais_proximo) < TOLERANCIA:
        return str(inteiro_mais_proximo)

    return f"{valor:.6f}".rstrip("0").rstrip(".")


def formatar_tableau(tableau, titulo):
    """Converte um objeto Tableau em uma tabela de texto alinhada."""
    cabecalho = ["Base"] + tableau.nomes_colunas
    rotulos_linhas = tableau.variaveis_basicas + [tableau.nome_objetivo]
    linhas_texto = []

    for rotulo, linha in zip(rotulos_linhas, tableau.linhas):
        valores_formatados = []
        for valor in linha:
            valores_formatados.append(formatar_numero(valor))
        linhas_texto.append([rotulo] + valores_formatados)

    larguras = []
    for indice_coluna in range(len(cabecalho)):
        maior_largura = len(cabecalho[indice_coluna])
        for linha in linhas_texto:
            maior_largura = max(maior_largura, len(linha[indice_coluna]))
        larguras.append(maior_largura)

    linha_cabecalho = " | ".join(
        cabecalho[indice].rjust(larguras[indice])
        for indice in range(len(cabecalho))
    )
    separador = "-+-".join("-" * largura for largura in larguras)

    linhas_formatadas = []
    for linha in linhas_texto:
        linha_formatada = " | ".join(
            linha[indice].rjust(larguras[indice])
            for indice in range(len(linha))
        )
        linhas_formatadas.append(linha_formatada)

    conteudo = [titulo, linha_cabecalho, separador]
    conteudo.extend(linhas_formatadas)
    return "\n".join(conteudo)


def formatar_iteracao(numero, iteracao):
    """Descreve as decisões tomadas em uma iteração do Simplex."""
    return (
        f"Iteração {numero}:\n"
        f"  Entra na base: {iteracao.variavel_que_entra}\n"
        f"  Sai da base: {iteracao.variavel_que_sai}\n"
        f"  Linha pivô: {iteracao.indice_linha_pivo}\n"
        f"  Coluna pivô: {iteracao.indice_coluna_pivo}"
    )


def formatar_solucao(solucao, nome_objetivo="Z"):
    """Monta a conclusão com os valores das variáveis e de Z."""
    valores = []
    for nome, valor in solucao.valores_variaveis.items():
        valores.append(f"{nome} = {formatar_numero(valor)}")

    texto_variaveis = "; ".join(valores)
    if nome_objetivo.startswith("Zart"):
        return (
            "Resultado da Fase I:\n"
            f"{texto_variaveis}.\n"
            f"Zart = {formatar_numero(solucao.valor_objetivo)}."
        )

    return (
        "Solução ótima da Relaxação Linear:\n"
        f"∴ {texto_variaveis}.\n"
        f"Zmax = {formatar_numero(solucao.valor_objetivo)}."
    )


def formatar_resultado_simplex(resultado, mostrar_intermediarios=True):
    """Formata o histórico completo ou resumido da execução do Simplex."""
    partes = []
    quantidade_iteracoes = len(resultado.iteracoes)

    if quantidade_iteracoes == 0:
        partes.append(
            formatar_tableau(
                resultado.tableau_inicial,
                "Tableau T0 (inicial e ótimo)",
            )
        )
    else:
        partes.append(
            formatar_tableau(resultado.tableau_inicial, "Tableau T0 (inicial)")
        )

        if mostrar_intermediarios:
            for numero, iteracao in enumerate(resultado.iteracoes, start=1):
                partes.append(formatar_iteracao(numero, iteracao))

                titulo = f"Tableau T{numero}"
                if numero == quantidade_iteracoes:
                    titulo += " (ótimo)"
                partes.append(formatar_tableau(iteracao.tableau, titulo))
        else:
            partes.append(
                formatar_tableau(
                    resultado.tableau_otimo,
                    f"Tableau T{quantidade_iteracoes} (ótimo)",
                )
            )

    partes.append(
        formatar_solucao(
            resultado.solucao,
            resultado.tableau_otimo.nome_objetivo,
        )
    )
    return "\n\n".join(partes)


def formatar_expressao(coeficientes, nomes_variaveis):
    """Monta uma expressão linear usando coeficientes e nomes de variáveis."""
    termos = []

    for coeficiente, nome in zip(coeficientes, nomes_variaveis):
        if abs(coeficiente) < TOLERANCIA:
            continue

        modulo = abs(coeficiente)
        if abs(modulo - 1.0) < TOLERANCIA:
            termo = nome
        else:
            termo = f"{formatar_numero(modulo)}{nome}"

        if not termos:
            termos.append(f"-{termo}" if coeficiente < 0 else termo)
        elif coeficiente < 0:
            termos.append(f"- {termo}")
        else:
            termos.append(f"+ {termo}")

    if not termos:
        return "0"
    return " ".join(termos)


def formatar_modelo(problema, titulo="Modelo matemático"):
    """Formata a função objetivo e as restrições de um problema."""
    nomes_variaveis = [
        f"x{numero}"
        for numero in range(1, problema.quantidade_variaveis + 1)
    ]
    linhas = [titulo]
    objetivo = formatar_expressao(
        problema.coeficientes_objetivo,
        nomes_variaveis,
    )
    linhas.append(f"max Z = {objetivo}")

    for restricao in problema.restricoes:
        expressao = formatar_expressao(
            restricao.coeficientes,
            nomes_variaveis,
        )
        termo = formatar_numero(restricao.termo_independente)
        linhas.append(f"  {expressao} {restricao.operador} {termo}")

    linhas.append(f"  {', '.join(nomes_variaveis)} >= 0")
    return "\n".join(linhas)


def formatar_modelo_transformado(tableau, titulo="Modelo transformado"):
    """Mostra como as restrições ficaram após adicionar novas variáveis."""
    nomes = tableau.nomes_colunas[:-1]
    linhas = [titulo]

    for linha in tableau.linhas[:-1]:
        expressao = formatar_expressao(linha[:-1], nomes)
        lado_direito = formatar_numero(linha[-1])
        linhas.append(f"  {expressao} = {lado_direito}")

    return "\n".join(linhas)


def formatar_no_branch_bound(no, mostrar_intermediarios=True):
    """Formata o modelo, a Relaxação Linear e a decisão de um nó."""
    partes = [f"========== NÓ {no.numero} =========="]
    if no.numero_pai is None:
        partes.append("Nó raiz")
    else:
        partes.append(f"Nó pai: {no.numero_pai}")

    partes.append(formatar_modelo(no.problema, f"Modelo do nó {no.numero}"))
    resultado = no.resultado_relaxacao

    if resultado.usou_duas_fases:
        fase_um = resultado.resultado_fase_um.resultado_simplex
        partes.append(
            formatar_modelo_transformado(
                fase_um.tableau_inicial,
                "Modelo transformado da Fase I",
            )
        )
        partes.append("FASE I - Zart")
        partes.append(
            formatar_resultado_simplex(fase_um, mostrar_intermediarios)
        )

        if resultado.viavel:
            partes.append("FASE II - Z ORIGINAL")
            partes.append(
                formatar_resultado_simplex(
                    resultado.resultado_simplex,
                    mostrar_intermediarios,
                )
            )
    else:
        partes.append(
            formatar_modelo_transformado(
                resultado.resultado_simplex.tableau_inicial
            )
        )
        partes.append("SIMPLEX DIRETO - Z ORIGINAL")
        partes.append(
            formatar_resultado_simplex(
                resultado.resultado_simplex,
                mostrar_intermediarios,
            )
        )

    if resultado.viavel:
        partes.append(
            f"Limitante Superior: {formatar_numero(no.limitante_superior)}"
        )
    else:
        partes.append("Relaxação Linear inviável.")

    nomes_decisoes = {
        "ramificado": "ramificação",
        "podado_por_inviabilidade": "poda por inviabilidade",
        "podado_por_integralidade": "poda por integralidade",
        "podado_por_limite": "poda por limite",
    }
    decisao = nomes_decisoes.get(no.status, no.status)
    partes.append(f"Decisão: {decisao}\nJustificativa: {no.justificativa}")
    return "\n\n".join(partes)


def formatar_resultado_branch_bound(resultado, mostrar_intermediarios=True):
    """Formata todos os nós e a conclusão inteira do Branch-and-Bound."""
    partes = []
    for no in resultado.nos_explorados:
        partes.append(formatar_no_branch_bound(no, mostrar_intermediarios))

    if resultado.solucao_otima is None:
        partes.append("Nenhuma solução inteira viável foi encontrada.")
        return "\n\n".join(partes)

    valores = []
    for nome, valor in resultado.solucao_otima.valores_variaveis.items():
        valores.append(f"{nome} = {formatar_numero(valor)}")

    partes.append(
        "========== SOLUÇÃO ÓTIMA INTEIRA ==========\n"
        f"∴ {'; '.join(valores)}.\n"
        f"Zmax = {formatar_numero(resultado.valor_otimo)}."
    )
    return "\n\n".join(partes)
