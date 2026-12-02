"""O contador de primitivas de cada versão bate com a f(n) fechada."""
import pytest

from src.api import VERSOES
from src.versoes import v0, v1, v2, v6
from src.versoes._pilha import pilha_ampliada


@pytest.mark.parametrize("versao", list(VERSOES))
def test_contador_bate_com_f(versao):
    m = VERSOES[versao]
    ns = range(0, 26) if versao == "v0" else [*range(0, 300), 1000]
    with pilha_ampliada(1000):
        for n in ns:
            valor, ops = m.fib_contado(n)
            assert valor == v0.fib(n) if n <= 25 else valor == m.fib(n)
            assert ops == m.f(n), (versao, n, ops, m.f(n))


def test_v0_formula_9F_menos_7():
    for n in range(0, 20):
        assert v0.f(n) == 9 * v0.fib(n + 1) - 7


def test_v0_chamadas_repetidas():
    # C(n, k) = F(n − k + 1) para 1 <= k <= n; C(n, 0) = F(n − 1)
    c = v0.chamadas_por_valor(6)
    assert c == {6: 1, 5: 1, 4: 2, 3: 3, 2: 5, 1: 8, 0: 5}
    assert v0.chamadas_por_valor(5)[2] == 3   # pista do anexo: fib(2) em fib(5)


def test_v2_so_perde_para_v1_em_n_4_e_5():
    piores = [n for n in range(0, 200) if v2.f(n) > v1.f(n)]
    assert piores == [4, 5]


def test_cada_versao_reduz_f_em_n_1000():
    fs = [VERSOES[v].f(1000) for v in VERSOES]
    assert fs == sorted(fs, reverse=True) and len(set(fs)) == 7


def test_v6_pior_caso():
    for L in range(2, 20):
        assert v6.f(2 ** L - 1) == v6.f_pior(2 ** L - 1) == 15 * L + 9
        assert v6.f(2 ** (L - 1)) == 14 * L + 10
