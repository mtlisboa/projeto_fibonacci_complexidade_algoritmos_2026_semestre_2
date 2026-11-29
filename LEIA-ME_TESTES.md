# Branch genilson_versoes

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
- `teste_v0_v1.py`: teste inicial só da v0 e da v1.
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
