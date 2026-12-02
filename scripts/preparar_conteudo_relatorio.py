"""Monta o conteúdo do relatório a partir do código e de uma coleta auditada.

Uso (na raiz):
  python scripts/preparar_conteudo_relatorio.py --coleta resultados/AAAA-MM-DD_HH-MM-SS
Sem --coleta, usa a pasta mais recente de resultados/ que já tenha sido
validada por scripts/validar_coleta.py.
"""
import argparse
import csv
import inspect
import json
import sys
import textwrap
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src.versoes import v0, v1, v2, v3, v4, v5, v6  # noqa: E402

VERSOES = [v0, v1, v2, v3, v4, v5, v6]
INTEGRANTES = ["Genilson Pereira", "José Carlos", "Matheus Lira", "Matheus Henrique"]


def ler_csv(pasta, nome):
    with (pasta / nome).open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo, delimiter=";"))


def valor(texto):
    return float(str(texto).replace(",", "."))


def numero(n, casas=0):
    return f"{n:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def cientifico(n):
    return f"{n:.6e}".replace(".", ",") if n > 10**12 else numero(n)


def codigo(funcao):
    return inspect.getsource(funcao).strip()


def custo_tabela(versao, n):
    return versao.f_pior(n) if versao is v6 else versao.f(n)


def limiar(anterior, atual, ate=3000):
    """Menor n a partir do qual a versão atual custa estritamente menos (até 'ate')."""
    for n in range(ate):
        if all(custo_tabela(atual, m) < custo_tabela(anterior, m) for m in range(n, ate)):
            return n
    return None


def coleta_padrao():
    pastas = sorted(p for p in (RAIZ / "resultados").iterdir()
                    if (p / "validacao_relatorio_atualizado.json").is_file())
    if not pastas:
        raise SystemExit("Nenhuma coleta validada. Rode antes: python scripts/validar_coleta.py")
    return pastas[-1]


