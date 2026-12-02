"""Experimento do tema 7 (Fibonacci), conforme as etapas 1, 2 e 4 do PDF.

Na raiz: python -m src.libs.experimento [--completo] [--saida PASTA].
O relógio mede somente chamadas de fib, sem contador, geração ou impressão.
"""
import argparse
import csv
import gc
import json
import math
import os
import platform
import statistics
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Lock

from src.versoes import v0, v1, v2, v3, v4, v5, v6

REPETICOES = 5
TEMPO_MINIMO = 0.02  # alvo de 20 ms por lote na calibração
RECURSIVAS = [v0, v1, v2, v3]
MEMOIZADAS = [v1, v2, v3]
ITERATIVAS = [v4, v5, v6]
AMPLIADAS = [v3, v4, v5, v6]  # Θ(n) ou melhor: ampliação em escala linear
VERSOES = RECURSIVAS + ITERATIVAS
NS_RECURSIVAS = [10, 14, 18, 22, 25, 28, 30, 32]
NS_RECURSIVAS_COMPLETO = [10, 15, 20, 25, 30, 35, 38, 40]
NS_ITERATIVAS = [10, 20, 30, 40, 50, 60, 70, 80, 90]
N_MAX_CONTADOR_RECURSIVAS = 25
PASTA = Path(__file__).resolve().parents[2] / "resultados"
FUSO_HORARIO = timezone(timedelta(hours=-3), "America/Fortaleza")
PHI = (1 + 5 ** 0.5) / 2
C1, C2, N0 = 3, 9, 2
BLOQUEIO_EXPERIMENTO = Lock()

# v1 introduz programação dinâmica; v2-v5 a refinam; v6 usa fast doubling.
# v3 troca a busca sequencial pelo acesso direto; v4 tira a recursão (tabulação).
EVOLUCAO = [
    ("recursão clássica", "T(0)=T(1)=2; T(n)=T(n-1)+T(n-2)+7", "Θ(φⁿ)", False),
    ("memoizar em lista com buscas separadas", "2 se n<=1; 45 se n=2; 4n²+27n-33 se n>=3", "Θ(n²)", True),
    ("reutilizar a posição encontrada na lista", "2 se n<=1; 47 se n=2; 2n²+26n-17 se n>=3", "Θ(n²)", False),
    ("acesso direto: vetor indexado por n", "2 se n<=1; 19n-5 caso contrário", "Θ(n)", False),
    ("tabulação: mesmo vetor, sem recursão", "2 se n<=1; 10n+1 caso contrário", "Θ(n)", False),
    ("guardar só dois valores", "2 se n<=1; 6n caso contrário", "Θ(n)", False),
    ("fast doubling", "19L+P+8; limite de pior caso: 20L+8", "Θ(log n)", True),
]


def nome(versao) -> str:
    return versao.__name__.split(".")[-1]


def f_pior(versao, n: int) -> int:
    return versao.f_pior(n) if versao is v6 else versao.f(n)


def medir_lote(fib, n: int, chamadas: int) -> float:
    """Preserva o estado do GC mesmo se o algoritmo lançar uma exceção."""
    gc_ativo = gc.isenabled()
    gc.disable()
    try:
        inicio = time.perf_counter()
        for _ in range(chamadas):
            fib(n)
        return time.perf_counter() - inicio
    finally:
        if gc_ativo:
            gc.enable()


def medir_repeticoes(fib, n: int):
    chamadas = 1
    # A calibração também aquece o interpretador; não entra nas cinco amostras.
    while medir_lote(fib, n, chamadas) < TEMPO_MINIMO:
        chamadas *= 2
    amostras = []
    for repeticao in range(1, REPETICOES + 1):
        duracao = medir_lote(fib, n, chamadas)
        amostras.append({"repeticao": repeticao, "chamadas": chamadas,
                         "tempo_lote_s": duracao, "tempo_s": duracao / chamadas})
    return amostras


def _imprimir(mensagem):
    print(mensagem, flush=True)


