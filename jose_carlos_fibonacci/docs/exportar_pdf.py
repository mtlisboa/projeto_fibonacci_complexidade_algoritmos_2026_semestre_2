"""Exporta docs/relatorio.md para docs/relatorio.pdf e docs/relatorio.docx.

Uso (na pasta jose_carlos_fibonacci):  python docs/exportar_pdf.py

O Markdown é a fonte única. A tabela de identificação do topo vira a capa, as figuras
são numeradas e o sumário é gerado com os números de página.
  * PDF : Markdown -> HTML + CSS de impressão -> WeasyPrint
  * DOCX: Markdown -> pandoc (pypandoc_binary) -> ajustes de estilo com python-docx
Dependências: Markdown, weasyprint, pypandoc_binary, python-docx (requirements.txt).
"""
import html
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parent
AZUL = "1B2A4A"      # títulos, cabeçalho de tabela
DESTAQUE = "2F5FB3"  # filetes, links, bordas de destaque


# ----------------------------------------------------------------- Markdown comum
def ler_relatorio(origem: Path):
    """Separa título, metadados da capa e corpo; numera as figuras."""
    texto = origem.read_text(encoding="utf-8")
    titulo = re.search(r"^# (.+)$", texto, re.M).group(1).strip()
    meta = dict(re.findall(r"^\| \*\*(.+?)\*\* \| (.+?) \|$", texto, re.M))
    corpo = texto.split("\n---\n", 1)[1]
    n = 0

    def figura(m):
        nonlocal n
        n += 1
        return f"![Figura {n} — {m.group(1)}]({m.group(2)})"

    corpo = re.sub(r"!\[(.+?)\]\((.+?)\)", figura, corpo)
    return titulo, meta, corpo


def expoentes(texto: str, html_sup: bool) -> str:
    """Troca a notação de texto x^(a+b) / x^1,585 por expoente de verdade.

    PDF usa <sup>; DOCX usa a sintaxe do pandoc ^a^ (espaços escapados)."""
    def sup(conteudo):
        if html_sup:
            return f"<sup>{conteudo}</sup>"
        return "^" + conteudo.replace(" ", "\\ ") + "^"

    return re.sub(r"\^(?:\(([^()]+)\)|([0-9A-Za-z]+(?:,[0-9]+)?))",
                  lambda m: sup(m.group(1) or m.group(2)), texto)


