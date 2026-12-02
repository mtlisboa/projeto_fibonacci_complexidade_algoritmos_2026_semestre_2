"""Comparação de referência e consulta às coletas realizadas pelo usuário."""
import json
from datetime import datetime
from pathlib import Path

from src.clients.web import REFERENCIA
from src.clients.web.coleta import abrir_experimento
from src.libs import experimento

GRAFICOS = {
    "Todas as versões": "grafico_tempo.png",
    "Contagem de primitivas": "grafico_primitivas.png",
    "Versões iterativas": "grafico_tempo_iterativas.png",
    "Tempo por primitiva": "grafico_razao.png",
    "Limites de Θ da v0": "grafico_theta_v0.png",
}


def numero(valor, casas=2):
    return f"{valor:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def listar_execucoes(base):
    if not base.exists():
        return []
    return sorted((p for p in base.iterdir() if p.is_dir() and (p / "metadados.json").is_file()
                   and (p / "tempos.csv").is_file()), reverse=True)


def rotulo_execucao(caminho):
    return Path(caminho).name.replace("_", " · ", 1)


def exibir_coleta(pasta):
    import pandas as pd
    import streamlit as st

    try:
        meta = json.loads((pasta / "metadados.json").read_text(encoding="utf-8"))
        ganhos = pd.read_csv(pasta / "ganhos.csv", sep=";", decimal=",", encoding="utf-8-sig")
        total = ganhos[(ganhos["referencia"] == "v0") & (ganhos["comparada"] == "v6")].iloc[0]
        tempo_v0 = float(total["tempo_referencia_s"])
        tempo_v6 = float(total["tempo_comparada_s"])
        ganho_primitivas = float(total["ganho_primitivas"])
        inicio = meta.get("inicio_local") or meta["inicio_utc"]
        data = datetime.fromisoformat(inicio).astimezone(experimento.FUSO_HORARIO)
    except (OSError, ValueError, KeyError, IndexError) as erro:
        st.error(f"Os resultados desta comparação estão incompletos ou inválidos: {erro}")
        return
    st.caption(f"Coleta de {data:%d/%m/%Y às %H:%M:%S} · modo {meta['modo']} · mediana de cinco médias por lote")
    st.write(f"**Fator de aceleração do tempo (v0/v6): {numero(total['ganho_tempo'])} vezes**, em n = {int(total['n'])}, o maior n medido em comum.")
    st.write(f"Tempos medianos por chamada: **v0 = {numero(tempo_v0, 9)} s**; **v6 = {numero(tempo_v6 * 1e6, 9)} µs**. Para calcular a razão, ambos são convertidos para segundos.")
    st.write(f"**Fator de redução de primitivas (v0/v6): {numero(ganho_primitivas)} vezes**, calculado pela razão entre as contagens teóricas exatas na mesma entrada.")
    with st.expander("Como interpretar as métricas"):
        st.markdown(
            "- **F(n):** número de Fibonacci devolvido; é a saída do algoritmo.\n"
            "- **t(n):** tempo mediano por chamada. Divide-se a duração de cada lote pelo número de chamadas e toma-se a mediana dos cinco resultados.\n"
            "- **f(n):** contagem exata de primitivas por chamada no modelo unitário; não é o valor F(n).\n"
            "- **Fator de aceleração do tempo:** t(referência)/t(comparada), com os tempos na mesma unidade. Acima de 1, a comparada demora menos; abaixo de 1, demora mais. É um fator, não uma porcentagem.\n"
            "- **Fator de redução de primitivas:** f(referência)/f(comparada), para o mesmo n. Não mede tempo, memória ou consumo de energia.\n"
            "- **Tempo normalizado por primitiva:** t(n)/f(n), convertido para ns. É uma média normalizada do algoritmo inteiro, não a duração medida de uma instrução física.\n"
            "- **f_pior_n:** limite teórico de primitivas; na v6 usa 20L+8 para entradas com L bits. Não é o maior tempo observado nos lotes.\n"
            "- **Classe Θ:** ordem de crescimento no modelo de custo adotado; não fornece o tempo em segundos nem garante o mesmo fator em outras entradas ou máquinas."
        )
    graficos, versoes, dados, ambiente = st.tabs(("Gráficos", "Versões e complexidade", "Dados", "Ambiente"))
    with graficos:
        escolha = st.radio("Gráfico", tuple(GRAFICOS), horizontal=True, key="grafico")
        imagem = pasta / GRAFICOS[escolha]
        if imagem.is_file():
            st.image(str(imagem), width="stretch", alt=escolha)
            if escolha == "Contagem de primitivas":
                st.caption("Contagem exata f(n) das entradas do experimento, validada pelos contadores. O eixo vertical usa escala logarítmica para comparar v0–v6.")
            elif escolha == "Tempo por primitiva":
                st.caption("Razão t(n)/f(n), em nanossegundos por primitiva abstrata. Essa normalização não mede o tempo de uma instrução física nem substitui a comparação dos tempos totais.")
            st.download_button("Baixar gráfico", imagem.read_bytes(), file_name=imagem.name, mime="image/png")
        else:
            st.info("Este gráfico não está disponível nesta coleta.")
    with versoes:
        try:
            evolucao = pd.read_csv(pasta / "evolucao.csv", sep=";", encoding="utf-8-sig", dtype=str,
                                   keep_default_na=False)
        except (OSError, ValueError):
            evolucao = pd.DataFrame(experimento.tabela_evolucao()).astype(str)
        st.dataframe(evolucao, hide_index=True, width="stretch")
        st.caption("A v6 tem custo exato 19L + P + 8 e limite de pior caso 20L + 8. A contagem é feita no modelo unitário da disciplina.")
    with dados:
        arquivos = [p for p in sorted(pasta.glob("*.csv")) if p.is_file()]
        arquivo = st.selectbox("Tabela", arquivos, format_func=lambda p: p.name, key="tabela_comparacao")
        try:
            tabela = pd.read_csv(arquivo, sep=";", encoding="utf-8-sig", dtype=str, keep_default_na=False)
        except (OSError, ValueError) as erro:
            st.error(f"Não foi possível ler a tabela: {erro}")
        else:
            st.dataframe(tabela, hide_index=True, width="stretch")
            st.download_button("Baixar CSV", arquivo.read_bytes(), file_name=arquivo.name, mime="text/csv")
    with ambiente:
        maquina = pasta / "maquina.txt"
        if maquina.is_file():
            st.code(maquina.read_text(encoding="utf-8"), language="text")
        with st.expander("Parâmetros da coleta"):
            st.json(meta)


