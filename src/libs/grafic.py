import numpy as np
import matplotlib.pyplot as plt

def exibir_grafico(arrays, logaritmico=False, n=None, funcoes=None):
    """Exibe valores reais; n informa as entradas, sem normalização implícita."""

    if len(arrays) == 0:
        return

    arrays = [np.asarray(a, dtype=float) for a in arrays]

    if any(a.ndim != 1 or len(a) == 0 or not np.all(np.isfinite(a)) for a in arrays):
        raise ValueError("As séries devem ser vetores não vazios com valores finitos.")

    if n is not None:
        n = np.asarray(n, dtype=float)
        if n.ndim != 1 or len(n) < max(len(a) for a in arrays) or not np.all(np.isfinite(n)):
            raise ValueError("Informe um valor de n finito para cada ponto das séries.")
    if funcoes is not None:
        if n is None:
            raise ValueError("Informe os valores de n para calcular tempo/f(n).")
        if len(funcoes) != len(arrays):
            raise ValueError("Informe uma função para cada versão.")
        if any(np.any(a <= 0) for a in arrays):
            raise ValueError("Os tempos devem ser positivos.")
        complexidades = [np.asarray([funcao(int(k)) for k in n[:len(array)]], dtype=float)
                         for array, funcao in zip(arrays, funcoes)]
        if any(np.any(c <= 0) or not np.all(np.isfinite(c)) for c in complexidades):
            raise ValueError("f(n) deve ser positiva e finita.")

    minimo = min(np.min(a) for a in arrays)

    if logaritmico and minimo <= 0:
        raise ValueError("A escala logarítmica exige valores positivos.")

    fig, ax = plt.subplots(
        figsize=(11, 6),
        facecolor="white"
    )

    ax.set_facecolor("white")

    for i, array in enumerate(arrays):

        x = np.arange(len(array)) if n is None else n[:len(array)]

        ax.plot(
            x,
            array,
            label=f"Série {i + 1}",
            linewidth=2.5,
            marker="o",
            markersize=3
        )

    if logaritmico:
        ax.set_yscale("log")
        ax.set_ylabel("Valor (escala logarítmica)")
    else:
        ax.set_ylabel("Valor")

    ax.set_xlabel("Índice" if n is None else "Entrada (n)")
    ax.set_title("Comparação de desempenho", fontsize=18, pad=20)

    ax.grid(True, linestyle="--", alpha=0.15)
    ax.legend(frameon=False)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    try:
        plt.show()
    finally:
        plt.close(fig)

    # Compatibilidade com os estudos que fornecem tempos e fórmulas.
    if funcoes is not None:

        graficos = [
            ("Tempo de execução", "Tempo (s)"),
            ("Validação da complexidade", "Tempo / f(n)")
        ]

        for tipo, (titulo, eixo_y) in enumerate(graficos):

            fig, ax = plt.subplots(
                figsize=(11, 6),
                facecolor="white"
            )

            ax.set_facecolor("white")

            for i, array in enumerate(arrays):

                x = np.asarray(n[:len(array)])

                if tipo == 0:
                    y = array

                else:
                    y = array / complexidades[i]

                ax.plot(
                    x,
                    y,
                    label=f"v{i}",
                    linewidth=2.5,
                    marker="o",
                    markersize=3
                )

            if logaritmico:
                ax.set_yscale("log")

            ax.set_xlabel("Entrada (n)")
            ax.set_ylabel(eixo_y)
            ax.set_title(titulo, fontsize=18, pad=20)

            ax.grid(True, linestyle="--", alpha=0.15)
            ax.legend(frameon=False)

            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

            plt.tight_layout()
            try:
                plt.show()
            finally:
                plt.close(fig)
