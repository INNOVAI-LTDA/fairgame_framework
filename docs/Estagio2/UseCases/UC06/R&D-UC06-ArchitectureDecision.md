# Documento: `R&D-UC06-ArchitectureDecision.md` (UC06.0)

**Base referencial:** *SWEBOK v4* — capítulo 2 (*Software Design*), seção 2.2 (*Design Concepts*), seção 2.3 (*Design Principles*) e seção 2.4 (*Design Patterns*); *SWReq v3* — capítulo 3 (*Requirements Development*), seção 3.3 (*Requirements Validation*); *BABOK v3* — seção 6.2 (*Future State Description*).

---

## 1. Propósito e Contexto

Este documento formaliza as decisões arquiteturais para a implementação do **UC-06 (Jogos Iterativos com RoundLedger)**, que estende o framework FAIRGAME para suportar análise de jogos repetidos ao longo de múltiplas rodadas, com rastreamento de estratégias e evolução de cooperação.

### 1.1. Posicionamento no Framework

O UC-06 ocupa o **Nível 6** do framework FAIRGAME, conforme `R&D-FW-Proposal.md`:

| Nível | Paradigma | Motor | Critério de Ativação |
|---|---|---|---|
| 1 | Regras Rete + Fuzzy | `RuleFuzzyEngine` ✅ | Conformidade imediata |
| 2 | Bayesiano + Monte Carlo | `BayesianMCEngine` ✅ | Projeção de riscos |
| 3 | System Dynamics | `PMSDEngine` ✅ | Simulação de fluxos |
| 4 | Teoria dos Jogos (estática) | `GameTheoryEngine` ✅ | Equilíbrio estratégico |
| 5 | Active Inference + Streaming ML | `ActiveInferenceEngine` ✅ | Decisão sob concept drift |
| **6** | **Teoria dos Jogos (iterativa)** | **`IteratedGameEngine`** | **Análise de evolução de estratégias em jogos repetidos** |
| 7 | LLM Agent | `LLMAgentEngine` | Auditoria comportamental |

### 1.2. Escopo Definido (Opção A)

**Escopo confirmado:** Jogos iterativos com `RoundLedger`, reutilizando o núcleo do `GameTheoryEngine` (UC-04) e estendendo-o para suportar:

- ✅ Jogos repetidos com memória limitada (última rodada)
- ✅ Estratégias clássicas (Tit-for-Tat, Always Defect, Always Cooperate, Random)
- ✅ Torneios round-robin (todas contra todas)
- ✅ Análise de evolução de scores ao longo do tempo
- ✅ Performance QA-SCAL-01 (250 rodadas em ≤ 120s)
- ❌ MARL completo (postergado)
- ❌ Dec-POMDP (postergado)

### 1.3. Referência Científica

Conforme literatura clássica de Teoria dos Jogos iterativos:
- **Axelrod (1984)** — *The Evolution of Cooperation*: torneios de estratégias, emergência de cooperação
- **Nowak (2006)** — *Five Rules for the Evolution of Cooperation*
- **Wedekind & Milinski (1996)** — Estratégias em jogos iterados

---

## 2. Decisão Arquitetural Geral

### 2.1. Nome do Motor

**Decisão:** O motor será denominado **`IteratedGameEngine`**, diferenciado do `GameTheoryEngine` (UC-04) para manter separação de responsabilidades.

**Justificativa:**
- `GameTheoryEngine` cobre jogos estáticos (1 rodada): Shapley, Nash 2×2, Cournot
- `IteratedGameEngine` cobre jogos repetidos (múltiplas rodadas): memória, estratégias, torneios
- Padrão de composição (similar ao UC-05): novo motor reutiliza componentes do motor base

### 2.2. Paradigma de Modelagem

O UC-06 opera sob o paradigma de **Jogos Iterativos com Memória Limitada**, estruturado em 4 pilares:

| Pilar | Descrição | Implementação |
|---|---|---|
| **Jogadores** $P_i$ | Agentes com estratégias | Lista de `Player` com `strategy` |
| **Estratégias** $S_i$ | Regras de decisão baseadas em histórico | Função `decide(history) → action` |
| **Rodadas** $t$ | Execuções sequenciais do jogo | `RoundLedger` com histórico |
| **Payoffs** $u_i(t)$ | Recompensas por rodada | Matriz de payoffs 2×2 |

