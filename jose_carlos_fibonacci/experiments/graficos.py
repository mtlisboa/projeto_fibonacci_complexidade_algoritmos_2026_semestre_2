"""Gera os 5 gráficos obrigatórios a partir dos CSVs (sem edição manual).

Uso: python -m experiments.graficos [--pasta results]
"""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
# Paleta categórica validada (ordem fixa por versão) + marcador distinto (não só cor).
COR = {"v0": "#257de0", "v1": "#f47230", "v2": "#00b894", "v3": "#f2a600",
       "v4": "#ee7fac", "v5": "#008a17", "v6": "#6a4ce2"}
MARCA = {"v0": "o", "v1": "s", "v2": "^", "v3": "D", "v4": "v", "v5": "P", "v6": "X"}
RECURSIVAS = ("v0", "v1", "v2", "v3")
TEXTO, TEXTO2, GRADE = "#1f1f1f", "#5c5c5c", "#e4e4e4"


def _ler(caminho: Path):
    with caminho.open(encoding="utf-8") as fp:
        return list(csv.DictReader(fp))


def _series(linhas, campo):
    s = defaultdict(list)
    for l in linhas:
        s[l["versao"]].append((int(l["n"]), float(l[campo])))
    return {v: sorted(p) for v, p in s.items()}


def _estilo(ax, titulo, xlabel, ylabel, logx=True, logy=True):
    ax.set_title(titulo, loc="left", fontsize=12, color=TEXTO, pad=10)
    ax.set_xlabel(xlabel, color=TEXTO2)
    ax.set_ylabel(ylabel, color=TEXTO2)
    if logx:
        ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.grid(True, which="major", color=GRADE, linewidth=0.8)
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#9c9c9c")
    ax.tick_params(colors=TEXTO2, labelsize=9)


def _linha(ax, v, pts, rotulo=None, **kw):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=COR[v], marker=MARCA[v], markersize=6, linewidth=2,
            markeredgecolor="white", markeredgewidth=1, label=rotulo or v, **kw)


def _legenda(ax, **kw):
    ax.legend(frameon=False, fontsize=9, labelcolor=TEXTO, **kw)


def _salvar(fig, caminho):
    fig.tight_layout()
    fig.savefig(caminho, dpi=150, facecolor="white")
    plt.close(fig)
    return caminho


PHI = (1 + 5 ** 0.5) / 2
C1, C2, N0 = 1, 9, 1  # prova no relatório (§4.1): φⁿ <= f(n) <= 9φⁿ para n >= 1


def tabela_theta_v0(ns=(1, 2, 3, 5, 10, 15, 20, 25, 30)):
    from src.versoes import v0
    return [{"n": n, "c1_g": C1 * PHI ** n, "f_n": v0.f(n), "c2_g": C2 * PHI ** n} for n in ns]


def _grafico_theta_v0(pasta: Path) -> Path:
    """Etapa 1: c1·g(n) <= f(n) <= c2·g(n), g(n) = φⁿ, para n >= n0."""
    linhas = tabela_theta_v0()
    with (pasta / "theta_v0.csv").open("w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=list(linhas[0]), lineterminator="\n")
        w.writeheader()
        for l in linhas:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in l.items()})
    from src.versoes import v0
    xs = list(range(1, 31))
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(xs, [C2 * PHI ** n for n in xs], color="#6a4ce2", linewidth=2, linestyle="--",
            label=f"c₂·φⁿ  (c₂ = {C2})")
    ax.plot(xs, [v0.f(n) for n in xs], color="#257de0", linewidth=2, marker="o", markersize=5,
            markeredgecolor="white", label="f(n) = 9·F(n+1) − 7  (contagem da v0)")
    ax.plot(xs, [C1 * PHI ** n for n in xs], color="#f47230", linewidth=2, linestyle=":",
            label=f"c₁·φⁿ  (c₁ = {C1})")
    _estilo(ax, f"0 · v0: c₁·φⁿ ≤ f(n) ≤ c₂·φⁿ para n ≥ n₀ = {N0}  ⇒  f(n) ∈ Θ(φⁿ)",
            "n (escala linear)", "primitivas (escala log)", logx=False)
    _legenda(ax, loc="upper left")
    return _salvar(fig, pasta / "grafico0_theta_v0.png")


