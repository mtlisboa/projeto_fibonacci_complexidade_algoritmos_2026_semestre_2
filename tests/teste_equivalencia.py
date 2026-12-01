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
import json
import random
import sys
import time

from src.libs.saida_testes import MARCADOR_RESUMO, cabecalho, duracao, numero, secao, status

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
        print(status("FALHA", msg), end="")


def teste_referencia() -> None:
    for n, esperado in CONHECIDOS.items():
        if n <= N_MAX_V0:
            confere(v0.fib(n) == esperado, f"v0 errou F({n})")
    print("  Referência: valores conhecidos de Fibonacci, de F(0) a F(25).")


def teste_borda() -> None:
    for n in BORDA:
        ref = v0.fib(n)
        for v in VERSOES[1:]:
            confere(v.fib(n) == ref, f"{nome(v)} != v0 em n = {n}")
    print("  Casos base, pares, ímpares e potências de 2, incluindo n=0 e n=1.")
    print("  Referência: v0 · versões comparadas: v1 a v6 · n até 25.")


def teste_aleatorio() -> None:
    rng = random.Random(2026)
    for _ in range(1000):
        n = rng.randint(0, N_MAX_V0)
        ref = v0.fib(n)
        for v in VERSOES[1:]:
            confere(v.fib(n) == ref, f"{nome(v)} != v0 em n = {n}")
    print(f"  1.000 entradas em 0..{N_MAX_V0} · semente 2026 · v1 a v6 contra v0.")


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
    print("  1.000 sorteios em 26..90, casos de borda e valores conhecidos.")
    print("  Referência: v3, validada contra v0 nas etapas anteriores.")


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
    print("  Contador executado contra f(n): v0 até 25; demais até 90.")
    print("  Inclui n=1.000 nas iterativas e o limite de pior caso da v6.")


def tabela_evolucao() -> None:
    linhas = [
        ("v0", "recursão clássica", "T(n-1)+T(n-2)+7", "Θ(φⁿ)"),
        ("v1", "lista: duas buscas", "4n²+27n-33 (n>=3)", "Θ(n²)"),
        ("v2", "lista: uma busca", "2n²+26n-17 (n>=3)", "Θ(n²)"),
        ("v3", "iterativo com vetor", "10n+1", "Θ(n)"),
        ("v4", "só 2 variáveis", "6n", "Θ(n)"),
        ("v5", "2 passos por volta", "6⌊n/2⌋+9", "Θ(n)"),
        ("v6", "fast doubling", "20L+8 (limite)", "Θ(log n)"),
    ]
    def custo(valor: int) -> str:
        return f"{valor:.3e}".replace(".", ",") if valor > 10**9 else numero(valor)

    print(f"  {'Versão':<8}{'Classe Θ':<13}{'f(1.000)':>15}{'Economia de primitivas':>26}")
    print("  " + "-" * 62)
    anterior = None
    for (ver, mudou, fn, classe), v in zip(linhas, VERSOES):
        valor = v6.f_pior(1000) if v is v6 else v.f(1000)
        menos = "—" if anterior is None else custo(anterior - valor)
        print(f"  {ver:<8}{classe:<13}{custo(valor):>15}{menos:>26}")
        if anterior is not None:
            confere(valor < anterior, f"{ver} não diminuiu a f(1.000)")
        anterior = valor
    print("\n  Economia em relação à versão anterior, para n=1.000.")
    print("  v6: usa o limite 20L+8; números muito grandes estão em notação científica.")
    print("\n  Estratégias e fórmulas:")
    for ver, mudou, fn, _ in linhas:
        print(f"    {ver} · {mudou}: {fn}")
    print("  Casos especiais: v1/v2 custam 2 se n<=1; em n=2, custam 45/47.")


def main():
    global falhas, verificacoes
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    falhas = verificacoes = 0
    inicio = time.perf_counter()
    if "--resumo-json" not in sys.argv:
        print(cabecalho("FIBONACCI · CORREÇÃO E CONTAGEM",
                        "Sete versões, de v0 a v6. Cada verificação testa uma condição de correção."), end="")
    etapas = (
        ("Valores conhecidos", teste_referencia),
        ("Casos de borda", teste_borda),
        ("Entradas aleatórias", teste_aleatorio),
        ("Entradas grandes", teste_grandes),
        ("Contadores de primitivas", teste_contador),
        ("Evolução das versões", tabela_evolucao),
    )
    for indice, (titulo, executar) in enumerate(etapas, 1):
        print(secao(f"{indice}/{len(etapas)} · {titulo}"), end="")
        antes, erros_antes = verificacoes, falhas
        inicio_etapa = time.perf_counter()
        executar()
        novas_falhas = falhas - erros_antes
        print(status("OK" if novas_falhas == 0 else "FALHA",
                     f"{numero(verificacoes - antes)} verificações · {novas_falhas} falha(s) · "
                     f"{duracao(time.perf_counter() - inicio_etapa)}"), end="")
    print(secao("Resumo da equivalência"), end="")
    print(status("OK" if falhas == 0 else "FALHA",
                 f"{numero(verificacoes)} verificações · {falhas} falha(s) · "
                 f"{duracao(time.perf_counter() - inicio)}"), end="")
    if "--resumo-json" in sys.argv:
        print(MARCADOR_RESUMO + json.dumps({"verificacoes": verificacoes, "falhas": falhas}))
    return 0 if falhas == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
