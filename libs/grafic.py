import numpy as np
import matplotlib.pyplot as plt


def exibir_grafico(arrays, logaritmico=False):

    if len(arrays) == 0:
        return

    arrays = [np.asarray(a, dtype=float) for a in arrays]

    if any(len(a) == 0 for a in arrays):
        raise ValueError("Os arrays não podem estar vazios.")

    minimo = min(np.min(a) for a in arrays)
    maximo = max(np.max(a) for a in arrays)

    if logaritmico and minimo <= 0:
        raise ValueError("A escala logarítmica exige valores positivos.")

    fig, ax = plt.subplots(
        figsize=(11, 6),
        facecolor="white"
    )

    ax.set_facecolor("white")

    for i, array in enumerate(arrays):

        x = np.arange(len(array))

        if logaritmico:
            y = array

        elif maximo == minimo:
            y = np.zeros_like(array)

        else:
            y = (array - minimo) / (maximo - minimo)

        ax.plot(
            x,
            y,
            label=f"Série {i + 1}",
            linewidth=2.5,
            marker="o",
            markersize=3
        )

    if logaritmico:
        ax.set_yscale("log")
        ax.set_ylabel("Valor (escala logarítmica)")
    else:
        ax.set_ylim(-0.02, 1.02)
        ax.set_ylabel("Valor normalizado")

    ax.set_xlabel("Entrada (n)")
    ax.set_title("Comparação de desempenho", fontsize=18, pad=20)

    ax.grid(True, linestyle="--", alpha=0.15)
    ax.legend(frameon=False)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.show()