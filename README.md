# Pesquisa Operacional com Simplex e Branch-and-Bound

Implementação manual, em Python, de um solucionador para problemas de Programação Inteira de maximização. O programa lê o modelo de um arquivo TXT, resolve as Relaxações Lineares com o Método Simplex e utiliza Branch-and-Bound para encontrar uma solução ótima inteira.

O projeto não utiliza bibliotecas de otimização. Os tableaux, pivoteamentos, as duas fases e a árvore de busca foram implementados com recursos nativos do Python.

## Funcionalidades

- leitura e validação do arquivo de entrada;
- restrições dos tipos `<=` e `>=`;
- construção do tableau inicial;
- Método Simplex;
- Método das Duas Fases com objetivo artificial `Zart`;
- solução da Relaxação Linear de cada nó;
- Branch-and-Bound com numeração dos nós;
- poda por inviabilidade, integralidade e limite;
- exibição completa ou resumida dos tableaux;
- testes automatizados com `unittest`.

## Requisitos

- Python 3.10 ou mais recente.

Não é necessário instalar pacotes externos.

## Formato do arquivo TXT

A primeira linha contém os coeficientes da função objetivo. Cada linha seguinte contém os coeficientes de uma restrição, o operador e o lado direito.

```text
5 4 3
2 1 3 <= 18
1 2 1 >= 10
3 1 2 <= 15
```

Esse arquivo representa:

```text
max Z = 5x1 + 4x2 + 3x3

2x1 + x2 + 3x3 <= 18
x1 + 2x2 + x3 >= 10
3x1 + x2 + 2x3 <= 15
```

As condições de integralidade e não negatividade não devem ser escritas no TXT. Todas as variáveis de decisão são tratadas como inteiras e não negativas.

## Execução

No terminal, dentro da pasta do projeto:

```powershell
python main.py exemplos\problema_exemplo.txt
```

Para mostrar somente o tableau inicial e o ótimo de cada fase ou nó:

```powershell
python main.py exemplos\problema_exemplo.txt --resumido
```

## Exemplos

O diretório `exemplos` contém três tipos de entrada:

- `problema_exemplo.txt`: exemplo original da atividade;
- `problema_fracionario.txt`: cria uma árvore com ramificações;
- `problema_inviavel.txt`: demonstra a detecção de inviabilidade.

Para visualizar uma árvore com vários nós:

```powershell
python main.py exemplos\problema_fracionario.txt --resumido
```

## Testes

Execute toda a suíte com:

```powershell
python -m unittest discover -s testes -p "teste_*.py" -v
```

## Organização

```text
main.py          entrada do programa
leitura.py       leitura e validação do TXT
modelos.py       representação do problema e das restrições
tableau.py       construção e pivoteamento dos tableaux
simplex.py       decisões e iterações do Simplex
duas_fases.py    preparação e execução das Fases I e II
relaxacao.py     escolha entre Simplex direto e Duas Fases
branch_bound.py  criação, exploração e poda dos nós
exibicao.py      formatação dos modelos, tableaux e resultados
testes/          testes automatizados
exemplos/        arquivos de entrada e demonstrações
```

## Fluxo do programa

```text
arquivo TXT
    ↓
leitura e validação
    ↓
nó raiz do Branch-and-Bound
    ↓
Relaxação Linear
    ↓
Simplex direto ou Duas Fases
    ↓
poda ou ramificação
    ↓
solução ótima inteira
```

## Escopo

O programa foi desenvolvido para problemas com as seguintes características:

- função objetivo de maximização;
- restrições `<=` e `>=`;
- variáveis inteiras e não negativas;
- solução ótima inteira única, conforme o enunciado da atividade.
