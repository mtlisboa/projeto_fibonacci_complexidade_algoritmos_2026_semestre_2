"""v2 — memoização com busca do FIM para o início (otimização da busca).

Parte da v1; só muda _buscar.  Como as entradas são anexadas em ordem crescente
de k ([2, 3, …, k−1] quando fib(k) consulta k−2), o valor procurado é sempre o
penúltimo da lista: a busca reversa o acha em 2 passos em vez de k−3.
A busca continua exaustiva (falha só depois de olhar tudo), então a saída é a
mesma para qualquer conteúdo da memória.  Tempo Θ(n), espaço Θ(n).

Custos: acha a d posições do fim: 4d + 8;  falha com s itens: 4s + 5
    f(0) = f(1) = 5,  f(2) = 24,  f(n) = 34n − 59  (n >= 3)
    f₁(n) − f₂(n) = 2(n − 3)(n − 6): igual em n = 3 e 6, v2 pior em n = 4, 5,
    melhor para todo n >= 7.
"""

NOME = "v2"
TITULO = "Memoização com busca reversa"
CLASSE_TEMPO = "Θ(n)"
CLASSE_ESPACO = "Θ(n)"
RECURSIVA = True
N_MAXIMO = 3000


def fib(n: int) -> int:
    memo = []
    return _fib(n, memo)


def _fib(n: int, memo: list) -> int:
    if n <= 1:
        return n
    valor = _buscar(memo, n)
    if valor is not None:
        return valor
    valor = _fib(n - 1, memo) + _fib(n - 2, memo)
    memo.append((n, valor))
    return valor


def _buscar(memo: list, k: int):
    i = len(memo) - 1
    while i >= 0:
        if memo[i][0] == k:
            return memo[i][1]
        i -= 1
    return None


def fib_contado(n: int) -> tuple[int, int]:
    c = 0

    def buscar(memo, k):
        nonlocal c
        i = len(memo) - 1; c += 3            # len + subtração + atribuição
        while True:
            c += 1                           # teste do laço
            if not i >= 0:
                break
            c += 2                           # memo[i][0] + comparação
            if memo[i][0] == k:
                c += 2
                return memo[i][1]
            i -= 1; c += 1
        c += 1
        return None

    def rec(n, memo):
        nonlocal c
        c += 1
        if n <= 1:
            c += 1
            return n
        c += 2
        valor = buscar(memo, n)
        c += 1
        if valor is not None:
            c += 1
            return valor
        c += 6
        valor = rec(n - 1, memo) + rec(n - 2, memo)
        memo.append((n, valor)); c += 1
        c += 1
        return valor

    memo = []; c += 1
    c += 2
    return rec(n, memo), c


def f(n: int) -> int:
    if n <= 1:
        return 5
    if n == 2:
        return 24
    return 34 * n - 59
