# Resumo para Genilson

## Principal atualização: v1 e v2 com memória

**v1 e v2 usam memoização com busca linear em lista de pares, com custo Θ(n²).**

- **v1:** guarda os termos `F(n−1)` e `F(n−2)` em uma lista; consulta e recuperação fazem buscas separadas.
- **v2:** guarda a posição retornada pela busca e a reutiliza, eliminando a busca redundante da v1.
- **v3 preservada:** mantém o vetor iterativo, o contador e a fórmula do código de Genilson. Ela elimina a recursão e as buscas lineares das etapas anteriores.

| Versão | f(n), para n ≥ 3 | f(1.000) |
| --- | --- | --- |
| v1 | 4n² + 27n − 33 | 4.026.967 |
| v2 | 2n² + 26n − 17 | 2.025.983 |
| v3 | 10n + 1 | 10.001 |

Para `n=0` e `n=1`, as três custam 2 primitivas. Para `n=2`, v1 custa 45 e v2 custa 47. O cache de v1/v2 é recriado a cada chamada; `fib` não imprime nem altera o contador. A instrumentação fica em `contar`.

Referência histórica da reorganização: **`6404c8d`** até **`7cf033f`**. A implementação atual substitui os dicionários dessa etapa por listas com busca linear.

## Como rodar

Execute na raiz, no PowerShell. Use Python 3.11; se ainda não houver ambiente virtual, crie com `python -m venv venv`.

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt

# Hub web
.\venv\Scripts\python.exe -m src.main --client browser

# Menu de terminal
.\venv\Scripts\python.exe -m src.main --client terminal

# Equivalência e suíte automatizada
.\venv\Scripts\python.exe -m src.libs.testes

# Coleta completa: v0 até 40; demais versões até 90
.\venv\Scripts\python.exe -m src.libs.experimento --completo
```

**Alternativa com Docker:** inicie o Docker Desktop com containers Linux e execute:

```powershell
docker compose up --build
```

Acesse **http://127.0.0.1:8501**. A porta fica restrita ao próprio computador e o volume `fibonacci-resultados` preserva as coletas. Encerre com Ctrl+C.

Os testes também estão na opção **3** do terminal e no botão **Executar testes** do hub.

## Outras mudanças desde o commit de Genilson

- **Organização:** algoritmos em `src/versoes/`, serviços em `src/libs/` e testes em `tests/`. `src/main.py` escolhe o cliente. `browser.py` e `clients/web/` compõem o mesmo cliente web.
- **Hub Streamlit:** simulação parametrizada, PDF, execução de testes e comparação v0–v6; navegação lateral estilizada e temas claro/escuro.
- **Experimento:** calibração por lotes, mediana de cinco repetições, amostras brutas, preservação do GC e conferência de 576 casos de contador antes de medir.
- **Resultados e gráficos:** pastas por data/hora de Fortaleza, sem sobrescrever execuções; eixos com o n real, unidades explícitas e ampliação das iterativas.
- **v6:** substituição de `n & bit` por divisão/resto/comparação; custo exato `19L+P+8` e limite de pior caso `20L+8`. L é o número de bits de n; P, o número de bits 1.
- **Comparação predefinida:** `src/data/comparacao/` contém uma cópia da coleta rápida de **01/12/2026 às 18:08:39**, com memória linear e cinco gráficos; é a mesma coleta do relatório atualizado. `resultados/` mantém as execuções individuais, inclusive as anteriores com dicionários.
- **Docker e documentação:** versão web por padrão, relatório e dados incluídos na imagem, acesso local e comandos atualizados no [README](README.MD).

## Pontos para Genilson validar

- [ ] **Contagem de v1/v2:** conferir as fórmulas, incluindo as 4 primitivas de preparação para n≥2. A busca percorre a lista de verdade; `len`, criação de pares e `append` têm os custos explicitados no README.
- [ ] **Progressão:** confirmar a economia de **2.000.984 primitivas em v1→v2** e **2.015.982 em v2→v3**, para n=1.000. A redução v1→v2 vale para n≥3; em n=2, v2 custa duas primitivas a mais.
- [ ] **Regra do PDF:** validar com o grupo/professor a classificação atual: v1 e v6 como trocas de estratégia; v2–v5 como quatro melhorias da programação dinâmica, incluindo a passagem para o vetor iterativo da v3.
- [ ] **Correção e medição:** reproduzir os testes, conferir os contadores e executar a coleta completa para a entrega. A referência atual é do modo rápido; o cache deve continuar vazio no início de cada chamada medida.
- [ ] **Modelo de custo:** revisar a v6 e distinguir primitivas unitárias da complexidade em bits dos inteiros Python. O f(1.000) de v1/v2 vem da fórmula; a simulação limita ambas a n=500 por profundidade de recursão.
- [x] **Relatório:** PDF e DOCX atualizados com fórmulas, testes e coleta de 01/12/2026 às 18:08:39. A versão anterior foi preservada em `relatorio/anterior/`; as partes históricas de `PONTOS_PARA_DISCUTIR.md` e `LEIA-ME_TESTES.md` ainda contêm decisões antigas.

**Última validação realizada:** 52 testes automatizados e 12.347 verificações de equivalência/contagem, sem falhas. A coleta `resultados/2026-12-01_18-08-39/` foi auditada: 98 medianas, 490 amostras e 576 casos de contador. Os relatórios incluem os cinco gráficos e têm a mesma fonte estruturada. O container não foi revalidado nesta alteração. Isso não substitui a revisão acadêmica dos pontos acima.

Para revisar os algoritmos no Git:

```powershell
git diff --find-renames 6404c8d..7cf033f -- versoes/ src/versoes/
```
