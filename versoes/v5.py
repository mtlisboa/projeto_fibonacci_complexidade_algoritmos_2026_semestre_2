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


def contar(n: int) -> tuple[int, int]:
    k = 0
    a = 0; k += 1
    b = 1; k += 1
    m = n // 2; k += 2
    i = 0; k += 1
    while True:
        k += 1
        if not i < m:
            break
        a = a + b; k += 2
        b = a + b; k += 2
        i += 1; k += 1
    k += 3
    if n % 2 == 0:
        return a, k
    return b, k


def f(n: int) -> int:
    return 6 * (n // 2) + 9
