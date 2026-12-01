"""Valida isolamento dos processos, propagação de falhas e cancelamento dos testes."""
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src.libs import testes


def processo_de_teste(codigo, texto):
    processo = Mock()
    processo.stdout = io.StringIO(texto)
    processo.wait.return_value = codigo
    processo.poll.return_value = codigo
    return processo


class ExecutorTestesTest(unittest.TestCase):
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
                self.assertIn("unittest", iniciar.call_args_list[1].args[0])

    def test_nao_inicia_testes_durante_outra_execucao(self):
        with testes.BLOQUEIO_EXPERIMENTO, patch.object(testes.subprocess, "Popen") as iniciar:
            with self.assertRaisesRegex(RuntimeError, "Aguarde a execução atual"):
                testes.executar_testes()
            iniciar.assert_not_called()

    def test_cancelamento_encerra_processo_e_libera_bloqueio(self):
        processo = processo_de_teste(0, "iniciando\n")
        processo.poll.return_value = None
        with patch.object(testes.subprocess, "Popen", return_value=processo), \
                patch("builtins.print"):
            with self.assertRaises(KeyboardInterrupt):
                testes.executar_testes(progresso=Mock(side_effect=[None, KeyboardInterrupt]))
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


if __name__ == "__main__":
    unittest.main()
