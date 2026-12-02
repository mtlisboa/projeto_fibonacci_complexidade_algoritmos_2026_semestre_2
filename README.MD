# Complexidade de algoritmos clássicos — Fibonacci

Experimento em Python do tema 7 de `Projeto-Complexidade-Algoritmos-Classicos.pdf`.
A v0 mantém o algoritmo clássico do anexo (página 11). As seis refatorações
preservam F(0)=0 e F(1)=1 no domínio dos inteiros n ≥ 0.

## Relatório em PDF

Integrantes: Genilson Pereira, José Carlos, Matheus Lira e Matheus Henrique.

O relatório fica na raiz: [Relatorio-Complexidade-Fibonacci.pdf](Relatorio-Complexidade-Fibonacci.pdf),
com a versão editável [Relatorio-Complexidade-Fibonacci.docx](Relatorio-Complexidade-Fibonacci.docx).
Ele apresenta as cinco etapas do enunciado: análise da v0, seis refatorações com
antes/depois, testes de correção, experimento e conclusão, com a prova de Θ,
tabelas, cinco gráficos, registro das árvores e referências.

PDF e DOCX são gerados a partir de uma coleta, sempre com o código atual. Os
números, o modo (rápido ou completo) e o maior n comparado vêm da própria coleta.
Para gerar de novo (os comandos completos estão em [COMANDOS.md](COMANDOS.md)):

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements-relatorio.txt
.\venv\Scripts\python.exe -m src.libs.experimento --completo
.\venv\Scripts\python.exe scripts\validar_coleta.py
.\venv\Scripts\python.exe scripts\preparar_conteudo_relatorio.py
.\venv\Scripts\python.exe scripts\gerar_relatorio.py
.\venv\Scripts\python.exe scripts\validar_relatorio.py
```

`validar_coleta.py` roda os testes e audita a coleta mais recente (medianas,
f(n) do código atual e contadores), gravando `testes_relatorio_atualizado.txt` e
`validacao_relatorio_atualizado.json` na pasta dela. O preparador só aceita uma
coleta validada; o renderizador usa o mesmo `relatorio/conteudo.json` para o PDF
e o DOCX, e `validar_relatorio.py` confere se todo o conteúdo apareceu nos dois.

## Como executar

Na raiz do repositório, no PowerShell, com o ambiente virtual existente:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m unittest discover -s tests -v
.\venv\Scripts\python.exe -m src.main --client terminal
```

Com o ambiente ativado, pode usar `python` no lugar de `.\venv\Scripts\python.exe`.
Matplotlib é obrigatório para gerar e testar os gráficos. Não é necessário
instalar um leitor de PDF para executar o experimento. O cliente browser usa Streamlit, já listado
em `requirements.txt`.

Os clientes são implementados em `src/clients/terminal.py` e
`src/clients/browser.py`. A `main` seleciona qual iniciar pelo parâmetro `--client`:

```powershell
# Menu de terminal (também é o padrão quando --client é omitido)
python -m src.main --client terminal

# Interface Streamlit no navegador
python -m src.main --client browser

# Navegador em outra porta, com modo completo inicialmente selecionado
python -m src.main --client browser --port 8600 --completo

# Escolher outra pasta base para as execuções
python -m src.main --client terminal --completo --saida resultados/coletas

# Execução direta, sem menu ou interface gráfica
python -m src.libs.experimento --completo

# Testes do protocolo de medição
python -m unittest discover -s tests -v

# Equivalência e suíte automatizada em uma única execução
python -m src.libs.testes
```

O terminal mantém um menu em `while not exit`: **1** executa o experimento,
**2** alterna rápido/completo, **3** executa os testes e **0** define `exit=True`
e encerra o cliente.
Depois de uma coleta, o menu reaparece.

O hub web tem quatro áreas na barra de navegação lateral:

- **Simulação:** selecione v0–v6, o valor de `n`, de uma a cinco repetições e
  se deseja contar primitivas. Veja F(n), o tempo e a conferência com f(n).
  A aba **Coleta experimental** executa o protocolo completo ou rápido e salva
  os resultados em pastas com data e hora. Os limites da simulação são 32 para
  v0, 500 para v1–v3 e 1.000 para v4–v6. O limite das versões memoizadas evita
  ultrapassar a profundidade de recursão do Python.
- **Relatório:** leia e baixe o PDF já registrado na raiz,
  `Relatorio-Complexidade-Fibonacci.pdf`.
- **Testes:** execute a equivalência e a suíte automatizada, consulte os
  diagnósticos e baixe o relatório dos testes. O resultado permanece ao navegar.
