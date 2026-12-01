# Pontos para discutir com o grupo

> Histórico anterior à adequação do experimento ao PDF. Para comandos,
> fórmulas e decisões atuais, consulte [README.MD](README.MD). A v1 e a v2
> agora usam memoização; a v3 foi preservada. A v6 usa divisão/resto/comparação
> (19L+P+8, limite 20L+8); a RAM é detectada automaticamente. Os tempos e ganhos
> abaixo são da execução antiga. Os resultados atuais ficam em `resultados/`.

Branch `genilson_versoes`, feito a partir do commit `e092b6d` ("fix: correção da contagem").
O que já foi feito está em `LEIA-ME_TESTES.md`. Aqui ficam só as decisões e o que ainda falta.

## 1. Decisões (precisam do grupo)

- [ ] **Memoização entra como versão?** Memoização é programação dinâmica, ou seja, **troca de estratégia**. O projeto permite no máximo 2, e o plano atual já usa as duas: v3 (iterativo com vetor) e v6 (fast doubling).
  - Opção A: a memoização entra **no lugar da v3**, e a v4 parte dela (trocando a memória por 2 variáveis).
  - Opção B: fica a v3 do plano, e a memoização aparece só como **comparação** no relatório.
- [ ] **A v2 conta como melhoria do próprio algoritmo?** Ela usa F(n) = 2·F(n−2) + F(n−3): a mesma recursão, só com uma identidade algébrica. Se o grupo (ou o professor) achar que é troca de estratégia, passam a ser 3 trocas e a v2 precisa ser substituída.
- [ ] **Custo do `&` na v6** (`if n & bit:`). O `&` não está na lista de primitivas do professor, então o custo tem que ser escolhido e explicado no relatório. Nenhuma opção muda a classe, Θ(log n).
  - **1** (usado hoje): o `&` conta como uma operação aritmética e o `if` usa o resultado direto. f(n) = 17L + P + 8.
  - **2**: o `&` conta 1, mais 1 pela comparação implícita com zero (`(n & bit) != 0`). f(n) = 18L + P + 8.
  - **3**: trocar a linha por `if (n // bit) % 2 == 1:`, que só usa primitivas da lista. f(n) = 19L + P + 8.
- [ ] **Estilo do código.** Hoje há dois estilos no projeto:
  - arquivos do Matheus: `n:int`, `if (n <= 1):`, `return n;`, contador global somado antes do `return`;
  - pasta `versoes/`: `n: int`, `if n <= 1:`, `return n` sem `;`, contador global somado logo depois de cada linha (as 7 versões já seguem o mesmo padrão entre si).
  - Decidir se fica assim ou se tudo segue um padrão só.
- [ ] **Contagem da memoização na versão nova do Matheus.** Os 816 (`memoria_1`, n = 30) do print dele vêm da contagem nova com `len(memoria_1)`, que modela uma busca sequencial. Só que a memória é um `dict`, e o `in` num `dict` é instantâneo: o contador cresce como n², mas o tempo medido cresce como n. Se a ideia for a "memoização sequencial" da tabela dele, a busca precisa ser numa lista, de verdade, um por um.
- [ ] **`tamanho_do_array_1` no código local do Matheus.** A variável é usada com `global`, mas precisa ser criada no topo do arquivo (senão dá `NameError`), e a memória e o tamanho precisam ser zerados a cada chamada (senão a 2ª chamada mostra os valores da 1ª).

## 2. Decisões já tomadas neste branch (podem ser revistas)

- **Entradas válidas: n ≥ 0.** Para n negativo, a v5 e a v6 dão resultado diferente da v0 (ex.: n = −1 → v0 dá −1, v5 dá 1, v6 dá 0). Mas F(n) só é definido para n ≥ 0, e o −1 da v0 também não é um número de Fibonacci. Por isso o domínio fica n ≥ 0 (o projeto pede até n = 90), e a v5 continua sem o `if n <= 1`. Escrever isso no relatório, na parte dos testes.
- **Criar a lista da v3 custa n + 1.** O `f = [0] * (n + 1)` escreve n + 1 zeros, então passou a contar 1 por posição (a regra pede que funções de biblioteca tenham "um custo explicado"). A f(n) da v3 foi de 9n para **10n + 1**. A classe continua Θ(n), e a v4 continua menor (4.001 primitivas a menos em n = 1.000).
- **O contador soma em blocos** (`contagem += 7`, `contagem += 2`) em vez de somar 1 a cada primitiva. O total é o mesmo, e cada bloco fica logo depois da linha que ele conta. Frase sugerida para o relatório: "cada `contagem += k` soma as k primitivas da linha imediatamente anterior, conforme a contagem linha por linha da seção de cada versão".
- **Acima de n = 25, o teste compara com a v3, e não com a v0.** A v0 é lenta demais para 1.000 sorteios em n grande. A v3 foi validada contra a v0 antes (bordas + 1.000 sorteios de 0 a 25), então serve de referência. Explicar isso no relatório.

