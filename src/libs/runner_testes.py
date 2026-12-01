"""Executa unittest com grupos e descrições legíveis, preservando diagnósticos."""
import json
import logging
import sys
import time
import unittest
from pathlib import Path

from src.libs.saida_testes import MARCADOR_RESUMO, duracao, numero, secao, status

GRUPOS = {
    "test_arvores": "Árvores de execução",
    "test_clients": "Terminal e interface web",
    "test_experimento": "Protocolo de medição",
    "test_graficos": "Gráficos e apresentação dos dados",
    "test_memoizacao": "Memória e evolução das versões",
    "test_simulacao": "Simulação de Fibonacci",
    "test_testes": "Execução e isolamento dos testes",
}


class ResultadoLegivel(unittest.TestResult):
    def __init__(self, escrever=print):
        super().__init__()
        self.escrever = escrever
        self.grupo = None

    def _relatar(self, teste, rotulo):
        identificador = teste.id()
        modulo = identificador.split(".")[0]
        if modulo != self.grupo:
            self.escrever(secao(GRUPOS.get(modulo, modulo)))
            self.grupo = modulo
        descricao = teste.shortDescription() or identificador.rsplit(".", 1)[-1]
        descricao = descricao.removeprefix("test_").replace("_", " ")
        self.escrever(status(rotulo, descricao[:1].upper() + descricao[1:]))

    def addSuccess(self, test):
        super().addSuccess(test)
        self._relatar(test, "OK")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self._relatar(test, "FALHA")

    def addError(self, test, err):
        super().addError(test, err)
        self._relatar(test, "ERRO")

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self._relatar(test, "IGNORADO")
        self.escrever(f"    Motivo: {reason}\n")

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self._relatar(test, "FALHA ESPERADA")

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self._relatar(test, "SUCESSO INESPERADO")

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            self._relatar(subtest, "FALHA" if issubclass(err[0], test.failureException) else "ERRO")


def executar_suite(suite, escrever):
    inicio = time.perf_counter()
    resultado = ResultadoLegivel(escrever)
    resultado.startTestRun()
    try:
        suite(resultado)
    finally:
        resultado.stopTestRun()
    for rotulo, ocorrencias in (("FALHA", resultado.failures), ("ERRO", resultado.errors)):
        for teste, diagnostico in ocorrencias:
            escrever(secao(f"{rotulo} · {teste.id()}"))
            escrever(diagnostico + "\n")
    resumo = {
        "testes": resultado.testsRun, "falhas": len(resultado.failures),
        "erros": len(resultado.errors), "ignorados": len(resultado.skipped),
        "falhas_esperadas": len(resultado.expectedFailures),
        "sucessos_inesperados": len(resultado.unexpectedSuccesses),
    }
    escrever(secao("Resumo da suíte"))
    escrever(f"  Testes executados: {numero(resultado.testsRun)}\n")
    escrever(f"  Falhas: {resumo['falhas']}  |  Erros: {resumo['erros']}  |  Ignorados: {resumo['ignorados']}\n")
    escrever(f"  Falhas esperadas: {resumo['falhas_esperadas']}  |  Sucessos inesperados: {resumo['sucessos_inesperados']}\n")
    escrever(f"  Duração: {duracao(time.perf_counter() - inicio)}\n")
    escrever(status("OK" if resultado.wasSuccessful() else "FALHA",
                    "Suíte aprovada." if resultado.wasSuccessful() else "A suíte encontrou problemas; consulte os diagnósticos acima."))
    return resultado, resumo


class _FiltrarAvisoAppTest(logging.Filter):
    def filter(self, record):
        # Aviso esperado nos testes sem servidor, sem ocultar erros do app.
        return "missing ScriptRunContext" not in record.getMessage()


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    logger = logging.getLogger("streamlit.runtime.scriptrunner_utils.script_run_context")
    filtro = _FiltrarAvisoAppTest()
    logger.addFilter(filtro)
    try:
        pasta = Path(__file__).resolve().parents[2] / "tests"
        suite = unittest.defaultTestLoader.discover(str(pasta), pattern="test_*.py")
        resultado, resumo = executar_suite(suite, lambda texto: print(texto, end="", flush=True))
    finally:
        logger.removeFilter(filtro)
    if "--resumo-json" in sys.argv:
        print(MARCADOR_RESUMO + json.dumps(resumo))
    return 0 if resultado.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