### 2.3. Arquitetura em 3 Camadas

```
┌─────────────────────────────────────────────────────────┐
│  Camada 3: Orquestração de Torneios                     │
│  - Round-robin (todos contra todos)                     │
│  - Análise de evolução de scores                        │
│  - Ranking final de estratégias                         │
└─────────────────────────────────────────────────────────┘
                          ▲
                          │ TournamentResult
                          │
┌─────────────────────────────────────────────────────────┐
│  Camada 2: Motor de Jogos Iterativos                    │
│  - Execução de N rodadas                                │
│  - Aplicação de estratégias (com memória)               │
│  - Acumulação de payoffs                                │
│  - Integração com RoundLedger                           │
└─────────────────────────────────────────────────────────┘
                          ▲
                          │ RoundOutcome
                          │
┌─────────────────────────────────────────────────────────┐
│  Camada 1: Núcleo de Jogos 2×2 (reutilizado UC-04)      │
│  - PayoffMatrix 2×2                                     │
│  - Cálculo de payoffs por perfil de ação                │
│  - Validação de contratos                               │
└─────────────────────────────────────────────────────────┘
```

### 2.4. Separação de Responsabilidades

| Módulo | Responsabilidade | Entrada | Saída |
|---|---|---|---|
| `GameTheoryEngine` (UC-04) | Núcleo de jogos 2×2 | `PayoffMatrix` | Payoffs por ação |
| `IteratedGameEngine` | Execução de rodadas | `IteratedGameSpec` | `GameHistory` |
| `TournamentEngine` | Orquestração de torneios | `TournamentSpec` | `TournamentResult` |
| `Strategy` (base) | Interface de estratégias | Histórico | Ação |

---

## 3. Fundamentação Matemática

### 3.1. Estratégias Clássicas

| Estratégia | Regra | Memória |
|---|---|---|
| **Always Cooperate (ALLC)** | Sempre cooperar | 0 |
| **Always Defect (ALLD)** | Sempre trair | 0 |
| **Tit-for-Tat (TFT)** | Começar cooperando; depois copiar última ação do oponente | 1 |
| **Random** | Escolher aleatoriamente (50/50) | 0 |
| **Grim Trigger** | Cooperar até primeira traição; depois sempre trair | ∞ |
| **Pavlov** | Cooperar se ambos fizeram mesma ação na última rodada | 1 |

### 3.2. Matriz de Payoffs (Dilema do Prisioneiro)

$$\begin{pmatrix} (R, R) & (S, T) \\ (T, S) & (P, P) \end{pmatrix}$$

Onde:
- $R$ = Reward (ambos cooperam)
- $T$ = Temptation (trair enquanto outro coopera)
- $S$ = Sucker (cooperar enquanto outro trai)
- $P$ = Punishment (ambos traem)

**Condição de Dilema do Prisioneiro:** $T > R > P > S$ e $2R > T + S$

### 3.3. Torneio Round-Robin

Para $n$ estratégias, cada par joga $k$ rodadas:

$$\text{Total de jogos} = \binom{n}{2} \cdot k = \frac{n(n-1)}{2} \cdot k$$

**Score final de estratégia $i$:**
$$\text{Score}(S_i) = \sum_{j \neq i} \sum_{t=1}^{k} u_i(t, S_i \text{ vs } S_j)$$

### 3.4. Métricas de Análise

| Métrica | Fórmula | Interpretação |
|---|---|---|
| **Cooperação média** | $\frac{1}{nk} \sum_{i,j,t} \mathbb{1}[a_i(t) = C]$ | Nível de cooperação no torneio |
| **Score médio por rodada** | $\frac{\text{Score}(S_i)}{k \cdot (n-1)}$ | Performance normalizada |
| **Estabilidade** | $\sigma(\text{Score}(S_i))$ | Variabilidade da estratégia |
| **Ranking** | $\text{argsort}(\text{Score})$ | Ordem de performance |

---

## 4. Contratos de Dados

### 4.1. Contrato `Strategy` (NOVO)

