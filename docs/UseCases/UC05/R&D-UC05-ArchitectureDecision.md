# Documento: `R&D-UC05-ArchitectureDecision.md` (UC05.0)

**Base referencial:** *SWEBOK v4* — capítulo 2 (*Software Design*), seção 2.2 (*Design Concepts*), seção 2.3 (*Design Principles*) e seção 2.4 (*Design Patterns*); *SWReq v3* — capítulo 3 (*Requirements Development*), seção 3.3 (*Requirements Validation*).

---

## 1. Propósito e Contexto

Este documento formaliza as decisões arquiteturais para a implementação do **UC-05 (Decisão Descentralizada sob Concept Drift)**, seguindo o escopo reduzido definido em `R&D-UC05-Planning.md` (v3.0): implementação sequencial das **Opções B e A**, excluindo a Opção C (Deep Learning).

### 1.1. Posicionamento no Framework

O UC-05 ocupa o **Nível 5** do framework FAIRGAME, conforme `R&D-FW-Proposal.md`:

| Nível | Paradigma | Motor | Critério de Ativação |
|---|---|---|---|
| 1 | Regras Rete + Fuzzy | `RuleFuzzyEngine` ✅ | Conformidade imediata |
| 2 | Bayesiano + Monte Carlo | `BayesianMCEngine` ✅ | Projeção de riscos |
| 3 | System Dynamics | `PMSDEngine` ✅ | Simulação de fluxos |
| 4 | Teoria dos Jogos | `GameTheoryEngine` ✅ | Equilíbrio estratégico |
| **5** | **Active Inference + Streaming ML** | **`ActiveInferenceEngine`** | **Filiais sob observabilidade parcial e mudanças bruscas de regime** |
| 6 | MARL / Dec-POMDP | `DecisionEngine` | Alocação dinâmica |
| 7 | LLM Agent | `LLMAgentEngine` | Auditoria comportamental |

### 1.2. Referência Científica

Conforme `R&D-FW-Proposal.md` e `R&D-UseCase.md`, o UC-05 é baseado em **Mancinelli et al. (2026)**, que propõe agentes de Active Inference operando em ambientes parcialmente observáveis e não estacionários, com adaptação online via Streaming ML.

---

## 2. Decisão Arquitetural Geral

### 2.1. Nome do Motor

**Decisão:** O motor será denominado **`ActiveInferenceEngine`**, conforme especificação original no `R&D-FW-Proposal.md`.

**Justificativa:** Alinhamento direto com a literatura de Active Inference (Friston, 2010; Mancinelli et al., 2026) e consistência com os demais motores (`RuleFuzzyEngine`, `BayesianMCEngine`, `PMSDEngine`, `GameTheoryEngine`).

### 2.2. Paradigma de Modelagem

O UC-05 opera sob o paradigma de **POMDP (Partially Observable Markov Decision Process) + Active Inference + Streaming ML**, estruturado em 4 pilares:

| Pilar | Descrição | Implementação |
|---|---|---|
| **Estados latentes** $D_t$ | Variáveis não observáveis do ambiente corporativo | Distribuição categórica sobre $n_{states}$ estados |
| **Observações** $O_t$ | Sinais ruidosos recebidos do ambiente | Distribuição categórica sobre $n_{obs}$ observações |
| **Ações/Políticas** $u_t$ / $\pi$ | Decisões disponíveis ao agente | Conjunto discreto de $n_{actions}$ ações |
| **Preferências** $C(t)$ | Objetivos do agente (podem mudar com drift) | Distribuição categórica sobre observações, **atualizada online** |

### 2.3. Arquitetura em Duas Camadas

```
┌─────────────────────────────────────────────────────────┐
│  Camada 2: Streaming ML (Opção A apenas)                │
│  - Detecção de concept drift (CUSUM, KS, média móvel)   │
│  - Atualização online de C(t)                           │
│  - Integração com RoundLedger para feedback temporal    │
└─────────────────────────────────────────────────────────┘
                          ▲
                          │ C(t) atualizado
                          │
┌─────────────────────────────────────────────────────────┐
│  Camada 1: Núcleo de Active Inference (Opção B + A)     │
│  - Minimização de VFE (atualização de crenças)          │
│  - Minimização de EFE (seleção de políticas)            │
│  - Matrizes POMDP: A, B, C, D                           │
└─────────────────────────────────────────────────────────┘
```

