"""Dois termos anteriores: fib tem tempo Θ(n) e espaço auxiliar Θ(1).

Modelo unitário, n >= 0. O laço faz n-1 iterações de custo constante para
n >= 2, guardando apenas a, b e o temporário c. f(n) = 6n, ou 2 se n <= 1.
O espaço é constante em quantidade de variáveis; os inteiros ocupam Θ(n)
bits em Python. A função que registra a execução guarda histórico à parte.
"""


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


contagem: int = 0


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    contagem += 1
    a = 0
    contagem += 1
    b = 1
    contagem += 1
    i = 2
    contagem += 1
    while i <= n:
        contagem += 1
        c = a + b
        contagem += 2
        a = b
        contagem += 1
        b = c
        contagem += 1
        i += 1
        contagem += 1
    contagem += 1
    contagem += 1
    return b


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    return 2 if n <= 1 else 6 * n


from src.libs.arvore_estructure import NodeFib


def fib_registrado_three(n: int, no: NodeFib) -> int:
    """Espelho iterativo; esquerda registra a etapa anterior, direita o outro termo.

    Leituras de valores ja calculados sao folhas, sem nova recursao.
    """
    no.value = n
    no.left = no.right = None
    if n <= 1:
        no.result = n
        return n
    a = 0
    b = 1
    etapa = NodeFib(1, result=b)
    i = 2
    while i <= n:
        c = a + b
        etapa = NodeFib(i, result=c, left=etapa, right=NodeFib(i - 2, result=a))
        a = b
        b = c
        i += 1
    no.left, no.right, no.result = etapa.left, etapa.right, b
    return b
