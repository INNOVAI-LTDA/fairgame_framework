# Documento: `R&D-UC06-AcceptanceCriteria.md` (UC06.1)

**Base referencial:** *SWReq v3* — capítulo 22 (*Testing Requirements*), que estabelece que critérios de aceitação devem ser **verificáveis, não ambíguos e rastreáveis** até os requisitos funcionais originais; *SWEBOK v4* — capítulo 8 (*Software Testing*), seção 8.4 (*Test Techniques*), que preconiza testes analíticos para motores matemáticos.

---

## 1. Template Estruturado do Caso de Uso

| Campo | Descrição |
|---|---|
| **ID** | UC-06 |
| **Nome** | Jogos Iterativos com RoundLedger |
| **Ator Primário** | Analista de Teoria dos Jogos |
| **Ator Secundário** | `IteratedGameEngine`, `TournamentEngine` |
| **Pré-condições** | (1) `PayoffMatrix` válido (Dilema do Prisioneiro: T > R > P > S); (2) Lista de estratégias com memória definida; (3) Número de rodadas especificado |
| **Pós-condições (sucesso)** | `GameHistory` com todas as rodadas, scores totais, taxas de cooperação; `TournamentResult` com ranking final |
| **Fluxo Principal** | (1) Para cada par de estratégias, executar N rodadas; (2) Cada estratégia decide ação baseada no histórico; (3) Calcular payoffs por rodada; (4) Acumular scores; (5) Retornar histórico completo |
| **Fluxo Alternativo A** | Torneio round-robin: executar todos os pares possíveis de estratégias |
| **Exceção** | `PayoffMatrix` inválido (não satisfaz T > R > P > S) → exceção Pydantic |

---

## 2. Ground Truth Analítico

### 2.1. Fórmulas Matemáticas Fundamentais

**Payoff por rodada (Dilema do Prisioneiro):**

$$u_i(a_i, a_j) = \begin{cases} R & \text{se } a_i = C \text{ e } a_j = C \\ T & \text{se } a_i = D \text{ e } a_j = C \\ S & \text{se } a_i = C \text{ e } a_j = D \\ P & \text{se } a_i = D \text{ e } a_j = D \end{cases}$$

**Score total de estratégia $i$ em jogo contra $j$:**

$$\text{Score}(S_i \text{ vs } S_j) = \sum_{t=1}^{N} u_i(a_i(t), a_j(t))$$

**Score médio por rodada:**

$$\text{Score\_avg}(S_i) = \frac{\text{Score}(S_i)}{N}$$

**Taxa de cooperação de estratégia $i$:**

$$\text{Coop\_rate}(S_i) = \frac{\sum_{t=1}^{N} \mathbb{1}[a_i(t) = C]}{N}$$

**Score total em torneio round-robin:**

$$\text{Score\_total}(S_i) = \sum_{j \neq i} \text{Score}(S_i \text{ vs } S_j)$$

### 2.2. Validação de PayoffMatrix (Dilema do Prisioneiro)

**Condições necessárias:**
1. $T > R > P > S$ (ordenação de payoffs)
2. $2R > T + S$ (cooperação mútua melhor que alternância)

**Exemplo clássico (Axelrod 1984):**
- $R = 3$ (Reward: ambos cooperam)
- $T = 5$ (Temptation: trair enquanto outro coopera)
- $S = 0$ (Sucker: cooperar enquanto outro trai)
- $P = 1$ (Punishment: ambos traem)

**Verificação:** $5 > 3 > 1 > 0$ ✅ e $2 \times 3 = 6 > 5 + 0 = 5$ ✅

### 2.3. Ground Truth de Estratégias Específicas

**Match TFT vs. TFT (200 rodadas):**
- Ambos cooperam em todas as rodadas
- Score: $200 \times R = 200 \times 3 = 600$ cada
- Taxa de cooperação: 100%

**Match TFT vs. ALLD (200 rodadas):**
- Rodada 1: TFT=C, ALLD=D → TFT=0, ALLD=5
- Rodadas 2-200: TFT=D, ALLD=D → TFT=1, ALLD=1 (199 rodadas)
- Score TFT: $0 + 199 \times 1 = 199$
- Score ALLD: $5 + 199 \times 1 = 204$
- Taxa de cooperação TFT: $1/200 = 0.5\%$
- Taxa de cooperação ALLD: $0\%$

**Match ALLC vs. ALLD (200 rodadas):**
- Todas as 200 rodadas: ALLC=C, ALLD=D
- Score ALLC: $200 \times 0 = 0$
- Score ALLD: $200 \times 5 = 1000$
- Taxa de cooperação ALLC: 100%
- Taxa de cooperação ALLD: 0%

**Match TFT vs. ALLC (200 rodadas):**
- Ambos cooperam em todas as rodadas
- Score: $200 \times 3 = 600$ cada
- Taxa de cooperação: 100%

### 2.4. Ground Truth de Torneio (4 estratégias)

**Configuração:** ALLC, ALLD, TFT, RANDOM (200 rodadas por match)

