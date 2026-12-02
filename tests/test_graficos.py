"""Confere os dados desenhados e a gravação real dos gráficos com backend Agg."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.libs import experimento as exp


class GraficosTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plt = exp.carregar_pyplot()
        from src.libs import grafic
        cls.legado = grafic

    def setUp(self):
        self.tempos = [{"versao": exp.nome(v), "n": n, "tempo_s": (i + 1) * n * 1e-8,
                        "f_n": v.f(n), "tempo_por_primitiva_s": -1}
                       for i, v in enumerate(exp.VERSOES) for n in (40, 10, 20)]
        self.theta = exp.tabela_theta_v0(c1=2, c2=10)

    def test_pngs_com_dados_ordenados_unidades_e_cores_consistentes(self):
        from matplotlib.figure import Figure
        salvar_original = Figure.savefig
        capturas = {}
        figuras_antes = self.plt.get_fignums()

        def salvar(fig, caminho, *args, **kwargs):
            ax = fig.axes[0]
            capturas[Path(caminho).name] = {
                "escala": ax.get_yscale(), "rotulo_y": ax.get_ylabel(),
                "series": {l.get_label(): {"x": list(l.get_xdata()), "y": list(l.get_ydata()),
                                          "cor": l.get_color()} for l in ax.lines}}
            return salvar_original(fig, caminho, *args, **kwargs)

        with tempfile.TemporaryDirectory() as base:
            pasta = Path(base) / "resultados" / "execucao"
            with patch.object(Figure, "savefig", new=salvar):
                arquivos = exp.gerar_graficos(self.tempos, self.theta, pasta)
            self.assertEqual({p.name for p in arquivos}, {
                "grafico_tempo.png", "grafico_razao.png", "grafico_tempo_iterativas.png",
                "grafico_theta_v0.png", "grafico_primitivas.png"})
            for arquivo in arquivos:
                self.assertEqual(arquivo.parent, pasta)
                self.assertGreater(arquivo.stat().st_size, 10000)
                self.assertEqual(arquivo.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

        tempo = capturas["grafico_tempo.png"]
        primitivas = capturas["grafico_primitivas.png"]
        razao = capturas["grafico_razao.png"]
        iterativas = capturas["grafico_tempo_iterativas.png"]
        self.assertEqual(tempo["escala"], "log")
        self.assertEqual(primitivas["escala"], "log")
        self.assertIn("Número de primitivas", primitivas["rotulo_y"])
        self.assertEqual(len(primitivas["series"]), 7)
        self.assertEqual(razao["escala"], "linear")
        self.assertIn("(ns)", razao["rotulo_y"])
        self.assertEqual(iterativas["escala"], "linear")
        self.assertIn("(µs)", iterativas["rotulo_y"])
        self.assertEqual(len(tempo["series"]), 7)
        self.assertEqual(len(iterativas["series"]), len(exp.AMPLIADAS))
        for i, v in enumerate(exp.VERSOES):
            label = next(l for l in tempo["series"] if l.startswith(exp.nome(v) + " ·"))
            serie = tempo["series"][label]
            self.assertEqual(serie["x"], [10, 20, 40])
            self.assertEqual(primitivas["series"][label]["x"], serie["x"])
            self.assertEqual(primitivas["series"][label]["y"], [v.f(n) for n in (10, 20, 40)])
            self.assertEqual(primitivas["series"][label]["cor"], serie["cor"])
            for n, t, r in zip(serie["x"], serie["y"], razao["series"][label]["y"]):
                self.assertEqual(t, (i + 1) * n * 1e-8)
                self.assertAlmostEqual(r, t / v.f(int(n)) * 1e9)
            if v in exp.AMPLIADAS:
                self.assertEqual(iterativas["series"][label]["cor"], serie["cor"])
                for t, ampliado in zip(serie["y"], iterativas["series"][label]["y"]):
                    self.assertEqual(ampliado, t * 1e6)
        theta = capturas["grafico_theta_v0.png"]
        self.assertIn("c₁·φⁿ = 2·φⁿ", theta["series"])
        self.assertIn("c₂·φⁿ = 10·φⁿ", theta["series"])
        self.assertEqual(self.plt.get_fignums(), figuras_antes)

    def test_dados_invalidos_rejeitados_antes_de_criar_arquivos(self):
        for campo, valor in (("tempo_s", 0), ("tempo_s", float("nan")),
                             ("f_n", -1), ("f_n", float("inf"))):
            with self.subTest(campo=campo, valor=valor), tempfile.TemporaryDirectory() as base:
                tempos = [dict(l) for l in self.tempos]
                tempos[0][campo] = valor
                pasta = Path(base) / "graficos"
                with self.assertRaises(ValueError):
                    exp.gerar_graficos(tempos, self.theta, pasta)
                self.assertFalse(pasta.exists())
        with self.assertRaisesRegex(ValueError, "duplicado"):
            exp.gerar_graficos(self.tempos + [self.tempos[0]], self.theta)

    def test_figura_fechada_se_gravacao_falhar(self):
        from matplotlib.figure import Figure
        antes = self.plt.get_fignums()
        with tempfile.TemporaryDirectory() as pasta, \
                patch.object(Figure, "savefig", side_effect=OSError("falha de gravação")):
            with self.assertRaisesRegex(OSError, "falha de gravação"):
                exp.gerar_graficos(self.tempos, self.theta, pasta)
        self.assertEqual(self.plt.get_fignums(), antes)

    def test_funcao_antiga_preserva_valores_e_valida_antes_de_exibir(self):
        capturas = []
        antes = self.plt.get_fignums()

        def capturar():
            ax = self.plt.gcf().axes[0]
            capturas.append((list(ax.lines[0].get_xdata()), list(ax.lines[0].get_ydata())))

        with patch.object(self.plt, "show", side_effect=capturar) as exibir:
            self.legado.exibir_grafico([[2e-6, 4e-6]], n=[10, 50], funcoes=[lambda n: n])
            self.assertEqual(capturas, [([10, 50], [2e-6, 4e-6]),
                                       ([10, 50], [2e-6, 4e-6]),
                                       ([10, 50], [2e-7, 8e-8])])
            exibir.reset_mock()
            with self.assertRaises(ValueError):
                self.legado.exibir_grafico([[2, 4]], n=[10])
            with self.assertRaises(ValueError):
                self.legado.exibir_grafico([[2, 4]], n=[10, 50], funcoes=[lambda n: 0])
            exibir.assert_not_called()
        self.assertEqual(self.plt.get_fignums(), antes)


if __name__ == "__main__":
    unittest.main()
