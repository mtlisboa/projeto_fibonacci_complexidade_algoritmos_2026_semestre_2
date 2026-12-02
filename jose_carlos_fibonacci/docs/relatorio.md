# Análise de Complexidade de Algoritmos Clássicos — Fibonacci

| | |
| --- | --- |
| **Aluno** | José Carlos da Silva Junior |
| **Matrícula (RGM)** | 49875574 |
| **Integrantes do grupo** | Genilson Pereira, José Carlos, Matheus Lira e Matheus Henrique |
| **Instituição** | UNIPÊ — Centro Universitário de João Pessoa |
| **Curso** | Ciência da Computação |
| **Disciplina** | Análise e Complexidade de Algoritmos |
| **Professor(a)** | Prof. Dr. Leonardo Angelo |
| **Turma** | [PREENCHER: turma] |
| **Semestre** | 2026.2 |
| **Tema** | Tema 7 — Fibonacci (★☆☆) |
| **Data de entrega** | [PREENCHER: data de entrega] |

---

## Resumo

Este trabalho analisa o cálculo do n-ésimo número de Fibonacci a partir da recursão clássica
(v0), cuja contagem exata de operações primitivas é f(n) = 9·F(n+1) − 7 ∈ Θ(φⁿ). Seis
refatorações cumulativas — memoização, busca reversa na memória, acesso direto por índice,
tabulação, iteração com dois termos e Fast Doubling — reduzem a contagem em n = 1.000 de
≈ 6,33·10²⁰⁹ para 155 primitivas e levam a classe a Θ(log n). Cada versão tem a f(n) provada,
conferida por um contador instrumentado e validada por 142 testes automatizados (incluindo
1.000 entradas aleatórias contra a v0). Medições em CPython 3.12 confirmam a análise da v0
(base medida 1,621 contra φ = 1,618) e da v1 (expoente 2,09), mostram a v6 158.177× mais
rápida que a v0 em n = 30 e expõem o limite do modelo unitário: para n grande, o custo das
operações com inteiros de precisão arbitrária faz v4/v5 crescerem como n^1,9 e a v6 como n^1,6.

**Palavras-chave:** complexidade de algoritmos; notação assintótica; Fibonacci; programação
dinâmica; Fast Doubling.

---

## 1. Introdução

O objetivo é partir do código mais direto (e mais lento) para o n-ésimo número de Fibonacci,
analisá-lo com as ferramentas da disciplina (f(n), O, Ω, Θ) e refatorá-lo **seis vezes**,
provando que cada passo reduz a contagem de operações primitivas e mantém a saída, e
mostrando na prática — com tempos medidos — que a melhora aparece no computador.

Todo o código está em Python 3.12 na pasta `jose_carlos_fibonacci/` (branch
`jose-carlos-fibonacci`). Cada número deste relatório vem de execução real: contagens pelo
contador instrumentado (conferido contra a fórmula fechada por testes automatizados) e tempos
pela coleta de **02/12/2026 às 19:43 (UTC−3)**, arquivos em `results/`.

## 2. Fundamentação

**Definição.** F(0) = 0, F(1) = 1 e F(n) = F(n−1) + F(n−2) para n ≥ 2.

**Fórmula de Binet.** Com φ = (1+√5)/2 ≈ 1,618 e ψ = (1−√5)/2 ≈ −0,618 (raízes de
x² = x + 1), F(n) = (φⁿ − ψⁿ)/√5. Como |ψ| < 1, F(n) é o inteiro mais próximo de φⁿ/√5.

**Limites usados nas provas** (indução, usando φ² = φ + 1):

* F(k) ≤ φ^(k−1) para k ≥ 1 — vale para k = 1, 2 e F(k) = F(k−1)+F(k−2) ≤ φ^(k−2)+φ^(k−3) = φ^(k−3)(φ+1) = φ^(k−1).
* F(k) ≥ φ^(k−2) para k ≥ 1 — vale para k = 1 (1 ≥ φ⁻¹), k = 2 (1 ≥ 1) e o passo é idêntico.

**Notação assintótica.** f ∈ Θ(g) se existem c₁, c₂ > 0 e n₀ tais que
c₁·g(n) ≤ f(n) ≤ c₂·g(n) para todo n ≥ n₀ (O = só o limite superior, Ω = só o inferior).

**Tamanho dos números.** F(n) tem ≈ n·log₂φ ≈ 0,694·n bits (F(1.000) tem 209 dígitos;
F(100.000), 20.899). No modelo unitário somar dois números custa 1; na máquina, somar
números de m bits custa Θ(m) e multiplicar custa Θ(m^1,585) (Karatsuba, usado pelo CPython).
Essa diferença explica a principal divergência da §6.

## 3. Metodologia

### 3.1 Ambiente

