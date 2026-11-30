"""
Experimento (Etapa 4) e prova de Θ da v0 (Etapa 1).

Mede o tempo das versões LIMPAS (fib), sem o contador, e gera:
  resultados/tempos.csv          versão, n, tempo mediano, f(n), tempo ÷ f(n)
  resultados/contador.csv        primitivas contadas × f(n) teórica
  resultados/theta_v0.csv        tabela c1·g(n) | f(n) | c2·g(n) da v0
  resultados/maquina.txt         processador, sistema e Python usados
  resultados/grafico_tempo.png   tempo × n, todas as versões (escala log)
  resultados/grafico_razao.png   tempo ÷ f(n) × n
  resultados/grafico_theta_v0.png  as três curvas da prova de Θ

Regras do projeto seguidas:
  - pelo menos 8 tamanhos de n e 5 repetições por tamanho (usa a mediana);
  - só o algoritmo dentro do cronômetro (time.perf_counter);
  - versões muito rápidas rodam várias vezes seguidas e o tempo é dividido
    pelo número de chamadas;
  - a v0 para no maior n viável (o projeto permite).

Rodar:
  python experimento.py              rápido: recursivas até n = 32
  python experimento.py --completo   recursivas até n = 40 (vários minutos)
"""
import csv
import gc
import os
import platform
import statistics
import sys
import time

from versoes import v0, v1, v2, v3, v4, v5, v6

REPETICOES = 5
TEMPO_MINIMO = 0.02      # cada medição dura pelo menos 20 ms

RECURSIVAS = [v0, v1, v2]
ITERATIVAS = [v3, v4, v5, v6]
NS_RECURSIVAS = [10, 14, 18, 22, 25, 28, 30, 32]
NS_RECURSIVAS_COMPLETO = [10, 15, 20, 25, 30, 35, 38, 40]
NS_ITERATIVAS = [10, 20, 30, 40, 50, 60, 70, 80, 90]
N_MAX_CONTADOR_RECURSIVAS = 25

PASTA = "resultados"
PHI = (1 + 5 ** 0.5) / 2


def nome(versao) -> str:
    return versao.__name__.split(".")[-1]


def f_pior(versao, n: int) -> int:
    return versao.f_pior(n) if versao is v6 else versao.f(n)


def tempo_de_uma_chamada(fib, n: int) -> float:
    """Mediana de 5 medições do tempo de UMA chamada de fib(n), em segundos."""
    vezes = 1
    while True:                                  # calibra quantas chamadas cabem em 20 ms
        inicio = time.perf_counter()
        for _ in range(vezes):
            fib(n)
        if time.perf_counter() - inicio >= TEMPO_MINIMO:
            break
        vezes *= 2
    medicoes = []
    for _ in range(REPETICOES):
        gc.disable()
        inicio = time.perf_counter()
        for _ in range(vezes):
            fib(n)
        fim = time.perf_counter()
        gc.enable()
        medicoes.append((fim - inicio) / vezes)
    return statistics.median(medicoes)


def medir_tempos(ns_recursivas):
    linhas = []
    todos_ns = sorted(set(ns_recursivas) | set(NS_ITERATIVAS))
    for versao in RECURSIVAS + ITERATIVAS:
        ns = ns_recursivas if versao in RECURSIVAS else todos_ns
        for n in ns:
            t = tempo_de_uma_chamada(versao.fib, n)
            fn = f_pior(versao, n)
            linhas.append({"versao": nome(versao), "n": n, "tempo_s": t,
                           "f_n": fn, "tempo_por_primitiva_s": t / fn})
            print(f"  {nome(versao)}  n = {n:3}   {t * 1e6:14.3f} µs")
    return linhas


def conferir_contador():
    linhas = []
    for versao in RECURSIVAS + ITERATIVAS:
        ns = range(N_MAX_CONTADOR_RECURSIVAS + 1) if versao in RECURSIVAS else range(91)
        for n in ns:
            _, contado = versao.contar(n)
            linhas.append({"versao": nome(versao), "n": n, "contado": contado,
                           "f_n": versao.f(n), "bate": contado == versao.f(n)})
    return linhas


def tabela_theta_v0(c1=3, c2=9, ns=(1, 2, 3, 4, 5, 10, 15, 20, 25, 30)):
    linhas = []
    for n in ns:
        g = PHI ** n
        fn = v0.f(n)
        linhas.append({"n": n, "c1_g": c1 * g, "f_n": fn, "c2_g": c2 * g,
                       "fecha": c1 * g <= fn <= c2 * g})
    return linhas


def _celula(valor):
    if isinstance(valor, bool):
        return "sim" if valor else "não"
    if isinstance(valor, float):
        return f"{valor:.6e}".replace(".", ",")      # vírgula decimal (Excel em português)
    return valor


