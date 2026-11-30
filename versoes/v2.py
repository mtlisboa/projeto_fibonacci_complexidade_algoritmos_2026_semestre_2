def fib(n: int) -> int:
    if n <= 1:
        return n
    if n == 2:
        return 1
    return 2 * fib(n - 2) + fib(n - 3)


contagem: int = 0


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    if n == 2:
        contagem += 3
        return 1
    contagem += 9
    return 2 * _fib_contado(n - 2) + _fib_contado(n - 3)


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    T = [2, 2, 3]
    for k in range(3, n + 1):
        T.append(T[k - 2] + T[k - 3] + 9)
    return T[n]