| Item | Valor (de `results/ambiente.json`) |
| --- | --- |
| Processador | 13th Gen Intel® Core™ i9-13900H (20 threads) |
| Memória | 5,8 GiB visíveis à VM |
| Sistema | Ubuntu 24.04.5 LTS sobre WSL2 (kernel 6.18.58.1-microsoft-standard-WSL2) |
| Linguagem | CPython 3.12.3 (sem flags de otimização; mesmo interpretador para todas as versões) |
| Relógio | `time.perf_counter_ns` (monotônico, resolução 1 ns) |
| Data/hora | 2026-12-02T19:43:08−03:00 |

### 3.2 Modelo de custo (tabela única, usada em todas as versões)

Segue as regras da disciplina; as linhas marcadas com * são a tradução para Python decidida
neste trabalho e mantida igual em todas as versões.

| Construção | Custo |
| --- | --- |
| Atribuição `x = e` | 1 + custo(e) |
| Aritmética `+ − * << >> &` | 1 cada |
| Comparação `< <= > >= == is not` | 1 cada |
| Acesso a vetor `v[i]` (leitura ou escrita) | 1 |
| Acesso a par/matriz `v[i][j]` | 1 |
| `return e` | 1 + custo(e) |
| Chamada `g(args)` | 1 + custo dos argumentos + custo do corpo de g |
| `if c:` | custo(c); `if x & m:` = 2 (operação + teste ≠ 0) * |
| `while c:` | custo(c) por teste; o teste roda (iterações + 1) vezes |
| `for i in range(a, b):` * | 1 (inicialização) + aritmética de `b` + (b−a+1) testes + (b−a) incrementos — o mesmo que o `for` de C |
| `a, b = x, y` * | 1 por variável de destino + custo das expressões |
| `len(v)`, `n.bit_length()` * | 1 |
| `[x] * m` (alocação) * | m (uma escrita por célula) |
| `lista.append(par)` * | 1 (uma escrita no fim, custo amortizado constante) |

Cada versão tem, além de `fib(n)` (a função medida), um **espelho instrumentado**
`fib_contado(n)` que executa o mesmo algoritmo somando exatamente esses custos, e uma
**forma fechada** `f(n)`. O teste `tests/test_contador.py` confere contador = f(n) para
n = 0…299 e n = 1.000 (v0: n = 0…25).

### 3.3 Testes de correção (Etapa 3)

`python -m pytest` — **142 testes, todos passando** (≈ 15 s):

* **Básicos:** F(0…7), F(10), F(20), F(30) em todas as versões.
* **Bordas:** n = 0, 1, 2, 3; n negativo → `ValueError`; tipo inválido (`2.5`, `"10"`, `None`,
  `True`, `[5]`, `10.0`) → `TypeError`; versão desconhecida; limite da v0.
* **Equivalência:** 1.000 n aleatórios (semente 2026) em [0, 25] comparando v1…v6 com a v0;
  mais 1.000 n em [0, 1.500] (recursivas) ou [0, 5.000] (iterativas) contra a v4, que já foi
  validada contra a v0; potências de 2 e 2^L − 1 na v6 (caminhos extremos dos bits).
* **Regressão:** F(50) = 12.586.269.025, F(90) = 2.880.067.194.370.816.120 e
  F(100) = 354.224.848.179.261.915.075 (valores da OEIS A000045, digitados, não recalculados);
  F(1.000) com 209 dígitos e prefixo fixo; F(100.000) com 20.899 dígitos (v4 = v5 = v6).
* **Negativo:** uma versão sabotada (erra F(17) por 1) e uma com erro "off-by-one" precisam ser
  apontadas pelo comparador — e são.
* **Limite da v0:** a API recusa n > 35 (uma chamada passaria de alguns segundos); nos testes
  de equivalência a v0 vai até n = 25 para rodar 1.000 vezes.
* **Precisão:** Python tem inteiros de precisão arbitrária, então não há estouro (a regra
  "long long até n = 90" do anexo é de C/C++). O limite de conversão `int → str` de 4.300
  dígitos do Python 3.11+ é desativado na API para imprimir F(n) grandes.

### 3.4 Protocolo de medição (Etapa 4)

* Só `fib(n)` fica dentro do cronômetro; validação, contador e escrita de CSV ficam fora.
* **Calibração por lote:** chamadas muito rápidas são repetidas L vezes por amostra (L dobra
  até o lote durar ≥ 2 ms) e a amostra vale tempo_do_lote / L — assim a resolução do relógio
  não domina medições de centenas de nanossegundos.
* **Aquecimento:** 2 amostras descartadas; depois **7 repetições** válidas por (versão, n).
* Coletor de lixo desligado durante as amostras. Estatísticas: média, **mediana** (medida
  principal), desvio padrão amostral e mínimo.
* Versões recursivas rodam com o limite de recursão ampliado temporariamente (`_pilha.py`).
* **Faixas de n (todas com ≥ 8 tamanhos):**

