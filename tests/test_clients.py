"""Seleção do cliente, loop do terminal e interação com o app Streamlit."""
import base64
import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import ANY, patch

from src import main
from src.clients import browser, terminal
from src.libs import experimento, testes
from src.clients.web import relatorio as pagina_relatorio


class ClientesTest(unittest.TestCase):
    def test_main_seleciona_terminal_e_encaminha_parametros(self):
        with patch.object(terminal, "executar", return_value=0) as executar:
            self.assertEqual(main.main(["--client", "terminal", "--completo", "--saida", "coletas"]), 0)
        executar.assert_called_once_with(saida=Path("coletas"), completo=True)

    def test_main_seleciona_browser_e_encaminha_parametros(self):
        with patch.object(browser, "executar", return_value=0) as executar:
            self.assertEqual(main.main(["--client", "browser", "--port", "8600", "--headless"]), 0)
        executar.assert_called_once_with(saida=experimento.PASTA, completo=False, porta=8600, headless=True)

    def test_menu_repete_alterna_modo_executa_e_sai(self):
        with tempfile.TemporaryDirectory() as base, \
                patch("builtins.input", side_effect=["inválida", "2", "1", "0"]) as entrada, \
                patch("builtins.print") as imprimir, \
                patch.object(experimento, "executar_experimento", return_value=Path(base) / "execucao") as executar:
            self.assertEqual(terminal.executar(saida=base), 0)
            executar.assert_called_once_with(saida=Path(base).resolve(), completo=True)
            self.assertEqual(entrada.call_count, 4)
            self.assertTrue(any("Opção inválida" in str(c) for c in imprimir.call_args_list))

    def test_menu_continua_apos_falha_e_aceita_fim_da_entrada(self):
        with patch("builtins.input", side_effect=["1", "0"]), patch("builtins.print"), \
                patch.object(experimento, "executar_experimento", side_effect=RuntimeError("falha")):
            self.assertEqual(terminal.executar(), 0)
        with patch("builtins.input", side_effect=EOFError), patch("builtins.print"):
            self.assertEqual(terminal.executar(), 0)

    def test_menu_executa_testes_e_volta_ao_menu(self):
        for codigo in (0, 1):
            with self.subTest(codigo=codigo), patch("builtins.input", side_effect=["3", "0"]), \
                    patch("builtins.print") as imprimir, \
                    patch.object(testes, "executar_testes", return_value=testes.ResultadoTestes(codigo, "diagnóstico")) as testar:
                self.assertEqual(terminal.executar(), 0)
                testar.assert_called_once()
                self.assertTrue(callable(testar.call_args.kwargs["progresso"]))
                if codigo:
                    self.assertTrue(any("Código de saída dos testes: 1" in str(c) for c in imprimir.call_args_list))

    def test_menu_continua_quando_testes_nao_podem_iniciar(self):
        with patch("builtins.input", side_effect=["3", "0"]), patch("builtins.print") as imprimir, \
                patch.object(testes, "executar_testes", side_effect=OSError("falha simulada")):
            self.assertEqual(terminal.executar(), 0)
            self.assertTrue(any("Não foi possível executar os testes" in str(c) for c in imprimir.call_args_list))
    def test_browser_lanca_mesmo_python_e_script_com_argumentos_separados(self):
        with patch.object(browser.importlib.util, "find_spec", return_value=object()), \
                patch.object(browser.subprocess, "Popen") as iniciar, patch("builtins.print"):
            iniciar.return_value.__enter__.return_value.wait.return_value = 0
            self.assertEqual(browser.executar(saida="pasta com espaços", completo=True,
                                             porta=8601, headless=True), 0)
        comando = iniciar.call_args.args[0]
        self.assertEqual(comando[:4], [browser.sys.executable, "-m", "streamlit", "run"])
        self.assertIn("--server.address=127.0.0.1", comando)
        self.assertIn("--browser.serverAddress=127.0.0.1", comando)
        self.assertIn("--server.port=8601", comando)
        self.assertIn("--server.headless=true", comando)
        self.assertIn(str(Path("pasta com espaços").resolve()), comando)
        self.assertEqual(comando[-1], "--completo")
        self.assertEqual(iniciar.call_args.kwargs["cwd"], browser.RAIZ)


