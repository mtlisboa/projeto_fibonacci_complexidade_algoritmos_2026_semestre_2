# Fase 0 — Análise do projeto de referência (antes de codar)

Repositório de referência (somente leitura):
`mtlisboa/projeto_fibonacci_complexidade_algoritmos_2026_semestre_2` (branch `main`).
Acesso: **ok** (fork em `carlos0ff/…`, consultado em 02/12/2026).

## Requisitos obrigatórios (enunciado do Tema 7 + roteiro do aluno)

1. Partir da **v0** clássica (`fib(n) = fib(n-1) + fib(n-2)`, F(0)=0, F(1)=1) e analisá-la:
   contagem linha a linha, f(n) do pior caso, recorrência T(n) e prova de Θ com c₁, c₂, n₀.
2. **Seis refatorações cumulativas** (v1…v6), cada uma reduzindo f(n) e mantendo a saída;
   no máximo 2 trocas de estratégia. Para cada uma: antes/depois, nova f(n), classe Θ e
   diferença em n = 1.000; ao final, tabela de evolução.
3. **Equivalência**: ≥ 1.000 entradas aleatórias comparando cada versão com a v0, mais bordas.
4. **Medição**: ≥ 8 tamanhos de n, ≥ 5 repetições (mediana), contador de primitivas que bate
   com f(n), gráficos tempo × n e tempo ÷ f(n) × n, ganho v6/v0 no maior n comum.
5. **Conclusão**, relatório (5 etapas), código com README e interface.

## Estrutura e tecnologias do original

| Item | Original |
| --- | --- |
| Linguagem | Python 3 (sem dependência para os algoritmos) |
| Versões | `src/versoes/v0.py … v6.py`, cada uma com `fib`, espelho contado e `f(n)` fechada |
| Testes | `unittest` + script de equivalência (1.000 n aleatórios até 25/90) |
| Experimento | `src/libs/experimento.py`: calibração de lote, 5 repetições, CSV + PNG por execução |
| Interfaces | menu de terminal e hub web em Streamlit; Docker opcional |
| Relatório | DOCX/PDF na raiz |

**Escolha deste projeto:** manter **Python** (mesma linguagem, inteiros de precisão
arbitrária nativos, o que permite discutir o custo real das somas de inteiros grandes).
Interface: **CLI com `argparse`** (sem Streamlit/Docker — menos dependências e mais fácil de
reproduzir; o enunciado aceita CLI).

## Modelo de contagem do original

Modelo **unitário**: atribuição, aritmética, comparação, incremento, acesso a vetor, `return`
e chamada custam 1; o teste do laço roda n+1 vezes. Cada versão tem um **espelho
instrumentado** que soma à variável `contagem` e uma `f(n)` fechada conferida por teste
(ex.: v0 → T(n) = T(n−1) + T(n−2) + 7, T(0)=T(1)=2).

Este projeto usa o **mesmo modelo da disciplina**, mas com tabela de custos própria para as
construções de Python (laço `for … in range`, desempacotamento de tupla, `len`, alocação de
lista), definida uma única vez no relatório (§3.2) e mantida em todas as versões.

## Lacunas e ambiguidades (e como foram resolvidas)

| Lacuna | Decisão |
| --- | --- |
| n negativo / tipo inválido não definidos no enunciado | API pública levanta `ValueError`/`TypeError`; as funções `fib` puras assumem n ≥ 0 inteiro. |
| "Use long long até n = 90" é regra de C/C++ | Python não estoura; mede-se até n grande e discute-se o custo de inteiros grandes. |
| Custo de bibliotecas (`len`, `[x]*m`, `bit_length`) | `len`/`bit_length` = 1; alocar lista de m posições = m (inicializa m células). |
| Recursão profunda em Python (limite ≈ 1.000 quadros) | Versões recursivas rodam com limite elevado temporariamente; n máximo documentado por versão. |
| "Pior caso" quando a entrada é só n | Para v0–v5 há um único caso por n; na v6 o custo depende dos bits de n — pior caso = todos os bits 1. |
| Sequência sugerida de versões | Seguido o roteiro do aluno: memoização → busca otimizada → índice direto → tabulação → O(1) → Fast Doubling. Trocas de estratégia: v1 (memoização) e v6 (Fast Doubling). |
| Regra "nenhum arquivo original alterado" | Todo o trabalho fica na pasta nova `jose_carlos_fibonacci/` na branch `jose-carlos-fibonacci`. |