```python
class Strategy(BaseModel):
    """Estratégia de jogo iterativo."""
    
    model_config = ConfigDict(extra="forbid")
    
    strategy_id: str
    name: str
    memory_depth: int = Field(..., ge=0, description="Quantas rodadas anteriores a estratégia considera")
    
    @classmethod
    def all_cooperate(cls) -> "Strategy":
        return cls(strategy_id="ALLC", name="Always Cooperate", memory_depth=0)
    
    @classmethod
    def all_defect(cls) -> "Strategy":
        return cls(strategy_id="ALLD", name="Always Defect", memory_depth=0)
    
    @classmethod
    def tit_for_tat(cls) -> "Strategy":
        return cls(strategy_id="TFT", name="Tit-for-Tat", memory_depth=1)
    
    @classmethod
    def random(cls) -> "Strategy":
        return cls(strategy_id="RANDOM", name="Random", memory_depth=0)
    
    @classmethod
    def grim_trigger(cls) -> "Strategy":
        return cls(strategy_id="GRIM", name="Grim Trigger", memory_depth=-1)  # -1 = infinito
    
    @classmethod
    def pavlov(cls) -> "Strategy":
        return cls(strategy_id="PAVLOV", name="Pavlov", memory_depth=1)
```

### 4.2. Contrato `IteratedGameSpec` (NOVO)

```python
class IteratedGameSpec(BaseModel):
    """Especificação de um jogo iterativo."""
    
    model_config = ConfigDict(extra="forbid")
    
    game_id: str
    payoff_matrix: PayoffMatrix  # Reutilizado do UC-04
    strategies: List[Strategy] = Field(..., min_length=2)
    n_rounds: int = Field(..., ge=1, le=10000)
    seed: int = Field(default=42, ge=0)
```

### 4.3. Contrato `RoundOutcome` (NOVO)

```python
class RoundOutcome(BaseModel):
    """Resultado de uma rodada de jogo iterativo."""
    
    model_config = ConfigDict(extra="forbid")
    
    round_number: int = Field(..., ge=0)
    player_actions: Dict[str, str]  # {player_id: action}
    player_payoffs: Dict[str, float]  # {player_id: payoff}
```

### 4.4. Contrato `GameHistory` (NOVO)

```python
class GameHistory(BaseModel):
    """Histórico completo de um jogo iterativo."""
    
    model_config = ConfigDict(extra="forbid")
    
    game_id: str
    strategy_ids: List[str]
    rounds: List[RoundOutcome]
    
    # Estatísticas agregadas
    total_scores: Dict[str, float]  # Score acumulado por estratégia
    average_scores: Dict[str, float]  # Score médio por rodada
    cooperation_rate: Dict[str, float]  # Taxa de cooperação por estratégia
    total_rounds: int
```

### 4.5. Contrato `TournamentSpec` (NOVO)

```python
class TournamentSpec(BaseModel):
    """Especificação de um torneio round-robin."""
    
    model_config = ConfigDict(extra="forbid")
    
    tournament_id: str
    payoff_matrix: PayoffMatrix
    strategies: List[Strategy] = Field(..., min_length=2)
    n_rounds_per_match: int = Field(..., ge=1, le=10000)
    seed: int = Field(default=42, ge=0)
```

### 4.6. Contrato `TournamentResult` (NOVO)

```python
class TournamentResult(BaseModel):
    """Resultado de um torneio round-robin."""
    
    model_config = ConfigDict(extra="forbid")
    
    tournament_id: str
    strategy_ids: List[str]
    
    # Resultados por match
    match_histories: Dict[str, GameHistory]  # "{S1}_vs_{S2}" → history
    
    # Resultados agregados
    final_scores: Dict[str, float]  # Score total por estratégia
    final_ranking: List[str]  # Estratégias ordenadas por score (maior primeiro)
    
    # Métricas do torneio
    overall_cooperation_rate: float
    total_matches: int
    total_rounds: int
    
    # Metadados
    seed: int
    computation_time_ms: float
```

---

## 5. Especificação do Motor

### 5.1. Algoritmo Principal (IteratedGameEngine)