def renderizar(destino):
    import streamlit as st

    st.write("Compare os tempos e a contagem de primitivas de todas as versões, de v0 a v6.")
    st.button("Gerar novo experimento", on_click=abrir_experimento)
    fonte = st.radio("Fonte da comparação", ("Comparação predefinida", "Minhas execuções"),
                     horizontal=True, key="fonte_comparacao")
    if fonte == "Comparação predefinida":
        st.caption("Resultados reais já registrados no projeto; disponíveis sem executar uma nova coleta.")
        exibir_coleta(REFERENCIA)
        return
    if not destino.strip():
        st.error("Informe a pasta de resultados na barra lateral.")
        return
    try:
        execucoes = listar_execucoes(Path(destino).expanduser().resolve())
    except (OSError, ValueError) as erro:
        st.error(f"Não foi possível ler a pasta de resultados: {erro}")
        return
    if not execucoes:
        st.info("Nenhuma execução concluída nesta pasta. Use Gerar novo experimento para iniciar uma coleta.")
        return
    opcoes = [str(p) for p in execucoes]
    if st.session_state.get("execucao") not in opcoes:
        st.session_state["execucao"] = opcoes[0]
    pasta = Path(st.selectbox("Execução", opcoes, format_func=rotulo_execucao, key="execucao"))
    exibir_coleta(pasta)