**Matches possíveis:** $\binom{4}{2} = 6$ matches

**Scores esperados (baseado em Axelrod 1984):**
1. **TFT vence o torneio** (maior score total)
2. **ALLD tem score médio baixo** (explora ALLC mas é explorada por TFT)
3. **ALLC tem score muito baixo** (explorada por ALLD)
4. **RANDOM tem score intermediário-baixo**

**Ranking esperado:** TFT > RANDOM > ALLD > ALLC

---

## 3. Cenários de Teste

### 3.1. Cenário 1: Match TFT vs. TFT (Cooperação Mútua)

**Configuração:**
- Estratégias: [TFT, TFT]
- Rodadas: 200
- PayoffMatrix: R=3, T=5, S=0, P=1

**Comportamento Esperado:**
- Ambas cooperam em todas as rodadas
- Score: 600 cada
- Taxa de cooperação: 100%

**Validação:** CA-02, CA-03, CA-04

### 3.2. Cenário 2: Match TFT vs. ALLD (Exploração)

**Configuração:**
- Estratégias: [TFT, ALLD]
- Rodadas: 200
- PayoffMatrix: R=3, T=5, S=0, P=1

**Comportamento Esperado:**
- Rodada 1: TFT coopera, ALLD trai
- Rodadas 2-200: ambos traem
- Score TFT: 199, Score ALLD: 204

**Validação:** CA-02, CA-03, CA-04

### 3.3. Cenário 3: Match ALLC vs. ALLD (Exploração Total)

**Configuração:**
- Estratégias: [ALLC, ALLD]
- Rodadas: 200
- PayoffMatrix: R=3, T=5, S=0, P=1

**Comportamento Esperado:**
- ALLC sempre coopera, ALLD sempre trai
- Score ALLC: 0, Score ALLD: 1000

**Validação:** CA-02, CA-03, CA-04

### 3.4. Cenário 4: Torneio Round-Robin (4 estratégias)

**Configuração:**
- Estratégias: [ALLC, ALLD, TFT, RANDOM]
- Rodadas por match: 200
- PayoffMatrix: R=3, T=5, S=0, P=1

**Comportamento Esperado:**
- 6 matches executados
- TFT vence o torneio
- Ranking: TFT > RANDOM > ALLD > ALLC

**Validação:** CA-05, CA-06, CA-07

### 3.5. Cenário 5: Estratégia GRIM (Memória Infinita)

**Configuração:**
- Estratégias: [GRIM, ALLD]
- Rodadas: 200
- PayoffMatrix: R=3, T=5, S=0, P=1

**Comportamento Esperado:**
- Rodada 1: GRIM coopera, ALLD trai
- Rodadas 2-200: GRIM trai permanentemente (trigger ativado)
- Score GRIM: 199, Score ALLD: 204

**Validação:** CA-02, CA-08

### 3.6. Cenário 6: Estratégia PAVLOV (Win-Stay, Lose-Shift)

**Configuração:**
- Estratégias: [PAVLOV, TFT]
- Rodadas: 200
- PayoffMatrix: R=3, T=5, S=0, P=1

**Comportamento Esperado:**
- Ambos cooperam inicialmente
- Se ambos fazem mesma ação, PAVLOV coopera
- Convergência para cooperação mútua após algumas rodadas

**Validação:** CA-02, CA-08

### 3.7. Cenário 7: Performance QA-SCAL-01

**Configuração:**
- Estratégias: [TFT, ALLD, RANDOM, GRIM, PAVLOV]
- Rodadas: 250
- PayoffMatrix: R=3, T=5, S=0, P=1

**Comportamento Esperado:**
- Torneio com 5 estratégias: $\binom{5}{2} = 10$ matches
- Total de rodadas: $10 \times 250 = 2500$
- Tempo de execução: ≤ 120s

**Validação:** CA-09

### 3.8. Cenário 8: Reprodutibilidade (QA-REL-01)

**Configuração:**
- Mesmo torneio executado 2 vezes com mesmo seed
- Estratégias: [ALLC, ALLD, TFT, RANDOM]
- Rodadas: 200

**Comportamento Esperado:**
- Resultados idênticos (scores, rankings, históricos)

**Validação:** CA-10

---

## 4. Critérios de Aceitação Formais

