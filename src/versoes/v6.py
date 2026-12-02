"""Fast doubling: fib tem tempo Θ(log n) e espaço Θ(1) no modelo unitário.

Para n >= 0, L = bit_length(n) e P = quantidade de bits 1, f(n) = 19L+P+8.
Os dois laços são sequenciais, com L iterações cada. O limite de pior caso
para entradas com L bits é 20L+8; n=0 tem custo constante, f(0)=8.
Usa apenas as primitivas aritméticas da seção 4 do PDF. Em Python, produtos
e divisões não têm custo unitário para inteiros grandes: F(n) tem Θ(n) bits.
Espaço constante significa quantidade de variáveis, não de bytes.
"""


def fib(n: int) -> int:
    a = 0
    b = 1
    bit = 1
    while bit <= n:
        bit = bit * 2
    bit = bit // 2
    while bit > 0:
        c = a * (2 * b - a)
        d = a * a + b * b
        if (n // bit) % 2 == 1:
            a = d
            b = c + d
        else:
            a = c
            b = d
        bit = bit // 2
    return a


contagem: int = 0


def _fib_contado(n: int) -> int:
    global contagem
    a = 0
    contagem += 1
    b = 1
    contagem += 1
    bit = 1
    contagem += 1
    while bit <= n:
        contagem += 1
        bit = bit * 2
        contagem += 2
    contagem += 1
    bit = bit // 2
    contagem += 2
    while bit > 0:
        contagem += 1
        c = a * (2 * b - a)
        contagem += 4
        d = a * a + b * b
        contagem += 4
        contagem += 3  # divisão inteira + resto + comparação
        if (n // bit) % 2 == 1:
            a = d
            contagem += 1
            b = c + d
            contagem += 2
        else:
            a = c
            contagem += 1
            b = d
            contagem += 1
        bit = bit // 2
        contagem += 2
    contagem += 1
    contagem += 1
    return a


def contar(n: int) -> tuple[int, int]:
    global contagem
    contagem = 0
    resultado = _fib_contado(n)
    return resultado, contagem


def f(n: int) -> int:
    L = n.bit_length()
    P = bin(n).count("1")
    return 19 * L + P + 8


def f_pior(n: int) -> int:
    return 20 * n.bit_length() + 8


from src.libs.arvore_estructure import NodeFib


def fib_registrado_three(n: int, no: NodeFib) -> int:
    """Espelho de fast doubling: uma etapa por bit.

    Filhos registram os estados F(k) e F(k+1) usados nas formulas de c e d;
    nao representam parcelas de uma soma. A esquerda preserva o historico.
    """
    no.value = n
    no.left = no.right = None
    a = 0
    b = 1
    etapa = NodeFib(0, result=a)
    indice = 0
    bit = 1
    while bit <= n:
        bit = bit * 2
    bit = bit // 2
    while bit > 0:
        estado_b = NodeFib(indice + 1, result=b)
        c = a * (2 * b - a)
        d = a * a + b * b
        if (n // bit) % 2 == 1:
            a = d
            b = c + d
            indice = 2 * indice + 1
        else:
            a = c
            b = d
            indice = 2 * indice
        etapa = NodeFib(indice, result=a, left=etapa, right=estado_b)
        bit = bit // 2
    no.left, no.right, no.result = etapa.left, etapa.right, a
    return a
