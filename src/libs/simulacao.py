"""Execução individual para explorar as versões sem alterar o protocolo da coleta."""
import statistics
import time

from src.libs import experimento

VERSOES = {experimento.nome(v): v for v in experimento.VERSOES}
LIMITES = {"v0": 32, "v1": 500, "v2": 500, "v3": 1000, "v4": 1000, "v5": 1000, "v6": 1000}


def simular(versao, n, repeticoes=1, contar=True):
    if versao not in VERSOES:
        raise ValueError("Escolha uma versão entre v0 e v6.")
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("n deve ser um inteiro não negativo.")
    if n > LIMITES[versao]:
        raise ValueError(f"Na simulação, {versao} aceita n até {LIMITES[versao]}. Escolha outra versão para entradas maiores.")
    if isinstance(repeticoes, bool) or not isinstance(repeticoes, int) or not 1 <= repeticoes <= 5:
        raise ValueError("Escolha de 1 a 5 repetições.")
    if not experimento.BLOQUEIO_EXPERIMENTO.acquire(blocking=False):
        raise RuntimeError("Aguarde a execução atual terminar antes de simular.")
    try:
        algoritmo = VERSOES[versao]
        tempos = []
        for _ in range(repeticoes):
            inicio = time.perf_counter()
            resultado = algoritmo.fib(n)
            tempos.append(time.perf_counter() - inicio)
        if resultado != experimento.v3.fib(n):
            raise RuntimeError("A saída da versão difere da referência de Fibonacci.")
        fn = algoritmo.f(n)
        contado = None
        if contar:
            valor, contado = algoritmo.contar(n)
            if valor != resultado or contado != fn:
                raise RuntimeError("O contador ou o resultado instrumentado difere da fórmula teórica.")
        return {"versao": versao, "n": n, "resultado": resultado, "repeticoes": repeticoes,
                "tempo_s": statistics.median(tempos), "contado": contado, "f_n": fn,
                "f_pior_n": experimento.f_pior(algoritmo, n)}
    finally:
        experimento.BLOQUEIO_EXPERIMENTO.release()
