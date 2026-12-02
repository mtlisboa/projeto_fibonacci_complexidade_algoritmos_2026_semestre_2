"""Recursão clássica: fib tem tempo Θ(φⁿ) e espaço auxiliar Θ(n).

Modelo unitário, n >= 0 e φ = (1 + sqrt(5)) / 2. A repetição de subproblemas
gera T(0) = T(1) = 2 e T(n) = T(n-1) + T(n-2) + 7 = 9F(n+1) - 7.
A pilha guarda um caminho de profundidade linear, não a árvore inteira.
As classes descrevem fib; registrar a árvore exige espaço Θ(φⁿ).
"""


def fib(n: int) -> int:
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)


contagem: int = 0


def _fib_contado(n: int) -> int:
    global contagem
    if n <= 1:
        contagem += 2
        return n
    contagem += 7
    return _fib_contado(n - 1) + _fib_contado(n - 2)


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    """Resolve a recorrência sem executar a recursão exponencial."""
    anterior, atual = 2, 2
    for _ in range(2, n + 1):
        anterior, atual = atual, atual + anterior + 7
    return atual






from src.libs.arvore_estructure import NodeFib


def fib_registrado_three(n: int, no: NodeFib) -> int:
    """Espelho de fib que registra as chamadas recursivas."""
    no.value = n
    no.left = no.right = None
    if n <= 1:
        no.result = n
        return n
    no.left, no.right = NodeFib(n - 1), NodeFib(n - 2)
    no.result = fib_registrado_three(n - 1, no.left) + fib_registrado_three(n - 2, no.right)
    return no.result
