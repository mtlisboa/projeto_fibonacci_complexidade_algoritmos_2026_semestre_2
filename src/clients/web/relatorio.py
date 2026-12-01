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
    st.caption("Relatório atualizado: v1/v2 com busca linear em listas, cinco gráficos e coleta de 01/12/2026 às 18:08:39. Os registros completos estão em resultados/2026-12-01_18-08-39/.")
    st.download_button("Baixar relatório em PDF", pdf, file_name=RELATORIO.name,
                       mime="application/pdf", key="baixar_relatorio")
    st.pdf(pdf, height=850, key="visualizador_relatorio",
           alt="Relatório de análise, refatoração e avaliação experimental de Fibonacci")
