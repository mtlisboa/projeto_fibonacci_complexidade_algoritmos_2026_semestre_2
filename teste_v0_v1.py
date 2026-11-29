"""
Teste inicial da v0 e da v1.

1. Correção: a v1 dá a mesma saída da v0 (casos de borda + 1.000 n aleatórios).
2. Contador: em cada versão, as primitivas contadas batem com a f(n) teórica.
3. Tabela de evolução: f(n) da v0 e da v1 lado a lado.

Rodar:  python teste_v0_v1.py
"""
import random

from versoes import v0, v1

N_MAX_TESTE = 25          # a v0 fica lenta acima disso para rodar 1.000 vezes
CASOS_DE_BORDA = [0, 1, 2, 3, 4, N_MAX_TESTE]
F_CONHECIDOS = {0: 0, 1: 1, 2: 1, 3: 2, 10: 55, 20: 6765, 25: 75025}


def testar_correcao() -> None:
    for n, esperado in F_CONHECIDOS.items():
        assert v0.fib(n) == esperado, f"v0 errou F({n})"

    for n in CASOS_DE_BORDA:
        assert v1.fib(n) == v0.fib(n), f"v1 diferente da v0 em n = {n}"

    random.seed(2026)
    for _ in range(1000):
        n = random.randint(0, N_MAX_TESTE)
        assert v1.fib(n) == v0.fib(n), f"v1 diferente da v0 em n = {n}"

    print("Correção: OK (casos de borda + 1.000 n aleatórios entre 0 e "
          f"{N_MAX_TESTE})")


def testar_contador() -> None:
    for versao in (v0, v1):
        nome = versao.__name__.split(".")[-1]
        for n in range(N_MAX_TESTE + 1):
            resultado, contado = versao.contar(n)
            assert resultado == v0.fib(n), f"{nome}: resultado errado em n = {n}"
            assert contado == versao.f(n), (
                f"{nome}: contador {contado} != f({n}) = {versao.f(n)}")
        print(f"Contador da {nome}: bate com a f(n) para n = 0 a {N_MAX_TESTE}")


def tabela() -> None:
    print("\n  n |        f(n) v0 |        f(n) v1 | primitivas a menos")
    print("----+----------------+----------------+-------------------")
    for n in [2, 3, 5, 10, 15, 20, 25, 30, 35, 40]:
        a, b = v0.f(n), v1.f(n)
        print(f"{n:3} | {a:14,} | {b:14,} | {a - b:14,} ({(a - b) / a:.0%})"
              .replace(",", "."))
    a, b = v0.f(1000), v1.f(1000)
    print(f"\nn = 1.000: v0 = {a:.3e}   v1 = {b:.3e}   "
          f"(v1 faz {(a - b) / a:.1%} menos primitivas)")


if __name__ == "__main__":
    testar_correcao()
    testar_contador()
    tabela()