def medir_tempos(ns_recursivas, progresso=None):
    relatar = progresso if progresso is not None else _imprimir
    tempos, medicoes = [], []
    todos_ns = sorted(set(ns_recursivas) | set(NS_ITERATIVAS))
    if len(set(ns_recursivas)) < 8 or REPETICOES < 5:
        raise ValueError("O PDF exige pelo menos 8 tamanhos e 5 repetições.")
    for versao in VERSOES:
        ns = ns_recursivas if versao is v0 else todos_ns
        for n in ns:
            relatar(f"Medindo {nome(versao)}, n = {n}...")
            amostras = medir_repeticoes(versao.fib, n)
            t = statistics.median(a["tempo_s"] for a in amostras)
            # Normaliza pelo custo EXATO desta entrada, inclusive os bits da v6.
            fn = versao.f(n)
            tempos.append({"versao": nome(versao), "n": n, "tempo_s": t,
                           "f_n": fn, "f_pior_n": f_pior(versao, n),
                           "tempo_por_primitiva_s": t / fn,
                           "repeticoes": len(amostras),
                           "chamadas_por_repeticao": amostras[0]["chamadas"]})
            medicoes.extend({"versao": nome(versao), "n": n, **a} for a in amostras)
            relatar(f"Mediana de {nome(versao)}, n = {n}: {t * 1e6:.3f} µs/chamada")
    return tempos, medicoes


def conferir_contador():
    linhas = []
    for versao in VERSOES:
        if versao is v0:
            ns = range(N_MAX_CONTADOR_RECURSIVAS + 1)
        elif versao in MEMOIZADAS:
            ns = range(91)
        else:
            ns = [*range(91), 1000]
        for n in ns:
            resultado, contado = versao.contar(n)
            fn, pior = versao.f(n), f_pior(versao, n)
            linhas.append({"versao": nome(versao), "n": n, "contado": contado,
                           "f_n": fn, "f_pior_n": pior, "bate": contado == fn,
                           "saida_correta": resultado == v4.fib(n),
                           "dentro_limite_pior": contado <= pior})
    return linhas


def tabela_theta_v0(c1=C1, c2=C2, ns=(2, 3, 4, 5, 10, 15, 20, 25, 30, 35, 40)):
    linhas = []
    for n in ns:
        g, fn = PHI ** n, v0.f(n)
        linhas.append({"n": n, "c1_g": c1 * g, "f_n": fn, "c2_g": c2 * g,
                       "fecha": c1 * g <= fn <= c2 * g})
    return linhas


def tabela_evolucao():
    linhas, anterior = [], None
    for versao, (mudou, formula, classe, troca) in zip(VERSOES, EVOLUCAO):
        custo = f_pior(versao, 1000)
        if anterior is not None and custo >= anterior:
            raise ValueError(f"{nome(versao)} não reduz f(1.000).")
        linhas.append({"versao": nome(versao), "mudanca": mudou, "f_n": formula,
                       "classe_theta": classe, "troca_estrategia": troca,
                       "f_1000": custo,
                       "primitivas_a_menos": "" if anterior is None else anterior - custo})
        anterior = custo
    return linhas


def calcular_ganhos(tempos):
    por_versao = {nome(v): {l["n"]: l for l in tempos if l["versao"] == nome(v)}
                  for v in VERSOES}
    linhas = []
    pares = [("v0", "v6")] + [(f"v{i}", f"v{i+1}") for i in range(6)]
    for anterior, atual in pares:
        n = max(por_versao[anterior].keys() & por_versao[atual].keys())
        a, b = por_versao[anterior][n], por_versao[atual][n]
        linhas.append({"referencia": anterior, "comparada": atual, "n": n,
                       "tempo_referencia_s": a["tempo_s"], "tempo_comparada_s": b["tempo_s"],
                       "ganho_tempo": a["tempo_s"] / b["tempo_s"],
                       "ganho_primitivas": a["f_n"] / b["f_n"]})
    return linhas


def _celula(valor):
    if isinstance(valor, bool):
        return "sim" if valor else "não"
    if isinstance(valor, float):
        return f"{valor:.12e}".replace(".", ",")
    return valor


def salvar_csv(caminho, linhas):
    with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), delimiter=";")
        escritor.writeheader()
        escritor.writerows({k: _celula(v) for k, v in linha.items()} for linha in linhas)


