"""v0 — recursão clássica (ponto de partida obrigatório).

Tempo Θ(φⁿ), espaço auxiliar Θ(n) (profundidade da pilha).

Custo no modelo unitário (tabela em docs/relatorio.md, §3.2):
    folha  (n <= 1): teste 1 + return 1                                  = 2
    interno (n >= 2): teste 1 + 2 subtrações + 2 chamadas + soma + return = 7
    T(0) = T(1) = 2,  T(n) = T(n-1) + T(n-2) + 7   ⇒   f(n) = 9·F(n+1) − 7
"""

NOME = "v0"
TITULO = "Recursão clássica"
CLASSE_TEMPO = "Θ(φⁿ)"
CLASSE_ESPACO = "Θ(n) (pilha)"
RECURSIVA = True
N_MAXIMO = 35  # acima disso uma chamada leva vários segundos em Python


def fib(n: int) -> int:
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)


def fib_contado(n: int) -> tuple[int, int]:
    """Espelho instrumentado de fib: devolve (F(n), primitivas executadas)."""
    if n <= 1:
        return n, 2
    a, ca = fib_contado(n - 1)
    b, cb = fib_contado(n - 2)
    return a + b, ca + cb + 7


def f(n: int) -> int:
    """Forma fechada da contagem: 9·F(n+1) − 7 (F calculado iterativamente)."""
    a, b = 0, 1
    for _ in range(n + 1):
        a, b = b, a + b
    return 9 * a - 7


def chamadas_por_valor(n: int) -> dict[int, int]:
    """Quantas vezes fib(k) é chamado ao calcular fib(n), para cada k.

    C(n, k) = F(n − k + 1) para 1 <= k <= n e C(n, 0) = F(n − 1) (n >= 1).
    Calculado aqui percorrendo a árvore de fato, para conferência.
    """
    contagem: dict[int, int] = {}

    def visitar(k: int) -> None:
        contagem[k] = contagem.get(k, 0) + 1
        if k > 1:
            visitar(k - 1)
            visitar(k - 2)

    visitar(n)
    return dict(sorted(contagem.items(), reverse=True))


def arvore(n: int, prefixo: str = "", ultimo: bool = True, raiz: bool = True) -> list[str]:
    """Linhas de texto com a árvore de chamadas de fib(n) (use n pequeno)."""
    rotulo = f"fib({n})" + (f" = {n}" if n <= 1 else f" = {fib(n)}")
    if raiz:
        linhas = [rotulo]
        filho_prefixo = ""
    else:
        linhas = [prefixo + ("└── " if ultimo else "├── ") + rotulo]
        filho_prefixo = prefixo + ("    " if ultimo else "│   ")
    if n > 1:
        linhas += arvore(n - 1, filho_prefixo, False, False)
        linhas += arvore(n - 2, filho_prefixo, True, False)
    return linhas
