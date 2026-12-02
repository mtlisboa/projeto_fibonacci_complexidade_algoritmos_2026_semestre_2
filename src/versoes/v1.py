
"""Memoização em lista com buscas repetidas: fib tem tempo Θ(n²), espaço Θ(n).

Modelo unitário, n >= 0 e cache novo a cada chamada. Para n >= 2, há n+1
chamadas ao auxiliar e 3n-4 buscas. As buscas sequenciais na volta da recursão
somam Θ(1 + 2 + ... + n), apesar de cada termo ser calculado uma única vez.
f(0) = f(1) = 2; f(2) = 45; f(n) = 4n² + 27n - 33 para n >= 3.
Lista e pilha usam Θ(n) posições; o custo de append é amortizado constante.
"""

from src.libs.arvore_estructure import NodeFib


def fib(n: int) -> int:
    if n <= 1:
        return n
    memoria: list[tuple[int, int]] = []
    return _fib_memoria(n, memoria)


def _buscar_indice(alvo: int, memoria: list[tuple[int, int]]) -> int:
    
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
    if _buscar_indice(n - 1, memoria) >= 0:
        anterior = memoria[_buscar_indice(n - 1, memoria)][1]
    else:
        anterior = _fib_memoria(n - 1, memoria)
        memoria.append((n - 1, anterior))
    if _buscar_indice(n - 2, memoria) >= 0:
        penultimo = memoria[_buscar_indice(n - 2, memoria)][1]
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
    contagem += 3  # subtracao, chamada da busca e comparacao
    if _buscar_indice_contado(n - 1, memoria) >= 0:
        anterior = memoria[_buscar_indice_contado(n - 1, memoria)][1]
        contagem += 4  # subtracao, chamada, acesso e atribuicao
    else:
        anterior = _fib_memoria_contado(n - 1, memoria)
        contagem += 3  # subtracao, chamada e atribuicao
        memoria.append((n - 1, anterior))
        contagem += 4  # subtracao, duas escritas no par e append
    contagem += 3  # subtracao, chamada da busca e comparacao
    if _buscar_indice_contado(n - 2, memoria) >= 0:
        penultimo = memoria[_buscar_indice_contado(n - 2, memoria)][1]
        contagem += 4  # subtracao, chamada, acesso e atribuicao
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
        return 45
    return 4 * n * n + 27 * n - 33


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
    if _buscar_indice(n - 1, memoria) >= 0:
        anterior = memoria[_buscar_indice(n - 1, memoria)][1]
        no.left.result = anterior
    else:
        anterior = _fib_memoria_registrado_three(n - 1, memoria, no.left)
        memoria.append((n - 1, anterior))
    if _buscar_indice(n - 2, memoria) >= 0:
        penultimo = memoria[_buscar_indice(n - 2, memoria)][1]
        no.right.result = penultimo
    else:
        penultimo = _fib_memoria_registrado_three(n - 2, memoria, no.right)
        memoria.append((n - 2, penultimo))
    no.result = anterior + penultimo
    return no.result
