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


def contar(n: int) -> tuple[int, int]:
    k = 0
    a = 0; k += 1
    b = 1; k += 1
    bit = 1; k += 1
    while True:
        k += 1
        if not bit <= n:
            break
        bit = bit * 2; k += 2
    bit = bit // 2; k += 2
    while True:
        k += 1
        if not bit > 0:
            break
        c = a * (2 * b - a); k += 4
        d = a * a + b * b; k += 4
        k += 1
        if n & bit:
            a = d; k += 1
            b = c + d; k += 2
        else:
            a = c; k += 1
            b = d; k += 1
        bit = bit // 2; k += 2
    k += 1
    return a, k


def f(n: int) -> int:
    L = n.bit_length()
    P = bin(n).count("1")
    return 17 * L + P + 8


def f_pior(n: int) -> int:
    return 18 * n.bit_length() + 8