def salvar_csv(caminho, linhas):
    with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), delimiter=";")
        escritor.writeheader()
        escritor.writerows({k: _celula(v) for k, v in l.items()} for l in linhas)


def info_maquina() -> str:
    return (f"Processador: {platform.processor() or platform.machine()}\n"
            f"Sistema: {platform.system()} {platform.release()} ({platform.version()})\n"
            f"Python: {sys.version.split()[0]} ({platform.python_implementation()})\n"
            f"Núcleos lógicos: {os.cpu_count()}\n"
            "Memória RAM: anotar manualmente (o Python padrão não informa)\n")


def gerar_graficos(tempos, theta):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("\nmatplotlib não instalado: gráficos não gerados "
              "(pip install -r requirements.txt)")
        return

    versoes = [nome(v) for v in RECURSIVAS + ITERATIVAS]
    for chave, arquivo, titulo, rotulo in (
            ("tempo_s", "grafico_tempo.png", "Tempo × n", "tempo de uma chamada (s)"),
            ("tempo_por_primitiva_s", "grafico_razao.png", "Tempo ÷ f(n) × n",
             "tempo por primitiva (s)")):
        fig, ax = plt.subplots(figsize=(10, 6))
        for ver in versoes:
            pts = [l for l in tempos if l["versao"] == ver]
            ax.plot([l["n"] for l in pts], [l[chave] for l in pts],
                    marker="o", linewidth=2, label=ver)
        ax.set_yscale("log")
        ax.set_xlabel("n")
        ax.set_ylabel(rotulo + " — escala log")
        ax.set_title(titulo)
        ax.grid(True, which="both", linestyle="--", alpha=0.3)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(PASTA, arquivo), dpi=150)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 6))
    ns = [l["n"] for l in theta]
    ax.plot(ns, [l["c1_g"] for l in theta], marker="o", label="c₁·g(n) = 3·φⁿ")
    ax.plot(ns, [l["f_n"] for l in theta], marker="o", linewidth=2.5, label="f(n) = T(n) da v0")
    ax.plot(ns, [l["c2_g"] for l in theta], marker="o", label="c₂·g(n) = 9·φⁿ")
    ax.axvline(2, color="gray", linestyle=":", label="n₀ = 2")
    ax.set_yscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel("primitivas — escala log")
    ax.set_title("Prova de Θ da v0: 3·φⁿ ≤ T(n) ≤ 9·φⁿ para n ≥ 2")
    ax.grid(True, which="both", linestyle="--", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(PASTA, "grafico_theta_v0.png"), dpi=150)
    plt.close(fig)
    print(f"\nGráficos salvos em {PASTA}/")


def main():
    completo = "--completo" in sys.argv
    ns_recursivas = NS_RECURSIVAS_COMPLETO if completo else NS_RECURSIVAS
    os.makedirs(PASTA, exist_ok=True)

    print(info_maquina())
    with open(os.path.join(PASTA, "maquina.txt"), "w", encoding="utf-8") as arquivo:
        arquivo.write(info_maquina())

    print("1. Contador × f(n)")
    contador = conferir_contador()
    salvar_csv(os.path.join(PASTA, "contador.csv"), contador)
    erros = [l for l in contador if not l["bate"]]
    print("   OK em todos os casos" if not erros else f"   {len(erros)} DIFERENÇAS")

    print("\n2. Prova de Θ da v0 (c1 = 3, c2 = 9, g(n) = φⁿ)")
    theta = tabela_theta_v0()
    salvar_csv(os.path.join(PASTA, "theta_v0.csv"), theta)
    for l in theta:
        print(f"   n = {l['n']:2}   {l['c1_g']:14.1f} | {l['f_n']:12} | {l['c2_g']:14.1f}"
              f"   {'fecha' if l['fecha'] else 'NÃO fecha'}")

    print(f"\n3. Tempos (mediana de {REPETICOES} repetições)")
    tempos = medir_tempos(ns_recursivas)
    salvar_csv(os.path.join(PASTA, "tempos.csv"), tempos)

    n_ganho = max(ns_recursivas)
    t0 = next(l["tempo_s"] for l in tempos if l["versao"] == "v0" and l["n"] == n_ganho)
    t6 = next(l["tempo_s"] for l in tempos if l["versao"] == "v6" and l["n"] == n_ganho)
    print(f"\n4. Ganho total em n = {n_ganho}: v6 é {t0 / t6:,.0f} vezes mais rápida "
          f"que a v0 (na teoria: {v0.f(n_ganho) / v6.f_pior(n_ganho):,.0f} vezes "
          "menos primitivas)".replace(",", "."))

    gerar_graficos(tempos, theta)


if __name__ == "__main__":
    main()
