"""Testes de fumaça da interface de linha de comando."""
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]


def rodar(*args):
    return subprocess.run([sys.executable, str(RAIZ / "fib.py"), *args],
                          capture_output=True, text=True, cwd=RAIZ)


def test_help():
    r = rodar("--help")
    assert r.returncode == 0 and "calcular" in r.stdout and "experimento" in r.stdout


def test_calcular_mostra_resultado_tempo_e_primitivas():
    r = rodar("calcular", "-v", "v3", "-n", "50")
    assert r.returncode == 0
    assert "12586269025" in r.stdout and "Tempo" in r.stdout and "confere" in r.stdout


def test_comparar_todas_iguais():
    r = rodar("comparar", "-n", "20")
    assert r.returncode == 0 and "DIVERGE" not in r.stdout and r.stdout.count("6765") == 7


def test_arvore():
    r = rodar("arvore", "-n", "5")
    assert r.returncode == 0 and "fib(2): 3×" in r.stdout and "Total de chamadas: 15" in r.stdout


@pytest.mark.parametrize("args,trecho", [
    (("calcular", "-n", "-1"), "n deve ser >= 0"),
    (("calcular", "-n", "x"), "n deve ser um inteiro"),
    (("calcular", "-v", "v0", "-n", "40"), "v0 aceita n <= 35"),
    (("arvore", "-n", "12"), "use n <= 8"),
])
def test_erros_claros(args, trecho):
    r = rodar(*args)
    assert r.returncode != 0 and trecho in r.stderr
