"""Memoização com acesso direto: a posição k do vetor guarda F(k).

Parte da v2: as chaves da memória são sempre 0, 1, ..., n, então a posição de
F(k) já é k e a busca sequencial deixa de ser necessária. O valor -1 marca
"ainda não calculado". A recursão e a ordem de cálculo são as mesmas da v2.
Incluindo a preparação de fib: f(n)=2 se n<=1; 19n-5 se n>=2.
"""

from src.libs.arvore_estructure import NodeFib


def fib(n: int) -> int:
    if n <= 1:
        return n
    memoria = [-1] * (n + 1)
    return _fib_memoria(n, memoria)


def _fib_memoria(n: int, memoria: list[int]) -> int:
    if n <= 1:
        return n
    if memoria[n - 1] >= 0:
        anterior = memoria[n - 1]
    else:
        anterior = _fib_memoria(n - 1, memoria)
        memoria[n - 1] = anterior
    if memoria[n - 2] >= 0:
        penultimo = memoria[n - 2]
    else:
        penultimo = _fib_memoria(n - 2, memoria)
        memoria[n - 2] = penultimo
    return anterior + penultimo


contagem: int = 0


def _fib_memoria_contado(n: int, memoria: list[int]) -> int:
    global contagem
    if n <= 1:
        contagem += 2  # comparação e return
        return n
    contagem += 1  # teste inicial
    contagem += 3  # subtração, acesso e comparação
    if memoria[n - 1] >= 0:
        anterior = memoria[n - 1]
        contagem += 3  # subtração, acesso e atribuição
    else:
        anterior = _fib_memoria_contado(n - 1, memoria)
        contagem += 3  # subtração, chamada e atribuição
        memoria[n - 1] = anterior
        contagem += 3  # subtração, acesso e atribuição
    contagem += 3  # subtração, acesso e comparação
    if memoria[n - 2] >= 0:
        penultimo = memoria[n - 2]
        contagem += 3  # subtração, acesso e atribuição
    else:
        penultimo = _fib_memoria_contado(n - 2, memoria)
        contagem += 3  # subtração, chamada e atribuição
        memoria[n - 2] = penultimo
        contagem += 3  # subtração, acesso e atribuição
    contagem += 2  # soma e return
    return anterior + penultimo


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    contagem += 1
    memoria = [-1] * (n + 1)
    contagem += 2 + (n + 1)  # atribuição, n + 1 e uma escrita por posição (como na v4)
    contagem += 2  # chamada do auxiliar e return
    return _fib_memoria_contado(n, memoria)


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    """Auxiliar: T(2)=25, T(n)=T(n-1)+18; preparação custa n+6."""
    return 2 if n <= 1 else 19 * n - 5


def fib_registrado_three(n: int, no: NodeFib) -> int:
    """Espelho de fib; consultas a valores já calculados ficam como folhas."""
    no.value = n
    no.left = no.right = None
    if n <= 1:
        no.result = n
        return n
    memoria = [-1] * (n + 1)
    return _fib_memoria_registrado_three(n, memoria, no)


def _fib_memoria_registrado_three(n: int, memoria: list[int], no: NodeFib) -> int:
    no.left = no.right = None
    if n <= 1:
        no.result = n
        return n
    no.left, no.right = NodeFib(n - 1), NodeFib(n - 2)
    if memoria[n - 1] >= 0:
        anterior = memoria[n - 1]
        no.left.result = anterior
    else:
        anterior = _fib_memoria_registrado_three(n - 1, memoria, no.left)
        memoria[n - 1] = anterior
    if memoria[n - 2] >= 0:
        penultimo = memoria[n - 2]
        no.right.result = penultimo
    else:
        penultimo = _fib_memoria_registrado_three(n - 2, memoria, no.right)
        memoria[n - 2] = penultimo
    no.result = anterior + penultimo
    return no.result
