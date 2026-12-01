"""Centraliza a memoização da v1 no resultado de cada chamada recursiva.

A v3 continua essa programação dinâmica usando um vetor iterativo.
Incluindo a preparação de fib: f(n)=2 se n<=1; 14n-7 se n>=2.
"""


def fib(n: int) -> int:
    if n <= 1:
        return n
    memoria: dict[int, int] = {}
    return _fib_memoria(n, memoria)


def _fib_memoria(n: int, memoria: dict[int, int]) -> int:
    if n in memoria:
        return memoria[n]
    if n <= 1:
        return n
    memoria[n] = _fib_memoria(n - 1, memoria) + _fib_memoria(n - 2, memoria)
    return memoria[n]


contagem: int = 0


def _fib_memoria_contado(n: int, memoria: dict[int, int]) -> int:
    global contagem
    contagem += 1  # consulta ao dicionário
    if n in memoria:
        contagem += 2  # acesso e return
        return memoria[n]
    if n <= 1:
        contagem += 2  # comparação e return
        return n
    contagem += 1
    memoria[n] = _fib_memoria_contado(n - 1, memoria) + _fib_memoria_contado(n - 2, memoria)
    # Duas subtrações, duas chamadas, soma, acesso e atribuição.
    contagem += 7
    contagem += 2  # acesso e return
    return memoria[n]


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    contagem += 1
    memoria: dict[int, int] = {}
    contagem += 1
    contagem += 2  # chamada do auxiliar e return
    return _fib_memoria_contado(n, memoria)


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    """Auxiliar: T(2)=17, T(n)=T(n-1)+14; preparação custa 4."""
    return 2 if n <= 1 else 14 * n - 7


from src.libs.arvore_estructure import NodeFib


def fib_registrado_three(n: int, no: NodeFib) -> int:
    """Espelho de fib com cache novo; resultados em cache viram folhas."""
    no.value = n
    no.left = no.right = None
    if n <= 1:
        no.result = n
        return n
    memoria: dict[int, int] = {}
    return _fib_memoria_registrado_three(n, memoria, no)


def _fib_memoria_registrado_three(n: int, memoria: dict[int, int], no: NodeFib) -> int:
    if n in memoria:
        no.result = memoria[n]
        return memoria[n]
    if n <= 1:
        no.result = n
        return n
    no.left, no.right = NodeFib(n - 1), NodeFib(n - 2)
    memoria[n] = (_fib_memoria_registrado_three(n - 1, memoria, no.left)
                  + _fib_memoria_registrado_three(n - 2, memoria, no.right))
    no.result = memoria[n]
    return memoria[n]
