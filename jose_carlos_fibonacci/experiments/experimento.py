"""Experimento (Etapa 4): tempos, primitivas, ambiente e CSVs.

Uso (na pasta jose_carlos_fibonacci):
    python -m experiments.experimento [--rapido | --completo] [--saida results]

Protocolo de medição
* Relógio: time.perf_counter_ns (monotônico, resolução de nanossegundos).
* Só a chamada fib(n) fica dentro do cronômetro; validação, contador e escrita ficam fora.
* Calibração: para chamadas muito rápidas, cada amostra executa um LOTE de L chamadas
  (L dobra até o lote durar >= 2 ms) e registra tempo_do_lote / L.
* Aquecimento: AQUECIMENTO amostras descartadas antes das REPETICOES válidas.
* Coletor de lixo desligado durante as amostras; estatística: média, mediana, desvio
  padrão amostral e mínimo.  A mediana é a medida principal.
"""
import argparse
import csv
import gc
import json
import math
import os
import platform
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from src.api import VERSOES
from src.versoes._pilha import pilha_ampliada

RAIZ = Path(__file__).resolve().parents[1]
AQUECIMENTO = 2
REPETICOES = 7
LOTE_MINIMO_NS = 2_000_000

# Faixas de n por versão (justificativa no relatório, §5.2).
COMUM = [5, 10, 15, 20, 25, 30]  # todas as versões rodam aqui → ganho sobre a v0
FAIXAS = {
    "v0": COMUM + [22, 24, 26, 28, 32],
    "v1": COMUM + [50, 100, 200, 400, 600, 800, 1000, 1500, 2000],
    "v2": COMUM + [50, 100, 200, 400, 600, 800, 1000, 1500, 2000],
    "v3": COMUM + [50, 100, 200, 400, 600, 800, 1000, 1500, 2000],
    "v4": COMUM + [100, 1000, 2000, 5000, 10_000, 20_000, 50_000, 100_000],
    "v5": COMUM + [100, 1000, 2000, 5000, 10_000, 20_000, 50_000, 100_000],
    "v6": COMUM + [100, 1000, 2000, 5000, 10_000, 20_000, 50_000, 100_000,
                   200_000, 500_000, 1_000_000],
}
FAIXAS_RAPIDO = {v: sorted(set(ns))[:8] for v, ns in FAIXAS.items()}
EXTRA_COMPLETO_V0 = [34]
N_MAX_CONTADOR_V0 = 25  # o espelho contado da v0 é exponencial


def ambiente() -> dict:
    def ler(caminho):
        try:
            return Path(caminho).read_text()
        except OSError:
            return ""

    cpu = next((l.split(":", 1)[1].strip() for l in ler("/proc/cpuinfo").splitlines()
                if l.startswith("model name")), platform.processor() or "desconhecido")
    mem_kb = next((int(l.split()[1]) for l in ler("/proc/meminfo").splitlines()
                   if l.startswith("MemTotal")), None)
    try:
        so = subprocess.run(["uname", "-sr"], capture_output=True, text=True).stdout.strip()
    except OSError:
        so = platform.platform()
    return {
        "data_hora": datetime.now().astimezone().isoformat(timespec="seconds"),
        "sistema": platform.platform(), "kernel": so,
        "distribuicao": next((l.split("=", 1)[1].strip('"') for l in ler("/etc/os-release").splitlines()
                              if l.startswith("PRETTY_NAME=")), ""),
        "cpu": cpu, "nucleos_logicos": os.cpu_count(),
        "ram_gib": round(mem_kb / 1024 ** 2, 1) if mem_kb else None,
        "python": sys.version.split()[0], "implementacao": platform.python_implementation(),
        "relogio": "time.perf_counter_ns", "resolucao_relogio_s": time.get_clock_info("perf_counter").resolution,
        "repeticoes": REPETICOES, "aquecimento_descartado": AQUECIMENTO, "lote_minimo_ns": LOTE_MINIMO_NS,
    }


def _lote(fib, n, laços):
    inicio = time.perf_counter_ns()
    for _ in range(laços):
        fib(n)
    return time.perf_counter_ns() - inicio


def medir(fib, n: int) -> dict:
    laços = 1
    while _lote(fib, n, laços) < LOTE_MINIMO_NS and laços < 1 << 20:
        laços *= 2
    gc_ativo = gc.isenabled()
    gc.disable()
    try:
        amostras = [_lote(fib, n, laços) / laços for _ in range(AQUECIMENTO + REPETICOES)]
    finally:
        if gc_ativo:
            gc.enable()
    validas = amostras[AQUECIMENTO:]
    return {"lacos_por_amostra": laços,
            "media_ns": statistics.fmean(validas),
            "mediana_ns": statistics.median(validas),
            "desvio_ns": statistics.stdev(validas),
            "min_ns": min(validas)}