```python
def run_iterated_game(self, spec: IteratedGameSpec) -> GameHistory:
    # 1. Inicializar históricos vazios para cada jogador
    histories = {s.strategy_id: [] for s in spec.strategies}
    
    # 2. Executar N rodadas
    rounds = []
    for t in range(spec.n_rounds):
        # 2.1. Cada estratégia decide sua ação baseada no histórico
        actions = {}
        for strategy in spec.strategies:
            action = self._apply_strategy(
                strategy=strategy,
                opponent_history=histories[opponent_id(strategy)],
                round_number=t,
            )
            actions[strategy.strategy_id] = action
        
        # 2.2. Calcular payoffs baseado nas ações
        payoffs = self._compute_payoffs(
            actions=actions,
            payoff_matrix=spec.payoff_matrix,
        )
        
        # 2.3. Registrar rodada
        rounds.append(RoundOutcome(
            round_number=t,
            player_actions=actions,
            player_payoffs=payoffs,
        ))
        
        # 2.4. Atualizar históricos
        for strategy_id, action in actions.items():
            histories[strategy_id].append(action)
    
    # 3. Calcular estatísticas agregadas
    return self._aggregate_statistics(spec, rounds)
```

### 5.2. Algoritmo de Torneio

```python
def run_tournament(self, spec: TournamentSpec) -> TournamentResult:
    match_histories = {}
    final_scores = {s.strategy_id: 0.0 for s in spec.strategies}
    
    # Round-robin: todos contra todos
    for i, s1 in enumerate(spec.strategies):
        for s2 in spec.strategies[i+1:]:
            # Criar spec de jogo individual
            game_spec = IteratedGameSpec(
                game_id=f"{s1.strategy_id}_vs_{s2.strategy_id}",
                payoff_matrix=spec.payoff_matrix,
                strategies=[s1, s2],
                n_rounds=spec.n_rounds_per_match,
                seed=spec.seed,
            )
            
            # Executar jogo
            history = self.run_iterated_game(game_spec)
            match_key = f"{s1.strategy_id}_vs_{s2.strategy_id}"
            match_histories[match_key] = history
            
            # Acumular scores
            final_scores[s1.strategy_id] += history.total_scores[s1.strategy_id]
            final_scores[s2.strategy_id] += history.total_scores[s2.strategy_id]
    
    # Ranking final
    final_ranking = sorted(final_scores, key=final_scores.get, reverse=True)
    
    return TournamentResult(...)
```

### 5.3. Invariantes Matemáticos

| Invariante | Fórmula | Tolerância |
|---|---|---|
| Soma de payoffs por rodada | $u_1(t) + u_2(t) \in \{2R, T+S, T+S, 2P\}$ | `abs_tol=1e-9` |
| Score total = soma de payoffs | $\text{Score}(S_i) = \sum_t u_i(t)$ | `abs_tol=1e-9` |
| Taxa de cooperação ∈ [0, 1] | $0 \leq \text{coop\_rate} \leq 1$ | — |
| Ranking tem todas estratégias | $\text{len(ranking)} = n$ | — |
| Dilema do Prisioneiro válido | $T > R > P > S$ e $2R > T + S$ | Validação no contrato |

---

## 6. Estratégias Implementadas

### 6.1. Especificação de Cada Estratégia

| Estratégia | Função `decide(history)` | Memória |
|---|---|---|
| ALLC | `return "C"` | 0 |
| ALLD | `return "D"` | 0 |
| TFT | `return history[-1] if history else "C"` | 1 |
| RANDOM | `return rng.choice(["C", "D"])` | 0 |
| GRIM | `return "D" if "D" in history else "C"` | ∞ |
| PAVLOV | `return "C" if history[-1] == my_last else "D"` | 1 |

### 6.2. Extensibilidade

O framework permite que usuários definam estratégias customizadas via:

```python
class CustomStrategy(Strategy):
    strategy_id: str
    name: str
    memory_depth: int
    decision_rule: str  # Expressão avaliável ou referência a função
```

---

## 7. Riscos e Mitigações

