"""Exporta docs/relatorio.md para docs/relatorio.pdf (Markdown -> HTML -> PDF) e docs/relatorio.docx.

Uso (na pasta jose_carlos_fibonacci):  python docs/exportar_pdf.py
Dependências: Markdown, xhtml2pdf e pypandoc_binary (requirements.txt).
"""
from pathlib import Path

import markdown
import matplotlib
from xhtml2pdf import pisa

DOCS = Path(__file__).resolve().parent
# Fontes DejaVu (vêm junto com o matplotlib) cobrem φ, Θ, ⁴, ≤, │ etc.
FONTES = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
CSS = f"""
@font-face {{ font-family: Texto; src: url('{FONTES / "DejaVuSans.ttf"}'); }}
@font-face {{ font-family: Texto; src: url('{FONTES / "DejaVuSans-Bold.ttf"}'); font-weight: bold; }}
@font-face {{ font-family: Mono; src: url('{FONTES / "DejaVuSansMono.ttf"}'); }}
""" + """
@page { size: A4; margin: 2cm 1.8cm; @frame footer { -pdf-frame-content: rodape; bottom: 1cm; height: 1cm; } }
body { font-family: Texto; font-size: 9.5pt; line-height: 1.35; color: #1f1f1f; }
h1 { font-size: 17pt; color: #1b2a4a; } h2 { font-size: 13pt; color: #1b2a4a; margin-top: 14pt; }
h3 { font-size: 11pt; color: #1b2a4a; margin-top: 10pt; }
table { border: 0.5pt solid #9c9c9c; margin: 4pt 0; } th { background: #e8ecf4; }
td, th { padding: 2pt 3pt; font-size: 8.5pt; }
pre { background: #f4f4f4; border: 0.5pt solid #d0d0d0; padding: 5pt; font-size: 7.5pt; font-family: Mono; }
code { font-family: Mono; font-size: 8.5pt; } blockquote { color: #1b2a4a; margin-left: 10pt; }
img { width: 16.5cm; }
"""


def exportar(origem: Path = DOCS / "relatorio.md", destino: Path = DOCS / "relatorio.pdf") -> Path:
    texto = origem.read_text(encoding="utf-8")
    corpo = markdown.markdown(texto, extensions=["tables", "fenced_code"])
    html = (f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{corpo}"
            f"<div id='rodape' style='text-align:center;font-size:8pt;color:#5c5c5c'>"
            f"José Carlos — Fibonacci — página <pdf:pagenumber/></div></body></html>")

    def caminho(uri, _rel):  # imagens relativas ao .md (../results/*.png)
        p = (origem.parent / uri).resolve()
        return str(p) if p.exists() else uri

    with destino.open("wb") as fp:
        r = pisa.CreatePDF(html, dest=fp, encoding="utf-8", link_callback=caminho)
    if r.err:
        raise SystemExit(f"falha ao gerar PDF ({r.err} erros)")
    return destino


def exportar_docx(origem: Path = DOCS / "relatorio.md", destino: Path = DOCS / "relatorio.docx") -> Path:
    """Versão editável (Word) via pandoc embutido no pacote pypandoc_binary."""
    import pypandoc
    pypandoc.convert_file(str(origem), "docx", outputfile=str(destino),
                          extra_args=[f"--resource-path={origem.parent}"])
    return destino


if __name__ == "__main__":
    print(exportar())
    print(exportar_docx())