---

## 3. Fundamentação Matemática

### 3.1. Matrizes do POMDP

| Matriz | Significado | Dimensão | Restrição |
|---|---|---|---|
| **A** (verossimilhança) | $p(O_t \mid D_t)$ — probabilidade de observação dado estado | $[n_{states} \times n_{obs}]$ | Cada linha soma 1.0 |
| **B** (transição) | $p(D_{t+1} \mid D_t, u_t)$ — transição de estado sob ação | $[n_{actions} \times n_{states} \times n_{states}]$ | Cada "fatia" soma 1.0 |
| **C** (preferências) | $p(O_t)$ — distribuição de preferência sobre observações | $[n_{obs}]$ | Soma 1.0 |
| **D** (inicial) | $p(D_0)$ — crença inicial sobre estado | $[n_{states}]$ | Soma 1.0 |

### 3.2. Energia Livre Variacional (VFE) — Atualização de Crenças

Para atualizar a crença sobre o estado $D_t$ dado observação $O_t$, o agente minimiza a VFE:

$$F = D_{KL}[q(D_t) \parallel p(D_t \mid O_t)] - \ln p(O_t)$$

Onde:
- $q(D_t)$ é a distribuição aproximada (reconhecimento)
- $p(D_t \mid O_t)$ é a posteriori verdadeira via Bayes
- $D_{KL}$ é a divergência de Kullback-Leibler

**Formulação computacional (Free Energy):**

$$F = \sum_{d} q(d) \left[ \ln q(d) - \ln p(O_t \mid d) - \ln p(d) \right]$$

Onde $p(d)$ é a prior (derivada de $B$ e crença em $t-1$).

**Minimização:** Via descida gradiente ou iteração de ponto fixo (message passing).

### 3.3. Energia Livre Esperada (EFE) — Seleção de Políticas

Para selecionar a política $\pi$ que minimiza EFE:

$$G(\pi) = \underbrace{\mathbb{E}_{q(O, D \mid \pi)}[\ln q(D \mid O, \pi) - \ln q(D \mid \pi)]}_{\text{Valor epistêmico (redução de incerteza)}} - \underbrace{\mathbb{E}_{q(O \mid \pi)}[\ln p(O) - \ln q(O \mid \pi)]}_{\text{Valor pragmático (maximização de recompensa)}}$$

Onde:
- **Primeiro termo (epistêmico):** Informação ganha ao executar $\pi$
- **Segundo termo (pragmático):** Quão bem $\pi$ atende às preferências $C(t)$

**Seleção de política:** $\pi^* = \arg\min_\pi G(\pi)$, com ação $u_t$ derivada de $\pi^*$.

### 3.4. Detecção de Concept Drift (Opção A)

Para a Opção A, o módulo de Streaming ML detecta mudanças em $C(t)$ usando métodos estatísticos:

#### 3.4.1. CUSUM (Cumulative Sum)

$$S_t = \max(0, S_{t-1} + (x_t - \mu_0) - k)$$

Onde:
- $x_t$ é a observação no tempo $t$
- $\mu_0$ é a média de referência (baseline)
- $k$ é a tolerância (tipicamente $k = 0.5 \cdot \delta / \sigma$)
- Drift detectado quando $S_t > h$ (threshold)

#### 3.4.2. Kolmogorov-Smirnov (KS)

Teste não-paramétrico que compara a distribuição empírica atual com a baseline:

$$D_{KS} = \max_x |F_n(x) - F_0(x)|$$

Drift detectado quando $D_{KS} > D_{critical}(\alpha)$ para nível de significância $\alpha$.

#### 3.4.3. Atualização de C(t)

Após detecção de drift, $C(t)$ é atualizado via **média móvel exponencial**:

$$C(t+1) = \alpha \cdot C_{observed}(t) + (1 - \alpha) \cdot C(t)$$

Onde $\alpha \in (0, 1]$ é o fator de suavização (tipicamente $\alpha = 0.1$ a $0.3$).

---

## 4. Contratos de Dados

### 4.1. Contrato de Entrada: `AIFMatrices`

```python
class AIFMatrices(BaseModel):
    """Matrizes do POMDP para Active Inference."""
    
    model_config = ConfigDict(extra="forbid")
    
    # Matriz A: p(O|D) — verossimilhança
    # Dimensão: [n_states][n_obs]
    # Restrição: soma de cada linha = 1.0
    A: List[List[float]]
    
    # Matriz B: p(D'|D,u) — transição
    # Dimensão: [n_actions][n_states][n_states]
    # Restrição: soma de cada "fatia" [a][d] = 1.0
    B: List[List[List[float]]]
    
    # Matriz C: p(O) — preferências
    # Dimensão: [n_obs]
    # Restrição: soma = 1.0
    C: List[float]
    
    # Matriz D: p(D_0) — crença inicial
    # Dimensão: [n_states]
    # Restrição: soma = 1.0
    D: List[float]
    
    n_states: int = Field(..., ge=2, le=20)
    n_obs: int = Field(..., ge=2, le=20)
    n_actions: int = Field(..., ge=2, le=10)
```

### 4.2. Contrato de Entrada: `AgentProfile`

```python
class AgentProfile(BaseModel):
    """Perfil de um agente de Active Inference."""
    
    model_config = ConfigDict(extra="forbid")
    
    agent_id: str
    engine_type: str = Field(default="active_inference", const=True)
    aif_matrices: AIFMatrices
    
    # Hiperparâmetros de inferência
    vfe_tolerance: float = Field(default=1e-6, gt=0)
    max_vfe_iterations: int = Field(default=100, ge=1, le=1000)
    efe_temperature: float = Field(default=1.0, gt=0)  # softmax temperature
    
    # Hiperparâmetros de Streaming ML (Opção A)
    drift_detection_method: str = Field(default="cusum")  # "cusum", "ks", "ensemble"
    drift_threshold: float = Field(default=5.0, gt=0)  # para CUSUM
    ema_alpha: float = Field(default=0.2, gt=0, le=1)  # para atualização de C(t)
```

### 4.3. Contrato de Saída: `InferenceResult`

```python
class InferenceResult(BaseModel):
    """Resultado de um passo de inferência ativa."""
    
    model_config = ConfigDict(extra="forbid")
    
    agent_id: str
    timestep: int = Field(..., ge=0)
    
    # Crenças atualizadas (posterior sobre estados)
    posterior_beliefs: List[float] = Field(..., description="q(D_t)")
    
    # Energias calculadas
    vfe: float = Field(..., description="Energia Livre Variacional")
    efe_per_policy: Dict[str, float] = Field(..., description="{policy_id: G(pi)}")
    
    # Ação e política selecionadas
    selected_action: str
    selected_policy: str
    
    # Observação recebida
    observation: str
    
    # Concept drift (Opção A apenas; para Opção B, todos False/None)
    drift_detected: bool = False
    c_prior: Optional[List[float]] = None  # C(t-1)
    c_posterior: Optional[List[float]] = None  # C(t) após atualização
    
    # Metadados
    seed: int = Field(..., ge=0)
    computation_time_ms: float = Field(..., ge=0)
    vfe_iterations_used: int = Field(..., ge=1)
    converged: bool = Field(..., description="VFE convergiu dentro da tolerância")
```

### 4.4. Contrato de Saída: `InferenceSequence`

```python
class InferenceSequence(BaseModel):
    """Sequência temporal de resultados de inferência ativa."""
    
    model_config = ConfigDict(extra="forbid")
    
    agent_id: str
    results: List[InferenceResult]
    
    # Estatísticas agregadas
    total_drift_events: int = Field(..., ge=0)
    mean_vfe: float = Field(..., ge=0)
    mean_computation_time_ms: float = Field(..., ge=0)
    
    # Metadados
    seed: int = Field(..., ge=0)
    total_timesteps: int = Field(..., ge=1)
```

