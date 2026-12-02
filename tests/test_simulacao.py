"""Valida a execução parametrizada das sete versões no hub."""
import unittest
from unittest.mock import patch

from src.libs import experimento, simulacao


class SimulacaoTest(unittest.TestCase):
    def test_sete_versoes_produzem_valores_e_contagens_corretos(self):
        for versao in simulacao.VERSOES:
            for n, esperado in ((0, 0), (1, 1), (2, 1), (10, 55)):
                with self.subTest(versao=versao, n=n):
                    r = simulacao.simular(versao, n, repeticoes=2)
                    self.assertEqual(r['resultado'], esperado)
                    self.assertEqual(r['contado'], r['f_n'])
                    self.assertGreaterEqual(r['f_pior_n'], r['f_n'])
                    self.assertGreaterEqual(r['tempo_s'], 0)

    def test_parametros_invalidos_nao_executam_recursao(self):
        with patch.object(experimento.v0, 'fib') as fib:
            for n in (-1, 1.5, True, 1000):
                with self.subTest(n=n), self.assertRaises(ValueError):
                    simulacao.simular('v0', n)
            fib.assert_not_called()
        with self.assertRaises(ValueError):
            simulacao.simular('v7', 10)
        for repeticoes in (0, 6):
            with self.assertRaises(ValueError):
                simulacao.simular('v6', 10, repeticoes)

    def test_contagem_pode_ser_desativada(self):
        with patch.object(experimento.v6, 'contar') as contar:
            r = simulacao.simular('v6', 1000, contar=False)
        self.assertIsNone(r['contado'])
        self.assertEqual(r['resultado'], experimento.v4.fib(1000))
        contar.assert_not_called()

    def test_erro_do_algoritmo_libera_bloqueio(self):
        with patch.object(experimento.v6, 'fib', side_effect=RuntimeError('falha simulada')):
            with self.assertRaisesRegex(RuntimeError, 'falha simulada'):
                simulacao.simular('v6', 10)
        self.assertFalse(experimento.BLOQUEIO_EXPERIMENTO.locked())

    def test_nao_simula_durante_outra_execucao(self):
        with experimento.BLOQUEIO_EXPERIMENTO:
            with self.assertRaisesRegex(RuntimeError, 'Aguarde'):
                simulacao.simular('v6', 10)


if __name__ == '__main__':
    unittest.main()