# ----------------------------------------------------------------- PDF
CSS_PDF = f"""
@page {{
  size: A4; margin: 2.4cm 2cm 2.2cm 2.5cm;
  @top-left {{ content: "Análise de Complexidade — Fibonacci"; font: 8pt 'DejaVu Sans'; color: #6b7280; }}
  @top-right {{ content: string(secao); font: 8pt 'DejaVu Sans'; color: #6b7280; }}
  @bottom-left {{ content: "José Carlos da Silva Junior · RGM 49875574 · UNIPÊ"; font: 8pt 'DejaVu Sans'; color: #6b7280; }}
  @bottom-right {{ content: counter(page) " / " counter(pages); font: 8pt 'DejaVu Sans'; color: #6b7280; }}
}}
@page capa {{ margin: 0; @top-left {{ content: none }} @top-right {{ content: none }}
             @bottom-left {{ content: none }} @bottom-right {{ content: none }} }}
@page inicial {{ @top-right {{ content: none }} }}

html {{ font-family: 'Liberation Serif', 'DejaVu Serif', serif; font-size: 11pt; line-height: 1.45; color: #1f2328; }}
body {{ margin: 0; }}
p, li {{ text-align: justify; hyphens: auto; }}
p {{ margin: 0 0 6pt; orphans: 3; widows: 3; }}
strong {{ color: #111827; }}
a {{ color: #{DESTAQUE}; text-decoration: none; }}

h1, h2, h3, figcaption, th, .capa, .sumario {{ font-family: 'DejaVu Sans', 'Liberation Sans', sans-serif; }}
h2 {{ string-set: secao content(); color: #{AZUL}; font-size: 17pt; margin: 0 0 12pt;
      padding-bottom: 5pt; border-bottom: 2pt solid #{DESTAQUE}; break-after: avoid; }}
h2.quebra {{ break-before: page; }}
h3 {{ color: #{AZUL}; font-size: 12.5pt; margin: 16pt 0 6pt; break-after: avoid; }}
h3 + p, h3 + pre {{ break-before: avoid; }}

/* tabelas */
table {{ width: 100%; border-collapse: collapse; margin: 8pt 0 12pt; font-size: 9pt; line-height: 1.3;
         break-inside: auto; }}
thead {{ display: table-header-group; }}
tr {{ break-inside: avoid; }}
th {{ background: #{AZUL}; color: white; font-weight: bold; font-size: 8.5pt; padding: 5pt 6pt; text-align: left; }}
td {{ padding: 4pt 6pt; border-bottom: 0.6pt solid #d8dde6; vertical-align: top; }}
tbody tr:nth-child(even) td {{ background: #f3f5f9; }}
td code {{ font-size: 8pt; }}
th code {{ background: none; color: white; font-size: 8pt; }}

/* código */
code {{ font-family: 'DejaVu Sans Mono', monospace; font-size: 8.8pt; background: #f1f3f6;
        padding: 0.5pt 2.5pt; border-radius: 2pt; }}
pre {{ background: #f6f8fa; border: 0.6pt solid #e1e5eb; border-left: 3pt solid #{DESTAQUE};
       border-radius: 3pt; padding: 7pt 9pt; margin: 6pt 0 10pt; break-inside: avoid; }}
pre code {{ background: none; padding: 0; font-size: 8pt; color: #111827; line-height: 1.38; white-space: pre; }}

/* fórmulas em destaque (blockquote) */
blockquote {{ margin: 8pt 0 10pt; padding: 7pt 12pt; background: #eef3fb; border-left: 3pt solid #{DESTAQUE};
              border-radius: 0 3pt 3pt 0; break-inside: avoid; }}
blockquote p {{ margin: 0; text-align: left; }}

/* figuras */
figure {{ margin: 10pt 0 14pt; text-align: center; break-inside: avoid; }}
figure img {{ max-width: 100%; max-height: 11cm; }}
figcaption {{ font-size: 8.5pt; color: #4b5563; margin-top: 4pt; }}
hr {{ display: none; }}

/* capa */
.capa {{ page: capa; height: 297mm; position: relative; color: white;
         background: linear-gradient(160deg, #{AZUL} 0%, #22396a 62%, #{DESTAQUE} 100%); }}
.capa .topo {{ position: absolute; top: 28mm; left: 25mm; right: 25mm; font-size: 11pt; line-height: 1.5; }}
.capa .topo b {{ font-size: 13pt; letter-spacing: 0.5pt; }}
.capa .meio {{ position: absolute; top: 95mm; left: 25mm; right: 25mm; }}
.capa .tema {{ font-size: 10pt; letter-spacing: 2pt; text-transform: uppercase; color: #c7d5f0; }}
.capa h1 {{ font-size: 28pt; line-height: 1.15; margin: 8pt 0 10pt; color: white; }}
.capa .sub {{ font-size: 13pt; color: #dbe5f7; }}
.capa .filete {{ width: 40mm; height: 3pt; background: #f2a600; margin: 16pt 0; }}
.capa .ident {{ position: absolute; bottom: 42mm; left: 25mm; right: 25mm; font-size: 10pt; }}
.capa .ident table {{ font-size: 10pt; margin: 0; width: auto; }}
.capa .ident td {{ border: none; background: none !important; padding: 2.5pt 12pt 2.5pt 0; color: white; }}
.capa .ident td:first-child {{ color: #aebfe0; }}
.capa .rodape {{ position: absolute; bottom: 18mm; left: 25mm; right: 25mm; font-size: 10pt; color: #c7d5f0; }}
.pendente {{ color: #f2a600; font-style: italic; }}

/* sumário */
.sumario {{ page: inicial; break-after: page; }}
.sumario h2 {{ string-set: none; }}
.sumario ul {{ list-style: none; padding: 0; margin: 0; }}
.sumario li {{ margin: 0; padding: 5pt 0; border-bottom: 0.6pt dotted #c3cad6; font-size: 10.5pt; text-align: left; }}
.sumario li.n3 {{ padding: 3pt 0 3pt 16pt; font-size: 9.5pt; color: #374151; border-bottom: none; }}
.sumario a {{ color: inherit; }}
.sumario a::after {{ content: target-counter(attr(href), page); float: right; color: #{AZUL}; }}
"""