- **Comparação v0–v6:** veja a comparação predefinida, atualizada com uma coleta
  real de 01/12/2026 às 18:08:39, com v1/v2 usando memória em lista, gráficos,
  fórmulas e tabelas das sete versões.
  Esses dados ficam em `src/data/comparacao/` e estão disponíveis também em um
  container novo. Selecione **Minhas execuções** para consultar novas coletas.

As telas ficam em `src/clients/web/`; `src/clients/browser.py` cuida da
navegação e da inicialização do servidor. O servidor usa `127.0.0.1:8501` por
padrão; `--port` muda a porta e `--headless` evita abrir o navegador
automaticamente. Encerre o servidor com Ctrl+C no terminal. A opção `--completo`
seleciona o modo inicial nos dois clientes; a execução começa pela interface.
Também é possível usar `python src/main.py --client terminal` ou `--client browser`.

O hub inicia em **modo escuro**. Para alternar entre claro, escuro e a preferência
do sistema, use o seletor de tema no menu superior do Streamlit (⋮). A escolha
fica salva no navegador e vale para as quatro áreas. Os temas são configurados
em `.streamlit/config.toml`, incluído também na imagem Docker. Os PDFs e gráficos
mantêm as cores dos documentos originais.

Nos dois clientes, **Executar testes** roda primeiro `tests/teste_equivalencia.py`
(incluindo as 1.000 entradas aleatórias) e depois a suíte `unittest` de protocolo,
gráficos, clientes e execução de testes. As duas etapas rodam em processos
separados, usando o mesmo Python do cliente, e qualquer falha indica insucesso.
Os testes não são iniciados enquanto houver outra execução no mesmo cliente.
No browser, o resultado permanece visível após interagir com a tela, com a saída
completa e a opção **Baixar relatório dos testes**. Não é necessário ter uma
coleta anterior para executar os testes.

`python -m src.libs.testes` apresenta o relatório por etapas e grupos, com
status, contagens e duração. Falhas mostram a mensagem e o traceback completo.
As cores são usadas apenas no terminal interativo e podem ser desativadas com
`NO_COLOR`; arquivos e downloads ficam sem códigos de cor. No hub, uma tabela
resume o estado, o total executado e a duração de cada etapa, com o diagnóstico
completo em uma seção expansível.

O modo completo pode levar vários minutos por causa das versões exponenciais.
Execute a coleta depois que os testes terminarem, sem outras tarefas pesadas
concorrentes. Cada execução cria uma pasta em
`resultados/AAAA-MM-DD_HH-MM-SS/`, usando a data e a hora de início no fuso de
Fortaleza (UTC−03:00). Todos os CSVs, gráficos e metadados dessa execução ficam
juntos nessa pasta. Por exemplo: `resultados/2026-11-30_19-45-00/`.
Se duas execuções começarem no mesmo segundo, a seguinte recebe um sufixo
`_01`, `_02` etc., preservando os arquivos existentes. A opção `--saida` altera
somente a pasta base: com `--saida resultados/coletas`, as subpastas com data
e hora ficam dentro de `resultados/coletas/`.

## Docker — versão web por padrão

Com o Docker Desktop em execução e usando containers Linux, execute na raiz:

```powershell
docker compose up --build
```

O `compose.yaml` publica o hub somente em **http://127.0.0.1:8501**,
com acesso pelo próprio computador. Encerre com Ctrl+C. O volume nomeado
`fibonacci-resultados` preserva as pastas de resultados entre execuções.

Para usar `docker run` diretamente, informe também o endereço local na publicação:

```powershell
docker build -t fibonacci-web .
docker run --rm -p 127.0.0.1:8501:8501 --mount source=fibonacci-resultados,target=/app/resultados fibonacci-web
```

A inicialização mostra somente a URL local, sem consultar ou exibir o IP público.
O Streamlit escuta em `0.0.0.0` dentro do container para receber o encaminhamento
do Docker; a publicação no computador fica limitada a `127.0.0.1`.
Essa restrição precisa ser mantida no comando `docker run`, pois a imagem
não controla o endereço em que o Docker publica a porta no computador.
Na execução direta com Python, o próprio Streamlit escuta somente em `127.0.0.1`.

Para salvar os resultados diretamente na pasta local `resultados/`, no PowerShell:

```powershell
New-Item -ItemType Directory -Force resultados | Out-Null
docker run --rm -p 127.0.0.1:8501:8501 --mount "type=bind,source=$($PWD.Path)/resultados,target=/app/resultados" fibonacci-web
```