| Risco | Severidade | Mitigação |
|---|---|---|
| Performance em torneios grandes (n > 20) | Média | QA-SCAL-01 valida 250 rodadas; limitar n ≤ 20 inicialmente |
| Estratégias com memória infinita (GRIM) consomem muita memória | Baixa | Armazenar apenas flag `has_been_betrayed` |
| PayoffMatrix inválida (não-Dilema do Prisioneiro) | Alta | Validação no contrato: $T > R > P > S$ |
| Empates no ranking final | Baixa | Critério de desempate: score médio por rodada |
| Asserts de ponto flutuante falham | Alta | Usar `math.isclose()` (lição UC-04/05) |
| Ground truth de torneio difícil de validar | Alta | Usar resultados conhecidos da literatura (Axelrod 1984) |

---

## 8. Ground Truth para Validação

### 8.1. Cenário de Validação (Axelrod 1984)

**Configuração:**
- 4 estratégias: ALLC, ALLD, TFT, RANDOM
- PayoffMatrix: R=3, T=5, S=0, P=1 (Dilema do Prisioneiro clássico)
- 200 rodadas por match
- Torneio round-robin

**Resultados esperados (baseado em Axelrod):**
1. **TFT vence o torneio** (maior score total)
2. **ALLD tem score médio baixo** (explora ALLC mas é explorada por TFT)
3. **ALLC tem score muito baixo** (explorada por ALLD)
4. **RANDOM tem score intermediário-baixo**
5. **Taxa de cooperação média ≈ 50-60%**

### 8.2. Validação Analítica

**Match TFT vs. TFT:**
- Ambos cooperam em todas as rodadas
- Score: $200 \times R = 600$ cada

**Match TFT vs. ALLD:**
- Rodada 1: TFT=C, ALLD=D → TFT=0, ALLD=5
- Rodadas 2-200: TFT=D, ALLD=D → TFT=1, ALLD=1 (199 rodadas)
- Score TFT: $0 + 199 \times 1 = 199$
- Score ALLD: $5 + 199 \times 1 = 204$

**Match ALLC vs. ALLD:**
- Todas as 200 rodadas: ALLC=C, ALLD=D
- Score ALLC: $200 \times 0 = 0$
- Score ALLD: $200 \times 5 = 1000$

---

## 9. Rastreabilidade

| Decisão | Artefato de Origem | Artefato de Destino |
|---|---|---|
| Nome: `IteratedGameEngine` | Decisão arquitetural | Seção 2.1 |
| Arquitetura em 3 camadas | SWEBOK v4 Cap. 2 (Design Patterns) | Seção 2.3 |
| Reutilização do `GameTheoryEngine` | Decisão de composição (padrão UC-05) | Seção 2.3 |
| 6 estratégias clássicas | Axelrod (1984) | Seção 6 |
| Contratos `Strategy`, `IteratedGameSpec`, etc. | SWReq v3 Cap. 3 | Seção 4 |
| Ground truth de Axelrod | Axelrod (1984) | Seção 8 |
| QA-SCAL-01 (250 rodadas ≤ 120s) | `R&D-QualityAttributes.md` | Seção 7 |
| Lições aprendidas UC-04/05 | `R&D-UC05B-ImplementationReport.md` | Seção 7 |

---

## 10. Aprovação

Este documento formaliza as decisões arquiteturais para o UC-06, com:

- ✅ Motor `IteratedGameEngine` como nova entidade (separação de responsabilidades)
- ✅ Arquitetura em 3 camadas (núcleo UC-04 + iterativo + torneios)
- ✅ 6 estratégias clássicas (ALLC, ALLD, TFT, RANDOM, GRIM, PAVLOV)
- ✅ 6 contratos Pydantic rigorosos
- ✅ Ground truth validado (Axelrod 1984)
- ✅ Invariantes matemáticos definidos
- ✅ Lições aprendidas dos UCs anteriores incorporadas

**Próximos passos:**
1. **UC06.1:** `R&D-UC06-AcceptanceCriteria.md` (critérios de aceitação)
2. **UC06.2:** Implementação dos contratos e do `IteratedGameEngine`
3. **UC06.3:** `tests/test_iterated_game.py` (suite de testes)
4. **UC06.4:** Atualização de `tests/test_quality_attributes.py` (QA-PERF-01, QA-SCAL-01)
5. **UC06.5:** `R&D-UC06-ImplementationReport.md` (relatório de implementação)
6. **UC06.6:** Atualização de `R&D-TraceabilityMatrix.md` (UC-06 → ✅)
