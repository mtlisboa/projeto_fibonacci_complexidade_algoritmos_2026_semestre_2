"""Simulação parametrizada e coleta experimental pelo hub."""
import inspect

from src.libs import experimento
from src.libs.simulacao import LIMITES, VERSOES, simular


def abrir_comparacao():
    import streamlit as st
    st.session_state["area"] = "Comparação v0–v6"
    st.session_state["fonte_comparacao"] = "Minhas execuções"
    st.session_state["execucao"] = st.session_state["ultima_execucao"]


def renderizar(destino, completo=False):
    import streamlit as st
    from pathlib import Path

    st.write("Escolha uma versão, altere os parâmetros e examine o resultado de Fibonacci.")
    individual, coleta = st.tabs(("Função individual", "Coleta experimental"))
    with individual:
        versao = st.selectbox("Versão", tuple(VERSOES), index=6, key="versao_simulacao")
        n = st.number_input("n", min_value=0, max_value=1000, value=10, step=1, key="n_simulacao")
        repeticoes = st.number_input("Repetições", min_value=1, max_value=5, value=1, step=1,
                                     key="repeticoes_simulacao")
        contar = st.checkbox("Contar primitivas", value=True, key="contar_simulacao")
        st.caption(f"Limite desta versão na simulação: n = {LIMITES[versao]}. A v0 tem custo exponencial; v1 e v2 usam memória e têm limite de profundidade da recursão.")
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
            st.write(f"f(n) exata: **{r['f_n']}** · limite de pior caso: **{r['f_pior_n']}**")
            if r["contado"] is not None:
                st.success(f"{r['contado']} primitivas contadas: resultado e contagem conferem com a teoria.")
            st.caption("A simulação usa medições diretas. Para comparar desempenho, consulte a coleta calibrada na área Comparação v0–v6.")
        with st.expander("Código da versão selecionada"):
            algoritmo = VERSOES[versao]
            codigo = inspect.getsource(algoritmo.fib)
            if hasattr(algoritmo, "_fib_memoria"):
                codigo += "\n\n" + inspect.getsource(algoritmo._fib_memoria)
            st.code(codigo, language="python")
    with coleta:
        st.write("Execute o protocolo do projeto: sete versões, pelo menos oito tamanhos e cinco repetições por entrada.")
        modo = st.radio("Modo", ("Rápido", "Completo"), index=int(completo), horizontal=True, key="modo",
                        captions=("v0 até n = 32; demais até 90", "v0 até n = 40; vários minutos"))
        st.caption("A pasta base é configurada na barra lateral. Cada coleta cria uma subpasta com data e hora.")
        if st.button("Executar experimento", type="primary", key="executar_experimento"):
            if not destino.strip():
                st.error("Informe a pasta de resultados na barra lateral.")
            else:
                with st.status("Executando o experimento…", expanded=True) as status:
                    andamento = st.empty()
                    try:
                        pasta = experimento.executar_experimento(
                            saida=Path(destino).expanduser().resolve(), completo=modo == "Completo",
                            progresso=andamento.text)
                    except Exception as erro:
                        status.update(label="O experimento não foi concluído", state="error")
                        st.error(f"{erro} Corrija o problema e tente novamente.")
                    else:
                        st.session_state["ultima_execucao"] = str(pasta)
                        status.update(label="Experimento concluído", state="complete", expanded=False)
        if "ultima_execucao" in st.session_state:
            st.success("Coleta concluída. Os resultados estão disponíveis na área de comparação.")
            st.caption(st.session_state["ultima_execucao"])
            st.button("Ver resultados da coleta", on_click=abrir_comparacao)