| ID | Critério | Método de Verificação | Resultado Esperado |
|---|---|---|---|
| **CA-01** | Motor executa N rodadas conforme especificado | Contagem de rodadas no `GameHistory` | `len(rounds) == n_rounds` |
| **CA-02** | Payoffs calculados corretamente por rodada | Comparação com ground truth analítico | `abs(score - expected) < 1e-6` |
| **CA-03** | Score total = soma de payoffs por rodada | Verificação de invariante | `abs(total_score - sum(round_payoffs)) < 1e-9` |
| **CA-04** | Taxa de cooperação ∈ [0, 1] | Verificação de domínio | `0 <= coop_rate <= 1` |
| **CA-05** | Torneio round-robin executa todos os pares | Contagem de matches | `len(matches) == n*(n-1)/2` |
| **CA-06** | Ranking final ordenado por score total | Verificação de ordenação | `scores[i] >= scores[i+1]` |
| **CA-07** | TFT vence torneio clássico (Axelrod) | Comparação com ground truth | `ranking[0] == "TFT"` |
| **CA-08** | Estratégias com memória funcionam corretamente | Validação de GRIM, PAVLOV, TFT | Comportamento conforme especificação |
| **CA-09** | Performance QA-SCAL-01 (250 rodadas ≤ 120s) | Medição com `time.perf_counter()` | `elapsed_time <= 120.0` |
| **CA-10** | Reprodutibilidade (QA-REL-01) | Execução 2x com mesmo seed | Resultados idênticos |

---

## 5. Matriz de Rastreabilidade

| Requisito (UC-06) | Critério de Aceitação | Contrato de Dados | Código (Módulo) |
|---|---|---|---|
| Executar N rodadas | CA-01 | `IteratedGameSpec`, `GameHistory` | `engines/iterated_game.py` |
| Payoffs corretos | CA-02 | `RoundOutcome`, `GameHistory` | `engines/iterated_game.py` |
| Score total válido | CA-03 | `GameHistory.total_scores` | `engines/iterated_game.py` |
| Taxa de cooperação válida | CA-04 | `GameHistory.cooperation_rate` | `engines/iterated_game.py` |
| Torneio round-robin | CA-05 | `TournamentSpec`, `TournamentResult` | `engines/tournament.py` |
| Ranking ordenado | CA-06 | `TournamentResult.final_ranking` | `engines/tournament.py` |
| TFT vence torneio | CA-07 | — (cenário específico) | `engines/tournament.py` |
| Estratégias com memória | CA-08 | `Strategy` | `engines/strategies.py` |
| Performance QA-SCAL-01 | CA-09 | — (NFR) | `engines/tournament.py` |
| Reprodutibilidade | CA-10 | `IteratedGameSpec.seed` | `engines/iterated_game.py` |

---

## 6. Métricas de Validação Científica

| Métrica | Fórmula | Aplicação |
|---|---|---|
| **Erro de Score** | $|score_{simulated} - score_{expected}|$ | Comparação com ground truth analítico |
| **Acurácia de Ranking** | $\frac{\text{posições corretas}}{\text{total}}$ | Comparação com ranking esperado (Axelrod) |
| **Cooperação média** | $\frac{1}{n} \sum_i \text{coop\_rate}(S_i)$ | Nível de cooperação no torneio |
| **Estabilidade de Score** | $\sigma(\text{Score}(S_i))$ | Variabilidade da estratégia |
| **Tempo de execução** | $t_{elapsed}$ | Performance (QA-SCAL-01) |

---

## 7. Regras para Asserts de Ponto Flutuante (Obrigatórias)

Conforme lições aprendidas dos UCs anteriores (especialmente UC-04 e UC-05), **todos os asserts de float devem usar `math.isclose()` ou tolerância explícita**:

```python
# ERRADO (pode falhar por precisão numérica)
assert result.total_scores["TFT"] == 600.0
assert result.cooperation_rate["TFT"] == 1.0

# CORRETO (tolerância absoluta para valores inteiros)
assert math.isclose(result.total_scores["TFT"], 600.0, abs_tol=1e-9)

# CORRETO (tolerância relativa para valores não-nulos)
assert math.isclose(result.cooperation_rate["TFT"], 1.0, rel_tol=1e-6)

# CORRETO (tolerância absoluta para valores próximos de zero)
assert abs(result.total_scores["ALLC"] - 0.0) < 1e-9
```

---

## 8. Validação de Massa Sintética (Obrigatória)

Antes de executar testes, **validar que o PayoffMatrix satisfaz as condições de Dilema do Prisioneiro**:

```python
def validate_prisoners_dilemma(payoff_matrix):
    """Valida que a matriz satisfaz T > R > P > S e 2R > T + S."""
    R = payoff_matrix.payoffs["P1"]["C,C"]["P1"]
    T = payoff_matrix.payoffs["P1"]["D,C"]["P1"]
    S = payoff_matrix.payoffs["P1"]["C,D"]["P1"]
    P = payoff_matrix.payoffs["P1"]["D,D"]["P1"]
    
    assert T > R > P > S, f"Payoffs não satisfazem T > R > P > S: T={T}, R={R}, P={P}, S={S}"
    assert 2 * R > T + S, f"Payoffs não satisfazem 2R > T + S: 2R={2*R}, T+S={T+S}"
```

---

## 9. Aprovação e Gate de Transição

Este documento, em conjunto com o `R&D-UC06-ArchitectureDecision.md`, completa os **pré-requisitos obrigatórios (Must)** para a implementação do UC-06:

| Gap | Status |
|---|---|
| G-06 (critérios de aceitação) | ✅ Resolvido neste documento (seção 4) |
| G-07 (ground truth) | ✅ Resolvido neste documento (seções 2 e 3) |