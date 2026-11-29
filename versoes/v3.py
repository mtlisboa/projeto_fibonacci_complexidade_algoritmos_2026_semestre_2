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


def contar(n: int) -> tuple[int, int]:
    c = 1
    if n <= 1:
        c += 1
        return n, c
    f = [0] * (n + 1); c += 2
    f[1] = 1; c += 2
    i = 2; c += 1
    while True:
        c += 1
        if not i <= n:
            break
        f[i] = f[i - 1] + f[i - 2]; c += 7
        i += 1; c += 1
    c += 2
    return f[n], c


def f(n: int) -> int:
    return 2 if n <= 1 else 9 * n
