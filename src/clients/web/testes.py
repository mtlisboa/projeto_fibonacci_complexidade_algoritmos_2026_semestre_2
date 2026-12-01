"""Acionamento e consulta do resultado dos testes."""
from src.libs import testes


def renderizar():
    import streamlit as st

    st.write("Verifique a equivalência das versões, os contadores e a suíte automatizada do projeto.")
    st.caption("As duas etapas são executadas em sequência. Uma falha em qualquer etapa resulta em falha da validação.")
    if st.button("Executar testes", type="primary", key="executar_testes"):
        st.session_state.pop("resultado_testes", None)
        with st.status("Executando os testes…", expanded=True) as status:
            andamento = st.empty()
            try:
                r = testes.executar_testes(progresso=lambda texto: andamento.text(texto.rstrip()))
            except Exception as erro:
                st.session_state["resultado_testes"] = {"codigo_saida": 1, "saida": str(erro)}
                status.update(label="Não foi possível concluir os testes", state="error")
            else:
                st.session_state["resultado_testes"] = {"codigo_saida": r.codigo_saida, "saida": r.saida}
                status.update(label="Testes concluídos" if r.sucesso else "Os testes encontraram falhas",
                              state="complete" if r.sucesso else "error", expanded=False)
    if "resultado_testes" not in st.session_state:
        st.info("Execute os testes para consultar aqui o diagnóstico completo.")
        return
    r = st.session_state["resultado_testes"]
    st.subheader("Resultado dos testes")
    if r["codigo_saida"] == 0:
        st.success("Todos os testes passaram.")
    else:
        st.error("Os testes não foram concluídos com sucesso. Consulte os detalhes abaixo.")
    with st.expander("Saída dos testes", expanded=r["codigo_saida"] != 0):
        st.code(r["saida"], language="text")
    st.download_button("Baixar relatório dos testes", r["saida"], file_name="testes.txt",
                       mime="text/plain; charset=utf-8")