def criar_pasta_execucao(base: Path, inicio: datetime) -> Path:
    """Reserva uma pasta por execução, sem reutilizar resultados existentes."""
    base.mkdir(parents=True, exist_ok=True)
    nome = inicio.strftime("%Y-%m-%d_%H-%M-%S")
    sufixo = 0
    while True:
        pasta = base / (nome if sufixo == 0 else f"{nome}_{sufixo:02d}")
        try:
            pasta.mkdir()
            return pasta
        except FileExistsError:
            sufixo += 1


def memoria_total_bytes():
    """Consulta a RAM física com a biblioteca padrão, no Windows ou Unix."""
    if os.name == "nt":
        import ctypes

        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", ctypes.c_uint32), ("load", ctypes.c_uint32)] + [
                (campo, ctypes.c_uint64) for campo in
                ("total_phys", "avail_phys", "total_page", "avail_page",
                 "total_virtual", "avail_virtual", "avail_extended")]

        status = MemoryStatus()
        status.length = ctypes.sizeof(status)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return status.total_phys
        return None
    try:
        return os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
    except (AttributeError, OSError, ValueError):
        return None


def dados_maquina():
    processador = platform.processor() or platform.machine()
    if os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as chave:
                processador = winreg.QueryValueEx(chave, "ProcessorNameString")[0].strip()
        except OSError:
            pass
    return {"processador": processador, "memoria_ram_bytes": memoria_total_bytes(),
            "sistema": f"{platform.system()} {platform.release()} ({platform.version()})",
            "python": f"{sys.version.split()[0]} ({platform.python_implementation()})",
            "arquitetura": platform.machine(), "nucleos_logicos": os.cpu_count()}


def info_maquina(dados=None) -> str:
    dados = dados if dados is not None else dados_maquina()
    ram = dados["memoria_ram_bytes"]
    memoria = f"{ram / 1024**3:.2f} GiB ({ram} bytes)" if ram else "não detectada; informar no relatório"
    return (f"Processador: {dados['processador']}\nMemória RAM: {memoria}\n"
            f"Sistema: {dados['sistema']}\nPython: {dados['python']}\n"
            f"Arquitetura: {dados['arquitetura']}\nNúcleos lógicos: {dados['nucleos_logicos']}\n")


def carregar_pyplot():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as erro:
        raise RuntimeError("Os gráficos são obrigatórios. Instale as dependências com "
                           "python -m pip install -r requirements.txt.") from erro
    return plt


