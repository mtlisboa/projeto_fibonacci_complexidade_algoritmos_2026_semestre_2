"""Equivalência entre todas as versões (Etapa 3) + teste negativo."""
import random

import pytest

from src.api import VERSOES, calcular
from src.versoes import v0

SEMENTE = 2026
N_MAX_V0 = 25           # v0 roda 1.000 vezes: limitado a n <= 25
N_MAX_RECURSIVAS = 1500  # v1–v3
N_MAX_ITERATIVAS = 5000  # v4–v6


def _amostras(qtd, limite, semente):
    rng = random.Random(semente)
    return [rng.randint(0, limite) for _ in range(qtd)]


@pytest.mark.parametrize("versao", [v for v in VERSOES if v != "v0"])
def test_1000_aleatorios_contra_v0(versao):
    for n in _amostras(1000, N_MAX_V0, SEMENTE):
        assert calcular(versao, n) == v0.fib(n), (versao, n)


@pytest.mark.parametrize("versao", ["v1", "v2", "v3", "v5", "v6"])
def test_1000_aleatorios_n_alto_contra_v4(versao):
    """Acima do alcance da v0, a v4 (já validada contra a v0) é a referência."""
    limite = N_MAX_RECURSIVAS if VERSOES[versao].RECURSIVA else N_MAX_ITERATIVAS
    for n in _amostras(1000, limite, SEMENTE + 1):
        assert calcular(versao, n) == calcular("v4", n), (versao, n)


def test_bordas_todas_iguais():
    for n in (0, 1, 2, 3, N_MAX_V0):
        resultados = {v: calcular(v, n) for v in VERSOES}
        assert len(set(resultados.values())) == 1, resultados


def test_v6_potencias_de_dois_e_todos_bits_um():
    # caminhos extremos do Fast Doubling: só bits 0 depois do líder / só bits 1
    for L in range(1, 13):
        for n in (2 ** L, 2 ** L - 1, 2 ** L + 1):
            assert calcular("v6", n) == calcular("v5", n), n


def _comparar(fn_teste, fn_ref, ns):
    """Devolve a lista de n em que fn_teste diverge de fn_ref."""
    return [n for n in ns if fn_teste(n) != fn_ref(n)]


def test_negativo_valor_errado_e_detectado():
    """Uma versão sabotada (erra F(17) por 1) TEM que ser apontada pelo comparador."""
    def sabotada(n):
        valor = calcular("v5", n)
        return valor + 1 if n == 17 else valor

    divergencias = _comparar(sabotada, v0.fib, range(N_MAX_V0 + 1))
    assert divergencias == [17]


def test_negativo_off_by_one_e_detectado():
    """Erro clássico: devolver F(n+1) em vez de F(n)."""
    errada = lambda n: calcular("v5", n + 1)
    assert _comparar(errada, v0.fib, range(10)) != []
