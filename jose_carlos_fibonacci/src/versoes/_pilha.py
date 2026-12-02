"""Ampliação temporária do limite de recursão do Python para as versões recursivas.

O CPython limita a pilha a ~1.000 quadros por padrão; v1–v3 descem até n quadros.
"""
import sys
from contextlib import contextmanager


@contextmanager
def pilha_ampliada(n: int, folga: int = 200):
    anterior = sys.getrecursionlimit()
    sys.setrecursionlimit(max(anterior, 2 * n + folga))
    try:
        yield
    finally:
        sys.setrecursionlimit(anterior)