def montar(pasta):
    meta = json.loads((pasta / "metadados.json").read_text(encoding="utf-8"))
    validacao = json.loads((pasta / "validacao_relatorio_atualizado.json").read_text(encoding="utf-8"))
    assert validacao["codigo_saida"] == 0 and not validacao["problemas"], "A coleta não passou na validação."
    tempos = ler_csv(pasta, "tempos.csv")
    medicoes = ler_csv(pasta, "medicoes.csv")
    contadores = ler_csv(pasta, "contador.csv")
    evolucao = ler_csv(pasta, "evolucao.csv")
    theta = ler_csv(pasta, "theta_v0.csv")
    dados = {(r["versao"], int(r["n"])): r for r in tempos}
    ns = sorted({int(r["n"]) for r in tempos})
    coleta = pasta.relative_to(RAIZ).as_posix()
    data = datetime.fromisoformat(meta["inicio_local"]).strftime("%d/%m/%Y às %H:%M:%S")
    atualizado = datetime.fromisoformat(validacao["data_validacao"]).strftime("%d/%m/%Y")
    testes, verificacoes = validacao["testes_unittest"], validacao["verificacoes_equivalencia"]
    completo = meta["modo"] == "completo"
    modo = "completo" if completo else "rápido"
    n_v0 = meta["n_v0"]
    nm = max(n_v0)                     # maior n medido em todas as versões
    n_outras = meta["n_iterativas"]

    def t(versao, n):
        return valor(dados[versao, n]["tempo_s"])

    ganho = t("v0", nm) / t("v6", nm)
    ganhos_consec = [(i, t(f"v{i}", nm) / t(f"v{i+1}", nm)) for i in range(6)]
    maior_i, maior_g = max(ganhos_consec, key=lambda x: x[1])
    regressoes = [(i, n) for i in range(1, 5) for n in ns
                  if (f"v{i}", n) in dados and (f"v{i+1}", n) in dados and t(f"v{i+1}", n) > t(f"v{i}", n)]
    vence_v6 = next((n for n in ns if t("v6", n) < t("v5", n)
                     and all(t("v6", m) < t("v5", m) for m in ns if m >= n)), None)
    b = []

    def add(tipo, texto="", **extra):
        b.append({"type": tipo, "text": texto, **extra})

    def pagina(titulo, tipo="h2"):
        add("pagebreak")
        add(tipo, titulo)

    def p(texto):
        add("p", texto)

    def h(texto):
        add("h2", texto)

    def tabela(headers, rows, widths=None, caption=""):
        add("table", headers=headers, rows=[[str(x) for x in r] for r in rows],
            **({"widths": widths} if widths else {}), caption=caption)

    def code(texto):
        add("code", texto)

    def fig(nome, legenda, max_height=300):
        add("figure", path=f"{coleta}/{nome}", caption=legenda, max_height=max_height)

    add("cover")
    pagina("Roteiro de leitura", "h1")
    p("Este relatório segue as cinco etapas do projeto prático da disciplina. A versão 0 é a tradução do algoritmo clássico do anexo do tema 7. As seis refatorações são apresentadas em sequência, com trechos antes/depois, argumento de correção, contagem e classe assintótica [1].")
    tabela(["Parte", "Conteúdo"], [
        ["1. Análise da v0", "Modelo de primitivas, recorrência, solução exata e prova de Θ com constantes e gráfico."],
        ["2. Refatorações", "Memoização com busca linear; eliminação da busca repetida; acesso direto; tabulação; redução de memória; fast doubling."],
        ["3. Correção", "Equivalência automática, contadores, testes e registro das árvores de execução."],
        ["4. Experimento", "Ambiente, protocolo, tabelas e cinco gráficos da coleta selecionada."],
        ["5. Conclusão", "Ganhos, mudanças de classe e diferenças entre teoria e medição."],
        ["Apêndice e referências", "Inteiros exatos em n=1.000, comandos de reprodução e fontes locais."],
    ], [0.28, 0.72])
    h("Notação e alcance")
    p("F(n) é o valor de Fibonacci; Tᵢ(n) ou fᵢ(n) é a quantidade de primitivas da versão vi. O parâmetro n é um inteiro não negativo. Θ descreve o crescimento no modelo de custo unitário adotado pela disciplina, e não a complexidade em bits dos inteiros Python.")
    p(f"Os resultados de tempo pertencem exclusivamente à coleta {coleta}, iniciada em {data}, no modo {modo}. Ela contém {len(tempos)} medianas e {len(medicoes)} amostras. Os testes foram reexecutados sobre o código desta versão: {numero(testes)} testes e {numero(verificacoes)} verificações, sem falhas [2–4].")
    add("note", f"Na v0, a coleta vai até n={nm}; as demais versões vão até n={max(n_outras)}. Não há extrapolação de tempos para entradas que não foram medidas.")

    pagina("1. Etapa 1 — análise da versão 0", "h1")
    p("O problema é definido por F(0)=0, F(1)=1 e F(n)=F(n−1)+F(n−2). A função abaixo preserva o algoritmo de partida do enunciado [1, p. 11].")
    code(codigo(v0.fib))
    h("1.1 Contagem linha por linha")
    p("Atribuição, operação aritmética, comparação, incremento e acesso a vetor custam 1. Uma chamada custa 1 mais as contas dos argumentos e o custo da função chamada; return custa 1 mais a expressão. O último teste de um laço também é contado. A instrumentação não integra f(n) [1, seção 4].")
    tabela(["Elemento", "Custo", "Ocorrência"], [
        ["if n <= 1", "1", "Toda chamada"], ["return n", "1", "n=0 ou n=1"],
        ["n−1 e n−2", "2", "n≥2"], ["Duas chamadas recursivas", "2 + T₀(n−1) + T₀(n−2)", "n≥2"],
        ["Soma", "1", "n≥2"], ["return da expressão", "1", "n≥2"],
    ], [0.4, 0.42, 0.18])
    p("T₀(0)=T₀(1)=2; T₀(n)=T₀(n−1)+T₀(n−2)+7, para n≥2. Para cada n existe uma execução determinística: melhor e pior caso coincidem quando o tamanho é o próprio n.")
    tabela(["n", "T₀(n−1)", "T₀(n−2)", "Local", "T₀(n)"],
           [[n, "—" if n < 2 else v0.f(n-1), "—" if n < 2 else v0.f(n-2), 2 if n < 2 else 7, v0.f(n)] for n in range(9)])

    pagina("1.2 Solução exata e prova de Θ")
    p("Defina S(n)=T₀(n)+7. Então S(n)=S(n−1)+S(n−2), com S(0)=S(1)=9. Logo S(n)=9F(n+1), e T₀(n)=9F(n+1)−7.")
    p("Escolhemos g(n)=φⁿ, φ=(1+√5)/2, c₁=3, c₂=9 e n₀=2. No limite superior, F(n+1)≤φⁿ vale em n=0 e n=1 e é preservada por indução, pois φ²=φ+1. Assim T₀(n)≤9φⁿ−7≤9φⁿ.")
    p("No limite inferior, T₀(2)=11≥3φ² e T₀(3)=20≥3φ³. Supondo os dois termos anteriores limitados inferiormente, T₀(n)≥3φⁿ⁻¹+3φⁿ⁻²+7≥3φⁿ. Portanto 3φⁿ≤T₀(n)≤9φⁿ para todo n≥2: T₀(n)∈Θ(φⁿ), O(φⁿ) e Ω(φⁿ).")
    tabela(["n", "3φⁿ", "T₀(n)", "9φⁿ"],
           [[r["n"], numero(valor(r["c1_g"]), 2), numero(int(valor(r["f_n"]))), numero(valor(r["c2_g"]), 2)]
            for r in theta if int(r["n"]) in (2, 3, 5, 10, 20, 30, 40)])
    fig("grafico_theta_v0.png", "Figura 1 — Limites de Θ da v0. Eixo vertical logarítmico. Fonte: theta_v0.csv. A prova é a indução; a tabela e a figura ilustram as desigualdades.", 240)

    pagina("2. Etapa 2 — seis refatorações cumulativas", "h1")
    p("A sequência v0→v1→v2→v3→v4→v5→v6 mantém a saída F(n). A v1 introduz programação dinâmica por memoização; v2–v5 refinam essa estratégia, cada uma mudando uma única coisa; v6 passa ao fast doubling. Não se exige mudança de classe a cada passo: uma redução de constantes também conta [1, p. 2].")
    tabela(["Transição", "Alteração", "Classificação adotada"], [
        ["v0→v1", "Memorizar subproblemas em lista", "1ª troca de estratégia"],
        ["v1→v2", "Não repetir a busca: reutilizar a posição encontrada", "Melhoria interna (trabalho repetido)"],
        ["v2→v3", "Trocar a busca sequencial pelo acesso direto memoria[k]", "Melhoria interna (busca desnecessária)"],
        ["v3→v4", "Preencher o mesmo vetor com um laço, sem recursão", "Melhoria interna (mesma ordem de cálculo)"],
        ["v4→v5", "Guardar apenas os dois termos necessários", "Melhoria interna (variáveis locais)"],
        ["v5→v6", "Usar identidades de duplicação", "2ª troca de estratégia"],
    ], [0.14, 0.48, 0.38])
    p("Justificativa das duas trocas de estratégia. v0→v1: na árvore de fib(5), fib(2) é calculado 3 vezes; em geral, dentro de fib(n), fib(k) é chamado F(n−k+1) vezes (k≥1), e o total de chamadas é 2F(n+1)−1 — 15 em n=5 e 177 em n=10. Nenhuma melhoria local (limite de laço, teste a menos) elimina essas repetições, porque elas vêm da própria recursão; é preciso guardar os resultados já calculados. v5→v6: a partir da v5, cada passo avança o índice em uma unidade, e qualquer variação do cálculo sequencial precisa de n−1 somas. Para ficar abaixo de Θ(n), é preciso saltar índices, o que exige as identidades de duplicação. As outras quatro transições são melhorias do próprio algoritmo: trabalho repetido (v2), busca desnecessária (v3), recursão desnecessária (v4) e variáveis locais (v5).")
    p("A passagem da memoização para a tabulação foi dividida em dois passos para que cada um mude uma única coisa. Na v3, as chaves da memória são sempre 0, 1, …, n; a posição de F(k) é o próprio k, e a busca sequencial torna-se desnecessária. A recursão, a ordem de cálculo e os subproblemas continuam os da v2. Na v4, sai apenas a pilha de chamadas: a v3 já preenche o vetor de baixo para cima, gravando as posições 1, 0, 2, 3, …, n−1 na volta da recursão, e a v4 grava 1, 2, …, n na mesma ordem crescente, com um laço. Mesmos subproblemas, mesma recorrência, mesma memória e mesma ordem — por isso a classificamos como melhoria do próprio algoritmo, e não como nova estratégia. A ordem de escrita é conferida automaticamente pelo teste test_v4_preenche_o_vetor_na_mesma_ordem_da_v3.")
    tabela(["Versão", "f(n)", "Classe Θ", "f(1.000)"],
           [[r["versao"], r["f_n"], r["classe_theta"], cientifico(int(r["f_1000"]))] for r in evolucao], [0.12, 0.49, 0.15, 0.24])
    p("Na v6, f(1.000) exata é 204. A tabela de evolução usa 208, o envelope para entradas com dez bits. Os grandes valores da v0 estão arredondados nesta tabela; o apêndice mostra os inteiros exatos.")

    pagina("2.1 v1 — memoização com busca linear")
    p("Antes, a v0 recalcula os mesmos termos em muitas subárvores. Depois, a v1 mantém uma lista de pares (índice, resultado), nova a cada chamada pública. Uma busca sequencial decide se o termo existe; quando existe, outra busca recupera sua posição. Essa implementação simples permite refinar o gerenciamento da memória nas próximas versões.")
    h("Antes · v0")
    code("return fib(n - 1) + fib(n - 2)")
    h("Depois · v1: preparação e busca")
    code(codigo(v1.fib) + "\n\n" + codigo(v1._buscar_indice))
    h("Depois · v1: cálculo com memória")
    code(codigo(v1._fib_memoria))
    p("Correção: os casos base são preservados. Por indução, cada chamada devolve F(k), e o par armazenado associa k exatamente a F(k). Reutilizar esse valor não muda a soma. Para n≥2 são guardados n pares, na ordem 1, 0, 2, …, n−1; o resultado raiz não precisa ser armazenado.")

    pagina("2.1.1 Modelo da memória e custo da v1")
    p("A busca percorre a lista de verdade: não se atribui custo linear a uma operação de dicionário. len custa 1; acesso memoria[i][k] custa 1 pela regra de acesso a matriz; criar um par custa duas escritas; append custa 1 amortizado. A subtração do índice também conta. Portanto memoria.append((n−k, resultado)) custa 4. O custo amortizado de append inclui o efeito agregado das realocações e é aplicado igualmente em v1/v2.")
    tabela(["Busca sequencial", "Contagem"], [
        ["Preparação: tamanho=len(memoria); i=0", "3"],
        ["Cada registro que não corresponde", "4: teste, acesso, comparação, incremento"],
        ["Encontrado na posição p, começando em zero", "Bsucesso(p)=4p+7"],
        ["Não encontrado em m registros", "Bfalha(m)=4m+5"],
    ], [0.52, 0.48])
    p("Cada chamada pública não trivial tem 4 primitivas de preparação: teste inicial, atribuição da lista vazia, chamada do auxiliar e return. No auxiliar, o caso base custa 2. Para cada termo ausente, a busca e o teste custam 3+B, a chamada/atribuição custam 3 mais a recursão e o armazenamento custa 4: total 10+B mais a recursão. Um termo encontrado custa (3+B)+(4+B)=7+2B.")
    p("Na descida recursiva, a primeira busca de cada chamada falha com lista vazia (B=5). Em n=2, o segundo termo também falta, mas a lista já tem um par (B=9). Em n=3, a busca do segundo termo encontra o índice 1 na posição 0 (B=7). Para n≥4, o índice n−2 está na posição n−2, e B=4n−1.")
    p("Incluindo a preparação pública: f₁(0)=f₁(1)=2; f₁(2)=45; f₁(3)=84. Para n≥4: f₁(n)−f₁(n−1)=8n+23. Somando a progressão desde n=3, f₁(n)=4n²+27n−33, para n≥3. Portanto f₁∈Θ(n²), O(n²) e Ω(n²). A lista e a pilha recursiva ocupam Θ(n) no modelo unitário.")
    tabela(["Em n=1.000", "Primitivas"], [["v0", cientifico(v0.f(1000))], ["v1", numero(v1.f(1000))], ["Redução", cientifico(v0.f(1000)-v1.f(1000))]])
    p(f"A v1 reduz f(n) em relação à v0 para todo n≥{limiar(v0, v1)}. Esse limiar não significa menor custo em todas as entradas pequenas; os casos n=0 e n=1 empatam e algumas entradas iniciais têm custo maior.")

    pagina("2.2 v2 — eliminar a segunda busca")
    p("A v2 mantém a mesma lista, a mesma ordem de armazenamento e o mesmo esquema recursivo da v1. A alteração é guardar o índice retornado pela primeira busca e reutilizá-lo no acesso. O ajuste abaixo é aplicado tanto a n−1 quanto a n−2.")
    h("Antes · v1")
    code("if _buscar_indice(n - 1, memoria) >= 0:\n    anterior = memoria[_buscar_indice(n - 1, memoria)][1]\nelse:\n    anterior = _fib_memoria(n - 1, memoria)\n    memoria.append((n - 1, anterior))")
    h("Depois · v2")
    code("indice = _buscar_indice(n - 1, memoria)\nif indice >= 0:\n    anterior = memoria[indice][1]\nelse:\n    anterior = _fib_memoria(n - 1, memoria)\n    memoria.append((n - 1, anterior))")
    p("Correção: a posição identifica o mesmo par retornado pela segunda busca da v1, e a memória não é modificada entre a consulta e a leitura. Os ramos de cálculo e armazenamento permanecem iguais. Para n≥2, ambas fazem n+1 chamadas ao auxiliar; a v1 executa 3n−4 buscas e a v2, 2n−2. A economia é de n−2 buscas, e não de chamadas recursivas.")
    p("Classificação: melhoria do próprio algoritmo. A v2 não muda a estratégia, a estrutura da memória nem a forma de procurar: continua a mesma busca sequencial na mesma lista. Ela apenas deixa de repetir uma busca cujo resultado já era conhecido, o mesmo tipo de ajuste que remover um teste desnecessário.")
    p("Na v2, cada termo ausente custa 11+B mais a recursão; cada termo encontrado, 6+B. A mesma análise das posições fornece f₂(0)=f₂(1)=2; f₂(2)=47; f₂(3)=79; f₂(n)−f₂(n−1)=4n+24 para n≥4. Logo f₂(n)=2n²+26n−17 para n≥3. Tempo Θ(n²), espaço auxiliar Θ(n).")
    p("A diferença é f₁(n)−f₂(n)=2n²+n−16, positiva para n≥3. Em n=2 não há busca redundante para eliminar, e as atribuições de indice acrescentam duas primitivas: 47 contra 45. Assim, a melhoria não é estrita em toda entrada pequena.")
    tabela(["Em n=1.000", "Primitivas"], [["v1", numero(v1.f(1000))], ["v2", numero(v2.f(1000))], ["Redução", numero(v1.f(1000)-v2.f(1000))]])

    pagina("2.3 v3 — acesso direto à memória")
    p("Na v2, a memória guarda pares (k, F(k)) e precisa ser percorrida para achar um índice. Mas as chaves são sempre 0, 1, …, n: a posição de F(k) pode ser o próprio k. A v3 troca a lista de pares por um vetor de n+1 posições, em que memoria[k] guarda F(k) e −1 marca “ainda não calculado”. A busca sequencial deixa de ser necessária; a recursão, a ordem de cálculo e os subproblemas continuam os da v2.")
    h("Antes · v2: procurar a posição do termo")
    code("indice = _buscar_indice(n - 1, memoria)\nif indice >= 0:\n    anterior = memoria[indice][1]\nelse:\n    anterior = _fib_memoria(n - 1, memoria)\n    memoria.append((n - 1, anterior))")
    h("Depois · v3")
    code(codigo(v3.fib) + "\n\n" + codigo(v3._fib_memoria))
    p("Correção: memoria[k] só deixa de ser −1 quando recebe F(k), calculado pela mesma recorrência; como F(k)≥0, o marcador −1 nunca se confunde com um valor válido. Ler memoria[k] devolve exatamente o valor que a v2 encontraria no par (k, F(k)).")
    p("Classificação: melhoria do próprio algoritmo, e não troca de estratégia. O enunciado cita a busca binária como troca de estratégia porque ela é um novo método para localizar uma chave. A v3 não troca um método de busca por outro: ela elimina a busca, porque a chave procurada já é a posição onde o valor está guardado. A memoização recursiva, os subproblemas, a recorrência e a ordem de cálculo continuam os da v2; muda só o modo de guardar e ler o valor, o que torna o teste de busca desnecessário.")
    p("Contagem: a preparação custa n+6 (teste inicial; criação de [−1]*(n+1), n+3, como na criação do vetor da v4; chamada e return, 2). No auxiliar, o caso base custa 2. Cada chamada com n≥3 custa 18 mais a recursão: teste inicial 1; consulta de n−1 (subtração, acesso, comparação) 3; termo ausente, chamada/atribuição 3 e gravação 3; consulta de n−2, 3; termo presente, leitura 3; soma e return 2. Em n=2 os dois termos faltam: T(2)=25. Logo o auxiliar custa 18n−11, e f₃(n)=19n−5 para n≥2 (2 para n≤1). Tempo Θ(n), espaço Θ(n).")
    p(f"A diferença é f₂(n)−f₃(n)=2n²+7n−12 para n≥3 (em n=2, 47 contra 33). É a eliminação da busca sequencial que faz a classe cair de Θ(n²) para Θ(n). Em n=1.000, a contagem cai de {numero(v2.f(1000))} para {numero(v3.f(1000))}: {numero(v2.f(1000)-v3.f(1000))} primitivas a menos.")

    pagina("2.4 v4 — tabulação: o mesmo vetor, sem recursão")
    p("A v3 já calcula de baixo para cima: a recursão só desce até n=2 e, na volta, grava as posições na ordem crescente. A v4 faz as mesmas gravações, na mesma ordem, com um laço — sai apenas a pilha de chamadas.")
    tabela(["Versão", "Ordem em que o vetor é gravado (n=10)"], [
        ["v3 (recursiva)", "1, 0, 2, 3, 4, 5, 6, 7, 8, 9 — F(10) é devolvido sem ser gravado"],
        ["v4 (laço)", "1, 2, 3, 4, 5, 6, 7, 8, 9, 10 — a posição 0 já nasce com 0"],
    ], [0.24, 0.76])
    h("Antes · v3: cálculo recursivo sobre o vetor")
    code(codigo(v3._fib_memoria))
    h("Depois · v4")
    code(codigo(v4.fib))
    p("Correção pelo invariante: antes da iteração i, f[k]=F(k) para todo 0≤k<i. A atribuição calcula F(i) pela recorrência e preserva o invariante. Ao terminar, f[n]=F(n). Os casos n≤1 continuam tratados antes do vetor.")
    p("Para n≥2: teste inicial 1; criação de [0]*(n+1), n+3; f[1]=1, 2; i=2, 1; testes do while, n; soma/acessos/atribuição, 7(n−1); incrementos, n−1; retorno, 2. Total f₄(n)=10n+1; para n≤1, custo 2. Tempo Θ(n), espaço Θ(n).")
    p(f"A diferença é f₃(n)−f₄(n)=9n−6, positiva para n≥2: a recursão custava uma chamada, um teste de caso base e as consultas a cada termo. Em n=1.000, a contagem cai de {numero(v3.f(1000))} para {numero(v4.f(1000))}: {numero(v3.f(1000)-v4.f(1000))} primitivas a menos.")

    pagina("2.5 v5 — guardar somente dois termos")
    p("Para obter F(i), só são necessários F(i−2) e F(i−1). A v5 substitui o vetor inteiro por duas variáveis e um temporário, mantendo o cálculo sequencial da v4.")
    h("Antes · v4: estado no vetor")
    code("f = [0] * (n + 1)\nf[1] = 1\ni = 2\nwhile i <= n:\n    f[i] = f[i - 1] + f[i - 2]\n    i += 1\nreturn f[n]")
    h("Depois · v5")
    code(codigo(v5.fib))
    p("Invariante: antes da iteração i, a=F(i−2) e b=F(i−1). A soma c=a+b obtém F(i), e as atribuições avançam o par. O retorno b é F(n).")
    p("Classificação: melhoria do próprio algoritmo, do tipo variáveis locais, exemplo citado no enunciado. A v5 faz exatamente as mesmas somas da v4, na mesma ordem; só deixa de guardar os termos que não serão mais lidos.")
    p(f"O teste inicial custa 1; as três atribuições iniciais, 3; os testes do while, n; o corpo, 5(n−1); o retorno, 1. Total f₅(n)=6n para n≥2 e 2 para n≤1. A diferença para v4 é 4n+1, positiva para n≥2. Em n=1.000, há {numero(v4.f(1000)-v5.f(1000))} primitivas a menos: {numero(v4.f(1000))}→{numero(v5.f(1000))}.")
    p("O tempo continua Θ(n). O espaço auxiliar passa de Θ(n) posições para Θ(1) variáveis no modelo unitário. O tamanho em bits dos valores de Fibonacci continua crescendo com n.")

    pagina("2.6 v6 — fast doubling")
    p("A segunda troca de estratégia usa F(2k)=F(k)[2F(k+1)−F(k)] e F(2k+1)=F(k)²+F(k+1)². A v6 processa os bits de n, do mais significativo ao menos significativo, duplicando o índice do par a cada passo.")
    h("Antes · v5: avanço sequencial")
    code("while i <= n:\n    c = a + b\n    a = b\n    b = c\n    i += 1")
    h("Depois · v6")
    code(codigo(v6.fib))
    p("Invariante: após processar um prefixo de bits que representa k, a=F(k) e b=F(k+1). As expressões c e d produzem F(2k) e F(2k+1). Se o próximo bit é 0, o novo par é (c,d); se é 1, (d,c+d). No final k=n, logo a=F(n). A ausência de bits em n=0 preserva a=0.")

    pagina("2.6.1 Contagem da v6 e evolução final")
    p("Seja L=bit_length(n), com L=0 em n=0, e P o número de bits 1. A localização do bit inicial executa L voltas; o processamento também executa L voltas, das quais P entram no ramo ímpar. A extração (n//bit)%2==1 usa divisão, resto e comparação: custo 3, sem primitivas bit a bit fora da lista do enunciado.")
    tabela(["Componente", "Custo"], [
        ["a=0, b=1, bit=1", "3"], ["Localizar maior bit: testes e corpo", "3L+1"],
        ["bit=bit//2 inicial", "2"], ["Testes do laço principal", "L+1"],
        ["c e d, extração do bit, ramo e redução do bit", "15L+P"], ["return a", "1"],
        ["Total exato", "f₆(n)=19L+P+8"],
    ], [0.73, 0.27])
    p("Como P≤L, f₆(n)≤20L+8. Esse envelope é atingido quando todos os L bits são 1. Não se trata de duas execuções possíveis para o mesmo n: para cada entrada, a contagem é determinística. Em n=1.000, L=10 e P=6, portanto f₆=204; o envelope para dez bits é 208.")
    p(f"No modelo unitário, tempo Θ(log n), espaço auxiliar Θ(1) variáveis. Em n=1.000, a evolução usa {numero(v5.f(1000))}→208, redução conservadora de {numero(v5.f(1000)-208)} primitivas. Um limiar suficiente para f₆(n)<f₅(n) é n≥{limiar(v5, v6)}, inclusive ao comparar o envelope 20L+8.")
    linhas = []
    for i in range(6):
        a, c = VERSOES[i], VERSOES[i+1]
        menos = custo_tabela(a, 1000) - custo_tabela(c, 1000)
        linhas.append([f"v{i}→v{i+1}", f"n≥{limiar(a, c)}",
                       cientifico(menos) + (" (envelope)" if c is v6 else "")])
    tabela(["Transição", "Limiar suficiente de redução estrita", "Primitivas a menos em n=1.000"], linhas, [0.18, 0.43, 0.39])

    pagina("3. Etapa 3 — correção e validação automática", "h1")
    p("A validação começa conferindo a v0 com valores conhecidos. Em seguida, compara v1–v6 diretamente com a v0 em 1.000 entradas aleatórias de 0 a 25, com semente 2026, além das bordas. A referência exponencial torna inviável repetir esse procedimento em n=90.")
    p("Acima de 25, usa-se a v4 previamente validada como referência: v1, v2, v3, v5 e v6 são verificadas em 1.000 sorteios de 26 a 90, seis bordas maiores e valores conhecidos. Isso complementa a comparação direta, sem afirmar que a v0 foi executada para todos os n grandes.")
    tabela(["Grupo", "Abrangência"], [
        ["Valores conhecidos", "F(0), F(1), F(2), F(5), F(10), F(20), F(25), F(50) e F(90), conforme o limite da versão"],
        ["Bordas", "0, 1, pares/ímpares, potências de dois e entradas com todos os bits 1"],
        ["Contadores", "Igualdade entre resultado, contagem executada e f(n); envelope da v6"],
        ["Memória", "Lista realmente percorrida (v1/v2), posição reutilizada na v2, acesso direto na v3, mesma ordem de gravação em v3 e v4, isolamento entre chamadas e entradas até n=500"],
        ["Árvores", "Resultados dos nós, poda de cache, ausência de ciclos e uma etapa por bit na v6"],
        ["Experimento e interface", "Calibração, mediana, GC, diretórios, gráficos, terminal, hub e preservação de falhas"],
    ], [0.25, 0.75])
    h("3.1 Resultado da validação")
    tabela(["Verificação", "Resultado"], [
        ["Equivalência, contadores e evolução", f"{numero(verificacoes)} verificações; 0 falhas"],
        ["Suíte automatizada", f"{numero(testes)} testes; todos aprovados"],
        ["Auditoria dos CSVs", "Medianas recalculadas, f(n) do código atual e contadores consistentes"],
        ["Código de saída combinado", "0"],
        ["Data da validação", datetime.fromisoformat(validacao["data_validacao"]).strftime("%d/%m/%Y às %H:%M:%S (UTC−03:00)")],
    ], [0.5, 0.5])
    p(f"Evidências: {coleta}/testes_relatorio_atualizado.txt e validacao_relatorio_atualizado.json, gerados por scripts/validar_coleta.py. O segundo arquivo registra os hashes SHA-256 do código e os resultados da auditoria [4].")

    pagina("3.2 Registro das árvores de execução")
    p("Cada módulo de v0 a v6 mantém a função fib(n) e acrescenta o espelho fib_registrado_three(n, no). NodeFib contém value (índice), result (resultado), left e right. O espelho devolve F(n) e preenche a estrutura fornecida; ele não participa da contagem nem da medição de tempo do experimento.")
    code("from src.versoes import v3\nfrom src.libs.arvore_estructure import NodeFib, exibir_arvore\n\nraiz = NodeFib(5)\nresultado = v3.fib_registrado_three(5, raiz)\nexibir_arvore(raiz)")
    tabela(["Versões", "Significado dos registros"], [
        ["v0", "Árvore das chamadas recursivas; cada dependência gera outra chamada."],
        ["v1, v2 e v3", "Cálculos recursivos e consultas à memória. Valores reutilizados aparecem como folhas, sem recomputar suas dependências."],
        ["v4 e v5", "Histórico das somas: a etapa anterior fica à esquerda e o outro termo já calculado fica em uma folha à direita."],
        ["v6", "Uma etapa por bit processado; os filhos representam estados F(k) e F(k+1) usados nas fórmulas de duplicação, não parcelas de uma soma simples."],
    ], [0.22, 0.78])
    p("As estruturas das versões iterativas são históricos de estados/cálculos, e não pilhas de chamadas recursivas. Criar e guardar nós acrescenta tempo e memória: as conclusões Θ(1) de espaço para fib de v5–v6 não se aplicam automaticamente aos espelhos que guardam o histórico.")
    p("A saída numérica dos espelhos foi conferida contra fib, inclusive reutilizando o nó raiz entre entradas. O experimento continua chamando exclusivamente fib: nem NodeFib, nem impressão, nem o contador entram no cronômetro.")

    pagina("4. Etapa 4 — experimento e resultados", "h1")
    maquina = meta["maquina"]
    tabela(["Item", "Registro da coleta"], [
        ["Processador", maquina["processador"]],
        ["RAM física acessível ao sistema", f"{numero(maquina['memoria_ram_bytes']/1024**3, 2)} GiB ({numero(maquina['memoria_ram_bytes'])} bytes)"],
        ["Sistema reportado pelo Python", maquina["sistema"]], ["Linguagem/implementação", maquina["python"]],
        ["Arquitetura / núcleos lógicos", f"{maquina['arquitetura']} / {maquina['nucleos_logicos']}"],
        ["Início", data + " (UTC−03:00)"], ["Cronômetro / modo", meta["relogio"] + " / " + modo],
    ], [0.38, 0.62])
    h("4.1 Protocolo")
    p("Para cada versão e n, a calibração dobra o número de chamadas por lote até atingir 20 ms; esse aquecimento fica fora das cinco amostras. Cada duração é dividida pelo número de chamadas. O tempo divulgado é a mediana dos cinco tempos por chamada. A auditoria recalculou todas as medianas a partir de medicoes.csv.")
    p("O cronômetro envolve somente chamadas de fib e o laço de repetição. A geração da entrada, a impressão, o contador, f(n) e os nós de árvore ficam fora. O GC é desativado durante cada lote e restaurado inclusive em exceções. Todas as chamadas públicas de v1–v3 começam com memória vazia, sem cache entre amostras. O custo da chamada Python e do laço não é subtraído artificialmente.")
    p("v0: n=" + ", ".join(map(str, n_v0)) + f" ({len(n_v0)} tamanhos). v1–v6: n=" + ", ".join(map(str, n_outras)) + f" ({len(n_outras)} tamanhos cada). Total: {len(tempos)} medianas e {len(medicoes)} amostras.")
    if completo:
        p("O modo completo leva a v0 de 10 a 40, como sugere o enunciado, e mantém as demais até 90. As versões são medidas em blocos, e não intercaladas; carga do sistema, frequência do processador e escalonamento podem afetar comparações pequenas.")
    else:
        p("O modo rápido limita a v0 a n=32 e mantém as demais até 90; o modo completo leva a v0 até 40. As versões são medidas em blocos, e não intercaladas; carga do sistema, frequência do processador e escalonamento podem afetar comparações pequenas.")

    pagina("4.2 Tempos medianos por versão")
    p("Valores em microssegundos por chamada (µs); 1 µs=10⁻⁶ s. Um traço representa entrada não medida naquela versão. Os valores abaixo vêm diretamente de tempos.csv e foram conferidos com as cinco amostras originais [3].")
    tabela(["n"] + [f"v{i}" for i in range(7)],
           [[n] + [numero(t(f"v{i}", n)*1e6, 3) if (f"v{i}", n) in dados else "—" for i in range(7)] for n in ns],
           [0.06, 0.18, 0.15, 0.14, 0.12, 0.12, 0.12, 0.11])
    h(f"4.3 Amostras do ganho total, em n={nm}")
    amostras = {(r["versao"], int(r["repeticao"])): r for r in medicoes if int(r["n"]) == nm and r["versao"] in ("v0", "v6")}
    tabela(["Repetição", "v0 (s/chamada)", "Chamadas v0", "v6 (µs/chamada)", "Chamadas v6"],
           [[i, numero(valor(amostras['v0', i]['tempo_s']), 9), amostras['v0', i]['chamadas'],
             numero(valor(amostras['v6', i]['tempo_s'])*1e6, 6), amostras['v6', i]['chamadas']] for i in range(1, 6)])
    p(f"Ganho v0→v6: {numero(t('v0', nm), 9)} s / {numero(t('v6', nm)*1e6, 9)} µs = {numero(ganho, 2)} vezes. Na contagem: {numero(v0.f(nm))}/{v6.f(nm)} = {numero(v0.f(nm)/v6.f(nm), 2)} vezes. Usa-se a razão das medianas por chamada, e não a mediana de razões.")

    pagina("4.4 Gráfico de tempo")
    fig("grafico_tempo.png", "Figura 2 — Tempo × n das sete versões. Eixo vertical logarítmico; pontos são medianas de cinco amostras. As curvas terminam no último n medido, sem extrapolação.", 335)
    p(f"A v0 cresce exponencialmente e termina em n={nm}. As v1/v2 mantêm crescimento quadrático devido às buscas lineares; v3–v5 têm contagem linear, e v6 tem contagem logarítmica no modelo unitário. Os tempos efetivos podem variar entre pontos próximos e não reproduzem obrigatoriamente a ordenação teórica em toda entrada pequena.")
    p(f"Em n=90, v1 levou {numero(t('v1', 90)*1e6, 3)} µs e v2, {numero(t('v2', 90)*1e6, 3)} µs: {numero(t('v1', 90)/t('v2', 90), 3)} vezes de ganho. A v3 levou {numero(t('v3', 90)*1e6, 3)} µs, ao trocar a busca pelo acesso direto, e a v4, {numero(t('v4', 90)*1e6, 3)} µs, sem a recursão.")
    if regressoes:
        casos = "; ".join(f"v{i}→v{i+1} em n={n} ({numero(t(f'v{i}', n)*1e6, 3)} µs contra {numero(t(f'v{i+1}', n)*1e6, 3)} µs)" for i, n in regressoes)
        add("note", f"Pontos em que a versão seguinte mediu mais tempo que a anterior entre v1 e v5: {casos}. As diferenças são preservadas na tabela e no gráfico; a coleta não isola uma causa para cada oscilação.")

    pagina("4.5 Gráfico de contagem de primitivas")
    fig("grafico_primitivas.png", "Figura 3 — f(n) × n das sete versões, com eixo vertical logarítmico. Fonte: coluna f_n de tempos.csv. São as contagens exatas do modelo; a v6 usa 19L+P+8, e não o envelope 20L+8.", 335)
    p("O gráfico permite observar as diferenças de crescimento sem que a v0 esconda as demais. A separação de v1 e v2 mostra a redução do coeficiente quadrático; a passagem para v3 troca a busca linear pelo acesso direto e muda a classe para Θ(n). A v6 apresenta degraus e pequenas variações, porque sua contagem depende de L e P.")
    p(f"Esses pontos são calculados por f(n), não por uma execução nova do contador em cada entrada cronometrada. O contador é verificado separadamente em {len(contadores)} casos, com v0 limitada a n≤25. Para n acima desse limite, a contagem da v0 vem da recorrência exata, sem executar a recursão instrumentada.")

    pagina("4.6 Detalhe das versões Θ(n) e Θ(log n) e normalização")
    fig("grafico_tempo_iterativas.png", "Figura 4 — Ampliação das versões v3–v6, em escala linear e microssegundos. Cores e marcadores correspondem aos demais gráficos.", 245)
    fig("grafico_razao.png", "Figura 5 — Tempo/f(n) × n, em nanossegundos por primitiva e escala linear. O denominador usa o custo exato da entrada, inclusive P na v6.", 245)
    p("As curvas não precisam coincidir: uma primitiva abstrata não representa uma instrução física de duração constante. Chamadas, atribuições, acessos a listas, multiplicações e divisões têm custos diferentes em Python. A normalização ajuda a discutir tendências e desvios; esta coleta finita não prova convergência da razão.")

    pagina("4.7 Conferência dos contadores e arquivos")
    selecionadas = [("v0", 0), ("v0", 25), ("v1", 2), ("v1", 90), ("v2", 2), ("v2", 90), ("v3", 2), ("v3", 90),
                    ("v4", 0), ("v4", 1000), ("v5", 1000), ("v6", 0), ("v6", 1000)]
    mapa_cont = {(r["versao"], int(r["n"])): r for r in contadores}
    tabela(["Versão", "n", "Contado", "f(n) exata", "Iguais?"],
           [[v, n, numero(int(mapa_cont[v, n]["contado"])), numero(int(mapa_cont[v, n]["f_n"])),
             "Sim" if mapa_cont[v, n]["bate"] == "sim" else "Não"] for v, n in selecionadas])
    p(f"Todos os {len(contadores)} casos de contador.csv têm contagem igual à fórmula, resultado correto e contagem dentro do envelope declarado. contagem += k soma as k primitivas da linha ou ramo correspondente; a soma do contador não é incluída no próprio custo. Os {len(contadores)} casos da coleta são distintos das {numero(verificacoes)} verificações do programa de equivalência e dos testes unitários.")
    tabela(["Arquivo", "Evidência"], [
        ["tempos.csv / medicoes.csv", f"{len(tempos)} medianas / {len(medicoes)} amostras com chamadas e duração por lote"],
        ["contador.csv / theta_v0.csv", f"{len(contadores)} verificações / limites de Θ da v0"],
        ["evolucao.csv / ganhos.csv", "f(1.000), diferenças e ganhos de tempo/contagem"],
        ["maquina.txt / metadados.json", "Ambiente, fuso, parâmetros e início/fim da execução"],
        ["testes_relatorio_atualizado.txt", "Saída integral dos testes executados na validação"],
        ["validacao_relatorio_atualizado.json", "Auditoria, métricas e hashes SHA-256 do código"],
    ], [0.48, 0.52])

    pagina("5. Etapa 5 — discussão e conclusão", "h1")
    h("5.1 Quais mudanças renderam mais?")
    tabela([f"Transição, n={nm}", "Ganho de tempo", "Razão de primitivas"],
           [[f"v{i}→v{i+1}", numero(g, 3), numero(VERSOES[i].f(nm)/VERSOES[i+1].f(nm), 3)] for i, g in ganhos_consec])
    p(f"Na mesma entrada n={nm}, a maior aceleração consecutiva foi v{maior_i}→v{maior_i+1}, cerca de {numero(maior_g, 2)} vezes: memorizar os subproblemas elimina a explosão de recomputações. A implementação simples em lista ainda deixa custo quadrático; v2 reduz seu coeficiente, v3 troca a busca pelo acesso direto (Θ(n²)→Θ(n)) e v4 retira a recursão.")
    p(f"No maior n compartilhado por v1/v2, n=90, a v2 ganha {numero(t('v1', 90)/t('v2', 90), 3)} vezes; no mesmo n, v2→v3 ganha {numero(t('v2', 90)/t('v3', 90), 3)} vezes e v3→v4, {numero(t('v3', 90)/t('v4', 90), 3)} vezes. Comparações entre transições em tamanhos diferentes não são usadas para escolher a “maior melhora” na tabela acima.")
    h("5.2 Classe e tempo em entradas pequenas")
    if vence_v6 is not None:
        p(f"A v6 só fica mais rápida que a v5 a partir de n={vence_v6} entre os pontos medidos: com poucas voltas, as multiplicações do fast doubling custam mais que as somas da v5. Na contagem, o limiar suficiente é n≥{limiar(v5, v6)}. O ponto exato de cruzamento entre entradas não medidas não é determinado.")
    else:
        p("Nesta coleta, a v6 não ficou mais rápida que a v5 em todos os pontos a partir de algum n medido. Com poucas voltas, as multiplicações do fast doubling custam mais que as somas da v5; a vantagem aparece na contagem para n suficientemente grande.")
    p("Três refatorações mudaram a classe: v0→v1 (Θ(φⁿ)→Θ(n²)), v2→v3 (Θ(n²)→Θ(n)) e v5→v6 (Θ(n)→Θ(log n)). As outras três mudaram só as constantes: v1→v2 (coeficiente de n² de 4 para 2), v3→v4 (19n para 10n) e v4→v5 (10n para 6n, reduzindo também o espaço auxiliar para Θ(1)). A redução de f(n) é demonstrada para n suficientemente grande; empates e regressões nos casos pequenos são explicitados nas seções de cada versão.")
    h("5.3 Onde a medição e a teoria discordaram")
    ns_prim = {}
    for r in tempos:
        ns_prim.setdefault(r["versao"], {})[int(r["n"])] = valor(r["tempo_por_primitiva_s"]) * 1e9
    faixa = "; ".join(f"{v}: {numero(min(d.values()), 1)} a {numero(max(d.values()), 1)}" for v, d in sorted(ns_prim.items()))
    p(f"Se cada primitiva custasse o mesmo tempo, a razão tempo/f(n) seria igual em todas as versões e em todos os n. Na coleta, em nanossegundos por primitiva — {faixa}. A ordem de grandeza confirma a análise (as razões ficam na mesma faixa, mesmo com f(n) variando de dezenas a mais de um bilhão), mas há três diferenças.")
    acima = min(min(ns_prim[v].values()) for v in ("v0", "v1", "v2")) > max(max(ns_prim[v].values()) for v in ("v3", "v4"))
    p("Primeiro, as primitivas não custam o mesmo em Python. Na v0, a contagem é dominada por chamadas de função, que custam 1 no modelo, mas em Python criam um quadro de execução completo. Nas v1–v2, é dominada pela busca: o acesso memoria[i][0] custa 1 pela regra de acesso a matriz, mas em Python são duas indexações, na lista e na tupla. Nas v3–v5 predominam acessos simples a vetor e operações com variáveis locais, mais baratas por unidade. O modelo dá custo 1 a todas"
      + (", e por isso as razões das v0–v2 ficam acima das de v3 e v4 em todos os pontos." if acima else "; nesta coleta, essa diferença não separa os grupos em todos os pontos."))
    p(f"Segundo, os inteiros crescem. Python guarda inteiros em blocos de 30 bits: F(45)=1.134.903.170 já passa de 2³⁰ e F(89) passa de 2⁶⁰. A partir daí, somas e multiplicações operam sobre mais blocos, e a razão da v5 sobe de {numero(ns_prim['v5'][min(ns_prim['v5'])], 1)} ns em n={min(ns_prim['v5'])} para {numero(ns_prim['v5'][90], 1)} ns em n=90; na v6, de {numero(ns_prim['v6'][min(ns_prim['v6'])], 1)} para {numero(ns_prim['v6'][90], 1)} ns. No modelo unitário esse custo não existe.")
    p(f"Terceiro, em n pequeno as constantes escondidas decidem. A v6 tem menos primitivas que a v5 a partir de n={limiar(v5, v6)}, mas suas operações (multiplicação, divisão inteira e resto) são mais caras que as somas da v5; na tabela 5.1, a razão de tempo de cada transição também difere da razão de primitivas pelo mesmo motivo. Não há indício de efeito de cache, porque os vetores têm no máximo 91 posições; e o Python executa o código sem as otimizações de um compilador como o de C, por isso cada primitiva escrita é de fato executada.")
    h("5.4 Limitações e conclusão")
    p("O modelo unitário permite comparar contagens, mas não atribui o mesmo tempo físico às operações. Em Python, inteiros têm precisão arbitrária: o resultado F(n) ocupa Θ(n) bits, e somas/produtos/divisões podem envolver várias palavras internas. Portanto Θ(log n) da v6 descreve o número de primitivas, não sua complexidade de tempo em bits. As versões recursivas v1–v3 dependem da profundidade de recursão do Python (cerca de 1.000 chamadas), suficiente para o experimento até n=90; f(1.000) dessas versões vem da fórmula.")
    p(f"As medições usam uma única máquina, cinco lotes por ponto e execução em blocos. Não há controle experimental que isole a causa de cada oscilação. Os resultados sustentam os ganhos registrados nessa coleta, sem garantir os mesmos fatores em outra máquina ou extrapolar a v0 além de n={nm}.")
    p(f"Conclui-se que as seis refatorações preservam Fibonacci e reduzem a contagem no regime declarado. A execução final relaciona memória, eliminação de trabalho redundante, acesso direto, remoção da recursão, simplificação de estado e identidades algébricas. O ganho total observado v0→v6 foi {numero(ganho, 2)} vezes em n={nm}, com evidências auditáveis e validação automática sem falhas.")

    pagina("Apêndice A — contagens exatas em n=1.000", "h1")
    p("Os inteiros abaixo são calculados pelas fórmulas e recorrências. Não houve execução da v0 em n=1.000 nem medição dos tempos nessa entrada. A comparação de evolução usa o envelope 208 da v6; seu custo exato é 204.")
    anteriores = None
    for i, v in enumerate(VERSOES):
        custo = custo_tabela(v, 1000)
        h(f"v{i} — f(1.000)" + (" pelo envelope" if v is v6 else ""))
        code("\n".join(textwrap.wrap(str(custo), 88)))
        if anteriores is not None:
            p("Redução em relação à versão anterior:")
            code("\n".join(textwrap.wrap(str(anteriores-custo), 88)))
        anteriores = custo

    pagina("Referências e reprodução", "h1")
    p("[1] ANGELO, Leonardo. Análise e refatoração de algoritmos clássicos. Complexidade de Algoritmos, projeto prático, Ciência da Computação, 2026.2. Arquivo Projeto-Complexidade-Algoritmos-Classicos.pdf. Requisitos e contagem: p. 1–3; Fibonacci: p. 11.")
    p("[2] PROJETO FIBONACCI. Código-fonte: src/versoes/v0.py a v6.py, src/libs/experimento.py e src/libs/arvore_estructure.py. Memória em lista de pares (v1/v2), vetor com acesso direto (v3) e tabulação (v4). Os hashes do código constam da validação referenciada em [4].")
    p(f"[3] PROJETO FIBONACCI. Coleta de {data} (UTC−03:00), modo {modo}. Pasta {coleta}. Dados: tempos.csv, medicoes.csv, contador.csv, theta_v0.csv, evolucao.csv, ganhos.csv, maquina.txt e metadados.json. Cinco gráficos PNG apresentados neste relatório.")
    p(f"[4] PROJETO FIBONACCI. Testes e auditoria, {atualizado}. Arquivos testes_relatorio_atualizado.txt e validacao_relatorio_atualizado.json em {coleta}. Resultado: {numero(testes)} testes e {numero(verificacoes)} verificações, sem falhas. A verificação numérica complementa os argumentos de correção, não substitui as provas.")
    p("[5] PROJETO FIBONACCI. Clientes, documentação e reprodução: src/main.py, src/clients/, src/libs/testes.py, src/libs/runner_testes.py, scripts/, README.MD, Dockerfile, requirements.txt e requirements-relatorio.txt.")
    h("Comandos no PowerShell, na raiz")
    code(".\\venv\\Scripts\\python.exe -m src.libs.testes\n.\\venv\\Scripts\\python.exe -m src.libs.experimento --completo\n.\\venv\\Scripts\\python.exe scripts\\validar_coleta.py\n.\\venv\\Scripts\\python.exe scripts\\preparar_conteudo_relatorio.py\n.\\venv\\Scripts\\python.exe scripts\\gerar_relatorio.py")
    p("A primeira linha executa os testes; a segunda, a coleta completa, que pode levar vários minutos; as três últimas validam a coleta mais recente e geram o PDF e o DOCX a partir dela. Execute medições sem outras tarefas pesadas concorrentes. Cada coleta cria uma nova pasta de resultados, preservando as anteriores.")
    p("PDF e DOCX são gerados a partir do mesmo conteúdo estruturado em relatorio/conteudo.json. O preparador lê o código e os CSVs da coleta indicada; o renderizador produz as duas representações. Isso mantém fórmulas, tabelas, números e figuras coerentes entre os formatos.")

    return {"metadata": {
        "titulo": "Análise, refatoração e avaliação experimental de Fibonacci",
        "subtitulo": "Complexidade de Algoritmos · Tema 7 · Versões v0 a v6 · 2026.2",
        "integrantes": "Integrantes: " + ", ".join(INTEGRANTES[:-1]) + " e " + INTEGRANTES[-1],
        "coleta": f"{coleta} · {data} · modo {modo}",
        "data_atualizacao": atualizado,
        "resumo": f"Sete implementações, seis refatorações cumulativas e cinco gráficos. A memória em listas de v1/v2 tem custo quadrático; v3 troca a busca pelo acesso direto, v4–v5 calculam sem recursão em tempo linear e v6 aplica fast doubling. Ganho observado v0→v6 em n={nm}: {numero(ganho, 2)} vezes.",
        "validacao": f"{numero(testes)} testes automatizados e {numero(verificacoes)} verificações sem falhas. Coleta auditada: {len(tempos)} medianas, {len(medicoes)} amostras e {len(contadores)} casos de contador. Disciplina e orientação do enunciado: Prof. Dr. Leonardo Angelo · Ciência da Computação.",
    }, "blocks": b}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--coleta", type=Path, default=None)
    parser.add_argument("--saida", type=Path, default=RAIZ / "relatorio/conteudo.json")
    args = parser.parse_args()
    pasta = (args.coleta or coleta_padrao()).resolve()
    conteudo = montar(pasta)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(conteudo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Coleta usada: {pasta}")
    print(f"Conteúdo atualizado: {args.saida}")
    print(f"Blocos: {len(conteudo['blocks'])}")


if __name__ == "__main__":
    main()
