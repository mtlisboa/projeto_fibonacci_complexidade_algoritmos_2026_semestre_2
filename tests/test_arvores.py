import unittest

from src.libs.arvore_estructure import NodeFib
from src.versoes import v0, v1, v2, v3, v4, v5, v6


class ArvoresTest(unittest.TestCase):
    def test_resultados_nos_e_isolamento(self):
        for versao in (v0, v1, v2, v3, v4, v5, v6):
            raiz = NodeFib(-1)
            versao.contar(5)
            contador = versao.contagem
            for n in (8, 0, 1, 2, 7, 4):
                with self.subTest(versao=versao.__name__, n=n):
                    self.assertEqual(versao.fib_registrado_three(n, raiz), versao.fib(n))
                    self.assertEqual((raiz.value, raiz.result), (n, versao.fib(n)))
                    pendentes = [raiz]
                    visitados = set()
                    while pendentes:
                        no = pendentes.pop()
                        self.assertNotIn(id(no), visitados)
                        visitados.add(id(no))
                        self.assertEqual(no.result, v4.fib(no.value))
                        pendentes.extend(filho for filho in (no.left, no.right) if filho is not None)
                    if n <= 1 and versao is not v6:
                        self.assertIsNone(raiz.left)
                        self.assertIsNone(raiz.right)
                    self.assertEqual(versao.contagem, contador)

    def test_cache_nao_expande_chamadas_reutilizadas(self):
        for versao in (v1, v2, v3):
            raiz = NodeFib(6)
            versao.fib_registrado_three(6, raiz)
            self.assertEqual(raiz.left.value, 5)
            self.assertEqual((raiz.right.value, raiz.right.result), (4, 3))
            self.assertIsNone(raiz.right.left)
            self.assertIsNone(raiz.right.right)

    def test_fast_doubling_registra_uma_etapa_por_bit(self):
        for n in (2, 7, 8, 31, 90, 1000):
            raiz = NodeFib(n)
            self.assertEqual(v6.fib_registrado_three(n, raiz), v6.fib(n))
            etapas = 0
            while raiz.left is not None:
                etapas += 1
                raiz = raiz.left
            self.assertEqual(etapas, n.bit_length())
