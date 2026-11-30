def fib(n: int) -> int:
    a = 0
    b = 1
    m = n // 2
    i = 0
    while i < m:
        a = a + b
        b = a + b
        i += 1
    if n % 2 == 0:
        return a
    return b


contagem: int = 0


def _fib_contado(n: int) -> int:
    global contagem
    a = 0
    contagem += 1
    b = 1
    contagem += 1
    m = n // 2
    contagem += 2
    i = 0
    contagem += 1
    while i < m:
        contagem += 1
        a = a + b
        contagem += 2
        b = a + b
        contagem += 2
        i += 1
        contagem += 1
    contagem += 1
    if n % 2 == 0:
        contagem += 3
        return a
    contagem += 3
    return b


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    return 6 * (n // 2) + 9
