"""Execução da coleta experimental e acesso aos resultados pelo hub."""
import logging
from pathlib import Path

from src.libs import experimento

LOGGER = logging.getLogger(__name__)


def abrir_experimento():
    import streamlit as st

    st.session_state["area"] = "Experimento"


def abrir_comparacao():
    import streamlit as st

    st.session_state["area"] = "Comparação v0–v6"
    st.session_state["fonte_comparacao"] = "Minhas execuções"
    st.session_state["execucao"] = st.session_state["ultima_execucao"]


def renderizar(destino, completo=False):
    import streamlit as st

    st.write("Gere um experimento com as sete versões de Fibonacci. A coleta valida os contadores, mede os tempos e salva os CSVs e os cinco gráficos.")
    modo = st.radio("Modo", ("Rápido", "Completo"), index=int(completo), horizontal=True, key="modo",
                    captions=("v0 até n = 32; demais até 90", "v0 até n = 40; vários minutos"))
    st.caption("Cada entrada usa cinco repetições. A execução cria uma pasta com data e hora, preservando as coletas anteriores.")
    st.caption(f"Pasta de resultados: {destino}. Para alterar, use Configuração de resultados na barra lateral.")
    ocupado = experimento.BLOQUEIO_EXPERIMENTO.locked()
    if ocupado:
        st.info("Há uma execução em andamento. Aguarde sua conclusão para iniciar outro experimento.")

    if st.button("Executar experimento", type="primary", key="executar_experimento", disabled=ocupado):
        st.session_state.pop("ultima_execucao", None)
        st.session_state.pop("erro_experimento", None)
        if not destino.strip():
            st.session_state["erro_experimento"] = "Informe a pasta de resultados na barra lateral."
        else:
            with st.status("Executando o experimento…", expanded=True) as status:
                andamento = st.empty()
                try:
                    pasta = experimento.executar_experimento(
                        saida=Path(destino).expanduser().resolve(), completo=modo == "Completo",
                        progresso=andamento.text)
                except Exception as erro:
                    LOGGER.exception("Não foi possível executar a coleta em %s", destino)
                    status.update(label="O experimento não foi concluído", state="error")
                    if isinstance(erro, PermissionError):
                        mensagem = f"Sem permissão para gravar em {destino}. Escolha uma pasta com permissão de escrita na barra lateral e tente novamente."
                    else:
                        mensagem = f"Não foi possível concluir o experimento: {erro}. Corrija o problema e tente novamente."
                    st.session_state["erro_experimento"] = mensagem
                else:
                    st.session_state["ultima_execucao"] = str(pasta)
                    status.update(label="Experimento concluído", state="complete", expanded=False)

    if "erro_experimento" in st.session_state:
        st.error(st.session_state["erro_experimento"])
    if "ultima_execucao" in st.session_state:
        st.success("Coleta concluída. Os resultados estão disponíveis na área de comparação.")
        st.caption(st.session_state["ultima_execucao"])
        st.button("Ver resultados da coleta", on_click=abrir_comparacao)
