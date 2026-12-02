"""Classes usadas para representar o problema dentro do programa."""


class Restricao:
    """Representa uma única restrição do modelo matemático."""

    def __init__(self, coeficientes, operador, termo_independente):
        # Cria uma nova lista para proteger os dados internos da restrição.
        self.coeficientes = list(coeficientes)
        self.operador = operador
        self.termo_independente = termo_independente


class ProblemaLinear:
    """Agrupa a função objetivo e todas as restrições do problema."""

    def __init__(self, coeficientes_objetivo, restricoes):
        # As cópias evitam que listas externas alterem o problema por acidente.
        self.coeficientes_objetivo = list(coeficientes_objetivo)
        self.restricoes = list(restricoes)
        self.quantidade_variaveis = len(self.coeficientes_objetivo)
