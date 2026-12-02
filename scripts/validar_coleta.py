"""Roda os testes e audita uma coleta antes de montar o relatório.

Grava, na pasta da coleta:
  testes_relatorio_atualizado.txt      saída completa dos testes
  validacao_relatorio_atualizado.json  resumo usado por preparar_conteudo_relatorio.py

Uso (na raiz):  python scripts/validar_coleta.py --coleta resultados/AAAA-MM-DD_HH-MM-SS
Sem --coleta, usa a pasta mais recente de resultados/.
"""
import argparse
import csv
import hashlib
import json
import statistics
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from src.libs.testes import executar_testes, imprimir  # noqa: E402
from src.versoes import v0, v1, v2, v3, v4, v5, v6  # noqa: E402

VERSOES = {"v0": v0, "v1": v1, "v2": v2, "v3": v3, "v4": v4, "v5": v5, "v6": v6}
FUSO = timezone(timedelta(hours=-3))


def ler_csv(pasta, nome):
    with (pasta / nome).open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo, delimiter=";"))


def valor(texto):
    return float(str(texto).replace(",", "."))


def coleta_mais_recente():
    pastas = sorted(p for p in (RAIZ / "resultados").iterdir() if (p / "metadados.json").is_file())
    if not pastas:
        raise SystemExit("Nenhuma coleta em resultados/. Rode antes: python -m src.libs.experimento --completo")
    return pastas[-1]


def auditar(pasta):
    problemas = []
    tempos = ler_csv(pasta, "tempos.csv")
    medicoes = ler_csv(pasta, "medicoes.csv")
    contadores = ler_csv(pasta, "contador.csv")
    amostras = {}
    for linha in medicoes:
        amostras.setdefault((linha["versao"], int(linha["n"])), []).append(valor(linha["tempo_s"]))
    for linha in tempos:
        chave = (linha["versao"], int(linha["n"]))
        mediana = statistics.median(amostras.get(chave, [float("nan")]))
        if abs(mediana - valor(linha["tempo_s"])) > 1e-12 * max(1.0, mediana):
            problemas.append(f"mediana diferente em {chave}")
        if int(linha["f_n"]) != VERSOES[chave[0]].f(chave[1]):
            problemas.append(f"f(n) diferente do código atual em {chave}")
    for linha in contadores:
        if linha["bate"] != "sim" or linha["saida_correta"] != "sim":
            problemas.append(f"contador ou saída errados em {linha['versao']} n={linha['n']}")
    return problemas, len(tempos), len(medicoes), len(contadores)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--coleta", type=Path, default=None)
    args = parser.parse_args()
    pasta = (args.coleta or coleta_mais_recente()).resolve()
    print(f"Coleta: {pasta}")

    resultado = executar_testes(progresso=imprimir)
    (pasta / "testes_relatorio_atualizado.txt").write_text(resultado.saida, encoding="utf-8")
    resumo = {e.titulo: e.resumo for e in resultado.etapas}
    equivalencia = resumo.get("Equivalência e contadores", {})
    suite = resumo.get("Suíte automatizada", {})

    problemas, medianas, n_amostras, n_contadores = auditar(pasta)
    codigo = resultado.codigo_saida if not problemas else 1
    fontes = sorted((RAIZ / "src" / "versoes").glob("v*.py")) + [RAIZ / "src" / "libs" / "experimento.py"]
    dados = {
        "coleta": pasta.relative_to(RAIZ).as_posix(),
        "data_validacao": datetime.now(FUSO).isoformat(),
        "codigo_saida": codigo,
        "problemas": problemas,
        "testes_unittest": suite.get("testes", 0),
        "verificacoes_equivalencia": equivalencia.get("verificacoes", 0),
        "falhas": equivalencia.get("falhas", 0) + suite.get("falhas", 0) + suite.get("erros", 0),
        "totais": {"medianas": medianas, "amostras": n_amostras, "casos_contador": n_contadores},
        "hashes_sha256": {p.relative_to(RAIZ).as_posix(): hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                          for p in fontes},
    }
    (pasta / "validacao_relatorio_atualizado.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: dados[k] for k in ("codigo_saida", "testes_unittest",
                                            "verificacoes_equivalencia", "totais", "problemas")},
                     ensure_ascii=False, indent=2))
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
