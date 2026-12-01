"""Leitura do relatório final já registrado na raiz, sem montagem de documentos."""
from src.clients.web import RELATORIO


def renderizar():
    import streamlit as st

    st.write("Leia o relatório do projeto, com a análise das sete versões, os testes e os resultados experimentais.")
    try:
        pdf = RELATORIO.read_bytes()
    except OSError:
        st.info("O relatório não foi encontrado na raiz do projeto.")
        return
    st.caption(RELATORIO.name)
    st.caption("Este PDF documenta a coleta anterior à memoização de v1 e v2. Os resultados da implementação atual estão na área Comparação v0–v6.")
    st.download_button("Baixar relatório em PDF", pdf, file_name=RELATORIO.name,
                       mime="application/pdf", key="baixar_relatorio")
    st.pdf(pdf, height=850, key="visualizador_relatorio",
           alt="Relatório de análise, refatoração e avaliação experimental de Fibonacci")
