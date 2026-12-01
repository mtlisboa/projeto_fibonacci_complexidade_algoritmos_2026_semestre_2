"""Refina a v1: reutiliza a posicao encontrada, eliminando a segunda busca.

Memoria nova por chamada, busca sequencial real e custo Theta(n^2).
Custo: 2 se n<=1; 47 se n=2; 2n^2 + 26n - 17 se n>=3.
"""
from src.libs.arvore_estructure import NodeFib


def fib(n: int) -> int:
    if n <= 1:
        return n
    memoria: list[tuple[int, int]] = []
    return _fib_memoria(n, memoria)


def _buscar_indice(alvo: int, memoria: list[tuple[int, int]]) -> int:
    """Busca linear: devolve a posicao do par ou -1 quando nao encontrado."""
    tamanho = len(memoria)
    i = 0
    while i < tamanho:
        if memoria[i][0] == alvo:
            return i
        i += 1
    return -1


def _fib_memoria(n: int, memoria: list[tuple[int, int]]) -> int:
    if n <= 1:
        return n
    indice = _buscar_indice(n - 1, memoria)
    if indice >= 0:
        anterior = memoria[indice][1]
    else:
        anterior = _fib_memoria(n - 1, memoria)
        memoria.append((n - 1, anterior))
    indice = _buscar_indice(n - 2, memoria)
    if indice >= 0:
        penultimo = memoria[indice][1]
    else:
        penultimo = _fib_memoria(n - 2, memoria)
        memoria.append((n - 2, penultimo))
    return anterior + penultimo


contagem: int = 0


def _buscar_indice_contado(alvo: int, memoria: list[tuple[int, int]]) -> int:
    global contagem
    tamanho = len(memoria)
    contagem += 2  # len (custo 1) e atribuicao
    i = 0
    contagem += 1
    while i < tamanho:
        contagem += 1
        contagem += 2  # acesso ao par (regra de matriz) e comparacao
        if memoria[i][0] == alvo:
            contagem += 1  # return
            return i
        i += 1
        contagem += 1
    contagem += 2  # ultimo teste e return
    return -1


def _fib_memoria_contado(n: int, memoria: list[tuple[int, int]]) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    contagem += 1  # teste inicial
    indice = _buscar_indice_contado(n - 1, memoria)
    contagem += 4  # subtracao, chamada, atribuicao e comparacao
    if indice >= 0:
        anterior = memoria[indice][1]
        contagem += 2  # acesso e atribuicao
    else:
        anterior = _fib_memoria_contado(n - 1, memoria)
        contagem += 3  # subtracao, chamada e atribuicao
        memoria.append((n - 1, anterior))
        contagem += 4  # subtracao, duas escritas no par e append
    indice = _buscar_indice_contado(n - 2, memoria)
    contagem += 4  # subtracao, chamada, atribuicao e comparacao
    if indice >= 0:
        penultimo = memoria[indice][1]
        contagem += 2  # acesso e atribuicao
    else:
        penultimo = _fib_memoria_contado(n - 2, memoria)
        contagem += 3  # subtracao, chamada e atribuicao
        memoria.append((n - 2, penultimo))
        contagem += 4  # subtracao, duas escritas no par e append
    contagem += 2  # soma e return
    return anterior + penultimo


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    contagem += 1
    memoria: list[tuple[int, int]] = []
    contagem += 1  # lista vazia e atribuicao, como na preparacao anterior
    contagem += 2  # chamada do auxiliar e return
    return _fib_memoria_contado(n, memoria)


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    """Custo exato, incluindo buscas, armazenamento e preparacao de fib."""
    if n <= 1:
        return 2
    if n == 2:
        return 47
    return 2 * n * n + 26 * n - 17


def fib_registrado_three(n: int, no: NodeFib) -> int:
    """Espelho de fib; consultas a valores ja calculados ficam como folhas."""
    no.value = n
    no.left = no.right = None
    if n <= 1:
        no.result = n
        return n
    memoria: list[tuple[int, int]] = []
    return _fib_memoria_registrado_three(n, memoria, no)


def _fib_memoria_registrado_three(
    n: int, memoria: list[tuple[int, int]], no: NodeFib
) -> int:
    no.left = no.right = None
    if n <= 1:
        no.result = n
        return n
    no.left, no.right = NodeFib(n - 1), NodeFib(n - 2)
    indice = _buscar_indice(n - 1, memoria)
    if indice >= 0:
        anterior = memoria[indice][1]
        no.left.result = anterior
    else:
        anterior = _fib_memoria_registrado_three(n - 1, memoria, no.left)
        memoria.append((n - 1, anterior))
    indice = _buscar_indice(n - 2, memoria)
    if indice >= 0:
        penultimo = memoria[indice][1]
        no.right.result = penultimo
    else:
        penultimo = _fib_memoria_registrado_three(n - 2, memoria, no.right)
        memoria.append((n - 2, penultimo))
    no.result = anterior + penultimo
    return no.result