def criar_resultados_de_teste(base):
    """Dados de teste isolados, usados exclusivamente pelo AppTest."""
    pasta = base / "2026-11-30_20-00-00"
    pasta.mkdir(parents=True)
    metadados = {"modo": "completo", "inicio_local": "2026-11-30T20:00:00-03:00",
                 "inicio_utc": "2026-11-30T23:00:00+00:00"}
    (pasta / "metadados.json").write_text(json.dumps(metadados), encoding="utf-8")
    reducao_primitivas = str(experimento.v0.f(32) / experimento.v6.f(32)).replace(".", ",")
    (pasta / "ganhos.csv").write_text(
        "referencia;comparada;n;tempo_referencia_s;tempo_comparada_s;ganho_tempo;ganho_primitivas\n"
        f"v0;v6;32;1,0;0,01;100,0;{reducao_primitivas}\n", encoding="utf-8-sig")
    (pasta / "tempos.csv").write_text("versao;n;tempo_s\nv0;32;1,0\nv6;32;0,01\n", encoding="utf-8-sig")
    (pasta / "evolucao.csv").write_text(f"versao;f_1000\nv0;{10**209}\n", encoding="utf-8-sig")
    (pasta / "maquina.txt").write_text("Máquina de teste", encoding="utf-8")
    png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a9XkAAAAASUVORK5CYII=")
    for nome in browser.GRAFICOS.values():
        (pasta / nome).write_bytes(png)
    return pasta


def navegar(app, area):
    next(r for r in app.radio if r.label == "Navegação").set_value(area).run()
    return app


def clicar(app, rotulo):
    next(b for b in app.button if b.label == rotulo).click().run()
    return app


