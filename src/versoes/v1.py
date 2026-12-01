"""Memoização dos dois termos da recorrência, com cache novo por chamada.

O dicionário tem consulta e acesso unitários no modelo adotado.
Incluindo a preparação de fib: f(n)=2 se n<=1; 16n-5 se n>=2.
"""


def fib(n: int) -> int:
    if n <= 1:
        return n
    memoria: dict[int, int] = {}
    return _fib_memoria(n, memoria)


def _fib_memoria(n: int, memoria: dict[int, int]) -> int:
    if n <= 1:
        return n
    if n - 1 in memoria:
        anterior = memoria[n - 1]
    else:
        anterior = _fib_memoria(n - 1, memoria)
        memoria[n - 1] = anterior
    if n - 2 in memoria:
        penultimo = memoria[n - 2]
    else:
        penultimo = _fib_memoria(n - 2, memoria)
        memoria[n - 2] = penultimo
    return anterior + penultimo


contagem: int = 0


def _fib_memoria_contado(n: int, memoria: dict[int, int]) -> int:
    global contagem
    if n <= 1:
        contagem += 2  # comparação e return
        return n
    contagem += 1
    contagem += 2  # subtração e consulta ao dicionário
    if n - 1 in memoria:
        anterior = memoria[n - 1]
        contagem += 3  # subtração, acesso e atribuição
    else:
        anterior = _fib_memoria_contado(n - 1, memoria)
        contagem += 3  # subtração, chamada e atribuição
        memoria[n - 1] = anterior
        contagem += 3  # subtração, acesso e atribuição
    contagem += 2
    if n - 2 in memoria:
        penultimo = memoria[n - 2]
        contagem += 3
    else:
        penultimo = _fib_memoria_contado(n - 2, memoria)
        contagem += 3
        memoria[n - 2] = penultimo
        contagem += 3
    contagem += 2  # soma e return
    return anterior + penultimo


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    contagem += 1
    memoria: dict[int, int] = {}
    contagem += 1  # dicionário vazio: zero entradas; atribuição: 1
    contagem += 2  # chamada do auxiliar e return
    return _fib_memoria_contado(n, memoria)


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    """Auxiliar: T(2)=23, T(n)=T(n-1)+16; preparação custa 4."""
    return 2 if n <= 1 else 16 * n - 5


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
    if n <= 1:
        no.result = n
        return n
    no.left, no.right = NodeFib(n - 1), NodeFib(n - 2)
    if n - 1 in memoria:
        anterior = memoria[n - 1]
        no.left.result = anterior
    else:
        anterior = _fib_memoria_registrado_three(n - 1, memoria, no.left)
        memoria[n - 1] = anterior
    if n - 2 in memoria:
        penultimo = memoria[n - 2]
        no.right.result = penultimo
    else:
        penultimo = _fib_memoria_registrado_three(n - 2, memoria, no.right)
        memoria[n - 2] = penultimo
    no.result = anterior + penultimo
    return no.result
