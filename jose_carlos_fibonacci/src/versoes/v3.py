"""v3 — memoização com acesso direto por índice (memo[k] = F(k)).

Parte da v2: a lista de pares vira um vetor de n+1 posições indexado pelo
próprio k, então a busca some (consulta em 1 acesso).  Tempo Θ(n), espaço Θ(n).

Custos: alocar [None]*(n+1) custa n+1 (uma escrita por célula).
    _fib: folha 2; miss 11; hit 5
    f(n) = n + 7 (n <= 1),  f(2) = 22,  f(n) = 17n − 15  (n >= 3)
"""

NOME = "v3"
TITULO = "Memoização com acesso direto por índice"
CLASSE_TEMPO = "Θ(n)"
CLASSE_ESPACO = "Θ(n)"
RECURSIVA = True
N_MAXIMO = 3000


def fib(n: int) -> int:
    memo = [None] * (n + 1)
    return _fib(n, memo)


def _fib(n: int, memo: list) -> int:
    if n <= 1:
        return n
    if memo[n] is not None:
        return memo[n]
    valor = _fib(n - 1, memo) + _fib(n - 2, memo)
    memo[n] = valor
    return valor


def fib_contado(n: int) -> tuple[int, int]:
    c = 0

    def rec(n, memo):
        nonlocal c
        c += 1
        if n <= 1:
            c += 1
            return n
        c += 2                               # memo[n] + comparação
        if memo[n] is not None:
            c += 2                           # return + memo[n]
            return memo[n]
        c += 6
        valor = rec(n - 1, memo) + rec(n - 2, memo)
        memo[n] = valor; c += 1
        c += 1
        return valor

    memo = [None] * (n + 1); c += 1 + (n + 1) + 1   # soma, alocação, atribuição
    c += 2
    return rec(n, memo), c


def f(n: int) -> int:
    if n <= 1:
        return n + 7
    if n == 2:
        return 22
    return 17 * n - 15
