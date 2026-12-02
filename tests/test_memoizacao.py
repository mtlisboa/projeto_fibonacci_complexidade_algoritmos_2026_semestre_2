"""Correção, isolamento do cache e custo das versões com memória (v1 a v3)."""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from src.versoes import v1, v2, v3, v4


class MemoizacaoTest(unittest.TestCase):
    def test_resultado_e_contador_nas_bordas_e_entradas_grandes(self):
        for versao, quadratico, linear, constante, custo2 in (
            (v1, 4, 27, -33, 45), (v2, 2, 26, -17, 47)
        ):
            for n in [*range(91), 200, 500]:
                with self.subTest(versao=versao.__name__, n=n):
                    esperado = v4.fib(n)
                    custo = (2 if n <= 1 else custo2 if n == 2
                             else quadratico * n * n + linear * n + constante)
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
                    self.assertEqual(versao.fib(90), v4.fib(90))
                self.assertEqual(versao.contagem, anterior)
                self.assertEqual(saida.getvalue(), "")

    def test_custo_diminui_de_v1_ate_v4(self):
        for n in range(3, 1001):
            with self.subTest(n=n):
                self.assertEqual(v1.f(n) - v2.f(n), 2 * n * n + n - 16)
                self.assertEqual(v2.f(n) - v3.f(n), 2 * n * n + 7 * n - 12)
                self.assertEqual(v3.f(n) - v4.f(n), 9 * n - 6)
                self.assertLess(v4.f(n), v3.f(n))
                self.assertLess(v3.f(n), v2.f(n))
        self.assertEqual((v1.f(1000), v2.f(1000), v3.f(1000), v4.f(1000)),
                         (4026967, 2025983, 18995, 10001))

    def test_v3_e_resultado_e_contador_ate_500(self):
        for n in [*range(91), 200, 500]:
            with self.subTest(n=n):
                esperado = v4.fib(n)
                self.assertEqual(v3.fib(n), esperado)
                self.assertEqual(v3.contar(n), (esperado, v3.f(n)))

    def test_v4_preenche_o_vetor_na_mesma_ordem_da_v3(self):
        """Evidência da classificação: a v4 é a v3 sem a pilha de chamadas."""
        class Rastro(list):
            def __init__(self, base):
                super().__init__(base)
                self.escritas = []

            def __setitem__(self, k, x):
                self.escritas.append(k)
                super().__setitem__(k, x)

        for n in (2, 3, 10, 40):
            with self.subTest(n=n):
                memoria = Rastro([-1] * (n + 1))
                self.assertEqual(v3._fib_memoria(n, memoria), v4.fib(n))
                ordem_v3 = memoria.escritas
                self.assertEqual(ordem_v3, [1, 0] + list(range(2, n)))
                ordem_v4 = [1] + list(range(2, n + 1))
                crescentes_v3 = [k for k in ordem_v3 if k >= 1]
                self.assertEqual(crescentes_v3, ordem_v4[:-1])

    def test_busca_linear_e_seu_custo(self):
        memoria = [(1, 1), (0, 0), (2, 1), (3, 2)]
        for versao in (v1, v2):
            for alvo, esperado, custo in ((1, 0, 7), (3, 3, 19), (9, -1, 21)):
                with self.subTest(versao=versao.__name__, alvo=alvo):
                    versao.contagem = 0
                    self.assertEqual(versao._buscar_indice(alvo, memoria), esperado)
                    self.assertEqual(versao._buscar_indice_contado(alvo, memoria), esperado)
                    self.assertEqual(versao.contagem, custo)
            versao.contagem = 0
            self.assertEqual(versao._buscar_indice_contado(1, []), -1)
            self.assertEqual(versao.contagem, 5)

    def test_v2_elimina_buscas_repetidas_sem_mudar_a_memoria(self):
        for versao, buscas_esperadas in ((v1, 3 * 10 - 4), (v2, 2 * 10 - 2)):
            memoria = []
            with patch.object(versao, "_buscar_indice", wraps=versao._buscar_indice) as buscar:
                self.assertEqual(versao._fib_memoria(10, memoria), 55)
            self.assertEqual(buscar.call_count, buscas_esperadas)
            self.assertEqual(memoria, [(1, 1), (0, 0)] + [(i, v4.fib(i)) for i in range(2, 10)])


if __name__ == "__main__":
    unittest.main()
