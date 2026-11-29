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
    largura = 2 ** h * 4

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
        inicio = coluna - len(texto) // 2

        for i, caractere in enumerate(texto):
            matriz[linha][inicio + i] = caractere

    def posicionar(no, linha, coluna, distancia):
        if no is None:
            return

        # Parâmetro recebido
        escrever(superior, linha, coluna, no.value)

        # Resultado retornado
        escrever(inferior, linha, coluna, no.result)

        if no.left is not None:
            posicao = coluna - distancia // 2

            superior[linha + 1][posicao] = "/"
            inferior[linha + 1][posicao] = "\\"

            posicionar(
                no.left,
                linha + 2,
                coluna - distancia,
                distancia // 2
            )

        if no.right is not None:
            posicao = coluna + distancia // 2

            superior[linha + 1][posicao] = "\\"
            inferior[linha + 1][posicao] = "/"

            posicionar(
                no.right,
                linha + 2,
                coluna + distancia,
                distancia // 2
            )

    posicionar(raiz, 0, largura // 2, largura // 4)

    print("\nCRIAÇÃO DA PILHA\n")

    for linha in superior:
        print("".join(linha).rstrip())

    print("-" * largura)

    for linha in reversed(inferior):
        print("".join(linha).rstrip())

    print("\nRETORNOS DA PILHA")

