"""Casos básicos, bordas, entrada inválida e regressão."""
import pytest

from src.api import VERSOES, calcular, validar

CONHECIDOS = {0: 0, 1: 1, 2: 1, 3: 2, 4: 3, 5: 5, 6: 8, 7: 13, 10: 55, 20: 6765, 30: 832040}
# Regressão: valores fixos (OEIS A000045), não recalculados pelo próprio código.
F50 = 12586269025
F90 = 2880067194370816120
F100 = 354224848179261915075
F1000_PREFIXO = "434665576869374564356885276750406258025646605173717804024817"  # 60 primeiros dígitos


@pytest.mark.parametrize("versao", list(VERSOES))
@pytest.mark.parametrize("n,esperado", sorted(CONHECIDOS.items()))
def test_valores_conhecidos(versao, n, esperado):
    assert calcular(versao, n) == esperado


@pytest.mark.parametrize("versao", [v for v in VERSOES if v != "v0"])
def test_regressao_f50_f90_f100(versao):
    assert calcular(versao, 50) == F50
    assert calcular(versao, 90) == F90
    assert calcular(versao, 100) == F100


def test_v0_regressao_no_limite_viavel():
    # v0 limitada a n <= 35 (N_MAXIMO); F(30) basta para regressão em tempo razoável
    assert calcular("v0", 30) == 832040


@pytest.mark.parametrize("versao", ["v1", "v2", "v3", "v4", "v5", "v6"])
def test_f1000_precisao_arbitraria(versao):
    valor = calcular(versao, 1000)
    assert len(str(valor)) == 209
    assert str(valor).startswith(F1000_PREFIXO)


def test_n_grande_v4_v5_v6_concordam():
    # n = 100.000: F(n) tem 20.899 dígitos (inteiros de precisão arbitrária)
    a, b, c = (calcular(v, 100_000) for v in ("v4", "v5", "v6"))
    assert a == b == c
    assert len(str(c)) == 20899


@pytest.mark.parametrize("versao", list(VERSOES))
def test_n_negativo(versao):
    with pytest.raises(ValueError):
        calcular(versao, -1)


@pytest.mark.parametrize("invalido", [2.5, "10", None, True, [5], 10.0])
def test_tipo_invalido(invalido):
    with pytest.raises(TypeError):
        validar(invalido)


def test_versao_desconhecida():
    with pytest.raises(ValueError, match="versão desconhecida"):
        calcular("v9", 5)


def test_limite_da_v0_documentado():
    with pytest.raises(ValueError, match="n <= 35"):
        calcular("v0", 36)


def test_recursivas_aguentam_n_alto_com_pilha_ampliada():
    assert calcular("v1", 2000) == calcular("v3", 2000) == calcular("v6", 2000)
