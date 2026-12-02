"""Tabulação em vetor: fib tem tempo Θ(n) e espaço auxiliar Θ(n).

Modelo unitário, n >= 0. Inicializar o vetor custa Θ(n), e o laço faz n-1
iterações de custo constante para n >= 2. f(n) = 10n + 1, ou 2 se n <= 1.
Eliminar a recursão torna a pilha constante; o vetor ainda ocupa Θ(n).
As gravações diferem das da v3: o vetor nasce com zeros e inclui F(n).
"""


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


contagem: int = 0


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    contagem += 1
    f = [0] * (n + 1)
    contagem += 2 + (n + 1)
    f[1] = 1
    contagem += 2
    i = 2
    contagem += 1
    while i <= n:
        contagem += 1
        f[i] = f[i - 1] + f[i - 2]
        contagem += 7
        i += 1
        contagem += 1
    contagem += 1
    contagem += 2
    return f[n]


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    return 2 if n <= 1 else 10 * n + 1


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
    f = [0] * (n + 1)
    f[1] = 1
    etapa = NodeFib(1, result=1)
    i = 2
    while i <= n:
        f[i] = f[i - 1] + f[i - 2]
        etapa = NodeFib(i, result=f[i], left=etapa, right=NodeFib(i - 2, result=f[i - 2]))
        i += 1
    no.left, no.right, no.result = etapa.left, etapa.right, f[n]
    return f[n]
