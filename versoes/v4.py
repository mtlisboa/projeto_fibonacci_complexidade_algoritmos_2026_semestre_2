def fib(n: int) -> int:
    if n <= 1:
        return n
    a = 0
    b = 1
    i = 2
    while i <= n:
        c = a + b
        a = b
        b = c
        i += 1
    return b


def contar(n: int) -> tuple[int, int]:
    k = 1
    if n <= 1:
        k += 1
        return n, k
    a = 0; k += 1
    b = 1; k += 1
    i = 2; k += 1
    while True:
        k += 1
        if not i <= n:
            break
        c = a + b; k += 2
        a = b; k += 1
        b = c; k += 1
        i += 1; k += 1
    k += 1
    return b, k


def f(n: int) -> int:
    return 2 if n <= 1 else 6 * n
