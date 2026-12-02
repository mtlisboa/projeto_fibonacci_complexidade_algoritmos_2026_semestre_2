"""Memoização com acesso direto: fib tem tempo Θ(n), espaço auxiliar Θ(n).

Modelo unitário, n >= 0. O vetor é criado uma vez, em Θ(n), e as consultas
custam Θ(1). Há Θ(n) chamadas com trabalho constante em cada uma.
O auxiliar custa A(2) = 25 e A(n) = A(n-1) + 18; a preparação custa n+6.
Assim, f(n) = 19n - 5 para n >= 2, e 2 nos casos base.
Vetor e pilha têm Θ(n) posições cada, não espaço constante.
"""

from src.libs.arvore_estructure import NodeFib


def fib(n: int) -> int:
    if n <= 1:
        return n
    memoria: list[int] = [-1] * (n + 1)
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
        contagem += 2
        return n
    contagem += 1  # teste inicial
    contagem += 3  # subtracao, acesso e comparacao
    if memoria[n - 1] >= 0:
        anterior = memoria[n - 1]
        contagem += 3  # subtracao, acesso e atribuicao
    else:
        anterior = _fib_memoria_contado(n - 1, memoria)
        contagem += 3  # subtracao, chamada e atribuicao
        memoria[n - 1] = anterior
        contagem += 3  # subtracao, acesso e atribuicao
    contagem += 3  # subtracao, acesso e comparacao
    if memoria[n - 2] >= 0:
        penultimo = memoria[n - 2]
        contagem += 3  # subtracao, acesso e atribuicao
    else:
        penultimo = _fib_memoria_contado(n - 2, memoria)
        contagem += 3  # subtracao, chamada e atribuicao
        memoria[n - 2] = penultimo
        contagem += 3  # subtracao, acesso e atribuicao
    contagem += 2  # soma e return
    return anterior + penultimo


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    contagem += 1
    memoria: list[int] = [-1] * (n + 1)
    contagem += 2 + (n + 1)  # atribuicao, n + 1 e uma escrita por posicao
    contagem += 2  # chamada do auxiliar e return
    return _fib_memoria_contado(n, memoria)


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    """Custo exato: auxiliar T(2)=25, T(n)=T(n-1)+18; preparacao de fib custa n+6."""
    return 2 if n <= 1 else 19 * n - 5


def fib_registrado_three(n: int, no: NodeFib) -> int:
    """Espelho de fib; consultas a valores ja calculados ficam como folhas."""
    no.value = n
    no.left = no.right = None
    if n <= 1:
        no.result = n
        return n
    memoria: list[int] = [-1] * (n + 1)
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
