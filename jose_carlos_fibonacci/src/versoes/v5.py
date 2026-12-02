"""v5 — iteração com dois termos: espaço O(1).

Parte da v4: a iteração i só lê tabela[i−1] e tabela[i−2], então o vetor é
trocado por duas variáveis (a, b) = (F(i−2), F(i−1)) → (F(i−1), F(i)).
Somem a alocação Θ(n) e os acessos ao vetor.  Tempo Θ(n), espaço Θ(1)
(em número de variáveis; em bits, F(n) ocupa Θ(n) bits).

Custos: a, b = b, a + b = 2 atribuições + 1 soma = 3.
    f(0) = f(1) = 2,  f(n) = 5n + 2  (n >= 2)
"""

NOME = "v5"
TITULO = "Iterativa com dois termos (espaço O(1))"
CLASSE_TEMPO = "Θ(n)"
CLASSE_ESPACO = "Θ(1)"
RECURSIVA = False
N_MAXIMO = 10**6


def fib(n: int) -> int:
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def fib_contado(n: int) -> tuple[int, int]:
    c = 1
    if n <= 1:
        return n, c + 1
    a, b = 0, 1; c += 2
    c += 1 + 1                               # n + 1 e inicialização
    for _ in range(2, n + 1):
        c += 1                               # teste que entra
        a, b = b, a + b; c += 3
        c += 1                               # incremento
    c += 1                                   # teste que sai
    c += 1                                   # return
    return b, c


def f(n: int) -> int:
    return 2 if n <= 1 else 5 * n + 2
