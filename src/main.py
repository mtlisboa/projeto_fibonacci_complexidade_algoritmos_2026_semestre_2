"""Escolhe o cliente: python -m src.main --client terminal|browser."""
import argparse
import sys
from pathlib import Path

# Permite também a chamada direta: python src/main.py --client terminal.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.libs.experimento import PASTA


def porta_valida(valor):
    porta = int(valor)
    if not 1 <= porta <= 65535:
        raise argparse.ArgumentTypeError("A porta deve estar entre 1 e 65535.")
    return porta


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--client", choices=("terminal", "browser"), default="terminal",
                        help="interface de execução (padrão: terminal)")
    parser.add_argument("--completo", action="store_true", help="iniciar com o modo completo selecionado")
    parser.add_argument("--saida", type=Path, default=PASTA, help="pasta base dos resultados")
    parser.add_argument("--port", type=porta_valida, default=8501, help="porta do Streamlit (padrão: 8501)")
    parser.add_argument("--headless", action="store_true", help="iniciar o Streamlit sem abrir o navegador")
    args = parser.parse_args(argv)
    if args.client == "terminal":
        from src.clients.terminal import executar
        return executar(saida=args.saida, completo=args.completo)
    from src.clients.browser import executar
    return executar(saida=args.saida, completo=args.completo, porta=args.port, headless=args.headless)


if __name__ == "__main__":
    raise SystemExit(main())
