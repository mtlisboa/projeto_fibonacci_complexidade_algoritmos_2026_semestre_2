"""Confere conteúdo, integridade e limites visuais dos documentos gerados."""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import pymupdf
from pypdf import PdfReader

RAIZ = Path(__file__).resolve().parents[1]
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def compacto(texto):
    return re.sub(r"\s+", "", texto)


def validar(pasta, origem):
    conteudo = json.loads(origem.read_text(encoding="utf-8"))
    nome = "Relatorio-Complexidade-Fibonacci"
    pdf, docx = pasta / (nome + ".pdf"), pasta / (nome + ".docx")
    leitor = PdfReader(pdf)
    # cabeçalho e rodapé de cada página saem antes de juntar, para um parágrafo
    # que atravessa a quebra de página continuar contínuo no texto extraído
    margens = re.compile(r"Fibonacci · análise e refatoração de algoritmos clássicos\s*"
                         r"|Complexidade de Algoritmos · 2026\.2\s*\d+\s*")
    texto_pdf = compacto("\n".join(margens.sub("", p.extract_text(), count=2) for p in leitor.pages))
    with zipfile.ZipFile(docx) as pacote:
        assert pacote.testzip() is None, "DOCX corrompido"
        corpo = ET.fromstring(pacote.read("word/document.xml"))
        texto_docx = compacto("\n".join(t.text or "" for t in corpo.findall(".//w:t", NS)))
        tabelas = len(corpo.findall(".//w:tbl", NS))
        imagens = sum(n.startswith("word/media/") for n in pacote.namelist())
    esperados = []
    for bloco in conteudo["blocks"]:
        if bloco["type"] in ("h1", "h2", "p", "note", "code"):
            esperados.append(bloco["text"])
        if bloco["type"] == "table":
            esperados.extend(bloco["headers"])
            esperados.extend(c for linha in bloco["rows"] for c in linha)
        if bloco.get("caption"):
            esperados.append(bloco["caption"])
    for chave in ("titulo", "subtitulo", "integrantes", "coleta", "data_atualizacao", "resumo", "validacao"):
        if chave in conteudo["metadata"]:
            esperados.append(conteudo["metadata"][chave])
    falhas = []
    for esperado in esperados:
        for tipo, texto in (("PDF", texto_pdf), ("DOCX", texto_docx)):
            if compacto(esperado) not in texto:
                falhas.append({"formato": tipo, "trecho": esperado[:140]})
    tabela_esperada = sum(b["type"] == "table" for b in conteudo["blocks"])
    imagem_esperada = sum(b["type"] == "figure" for b in conteudo["blocks"])
    assert tabelas == tabela_esperada, (tabelas, tabela_esperada)
    assert imagens == imagem_esperada, (imagens, imagem_esperada)
    with pymupdf.open(pdf) as visual:
        for i, pagina in enumerate(visual, 1):
            for palavra in pagina.get_text("words"):
                x0, y0, x1, y1 = palavra[:4]
                if x0 < 45 or x1 > pagina.rect.width - 45 or y0 < 18 or y1 > pagina.rect.height - 18:
                    falhas.append({"pagina": i, "fora_da_margem": palavra[4]})
    resultado = {"paginas_pdf": len(leitor.pages), "tabelas_editaveis_docx": tabelas,
                 "imagens_docx": imagens, "trechos_verificados": len(esperados), "problemas": falhas,
                 "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (pdf, docx, origem)}}
    (RAIZ / "relatorio/validacao_documentos.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return not falhas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pasta", type=Path, default=RAIZ)
    parser.add_argument("--conteudo", type=Path, default=RAIZ / "relatorio/conteudo.json")
    args = parser.parse_args()
    return 0 if validar(args.pasta, args.conteudo) else 1


if __name__ == "__main__":
    raise SystemExit(main())
