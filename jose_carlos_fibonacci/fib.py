#!/usr/bin/env python3
"""Interface de linha de comando do projeto Fibonacci (José Carlos — UNIPÊ 2026.2).

Exemplos:
    python fib.py versoes
    python fib.py calcular -v v6 -n 1000
    python fib.py comparar -n 30
    python fib.py arvore -n 5
    python fib.py testes
    python fib.py experimento --rapido
    python fib.py graficos
"""
import argparse
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from src.api import VERSOES, executar  # noqa: E402


def _n(texto: str) -> int:
    try:
        n = int(texto)
    except ValueError:
        raise argparse.ArgumentTypeError(f"n deve ser um inteiro, recebido {texto!r}") from None
    if n < 0:
        raise argparse.ArgumentTypeError(f"n deve ser >= 0, recebido {n}")
    return n


def _valor(v: int, completo: bool) -> str:
    s = str(v)
    if completo or len(s) <= 60:
        return s
    return f"{s[:25]}…{s[-25:]} ({len(s)} dígitos)"


def _mil(x: int) -> str:
    """Inteiro com separador de milhar brasileiro; números enormes em notação científica."""
    if x >= 10**15:
        s = str(x)
        return f"≈ {s[0]},{s[1:3]}·10^{len(s) - 1}"
    return f"{x:,}".replace(",", ".")


def _tempo(ns: int) -> str:
    for unidade, escala in (("s", 1e9), ("ms", 1e6), ("µs", 1e3)):
        if ns >= escala:
            return f"{ns / escala:.3f} {unidade}"
    return f"{ns} ns"


def cmd_versoes(_a):
    print(f"{'versão':<7}{'estratégia':<48}{'tempo':<11}{'espaço':<15}{'n máx.':>12}  f(1.000)")
    for v, m in VERSOES.items():
        print(f"{v:<7}{m.TITULO:<48}{m.CLASSE_TEMPO:<11}{m.CLASSE_ESPACO:<15}"
              f"{_mil(m.N_MAXIMO):>12}  {_mil(m.f(1000))}")


def cmd_calcular(a):
    r = executar(a.versao, a.n, contar=not a.sem_contagem, forcar=a.forcar)
    m = VERSOES[a.versao]
    print(f"Versão     : {a.versao} — {m.TITULO} ({m.CLASSE_TEMPO})")
    print(f"{f'F({a.n})':<11}: {_valor(r['valor'], a.completo)}")
    print(f"Tempo      : {_tempo(r['tempo_ns'])} (uma chamada; use 'experimento' para estatística)")
    if r["primitivas"] is not None:
        ok = "confere" if r["primitivas"] == r["f_n"] else "DIVERGE"
        print(f"Primitivas : {_mil(r['primitivas'])} (f(n) = {_mil(r['f_n'])}, {ok})")


def cmd_comparar(a):
    versoes = a.versoes or list(VERSOES)
    print(f"Comparação para n = {a.n}")
    print(f"{'versão':<7}{'tempo':>14}{'primitivas':>16}  F(n)")
    base = None
    for v in versoes:
        if a.n > VERSOES[v].N_MAXIMO and not a.forcar:
            print(f"{v:<7}{'—':>14}{'—':>16}  (pulada: n > {VERSOES[v].N_MAXIMO})")
            continue
        r = executar(v, a.n, contar=not (v == "v0" and a.n > 25), forcar=a.forcar)
        base = base or r["valor"]
        prim = _mil(r["primitivas"]) if r["primitivas"] is not None else _mil(r["f_n"]) + "*"
        igual = "" if r["valor"] == base else "  <-- DIVERGE"
        print(f"{v:<7}{_tempo(r['tempo_ns']):>14}{prim:>16}  {_valor(r['valor'], False)}{igual}")
    if 25 < a.n <= VERSOES["v0"].N_MAXIMO and "v0" in versoes:
        print("* v0 acima de n = 25: primitivas pela fórmula f(n) (contador exponencial)")


def cmd_arvore(a):
    from src.versoes import v0
    if a.n > 8:
        sys.exit("erro: a árvore cresce como φⁿ; use n <= 8")
    print("\n".join(v0.arvore(a.n)))
    print("\nChamadas por valor de k (C(n,k) = F(n−k+1), k >= 1):")
    for k, c in v0.chamadas_por_valor(a.n).items():
        print(f"  fib({k}): {c}×")
    print(f"Total de chamadas: {sum(v0.chamadas_por_valor(a.n).values())} = 2·F({a.n}+1) − 1")


def cmd_testes(a):
    sys.exit(subprocess.call([sys.executable, "-m", "pytest", "-q", *a.extra], cwd=RAIZ))



def cmd_experimento(a):
    from experiments import experimento
    args = ["--saida", str(a.saida)]
    if a.rapido:
        args.append("--rapido")
    if a.completo:
        args.append("--completo")
    experimento.main(args)


def cmd_graficos(a):
    from experiments.graficos import gerar
    for arq in gerar(a.saida):
        print(arq)


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="fib.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="comando", required=True, metavar="comando")

    s = sub.add_parser("versoes", help="lista as versões v0–v6 e suas classes")
    s.set_defaults(func=cmd_versoes)

    s = sub.add_parser("calcular", help="calcula F(n) com uma versão: resultado, tempo e primitivas")
    s.add_argument("-v", "--versao", choices=list(VERSOES), default="v6")
    s.add_argument("-n", type=_n, required=True)
    s.add_argument("--sem-contagem", action="store_true", help="não roda o espelho contado")
    s.add_argument("--completo", action="store_true", help="imprime todos os dígitos de F(n)")
    s.add_argument("--forcar", action="store_true", help="ignora o n máximo da versão")
    s.set_defaults(func=cmd_calcular)

    s = sub.add_parser("comparar", help="roda várias versões para o mesmo n")
    s.add_argument("-n", type=_n, required=True)
    s.add_argument("-v", "--versoes", nargs="+", choices=list(VERSOES))
    s.add_argument("--forcar", action="store_true")
    s.set_defaults(func=cmd_comparar)

    s = sub.add_parser("arvore", help="árvore de chamadas da v0 para n pequeno")
    s.add_argument("-n", type=_n, default=5)
    s.set_defaults(func=cmd_arvore)

    s = sub.add_parser("testes", help="executa a suíte de testes (pytest); demais opções vão para o pytest")
    s.set_defaults(func=cmd_testes)

    s = sub.add_parser("experimento", help="mede tempos, gera CSVs e os 5 gráficos")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--rapido", action="store_true")
    g.add_argument("--completo", action="store_true")
    s.add_argument("--saida", type=Path, default=RAIZ / "results")
    s.set_defaults(func=cmd_experimento)

    s = sub.add_parser("graficos", help="regera os gráficos a partir dos CSVs existentes")
    s.add_argument("--saida", type=Path, default=RAIZ / "results")
    s.set_defaults(func=cmd_graficos)
    return p


def main(argv=None):
    p = construir_parser()
    a, extra = p.parse_known_args(argv)
    if a.comando == "testes":
        a.extra = extra
    elif extra:
        p.error(f"argumentos não reconhecidos: {' '.join(extra)}")
    try:
        a.func(a)
    except (ValueError, TypeError) as e:
        sys.exit(f"erro: {e}")


if __name__ == "__main__":
    main()