---

## 5. Especificação da Opção B (Active Inference Puro)

### 5.1. Escopo

- Implementação completa de VFE para atualização de crenças
- Implementação completa de EFE para seleção de políticas
- Matrizes A, B, C, D estáticas (C não muda ao longo do tempo)
- Sem detecção de concept drift

### 5.2. Algoritmo Principal

```python
def infer_step(self, observation: str, timestep: int) -> InferenceResult:
    # 1. Calcular prior a partir de B e crença anterior
    prior = self._compute_prior(self.beliefs, self.matrices.B)
    
    # 2. Minimizar VFE para atualizar crenças
    posterior, vfe, iterations = self._minimize_vfe(
        observation=observation,
        prior=prior,
        likelihood=self.matrices.A,
    )
    
    # 3. Calcular EFE para cada política
    efe_per_policy = {}
    for policy_id, policy in self.policies.items():
        efe_per_policy[policy_id] = self._compute_efe(
            policy=policy,
            posterior=posterior,
            preferences=self.matrices.C,
        )
    
    # 4. Selecionar política que minimiza EFE
    selected_policy = min(efe_per_policy, key=efe_per_policy.get)
    selected_action = self.policies[selected_policy].action
    
    # 5. Atualizar crenças para próximo timestep
    self.beliefs = posterior
    
    return InferenceResult(...)
```

### 5.3. Invariantes Matemáticos (para validação)

| Invariante | Fórmula | Tolerância |
|---|---|---|
| Soma das crenças | $\sum_d q(d) = 1.0$ | `abs_tol=1e-6` |
| VFE não-negativa | $F \geq 0$ | `abs_tol=1e-9` |
| Matriz A válida | $\sum_o A[d, o] = 1.0 \ \forall d$ | `abs_tol=1e-6` |
| Matriz B válida | $\sum_{d'} B[a, d, d'] = 1.0 \ \forall a, d$ | `abs_tol=1e-6` |
| Matriz C válida | $\sum_o C[o] = 1.0$ | `abs_tol=1e-6` |
| Matriz D válida | $\sum_d D[d] = 1.0$ | `abs_tol=1e-6` |

---

## 6. Especificação da Opção A (Núcleo + Streaming ML)

### 6.1. Escopo

- Tudo da Opção B
- Detecção de concept drift em $C(t)$
- Atualização online de $C(t)$ via EMA
- Integração com `RoundLedger` para feedback temporal

### 6.2. Módulo `StreamingML` (Novo)

```python
class StreamingMLDetector:
    """Detector de concept drift baseado em métodos estatísticos."""
    
    def __init__(self, method: str = "cusum", threshold: float = 5.0):
        self.method = method
        self.threshold = threshold
        self.baseline: Optional[List[float]] = None
        self.cusum_statistic: float = 0.0
        self.window: List[float] = []
    
    def update(self, observation_distribution: List[float]) -> bool:
        """Atualiza detector e retorna True se drift detectado."""
        if self.baseline is None:
            self.baseline = observation_distribution.copy()
            return False
        
        if self.method == "cusum":
            return self._cusum_update(observation_distribution)
        elif self.method == "ks":
            return self._ks_update(observation_distribution)
        elif self.method == "ensemble":
            return self._ensemble_update(observation_distribution)
        else:
            raise ValueError(f"Método desconhecido: {self.method}")
    
    def reset_baseline(self, new_baseline: List[float]):
        """Reseta baseline após detecção de drift."""
        self.baseline = new_baseline.copy()
        self.cusum_statistic = 0.0
        self.window.clear()
```

### 6.3. Algoritmo Principal (Opção A)

