"""Acionamento e consulta do resultado dos testes."""
from dataclasses import asdict

from src.libs import testes
from src.libs.saida_testes import duracao, numero


def renderizar():
    import streamlit as st

    st.write("Confira se todas as versões calculam Fibonacci corretamente e se a contagem de primitivas acompanha a teoria.")
    with st.expander("O que será verificado", expanded="resultado_testes" not in st.session_state):
        st.markdown("**Equivalência e contadores**  \nValores conhecidos, casos de borda, entradas aleatórias e comparação com f(n).")
        st.markdown("**Suíte automatizada**  \nMemória, árvores, medição de tempo, gráficos, simulação e funcionamento das interfaces.")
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
                st.session_state["resultado_testes"] = {
                    "codigo_saida": r.codigo_saida, "saida": r.saida,
                    "etapas": [asdict(e) for e in r.etapas], "duracao_s": r.duracao_s,
                }
                status.update(label="Testes concluídos" if r.sucesso else "Os testes encontraram falhas",
                              state="complete" if r.sucesso else "error", expanded=False)
    if "resultado_testes" not in st.session_state:
        st.info("Nenhum resultado nesta sessão. Use Executar testes para iniciar a validação.")
        return
    r = st.session_state["resultado_testes"]
    st.subheader("Resultado dos testes")
    if r["codigo_saida"] == 0:
        st.success("Todos os testes passaram.")
    else:
        st.error("Os testes não foram concluídos com sucesso. Consulte os detalhes abaixo.")
    if r.get("etapas"):
        linhas = []
        for etapa in r["etapas"]:
            resumo = etapa["resumo"]
            contagem = (f"{numero(resumo['verificacoes'])} verificações" if "verificacoes" in resumo
                        else f"{numero(resumo['testes'])} testes" if "testes" in resumo else "Consulte o diagnóstico")
            linhas.append({"Etapa": etapa["titulo"],
                           "Estado": "Aprovada" if etapa["codigo_saida"] == 0 else "Falhou",
                           "Executado": contagem, "Duração": duracao(etapa["duracao_s"])})
        st.dataframe(linhas, hide_index=True, width="stretch")
        st.caption(f"Tempo total: {duracao(r['duracao_s'])}. O resultado permanece disponível ao navegar pelo hub.")
    with st.expander("Diagnóstico completo", expanded=r["codigo_saida"] != 0):
        st.code(r["saida"], language="text")
    st.download_button("Baixar relatório dos testes", r["saida"], file_name="testes.txt",
                       mime="text/plain; charset=utf-8")
