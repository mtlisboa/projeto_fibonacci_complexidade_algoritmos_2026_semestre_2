"""v6 — Fast Doubling (troca de estratégia nº 2).

Parte da v5: mantém o par (a, b) = (F(k), F(k+1)), mas em vez de avançar
k → k+1 ele DOBRA k, usando as identidades (provadas no relatório, §4.7)
    F(2k)   = F(k)·(2F(k+1) − F(k))
    F(2k+1) = F(k)² + F(k+1)²
e lê os bits de n do mais significativo ao menos significativo:
bit 0 → k ← 2k;  bit 1 → k ← 2k + 1.  Após L = ⌊log₂ n⌋ + 1 bits, k = n.
Tempo Θ(log n) operações, espaço Θ(1) variáveis.

Custos (s = quantidade de bits 1 de n, L = número de bits):
    f(0) = f(1) = 2,  f(n) = 14L + 9 + s  (n >= 2)
    pior caso (n = 2^L − 1, s = L): 15L + 9;  melhor (n = 2^(L−1), s = 1): 14L + 10
"""

NOME = "v6"
TITULO = "Fast Doubling"
CLASSE_TEMPO = "Θ(log n)"
CLASSE_ESPACO = "Θ(1)"
RECURSIVA = False
N_MAXIMO = 10**8


def fib(n: int) -> int:
    if n <= 1:
        return n
    a, b = 0, 1
    mascara = 1 << (n.bit_length() - 1)
    while mascara > 0:
        c = a * (2 * b - a)
        d = a * a + b * b
        if n & mascara:
            a, b = d, c + d
        else:
            a, b = c, d
        mascara >>= 1
    return a


def fib_contado(n: int) -> tuple[int, int]:
    t = 1
    if n <= 1:
        return n, t + 1
    a, b = 0, 1; t += 2
    mascara = 1 << (n.bit_length() - 1); t += 4   # bit_length, subtração, shift, atribuição
    while True:
        t += 1                                      # teste do laço
        if not mascara > 0:
            break
        c = a * (2 * b - a); t += 4
        d = a * a + b * b; t += 4
        t += 2                                      # n & mascara + teste (≠ 0)
        if n & mascara:
            a, b = d, c + d; t += 3
        else:
            a, b = c, d; t += 2
        mascara >>= 1; t += 1
    t += 1
    return a, t


def f(n: int) -> int:
    if n <= 1:
        return 2
    return 14 * n.bit_length() + 9 + bin(n).count("1")


def f_pior(n: int) -> int:
    """Pior caso entre as entradas com o mesmo número de bits de n."""
    return 2 if n <= 1 else 15 * n.bit_length() + 9