```python
def infer_step_with_drift(self, observation: str, timestep: int) -> InferenceResult:
    c_prior = self.matrices.C.copy()
    
    # 1. Detectar drift em C(t)
    drift_detected = self.streamer.update(self._observation_to_distribution(observation))
    
    if drift_detected:
        # Atualizar C(t) via EMA
        observed_distribution = self._observation_to_distribution(observation)
        new_c = [
            self.ema_alpha * obs + (1 - self.ema_alpha) * prior
            for obs, prior in zip(observed_distribution, self.matrices.C)
        ]
        self.matrices.C = new_c
        self.streamer.reset_baseline(new_c)
    
    # 2. Executar inferência normal (como Opção B)
    result = self.infer_step(observation, timestep)
    
    # 3. Enriquecer resultado com informações de drift
    result.drift_detected = drift_detected
    result.c_prior = c_prior
    result.c_posterior = self.matrices.C.copy()
    
    return result
```

### 6.4. Invariantes Adicionais (Opção A)

| Invariante | Fórmula | Tolerância |
|---|---|---|
| C(t) válida após atualização | $\sum_o C(t)[o] = 1.0$ | `abs_tol=1e-6` |
| Detecção em tempo hábil | $t_{detect} \leq t_{change} + 5$ | — |
| Sem drift falso em cenário estável | $P(\text{false positive}) < 0.05$ | — |

---

## 7. Riscos e Mitigações

| Risco | Severidade | Mitigação |
|---|---|---|
| Instabilidade numérica em VFE (log de probabilidades próximas de zero) | Alta | Usar log-sum-exp trick; adicionar $\epsilon = 10^{-12}$ antes do log |
| VFE não converge dentro de `max_vfe_iterations` | Média | Retornar `converged=False` e usar crenças uniformes como fallback |
| Falsos positivos na detecção de drift (Opção A) | Média | Usar ensemble de métodos (CUSUM + KS) com votação majoritária |
| Performance com muitos estados/ações | Média | Limitar $n_{states} \leq 20$, $n_{actions} \leq 10$ (validado no contrato) |
| Matriz B mal condicionada (transições impossíveis) | Alta | Validar que cada linha tem pelo menos uma transição > 0 |
| Asserts de ponto flutuante falham | Alta | Usar `math.isclose()` obrigatoriamente (lição dos UCs anteriores) |

---

## 8. Rastreabilidade

| Decisão | Artefato de Origem | Artefato de Destino |
|---|---|---|
| Nome do motor: `ActiveInferenceEngine` | `R&D-FW-Proposal.md` (UC-05) | Seção 2.1 |
| Paradigma POMDP + AIF + Streaming ML | `R&D-UseCase.md` (UC-05) | Seção 2.2 |
| Equações VFE/EFE | Friston (2010); Mancinelli et al. (2026) | Seção 3 |
| Contratos `AIFMatrices`, `AgentProfile`, `InferenceResult` | `R&D-UC05-Planning.md` (v3.0) | Seção 4 |
| Opção B (AIF puro) | `R&D-UC05-Planning.md` (v3.0) | Seção 5 |
| Opção A (AIF + Streaming ML) | `R&D-UC05-Planning.md` (v3.0) | Seção 6 |
| Detecção de drift via CUSUM/KS | Literatura de Streaming ML | Seção 3.4, 6.2 |
| Lições aprendidas (asserts de float) | UC-04 (Cournot) | Seção 5.3, 6.4, 7 |

---

## 9. Aprovação

Este documento formaliza as decisões arquiteturais para a implementação do UC-05, com escopo reduzido para 2 opções sequenciais (B → A), fundamentadas em:

- **Base matemática sólida:** VFE e EFE conforme literatura de Active Inference
- **Contratos Pydantic rigorosos:** Validação de invariantes (soma = 1.0, domínios)
- **Estratégia de Streaming ML funcional:** CUSUM + KS + EMA (sem dependências pesadas)
- **Lições aprendidas incorporadas:** Asserts de float, validação de massa, tratamento de corner solutions

**Próximos passos:**
1. **UC05.1:** `R&D-UC05B-AcceptanceCriteria.md` (critérios de aceitação da Opção B)
2. **UC05.2:** Implementação dos contratos e do núcleo do `ActiveInferenceEngine`