def gerar_graficos(tempos, theta, pasta=PASTA):
    """Salva os gráficos de tempo, primitivas, normalização e limites de Θ."""
    series = {nome(v): [] for v in VERSOES}
    vistos = set()
    for linha in tempos:
        versao, n = linha["versao"], linha["n"]
        if versao not in series:
            raise ValueError(f"Versão desconhecida nos tempos: {versao}.")
        if not math.isfinite(n) or n < 0:
            raise ValueError("Os valores de n devem ser finitos e não negativos.")
        if (versao, n) in vistos:
            raise ValueError(f"Ponto duplicado: {versao}, n={n}.")
        for campo in ("tempo_s", "f_n"):
            if not math.isfinite(linha[campo]) or linha[campo] <= 0:
                raise ValueError(f"{campo} deve ser positivo e finito: {versao}, n={n}.")
        vistos.add((versao, n))
        series[versao].append(linha)
    if any(not pontos for pontos in series.values()):
        raise ValueError("Informe tempos de todas as versões, de v0 a v6.")
    for pontos in series.values():
        pontos.sort(key=lambda linha: linha["n"])
    theta = sorted(theta, key=lambda linha: linha["n"])
    if not theta or any(not math.isfinite(linha[campo]) or linha[campo] <= 0
                        for linha in theta for campo in ("c1_g", "f_n", "c2_g")):
        raise ValueError("A tabela de Θ deve conter custos positivos e finitos.")

    plt = carregar_pyplot()
    from matplotlib.ticker import EngFormatter, MaxNLocator

    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    arquivos = []
    cores = ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#333333")
    marcadores = ("o", "s", "^", "D", "v", "P", "X")
    estilos = {nome(v): (cores[i], marcadores[i]) for i, v in enumerate(VERSOES)}
    descricoes = {nome(v): dados[0] for v, dados in zip(VERSOES, EVOLUCAO)}

    def configurar(ax, titulo, rotulo, logaritmico=False):
        ax.set_title(titulo, loc="left", pad=16, fontweight="bold")
        ax.set_xlabel("Entrada n")
        ax.set_ylabel(rotulo)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        if logaritmico:
            ax.set_yscale("log")
        else:
            ax.set_ylim(bottom=0)
        ax.grid(True, which="major", color="#dddddd", linewidth=0.7)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1), borderaxespad=0, frameon=False)

    # A comparação geral mantém v0–v6 no mesmo plano, como exige o PDF.
    for arquivo, titulo, rotulo, versoes, valor, logaritmico in (
            ("grafico_tempo.png", "Tempo × n · todas as versões", "Tempo mediano por chamada (escala log)",
             VERSOES, lambda l: l["tempo_s"], True),
            ("grafico_primitivas.png", "Contagem de primitivas × n · todas as versões",
             "Número de primitivas · f(n) (escala log)", VERSOES, lambda l: l["f_n"], True),
            ("grafico_razao.png", "Tempo ÷ f(n) × n", "Tempo mediano por primitiva (ns)",
             VERSOES, lambda l: l["tempo_s"] / l["f_n"] * 1e9, False),
            ("grafico_tempo_iterativas.png", "Tempo × n · detalhe de v3 a v6",
             "Tempo mediano por chamada (µs)", AMPLIADAS, lambda l: l["tempo_s"] * 1e6, False)):
        fig, ax = plt.subplots(figsize=(12, 6), layout="constrained")
        try:
            for versao in versoes:
                ver = nome(versao)
                pts = series[ver]
                cor, marcador = estilos[ver]
                ax.plot([l["n"] for l in pts], [valor(l) for l in pts],
                        color=cor, marker=marcador, markersize=5, linewidth=1.8,
                        label=f"{ver} · {descricoes[ver]}")
            configurar(ax, titulo, rotulo, logaritmico)
            if arquivo == "grafico_tempo.png":
                ax.yaxis.set_major_formatter(EngFormatter(unit="s"))
            caminho = pasta / arquivo
            fig.savefig(caminho, dpi=200, bbox_inches="tight")
            arquivos.append(caminho)
        finally:
            plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 6), layout="constrained")
    try:
        ns = [l["n"] for l in theta]
        # As legendas usam os limites recebidos, inclusive em tabelas com outros c1/c2.
        c1 = theta[0]["c1_g"] / PHI ** ns[0]
        c2 = theta[0]["c2_g"] / PHI ** ns[0]
        ax.plot(ns, [l["c1_g"] for l in theta], color=cores[0], marker="v",
                linestyle="--", label=f"c₁·φⁿ = {c1:g}·φⁿ")
        ax.plot(ns, [l["f_n"] for l in theta], color=cores[1], marker="o",
                linewidth=2.2, label="T(n) da v0")
        ax.plot(ns, [l["c2_g"] for l in theta], color=cores[2], marker="^",
                linestyle="--", label=f"c₂·φⁿ = {c2:g}·φⁿ")
        ax.axvline(N0, color="#777777", linestyle=":", label=f"n₀ = {N0}")
        configurar(ax, "Limites de Θ(φⁿ) da v0", "Número de primitivas (escala log)", True)
        caminho = pasta / "grafico_theta_v0.png"
        fig.savefig(caminho, dpi=200, bbox_inches="tight")
        arquivos.append(caminho)
    finally:
        plt.close(fig)
    return arquivos


def executar_experimento(saida=PASTA, completo=False, progresso=None) -> Path:
    """Executa a coleta compartilhada pelos clientes e devolve a pasta criada.

    O callback de progresso roda fora dos trechos cronometrados.
    """
    if not BLOQUEIO_EXPERIMENTO.acquire(blocking=False):
        raise RuntimeError("Já há um experimento em andamento. Aguarde sua conclusão e tente novamente.")
    try:
        return _executar_experimento(saida, completo, progresso)
    finally:
        BLOQUEIO_EXPERIMENTO.release()