| Versões | n medidos | Justificativa |
| --- | --- | --- |
| todas | 5, 10, 15, 20, 25, 30 | faixa comum: permite o ganho sobre a v0 no mesmo n |
| v0 | + 22, 24, 26, 28, 32 | Θ(φⁿ): n = 32 já leva 158 ms por chamada (9 amostras ≈ 1,5 s); cada +1 em n multiplica por φ |
| v1, v2, v3 | + 50 … 2.000 (9 valores) | recursivas: profundidade n na pilha; v1 é Θ(n²) e leva 56 ms em n = 2.000. A mesma faixa nas três permite compará-las diretamente |
| v4, v5 | + 100 … 100.000 (8 valores) | sem pilha; acima de 10⁵ o custo real das somas de inteiros grandes (Θ(n²) em bits) torna cada chamada > 0,2 s |
| v6 | + 100 … 1.000.000 (11 valores) | Θ(log n) operações; vai até 10⁶ para mostrar onde a multiplicação de inteiros grandes passa a dominar |

## 4. Implementações e análise matemática

### 4.1 v0 — recursão clássica (ponto de partida)

```python
def fib(n):
    if n <= 1:                      # 1
        return n                    # 1
    return fib(n - 1) + fib(n - 2)  # 2 subtrações + 2 chamadas + soma + return = 6
```

**Contagem linha a linha.** Folha (n ≤ 1): 1 + 1 = **2**. Nó interno: 1 + 6 = **7** mais o custo
das duas chamadas. Logo

> T(0) = T(1) = 2,  T(n) = T(n−1) + T(n−2) + 7.

**Solução exata.** Seja U(n) = T(n) + 7. Então U(n) = U(n−1) + U(n−2) com U(0) = U(1) = 9,
isto é, U(n) = 9·F(n+1). Portanto

> **f₀(n) = 9·F(n+1) − 7**  (n = 0: 2; n = 2: 11; n = 10: 794; n = 30: 12.116.414 — iguais ao contador).

Não há melhor/pior caso distintos: a entrada é só n e a execução é determinística.

**Limites rápidos (O e Ω).** Como T é crescente, T(n) ≤ 2T(n−1) + 7 ⇒ T(n) ∈ O(2ⁿ) e
T(n) ≥ 2T(n−2) ⇒ T(n) ∈ Ω(2^(n/2)) = Ω(1,414ⁿ). O valor exato fica entre os dois: φ ≈ 1,618.

**Prova de Θ(φⁿ)** com g(n) = φⁿ, c₁ = 1, c₂ = 9, n₀ = 1:

* Superior: f₀(n) = 9F(n+1) − 7 < 9F(n+1) ≤ 9φⁿ.
* Inferior: f₀(n) ≥ 9φ^(n−1) − 7 = (9/φ)φⁿ − 7 ≈ 5,562φⁿ − 7 ≥ φⁿ ⇔ 4,562φⁿ ≥ 7 ⇔ φⁿ ≥ 1,535,
  verdadeiro para n ≥ 1.

| n | c₁·φⁿ | f₀(n) | c₂·φⁿ |
| ---: | ---: | ---: | ---: |
| 1 | 1,62 | 2 | 14,56 |
| 2 | 2,62 | 11 | 23,56 |
| 3 | 4,24 | 20 | 38,12 |
| 5 | 11,09 | 65 | 99,81 |
| 10 | 122,99 | 794 | 1.106,93 |
| 15 | 1.364 | 8.876 | 12.276 |
| 20 | 15.127 | 98.507 | 136.143 |
| 25 | 167.761 | 1.092.530 | 1.509.850 |
| 30 | 1.860.500 | 12.116.414 | 16.744.500 |

![Θ da v0](../results/grafico0_theta_v0.png)

**Árvore de chamadas para n = 5** (saída de `python fib.py arvore -n 5`):

```
fib(5) = 5
├── fib(4) = 3
│   ├── fib(3) = 2
│   │   ├── fib(2) = 1
│   │   │   ├── fib(1) = 1
│   │   │   └── fib(0) = 0
│   │   └── fib(1) = 1
│   └── fib(2) = 1
│       ├── fib(1) = 1
│       └── fib(0) = 0
└── fib(3) = 2
    ├── fib(2) = 1
    │   ├── fib(1) = 1
    │   └── fib(0) = 0
    └── fib(1) = 1
```

**Chamadas repetidas.** Seja C(n, k) o número de chamadas fib(k) dentro de fib(n). Cada
chamada fib(j), j ≥ 2, gera fib(j−1) e fib(j−2), então C(n, k) = C(n, k+1) + C(n, k+2) com
C(n, n) = C(n, n−1) = 1 — a própria sequência de Fibonacci de trás para frente:

> C(n, k) = F(n − k + 1) para 1 ≤ k ≤ n,   C(n, 0) = F(n − 1).

| n \ k | 0 | 1 | 2 | 3 | 4 | 5 | 6 | total |
| --- | --: | --: | --: | --: | --: | --: | --: | --: |
| 5 | 3 | 5 | **3** | 2 | 1 | 1 | — | 15 |
| 6 | 5 | 8 | 5 | 3 | 2 | 1 | 1 | 25 |

Resposta à pista do anexo: **fib(2) é calculado 3 vezes em fib(5)**. O total de chamadas é
2F(n+1) − 1 (15 e 25) — só n+1 valores distintos são de fato necessários, e é isso que as
refatorações exploram.

**Espaço.** A árvore inteira nunca existe na memória: a recursão percorre um caminho de cada
vez. A pilha tem no máximo **n quadros** (o ramo fib(n) → fib(n−1) → … → fib(1)), cada um com
espaço constante ⇒ espaço auxiliar **Θ(n)**.

### 4.2 v1 — memoização com lista de pares (troca de estratégia nº 1)

**O que mudou:** a recursão é a mesma, mas antes de expandir fib(k) a função procura k numa
memória (lista de pares (k, F(k))) e, depois de calcular, grava o par.

```python
# antes (v0)                          # depois (v1)
def fib(n):                           def fib(n):
    if n <= 1: return n                   memo = []
    return fib(n-1) + fib(n-2)            return _fib(n, memo)

                                      def _fib(n, memo):
                                          if n <= 1: return n
                                          valor = _buscar(memo, n)
                                          if valor is not None: return valor
                                          valor = _fib(n-1, memo) + _fib(n-2, memo)
                                          memo.append((n, valor))
                                          return valor

                                      def _buscar(memo, k):        # busca sequencial do início
                                          tamanho = len(memo); i = 0
                                          while i < tamanho:
                                              if memo[i][0] == k: return memo[i][1]
                                              i += 1
                                          return None
```

**Por que a saída continua a mesma:** a memória só guarda pares (k, F(k)) calculados pela
própria recorrência; devolver o valor guardado é devolver o que a recursão recalcularia.

**Contagem.** `_buscar` que acha k na posição p (0-based): 3 + (p+1) testes + 2(p+1) + p
incrementos + 2 = **4p + 8**; que falha numa lista de s itens: 3 + (s+1) + 2s + s + 1 = **4s + 5**.
Em `_fib`: folha 2; *miss* 12 + busca; *hit* 5 + busca.

Ordem de execução: fib(n) desce fib(n) → fib(n−1) → … → fib(2) com a memória **vazia** (n−1
misses de busca 5); na volta, fib(k) chama fib(k−2), que para k ≥ 4 é *hit*: nesse instante
memo = [2, 3, …, k−1] e k−2 está na posição p = k−4. Há 6 folhas (fib(2) chama fib(1) e fib(0);
fib(3) chama fib(1)). Para n ≥ 3:

> f₁(n) = 3 + 17(n−1) + 6 + Σ (4k − 3), com k de 4 a n, = 3 + 17n − 17 + 6 + (2n² − n − 15)
>
> **f₁(n) = 2n² + 16n − 23**  (f₁(0) = f₁(1) = 5, f₁(2) = 24).

**Θ(n²):** c₁ = 2 (16n − 23 > 0 para n ≥ 2) e c₂ = 3 (n² − 16n + 23 ≥ 0 para n ≥ 15), n₀ = 15.
**Espaço:** Θ(n) (n−1 pares + pilha de profundidade n).
**Diferença em n = 1.000:** f₀ ≈ 6,33·10²⁰⁹ → f₁ = 2.015.977 (a troca muda a classe: exponencial → polinomial).

### 4.3 v2 — otimização da busca na memória (busca reversa)

**O que mudou:** só `_buscar`. Ela passa a varrer do fim para o início.

```python
# antes (v1)                              # depois (v2)
tamanho = len(memo); i = 0                i = len(memo) - 1
while i < tamanho:                        while i >= 0:
    if memo[i][0] == k: return memo[i][1]     if memo[i][0] == k: return memo[i][1]
    i += 1                                    i -= 1
return None                               return None
```

**Por que funciona:** os pares são anexados em ordem crescente de k; quando fib(k) consulta
k−2, ele é sempre o **penúltimo** item. A busca reversa o acha em 2 passos (d = 1) em vez de
k−3. **Saída igual:** a busca continua exaustiva — só declara "não achou" depois de olhar tudo —,
então devolve o mesmo resultado para qualquer conteúdo da memória.

**Contagem.** Achar a d posições do fim: 3 + (d+1) + 2(d+1) + d + 2 = 4d + 8; falhar: 4s + 5.
Todo *hit* agora custa 5 + 12 = 17 (constante). Para n ≥ 3:

> f₂(n) = 3 + 17(n−1) + 6 + 17(n−3) = **34n − 59**  (f₂(0) = f₂(1) = 5, f₂(2) = 24).

**Θ(n):** c₁ = 30 (4n ≥ 59 para n ≥ 15), c₂ = 34, n₀ = 15. **Espaço:** Θ(n).
**Diferença em n = 1.000:** 2.015.977 → 33.941 (**−1.982.036**, 59× menos). A classe muda de Θ(n²)
para Θ(n).

**Observação:** f₁(n) − f₂(n) = 2n² − 18n + 36 = **2(n−3)(n−6)**. As duas empatam em n = 3 e
n = 6, a v2 é *pior* em n = 4 e 5 (preparar `len(memo) − 1` e achar na posição d = 1 custa mais
que achar na posição p = 0) e melhor para todo n ≥ 7. O teste `test_v2_so_perde_para_v1_em_n_4_e_5`
fixa esse fato.

### 4.4 v3 — acesso direto por índice

**O que mudou:** a lista de pares vira um vetor de n+1 posições indexado pelo próprio k. A busca
desaparece: "já calculei F(k)?" é um acesso `memo[k]`.

```python
# antes (v2)                                  # depois (v3)
memo = []                                     memo = [None] * (n + 1)
valor = _buscar(memo, n)                      if memo[n] is not None:
if valor is not None: return valor                return memo[n]
...                                           ...
memo.append((n, valor))                       memo[n] = valor
```

**Saída igual:** memo[k] só recebe F(k), e `None` marca "ainda não calculado" exatamente como a
falha da busca.

**Contagem.** Preparação: soma 1 + alocação (n+1) + atribuição 1 + return/chamada 2 = n + 5.
*Miss* = 1 + 2 + 6 + 1 + 1 = 11, *hit* = 1 + 2 + 2 = 5, folha = 2. Para n ≥ 3:

> f₃(n) = (n+5) + 11(n−1) + 6 + 5(n−3) = **17n − 15**  (f₃(n) = n + 7 para n ≤ 1, f₃(2) = 22).

**Θ(n):** c₁ = 16 (n ≥ 15), c₂ = 17, n₀ = 15. **Espaço:** Θ(n) (vetor + pilha).
**Diferença em n = 1.000:** 33.941 → 16.985 (**−16.956**). Só a constante muda (34 → 17).

### 4.5 v4 — tabulação (bottom-up)

**O que mudou:** o mesmo vetor F(k), mas preenchido em ordem crescente por um laço. Somem as
chamadas, os testes "já calculado?" e a pilha.

```python
# antes (v3): recursão top-down com memo[k]     # depois (v4)
                                                if n <= 1: return n
                                                tabela = [0] * (n + 1)
                                                tabela[1] = 1
                                                for i in range(2, n + 1):
                                                    tabela[i] = tabela[i-1] + tabela[i-2]
                                                return tabela[n]
```

**Saída igual:** invariante do laço — no início da iteração i, tabela[j] = F(j) para todo j < i.
Vale para i = 2 (tabela[0] = 0, tabela[1] = 1); o corpo grava F(i−1) + F(i−2) = F(i). Ao sair,
i = n+1 e tabela[n] = F(n).

**Contagem (n ≥ 2):** teste 1 + alocação (n+3) + 1 + laço [1 + 1 + n testes + (n−1) incrementos]
+ corpo 6(n−1) + return 2 ⇒ **f₄(n) = 9n + 2** (f₄(0) = f₄(1) = 2).

**Θ(n):** c₁ = 9, c₂ = 10, n₀ = 2. **Espaço:** Θ(n) (vetor), sem pilha.
**Diferença em n = 1.000:** 16.985 → 9.002 (**−7.983**).

### 4.6 v5 — dois termos, espaço O(1)

**O que mudou:** a iteração i só lê tabela[i−1] e tabela[i−2]; o vetor vira duas variáveis.

```python
# antes (v4)                                  # depois (v5)
tabela = [0] * (n + 1); tabela[1] = 1         a, b = 0, 1
for i in range(2, n + 1):                     for _ in range(2, n + 1):
    tabela[i] = tabela[i-1] + tabela[i-2]         a, b = b, a + b
return tabela[n]                              return b
```

**Saída igual:** invariante (a, b) = (F(i−2), F(i−1)) no início da iteração i; o corpo leva a
(F(i−1), F(i)). Ao sair, b = F(n).

**Contagem (n ≥ 2):** 1 + 2 + [1 + 1 + n + (n−1)] + 3(n−1) + 1 ⇒ **f₅(n) = 5n + 2**.
**Θ(n):** c₁ = 5, c₂ = 6, n₀ = 2. **Espaço:** Θ(1) variáveis (em bits, F(n) ocupa Θ(n)).
**Diferença em n = 1.000:** 9.002 → 5.002 (**−4.000**).

