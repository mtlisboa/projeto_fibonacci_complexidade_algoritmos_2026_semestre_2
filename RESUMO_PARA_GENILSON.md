# Resumo para Genilson

## Principal atualização: v1 e v2 com memória

**v1 e v2 passaram de recursão exponencial para memoização, com custo Θ(n) no modelo adotado.**

- **v1:** antes tinha o caso base extra `n=2`; agora guarda e reutiliza os termos `F(n−1)` e `F(n−2)`.
- **v2:** antes usava `2F(n−2)+F(n−3)`; agora centraliza a consulta ao cache na entrada da chamada e armazena seu resultado.
- **v3 preservada:** mantém o vetor iterativo, o contador e a fórmula do código de Genilson. Ela elimina a recursão das etapas anteriores.

| Versão | f(n), para n ≥ 2 | f(1.000) |
| --- | --- | --- |
| v1 | 16n − 5 | 15.995 |
| v2 | 14n − 7 | 13.993 |
| v3 | 10n + 1 | 10.001 |

Para `n=0` e `n=1`, as três custam 2 primitivas. O cache de v1/v2 é recriado a cada chamada; `fib` não imprime nem altera o contador. A instrumentação fica em `contar`.

Referência deste resumo: **`6404c8d`**, referência local de `origin/genilson_versoes`, até **`7cf033f`**, estado atual de `main`.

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
- **Comparação predefinida:** `src/data/comparacao/` contém uma cópia da coleta rápida de **30/11/2026 às 22:14:11**, já com as novas v1/v2. `resultados/` mantém as execuções individuais.
- **Docker e documentação:** versão web por padrão, relatório e dados incluídos na imagem, acesso local e comandos atualizados no [README](README.MD).

## Pontos para Genilson validar

- [ ] **Contagem de v1/v2:** conferir as fórmulas, incluindo as 4 primitivas de preparação para n≥2. Consulta e acesso ao `dict` são modelados com custo esperado 1; não se soma `len(memoria)` como custo de busca.
- [ ] **Progressão:** confirmar a economia de **2.002 primitivas em v1→v2** e **3.992 em v2→v3**, para n=1.000. A redução não é estrita para toda entrada pequena: v2 e v3 empatam em n=2.
- [ ] **Regra do PDF:** validar com o grupo/professor a classificação atual: v1 e v6 como trocas de estratégia; v2–v5 como quatro melhorias da programação dinâmica, incluindo a passagem para o vetor iterativo da v3.
- [ ] **Correção e medição:** reproduzir os testes, conferir os contadores e executar a coleta completa para a entrega. A referência atual é do modo rápido; o cache deve continuar vazio no início de cada chamada medida.
- [ ] **Modelo de custo:** revisar a v6 e distinguir primitivas unitárias da complexidade em bits dos inteiros Python. O f(1.000) de v1/v2 vem da fórmula; a simulação limita ambas a n=500 por profundidade de recursão.
- [ ] **Relatório:** atualizar o PDF antes da entrega. O arquivo existente registra a coleta anterior à memoização e está identificado assim no hub. As partes históricas de `PONTOS_PARA_DISCUTIR.md` e `LEIA-ME_TESTES.md` também contêm decisões antigas.

**Última validação realizada:** 42 testes automatizados e 12.347 verificações de equivalência/contagem, sem falhas; v3 preservada e container local funcionando. Isso não substitui a revisão acadêmica dos pontos acima.

Para revisar os algoritmos no Git:

```powershell
git diff --find-renames 6404c8d..7cf033f -- versoes/ src/versoes/
```
