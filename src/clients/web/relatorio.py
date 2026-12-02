"""Leitura do relatório final já registrado na raiz, sem montagem de documentos."""
import json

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
    try:
        meta = json.loads((RELATORIO.parent / "relatorio/conteudo.json").read_text(encoding="utf-8"))["metadata"]
        st.caption(f"{meta['integrantes']} · coleta {meta['coleta']}")
    except (OSError, ValueError, KeyError):
        pass
    st.download_button("Baixar relatório em PDF", pdf, file_name=RELATORIO.name,
                       mime="application/pdf", key="baixar_relatorio")
    st.pdf(pdf, height=850, key="visualizador_relatorio",
           alt="Relatório de análise, refatoração e avaliação experimental de Fibonacci")