def _capa_html(titulo, meta):
    def v(chave):
        valor = html.escape(meta.get(chave, ""))
        return f'<span class="pendente">{valor}</span>' if "PREENCHER" in valor else valor

    principal, _, sub = titulo.partition(" — ")
    linhas = "".join(f"<tr><td>{c}</td><td>{v(c)}</td></tr>" for c in
                     ("Aluno", "Matrícula (RGM)", "Integrantes do grupo", "Professor(a)", "Turma", "Disciplina", "Data de entrega"))
    return f"""
<section class="capa">
  <div class="topo"><b>{v('Instituição')}</b><br>Curso de {v('Curso')}</div>
  <div class="meio">
    <div class="tema">{v('Tema')}</div>
    <h1>{html.escape(principal)}</h1>
    <div class="sub">{html.escape(sub)} · da recursão clássica ao Fast Doubling</div>
    <div class="filete"></div>
  </div>
  <div class="ident"><table>{linhas}</table></div>
  <div class="rodape">João Pessoa — PB · Semestre {v('Semestre')}</div>
</section>"""


def exportar_pdf(origem: Path = DOCS / "relatorio.md", destino: Path = DOCS / "relatorio.pdf") -> Path:
    import markdown
    from weasyprint import HTML

    titulo, meta, corpo = ler_relatorio(origem)
    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc"])
    corpo_html = md.convert(expoentes(corpo, html_sup=True))

    # <p><img alt="Figura n — ..."></p>  ->  <figure> com legenda
    corpo_html = re.sub(r'<p><img alt="(.+?)" src="(.+?)" ?/?></p>',
                        r'<figure><img src="\2" alt="\1"><figcaption>\1</figcaption></figure>', corpo_html)
    # cada seção principal começa em página nova, exceto a 2 (curta, segue a 1)
    corpo_html = re.sub(r'<h2 id="(?!2-)', '<h2 class="quebra" id="', corpo_html)

    itens = []
    for t in md.toc_tokens:
        itens.append(f'<li><a href="#{t["id"]}">{html.escape(t["name"])}</a></li>')
        for f in t["children"]:
            itens.append(f'<li class="n3"><a href="#{f["id"]}">{html.escape(f["name"])}</a></li>')
    sumario = f'<section class="sumario"><h2>Sumário</h2><ul>{"".join(itens)}</ul></section>'

    documento = (f"<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><title>{html.escape(titulo)}</title>"
                 f"<style>{CSS_PDF}</style></head><body>{_capa_html(titulo, meta)}{sumario}{corpo_html}</body></html>")
    # o sumário não deve forçar página extra: a primeira seção já começa em página nova
    documento = documento.replace('<h2 class="quebra" id="resumo">', '<h2 id="resumo">', 1)
    HTML(string=documento, base_url=str(origem.parent)).write_pdf(destino)
    return destino


# ----------------------------------------------------------------- DOCX
def _docx_referencia(caminho: Path) -> Path:
    """Gera o reference.docx do pandoc com a identidade visual do relatório."""
    import pypandoc
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt, RGBColor

    pypandoc.convert_text("x", "docx", format="md", outputfile=str(caminho))
    doc = Document(str(caminho))
    st = doc.styles
    azul, destaque = RGBColor.from_string(AZUL), RGBColor.from_string(DESTAQUE)

    def fonte(nome, familia, tamanho, cor=None, negrito=None):
        if nome not in [s.name for s in st]:
            return
        s = st[nome]
        s.font.name, s.font.size = familia, Pt(tamanho)
        if cor is not None:
            s.font.color.rgb = cor
        if negrito is not None:
            s.font.bold = negrito
        rpr = s.element.get_or_add_rPr()
        rfonts = rpr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts")
        if rfonts is not None:
            for atr in ("ascii", "hAnsi", "cs", "eastAsia"):
                rfonts.set(f"{{http://schemas.openxmlformats.org/wordprocessingml/2006/main}}{atr}", familia)

    for nome in ("Normal", "Body Text", "First Paragraph", "Compact"):
        fonte(nome, "Cambria", 11)
    for nome in ("Body Text", "First Paragraph"):
        if nome in [s.name for s in st]:
            pf = st[nome].paragraph_format
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.space_after, pf.line_spacing = Pt(6), 1.15
    fonte("Title", "Calibri", 26, azul, True)
    fonte("Heading 1", "Calibri", 18, azul, True)
    fonte("Heading 2", "Calibri", 13.5, azul, True)
    fonte("Heading 3", "Calibri", 12, destaque, True)
    fonte("Source Code", "Consolas", 8)
    fonte("Verbatim Char", "Consolas", 9)
    fonte("Image Caption", "Calibri", 9, RGBColor(0x4B, 0x55, 0x63), False)
    fonte("Block Text", "Cambria", 11, azul)
    for nome in ("Heading 1", "Heading 2", "Heading 3"):
        st[nome].paragraph_format.keep_with_next = True
        st[nome].paragraph_format.space_before = Pt(14 if nome != "Heading 3" else 10)
    for sec in doc.sections:
        sec.top_margin, sec.bottom_margin = Cm(2.4), Cm(2.2)
        sec.left_margin, sec.right_margin = Cm(2.5), Cm(2)
    doc.save(str(caminho))
    return caminho