O Dockerfile inclui o PDF da raiz, a comparação predefinida e a pasta `tests/`,
permitindo ler o relatório, consultar a comparação e executar os testes pelo
cliente web dentro do container. Reconstrua a imagem após alterar o código
ou os testes. O Dockerfile instala as dependências antes de copiar o código para aproveitar
o cache de build. A aplicação roda com usuário sem privilégios de root e tem
um healthcheck em `/_stcore/health`. O arquivo `.dockerignore` exclui ambientes
virtuais, arquivos locais de configuração e resultados anteriores do build.
O cliente de terminal continua disponível substituindo o comando padrão:

```powershell
docker run --rm -it --mount source=fibonacci-resultados,target=/app/resultados fibonacci-web python -m src.main --client terminal
```

Se aparecer o erro de conexão com `dockerDesktopLinuxEngine`, inicie o Docker
Desktop e aguarde o mecanismo Linux responder antes do build:

```powershell
docker desktop start
docker desktop status
docker --context desktop-linux version
docker --context desktop-linux build -t fibonacci-web .
```

O comando `version` deve mostrar as seções **Client** e **Server**. O serviço
Linux precisa estar disponível para o Docker conseguir iniciar a construção.

## Protocolo do experimento (etapa 4)

- **Tamanhos:** no modo completo, v0 usa 10, 15, 20, 25, 30, 35, 38 e 40.
  No modo curto, usa 10, 14, 18, 22, 25, 28, 30 e 32. Em ambos, v1–v6 usam
  a união desses pontos com os múltiplos de 10 até 90. Somente a v0 mantém
  recursão exponencial; v1–v3 são memoizadas (recursivas) e v4–v6 são iterativas.
- **Cinco repetições:** uma calibração aumenta as chamadas por lote até atingir
  um alvo de 20 ms. Ela aquece o interpretador e fica fora das cinco amostras.
  Cada duração de lote é dividida pelo número de chamadas; a mediana desses
  cinco tempos por chamada é `tempo_s` em `tempos.csv`.
- **Cronômetro:** `time.perf_counter()` mede as funções `fib`, sem contador,
  geração, impressão ou cálculo de f(n). O laço de repetição e a chamada Python
  têm um pequeno custo adicional, sem subtração artificial.
- **Estado:** todas as versões rodam na mesma máquina, com as mesmas entradas
  nos pontos compartilhados. Nenhuma `fib` medida mantém cache entre chamadas.
  O GC fica desativado durante cada lote e seu estado é restaurado, inclusive
  em caso de exceção.
- **Contador:** antes de medir, confere saída e igualdade com a f(n) exata em
  575 casos: n=0..25 em v0, 0..90 em v1–v3 e 0..90 mais 1.000 em v4–v6.
  Uma divergência interrompe a execução. A v0 tem limite menor por seu custo
  exponencial; a f(1.000) de v1–v3 é calculada pela fórmula, sem recursão profunda.
- **Normalização:** tempo/f(n) usa o custo exato da entrada, inclusive os bits
  da v6. `f_pior_n` registra separadamente o limite por quantidade de bits.
- **Ganho total:** compara as medianas de v0 e v6 no maior n compartilhado:
  40 no modo completo e 32 no curto. Não extrapola o tempo da v0 até 90.
- **Ambiente:** registra processador, RAM física disponível ao sistema, sistema
  operacional, arquitetura e versão do Python.

## Arquivos gerados em cada pasta de execução

| Arquivo | Conteúdo |
| --- | --- |
| `tempos.csv` | Mediana por versão/n, f(n), limite de pior caso e tempo/f(n) |
| `medicoes.csv` | Cinco amostras por ponto, chamadas e duração de cada lote |
| `contador.csv` | Primitivas contadas, f(n), igualdade e correção da saída |
| `theta_v0.csv` | c₁·φⁿ, T(n), c₂·φⁿ e desigualdades para n ≥ 2 |
| `evolucao.csv` | Mudança, fórmula, classe Θ, f(1.000) e redução por versão |
| `ganhos.csv` | Ganho total e ganhos consecutivos, cada qual no seu maior n comum |
| `maquina.txt` | Dados da máquina para o relatório |
| `metadados.json` | Ambiente, início local com fuso, horários UTC e parâmetros usados |
| `grafico_tempo.png` | Todas as versões no mesmo plano: tempo × n |
| `grafico_primitivas.png` | Todas as versões: contagem exata de primitivas f(n) × n |
| `grafico_razao.png` | Todas as versões: tempo/f(n) × n |
| `grafico_tempo_iterativas.png` | Ampliação de v3–v6 (Θ(n) ou melhor) para comparar os tempos próximos |
| `grafico_theta_v0.png` | As três curvas da análise de Θ da v0 |