### 4.7 v6 — Fast Doubling (troca de estratégia nº 2)

**O que mudou:** mantém o par (a, b) = (F(k), F(k+1)) da v5, mas em vez de avançar k → k+1, **dobra**
k, lendo os bits de n do mais para o menos significativo.

```python
# antes (v5)                         # depois (v6)
a, b = 0, 1                          a, b = 0, 1
for _ in range(2, n + 1):            mascara = 1 << (n.bit_length() - 1)
    a, b = b, a + b                  while mascara > 0:
return b                                 c = a * (2 * b - a)        # F(2k)
                                         d = a * a + b * b          # F(2k+1)
                                         if n & mascara: a, b = d, c + d   # k ← 2k+1
                                         else:           a, b = c, d       # k ← 2k
                                         mascara >>= 1
                                     return a
```

**Identidades.** Com Q = [[1,1],[1,0]], por indução Qᵏ = [[F(k+1), F(k)], [F(k), F(k−1)]].
De Q²ᵏ = (Qᵏ)²: F(2k) = F(k)·(F(k+1) + F(k−1)) = **F(k)·(2F(k+1) − F(k))** e
**F(2k+1) = F(k+1)² + F(k)²**. Ainda F(2k+2) = F(2k) + F(2k+1).

**Correção (invariante):** depois de processar os j primeiros bits de n, que formam o número p,
(a, b) = (F(p), F(p+1)). Vale antes do laço (p = 0). Ler o bit β leva p a 2p + β: com β = 0,
(F(2p), F(2p+1)) = (c, d); com β = 1, (F(2p+1), F(2p+2)) = (d, c + d). Após os L bits, p = n e a = F(n).

**Contagem.** L = ⌊log₂ n⌋ + 1 bits, s = quantidade de bits 1. Preparação 1 + 2 + 4; o laço testa
L+1 vezes; cada iteração custa 4 + 4 + 2 + 1 = 11 mais 3 (bit 1) ou 2 (bit 0); return 1:

> **f₆(n) = 14L + 9 + s**  (n ≥ 2). Pior caso, n = 2ᴸ − 1 (s = L): **15L + 9**; melhor, n = 2ᴸ⁻¹: 14L + 10.

**Θ(log n):** 14·log₂ n ≤ 14L + 10 ≤ f₆(n) ≤ 15L + 9 ≤ 15 log₂ n + 24 ≤ 39·log₂ n para n ≥ 2
(c₁ = 14, c₂ = 39, n₀ = 2, base 2). **Espaço:** Θ(1) variáveis.
**Diferença em n = 1.000** (1.000 = 1111101000₂, L = 10, s = 6): 5.002 → 155 (**−4.847**).

**Justificativa da troca de estratégia:** a v5 já é ótima entre os métodos que avançam k de 1 em
1 (precisa de n−1 somas). Para cair abaixo de Θ(n) é preciso saltar índices — daí a dobra.
As outras quatro refatorações (v2–v5) são melhorias do próprio algoritmo de programação
dinâmica (busca, estrutura de dados, ordem de cálculo, variáveis locais), cumprindo a regra
"pelo menos 4 das 6".

### 4.8 Tabela de evolução

| Versão | O que mudou | f(n) (n ≥ 3) | Classe (tempo) | Espaço | f(1.000) |
| --- | --- | --- | --- | --- | ---: |
| v0 | recursão clássica | 9·F(n+1) − 7 | Θ(φⁿ) | Θ(n) pilha | ≈ 6,33·10²⁰⁹ |
| v1 | memoização, lista de pares, busca do início | 2n² + 16n − 23 | Θ(n²) | Θ(n) | 2.015.977 |
| v2 | busca reversa (localidade) | 34n − 59 | Θ(n) | Θ(n) | 33.941 |
| v3 | acesso direto memo[k] | 17n − 15 | Θ(n) | Θ(n) | 16.985 |
| v4 | tabulação, sem recursão | 9n + 2 | Θ(n) | Θ(n) | 9.002 |
| v5 | dois termos | 5n + 2 | Θ(n) | Θ(1) | 5.002 |
| v6 | Fast Doubling | 14L + 9 + s (pior 15L + 9) | Θ(log n) | Θ(1) | 155 |

## 5. Resultados experimentais

Todos os números abaixo vêm de `results/medicoes.csv`, `ganho.csv` e `ajuste.csv`
(mediana de 7 repetições; formato dos CSVs no README). O contador conferiu com f(n) em todos os
pontos medidos (v0 até n = 25, as demais em todos os n) — o experimento aborta se divergir.

### 5.1 Tempos medianos em pontos-chave