class BrowserTest(unittest.TestCase):
    def criar_app(self):
        from streamlit.testing.v1 import AppTest
        return AppTest.from_file(browser.__file__, default_timeout=20).run()

    def test_navegacao_lateral_tem_acesso_direto_ao_experimento(self):
        app = self.criar_app()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.sidebar.radio[0].options, list(browser.AREAS))
        self.assertTrue(any(t.value == "Simulação" for t in app.title))
        navegar(app, "Experimento")
        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any(t.value == "Experimento" for t in app.title))
        self.assertTrue(any(b.label == "Executar experimento" for b in app.button))
        navegar(app, "Testes")
        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any(t.value == "Testes" for t in app.title))

    def test_simulacao_com_parametros_e_resultado_persistente(self):
        app = self.criar_app()
        next(s for s in app.selectbox if s.label == "Versão").set_value("v5").run()
        next(n for n in app.number_input if n.label == "n").set_value(15).run()
        next(n for n in app.number_input if n.label == "Repetições").set_value(3).run()
        clicar(app, "Executar função")
        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any("F(15) = 610" in c.value for c in app.code))
        self.assertTrue(any("90 primitivas" in s.value for s in app.success))
        navegar(app, "Testes")
        navegar(app, "Simulação")
        self.assertTrue(any("F(15) = 610" in c.value for c in app.code))

    def test_simulacao_rejeita_n_exponencial_antes_de_executar(self):
        app = self.criar_app()
        next(s for s in app.selectbox if s.label == "Versão").set_value("v0").run()
        next(n for n in app.number_input if n.label == "n").set_value(1000).run()
        original = experimento.v0.fib
        with patch.object(experimento.v0, "fib") as fib:
            fib.__wrapped__ = original
            clicar(app, "Executar função")
        fib.assert_not_called()
        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any("aceita n até 32" in e.value for e in app.error))

    def test_testes_funcionam_sem_resultados_e_persistem_apos_navegar(self):
        resultado = testes.ResultadoTestes(0, "Diagnóstico da equivalência e da suíte: OK")
        with tempfile.TemporaryDirectory() as base, patch.object(experimento, "PASTA", Path(base)), \
                patch.object(experimento, "executar_experimento") as coletar, \
                patch.object(testes, "executar_testes", return_value=resultado) as testar:
            app = self.criar_app()
            app.sidebar.text_input[0].set_value("").run()
            navegar(app, "Testes")
            clicar(app, "Executar testes")
            self.assertEqual(len(app.exception), 0)
            testar.assert_called_once()
            coletar.assert_not_called()
            self.assertTrue(any("Todos os testes passaram" in s.value for s in app.success))
            self.assertTrue(any(resultado.saida in c.value for c in app.code))
            navegar(app, "Simulação")
            navegar(app, "Testes")
            self.assertEqual(testar.call_count, 1)
            self.assertTrue(any("Todos os testes passaram" in s.value for s in app.success))

    def test_falha_dos_testes_substitui_sucesso_anterior(self):
        for falha in (testes.ResultadoTestes(1, "FAIL: divergência"), OSError("processo indisponível")):
            with self.subTest(falha=falha), \
                    patch.object(testes, "executar_testes", side_effect=[testes.ResultadoTestes(0, "OK"), falha]):
                app = navegar(self.criar_app(), "Testes")
                clicar(app, "Executar testes")
                self.assertEqual(len(app.success), 1)
                clicar(app, "Executar testes")
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(len(app.success), 0)
                self.assertTrue(any("não foram concluídos com sucesso" in e.value for e in app.error))

    def test_relatorio_dos_testes_mostra_etapas_contagens_e_duracao(self):
        for codigo in (0, 1):
            etapas = (testes.EtapaTestes("Equivalência e contadores", 0, 2.5, {"verificacoes": 12347}),
                      testes.EtapaTestes("Suíte automatizada", codigo, 1.5, {"testes": 47}))
            resultado = testes.ResultadoTestes(codigo, "Diagnóstico completo preservado", etapas, 4.0)
            with self.subTest(codigo=codigo), patch.object(testes, "executar_testes", return_value=resultado):
                app = navegar(self.criar_app(), "Testes")
                clicar(app, "Executar testes")
                self.assertEqual(len(app.exception), 0)
                tabela = app.dataframe[0].value
                self.assertEqual(list(tabela["Executado"]), ["12.347 verificações", "47 testes"])
                self.assertEqual(list(tabela["Estado"]), ["Aprovada", "Aprovada" if codigo == 0 else "Falhou"])
                self.assertTrue(any("Tempo total: 4,00 s" in c.value for c in app.caption))
                self.assertTrue(any(resultado.saida in c.value for c in app.code))

    def test_coleta_abre_comparacao_e_preserva_inteiros_grandes(self):
        with tempfile.TemporaryDirectory() as base, patch.object(experimento, "PASTA", Path(base)), \
                patch.object(experimento, "executar_experimento") as executar:
            app = navegar(self.criar_app(), "Experimento")

            def coletar(**kwargs):
                kwargs["progresso"]("Validação concluída")
                return criar_resultados_de_teste(Path(base))

            executar.side_effect = coletar
            next(r for r in app.radio if r.label == "Modo").set_value("Completo").run()
            clicar(app, "Executar experimento")
            self.assertEqual(len(app.exception), 0)
            executar.assert_called_once_with(saida=Path(base).resolve(), completo=True, progresso=ANY)
            navegar(app, "Simulação")
            navegar(app, "Experimento")
            self.assertTrue(any("Coleta concluída" in s.value for s in app.success))
            clicar(app, "Ver resultados da coleta")
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(any(t.value == "Comparação v0–v6" for t in app.title))
            tabela = next(s for s in app.selectbox if s.label == "Tabela")
            tabela.set_value(Path(base) / "2026-11-30_20-00-00" / "evolucao.csv").run()
            self.assertEqual(app.dataframe[-1].value["f_1000"].iloc[0], str(10**209))
            self.assertTrue(any("100,00 vezes" in m.value for m in app.markdown))
            app.run()
            self.assertEqual(executar.call_count, 1)

    def test_falha_no_experimento_exibe_erro_sem_encerrar_hub(self):
        with patch.object(experimento, "executar_experimento", side_effect=RuntimeError("falha simulada")):
            app = clicar(navegar(self.criar_app(), "Experimento"), "Executar experimento")
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(any("falha simulada" in e.value for e in app.error))
            navegar(app, "Simulação")
            navegar(app, "Experimento")
            self.assertTrue(any("falha simulada" in e.value for e in app.error))

    def test_atalhos_abrem_experimento_sem_iniciar_coleta(self):
        with patch.object(experimento, "executar_experimento") as executar:
            for area in ("Simulação", "Comparação v0–v6"):
                with self.subTest(area=area):
                    app = navegar(self.criar_app(), area)
                    clicar(app, "Gerar novo experimento")
                    self.assertEqual(len(app.exception), 0)
                    self.assertTrue(any(t.value == "Experimento" for t in app.title))
                    self.assertTrue(any(b.label == "Executar experimento" for b in app.button))
            executar.assert_not_called()

    def test_experimento_rejeita_pasta_vazia_antes_de_coletar(self):
        with patch.object(experimento, "executar_experimento") as executar:
            app = navegar(self.criar_app(), "Experimento")
            app.sidebar.text_input[0].set_value("   ").run()
            clicar(app, "Executar experimento")
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(any("Informe a pasta" in e.value for e in app.error))
            executar.assert_not_called()

    def test_falha_da_coleta_remove_sucesso_anterior_e_permite_tentar_novamente(self):
        with tempfile.TemporaryDirectory() as base, \
                patch.object(experimento, "executar_experimento",
                             side_effect=[Path(base), PermissionError("pasta protegida"), Path(base)]) as executar:
            app = navegar(self.criar_app(), "Experimento")
            clicar(app, "Executar experimento")
            self.assertEqual(len(app.success), 1)
            clicar(app, "Executar experimento")
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(len(app.success), 0)
            self.assertTrue(any("Sem permissão para gravar" in e.value for e in app.error))
            self.assertFalse(any(b.label == "Ver resultados da coleta" for b in app.button))
            clicar(app, "Executar experimento")
            self.assertEqual(len(app.error), 0)
            self.assertEqual(len(app.success), 1)
            self.assertEqual(executar.call_count, 3)

    def test_experimento_aguarda_execucao_em_andamento(self):
        with patch.object(experimento, "executar_experimento") as executar:
            with experimento.BLOQUEIO_EXPERIMENTO:
                app = navegar(self.criar_app(), "Experimento")
                botao = next(b for b in app.button if b.label == "Executar experimento")
                self.assertTrue(botao.disabled)
                self.assertTrue(any("execução em andamento" in i.value for i in app.info))
            app.run()
            self.assertFalse(next(b for b in app.button if b.label == "Executar experimento").disabled)
            executar.assert_not_called()

    def test_experimento_web_gera_arquivos_reais_e_abre_resultados(self):
        # Mantém algoritmos, cinco amostras, contadores e gráficos reais;
        # reduz somente o alvo de calibração para o teste não levar minutos.
        with tempfile.TemporaryDirectory() as base, patch.object(experimento, "PASTA", Path(base)), \
                patch.object(experimento, "TEMPO_MINIMO", 0.0001):
            app = navegar(self.criar_app(), "Experimento")
            next(b for b in app.button if b.label == "Executar experimento").click().run(timeout=90)
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(len(app.error), 0)
            self.assertTrue(any("Coleta concluída" in s.value for s in app.success))
            pastas = [p for p in Path(base).iterdir() if p.is_dir()]
            self.assertEqual(len(pastas), 1)
            pasta = pastas[0]
            for nome in (*browser.GRAFICOS.values(), "medicoes.csv", "contador.csv", "metadados.json"):
                self.assertGreater((pasta / nome).stat().st_size, 0)
            with (pasta / "tempos.csv").open(encoding="utf-8-sig", newline="") as arquivo:
                tempos = list(csv.DictReader(arquivo, delimiter=";"))
            self.assertEqual({r["versao"] for r in tempos}, {f"v{i}" for i in range(7)})
            self.assertTrue(all(int(r["repeticoes"]) == 5 for r in tempos))
            for versao in {r["versao"] for r in tempos}:
                self.assertGreaterEqual(sum(r["versao"] == versao for r in tempos), 8)
            clicar(app, "Ver resultados da coleta")
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(len(app.error), 0)
            self.assertTrue(any(t.value == "Comparação v0–v6" for t in app.title))

    def test_comparacao_predefinida_mostra_v0_a_v6_sem_coleta_nova(self):
        with tempfile.TemporaryDirectory() as base, patch.object(experimento, "PASTA", Path(base)), \
                patch.object(experimento, "executar_experimento") as executar:
            app = navegar(self.criar_app(), "Comparação v0–v6")
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(set(app.dataframe[0].value["versao"]), {f"v{i}" for i in range(7)})
            evolucao = app.dataframe[0].value.set_index("versao")
            self.assertEqual(evolucao.loc["v1", "f_1000"], str(experimento.v1.f(1000)))
            self.assertEqual(evolucao.loc["v2", "f_1000"], str(experimento.v2.f(1000)))
            self.assertTrue(any("Fator de aceleração do tempo" in m.value and "15.878.554,57 vezes" in m.value
                                for m in app.markdown))
            self.assertTrue(any("Fator de redução de primitivas" in m.value and "12.017.913,40 vezes" in m.value
                                for m in app.markdown))
            self.assertTrue(any("16,513977800 s" in m.value and "1,040017700 µs" in m.value
                                for m in app.markdown))
            executar.assert_not_called()

    def test_relatorio_exibe_o_pdf_existente_sem_precisar_de_coletas(self):
        from pypdf import PdfWriter
        import streamlit as st

        with tempfile.TemporaryDirectory() as base:
            caminho = Path(base) / "relatorio.pdf"
            writer = PdfWriter()
            writer.add_blank_page(width=595, height=842)
            writer.write(caminho)
            original = caminho.read_bytes()
            with patch.object(pagina_relatorio, "RELATORIO", caminho), patch.object(st, "pdf") as exibir:
                app = self.criar_app()
                exibir.assert_not_called()
                navegar(app, "Relatório")
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(exibir.call_args.args[0], original)
                self.assertEqual(caminho.read_bytes(), original)

    def test_comparacao_oferece_grafico_de_primitivas(self):
        app = navegar(self.criar_app(), "Comparação v0–v6")
        grafico = next(r for r in app.radio if r.label == "Gráfico")
        self.assertIn("Contagem de primitivas", grafico.options)
        grafico.set_value("Contagem de primitivas").run()
        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any("Contagem exata f(n)" in c.value for c in app.caption))
        self.assertFalse(any("não está disponível" in i.value for i in app.info))

    def test_relatorio_ausente_mantem_navegacao_disponivel(self):
        with tempfile.TemporaryDirectory() as base, patch.object(pagina_relatorio, "RELATORIO", Path(base) / "ausente.pdf"):
            app = navegar(self.criar_app(), "Relatório")
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(any("não foi encontrado" in i.value for i in app.info))
            self.assertEqual(app.sidebar.radio[0].options, list(browser.AREAS))


if __name__ == "__main__":
    unittest.main()
