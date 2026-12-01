"""Formatação compartilhada dos relatórios de teste, sem dependências extras."""
import os
import re
import sys
import textwrap

MARCADOR_RESUMO = "@@RESUMO_TESTES@@"
LARGURA = 76


def numero(valor: int) -> str:
    return f"{valor:,}".replace(",", ".")


def duracao(segundos: float) -> str:
    return f"{segundos:.2f} s".replace(".", ",")


def cabecalho(titulo: str, subtitulo: str = "") -> str:
    linhas = ["", "=" * LARGURA, titulo, "=" * LARGURA]
    if subtitulo:
        linhas.extend(textwrap.wrap(subtitulo, LARGURA))
    return "\n".join(linhas) + "\n"


def secao(titulo: str) -> str:
    return f"\n{titulo}\n{'-' * LARGURA}\n"


def status(rotulo: str, descricao: str) -> str:
    prefixo = f"  [{rotulo}] "
    return textwrap.fill(descricao, width=LARGURA, initial_indent=prefixo,
                         subsequent_indent=" " * len(prefixo)) + "\n"


def imprimir(texto: str) -> None:
    """Cores apenas no terminal interativo; arquivos e downloads ficam limpos."""
    if sys.stdout.isatty() and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb":
        cores = {"OK": "32", "FALHA": "31", "ERRO": "31", "IGNORADO": "33"}
        texto = re.sub(r"\[(OK|FALHA|ERRO|IGNORADO)\]",
                       lambda m: f"\033[{cores[m[1]]}m{m[0]}\033[0m", texto)
    print(texto, end="", flush=True)
