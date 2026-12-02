"""Ponto único de acesso às versões: validação de entrada e limites por versão."""
import sys
import time

from src.versoes import v0, v1, v2, v3, v4, v5, v6
from src.versoes._pilha import pilha_ampliada

# F(n) para n grande tem dezenas de milhares de dígitos; o Python 3.11+ limita
# a conversão int -> str a 4.300 dígitos por padrão. Removemos o limite.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

VERSOES = {m.NOME: m for m in (v0, v1, v2, v3, v4, v5, v6)}


def validar(n) -> int:
    """Aceita somente int (bool não) com n >= 0."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"n deve ser um inteiro, recebido {type(n).__name__}: {n!r}")
    if n < 0:
        raise ValueError(f"n deve ser >= 0 (F(n) não está definido aqui para n = {n})")
    return n


def modulo(versao: str):
    try:
        return VERSOES[versao]
    except KeyError:
        raise ValueError(f"versão desconhecida: {versao!r} (use {', '.join(VERSOES)})") from None


def checar_limite(versao: str, n: int, forcar: bool = False) -> None:
    m = modulo(versao)
    if n > m.N_MAXIMO and not forcar:
        raise ValueError(
            f"{versao} aceita n <= {m.N_MAXIMO} ({m.CLASSE_TEMPO}"
            f"{', recursiva' if m.RECURSIVA else ''}); use --forcar para ignorar"
        )


def calcular(versao: str, n, forcar: bool = False) -> int:
    n = validar(n)
    checar_limite(versao, n, forcar)
    m = modulo(versao)
    with pilha_ampliada(n if m.RECURSIVA else 0):
        return m.fib(n)


def executar(versao: str, n, contar: bool = True, forcar: bool = False) -> dict:
    """Calcula F(n), mede o tempo (uma chamada) e, se pedido, conta primitivas."""
    n = validar(n)
    checar_limite(versao, n, forcar)
    m = modulo(versao)
    with pilha_ampliada(n if m.RECURSIVA else 0):
        inicio = time.perf_counter_ns()
        valor = m.fib(n)
        fim = time.perf_counter_ns()
        ops = m.fib_contado(n)[1] if contar else None
    return {"versao": versao, "n": n, "valor": valor, "tempo_ns": fim - inicio,
            "primitivas": ops, "f_n": m.f(n)}
