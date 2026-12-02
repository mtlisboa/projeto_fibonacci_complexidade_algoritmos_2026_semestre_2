"""Verifica o protocolo de medição sem executar recursões demoradas."""
import gc
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from src.libs import experimento as exp


class ProtocoloExperimentoTest(unittest.TestCase):
    def test_calibracao_nao_entra_nas_cinco_repeticoes(self):
        # A primeira calibração é curta: dobra o lote antes de colher as amostras.
        duracoes = [0.001, 0.03, 0.04, 0.06, 0.02, 0.08, 0.10]
        with patch.object(exp, "medir_lote", side_effect=duracoes) as medir:
            amostras = exp.medir_repeticoes(lambda n: n, 10)
        self.assertEqual(len(amostras), 5)
        self.assertEqual([a["repeticao"] for a in amostras], [1, 2, 3, 4, 5])
        self.assertTrue(all(a["chamadas"] == 2 for a in amostras))
        self.assertEqual([a["tempo_s"] for a in amostras], [0.02, 0.03, 0.01, 0.04, 0.05])
        self.assertEqual(medir.call_count, 7)

    def test_mediana_e_normalizacao_correspondem_aos_dados_brutos(self):
        amostras = [{"repeticao": i, "chamadas": 4, "tempo_lote_s": t * 4, "tempo_s": t}
                    for i, t in enumerate([9.0, 1.0, 5.0, 3.0, 7.0], 1)]
        with patch.object(exp, "medir_repeticoes", return_value=amostras), patch("builtins.print"):
            tempos, brutos = exp.medir_tempos(exp.NS_RECURSIVAS)
        self.assertEqual(len(brutos), 5 * len(tempos))
        for versao in exp.VERSOES:
            pontos = [l for l in tempos if l["versao"] == exp.nome(versao)]
            self.assertGreaterEqual(len(pontos), 8)
            for linha in pontos:
                self.assertEqual(linha["tempo_s"], 5.0)
                self.assertEqual(linha["f_n"], versao.f(linha["n"]))
                self.assertEqual(linha["tempo_por_primitiva_s"], 5.0 / versao.f(linha["n"]))
        v6_32 = next(l for l in tempos if l["versao"] == "v6" and l["n"] == 32)
        self.assertLess(v6_32["f_n"], v6_32["f_pior_n"])

    def test_gc_preservado_em_sucesso_e_excecao(self):
        estado_inicial = gc.isenabled()
        try:
            for ativo in (True, False):
                gc.enable() if ativo else gc.disable()
                exp.medir_lote(lambda n: n, 0, 1)
                self.assertEqual(gc.isenabled(), ativo)
                with self.assertRaisesRegex(RuntimeError, "falha simulada"):
                    exp.medir_lote(lambda n: self._falhar(), 0, 1)
                self.assertEqual(gc.isenabled(), ativo)
        finally:
            gc.enable() if estado_inicial else gc.disable()

    @staticmethod
    def _falhar():
        raise RuntimeError("falha simulada")

    def test_theta_respeita_n0_e_a_recorrencia(self):
        self.assertTrue(all(l["n"] >= exp.N0 and l["fecha"] for l in exp.tabela_theta_v0()))
        for n in range(2, 201):
            fn = exp.v0.f(n)
            self.assertEqual(fn, exp.v0.f(n - 1) + exp.v0.f(n - 2) + 7)
            self.assertLessEqual(exp.C1 * exp.PHI**n, fn)
            self.assertLessEqual(fn, exp.C2 * exp.PHI**n)

    def test_ganho_usa_maior_n_comum(self):
        tempos = []
        for i, versao in enumerate(exp.VERSOES):
            for n in ([10, 20] if i == 0 else [10, 20, 90]):
                tempos.append({"versao": exp.nome(versao), "n": n,
                               "tempo_s": 7 - i, "f_n": versao.f(n)})
        total = exp.calcular_ganhos(tempos)[0]
        self.assertEqual(total["n"], 20)
        self.assertEqual(total["ganho_tempo"], 7)

    def test_contador_incorreto_impede_medicao(self):
        divergencia = [{"bate": False, "saida_correta": True, "dentro_limite_pior": True}]
        with tempfile.TemporaryDirectory() as pasta, \
                patch.object(exp, "carregar_pyplot"), \
                patch.object(exp, "info_maquina", return_value="máquina de teste"), \
                patch.object(exp, "dados_maquina", return_value={}), \
                patch.object(exp, "conferir_contador", return_value=divergencia), \
                patch.object(exp, "medir_tempos") as medir, patch("builtins.print"):
            with self.assertRaisesRegex(RuntimeError, "Contador ou saída incorretos"):
                exp.main(["--saida", pasta])
            medir.assert_not_called()

    def test_execucoes_separadas_por_horario_local_sem_sobrescrever(self):
        # Já é 1º de dezembro em UTC, mas ainda é 30 de novembro em Fortaleza.
        instante = datetime(2026, 12, 1, 1, 2, 3, tzinfo=timezone.utc)
        amostras = [{"repeticao": i, "chamadas": 1, "tempo_lote_s": 0.01, "tempo_s": 0.01}
                    for i in range(1, 6)]
        contador = [{"bate": True, "saida_correta": True, "dentro_limite_pior": True}]
        with tempfile.TemporaryDirectory() as base, \
                patch.object(exp, "datetime", wraps=datetime) as relogio, \
                patch.object(exp, "carregar_pyplot"), \
                patch.object(exp, "dados_maquina", return_value={}), \
                patch.object(exp, "info_maquina", return_value="máquina de teste"), \
                patch.object(exp, "conferir_contador", return_value=contador), \
                patch.object(exp, "medir_repeticoes", return_value=amostras), \
                patch.object(exp, "gerar_graficos") as graficos, patch("builtins.print"):
            relogio.now.side_effect = lambda fuso: instante.astimezone(fuso)
            primeira = Path(base).resolve() / "2026-11-30_22-02-03"
            segunda = Path(base).resolve() / "2026-11-30_22-02-03_01"
            self.assertEqual(exp.main(["--saida", base]), 0)
            (primeira / "maquina.txt").write_text("preservar primeira execução", encoding="utf-8")
            self.assertEqual(exp.main(["--saida", base]), 0)
            self.assertEqual((primeira / "maquina.txt").read_text(encoding="utf-8"),
                             "preservar primeira execução")
            self.assertEqual({p.name for p in Path(base).iterdir()}, {primeira.name, segunda.name})
            arquivos = {"maquina.txt", "contador.csv", "theta_v0.csv", "evolucao.csv",
                        "tempos.csv", "medicoes.csv", "ganhos.csv", "metadados.json"}
            for pasta in (primeira, segunda):
                self.assertEqual({p.name for p in pasta.iterdir()}, arquivos)
                metadados = json.loads((pasta / "metadados.json").read_text(encoding="utf-8"))
                self.assertEqual(metadados["inicio_local"], "2026-11-30T22:02:03-03:00")
                self.assertEqual(metadados["inicio_utc"], instante.isoformat())
                self.assertEqual(metadados["fuso_horario"], "America/Fortaleza")
                self.assertEqual(metadados["limites_contador"],
                                 {"v0": 25, "v1_a_v3": 90, "v4_a_v6": [90, 1000]})
            self.assertEqual([chamada.args[2] for chamada in graficos.call_args_list],
                             [primeira, segunda])


if __name__ == "__main__":
    unittest.main()
