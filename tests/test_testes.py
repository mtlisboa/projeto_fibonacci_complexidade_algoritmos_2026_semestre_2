"""Valida isolamento dos processos, propagação de falhas e cancelamento dos testes."""
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src.libs import testes
from src.libs.runner_testes import executar_suite
from src.libs.saida_testes import MARCADOR_RESUMO


def processo_de_teste(codigo, texto):
    processo = Mock()
    processo.stdout = io.StringIO(texto)
    processo.wait.return_value = codigo
    processo.poll.return_value = codigo
    return processo


class ExecutorTestesTest(unittest.TestCase):
    def test_resumos_estruturados_nao_polue_o_relatorio(self):
        processos = [
            processo_de_teste(0, 'Diagnóstico preservado\n' + MARCADOR_RESUMO + '{"verificacoes": 12347, "falhas": 0}\n'),
            processo_de_teste(1, 'Falha preservada\n' + MARCADOR_RESUMO + '{"testes": 4, "erros": 1}\n'),
        ]
        with patch.object(testes.subprocess, "Popen", side_effect=processos):
            resultado = testes.executar_testes()
        self.assertFalse(resultado.sucesso)
        self.assertEqual(len(resultado.etapas), 2)
        self.assertEqual(resultado.etapas[0].resumo["verificacoes"], 12347)
        self.assertEqual(resultado.etapas[1].resumo["erros"], 1)
        self.assertNotIn(MARCADOR_RESUMO, resultado.saida)
        self.assertIn("Falha preservada", resultado.saida)
        self.assertIn("Etapas aprovadas: 1/2", resultado.saida)

    def test_executa_as_duas_etapas_e_preserva_qualquer_falha(self):
        for codigos in ((0, 0), (1, 0), (0, 1)):
            with self.subTest(codigos=codigos):
                processos = [processo_de_teste(codigos[0], "equivalência: diagnóstico\n"),
                             processo_de_teste(codigos[1], "unittest: diagnóstico\n")]
                mensagens = []
                with patch.object(testes.subprocess, "Popen", side_effect=processos) as iniciar:
                    resultado = testes.executar_testes(progresso=mensagens.append)
                self.assertEqual(resultado.sucesso, not any(codigos))
                self.assertEqual(resultado.codigo_saida, 1 if any(codigos) else 0)
                self.assertIn("equivalência: diagnóstico", resultado.saida)
                self.assertIn("unittest: diagnóstico", resultado.saida)
                self.assertEqual(resultado.saida, "".join(mensagens))
                self.assertEqual(iniciar.call_count, 2)
                for chamada in iniciar.call_args_list:
                    self.assertEqual(chamada.args[0][0], testes.sys.executable)
                    self.assertEqual(chamada.kwargs["cwd"], testes.RAIZ)
                    self.assertEqual(chamada.kwargs["encoding"], "utf-8")
                self.assertIn("tests.teste_equivalencia", iniciar.call_args_list[0].args[0])
                self.assertIn("src.libs.runner_testes", iniciar.call_args_list[1].args[0])

    def test_nao_inicia_testes_durante_outra_execucao(self):
        with testes.BLOQUEIO_EXPERIMENTO, patch.object(testes.subprocess, "Popen") as iniciar:
            with self.assertRaisesRegex(RuntimeError, "Aguarde a execução atual"):
                testes.executar_testes()
            iniciar.assert_not_called()

    def test_cancelamento_encerra_processo_e_libera_bloqueio(self):
        processo = processo_de_teste(0, "iniciando\n")
        processo.poll.return_value = None
        def interromper(texto):
            if "iniciando" in texto:
                raise KeyboardInterrupt

        with patch.object(testes.subprocess, "Popen", return_value=processo):
            with self.assertRaises(KeyboardInterrupt):
                testes.executar_testes(progresso=interromper)
        processo.terminate.assert_called_once()
        processo.wait.assert_called_once_with(timeout=5)
        self.assertTrue(processo.stdout.closed)
        self.assertFalse(testes.BLOQUEIO_EXPERIMENTO.locked())

    def test_erro_ao_iniciar_processo_libera_bloqueio(self):
        with patch.object(testes.subprocess, "Popen", side_effect=OSError("falha de inicialização")):
            with self.assertRaisesRegex(OSError, "falha de inicialização"):
                testes.executar_testes()
        self.assertFalse(testes.BLOQUEIO_EXPERIMENTO.locked())

    def test_pasta_tests_ausente_nao_retorna_sucesso(self):
        with tempfile.TemporaryDirectory() as pasta, patch.object(testes, "RAIZ", Path(pasta)), \
                patch.object(testes.subprocess, "Popen") as iniciar:
            with self.assertRaisesRegex(FileNotFoundError, "tests está ausente ou incompleta"):
                testes.executar_testes()
            iniciar.assert_not_called()


class RelatorioTestesTest(unittest.TestCase):
    def test_relatorio_preserva_todos_os_tipos_de_resultado_e_diagnosticos(self):
        class Casos(unittest.TestCase):
            def test_sucesso(self):
                pass

            def test_falha(self):
                self.fail("diferença no resultado")

            def test_erro(self):
                raise RuntimeError("erro de execução")

            @unittest.skip("indisponível neste ambiente")
            def test_ignorado(self):
                pass

            @unittest.expectedFailure
            def test_falha_esperada(self):
                self.fail("problema conhecido")

            @unittest.expectedFailure
            def test_sucesso_inesperado(self):
                pass

            def test_subteste(self):
                with self.subTest(valor=2):
                    self.assertEqual(2, 3)

        linhas = []
        resultado, resumo = executar_suite(unittest.defaultTestLoader.loadTestsFromTestCase(Casos), linhas.append)
        self.assertFalse(resultado.wasSuccessful())
        self.assertEqual(resumo, {"testes": 7, "falhas": 2, "erros": 1, "ignorados": 1,
                                 "falhas_esperadas": 1, "sucessos_inesperados": 1})
        saida = "".join(linhas)
        for texto in ("[OK]", "[FALHA]", "[ERRO]", "[IGNORADO]", "[FALHA ESPERADA]",
                      "[SUCESSO INESPERADO]", "diferença no resultado", "erro de execução",
                      "valor=2", "indisponível neste ambiente"):
            self.assertIn(texto, saida)

    def test_erro_de_preparacao_da_classe_nao_aparece_como_sucesso(self):
        class Casos(unittest.TestCase):
            @classmethod
            def setUpClass(cls):
                raise RuntimeError("preparação indisponível")

            def test_exemplo(self):
                pass

        linhas = []
        resultado, resumo = executar_suite(unittest.defaultTestLoader.loadTestsFromTestCase(Casos), linhas.append)
        self.assertFalse(resultado.wasSuccessful())
        self.assertEqual(resumo["testes"], 0)
        self.assertEqual(resumo["erros"], 1)
        self.assertIn("preparação indisponível", "".join(linhas))


if __name__ == "__main__":
    unittest.main()
