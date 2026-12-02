"""Hub Streamlit com navegação lateral e inicialização do servidor local."""
import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.libs import experimento
from src.clients.web import coleta, comparacao, relatorio, simulacao
from src.clients.web import testes as pagina_testes
GRAFICOS = comparacao.GRAFICOS  # reexportado para os testes

AREAS = ("Simulação", "Experimento", "Relatório", "Testes", "Comparação v0–v6")


def executar(saida=experimento.PASTA, completo=False, porta=8501, headless=False) -> int:
    if importlib.util.find_spec("streamlit") is None:
        print("Streamlit não instalado. Execute: python -m pip install -r requirements.txt", file=sys.stderr)
        return 1
    comando = [sys.executable, "-m", "streamlit", "run", str(Path(__file__).resolve()),
               "--server.address=127.0.0.1", f"--server.port={porta}",
               "--browser.serverAddress=127.0.0.1",
               f"--server.headless={str(headless).lower()}", "--browser.gatherUsageStats=false",
               "--", "--saida", str(Path(saida).expanduser().resolve())]
    if completo:
        comando.append("--completo")
    print(f"Cliente browser: http://127.0.0.1:{porta}\nPressione Ctrl+C para encerrar.", flush=True)
    with subprocess.Popen(comando, cwd=RAIZ) as servidor:
        try:
            return servidor.wait()
        except KeyboardInterrupt:
            servidor.terminate()
            try:
                servidor.wait(timeout=5)
            except subprocess.TimeoutExpired:
                servidor.kill()
                servidor.wait()
            return 0


def renderizar(argv=None):
    import streamlit as st

    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--saida", type=Path, default=experimento.PASTA)
    parser.add_argument("--completo", action="store_true")
    args, _ = parser.parse_known_args(argv)

    st.set_page_config(page_title="Fibonacci · Hub", layout="wide")
    st.html(Path(__file__).parent / "web" / "navegacao.css")
    with st.sidebar:
        st.title("Fibonacci")
        area = st.radio("Navegação", AREAS, key="area", width="stretch")
        st.divider()
        st.caption("Tema claro ou escuro: use o seletor de tema no menu superior (⋮).")
        with st.expander("Configuração de resultados"):
            destino = st.text_input("Pasta de resultados", value=str(args.saida), key="saida")
            st.caption("Novas coletas são salvas em subpastas com data e hora de Fortaleza.")

    st.title(area)
    if area == "Simulação":
        simulacao.renderizar()
    elif area == "Experimento":
        coleta.renderizar(destino, completo=args.completo)
    elif area == "Relatório":
        relatorio.renderizar()
    elif area == "Testes":
        pagina_testes.renderizar()
    else:
        comparacao.renderizar(destino)


if __name__ == "__main__":
    renderizar()
