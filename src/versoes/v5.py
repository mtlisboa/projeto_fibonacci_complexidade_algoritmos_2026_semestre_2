def fib(n: int) -> int:
    a = 0
    b = 1
    m = n // 2
    i = 0
    while i < m:
        a = a + b
        b = a + b
        i += 1
    if n % 2 == 0:
        return a
    return b


contagem: int = 0


def _fib_contado(n: int) -> int:
    global contagem
    a = 0
    contagem += 1
    b = 1
    contagem += 1
    m = n // 2
    contagem += 2
    i = 0
    contagem += 1
    while i < m:
        contagem += 1
        a = a + b
        contagem += 2
        b = a + b
        contagem += 2
        i += 1
        contagem += 1
    contagem += 1
    if n % 2 == 0:
        contagem += 3
        return a
    contagem += 3
    return b


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    return 6 * (n // 2) + 9


from src.libs.arvore_estructure import NodeFib


def fib_registrado_three(n: int, no: NodeFib) -> int:
    """Espelho de fib: registra as duas somas por volta, sem recalcular termos."""
    no.value = n
    no.left = no.right = None
    a = 0
    b = 1
    etapa_a = NodeFib(0, result=a)
    etapa_b = NodeFib(1, result=b)
    m = n // 2
    i = 0
    while i < m:
        anterior_a = a
        a = a + b
        etapa_a = NodeFib(2 * i + 2, result=a, left=etapa_b,
                          right=NodeFib(2 * i, result=anterior_a))
        anterior_b = b
        b = a + b
        etapa_b = NodeFib(2 * i + 3, result=b, left=etapa_a,
                          right=NodeFib(2 * i + 1, result=anterior_b))
        i += 1
    if n % 2 == 0:
        no.left, no.right, no.result = etapa_a.left, etapa_a.right, a
        return a
    no.left, no.right, no.result = etapa_b.left, etapa_b.right, b
    return b