## 3. Pontos para o relatório

- **Melhor caso = pior caso.** No Fibonacci o custo só depende de n (não há vetor nem condição que pare antes), então não existe um melhor caso diferente. O enunciado pede para dizer isso.
- **A f(n) diminui a partir de um n₀, e não para todo n.** Em n = 1.000 todas diminuem, mas para n pequeno algumas custam mais que a anterior: a v3 custa mais que a v2 até n = 8, a v5 mais que a v4 até n = 2, e a v6 mais que a v5 até n = 35 (no pior caso). Dizer no relatório que a melhora vale para n ≥ n₀.
- **Primitivas a menos em n = 1.000** (o `teste_equivalencia.py` mostra na tabela): v0→v1: 1,7 × 10²⁰⁹; v1→v2: 4,6 × 10²⁰⁹; v2→v3: 1,1 × 10¹²³; v3→v4: 4.001; v4→v5: 2.991; v5→v6: 2.821.

- **A v6 só ganha da v5 a partir de n ≈ 33.** Pelas primitivas: em n = 32, v5 = 105 e v6 = 111; em n = 40, v5 = 129 e v6 = 112. A medição confirmou o cruzamento no mesmo lugar (n = 32: 0,904 µs × 0,927 µs; n = 40: 1,147 µs × 0,961 µs). Vale explicar na conclusão que "f(1.000) menor" não quer dizer "menor para todo n".
- **Ganho total em n = 32:** v6 foi cerca de 394 mil vezes mais rápida que a v0, contra 273 mil vezes menos primitivas na teoria. A diferença vem do custo de chamar função em Python (cerca de 11,5 ns por primitiva nas recursivas, contra cerca de 9 ns nas iterativas).
- **A razão tempo ÷ f(n) da v5 sobe com o n:** acima de cerca de 2³⁰ o Python guarda os inteiros em mais de um "pedaço" e a soma fica mais cara. É um caso de teoria × medição para a Etapa 5.
- As constantes batem bem: v0/v1 medido 1,36 (teoria 1,37); v1/v2 medido 359 (teoria 350).

## 4. Ainda falta fazer

### Para a entrega
- [ ] Rodar `python experimento.py --completo` (recursivas até n = 40, como o projeto sugere) para os resultados finais. **Os arquivos atuais da pasta `resultados/` estão desatualizados** (foram gerados até n = 32 e com a f(n) antiga da v3).
- [ ] Anotar a **memória RAM** em `resultados/maquina.txt`.
- [ ] **Relatório em PDF** com as 5 etapas, nesta ordem: análise da v0, uma seção por versão (antes/depois, justificativa, f(n), classe), testes de correção, experimento (tabelas e gráficos) e conclusão.
- [ ] **README** dizendo como rodar cada parte (o `LEIA-ME_TESTES.md` pode servir de base).
- [ ] **Apresentação** de até 10 minutos: a v0, as duas refatorações que mais renderam (v3 e v6) e o gráfico de tempo. Todo mundo precisa saber explicar qualquer versão.

### Correções que ainda estão nos arquivos do Matheus
(Não foram feitas neste branch para não dar conflito com o que ele está mudando no código dele.)
- [ ] `if __name__ == "__main__":` em `atividade_fib.py` e `versao_lira.py`. Sem isso, importar o arquivo já roda tudo.
- [ ] `libs/grafic.py`: o eixo x é o índice do vetor, e não o n, e com `logaritmico=False` os dados são normalizados entre 0 e 1. (O `experimento.py` gera os gráficos sem usar esse arquivo.)
- [ ] `range(40)` em `atividade_fib.py` vai de 0 a 39; o 40 fica de fora.
- [ ] O texto "contagem de chamadas" nos `print` do `versao_lira.py` agora mostra primitivas, e não chamadas.
- [ ] Em `atividade_fib.py`, linha 76, `print(f"fib({i}) = {contagem}")` mostra a contagem como se fosse o resultado (ex.: "fib(39) = 921007388", mas F(39) = 63.245.986). Trocar para algo como `T({i}) = {contagem}`.

### Organização (sem urgência)
- [ ] `requirements.txt` em UTF-8 (hoje está em UTF-16, gerado pelo PowerShell).
- [ ] Imports e funções não usados (`buscar_na_arvore`, `fibonacci_arvore`, `exibir_grafico` no `versao_lira.py` etc.).
- [ ] `array: int = []` → `array: list[int] = []`.
- [ ] Nome `fib_registrado_three` ("three" → "tree").
- [ ] `largura_terminal` não usado na linha 5 de `libs/arvore_estructure.py`.