| n | v0 | v1 | v2 | v3 | v4 | v5 | v6 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 30 | 60,13 ms | 11,93 µs | 6,40 µs | 2,28 µs | 1,13 µs | 0,48 µs | 0,38 µs |
| 1.000 | — | 12,85 ms | 439 µs | 208 µs | 52,5 µs | 25,8 µs | 1,48 µs |
| 2.000 | — | 56,19 ms | 821 µs | 396 µs | 129 µs | 61,5 µs | 2,58 µs |
| 100.000 | — | — | — | — | 171,3 ms | 53,7 ms | 0,96 ms |
| 1.000.000 | — | — | — | — | — | — | 39,3 ms |

**Ganho total (maior n comum à v0 e à v6, n = 30): a v6 foi 158.177× mais rápida que a v0**
(60,13 ms → 0,38 µs). Demais ganhos em n = 30: v1 5.040×, v2 9.396×, v3 26.410×, v4 53.187×,
v5 126.502×.

### 5.2 Gráficos (gerados por `experiments/graficos.py`, sem edição manual)

![Tempo por versão](../results/grafico1_tempo_por_versao.png)

![Operações primitivas](../results/grafico2_primitivas.png)

![Crescimento assintótico e razão tempo/f(n)](../results/grafico3_crescimento_assintotico.png)

![Recursivas × iterativas](../results/grafico4_recursivas_vs_iterativas.png)

![Ganho sobre a v0](../results/grafico5_ganho_speedup.png)

### 5.3 Teórico × experimental

Ajuste t(n) ≈ k·f(n) por mínimos quadrados pela origem (n ≥ 100; v0: n ≥ 15), razão t/f(n) no
menor e no maior n e inclinação de log t × log n:

| Versão | faixa | k (ns/primitiva) | R² | t/f no menor n | t/f no maior n | inclinação log-log | esperado (modelo unitário) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| v0 | 15–32 | 4,97 | 0,99994 | 4,47 | 4,98 | base medida **1,621** | base φ = 1,618 |
| v1 | 100–2.000 | 6,94 | 0,9993 | 5,01 | 7,00 | **2,09** | 2 |
| v2 | 100–2.000 | 12,45 | 0,9966 | 7,56 | 12,09 | 1,15 | 1 |
| v3 | 100–2.000 | 11,64 | 0,9965 | 4,48 | 11,64 | 1,29 | 1 |
| v4 | 100–100.000 | 168,0 | 0,92 | 3,57 | 190,3 | 1,60 (1,95 entre 10⁴ e 10⁵) | 1 |
| v5 | 100–100.000 | 94,6 | 0,92 | 3,31 | 107,3 | 1,52 (1,89 entre 10⁴ e 10⁵) | 1 |
| v6 | 100–10⁶ | — | 0,13 | 5,60 | 132.745 | 1,31 (1,61 entre 10⁵ e 10⁶) | ≈ 0 (log n) |

Leitura: **v0 e v1 confirmam a análise** — a razão t/f(n) fica praticamente parada (4,5–5,0 e
5,0–7,0 ns por primitiva) e a base/expoente medidos batem com φ e 2. Nas demais a razão cresce;
a próxima seção explica por quê.

## 6. Discussão: onde a medição e a teoria discordaram

1. **Inteiros grandes (v4, v5, v6) — a divergência principal.** O modelo unitário cobra 1 por
   soma ou multiplicação, mas F(n) tem ≈ 0,694n bits. Na v5, a k-ésima soma custa Θ(k) operações
   de palavra, então o custo real é Σ Θ(k) = **Θ(n²)**: a inclinação medida entre n = 10⁴ e 10⁵
   é 1,89 (v5) e 1,95 (v4), muito mais perto de 2 que de 1. Na v6, o custo é dominado pelas
   últimas multiplicações de números com ~0,694n bits; o CPython usa Karatsuba (Θ(m^1,585)), e a
   inclinação medida entre 10⁵ e 10⁶ foi **1,61**. Por isso t/f(n) da v6 sobe de 5,6 para 132.745
   ns por "primitiva": o "1" da multiplicação deixou de ser constante. A análise não está errada —
   ela conta operações aritméticas; o que muda é o custo de cada uma. Mesmo assim, a ordem das
   versões é mantida: em n = 10⁵ a v6 é 56× mais rápida que a v5.
2. **Nem toda primitiva custa o mesmo.** A constante k varia de ≈ 3 (v5) a ≈ 12 ns (v2, v3).
   Em CPython, uma chamada de função custa dezenas de vezes mais que uma comparação, e as versões
   recursivas têm proporção maior de chamadas. Por isso a v2 executa 118× menos primitivas que a v1 em
   n = 2.000, mas é "só" 68× mais rápida, enquanto entre v3 e v4 (que elimina
   chamadas) o ganho medido (≈ 3,1×) é maior que a razão das contagens (≈ 1,9×).
