"""Gera PDF e Word do mesmo conteúdo estruturado, sem alterar os dados da coleta.

Uso: python scripts/gerar_relatorio.py --conteudo relatorio/conteudo.json
Dependências opcionais desta ferramenta: reportlab, python-docx e matplotlib.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parents[1]
MARGEM = 51.024
AZUL = "163C5B"
CINZA = "53636C"
CLARO = "F1F5F8"
NOME = "Relatorio-Complexidade-Fibonacci"


def _carregar_docx():
    try:
        import docx
    except ImportError:
        temporario = Path(os.environ.get("TEMP", tempfile.gettempdir())) / "trabalho_fib_pdf_docx"
        if not (temporario / "docx").is_dir():
            raise RuntimeError("Instale python-docx para gerar a versão editável do relatório.") from None
        sys.path.insert(0, str(temporario))
        import docx
    return docx


def _fontes_pdf():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    import matplotlib

    diretorio = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
    arquivos = {"FibSans": "DejaVuSans.ttf", "FibSansBold": "DejaVuSans-Bold.ttf",
                "FibSansItalic": "DejaVuSans-Oblique.ttf", "FibMono": "DejaVuSansMono.ttf"}
    for nome, arquivo in arquivos.items():
        if nome not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(nome, str(diretorio / arquivo)))
    pdfmetrics.registerFontFamily("FibSans", normal="FibSans", bold="FibSansBold",
                                 italic="FibSansItalic", boldItalic="FibSansBold")


def _texto_pdf(texto):
    return escape(str(texto)).replace("\n", "<br/>")


def _larguras(bloco, largura):
    colunas = len(bloco["headers"])
    proporcoes = bloco.get("widths", [1] * colunas)
    if len(proporcoes) != colunas or any(float(x) <= 0 for x in proporcoes):
        raise ValueError("Larguras de tabela devem ser positivas e corresponder às colunas.")
    soma = sum(proporcoes)
    return [largura * valor / soma for valor in proporcoes]


def _codigo_quebrado(texto, largura, fonte="FibMono", tamanho=7.3):
    from reportlab.pdfbase.pdfmetrics import stringWidth
    saida = []
    for linha in texto.expandtabs(4).splitlines():
        if not linha:
            saida.append("")
            continue
        atual = ""
        for caractere in linha:
            if atual and stringWidth(atual + caractere, fonte, tamanho) > largura:
                saida.append(atual)
                atual = "    " + caractere
            else:
                atual += caractere
        saida.append(atual)
    return "\n".join(saida)


def gerar_pdf(conteudo, destino):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                   Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle)
    from reportlab.lib.utils import ImageReader

    _fontes_pdf()
    meta = conteudo["metadata"]
    largura = A4[0] - 2 * MARGEM
    estilos = {
        "p": ParagraphStyle("Corpo", fontName="FibSans", fontSize=9.6, leading=14,
                            spaceAfter=8, textColor=colors.black, splitLongWords=True),
        "h1": ParagraphStyle("Secao", fontName="FibSansBold", fontSize=17, leading=22,
                             spaceBefore=5, spaceAfter=12, textColor=colors.HexColor("#" + AZUL), keepWithNext=True),
        "h2": ParagraphStyle("Subsecao", fontName="FibSansBold", fontSize=12.2, leading=16,
                             spaceBefore=11, spaceAfter=8, textColor=colors.HexColor("#" + AZUL), keepWithNext=True),
        "note": ParagraphStyle("Nota", fontName="FibSans", fontSize=8.2, leading=11.5,
                               spaceAfter=9, textColor=colors.HexColor("#" + CINZA)),
        "caption": ParagraphStyle("Legenda", fontName="FibSans", fontSize=8.1, leading=11,
                                  spaceBefore=4, spaceAfter=10, textColor=colors.HexColor("#" + CINZA)),
        "cell": ParagraphStyle("Celula", fontName="FibSans", fontSize=8, leading=11,
                               textColor=colors.black, splitLongWords=True),
        "th": ParagraphStyle("CabecalhoTabela", fontName="FibSansBold", fontSize=8, leading=11,
                             textColor=colors.white, splitLongWords=True),
        "code": ParagraphStyle("Codigo", fontName="FibMono", fontSize=7.3, leading=9.8,
                               leftIndent=7, rightIndent=7, spaceBefore=3, spaceAfter=10,
                               backColor=colors.HexColor("#" + CLARO), borderPadding=7),
        "cover": ParagraphStyle("Capa", fontName="FibSansBold", fontSize=28, leading=34,
                                textColor=colors.HexColor("#" + AZUL), spaceAfter=16),
    }
    historia = []
    for bloco in conteudo["blocks"]:
        tipo = bloco["type"]
        if tipo == "cover":
            historia.extend([Spacer(1, 65),
                             Paragraph("Complexidade de Algoritmos · Projeto prático · 2026.2", estilos["note"]),
                             Spacer(1, 18), Paragraph(_texto_pdf(meta["titulo"]), estilos["cover"]),
                             Paragraph(_texto_pdf(meta.get("subtitulo", "")), estilos["p"]), Spacer(1, 15)])
            if meta.get("integrantes"):
                historia.extend([Paragraph(f"<b>{_texto_pdf(meta['integrantes'])}</b>", estilos["p"]), Spacer(1, 6)])
            if bloco.get("text"):
                historia.append(Paragraph(_texto_pdf(bloco["text"]), estilos["p"]))
            historia.extend([Spacer(1, 15),
                             Paragraph(_texto_pdf(f"Coleta selecionada: {meta['coleta']}"), estilos["note"]),
                             Paragraph(_texto_pdf(f"Atualização: {meta['data_atualizacao']}"), estilos["note"])])
            for chave in ("resumo", "validacao"):
                if meta.get(chave):
                    historia.append(Paragraph(_texto_pdf(meta[chave]), estilos["p"]))
        elif tipo == "pagebreak":
            historia.append(PageBreak())
        elif tipo in ("h1", "h2", "p", "note"):
            historia.append(Paragraph(_texto_pdf(bloco["text"]), estilos[tipo]))
        elif tipo == "code":
            codigo = _codigo_quebrado(bloco["text"], largura - 28)
            trecho = Preformatted(codigo, estilos["code"], maxLineLength=None)
            historia.append(KeepTogether([trecho]) if len(codigo.splitlines()) <= 50 else trecho)
        elif tipo == "table":
            linhas = [[Paragraph(_texto_pdf(x), estilos["th"]) for x in bloco["headers"]]]
            for linha in bloco["rows"]:
                if len(linha) != len(bloco["headers"]):
                    raise ValueError("Linha de tabela com número incorreto de colunas.")
                linhas.append([Paragraph(_texto_pdf(x), estilos["cell"]) for x in linha])
            tabela = Table(linhas, colWidths=_larguras(bloco, largura), repeatRows=1,
                           hAlign="LEFT", splitByRow=True)
            tabela.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#" + AZUL)),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#" + CLARO)]),
                ("LINEBELOW", (0, 0), (-1, 0), .5, colors.HexColor("#" + AZUL)),
            ]))
            if bloco.get("caption"):
                legenda = Paragraph(_texto_pdf(bloco["caption"]), estilos["caption"])
                if tabela.wrap(largura, 10000)[1] <= 600:
                    historia.append(KeepTogether([tabela, legenda]))
                else:
                    # Uma tabela extensa pode continuar na página seguinte.
                    # A legenda fica junto ao início, em vez de isolada após a tabela.
                    legenda.keepWithNext = True
                    historia.extend([legenda, tabela])
            else:
                historia.append(tabela)
                historia.append(Spacer(1, 9))
        elif tipo == "figure":
            caminho = RAIZ / bloco["path"]
            w, h = ImageReader(str(caminho)).getSize()
            escala = min(min(bloco.get("width", largura), largura) / w,
                         bloco.get("max_height", 360) / h)
            figura = Image(str(caminho), width=w * escala, height=h * escala)
            figura.hAlign = "LEFT"
            legenda = Paragraph(_texto_pdf(bloco.get("caption", "")), estilos["caption"])
            historia.append(KeepTogether([figura, legenda]))
        else:
            raise ValueError(f"Tipo de bloco desconhecido: {tipo}")

    def pagina(canvas, doc):
        canvas.saveState()
        canvas.setFont("FibSans", 8)
        canvas.setFillColor(colors.HexColor("#" + CINZA))
        if doc.page > 1:
            canvas.drawString(MARGEM, A4[1] - 32, "Fibonacci · análise e refatoração de algoritmos clássicos")
        canvas.drawString(MARGEM, 29, "Complexidade de Algoritmos · 2026.2")
        canvas.drawRightString(A4[0] - MARGEM, 29, str(doc.page))
        canvas.restoreState()

    documento = SimpleDocTemplate(str(destino), pagesize=A4, leftMargin=MARGEM, rightMargin=MARGEM,
                                  topMargin=51, bottomMargin=51, title=meta["titulo"],
                                  author="Projeto Fibonacci", pageCompression=True)
    documento.build(historia, onFirstPage=pagina, onLaterPages=pagina)


def gerar_docx(conteudo, destino):
    _carregar_docx()
    from docx import Document
    from docx.enum.text import WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor
    from PIL import Image

    doc = Document()
    secao = doc.sections[0]
    secao.page_width, secao.page_height = Pt(595.276), Pt(841.89)
    secao.top_margin = secao.bottom_margin = secao.left_margin = secao.right_margin = Pt(MARGEM)
    secao.header_distance = secao.footer_distance = Pt(24)
    secao.different_first_page_header_footer = True
    largura = 595.276 - 2 * MARGEM
    estilos = doc.styles
    for nome in ("Normal", "Title", "Heading 1", "Heading 2", "Caption"):
        estilos[nome].font.name = "DejaVu Sans"
        estilos[nome]._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "DejaVu Sans")
    normal = estilos["Normal"]
    normal.font.size = Pt(9.6)
    normal.paragraph_format.line_spacing = Pt(14)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.widow_control = True
    for nome, tamanho in (("Title", 28), ("Heading 1", 17), ("Heading 2", 12.2)):
        estilo = estilos[nome]
        estilo.font.size = Pt(tamanho)
        estilo.font.bold = True
        estilo.font.color.rgb = RGBColor.from_string(AZUL)
        estilo.paragraph_format.keep_with_next = True
        estilo.paragraph_format.space_before = Pt(11)
        estilo.paragraph_format.space_after = Pt(9)
    estilos["Caption"].font.size = Pt(8.1)
    estilos["Caption"].font.italic = False
    estilos["Caption"].font.color.rgb = RGBColor.from_string(CINZA)
    estilos["Caption"].paragraph_format.space_after = Pt(10)
    estilos["Caption"].paragraph_format.line_spacing = Pt(11)
    header = secao.header.paragraphs[0]
    header.text = "Fibonacci · análise e refatoração de algoritmos clássicos"
    header.style = estilos["Caption"]
    for footer in (secao.footer.paragraphs[0], secao.first_page_footer.paragraphs[0]):
        footer.text = "Complexidade de Algoritmos · 2026.2"
        footer.style = estilos["Caption"]
        footer.paragraph_format.tab_stops.add_tab_stop(Pt(largura - 20))
        footer.add_run("\t")
        campo = OxmlElement("w:fldSimple")
        campo.set(qn("w:instr"), "PAGE")
        footer._p.append(campo)

    def sombrear(elemento, cor):
        pr = elemento.get_or_add_pPr() if elemento.tag == qn("w:p") else elemento.get_or_add_tcPr()
        shade = OxmlElement("w:shd")
        shade.set(qn("w:fill"), cor)
        pr.append(shade)

    meta = conteudo["metadata"]
    doc.core_properties.title = meta["titulo"]
    doc.core_properties.subject = meta.get("subtitulo", "")
    doc.core_properties.author = meta.get("integrantes", "Projeto Fibonacci").removeprefix("Integrantes: ")
    for bloco in conteudo["blocks"]:
        tipo = bloco["type"]
        if tipo == "cover":
            p = doc.add_paragraph("Complexidade de Algoritmos · Projeto prático · 2026.2", "Caption")
            p.paragraph_format.space_before = Pt(65)
            doc.add_paragraph(meta["titulo"], "Title")
            doc.add_paragraph(meta.get("subtitulo", ""))
            if meta.get("integrantes"):
                doc.add_paragraph().add_run(meta["integrantes"]).bold = True
            if bloco.get("text"):
                doc.add_paragraph(bloco["text"])
            doc.add_paragraph(f"Coleta selecionada: {meta['coleta']}", "Caption")
            doc.add_paragraph(f"Atualização: {meta['data_atualizacao']}", "Caption")
            for chave in ("resumo", "validacao"):
                if meta.get(chave):
                    doc.add_paragraph(meta[chave])
        elif tipo == "pagebreak":
            doc.add_page_break()
        elif tipo in ("h1", "h2"):
            doc.add_paragraph(bloco["text"], "Heading 1" if tipo == "h1" else "Heading 2")
        elif tipo in ("p", "note"):
            doc.add_paragraph(bloco["text"], "Caption" if tipo == "note" else "Normal")
        elif tipo == "code":
            p = doc.add_paragraph()
            p.paragraph_format.line_spacing = Pt(9.8)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(10)
            p.paragraph_format.keep_together = len(bloco["text"].splitlines()) < 46
            p.paragraph_format.left_indent = Pt(7)
            sombrear(p._p, CLARO)
            for i, linha in enumerate(bloco["text"].expandtabs(4).splitlines()):
                if i:
                    p.add_run().add_break(WD_BREAK.LINE)
                run = p.add_run(linha)
                run.font.name = "DejaVu Sans Mono"
                run.font.size = Pt(7.3)
        elif tipo == "table":
            tabela = doc.add_table(rows=1, cols=len(bloco["headers"]))
            tabela.autofit = False
            larguras = _larguras(bloco, largura)
            for coluna, w in zip(tabela.columns, larguras):
                coluna.width = Pt(w)
            for celula, texto in zip(tabela.rows[0].cells, bloco["headers"]):
                celula.text = str(texto)
                sombrear(celula._tc, AZUL)
            linha_pr = tabela.rows[0]._tr.get_or_add_trPr()
            linha_pr.append(OxmlElement("w:tblHeader"))
            for linha in bloco["rows"]:
                celulas = tabela.add_row().cells
                for celula, texto in zip(celulas, linha):
                    celula.text = str(texto)
            for i, linha in enumerate(tabela.rows):
                linha._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
                for j, celula in enumerate(linha.cells):
                    celula.width = Pt(larguras[j])
                    if i > 0 and i % 2 == 0:
                        sombrear(celula._tc, CLARO)
                    for p in celula.paragraphs:
                        p.paragraph_format.space_after = Pt(3)
                        p.paragraph_format.space_before = Pt(3)
                        p.paragraph_format.line_spacing = Pt(11)
                        for run in p.runs:
                            run.font.name = "DejaVu Sans"
                            run.font.size = Pt(8)
                            if i == 0:
                                run.font.bold = True
                                run.font.color.rgb = RGBColor(255, 255, 255)
            if bloco.get("caption"):
                for celula in tabela.rows[-1].cells:
                    for p in celula.paragraphs:
                        p.paragraph_format.keep_with_next = True
                doc.add_paragraph(bloco["caption"], "Caption")
            else:
                vazio = doc.add_paragraph()
                vazio.paragraph_format.space_after = Pt(2)
                vazio.paragraph_format.space_before = Pt(0)
                vazio.paragraph_format.line_spacing = Pt(2)
                vazio.add_run().font.size = Pt(2)
        elif tipo == "figure":
            caminho = RAIZ / bloco["path"]
            with Image.open(caminho) as imagem:
                w, h = imagem.size
            escala = min(min(bloco.get("width", largura), largura) / w,
                         bloco.get("max_height", 360) / h)
            p = doc.add_paragraph()
            p.paragraph_format.keep_with_next = bool(bloco.get("caption"))
            p.paragraph_format.space_after = Pt(0)
            p.add_run().add_picture(str(caminho), width=Pt(w * escala), height=Pt(h * escala))
            if bloco.get("caption"):
                doc.add_paragraph(bloco["caption"], "Caption")
        else:
            raise ValueError(f"Tipo de bloco desconhecido: {tipo}")
    doc.save(destino)


def gerar(conteudo, saida):
    saida = Path(saida).resolve()
    saida.mkdir(parents=True, exist_ok=True)
    # Ambos são concluídos antes de substituir qualquer arquivo existente.
    with tempfile.TemporaryDirectory(prefix="relatorio_fib_") as temporaria:
        temporaria = Path(temporaria)
        pdf = temporaria / (NOME + ".pdf")
        docx = temporaria / (NOME + ".docx")
        gerar_pdf(conteudo, pdf)
        gerar_docx(conteudo, docx)
        # Em caso de documento aberto no Word, não substitui o PDF antes de testar o DOCX.
        destino_docx = saida / docx.name
        if destino_docx.exists():
            with destino_docx.open("r+b"):
                pass
        os.replace(docx, destino_docx)
        os.replace(pdf, saida / pdf.name)
    return saida / (NOME + ".pdf"), saida / (NOME + ".docx")


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conteudo", type=Path, default=RAIZ / "relatorio" / "conteudo.json")
    parser.add_argument("--saida", type=Path, default=RAIZ)
    args = parser.parse_args(argv)
    conteudo = json.loads(args.conteudo.read_text(encoding="utf-8"))
    for arquivo in gerar(conteudo, args.saida):
        print(arquivo)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
