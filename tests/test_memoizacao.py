"""Correção, isolamento do cache e custo das etapas anteriores à v3."""
import io
import unittest
from contextlib import redirect_stdout

from src.versoes import v1, v2, v3


class MemoizacaoTest(unittest.TestCase):
    def test_resultado_e_contador_nas_bordas_e_entradas_grandes(self):
        for versao, coeficiente, constante in ((v1, 16, -5), (v2, 14, -7)):
            for n in [*range(91), 200, 500]:
                with self.subTest(versao=versao.__name__, n=n):
                    esperado = v3.fib(n)
                    custo = 2 if n <= 1 else coeficiente * n + constante
                    self.assertEqual(versao.fib(n), esperado)
                    self.assertEqual(versao.contar(n), (esperado, custo))
                    self.assertEqual(versao.f(n), custo)

    def test_cache_e_contador_nao_dependem_das_chamadas_anteriores(self):
        for versao in (v1, v2):
            with self.subTest(versao=versao.__name__):
                primeira = versao.contar(90)
                versao.fib(90)
                versao.contar(10)
                self.assertEqual(versao.contar(90), primeira)
                self.assertEqual(versao.contar(0), (0, 2))
                self.assertEqual(versao.contar(90), primeira)

    def test_funcao_medida_nao_imprime_nem_altera_o_contador(self):
        for versao in (v1, v2):
            with self.subTest(versao=versao.__name__):
                versao.contar(20)
                anterior = versao.contagem
                saida = io.StringIO()
                with redirect_stdout(saida):
                    self.assertEqual(versao.fib(90), v3.fib(90))
                self.assertEqual(versao.contagem, anterior)
                self.assertEqual(saida.getvalue(), "")

    def test_custo_diminui_de_v1_para_v2_e_para_v3(self):
        for n in range(3, 1001):
            with self.subTest(n=n):
                self.assertEqual(v1.f(n) - v2.f(n), 2 * n + 2)
                self.assertEqual(v2.f(n) - v3.f(n), 4 * n - 8)
                self.assertLess(v3.f(n), v2.f(n))
        self.assertEqual((v1.f(1000), v2.f(1000), v3.f(1000)),
                         (15995, 13993, 10001))


if __name__ == "__main__":
    unittest.main()
