# Testes atuais

v1/v2 usam listas de pares com busca linear; os testes conferem o custo
quadrático, o reaproveitamento da posição na v2 e os espelhos de árvore.
As fórmulas e o modelo de custo atuais estão no [README](README.MD).

Para o relatório organizado por etapas e grupos, use `python -m src.libs.testes`.
A saída mostra `[OK]`, `[FALHA]`, `[ERRO]` ou `[IGNORADO]`, contagens e duração.
Falhas preservam a mensagem e o traceback para investigação. As cores aparecem
somente em terminais interativos; `NO_COLOR` desativa as cores. Arquivos e o
relatório baixado pelo hub ficam sem códigos de cor.

No hub, a área **Testes** apresenta o estado de cada etapa, os totais e o tempo;
o diagnóstico completo pode ser expandido ou baixado. O comando `unittest`
continua disponível com o formato padrão do Python.

Execute na raiz, com o ambiente virtual ativado (ou substitua `python` por
`.\venv\Scripts\python.exe` no PowerShell):

```powershell
python -m unittest discover -s tests -v
python -m src.libs.testes
python -m src.libs.experimento --completo
```

O primeiro comando executa a suíte atual em `tests/` e retorna código de saída
1 se houver falhas. Os testes verificam calibração, cinco repetições, mediana, normalização exata,
restauração do GC, limites de Θ, maior n compartilhado e interrupção em caso
de contador incorreto. Também conferem a separação das execuções por data/hora
de Fortaleza e a preservação dos arquivos em execuções no mesmo segundo.
A coleta deve começar depois que os testes terminarem.

Os testes de gráficos exigem matplotlib e usam o backend Agg, sem abrir janelas.
Eles gravam PNGs reais em pasta temporária e verificam os valores desenhados,
a ordenação por n, as unidades, as cores, a validação dos dados e o fechamento
das figuras, inclusive se a gravação falhar.

Os testes de clientes conferem a seleção por `--client`, os parâmetros enviados
ao Streamlit e o loop do menu. O AppTest do próprio Streamlit verifica a navegação
nas quatro áreas, a simulação parametrizada, os limites das recursivas, a coleta,
a comparação predefinida, a leitura do PDF da raiz e a consulta dos resultados
após navegar, além dos estados de erro. Os dados criados pelos testes ficam em
pastas temporárias.

Também é possível executar todos os testes pelos clientes: opção **3** no menu
de terminal ou botão **Executar testes** no Streamlit. Ambos usam
`src/libs/testes.py`, que executa a equivalência de `tests/teste_equivalencia.py`
e a suíte automatizada, exibindo os diagnósticos e preservando os códigos de falha.
O navegador mantém o resultado na sessão e permite baixar o relatório textual.
A imagem Docker inclui os testes; reconstrua-a para disponibilizar esta função.

O protocolo e os arquivos gerados estão no [README](README.MD). Abaixo fica
o histórico do branch, anterior à reorganização em `src/`; seus comandos,
fórmulas da v6 e observações sobre dependências foram substituídos pelo README.

# Histórico do branch genilson_versoes

Feita a partir do commit `e092b6d` ("fix: correção da contagem") do GitHub.
As mudanças estão no branch `genilson_versoes`. O `main` continua igual ao GitHub.

## O que mudou

### `atividade_fib.py`
- `fib` (linhas 13 e 17): contador `+1` / `+1` → `+2` / `+7`.
- `fib_registrado_three` (linhas 35 e 39): contador `+1` / `+1` → `+2` / `+7`.

### `versao_lira.py`
- `fib_registrado_three` (linhas 36 e 40): contador `+1` / `+3` → `+2` / `+7`.
- Memória zerada a cada chamada:
  - as funções recursivas viraram `_fib_memoria_1` e `_fib_memoria_2`;
  - novas `fib_memoria_1(n)` e `fib_memoria_2(n)` criam a memória nova (`{}`) e chamam a recursiva.
- Contagem da memoização sem `memoria.__len__()`: buscar num `dict` custa tempo constante, então `in` e o acesso ao dicionário contam 1 cada.
  - `fib_memoria_1` (linhas 85, 90, 95, 100, 105 e 107): `+1`, `+5`, `+8`, `+5`, `+8` e `+2`. Fica **16n − 9**.
  - `fib_memoria_2` (linhas 123, 129, 133 e 141): `+3`, `+3`, `+9` e `+2`. Fica **14n − 11**.
- **Não mexido:** se a memoização conta como troca de estratégia (decisão do grupo).

### Arquivos novos
- `versoes/v0.py` a `versoes/v6.py`: as 7 versões, cada uma com `fib(n)` (limpa, para medir tempo), `contar(n)` (devolve resultado e primitivas) e `f(n)` (fórmula).
- `teste_equivalencia.py`: compara todas as versões com a v0 (bordas + 1.000 aleatórios), confere n até 90 e confere o contador de cada versão com a f(n).
- `experimento.py`: mede o tempo das versões limpas (mediana de 5 repetições, `perf_counter`), confere o contador, monta a prova de Θ da v0 e gera os gráficos na pasta `resultados/`:
  - `tempos.csv`, `contador.csv`, `theta_v0.csv` (abrem no Excel) e `maquina.txt` (dados do computador para o relatório);
  - `grafico_tempo.png` (tempo × n), `grafico_razao.png` (tempo ÷ f(n) × n) e `grafico_theta_v0.png` (as três curvas da prova de Θ).

## Como rodar

```
python teste_equivalencia.py
python experimento.py              # cerca de 20 s; recursivas até n = 32
python experimento.py --completo   # recursivas até n = 40 (vários minutos)
python versao_lira.py
python atividade_fib.py
```

Os dois testes não precisam de nenhuma dependência. O `experimento.py` roda sem o matplotlib, mas aí não gera os gráficos. O `versao_lira.py` e o `atividade_fib.py` precisam do matplotlib (`pip install -r requirements.txt`).

## Comandos úteis

```
git log --oneline            # ver os commits
git diff main genilson_versoes  # ver tudo o que mudou em relação ao GitHub
git checkout main            # voltar para a versão original
git checkout genilson_versoes   # voltar para a versão com as mudanças
```

As decisões que o grupo precisa tomar e o que ainda falta estão em `PONTOS_PARA_DISCUTIR.md`.