Os CSVs usam UTF-8 com BOM, separador `;` e vírgula decimal, para abrir no Excel
em português. Os gráficos ordenam os pontos pelos valores reais de n e usam
cores e marcadores consistentes entre as comparações. As legendas ficam fora
da área dos dados. Os PNGs são salvos com resolução de 200 dpi.

O gráfico geral de tempo, o de primitivas e o de Θ usam escala logarítmica no eixo vertical.
O de primitivas usa a f(n) exata registrada em `tempos.csv`, conferida pelos
contadores, nos tamanhos de entrada de cada versão. A v6 usa seu custo exato,
19L+P+8, e não o limite de pior caso 20L+8. O gráfico está disponível também
na opção **Contagem de primitivas** do hub.
O gráfico de tempo/f(n) usa escala linear em **nanossegundos por primitiva**;
a ampliação das iterativas usa **microssegundos por chamada**, também em escala
linear. Ambos partem de zero. Essa ampliação complementa o gráfico obrigatório
com todas as versões no mesmo plano. Os CSVs continuam registrando segundos.
Não há normalização dos valores para o intervalo de 0 a 1. Dados duplicados,
tempos não positivos ou valores não finitos são rejeitados antes de desenhar.

## Versões e contagem (etapas 1 e 2)

Cada módulo em `src/versoes/` fornece `fib(n)` para medir, `contar(n)` para
retornar `(resultado, primitivas)` e `f(n)` para calcular o custo teórico.
A contagem segue a seção 4: chamadas recursivas incluem os argumentos e o
custo da função; `return` custa 1 mais sua expressão; o último teste do laço
também conta. A instrumentação e o invólucro `contar` ficam fora da conta.
`contagem += k` reúne k primitivas da linha ou ramo correspondente, equivalendo
a somar 1 por primitiva, sem contar a própria instrumentação.

| Versão | Mudança sobre a anterior | f(n) | Classe Θ |
| --- | --- | --- | --- |
| v0 | Código clássico do anexo | T(0)=T(1)=2; T(n)=T(n−1)+T(n−2)+7 | Θ(φⁿ) |
| v1 | Memoiza em lista de pares, com buscas separadas para consultar e recuperar | 2 se n≤1; 45 se n=2; 4n²+27n−33 se n≥3 | Θ(n²) |
| v2 | Reutiliza a posição encontrada na lista, eliminando a segunda busca | 2 se n≤1; 47 se n=2; 2n²+26n−17 se n≥3 | Θ(n²) |
| v3 | Acesso direto: vetor indexado por n, sem busca (ainda recursiva) | 2 se n≤1; 19n−5 se n≥2 | Θ(n) |
| v4 | Tabulação: o mesmo vetor preenchido por um laço, sem recursão | 2 se n≤1; 10n+1 se n≥2 | Θ(n) |
| v5 | Guarda só os dois valores anteriores | 2 se n≤1; 6n se n≥2 | Θ(n) |
| v6 | Fast doubling | 19L+P+8; limite de pior caso 20L+8 | Θ(log n) |

φ=(1+√5)/2.
Na v6, L é a quantidade de bits de n (L=0 se n=0) e P é a quantidade de bits 1.
O limite 20L+8 é atingido quando todos os bits são 1. A extração de cada bit
usa `(n // bit) % 2 == 1`: divisão, resto e comparação, custo 3.
`bit_length` e `bin` aparecem só na fórmula, fora do algoritmo cronometrado.

Na v3, `[-1] * (n+1)`, e na v4, `[0] * (n+1)`, custam n+1 escritas, mais 1 para
calcular n+1 e 1 para a atribuição. A replicação da lista é modelada por essas
escritas (custo de biblioteca explicitado conforme o PDF).

Há quatro melhorias da programação dinâmica (v2, v3, v4 e v5) e duas trocas de
estratégia: v1 introduz memoização, e v6 usa fast doubling. Cada melhoria muda
uma coisa só:

- **v2:** a v1 busca duas vezes o mesmo termo; a v2 guarda a posição da primeira busca.
- **v3:** as chaves da memória são sempre 0, 1, ..., n, então a posição de F(k) é o
  próprio k. A busca sequencial é desnecessária e vira acesso direto `memoria[k]`.
  A recursão e a ordem de cálculo continuam as da v2.
