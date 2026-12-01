"""Execução isolada dos testes, compartilhada pelos clientes terminal e browser."""
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from src.libs.experimento import BLOQUEIO_EXPERIMENTO

RAIZ = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class ResultadoTestes:
    codigo_saida: int
    saida: str

    @property
    def sucesso(self):
        return self.codigo_saida == 0


def executar_testes(progresso=None) -> ResultadoTestes:
    """Executa equivalência e unittest, preservando os diagnósticos das duas etapas."""
    pasta = RAIZ / "tests"
    if not (pasta / "teste_equivalencia.py").is_file() or not any(pasta.glob("test_*.py")):
        raise FileNotFoundError("A pasta tests está ausente ou incompleta. Reinstale o projeto ou reconstrua a imagem Docker.")
    if not BLOQUEIO_EXPERIMENTO.acquire(blocking=False):
        raise RuntimeError("Aguarde a execução atual terminar antes de iniciar os testes.")
    saida = []

    def registrar(texto):
        saida.append(texto)
        if progresso is not None:
            progresso(texto)

    comandos = (
        ("Equivalência e contadores", [sys.executable, "-X", "utf8", "-u", "-m", "tests.teste_equivalencia"]),
        ("Suíte automatizada", [sys.executable, "-X", "utf8", "-u", "-m", "unittest", "discover",
                               "-s", "tests", "-p", "test_*.py", "-v"]),
    )
    codigo_saida = 0
    try:
        for titulo, comando in comandos:
            registrar(f"\n=== {titulo} ===\n")
            processo = subprocess.Popen(comando, cwd=RAIZ, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                        errors="replace", bufsize=1)
            try:
                for linha in processo.stdout:
                    registrar(linha)
                codigo = processo.wait()
            finally:
                if processo.poll() is None:
                    processo.terminate()
                    try:
                        processo.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        processo.kill()
                        processo.wait()
                processo.stdout.close()
            if codigo != 0 and codigo_saida == 0:
                codigo_saida = codigo
        registrar("\nTodos os testes passaram.\n" if codigo_saida == 0 else "\nOs testes encontraram falhas. Consulte a saída acima.\n")
        return ResultadoTestes(codigo_saida, "".join(saida))
    finally:
        BLOQUEIO_EXPERIMENTO.release()


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    resultado = executar_testes(progresso=lambda texto: print(texto, end="", flush=True))
    return resultado.codigo_saida


if __name__ == "__main__":
    raise SystemExit(main())
