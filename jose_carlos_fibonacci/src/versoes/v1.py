"""v1 — memoização com lista de pares (k, F(k)) e busca sequencial do início.

Parte da v0: mesma recursão, mas antes de expandir fib(k) procura k na memória;
cada F(k) passa a ser calculado uma única vez.  Troca de estratégia nº 1
(programação dinâmica top-down).  Tempo Θ(n²), espaço Θ(n).

Custos (modelo unitário, docs/relatorio.md §3.2):
    _buscar acha k na posição p (0-based): 4p + 8;  falha com s itens: 4s + 5
    _fib: folha 2; miss 12 + busca; hit 5 + busca
    f(0) = f(1) = 5,  f(2) = 24,  f(n) = 2n² + 16n − 23  (n >= 3)
"""

NOME = "v1"
TITULO = "Memoização (lista de pares, busca do início)"
CLASSE_TEMPO = "Θ(n²)"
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
    tamanho = len(memo)
    i = 0
    while i < tamanho:
        if memo[i][0] == k:
            return memo[i][1]
        i += 1
    return None


def fib_contado(n: int) -> tuple[int, int]:
    c = 0

    def buscar(memo, k):
        nonlocal c
        tamanho = len(memo); c += 2          # len + atribuição
        i = 0; c += 1
        while True:
            c += 1                           # teste do laço
            if not i < tamanho:
                break
            c += 2                           # memo[i][0] (matriz) + comparação
            if memo[i][0] == k:
                c += 2                       # return + memo[i][1]
                return memo[i][1]
            i += 1; c += 1
        c += 1                               # return None
        return None

    def rec(n, memo):
        nonlocal c
        c += 1                               # n <= 1
        if n <= 1:
            c += 1
            return n
        c += 2                               # atribuição + chamada de _buscar
        valor = buscar(memo, n)
        c += 1                               # valor is not None
        if valor is not None:
            c += 1
            return valor
        c += 6                               # 2 subtrações, 2 chamadas, soma, atribuição
        valor = rec(n - 1, memo) + rec(n - 2, memo)
        memo.append((n, valor)); c += 1      # escrita no fim do vetor
        c += 1                               # return
        return valor

    memo = []; c += 1
    c += 2                                   # return + chamada
    return rec(n, memo), c


def f(n: int) -> int:
    if n <= 1:
        return 5
    if n == 2:
        return 24
    return 2 * n * n + 16 * n - 23