3. **v5 × v6 em n pequeno.** A v6 já executa menos primitivas a partir de n ≈ 16 (f₅(16) = 82,
   f₆(16) = 80), mas a v5 foi mais rápida até n = 20 (278 ns × 288 ns): multiplicações e o laço
   `while` com máscara custam mais que a soma da v5. A v6 passa a vencer a partir de n = 25 (329 ns × 350 ns).
4. **Memoização em n muito pequeno.** Em n = 5 a v1 e a v2 foram ~20% *mais lentas* que a v0
   (ganho 0,79–0,81). Aqui teoria e prática concordam: f₁(5) = 107 > f₀(5) = 65 — o custo de
   montar a memória só se paga quando há recomputação suficiente.
5. **v2 contra v1 em n = 4, 5.** A teoria prevê a v2 pior em n = 4, 5; em n = 5 os tempos
   ficaram empatados (657 ns × 646 ns), dentro do ruído (desvio ≈ 15–36 ns).
6. **Degrau na razão t/f de v2 e v3 entre n = 100 e n = 400** (≈ 4,5 → ≈ 12 ns/primitiva). Não
   foi isolado neste trabalho. **Hipóteses** (não verificadas): (a) a partir de n = 45 os F(k)
   deixam de caber em um "dígito" de 30 bits do CPython e cada soma passa a alocar um objeto
   maior; (b) a pilha profunda (centenas de quadros) passa a sair da cache L1/L2. Um experimento
   para separar as duas: medir a v3 calculando F(n) mod 2³⁰ (números pequenos, mesma
   profundidade).
7. **Ruído.** O desvio padrão relativo ficou abaixo de ~10% na maioria dos pontos; os maiores
   aparecem em tempos < 5 µs e em n = 10 da v0 (66%), em que interrupções do sistema (WSL2)
   pesam mais. A mediana foi usada justamente para não ser afetada por essas amostras.

## 7. Conclusão

* **Refatoração que mais rendeu: v1 (memoização).** Foi a única que tirou o algoritmo da classe
  exponencial: em n = 1.000 a contagem cai de ≈ 6,33·10²⁰⁹ para 2,0·10⁶ primitivas, e em n = 30 o
  tempo caiu 5.040×. O motivo é a §4.1: a v0 faz 2F(n+1) − 1 chamadas para apenas n + 1 valores
  distintos.
* **Mudaram a classe:** v1 (Θ(φⁿ) → Θ(n²)), **v2** (Θ(n²) → Θ(n), só mudando a direção da busca —
  59× menos primitivas em n = 1.000) e v6 (Θ(n) → Θ(log n)). **Só constantes:** v3 (34n → 17n),
  v4 (17n → 9n, e elimina a pilha) e v5 (9n → 5n, e o espaço cai para Θ(1)).
* **Na prática**, a v6 foi 158.177× mais rápida que a v0 em n = 30 e calculou F(10⁶) (208.988
  dígitos) em 39 ms.
* **Limite do modelo:** para n grande, a hipótese "aritmética custa 1" deixa de valer; o custo
  real das somas e multiplicações de inteiros grandes aparece nos gráficos 1 e 3a (inclinações
  ≈ 1,9 para v4/v5 e ≈ 1,6 para v6). Uma análise completa para n grande deve usar o modelo de
  bits: Θ(n²) para v4/v5 e Θ(M(n)) para a v6, em que M(n) é o custo de multiplicar números de n
  bits.

## 8. Referências

1. CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. *Introduction to Algorithms*. 3. ed.
   MIT Press, 2009. Cap. 3 (notação assintótica), cap. 4 (recorrências), cap. 15 (programação dinâmica).
2. GRAHAM, R. L.; KNUTH, D. E.; PATASHNIK, O. *Concrete Mathematics*. 2. ed. Addison-Wesley, 1994.
   §6.6 (números de Fibonacci, identidades e forma matricial).
3. KNUTH, D. E. *The Art of Computer Programming*, v. 1. 3. ed. Addison-Wesley, 1997. §1.2.8.
4. KARATSUBA, A.; OFMAN, Y. Multiplication of multidigit numbers on automata. *Soviet Physics
   Doklady*, v. 7, p. 595–596, 1963.
5. OEIS Foundation. *A000045 — Fibonacci numbers*. https://oeis.org/A000045.
6. Python Software Foundation. *Documentação do Python 3.12*: `time.perf_counter_ns`,
   `sys.setrecursionlimit`, `sys.set_int_max_str_digits`. https://docs.python.org/3.12/.
7. Enunciado do projeto "Análise de Complexidade de Algoritmos Clássicos", Anexo — Tema 7,
   disciplina Análise e Complexidade de Algoritmos, UNIPÊ, 2026.2.
8. Repositório de referência da turma: github.com/mtlisboa/projeto_fibonacci_complexidade_algoritmos_2026_semestre_2
   (consultado para requisitos e estrutura; código e texto deste relatório são próprios).
