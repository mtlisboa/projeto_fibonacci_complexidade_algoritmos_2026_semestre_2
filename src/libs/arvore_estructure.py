from dataclasses import dataclass
import shutil
from typing import Optional

largura_terminal = shutil.get_terminal_size().columns



@dataclass
class NodeFib:
    value: int
    result: Optional[int] = None
    left: Optional["NodeFib"] = None
    right: Optional["NodeFib"] = None




def buscar_na_arvore(no, alvo):
    if no is None:
        return False

    if no.value == alvo:
        return True

    return (
        buscar_na_arvore(no.left, alvo)
        or buscar_na_arvore(no.right, alvo)
    )


def altura(no):
    if no is None:
        return 0

    return 1 + max(altura(no.left), altura(no.right))


def exibir_arvore(raiz):
    if raiz is None:
        return

    h = altura(raiz)
    largura_terminal = shutil.get_terminal_size().columns

    posicoes = []
    conexoes = []
    cursor = 0

    def posicionar(no, nivel):
        nonlocal cursor

        if no is None:
            return None

        esquerda = posicionar(no.left, nivel + 1)

        tamanho = max(
            len(str(no.value)),
            len(str(no.result))
        )

        if no.left is None and no.right is None:
            coluna = cursor + tamanho // 2
            cursor += tamanho + 2

        else:
            direita = posicionar(no.right, nivel + 1)

            if esquerda is not None and direita is not None:
                coluna = (esquerda + direita) // 2
            elif esquerda is not None:
                coluna = esquerda
            else:
                coluna = direita

            if esquerda is not None:
                conexoes.append(
                    (nivel, coluna, esquerda, "/", "\\")
                )

            if direita is not None:
                conexoes.append(
                    (nivel, coluna, direita, "\\", "/")
                )

        posicoes.append((no, nivel, coluna))

        return coluna

    posicionar(raiz, 0)

    inicio = min(
        coluna - max(
            len(str(no.value)),
            len(str(no.result))
        ) // 2
        for no, nivel, coluna in posicoes
    )

    fim = max(
        coluna + (
            max(
                len(str(no.value)),
                len(str(no.result))
            ) + 1
        ) // 2
        for no, nivel, coluna in posicoes
    )

    largura = fim - inicio

    superior = [
        [" "] * largura
        for _ in range(2 * h - 1)
    ]

    inferior = [
        [" "] * largura
        for _ in range(2 * h - 1)
    ]

    def escrever(matriz, linha, coluna, valor):
        texto = str(valor)
        inicio_texto = coluna - len(texto) // 2

        for i, caractere in enumerate(texto):
            matriz[linha][inicio_texto + i] = caractere

    for no, nivel, coluna in posicoes:
        coluna -= inicio

        escrever(superior, nivel * 2, coluna, no.value)
        escrever(inferior, nivel * 2, coluna, no.result)

    for nivel, pai, filho, simbolo_sup, simbolo_inf in conexoes:
        coluna = (pai + filho) // 2 - inicio

        superior[nivel * 2 + 1][coluna] = simbolo_sup
        inferior[nivel * 2 + 1][coluna] = simbolo_inf

    # CENTRALIZAÇÃO HORIZONTAL
    margem = max(0, (largura_terminal - largura) // 2)
    espaco = " " * margem

    print()
    print("REGISTRO DA EXECUÇÃO".center(largura_terminal))
    print()

    for linha in superior:
        print(espaco + "".join(linha).rstrip())

    print(espaco + "-" * largura)

    for linha in reversed(inferior):
        print(espaco + "".join(linha).rstrip())

    print()
    print("RESULTADOS DE CADA NÓ".center(largura_terminal))

    if largura > largura_terminal:
        print(
            f"\nAviso: árvore com {largura} colunas. "
            f"Terminal com {largura_terminal} colunas."
        )