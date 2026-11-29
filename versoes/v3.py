def fib(n: int) -> int:
    if n <= 1:
        return n
    f = [0] * (n + 1)
    f[1] = 1
    i = 2
    while i <= n:
        f[i] = f[i - 1] + f[i - 2]
        i += 1
    return f[n]


contagem: int = 0


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    contagem += 1
    f = [0] * (n + 1)
    contagem += 2 + (n + 1)
    f[1] = 1
    contagem += 2
    i = 2
    contagem += 1
    while i <= n:
        contagem += 1
        f[i] = f[i - 1] + f[i - 2]
        contagem += 7
        i += 1
        contagem += 1
    contagem += 1
    contagem += 2
    return f[n]


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    return 2 if n <= 1 else 10 * n + 1
