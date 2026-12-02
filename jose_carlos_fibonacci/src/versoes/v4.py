"""v4 — tabulação (programação dinâmica bottom-up).

Parte da v3: o mesmo vetor memo[k] = F(k), mas preenchido em ordem crescente
por um laço, sem recursão.  Somem as chamadas, os testes "já calculado?" e a
pilha Θ(n).  Tempo Θ(n), espaço Θ(n) (vetor).

Custos:  for i in range(a, b) = init 1 + (b − a + 1) testes + (b − a) incrementos.
    f(0) = f(1) = 2,  f(n) = 9n + 2  (n >= 2)
"""

NOME = "v4"
TITULO = "Tabulação bottom-up"
CLASSE_TEMPO = "Θ(n)"
CLASSE_ESPACO = "Θ(n)"
RECURSIVA = False
N_MAXIMO = 10**6


def fib(n: int) -> int:
    if n <= 1:
        return n
    tabela = [0] * (n + 1)
    tabela[1] = 1
    for i in range(2, n + 1):
        tabela[i] = tabela[i - 1] + tabela[i - 2]
    return tabela[n]


def fib_contado(n: int) -> tuple[int, int]:
    c = 1                                    # n <= 1
    if n <= 1:
        return n, c + 1
    tabela = [0] * (n + 1); c += 1 + (n + 1) + 1
    tabela[1] = 1; c += 1
    c += 1 + 1                               # n + 1 e inicialização de i
    for i in range(2, n + 1):
        c += 1                               # teste que entra
        tabela[i] = tabela[i - 1] + tabela[i - 2]; c += 6
        c += 1                               # incremento
    c += 1                                   # teste que sai
    c += 2                                   # return + tabela[n]
    return tabela[n], c


def f(n: int) -> int:
    return 2 if n <= 1 else 9 * n + 2
