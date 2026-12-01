"""Execução isolada dos testes, compartilhada pelos clientes terminal e browser."""
import json
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from src.libs.experimento import BLOQUEIO_EXPERIMENTO
from src.libs.saida_testes import MARCADOR_RESUMO, cabecalho, duracao, imprimir, secao, status

RAIZ = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class EtapaTestes:
    titulo: str
    codigo_saida: int
    duracao_s: float
    resumo: dict = field(default_factory=dict)


@dataclass(frozen=True)
class ResultadoTestes:
    codigo_saida: int
    saida: str
    etapas: tuple[EtapaTestes, ...] = ()
    duracao_s: float = 0.0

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
        ("Equivalência e contadores", [sys.executable, "-X", "utf8", "-u", "-m", "tests.teste_equivalencia", "--resumo-json"]),
        ("Suíte automatizada", [sys.executable, "-X", "utf8", "-u", "-m", "src.libs.runner_testes", "--resumo-json"]),
    )
    codigo_saida = 0
    etapas = []
    inicio = time.perf_counter()
    try:
        registrar(cabecalho("FIBONACCI · VALIDAÇÃO DO PROJETO",
                            "Duas etapas: correção dos algoritmos e testes automatizados."))
        for indice, (titulo, comando) in enumerate(comandos, 1):
            registrar(secao(f"ETAPA {indice}/2 · {titulo}"))
            inicio_etapa = time.perf_counter()
            resumo = {}
            processo = subprocess.Popen(comando, cwd=RAIZ, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                        errors="replace", bufsize=1)
            try:
                for linha in processo.stdout:
                    if linha.startswith(MARCADOR_RESUMO):
                        try:
                            dados = json.loads(linha[len(MARCADOR_RESUMO):])
                            if isinstance(dados, dict):
                                resumo = dados
                            else:
                                registrar(linha)
                        except ValueError:
                            registrar(linha)
                    else:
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
            etapa = EtapaTestes(titulo, codigo, time.perf_counter() - inicio_etapa, resumo)
            etapas.append(etapa)
            registrar(status("OK" if codigo == 0 else "FALHA",
                             f"{titulo} · {duracao(etapa.duracao_s)} · código de saída {codigo}"))
            if codigo != 0 and codigo_saida == 0:
                codigo_saida = codigo
        total = time.perf_counter() - inicio
        registrar(secao("RESULTADO FINAL"))
        registrar(status("OK" if codigo_saida == 0 else "FALHA",
                         "Todos os testes passaram." if codigo_saida == 0 else "Os testes encontraram falhas. Consulte a saída acima."))
        registrar(f"  Etapas aprovadas: {sum(e.codigo_saida == 0 for e in etapas)}/2 · tempo total: {duracao(total)}\n")
        return ResultadoTestes(codigo_saida, "".join(saida), tuple(etapas), total)
    finally:
        BLOQUEIO_EXPERIMENTO.release()


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    resultado = executar_testes(progresso=imprimir)
    return resultado.codigo_saida


if __name__ == "__main__":
    raise SystemExit(main())
