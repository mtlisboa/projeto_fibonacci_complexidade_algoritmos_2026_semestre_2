# Fibonacci — análise de complexidade (v0 → v6)

**Aluno:** José Carlos da Silva Junior · **Matrícula (RGM):** 49875574
**Integrantes do grupo:** Genilson Pereira, José Carlos, Matheus Lira e Matheus Henrique
**UNIPÊ — Centro Universitário de João Pessoa** · Ciência da Computação
**Disciplina:** Análise e Complexidade de Algoritmos · **Professor(a):** Prof. Dr. Leonardo Angelo · **Semestre:** 2026.2
**Projeto:** Análise de Complexidade de Algoritmos Clássicos — Tema 7, Fibonacci

## Objetivo

Partir da recursão clássica `fib(n) = fib(n−1) + fib(n−2)` (v0), analisá-la com f(n), O, Ω e Θ,
e refatorá-la seis vezes — cada versão com menos operações primitivas, a mesma saída, prova
matemática da classe e medição real de tempo.

| Versão | Estratégia | f(n) (n ≥ 3) | Tempo | Espaço | f(1.000) |
| --- | --- | --- | --- | --- | ---: |
| v0 | recursão clássica | 9·F(n+1) − 7 | Θ(φⁿ) | Θ(n) pilha | ≈ 6,33·10²⁰⁹ |
| v1 | memoização (lista de pares, busca do início) | 2n² + 16n − 23 | Θ(n²) | Θ(n) | 2.015.977 |
| v2 | busca reversa na memória | 34n − 59 | Θ(n) | Θ(n) | 33.941 |
| v3 | acesso direto por índice | 17n − 15 | Θ(n) | Θ(n) | 16.985 |
| v4 | tabulação bottom-up | 9n + 2 | Θ(n) | Θ(n) | 9.002 |
| v5 | dois termos | 5n + 2 | Θ(n) | Θ(1) | 5.002 |
| v6 | Fast Doubling | 14L + 9 + s (L = bits, s = bits 1) | Θ(log n) | Θ(1) | 155 |

**Resultado principal (coleta real de 02/12/2026):** em n = 30, a v6 foi **158.177× mais rápida**
que a v0 (60,13 ms → 0,38 µs); a v6 calcula F(10⁶) em 39 ms.

## Instalação

Requer Python ≥ 3.10 (testado com CPython 3.12.3 no Ubuntu 24.04/WSL2). Todos os comandos
rodam **dentro desta pasta** (`jose_carlos_fibonacci/`).

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

```bash
pip install -r requirements.txt
```

## Uso (interface de linha de comando)

```bash
python fib.py --help                       # ajuda geral (cada comando também tem --help)
python fib.py versoes                      # tabela das versões, classes e limites de n
python fib.py calcular -v v6 -n 1000       # F(n), tempo da chamada e primitivas (confere com f(n))
python fib.py calcular -v v5 -n 100000 --sem-contagem --completo   # todos os dígitos
python fib.py comparar -n 30               # todas as versões para o mesmo n
python fib.py comparar -n 500 -v v3 v5 v6  # só algumas versões
python fib.py arvore -n 5                  # árvore de chamadas da v0 + chamadas repetidas
python fib.py testes                       # roda o pytest (opções extras vão para o pytest)
python fib.py experimento                  # coleta padrão (alguns minutos) + CSVs + gráficos
python fib.py experimento --rapido         # 8 tamanhos por versão, para conferência
python fib.py graficos                     # regera os gráficos a partir dos CSVs existentes
```

Erros de entrada (n negativo, não inteiro, versão inexistente, n acima do limite da versão)
geram mensagem clara e código de saída ≠ 0. Limites: v0 ≤ 35, v1–v3 ≤ 3.000 (recursão),
v4–v5 ≤ 10⁶, v6 ≤ 10⁸ (`--forcar` ignora o limite).

## Testes

```bash
python -m pytest
```

142 testes: valores conhecidos, bordas (n = 0, negativo, tipo inválido, n grande com 20.899
dígitos), equivalência (1.000 n aleatórios contra a v0 e 1.000 contra a v4), teste negativo
(versão sabotada precisa ser detectada), regressão (F(50), F(90), F(100), F(1.000)), contador =
f(n) em todas as versões e fumaça da CLI.

## Como reproduzir os resultados

```bash
python -m experiments.experimento          # mede e grava results/*.csv e results/*.png
```

```bash
python docs/exportar_pdf.py                # regenera docs/relatorio.pdf e docs/relatorio.docx
```

Para medições estáveis: rode com a máquina ociosa e na tomada. Os tempos variam entre
máquinas; as contagens de primitivas são exatas e não variam.

### Arquivos de resultado (`results/`)

| Arquivo | Colunas |
| --- | --- |
| `medicoes.csv` | `versao, n, repeticoes, lacos_por_amostra, media_ns, mediana_ns, desvio_ns, min_ns, f_n, primitivas_contadas, ns_por_primitiva` — tempos por chamada em ns; `primitivas_contadas` vazio só para v0 com n > 25 |
| `ganho.csv` | `versao, n, mediana_v0_ns, mediana_versao_ns, ganho` — ganho = mediana(v0) ÷ mediana(versão) |
| `ajuste.csv` | `versao, n_min, n_max, k_ns_por_primitiva, r2, razao_n_min, razao_n_max, variacao_razao, expoente_loglog, base_exponencial` — ajuste t ≈ k·f(n) |
| `theta_v0.csv` | `n, c1_g, f_n, c2_g` — tabela c₁·φⁿ ≤ f(n) ≤ c₂·φⁿ |
| `ambiente.json` | SO, CPU, RAM, versão do Python, relógio, data/hora, protocolo |
| `grafico0…5_*.png` | Θ da v0; 1 tempo por versão; 2 primitivas; 3 crescimento assintótico e tempo÷f(n); 4 recursivas × iterativas; 5 ganho sobre a v0 |

## Estrutura

```
jose_carlos_fibonacci/
├── fib.py                  # interface de linha de comando
├── src/
│   ├── api.py              # validação de entrada, limites, execução com tempo e contagem
│   └── versoes/v0.py … v6.py  # fib(n), fib_contado(n) e a forma fechada f(n) de cada versão
├── tests/                  # pytest: básicos, equivalência, contador, CLI
├── experiments/
│   ├── experimento.py      # protocolo de medição, CSVs e ambiente
│   └── graficos.py         # gráficos gerados a partir dos CSVs
├── results/                # CSVs, ambiente.json e PNGs da coleta real
├── docs/
│   ├── fase0_analise.md    # análise do repositório de referência (antes de codar)
│   ├── relatorio.md        # relatório acadêmico
│   ├── relatorio.pdf       # exportação do relatório (PDF)
│   ├── relatorio.docx      # exportação editável (Word)
│   └── exportar_pdf.py
└── requirements.txt
```

Este projeto fica numa pasta própria na branch `jose-carlos-fibonacci`; nenhum arquivo do
repositório original foi alterado.
