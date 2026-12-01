"""
Teste de equivalência e do contador de todas as versões (Etapa 3 do projeto).

1. Referência: a v0 é conferida contra valores conhecidos de Fibonacci.
2. Casos de borda: todas as versões comparadas com a v0.
3. 1.000 n aleatórios: todas as versões comparadas com a v0.
4. n grandes (até 90): v1, v2 e v4 a v6 são comparadas com a v3, já validada
   contra a v0 nos itens 2 e 3, e com valores conhecidos.
5. Contador: em cada versão, as primitivas contadas batem com a f(n).
6. Tabela de evolução: versão | o que mudou | f(n) | classe | f(1.000).

Entradas válidas: n >= 0 (F(n) só é definido para n >= 0; para n negativo a
v0 devolve o próprio n, que não é um número de Fibonacci). Por isso os testes
usam n de 0 a 90, o limite pedido no projeto.

Rodar na raiz: python -m tests.teste_equivalencia
"""
import random
import sys

from src.versoes import v0, v1, v2, v3, v4, v5
from src.versoes import v6

VERSOES = [v0, v1, v2, v3, v4, v5, v6]
RAPIDAS = [v1, v2, v3, v4, v5, v6]  # aguentam n até 90 e repetição
N_MAX_V0 = 25                        # limite para rodar a v0 1.000 vezes

CONHECIDOS = {0: 0, 1: 1, 2: 1, 3: 2, 4: 3, 5: 5, 10: 55, 20: 6765,
              25: 75025, 50: 12586269025, 90: 2880067194370816120}

BORDA = [0, 1, 2, 3, 4, 5,           # casos base e primeiros recursivos
         6, 7,                       # par e ímpar (v5)
         8, 15, 16,                  # potência de 2 e 2^k - 1 (v6)
         24, 25]                     # maiores que a v0 aguenta rápido
BORDA_GRANDE = [31, 32, 63, 64, 89, 90]

falhas = 0
verificacoes = 0


def nome(versao) -> str:
    return versao.__name__.split(".")[-1]


def confere(cond: bool, msg: str) -> None:
    global falhas, verificacoes
    verificacoes += 1
    if not cond:
        falhas += 1
        print("  FALHA:", msg)


def teste_referencia() -> None:
    for n, esperado in CONHECIDOS.items():
        if n <= N_MAX_V0:
            confere(v0.fib(n) == esperado, f"v0 errou F({n})")
    print("1. v0 confere com os valores conhecidos")


def teste_borda() -> None:
    for n in BORDA:
        ref = v0.fib(n)
        for v in VERSOES[1:]:
            confere(v.fib(n) == ref, f"{nome(v)} != v0 em n = {n}")
    print(f"2. Casos de borda {BORDA}: todas as versões iguais à v0")


def teste_aleatorio() -> None:
    rng = random.Random(2026)
    for _ in range(1000):
        n = rng.randint(0, N_MAX_V0)
        ref = v0.fib(n)
        for v in VERSOES[1:]:
            confere(v.fib(n) == ref, f"{nome(v)} != v0 em n = {n}")
    print(f"3. 1.000 n aleatórios (0 a {N_MAX_V0}): todas as versões iguais à v0")


def teste_grandes() -> None:
    rng = random.Random(90)
    ns = BORDA_GRANDE + [rng.randint(26, 90) for _ in range(1000)]
    for n in ns:
        ref = v3.fib(n)
        for v in [v1, v2, v4, v5, v6]:
            confere(v.fib(n) == ref, f"{nome(v)} != v3 em n = {n}")
    for n, esperado in CONHECIDOS.items():
        for v in RAPIDAS:
            confere(v.fib(n) == esperado, f"{nome(v)} errou F({n})")
    print("4. n grandes (26 a 90, 1.000 sorteios + bordas): v1, v2, v4, v5, v6 "
          "iguais à v3; F(50) e F(90) conferem")


def teste_contador() -> None:
    limites = {v0: 25}
    for v in VERSOES:
        ns = range(limites.get(v, 90) + 1)
        if v in (v3, v4, v5, v6):
            ns = list(ns) + [1000]   # confere também o f(1.000) da tabela
        for n in ns:
            resultado, contado = v.contar(n)
            confere(resultado == v3.fib(n), f"{nome(v)}.contar errou F({n})")
            confere(contado == v.f(n),
                    f"{nome(v)}: contador {contado} != f({n}) = {v.f(n)}")
    for n in [1, 3, 7, 15, 31, 63]:  # pior caso da v6: todos os bits 1
        confere(v6.contar(n)[1] == v6.f_pior(n), f"v6 pior caso em n = {n}")
    print("5. Contador bate com a f(n) em todas as versões "
          "(v0 até 25, v1/v2 até 90, v3 a v6 até 90 e em n = 1.000)")


def tabela_evolucao() -> None:
    linhas = [
        ("v0", "recursão clássica", "T(n-1)+T(n-2)+7", "Θ(φⁿ)"),
        ("v1", "memoizar os termos", "16n-5 (n>=2)", "Θ(n)"),
        ("v2", "cache por chamada", "14n-7 (n>=2)", "Θ(n)"),
        ("v3", "iterativo com vetor", "10n+1", "Θ(n)"),
        ("v4", "só 2 variáveis", "6n", "Θ(n)"),
        ("v5", "2 passos por volta", "6⌊n/2⌋+9", "Θ(n)"),
        ("v6", "fast doubling", "20L+8 (limite)", "Θ(log n)"),
    ]
    def numero(valor: int) -> str:
        return f"{valor:.3e}" if valor > 10**9 else f"{valor:,}".replace(",", ".")

    print("\n6. Tabela de evolução")
    print(f"{'versão':6} | {'o que mudou':22} | {'f(n)':16} | {'classe':10} | "
          f"{'f(1.000)':11} | a menos que a anterior")
    print("-" * 100)
    anterior = None
    for (ver, mudou, fn, classe), v in zip(linhas, VERSOES):
        valor = v6.f_pior(1000) if v is v6 else v.f(1000)
        menos = "—" if anterior is None else numero(anterior - valor)
        print(f"{ver:6} | {mudou:22} | {fn:16} | {classe:10} | {numero(valor):11} | {menos}")
        if anterior is not None:
            confere(valor < anterior, f"{ver} não diminuiu a f(1.000)")
        anterior = valor
    print("   (cada versão tem f(1.000) menor que a anterior)")


def main():
    global falhas, verificacoes
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = verificacoes = 0
    teste_referencia()
    teste_borda()
    teste_aleatorio()
    teste_grandes()
    teste_contador()
    tabela_evolucao()
    print(f"\nRESULTADO: {verificacoes} verificações; {falhas} falha(s)")
    return 0 if falhas == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