def _executar_experimento(saida, completo, progresso):
    relatar = progresso if progresso is not None else _imprimir
    inicio = datetime.now(FUSO_HORARIO)
    carregar_pyplot()  # verifica a dependência antes das medições demoradas
    ns_recursivas = NS_RECURSIVAS_COMPLETO if completo else NS_RECURSIVAS
    pasta = criar_pasta_execucao(Path(saida).expanduser().resolve(), inicio)
    relatar(f"Pasta desta execução: {pasta}")
    maquina = dados_maquina()
    relatar(info_maquina(maquina))
    (pasta / "maquina.txt").write_text(info_maquina(maquina), encoding="utf-8")

    relatar("1. Contador × f(n) e saída do algoritmo")
    contador = conferir_contador()
    salvar_csv(pasta / "contador.csv", contador)
    if any(not (l["bate"] and l["saida_correta"] and l["dentro_limite_pior"]) for l in contador):
        raise RuntimeError("Contador ou saída incorretos. Consulte contador.csv; tempos não medidos.")
    relatar(f"OK nos {len(contador)} casos")

    relatar(f"2. Θ da v0: c1={C1}, c2={C2}, n0={N0}, g(n)=φⁿ")
    theta = tabela_theta_v0()
    if not all(l["fecha"] for l in theta):
        raise RuntimeError("As constantes de Θ não limitam T(n).")
    salvar_csv(pasta / "theta_v0.csv", theta)
    salvar_csv(pasta / "evolucao.csv", tabela_evolucao())

    relatar(f"3. Tempos: mediana de {REPETICOES} repetições por entrada")
    tempos, medicoes = medir_tempos(ns_recursivas, progresso=relatar)
    salvar_csv(pasta / "tempos.csv", tempos)
    salvar_csv(pasta / "medicoes.csv", medicoes)
    ganhos = calcular_ganhos(tempos)
    salvar_csv(pasta / "ganhos.csv", ganhos)
    graficos = gerar_graficos(tempos, theta, pasta)

    metadados = {"inicio_utc": inicio.astimezone(timezone.utc).isoformat(),
                 "inicio_local": inicio.isoformat(), "fuso_horario": FUSO_HORARIO.tzname(None),
                 "fim_utc": datetime.now(timezone.utc).isoformat(),
                 "modo": "completo" if completo else "rapido", "maquina": maquina,
                 "repeticoes": REPETICOES, "alvo_calibracao_s": TEMPO_MINIMO,
                 "relogio": "time.perf_counter", "gc_durante_lote": False,
                 "n_v0": ns_recursivas,
                 "n_memoizadas": sorted(set(ns_recursivas) | set(NS_ITERATIVAS)),
                 "n_iterativas": sorted(set(ns_recursivas) | set(NS_ITERATIVAS)),
                 "limites_contador": {"v0": 25, "v1_a_v3": 90, "v4_a_v6": [90, 1000]},
                 "memoizacao": "lista de pares com busca linear; v1: buscas separadas; v2: reutiliza a posição; novo cache por chamada",
                 "theta_v0": {"c1": C1, "c2": C2, "n0": N0, "g": "phi**n"},
                 "normalizacao": "f(n) exata; f_pior_n registra separadamente o limite da v6"}
    (pasta / "metadados.json").write_text(json.dumps(metadados, ensure_ascii=False, indent=2) + "\n",
                                         encoding="utf-8")
    total = ganhos[0]
    relatar(f"4. Em n={total['n']}, v6 é {total['ganho_tempo']:.2f} vezes mais rápida que v0 "
            f"({total['ganho_primitivas']:.2f} vezes menos primitivas).")
    relatar(f"Resultados e {len(graficos)} gráficos salvos em {pasta}")
    return pasta


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--completo", action="store_true", help="medir a v0 até n=40")
    parser.add_argument("--saida", type=Path, default=PASTA,
                        help="pasta base; cada execução cria uma subpasta com data e hora")
    args = parser.parse_args(argv)
    executar_experimento(saida=args.saida, completo=args.completo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
