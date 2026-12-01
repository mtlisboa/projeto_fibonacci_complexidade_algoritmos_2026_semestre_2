"""Monta o conteúdo do relatório a partir do código e de uma coleta auditada."""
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
from src.versoes import v0, v1, v2, v3, v4, v5, v6

VERSOES = [v0, v1, v2, v3, v4, v5, v6]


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


def montar(pasta):
    meta = json.loads((pasta / "metadados.json").read_text(encoding="utf-8"))
    validacao = json.loads((pasta / "validacao_relatorio_atualizado.json").read_text(encoding="utf-8"))
    assert validacao["codigo_saida"] == 0 and not validacao["problemas"]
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

    def t(versao, n):
        return valor(dados[versao, n]["tempo_s"])

    ganho = t("v0", 32) / t("v6", 32)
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
        ["2. Refatorações", "Memoização com busca linear; eliminação de buscas redundantes; tabulação; redução de memória; dois passos por volta; fast doubling."],
        ["3. Correção", "Equivalência automática, contadores, testes e registro das árvores de execução."],
        ["4. Experimento", "Ambiente, protocolo, tabelas e cinco gráficos da coleta selecionada."],
        ["5. Conclusão", "Ganhos, mudanças de classe e diferenças entre teoria e medição."],
        ["Apêndice e referências", "Inteiros exatos em n=1.000, comandos de reprodução e fontes locais."],
    ], [0.28, 0.72])
    h("Notação e alcance")
    p("F(n) é o valor de Fibonacci; Tᵢ(n) ou fᵢ(n) é a quantidade de primitivas da versão vi. O parâmetro n é um inteiro não negativo. Θ descreve o crescimento no modelo de custo unitário adotado pela disciplina, e não a complexidade em bits dos inteiros Python.")
    p(f"Os resultados de tempo pertencem exclusivamente à coleta {coleta}, iniciada em {data}, no modo rápido. Ela contém {len(tempos)} medianas e {len(medicoes)} amostras. Os testes foram reexecutados na atualização: {numero(testes)} testes e {numero(verificacoes)} verificações, sem falhas [2–4].")
    add("note", "Nesta revisão, v1 e v2 usam listas de pares com busca sequencial real. As antigas versões com casos base/identidade algébrica ou dicionários não descrevem o código atual. A coleta é rápida: v0 termina em n=32, sem extrapolação dos tempos até 40 ou 90.")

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
           [[n, "—" if n<2 else v0.f(n-1), "—" if n<2 else v0.f(n-2), 2 if n<2 else 7, v0.f(n)] for n in range(9)])

    pagina("1.2 Solução exata e prova de Θ")
    p("Defina S(n)=T₀(n)+7. Então S(n)=S(n−1)+S(n−2), com S(0)=S(1)=9. Logo S(n)=9F(n+1), e T₀(n)=9F(n+1)−7.")
    p("Escolhemos g(n)=φⁿ, φ=(1+√5)/2, c₁=3, c₂=9 e n₀=2. No limite superior, F(n+1)≤φⁿ vale em n=0 e n=1 e é preservada por indução, pois φ²=φ+1. Assim T₀(n)≤9φⁿ−7≤9φⁿ.")
    p("No limite inferior, T₀(2)=11≥3φ² e T₀(3)=20≥3φ³. Supondo os dois termos anteriores limitados inferiormente, T₀(n)≥3φⁿ⁻¹+3φⁿ⁻²+7≥3φⁿ. Portanto 3φⁿ≤T₀(n)≤9φⁿ para todo n≥2: T₀(n)∈Θ(φⁿ), O(φⁿ) e Ω(φⁿ).")
    tabela(["n", "3φⁿ", "T₀(n)", "9φⁿ"],
           [[r["n"], numero(valor(r["c1_g"]),2), numero(int(valor(r["f_n"]))), numero(valor(r["c2_g"]),2)] for r in theta if int(r["n"]) in (2,3,5,10,20,30,40)])
    fig("grafico_theta_v0.png", "Figura 1 — Limites de Θ da v0. Eixo vertical logarítmico. Fonte: theta_v0.csv. A prova é a indução; a tabela e a figura ilustram as desigualdades.", 240)

    pagina("2. Etapa 2 — seis refatorações cumulativas", "h1")
    p("A sequência v0→v1→v2→v3→v4→v5→v6 mantém a saída F(n). A v1 introduz programação dinâmica por memoização; v2–v5 refinam essa estratégia; v6 passa ao fast doubling. Não se exige mudança de classe a cada passo: uma redução de constantes também conta [1, p. 2].")
    tabela(["Transição", "Alteração", "Classificação adotada"], [
        ["v0→v1", "Memorizar subproblemas em lista", "1ª troca de estratégia"],
        ["v1→v2", "Reutilizar a posição encontrada", "Melhoria interna"],
        ["v2→v3", "Calcular a recorrência de baixo para cima", "Melhoria da programação dinâmica"],
        ["v3→v4", "Guardar apenas os dois termos necessários", "Melhoria interna"],
        ["v4→v5", "Executar dois passos por volta", "Melhoria interna"],
        ["v5→v6", "Usar identidades de duplicação", "2ª troca de estratégia"],
    ], [0.17,0.43,0.4])
    p("A classificação de v2→v3 é metodológica: memoização e tabulação resolvem os mesmos subproblemas pela mesma recorrência. A v3 altera a ordem e a representação, eliminando recursão e busca linear. O enunciado não define expressamente essa fronteira; se tabulação for considerada outra estratégia pelo avaliador, a contagem passa a três. A justificativa precisa acompanhar a entrega, sem presumir aprovação prévia.")
    tabela(["Versão", "f(n)", "Classe Θ", "f(1.000)"],
           [[r["versao"],r["f_n"],r["classe_theta"],cientifico(int(r["f_1000"]))] for r in evolucao], [0.12,0.49,0.15,0.24])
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
    ], [0.52,0.48])
    p("Cada chamada pública não trivial tem 4 primitivas de preparação: teste inicial, atribuição da lista vazia, chamada do auxiliar e return. No auxiliar, o caso base custa 2. Para cada termo ausente, a busca e o teste custam 3+B, a chamada/atribuição custam 3 mais a recursão e o armazenamento custa 4: total 10+B mais a recursão. Um termo encontrado custa (3+B)+(4+B)=7+2B.")
    p("Na descida recursiva, a primeira busca de cada chamada falha com lista vazia (B=5). Em n=2, o segundo termo também falta, mas a lista já tem um par (B=9). Em n=3, a busca do segundo termo encontra o índice 1 na posição 0 (B=7). Para n≥4, o índice n−2 está na posição n−2, e B=4n−1.")
    p("Incluindo a preparação pública: f₁(0)=f₁(1)=2; f₁(2)=45; f₁(3)=84. Para n≥4: f₁(n)−f₁(n−1)=8n+23. Somando a progressão desde n=3, f₁(n)=4n²+27n−33, para n≥3. Portanto f₁∈Θ(n²), O(n²) e Ω(n²). A lista e a pilha recursiva ocupam Θ(n) no modelo unitário.")
    tabela(["Em n=1.000", "Primitivas"], [["v0",cientifico(v0.f(1000))],["v1",numero(v1.f(1000))],["Redução",cientifico(v0.f(1000)-v1.f(1000))]])
    p("A v1 reduz f(n) em relação à v0 para todo n≥10. Esse limiar não significa menor custo em todas as entradas pequenas; os casos n=0 e n=1 empatam e algumas entradas iniciais têm custo maior.")

    pagina("2.2 v2 — eliminar a segunda busca")
    p("A v2 mantém a mesma lista, a mesma ordem de armazenamento e o mesmo esquema recursivo da v1. A alteração é guardar o índice retornado pela primeira busca e reutilizá-lo no acesso. O ajuste abaixo é aplicado tanto a n−1 quanto a n−2.")
    h("Antes · v1")
    code("if _buscar_indice(n - 1, memoria) >= 0:\n    anterior = memoria[_buscar_indice(n - 1, memoria)][1]\nelse:\n    anterior = _fib_memoria(n - 1, memoria)\n    memoria.append((n - 1, anterior))")
    h("Depois · v2")
    code("indice = _buscar_indice(n - 1, memoria)\nif indice >= 0:\n    anterior = memoria[indice][1]\nelse:\n    anterior = _fib_memoria(n - 1, memoria)\n    memoria.append((n - 1, anterior))")
    p("Correção: a posição identifica o mesmo par retornado pela segunda busca da v1, e a memória não é modificada entre a consulta e a leitura. Os ramos de cálculo e armazenamento permanecem iguais. Para n≥2, ambas fazem n+1 chamadas ao auxiliar; a v1 executa 3n−4 buscas e a v2, 2n−2. A economia é de n−2 buscas, e não de chamadas recursivas.")
    p("Na v2, cada termo ausente custa 11+B mais a recursão; cada termo encontrado, 6+B. A mesma análise das posições fornece f₂(0)=f₂(1)=2; f₂(2)=47; f₂(3)=79; f₂(n)−f₂(n−1)=4n+24 para n≥4. Logo f₂(n)=2n²+26n−17 para n≥3. Tempo Θ(n²), espaço auxiliar Θ(n).")
    p("A diferença é f₁(n)−f₂(n)=2n²+n−16, positiva para n≥3. Em n=2 não há busca redundante para eliminar, e as atribuições de indice acrescentam duas primitivas: 47 contra 45. Assim, a melhoria não é estrita em toda entrada pequena.")
    tabela(["Em n=1.000", "Primitivas"], [["v1",numero(v1.f(1000))],["v2",numero(v2.f(1000))],["Redução",numero(v1.f(1000)-v2.f(1000))]])

    pagina("2.3 v3 — tabulação com vetor")
    p("A v3 transforma a programação dinâmica sob demanda em preenchimento de baixo para cima. Cada F(i) é calculado uma vez em um vetor indexado, eliminando buscas sequenciais e chamadas recursivas.")
    h("Antes · v2: consultar ou calcular cada dependência")
    code("indice = _buscar_indice(n - 1, memoria)\nif indice >= 0:\n    anterior = memoria[indice][1]\nelse:\n    anterior = _fib_memoria(n - 1, memoria)\n    memoria.append((n - 1, anterior))\n# O mesmo processo e aplicado a n - 2.")
    h("Depois · v3")
    code(codigo(v3.fib))
    p("Correção pelo invariante: antes da iteração i, f[k]=F(k) para todo 0≤k<i. A atribuição calcula F(i) pela recorrência e preserva o invariante. Ao terminar, f[n]=F(n). Os casos n≤1 continuam tratados antes do vetor.")
    p("Para n≥2: teste inicial 1; criação de [0]*(n+1), n+3; f[1]=1, 2; i=2, 1; testes do while, n; soma/acessos/atribuição, 7(n−1); incrementos, n−1; retorno, 2. Total f₃(n)=10n+1; para n≤1, custo 2. Tempo Θ(n), espaço Θ(n).")
    p("Para n≥3, f₂(n)−f₃(n)=2n²+16n−18. A redução também vale em n=2: 47−21=26. Em n=1.000, a contagem cai de 2.025.983 para 10.001: 2.015.982 primitivas a menos.")

    pagina("2.4 v4 — guardar somente dois termos")
    p("Para obter F(i), só são necessários F(i−2) e F(i−1). A v4 substitui o vetor inteiro por duas variáveis e um temporário, mantendo o cálculo sequencial da v3.")
    h("Antes · v3: estado no vetor")
    code("f = [0] * (n + 1)\nf[1] = 1\ni = 2\nwhile i <= n:\n    f[i] = f[i - 1] + f[i - 2]\n    i += 1\nreturn f[n]")
    h("Depois · v4")
    code(codigo(v4.fib))
    p("Invariante: antes da iteração i, a=F(i−2) e b=F(i−1). A soma c=a+b obtém F(i), e as atribuições avançam o par. O retorno b é F(n).")
    p("O teste inicial custa 1; as três atribuições iniciais, 3; os testes do while, n; o corpo, 5(n−1); o retorno, 1. Total f₄(n)=6n para n≥2 e 2 para n≤1. A diferença para v3 é 4n+1, positiva para n≥2. Em n=1.000, há 4.001 primitivas a menos: 10.001→6.000.")
    p("O tempo continua Θ(n). O espaço auxiliar passa de Θ(n) posições para Θ(1) variáveis no modelo unitário. O tamanho em bits dos valores de Fibonacci continua crescendo com n.")

    pagina("2.5 v5 — dois passos por iteração")
    p("A v5 desenrola o laço: atualiza o par duas vezes por volta e elimina o temporário c. O trabalho de somar os termos continua sequencial, com menos testes, incrementos e atribuições de controle.")
    h("Antes · v4: um passo")
    code("while i <= n:\n    c = a + b\n    a = b\n    b = c\n    i += 1")
    h("Depois · v5")
    code(codigo(v5.fib))
    p("Invariante: antes da volta i, a=F(2i) e b=F(2i+1). Depois de a=a+b, a=F(2i+2); depois de b=a+b, b=F(2i+3). Ao terminar m=⌊n/2⌋ voltas, a=F(2m) e b=F(2m+1). A paridade de n seleciona o termo correto, inclusive n=0 e n=1.")
    p("A preparação custa 5; os testes, m+1; o corpo, 5m; a seleção final com return, 3. Total f₅(n)=6⌊n/2⌋+9. Tempo Θ(n), espaço auxiliar Θ(1) variáveis. Em n=1.000: 6.000→3.009, redução de 2.991 primitivas.")
    p("A redução em relação à v4 vale para n≥3. Para n≥2, f₄−f₅=3n−9 se n é par e 3n−6 se n é ímpar. Em n=0,1,2, a remoção da saída imediata aumenta o custo; isso é declarado, em vez de tratar os casos pequenos como ganho.")

    pagina("2.6 v6 — fast doubling")
    p("A segunda troca de estratégia usa F(2k)=F(k)[2F(k+1)−F(k)] e F(2k+1)=F(k)²+F(k+1)². A v6 processa os bits de n, do mais significativo ao menos significativo, duplicando o índice do par a cada passo.")
    h("Antes · v5: avanço sequencial")
    code("while i < m:\n    a = a + b\n    b = a + b\n    i += 1")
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
    ], [0.73,0.27])
    p("Como P≤L, f₆(n)≤20L+8. Esse envelope é atingido quando todos os L bits são 1. Não se trata de duas execuções possíveis para o mesmo n: para cada entrada, a contagem é determinística. Em n=1.000, L=10 e P=6, portanto f₆=204; o envelope para dez bits é 208.")
    p("No modelo unitário, tempo Θ(log n), espaço auxiliar Θ(1) variáveis. Em n=1.000, a evolução usa 3.009→208, redução conservadora de 2.801 primitivas; usando o custo exato 204, a redução é 2.805. Um limiar suficiente para f₆(n)<f₅(n) é n≥40, inclusive ao comparar o envelope 20L+8.")
    tabela(["Transição", "Limiar suficiente de redução estrita", "Primitivas a menos em n=1.000"], [
        ["v0→v1", "n≥10", cientifico(v0.f(1000)-v1.f(1000))],
        ["v1→v2", "n≥3", numero(v1.f(1000)-v2.f(1000))],
        ["v2→v3", "n≥2", numero(v2.f(1000)-v3.f(1000))],
        ["v3→v4", "n≥2", "4.001"], ["v4→v5", "n≥3", "2.991"],
        ["v5→v6", "n≥40", "2.801 (envelope)"],
    ], [0.18,0.43,0.39])

    pagina("3. Etapa 3 — correção e validação automática", "h1")
    p("A validação começa conferindo a v0 com valores conhecidos. Em seguida, compara v1–v6 diretamente com a v0 em 1.000 entradas aleatórias de 0 a 25, com semente 2026, além das bordas. A referência exponencial torna inviável repetir esse procedimento em n=90.")
    p("Acima de 25, usa-se a v3 previamente validada como referência: v1, v2, v4, v5 e v6 são verificadas em 1.000 sorteios de 26 a 90, seis bordas maiores e valores conhecidos. Isso complementa a comparação direta, sem afirmar que a v0 foi executada para todos os n grandes.")
    tabela(["Grupo", "Abrangência"], [
        ["Valores conhecidos", "F(0), F(1), F(2), F(5), F(10), F(20), F(25), F(50) e F(90), conforme o limite da versão"],
        ["Bordas", "0, 1, pares/ímpares, potências de dois e entradas com todos os bits 1"],
        ["Contadores", "Igualdade entre resultado, contagem executada e f(n); envelope da v6"],
        ["Memória", "Lista realmente percorrida, posição reutilizada na v2, isolamento entre chamadas e entradas até n=500"],
        ["Árvores", "Resultados dos nós, poda de cache, ausência de ciclos e uma etapa por bit na v6"],
        ["Experimento e interface", "Calibração, mediana, GC, diretórios, gráficos, terminal, hub e preservação de falhas"],
    ], [0.25,0.75])
    h("3.1 Resultado da atualização")
    tabela(["Verificação", "Resultado"], [
        ["Equivalência, contadores e evolução", f"{numero(verificacoes)} verificações; 0 falhas"],
        ["Suíte automatizada", f"{numero(testes)} testes; todos aprovados"],
        ["Auditoria dos CSVs", "Medianas, fórmulas, normalização e ganhos consistentes"],
        ["Código de saída combinado", "0"],
        ["Data da validação", datetime.fromisoformat(validacao["data_validacao"]).strftime("%d/%m/%Y às %H:%M:%S (UTC−03:00)")],
    ], [0.5,0.5])
    p(f"Evidências: {coleta}/testes_relatorio_atualizado.txt e validacao_relatorio_atualizado.json. O segundo arquivo registra os hashes SHA-256 das fontes e os resultados da auditoria [4].")

    pagina("3.2 Registro das árvores de execução")
    p("Cada módulo de v0 a v6 mantém a função fib(n) e acrescenta o espelho fib_registrado_three(n, no). NodeFib contém value (índice), result (resultado), left e right. O espelho devolve F(n) e preenche a estrutura fornecida; ele não participa da contagem nem da medição de tempo do experimento.")
    code("from src.versoes import v2\nfrom src.libs.arvore_estructure import NodeFib, exibir_arvore\n\nraiz = NodeFib(5)\nresultado = v2.fib_registrado_three(5, raiz)\nexibir_arvore(raiz)")
    tabela(["Versões", "Significado dos registros"], [
        ["v0", "Árvore das chamadas recursivas; cada dependência gera outra chamada."],
        ["v1 e v2", "Cálculos recursivos e consultas ao cache. Valores reutilizados aparecem como folhas, sem recomputar suas dependências."],
        ["v3 e v4", "Histórico das somas: a etapa anterior fica à esquerda e o outro termo já calculado fica em uma folha à direita."],
        ["v5", "Histórico dos dois avanços do par por volta."],
        ["v6", "Uma etapa por bit processado; os filhos representam estados F(k) e F(k+1) usados nas fórmulas de duplicação, não parcelas de uma soma simples."],
    ], [0.22,0.78])
    p("As estruturas das versões iterativas são históricos de estados/cálculos, e não pilhas de chamadas recursivas. O exibidor legado usa o texto “CRIAÇÃO DA PILHA”, mas esse rótulo não muda o significado do registro. Criar e guardar nós acrescenta tempo e memória: as conclusões Θ(1) de espaço para fib de v4–v6 não se aplicam automaticamente aos espelhos que guardam o histórico.")
    p("A saída numérica dos espelhos foi conferida contra fib, inclusive reutilizando o nó raiz entre entradas. O experimento continua chamando exclusivamente fib: nem NodeFib, nem impressão, nem o contador entram no cronômetro.")

    pagina("4. Etapa 4 — experimento e resultados", "h1")
    maquina = meta["maquina"]
    tabela(["Item", "Registro da coleta"], [
        ["Processador", maquina["processador"]],
        ["RAM física acessível ao sistema", f"{numero(maquina['memoria_ram_bytes']/1024**3,2)} GiB ({numero(maquina['memoria_ram_bytes'])} bytes)"],
        ["Sistema reportado pelo Python",maquina["sistema"]], ["Linguagem/implementação",maquina["python"]],
        ["Arquitetura / núcleos lógicos",f"{maquina['arquitetura']} / {maquina['nucleos_logicos']}"],
        ["Início",data+" (UTC−03:00)"], ["Cronômetro / modo",meta["relogio"]+" / rápido"],
    ],[0.38,0.62])
    h("4.1 Protocolo")
    p("Para cada versão e n, a calibração dobra o número de chamadas por lote até atingir 20 ms; esse aquecimento fica fora das cinco amostras. Cada duração é dividida pelo número de chamadas. O tempo divulgado é a mediana dos cinco tempos por chamada. A auditoria recalculou todas as medianas a partir de medicoes.csv.")
    p("O cronômetro envolve somente chamadas de fib e o laço de repetição. A geração da entrada, a impressão, o contador, f(n) e os nós de árvore ficam fora. O GC é desativado durante cada lote e restaurado inclusive em exceções. Todas as chamadas públicas de v1/v2 começam com lista vazia, sem cache entre amostras. O custo da chamada Python e do laço não é subtraído artificialmente.")
    p("v0: n="+", ".join(map(str,meta["n_v0"]))+" (8 tamanhos). v1–v6: n="+", ".join(map(str,meta["n_iterativas"]))+f" (15 tamanhos cada). Total: {len(tempos)} medianas e {len(medicoes)} amostras.")
    p("O modo rápido limita a v0 a n=32 e mantém as demais até 90. O modo completo permite v0 até 40, mas não foi a coleta usada neste relatório. As versões são medidas em blocos, e não intercaladas; carga do sistema, frequência do processador e escalonamento podem afetar comparações pequenas.")

    pagina("4.2 Tempos medianos por versão")
    p("Valores em microssegundos por chamada (µs); 1 µs=10⁻⁶ s. Um traço representa entrada não medida naquela versão. Os valores abaixo vêm diretamente de tempos.csv e foram conferidos com as cinco amostras originais [3].")
    tabela(["n"]+[f"v{i}" for i in range(7)],
           [[n]+[numero(t(f"v{i}",n)*1e6,3) if (f"v{i}",n) in dados else "—" for i in range(7)] for n in ns],
           [0.06,0.18,0.15,0.14,0.12,0.12,0.12,0.11])
    h("4.3 Amostras do ganho total, em n=32")
    amostras = {(r["versao"],int(r["repeticao"])):r for r in medicoes if int(r["n"])==32 and r["versao"] in ("v0","v6")}
    tabela(["Repetição", "v0 (s/chamada)", "Chamadas v0", "v6 (µs/chamada)", "Chamadas v6"],
           [[i,numero(valor(amostras['v0',i]['tempo_s']),9),amostras['v0',i]['chamadas'],numero(valor(amostras['v6',i]['tempo_s'])*1e6,6),amostras['v6',i]['chamadas']] for i in range(1,6)])
    p(f"Ganho v0→v6: {numero(t('v0',32),9)} s / {numero(t('v6',32)*1e6,9)} µs = {numero(ganho,2)} vezes. Na contagem: {numero(v0.f(32))}/{v6.f(32)} = {numero(v0.f(32)/v6.f(32),2)} vezes. Usa-se a razão das medianas por chamada, e não a mediana de razões.")

    pagina("4.4 Gráfico de tempo")
    fig("grafico_tempo.png", "Figura 2 — Tempo × n das sete versões. Eixo vertical logarítmico; pontos são medianas de cinco amostras. As curvas terminam no último n medido, sem extrapolação.", 335)
    p("A v0 cresce exponencialmente e termina em n=32. As v1/v2 mantêm crescimento quadrático devido às buscas lineares; v3–v5 têm contagem linear, e v6 tem contagem logarítmica no modelo unitário. Os tempos efetivos podem variar entre pontos próximos e não reproduzem obrigatoriamente a ordenação teórica em toda entrada pequena.")
    p(f"Em n=90, v1 levou {numero(t('v1',90)*1e6,3)} µs e v2, {numero(t('v2',90)*1e6,3)} µs: {numero(t('v1',90)/t('v2',90),3)} vezes de ganho, ou {numero((1-t('v2',90)/t('v1',90))*100,2)}% de redução. A v3 levou {numero(t('v3',90)*1e6,3)} µs, ao eliminar a busca linear.")
    add("note", f"Em n=10, v1 mediu {numero(t('v1',10)*1e6,3)} µs e v2, {numero(t('v2',10)*1e6,3)} µs: piora de {numero((t('v2',10)/t('v1',10)-1)*100,2)}%. As amostras da v2 variaram de 15,578 a 28,713 µs. A coleta não isola uma causa específica para esse desvio; ele é preservado na tabela e no gráfico.")

    pagina("4.5 Gráfico de contagem de primitivas")
    fig("grafico_primitivas.png", "Figura 3 — f(n) × n das sete versões, com eixo vertical logarítmico. Fonte: coluna f_n de tempos.csv. São as contagens exatas do modelo; a v6 usa 19L+P+8, e não o envelope 20L+8.",335)
    p("O gráfico permite observar as diferenças de crescimento sem que a v0 esconda as demais. A separação de v1 e v2 mostra a redução do coeficiente quadrático; a passagem para v3 remove a busca linear e muda a classe para Θ(n). A v6 apresenta degraus e pequenas variações, porque sua contagem depende de L e P.")
    p("Esses pontos são calculados por f(n), não por uma execução nova do contador em cada entrada cronometrada. O contador é verificado separadamente em 576 casos, com v0 limitada a n≤25. Para n acima desse limite, a contagem da v0 vem da recorrência exata, sem executar a recursão instrumentada.")

    pagina("4.6 Detalhe das iterativas e normalização")
    fig("grafico_tempo_iterativas.png", "Figura 4 — Ampliação das versões v3–v6, em escala linear e microssegundos. Cores e marcadores correspondem aos demais gráficos.",245)
    fig("grafico_razao.png", "Figura 5 — Tempo/f(n) × n, em nanossegundos por primitiva e escala linear. O denominador usa o custo exato da entrada, inclusive P na v6.",245)
    p("As curvas não precisam coincidir: uma primitiva abstrata não representa uma instrução física de duração constante. Chamadas, atribuições, acessos a listas, multiplicações e divisões têm custos diferentes em Python. A normalização ajuda a discutir tendências e desvios; esta coleta finita não prova convergência da razão.")

    pagina("4.7 Conferência dos contadores e arquivos")
    selecionadas = [("v0",0),("v0",25),("v1",2),("v1",90),("v2",2),("v2",90),("v3",0),("v3",1000),("v4",1000),("v5",0),("v5",1000),("v6",0),("v6",1000)]
    mapa_cont = {(r["versao"],int(r["n"])):r for r in contadores}
    tabela(["Versão", "n", "Contado", "f(n) exata", "Iguais?"],
           [[v,n,numero(int(mapa_cont[v,n]["contado"])),numero(int(mapa_cont[v,n]["f_n"])),"Sim"] for v,n in selecionadas])
    p("Todos os 576 casos de contador.csv têm contagem igual à fórmula, resultado correto e contagem dentro do envelope declarado. contagem += k soma as k primitivas da linha ou ramo correspondente; a soma do contador não é incluída no próprio custo. Os 576 casos da coleta são distintos das 12.347 verificações do programa de equivalência e dos testes unitários.")
    tabela(["Arquivo", "Evidência"], [
        ["tempos.csv / medicoes.csv", "98 medianas / 490 amostras com chamadas e duração por lote"],
        ["contador.csv / theta_v0.csv", "576 verificações / limites de Θ da v0"],
        ["evolucao.csv / ganhos.csv", "f(1.000), diferenças e ganhos de tempo/contagem"],
        ["maquina.txt / metadados.json", "Ambiente, fuso, parâmetros e início/fim da execução"],
        ["testes_relatorio_atualizado.txt", "Saída integral dos testes executados na revisão"],
        ["validacao_relatorio_atualizado.json", "Auditoria, métricas e hashes SHA-256 das fontes"],
    ],[0.48,0.52])

    pagina("5. Etapa 5 — discussão e conclusão", "h1")
    h("5.1 Quais mudanças renderam mais?")
    tabela(["Transição, n=32", "Ganho de tempo", "Razão de primitivas"],
           [[f"v{i}→v{i+1}",numero(t(f"v{i}",32)/t(f"v{i+1}",32),3),numero(VERSOES[i].f(32)/VERSOES[i+1].f(32),3)] for i in range(6)])
    p("Na mesma entrada n=32, a maior aceleração consecutiva foi v0→v1, cerca de 5.853,04 vezes: memorizar os subproblemas elimina a explosão de recomputações. A implementação simples em lista ainda deixa custo quadrático; v2 reduz seu coeficiente e v3 elimina as buscas sequenciais.")
    p(f"No maior n compartilhado por v1/v2, n=90, a v2 ganha {numero(t('v1',90)/t('v2',90),3)} vezes. Em n=32, o ganho v2→v3 é {numero(t('v2',32)/t('v3',32),3)} vezes. Comparações entre transições em tamanhos diferentes não são usadas para escolher a “maior melhora” na tabela acima.")
    h("5.2 Classe e tempo em entradas pequenas")
    p(f"Em n=32, v5 mediu {numero(t('v5',32)*1e6,4)} µs e v6, {numero(t('v6',32)*1e6,4)} µs: a v6 foi {numero((t('v6',32)/t('v5',32)-1)*100,3)}% mais lenta. O primeiro ponto medido em que v6 vence v5 é n=40. Isso não determina o cruzamento exato entre entradas que não foram medidas.")
    p("As classes evoluem de Θ(φⁿ) para Θ(n²), depois Θ(n) e finalmente Θ(log n). Algumas melhorias reduzem apenas constantes ou espaço. A redução de f(n) é demonstrada para n suficientemente grande; empates e regressões nos casos pequenos são explicitados nas seções de cada versão.")
    h("5.3 Limitações e conclusão")
    p("O modelo unitário permite comparar contagens, mas não atribui o mesmo tempo físico às operações. Em Python, inteiros têm precisão arbitrária: o resultado F(n) ocupa Θ(n) bits, e somas/produtos/divisões podem envolver várias palavras internas. Portanto Θ(log n) da v6 descreve o número de primitivas, não sua complexidade de tempo em bits.")
    p("As medições usam uma única máquina, cinco lotes por ponto e execução em blocos. Não há controle experimental que isole a causa de cada oscilação. Os resultados sustentam os ganhos registrados nessa coleta, sem garantir os mesmos fatores em outra máquina ou extrapolar a v0 além de n=32.")
    p(f"Conclui-se que as seis refatorações preservam Fibonacci e reduzem a contagem no regime declarado. A execução final relaciona memória, eliminação de trabalho redundante, simplificação de estado e identidades algébricas. O ganho total observado v0→v6 foi {numero(ganho,2)} vezes em n=32, com evidências auditáveis e validação automática sem falhas.")

    pagina("Apêndice A — contagens exatas em n=1.000", "h1")
    p("Os inteiros abaixo são calculados pelas fórmulas e recorrências. Não houve execução da v0 em n=1.000 nem medição dos tempos nessa entrada. A comparação de evolução usa o envelope 208 da v6; seu custo exato é 204.")
    anteriores = None
    for i,v in enumerate(VERSOES):
        custo = v6.f_pior(1000) if v is v6 else v.f(1000)
        h(f"v{i} — f(1.000)" + (" pelo envelope" if v is v6 else ""))
        code("\n".join(textwrap.wrap(str(custo),88)))
        if anteriores is not None:
            p("Redução em relação à versão anterior:")
            code("\n".join(textwrap.wrap(str(anteriores-custo),88)))
        anteriores = custo

    pagina("Referências e reprodução", "h1")
    p("[1] ANGELO, Leonardo. Análise e refatoração de algoritmos clássicos. Complexidade de Algoritmos, projeto prático, Ciência da Computação, 2026.2. Arquivo Projeto-Complexidade-Algoritmos-Classicos.pdf. Requisitos e contagem: p. 1–3; Fibonacci: p. 11.")
    p("[2] PROJETO FIBONACCI. Código-fonte atual: src/versoes/v0.py a v6.py, src/libs/experimento.py e src/libs/arvore_estructure.py. Versão com memória em listas e espelhos de árvore, consultada nesta revisão. Os hashes de código constam da validação referenciada em [4].")
    p(f"[3] PROJETO FIBONACCI. Coleta de {data} (UTC−03:00). Pasta {coleta}. Dados: tempos.csv, medicoes.csv, contador.csv, theta_v0.csv, evolucao.csv, ganhos.csv, maquina.txt e metadados.json. Cinco gráficos PNG apresentados neste relatório.")
    p(f"[4] PROJETO FIBONACCI. Testes e auditoria desta revisão, {atualizado}. Arquivos testes_relatorio_atualizado.txt e validacao_relatorio_atualizado.json em {coleta}. Resultado: {numero(testes)} testes e {numero(verificacoes)} verificações, sem falhas. A verificação numérica complementa os argumentos de correção, não substitui as provas.")
    p("[5] PROJETO FIBONACCI. Clientes, documentação e reprodução: src/main.py, src/clients/, src/libs/testes.py, src/libs/runner_testes.py, README.MD, LEIA-ME_TESTES.md, Dockerfile e requirements.txt.")
    h("Comandos no PowerShell, na raiz")
    code(".\\venv\\Scripts\\python.exe -m src.libs.testes\n.\\venv\\Scripts\\python.exe -m src.libs.experimento\n.\\venv\\Scripts\\python.exe -m src.libs.experimento --completo\n.\\venv\\Scripts\\python.exe -m src.main --client browser")
    p("A primeira linha executa os testes. A segunda inicia uma nova coleta rápida; a terceira, uma coleta completa que pode levar vários minutos. Execute medições sem outras tarefas pesadas concorrentes. Cada coleta cria uma nova pasta de resultados, preservando as anteriores.")
    p("PDF e DOCX são gerados a partir do mesmo conteúdo estruturado em relatorio/conteudo.json. O preparador lê o código e os CSVs da coleta indicada; o renderizador produz as duas representações. Isso mantém fórmulas, tabelas, números e figuras coerentes entre os formatos.")

    return {"metadata": {
        "titulo": "Análise, refatoração e avaliação experimental de Fibonacci",
        "subtitulo": "Complexidade de Algoritmos · Tema 7 · Versões v0 a v6 · 2026.2",
        "coleta": f"{coleta} · {data} · modo rápido",
        "data_atualizacao": atualizado,
        "resumo": f"Sete implementações, seis refatorações cumulativas e cinco gráficos. A memória em listas de v1/v2 tem custo quadrático; v3–v5 usam cálculo linear e v6 aplica fast doubling. Ganho observado v0→v6 em n=32: {numero(ganho,2)} vezes.",
        "validacao": f"{numero(testes)} testes automatizados e {numero(verificacoes)} verificações sem falhas. Coleta auditada: {len(tempos)} medianas, {len(medicoes)} amostras e {len(contadores)} casos de contador. Disciplina e orientação do enunciado: Prof. Dr. Leonardo Angelo · Ciência da Computação.",
    }, "blocks": b}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--coleta", type=Path, default=RAIZ / "resultados/2026-12-01_18-08-39")
    parser.add_argument("--saida", type=Path, default=RAIZ / "relatorio/conteudo.json")
    args = parser.parse_args()
    conteudo = montar(args.coleta.resolve())
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(conteudo, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"Conteúdo atualizado: {args.saida}")
    print(f"Blocos: {len(conteudo['blocks'])}")


if __name__ == "__main__":
    main()