def executar(saida: Path, modo: str = "padrao", log=print) -> Path:
    faixas = FAIXAS_RAPIDO if modo == "rapido" else {k: list(v) for k, v in FAIXAS.items()}
    if modo == "completo":
        faixas["v0"] += EXTRA_COMPLETO_V0
    saida.mkdir(parents=True, exist_ok=True)
    amb = ambiente()
    amb["modo"] = modo
    (saida / "ambiente.json").write_text(json.dumps(amb, indent=2, ensure_ascii=False))
    log(f"Ambiente: {amb['cpu']} | {amb['ram_gib']} GiB | Python {amb['python']} | {amb['kernel']}")

    linhas = []
    for nome, m in VERSOES.items():
        for n in sorted(set(faixas[nome])):
            with pilha_ampliada(n if m.RECURSIVA else 0):
                r = medir(m.fib, n)
                contadas = ""
                if not (nome == "v0" and n > N_MAX_CONTADOR_V0):
                    contadas = m.fib_contado(n)[1]
            fn = m.f(n)
            if contadas != "" and contadas != fn:
                raise AssertionError(f"{nome} n={n}: contador {contadas} != f(n) {fn}")
            linhas.append({"versao": nome, "n": n, "repeticoes": REPETICOES, **r,
                           "f_n": fn, "primitivas_contadas": contadas,
                           "ns_por_primitiva": r["mediana_ns"] / fn})
            log(f"  {nome} n={n:>8}: mediana {r['mediana_ns'] / 1e6:12.4f} ms  "
                f"(±{r['desvio_ns'] / 1e6:.4f})  f(n)={fn}")

    _csv(saida / "medicoes.csv", linhas)
    _csv(saida / "ganho.csv", _ganhos(linhas))
    _csv(saida / "ajuste.csv", _ajustes(linhas))
    log(f"CSVs gravados em {saida}")
    return saida


def _csv(caminho: Path, linhas: list[dict]) -> None:
    with caminho.open("w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=list(linhas[0]), lineterminator="\n")
        w.writeheader()
        for l in linhas:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in l.items()})


def _ganhos(linhas):
    """Speedup = mediana(v0) / mediana(vk) em cada n medido pelas duas."""
    t = {(l["versao"], l["n"]): l["mediana_ns"] for l in linhas}
    ns_v0 = sorted(n for v, n in t if v == "v0")
    out = []
    for v in VERSOES:
        for n in ns_v0:
            if (v, n) in t:
                out.append({"versao": v, "n": n, "mediana_v0_ns": t[("v0", n)],
                            "mediana_versao_ns": t[(v, n)], "ganho": t[("v0", n)] / t[(v, n)]})
    return out


def _ajustes(linhas):
    """Ajuste t(n) ≈ k·f(n) por mínimos quadrados pela origem, só com n >= 100
    (para v0, n >= 15), e razão t/f(n) no menor e no maior n."""
    out = []
    for v in VERSOES:
        pts = [(l["f_n"], l["mediana_ns"], l["n"]) for l in linhas if l["versao"] == v]
        corte = 15 if v == "v0" else 100
        uso = [p for p in pts if p[2] >= corte] or pts
        k = sum(f * t for f, t, _ in uso) / sum(f * f for f, _, _ in uso)
        media = statistics.fmean(t for _, t, _ in uso)
        ss_res = sum((t - k * f) ** 2 for f, t, _ in uso)
        ss_tot = sum((t - media) ** 2 for _, t, _ in uso)
        razoes = [t / f for f, t, _ in uso]
        # inclinação de log t × log n (polinomial) e base de t × n (exponencial, v0)
        xs, ys = [math.log(n) for _, _, n in uso], [math.log(t) for _, t, _ in uso]
        expoente = _inclinacao(xs, ys)
        base = math.exp(_inclinacao([n for _, _, n in uso], ys))
        out.append({"versao": v, "n_min": uso[0][2], "n_max": uso[-1][2], "k_ns_por_primitiva": k,
                    "r2": 1 - ss_res / ss_tot if ss_tot else 1.0,
                    "razao_n_min": razoes[0], "razao_n_max": razoes[-1],
                    "variacao_razao": razoes[-1] / razoes[0],
                    "expoente_loglog": expoente, "base_exponencial": base})
    return out


def _inclinacao(xs, ys):
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def recalcular_ajuste(pasta: Path) -> None:
    """Refaz ajuste.csv a partir de medicoes.csv (sem medir de novo)."""
    with (pasta / "medicoes.csv").open(encoding="utf-8") as fp:
        linhas = [{**l, "n": int(l["n"]), "f_n": int(l["f_n"]), "mediana_ns": float(l["mediana_ns"])}
                  for l in csv.DictReader(fp)]
    _csv(pasta / "ajuste.csv", _ajustes(linhas))


def main(argv=None):
    p = argparse.ArgumentParser(description="Executa o experimento e grava CSVs (e gráficos).")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--rapido", action="store_true", help="8 tamanhos por versão, para conferência rápida")
    g.add_argument("--completo", action="store_true", help="inclui v0 com n = 34 (mais lento)")
    p.add_argument("--saida", type=Path, default=RAIZ / "results", help="pasta dos CSVs/PNGs")
    p.add_argument("--sem-graficos", action="store_true", help="não gera os PNGs")
    a = p.parse_args(argv)
    modo = "rapido" if a.rapido else "completo" if a.completo else "padrao"
    pasta = executar(a.saida, modo)
    if not a.sem_graficos:
        from experiments.graficos import gerar
        for arq in gerar(pasta):
            print(f"  gráfico: {arq}")


if __name__ == "__main__":
    main()