def _sombrear(elemento, cor):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    elemento.append(shd)


def _campo(paragrafo, instrucao):
    """Insere um campo do Word (PAGE, NUMPAGES, TOC) num parágrafo."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    for tipo, texto in (("begin", None), (None, instrucao), ("separate", None), (None, "…"), ("end", None)):
        run = paragrafo.add_run()
        if tipo:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), tipo)
            run._r.append(fc)
        elif texto == instrucao:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = f" {instrucao} "
            run._r.append(it)
        else:
            run.text = texto


def exportar_docx(origem: Path = DOCS / "relatorio.md", destino: Path = DOCS / "relatorio.docx") -> Path:
    import pypandoc
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    titulo, meta, corpo = ler_relatorio(origem)
    referencia = _docx_referencia(destino.with_name("_referencia.docx"))
    # "## x" vira Heading 1 no Word (o título fica na capa)
    corpo_docx = re.sub(r"^(#{2,3}) ", lambda m: "#" * (len(m.group(1)) - 1) + " ", corpo, flags=re.M)
    corpo_docx = expoentes(corpo_docx, html_sup=False)
    pypandoc.convert_text(corpo_docx, "docx", format="markdown", outputfile=str(destino),
                          extra_args=[f"--resource-path={origem.parent}", f"--reference-doc={referencia}"])
    referencia.unlink()

    doc = Document(str(destino))
    azul = RGBColor.from_string(AZUL)
    corpo_xml = doc.element.body

    # tabelas: largura total, cabeçalho azul, linhas zebradas, fonte menor
    for tabela in doc.tables:
        tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
        tblpr = tabela._tbl.tblPr
        for antigo in tblpr.findall(qn("w:tblW")):
            tblpr.remove(antigo)
        largura = OxmlElement("w:tblW")
        largura.set(qn("w:w"), "5000")
        largura.set(qn("w:type"), "pct")
        tblpr.append(largura)
        bordas = OxmlElement("w:tblBorders")
        for lado in ("top", "bottom", "insideH"):
            b = OxmlElement(f"w:{lado}")
            b.set(qn("w:val"), "single")
            b.set(qn("w:sz"), "4")
            b.set(qn("w:color"), "D8DDE6")
            bordas.append(b)
        tblpr.append(bordas)
        for i, linha in enumerate(tabela.rows):
            for celula in linha.cells:
                if i == 0:
                    _sombrear(celula._tc.get_or_add_tcPr(), AZUL)
                elif i % 2 == 0:
                    _sombrear(celula._tc.get_or_add_tcPr(), "F3F5F9")
                for p in celula.paragraphs:
                    p.paragraph_format.space_after = Pt(1)
                    p.paragraph_format.space_before = Pt(1)
                    for r in p.runs:
                        r.font.size = Pt(9)
                        if i == 0:
                            r.font.bold = True
                            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # blocos de código e fórmulas em destaque: fundo claro
    for p in doc.paragraphs:
        nome = p.style.name
        if nome == "Source Code":
            _sombrear(p._p.get_or_add_pPr(), "F6F8FA")
        elif nome == "Block Text":
            _sombrear(p._p.get_or_add_pPr(), "EEF3FB")
        elif nome in ("Captioned Figure", "Figure"):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            for d in r._r.findall(".//" + qn("wp:extent")):  # imagens em 16 cm de largura
                cx, cy = int(d.get("cx")), int(d.get("cy"))
                novo_cx = int(Cm(16))
                d.set("cx", str(novo_cx))
                d.set("cy", str(int(cy * novo_cx / cx)))
                for ext in r._r.findall(".//" + qn("a:ext")):
                    ext.set("cx", str(novo_cx))
                    ext.set("cy", str(int(cy * novo_cx / cx)))

    # seções principais em página nova (exceto a 2, curta)
    for p in doc.paragraphs:
        if p.style.name == "Heading 1" and not p.text.startswith(("2.", "Resumo")):
            p.paragraph_format.page_break_before = True

    # capa + sumário (campo TOC atualizado pelo Word ao abrir)
    primeiro = doc.paragraphs[0]

    def antes(texto="", tamanho=11, cor=None, negrito=False, alinhar=WD_ALIGN_PARAGRAPH.CENTER, espaco=0):
        p = primeiro.insert_paragraph_before()
        p.alignment = alinhar
        p.paragraph_format.space_after = Pt(espaco)
        if texto:
            r = p.add_run(texto)
            r.font.size, r.font.bold = Pt(tamanho), negrito
            r.font.name = "Calibri"
            if cor:
                r.font.color.rgb = cor
            if "PREENCHER" in texto:
                r.font.color.rgb = RGBColor(0xC2, 0x7C, 0x00)
                r.font.italic = True
        return p

    principal, _, sub = titulo.partition(" — ")
    antes(meta.get("Instituição", "").upper(), 13, azul, True, espaco=2)
    antes(f"Curso de {meta.get('Curso', '')}", 11, espaco=110)
    antes(meta.get("Tema", ""), 10, RGBColor.from_string(DESTAQUE), True, espaco=6)
    antes(principal, 24, azul, True, espaco=6)
    antes(f"{sub} · da recursão clássica ao Fast Doubling", 13, RGBColor(0x4B, 0x55, 0x63), espaco=120)
    for chave in ("Aluno", "Matrícula (RGM)", "Integrantes do grupo", "Professor(a)", "Turma", "Disciplina", "Data de entrega"):
        antes(f"{chave}: {meta.get(chave, '')}", 11, espaco=2)
    p = antes(espaco=0)
    p.paragraph_format.space_before = Pt(90)
    p.add_run(f"João Pessoa — PB\nSemestre {meta.get('Semestre', '')}").font.size = Pt(11)
    p.add_run().add_break(WD_BREAK.PAGE)
    antes("Sumário", 18, azul, True, WD_ALIGN_PARAGRAPH.LEFT, espaco=10)
    _campo(antes(alinhar=WD_ALIGN_PARAGRAPH.LEFT), 'TOC \\o "1-2" \\h \\z \\u')
    antes(alinhar=WD_ALIGN_PARAGRAPH.LEFT).add_run().add_break(WD_BREAK.PAGE)

    # pede ao Word para atualizar o sumário ao abrir
    ajustes = doc.settings.element
    atualizar = OxmlElement("w:updateFields")
    atualizar.set(qn("w:val"), "true")
    ajustes.append(atualizar)

    # cabeçalho e rodapé (sem eles na capa)
    secao = doc.sections[0]
    secao.different_first_page_header_footer = True
    cab = secao.header.paragraphs[0]
    cab.text = f"Análise de Complexidade — Fibonacci  ·  {meta.get('Aluno', '')}"
    cab.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in cab.runs:
        r.font.size, r.font.color.rgb = Pt(8), RGBColor(0x6B, 0x72, 0x80)
    rod = secao.footer.paragraphs[0]
    rod.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _campo(rod, "PAGE")
    rod.add_run(" / ")
    _campo(rod, "NUMPAGES")
    for r in rod.runs:
        r.font.size = Pt(8)
    doc.core_properties.title = titulo
    doc.core_properties.author = meta.get("Aluno", "")
    doc.save(str(destino))
    return destino


if __name__ == "__main__":
    print(exportar_pdf())
    print(exportar_docx())
