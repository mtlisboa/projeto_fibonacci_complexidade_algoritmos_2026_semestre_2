def fib(n: int) -> int:
    if n <= 1:
        return n
    if n == 2:
        return 1
    return fib(n - 1) + fib(n - 2)


contagem: int = 0


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    if n == 2:
        contagem += 3
        return 1
    contagem += 8
    return _fib_contado(n - 1) + _fib_contado(n - 2)


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def _F(n: int) -> int:
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def f(n: int) -> int:
    if n <= 1:
        return 2
    return 10 * _F(n) + _F(n - 1) - 8