- **v4:** a v3 grava as posições 1, 0, 2, 3, ..., n−1 na volta da recursão; a v4
  grava 1, 2, ..., n na mesma ordem crescente, com um laço. Mesmos subproblemas,
  mesma recorrência e mesma memória: sai só a pilha de chamadas. O teste
  `test_v4_preenche_o_vetor_na_mesma_ordem_da_v3` confere isso.
- **v5:** para F(i) só são necessários F(i−1) e F(i−2); o vetor vira duas variáveis.

A v6 usa F(2k)=F(k)(2F(k+1)−F(k)) e F(2k+1)=F(k)²+F(k+1)².

Em v1/v2, cada chamada pública cria uma lista vazia, sem reaproveitar cache
entre medições. A busca linear é executada por `_buscar_indice`, com um laço
explícito: não se atribui custo linear a uma operação de dicionário.
O custo cresce com o número de registros realmente percorridos.

Modelo das operações de lista: `len` custa 1; acesso `memoria[i][k]` custa 1,
seguindo a regra de acesso a matriz do enunciado; criar um par custa duas
escritas; `append` custa 1 amortizado, sem incluir a criação do par nem as
contas dos argumentos. Portanto `memoria.append((n-1, resultado))` custa 4.
A mesma convenção vale para as duas versões.

Uma busca sem sucesso em m registros custa 4m+5; com sucesso na posição p
(contada de zero), custa 4p+7. A ordem dos registros é 1, 0, 2, 3, ….
Incluindo as 4 primitivas de preparação da chamada pública para n≥2, temos
v1: f(2)=45, f(3)=84 e f(n)−f(n−1)=8n+23 para n≥4;
v2: f(2)=47, f(3)=79 e f(n)−f(n−1)=4n+24 para n≥4.
Essas diferenças fecham nas fórmulas quadráticas da tabela.
Em n=1.000, os custos são 4.026.967, 2.025.983, 18.995 e 10.001 para v1, v2, v3 e v4.
A passagem v1→v2 economiza 2n²+n−16 primitivas; v2→v3 economiza
2n²+7n−12; v3→v4 economiza 9n−6 (para n≥3). Em n=2, v2 custa duas primitivas a mais que v1.

`evolucao.csv` calcula as recorrências até 1.000 sem executar a recursão
exponencial. `f_1000` usa o limite de pior caso da v6 (208), e o custo exato
nas demais. A redução vale para n suficientemente grande; algumas versões
custam mais em entradas pequenas. Para n fixo, o custo é determinístico.

### Justificativa de Θ da v0

`if n <= 1` custa 1. No caso base, `return n` custa 1, totalizando 2.
No ramo recursivo, o teste, as duas subtrações, as duas chamadas, a soma e o
`return` custam 7, além de T(n−1)+T(n−2). Logo T(n)=9F(n+1)−7.

Escolhemos c₁=3, c₂=9, n₀=2 e g(n)=φⁿ. O limite inferior vale em n=2 e n=3;
por indução, T(n−1)+T(n−2)+7 ≥ 3φⁿ, pois φ²=φ+1. Para o superior,
F(n+1)≤φⁿ (por indução a partir de n=0 e n=1), então T(n)≤9φⁿ−7≤9φⁿ.
Portanto 3φⁿ≤T(n)≤9φⁿ para todo n≥2: T(n)∈Θ(φⁿ), O(φⁿ) e Ω(φⁿ).
A tabela e o gráfico ilustram a prova; a garantia para todos os n é a indução.

## Correção e conclusão

A validação de equivalência compara cada versão com a v0 em 1.000 entradas aleatórias
em 0..25 (semente 2026), além das bordas. O intervalo mantém viável a referência
exponencial. Acima dele, v4 é a referência previamente validada: v1–v3, v5 e v6
são conferidas até 90, com outros 1.000 sorteios e valores conhecidos.
Os testes atuais ficam em `tests/` e são executados pelo comando `unittest`
documentado acima. Cada coleta também valida novamente os 576 casos do contador.

Na conclusão, use `ganhos.csv` e as curvas para identificar a maior melhora
e comparar tempo com primitivas. Custo abstrato unitário não implica duração
idêntica: chamadas Python, alocação do vetor, multiplicações e inteiros de
precisão arbitrária têm custos diferentes. Θ(log n) da v6 refere-se ao modelo
de primitivas do projeto, não à complexidade em bits.

O relatório em PDF está disponível na raiz; a apresentação de até 10 minutos
é um entregável separado. Os estudos auxiliares em `src/versoes/tree.py`
não são executados por este experimento.
