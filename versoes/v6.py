def fib(n: int) -> int:
    a = 0
    b = 1
    bit = 1
    while bit <= n:
        bit = bit * 2
    bit = bit // 2
    while bit > 0:
        c = a * (2 * b - a)
        d = a * a + b * b
        if n & bit:
            a = d
            b = c + d
        else:
            a = c
            b = d
        bit = bit // 2
    return a


contagem: int = 0


def _fib_contado(n: int) -> int:
    global contagem
    a = 0
    contagem += 1
    b = 1
    contagem += 1
    bit = 1
    contagem += 1
    while bit <= n:
        contagem += 1
        bit = bit * 2
        contagem += 2
    contagem += 1
    bit = bit // 2
    contagem += 2
    while bit > 0:
        contagem += 1
        c = a * (2 * b - a)
        contagem += 4
        d = a * a + b * b
        contagem += 4
        contagem += 1
        if n & bit:
            a = d
            contagem += 1
            b = c + d
            contagem += 2
        else:
            a = c
            contagem += 1
            b = d
            contagem += 1
        bit = bit // 2
        contagem += 2
    contagem += 1
    contagem += 1
    return a


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    L = n.bit_length()
    P = bin(n).count("1")
    return 17 * L + P + 8


def f_pior(n: int) -> int:
    return 18 * n.bit_length() + 8