def gerar(pasta: Path = RAIZ / "results") -> list[Path]:
    from src.api import VERSOES
    med = _ler(pasta / "medicoes.csv")
    ganho = _ler(pasta / "ganho.csv")
    tempo = _series(med, "mediana_ns")
    fn = _series(med, "f_n")
    nome = {v: f"{v} · {m.TITULO} — {m.CLASSE_TEMPO}" for v, m in VERSOES.items()}
    saidas = [_grafico_theta_v0(pasta)]

    # 1. Tempo por versão (cada uma em sua faixa de n)
    fig, ax = plt.subplots(figsize=(10, 6))
    for v, pts in tempo.items():
        _linha(ax, v, [(n, t / 1e6) for n, t in pts], nome[v])
    _estilo(ax, "1 · Tempo de execução por versão (mediana de 7 repetições)", "n (escala log)",
            "tempo por chamada (ms, escala log)")
    _legenda(ax, loc="lower right")
    saidas.append(_salvar(fig, pasta / "grafico1_tempo_por_versao.png"))

    # 2. Operações primitivas f(n) (iguais às contadas, conferidas no experimento)
    fig, ax = plt.subplots(figsize=(10, 6))
    for v, pts in fn.items():
        _linha(ax, v, pts, nome[v])
    _estilo(ax, "2 · Operações primitivas f(n) por versão (contador = fórmula)", "n (escala log)",
            "primitivas (escala log)")
    _legenda(ax, loc="upper left")
    saidas.append(_salvar(fig, pasta / "grafico2_primitivas.png"))

    # 3. Crescimento assintótico: (a) tempo ÷ f(n) × n   (b) v0 em escala semi-log vs φⁿ
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.5))
    for v in tempo:
        pts = [(n, t / f) for (n, t), (_, f) in zip(tempo[v], fn[v]) if n >= 10]
        _linha(a, v, pts, v)
    _estilo(a, "3a · tempo ÷ f(n): constante se a análise estiver certa", "n (escala log)",
            "ns por primitiva (escala log)")
    _legenda(a, loc="lower right", ncols=2)
    pts = [(n, t / 1e6) for n, t in tempo["v0"]]
    _linha(b, "v0", pts, "v0 medido")
    phi = (1 + 5 ** 0.5) / 2
    n_ref, t_ref = pts[-1]
    xs = list(range(pts[0][0], n_ref + 1))
    b.plot(xs, [t_ref * phi ** (x - n_ref) for x in xs], color=TEXTO2, linestyle="--",
           linewidth=1.5, label="referência c·φⁿ (ancorada no maior n)")
    _estilo(b, "3b · v0 em escala semi-log: reta ⇒ exponencial", "n (escala linear)",
            "tempo (ms, escala log)", logx=False)
    _legenda(b, loc="upper left")
    saidas.append(_salvar(fig, pasta / "grafico3_crescimento_assintotico.png"))

    # 4. Recursivas × iterativas na faixa comum (n <= 2000)
    fig, ax = plt.subplots(figsize=(10, 6))
    for v, pts in tempo.items():
        pts = [(n, t / 1e6) for n, t in pts if n <= 2000]
        _linha(ax, v, pts, f"{v} ({'recursiva' if v in RECURSIVAS else 'iterativa'})",
               linestyle="-" if v in RECURSIVAS else "--")
    _estilo(ax, "4 · Recursivas (linha cheia) × iterativas (tracejada), n ≤ 2.000",
            "n (escala log)", "tempo por chamada (ms, escala log)")
    _legenda(ax, loc="upper left")
    saidas.append(_salvar(fig, pasta / "grafico4_recursivas_vs_iterativas.png"))

    # 5. Ganho (speedup) v0 → vk nos n em que a v0 roda
    fig, ax = plt.subplots(figsize=(10, 6))
    g = defaultdict(list)
    for l in ganho:
        if l["versao"] != "v0":
            g[l["versao"]].append((int(l["n"]), float(l["ganho"])))
    finais = []
    for v, pts in g.items():
        pts.sort()
        _linha(ax, v, pts, v)
        finais.append((pts[-1][1], pts[-1][0], v))
    # rótulos diretos no último ponto, afastados para não se sobreporem (escala log)
    y_ant = None
    for y, x, v in sorted(finais):
        y_rot = y if y_ant is None else max(y, y_ant * 1.7)
        ax.annotate(f"{v}: {y:,.0f}×".replace(",", "."), (x, y), xytext=(x + 0.4, y_rot),
                    va="center", fontsize=9, color=TEXTO)
        y_ant = y_rot
    _estilo(ax, "5 · Ganho sobre a v0: mediana(v0) ÷ mediana(vk)", "n (escala linear)",
            "vezes mais rápida (escala log)", logx=False)
    ax.set_xlim(right=ax.get_xlim()[1] + 3.5)
    _legenda(ax, loc="upper left")
    saidas.append(_salvar(fig, pasta / "grafico5_ganho_speedup.png"))
    return saidas


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Gera os gráficos a partir dos CSVs.")
    p.add_argument("--pasta", type=Path, default=RAIZ / "results")
    for arq in gerar(p.parse_args().pasta):
        print(arq)
