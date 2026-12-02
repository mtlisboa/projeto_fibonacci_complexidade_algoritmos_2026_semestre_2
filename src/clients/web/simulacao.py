"""Simulação individual parametrizada pelo hub."""
import inspect

from src.clients.web.coleta import abrir_experimento
from src.libs.simulacao import LIMITES, VERSOES, simular


def renderizar():
    import streamlit as st

    st.write("Escolha uma versão, altere os parâmetros e examine o resultado de Fibonacci.")
    versao = st.selectbox("Versão", tuple(VERSOES), index=6, key="versao_simulacao")
    n = st.number_input("n", min_value=0, max_value=1000, value=10, step=1, key="n_simulacao")
    repeticoes = st.number_input("Repetições", min_value=1, max_value=5, value=1, step=1,
                                 key="repeticoes_simulacao")
    contar = st.checkbox("Contar primitivas", value=True, key="contar_simulacao")
    st.caption(f"Limite desta versão na simulação: n = {LIMITES[versao]}. A v0 tem custo exponencial; v1–v3 são recursivas e têm limite de profundidade da recursão.")
    if st.button("Executar função", type="primary", key="simular"):
        st.session_state.pop("resultado_simulacao", None)
        try:
            with st.spinner("Calculando Fibonacci…"):
                st.session_state["resultado_simulacao"] = simular(versao, int(n), int(repeticoes), contar)
        except Exception as erro:
            st.error(str(erro))
    if "resultado_simulacao" in st.session_state:
        r = st.session_state["resultado_simulacao"]
        st.subheader("Resultado da última simulação")
        st.write(f"Versão **{r['versao']}** · n = **{r['n']}** · {r['repeticoes']} repetição(ões)")
        st.code(f"F({r['n']}) = {r['resultado']}", language="text")
        st.write(f"Tempo mediano por chamada: **{r['tempo_s'] * 1e6:.3f} µs**")
        st.write(f"Contagem teórica exata f(n): **{r['f_n']} primitivas por chamada** · limite teórico de pior caso: **{r['f_pior_n']} primitivas**")
        st.caption("F(n) é o número de Fibonacci devolvido; f(n) é o custo em primitivas no modelo unitário. O limite de pior caso é teórico e não representa o maior tempo medido.")
        if r["contado"] is not None:
            st.success(f"{r['contado']} primitivas contadas: resultado e contagem conferem com a teoria.")
        st.caption("A simulação usa medições diretas. Para comparar desempenho, gere uma coleta na área Experimento.")
    with st.expander("Código da versão selecionada"):
        algoritmo = VERSOES[versao]
        codigo = inspect.getsource(algoritmo.fib)
        if hasattr(algoritmo, "_fib_memoria"):
            codigo += "\n\n" + inspect.getsource(algoritmo._fib_memoria)
        st.code(codigo, language="python")
    st.divider()
    st.write("Para medir todas as versões e gerar os gráficos, execute um experimento.")
    st.button("Gerar novo experimento", on_click=abrir_experimento)
