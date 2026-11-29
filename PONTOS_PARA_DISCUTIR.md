# Pontos para discutir com o grupo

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
- [ ] **Contagem da memoização na versão nova do Matheus.** No print com n = 30, a tela mostrava `memoria_1` = 816 e `memoria_2` = 642. Não bate nem com a contagem antiga com `__len__()` (757 e 581) nem com a corrigida deste branch (471 e 409). Ver no código dele o que está sendo contado.

## 2. Pontos para o relatório (já confirmados no experimento)

- **A v6 só ganha da v5 a partir de n ≈ 33.** Pelas primitivas: em n = 32, v5 = 105 e v6 = 111; em n = 40, v5 = 129 e v6 = 112. A medição confirmou o cruzamento no mesmo lugar (n = 32: 0,904 µs × 0,927 µs; n = 40: 1,147 µs × 0,961 µs). Vale explicar na conclusão que "f(1.000) menor" não quer dizer "menor para todo n".
- **Ganho total em n = 32:** v6 foi cerca de 394 mil vezes mais rápida que a v0, contra 273 mil vezes menos primitivas na teoria. A diferença vem do custo de chamar função em Python (cerca de 11,5 ns por primitiva nas recursivas, contra cerca de 9 ns nas iterativas).
- **A razão tempo ÷ f(n) da v5 sobe com o n:** acima de cerca de 2³⁰ o Python guarda os inteiros em mais de um "pedaço" e a soma fica mais cara. É um caso de teoria × medição para a Etapa 5.
- As constantes batem bem: v0/v1 medido 1,36 (teoria 1,37); v1/v2 medido 359 (teoria 350).

## 3. Ainda falta fazer

### Para a entrega
- [ ] Rodar `python experimento.py --completo` (recursivas até n = 40, como o projeto sugere) para os resultados finais.
- [ ] Anotar a **memória RAM** em `resultados/maquina.txt`.
- [ ] **Relatório em PDF** com as 5 etapas, nesta ordem: análise da v0, uma seção por versão (antes/depois, justificativa, f(n), classe), testes de correção, experimento (tabelas e gráficos) e conclusão.
- [ ] **README** dizendo como rodar cada parte (o `LEIA-ME_TESTES.md` pode servir de base).
- [ ] **Apresentação** de até 10 minutos: a v0, as duas refatorações que mais renderam (v3 e v6) e o gráfico de tempo. Todo mundo precisa saber explicar qualquer versão.

### Correções que ainda estão nos arquivos do Matheus
- [ ] `if __name__ == "__main__":` em `atividade_fib.py` e `versao_lira.py`. Sem isso, importar o arquivo já roda tudo.
- [ ] `libs/grafic.py`: o eixo x é o índice do vetor, e não o n, e com `logaritmico=False` os dados são normalizados entre 0 e 1. (O `experimento.py` gera os gráficos sem usar esse arquivo.)
- [ ] `range(40)` em `atividade_fib.py` vai de 0 a 39; o 40 fica de fora.
- [ ] O texto "contagem de chamadas" nos `print` agora mostra primitivas, e não chamadas.

### Organização (sem urgência)
- [ ] `requirements.txt` em UTF-8 (hoje está em UTF-16, gerado pelo PowerShell).
- [ ] Imports e funções não usados (`buscar_na_arvore`, `fibonacci_arvore`, `exibir_grafico` no `versao_lira.py` etc.).
- [ ] `array: int = []` → `array: list[int] = []`.
- [ ] Nome `fib_registrado_three` ("three" → "tree").
- [ ] `largura_terminal` não usado na linha 5 de `libs/arvore_estructure.py`.
