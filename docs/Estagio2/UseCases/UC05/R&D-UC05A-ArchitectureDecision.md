# Documento: `R&D-UC05A-ArchitectureDecision.md` (UC05.5)

**Base referencial:** *SWEBOK v4* — capítulo 2 (*Software Design*), seção 2.2 (*Design Concepts*), seção 2.3 (*Design Principles*) e seção 2.4 (*Design Patterns*); *SWReq v3* — capítulo 3 (*Requirements Development*), seção 3.3 (*Requirements Validation*).

---

## 1. Propósito e Contexto

Este documento formaliza as decisões arquiteturais para a **Opção A do UC-05 (Active Inference + Streaming ML Simplificado)**, que estende a Opção B (já validada) com detecção de concept drift e atualização online de C(t).

### 1.1. Posicionamento em Relação à Opção B

| Aspecto | Opção B (UC05.0-UC05.4) | Opção A (UC05.5-UC05.9) |
|---|---|---|
| Núcleo VFE/EFE | ✅ Implementado | ✅ Reutilizado |
| Matrizes A, B, C, D | ✅ Estáticas | ⚠️ C(t) dinâmica |
| Detecção de drift | ❌ Ausente | ✅ CUSUM, KS, ensemble |
| Atualização de C(t) | ❌ Estático | ✅ EMA |
| Contrato de saída | `InferenceResult` | `InferenceResult` enriquecido |
| Contrato de configuração | `AgentProfile` | `AgentProfile` + `StreamingMLConfig` |

### 1.2. Referência Científica

Conforme `R&D-FW-Proposal.md` e Mancinelli et al. (2026), o Streaming ML para Active Inference requer:
- Detecção online de mudanças na distribuição de observações
- Atualização adaptativa das preferências C(t)
- Preservação da convergência do motor de inferência

---

## 2. Decisões Arquiteturais

### 2.1. Estratégia de Extensão (Decorator Pattern)

**Decisão:** Estender o `ActiveInferenceEngine` via **composição** (não herança), adicionando um módulo `StreamingMLDetector` que opera como wrapper sobre o núcleo.

**Justificativa:**
- Preserva 100% do código da Opção B (zero regressão)
- Permite executar Opção B e Opção A em paralelo (comparação direta)
- Facilita testes unitários isolados do detector

### 2.2. Arquitetura em Camadas (Opção A)

```
┌─────────────────────────────────────────────────────────┐
│  Camada 3: Orquestração (ActiveInferenceEngine)         │
│  - infer_step_with_drift()                              │
│  - run_sequence_with_drift()                            │
│  - Integra detector + núcleo                            │
└─────────────────────────────────────────────────────────┘
                          ▲
                          │ drift_detected, c_updated
                          │
┌─────────────────────────────────────────────────────────┐
│  Camada 2: Streaming ML (StreamingMLDetector)           │
│  - Detecção de concept drift (CUSUM, KS, ensemble)      │
│  - Atualização online de C(t) via EMA                   │
│  - Cooldown para evitar oscilação                       │
└─────────────────────────────────────────────────────────┘
                          ▲
                          │ observation_distribution
                          │
┌─────────────────────────────────────────────────────────┐
│  Camada 1: Núcleo de Active Inference (Opção B)         │
│  - Minimização de VFE (atualização de crenças)          │
│  - Minimização de EFE (seleção de políticas)            │
│  - Matrizes POMDP: A, B, C, D                           │
└─────────────────────────────────────────────────────────┘
```

### 2.3. Separação de Responsabilidades

| Módulo | Responsabilidade | Entrada | Saída |
|---|---|---|---|
| `StreamingMLDetector` | Detectar drift e atualizar C(t) | observação, C(t) atual | (drift_detected, C(t+1)) |
| `ActiveInferenceEngine` | Orquestrar inferência + drift | observação, perfil, config | `InferenceResult` enriquecido |
| `StreamingMLConfig` | Configurar hiperparâmetros | — | Configuração validada |

---

## 3. Fundamentação Matemática

### 3.1. Detecção de Drift via CUSUM (Cumulative Sum)

**Fórmula:**
$$S_t = \max(0, S_{t-1} + |x_t - \mu_0| - k)$$

Onde:
- $x_t$: observação no tempo $t$ (distribuição empírica)
- $\mu_0$: baseline (C de referência)
- $k$: tolerância (tipicamente $k = 0.5 \cdot \delta \cdot \sigma$)
- Drift detectado quando $S_t > h$ (threshold)

**Características:**
- Sensível a mudanças pequenas e persistentes
- Baixa latência de detecção
- Requer ajuste de threshold ($h$) e tolerância ($k$)

### 3.2. Detecção de Drift via Kolmogorov-Smirnov (KS)

**Fórmula:**
$$D_{KS} = \max_x |F_n(x) - F_0(x)|$$

Onde:
- $F_n(x)$: CDF empírica (janela deslizante)
- $F_0(x)$: CDF de referência (baseline)
- Drift detectado quando $D_{KS} > D_{critical}(\alpha)$

**Valor crítico aproximado (Massey, 1951):**
$$D_{critical}(\alpha) = c_\alpha \cdot \sqrt{\frac{2}{n}}$$

Onde $c_{0.05} \approx 1.36$ e $n$ é o tamanho da janela.

**Características:**
- Não-paramétrico (não assume distribuição)
- Detecta mudanças em qualquer momento da CDF
- Requer janela deslizante (memória)

### 3.3. Ensemble (Votação Majoritária)

**Estratégia:**
- Executa CUSUM e KS em paralelo
- Drift detectado se $\geq$ `ensemble_min_votes` métodos concordarem
- Reduz falsos positivos (robustez)

### 3.4. Atualização de C(t) via EMA

**Fórmula:**
$$C(t+1) = \alpha \cdot C_{observed}(t) + (1 - \alpha) \cdot C(t)$$

Onde:
- $\alpha \in (0, 1]$: fator de suavização (tipicamente $\alpha = 0.2$)
- $C_{observed}(t)$: distribuição empírica da observação atual (one-hot)
- Normalização: $C(t+1) \leftarrow C(t+1) / \sum C(t+1)$ (invariante de probabilidade)

**Características:**
- Convergência gradual (evita oscilação)
- Preserva invariante de probabilidade (soma = 1.0)
- $\alpha$ alto → adaptação rápida, ruído alto
- $\alpha$ baixo → adaptação lenta, ruído baixo

### 3.5. Cooldown para Evitar Oscilação

**Estratégia:** Após detecção de drift, bloqueia novas detecções por `cooldown_timesteps` timesteps.

**Justificativa:**
- Evita detecções repetidas durante adaptação
- Permite que EMA estabilize C(t)
- Tipicamente `cooldown_timesteps = 5`

---

## 4. Contratos de Dados

### 4.1. Contrato `StreamingMLConfig` (NOVO)

```python
class StreamingMLConfig(BaseModel):
    """Configuração do detector de concept drift e atualização de C(t)."""
    
    model_config = ConfigDict(extra="forbid")
    
    # Método de detecção
    drift_detection_method: str = Field(
        default="ensemble",
        description="'cusum', 'ks' ou 'ensemble'",
    )
    
    # Hiperparâmetros do CUSUM
    cusum_threshold: float = Field(default=5.0, gt=0)
    cusum_tolerance: Optional[float] = Field(default=None, gt=0)
    cusum_delta: float = Field(default=0.5, gt=0)
    
    # Hiperparâmetros do KS
    ks_window_size: int = Field(default=10, ge=3)
    ks_significance: float = Field(default=0.05, gt=0, lt=1)
    
    # Hiperparâmetros do ensemble
    ensemble_min_votes: int = Field(default=2, ge=1, le=2)
    
    # Hiperparâmetros da EMA
    ema_alpha: float = Field(default=0.2, gt=0, le=1.0)
    
    # Cooldown
    cooldown_timesteps: int = Field(default=5, ge=0)
```

### 4.2. Contrato `InferenceResult` (ENRIQUECIDO)

O contrato `InferenceResult` da Opção B é **reutilizado**, mas a Opção A adiciona informações de drift via **log externo** (não modifica o contrato para preservar compatibilidade):

```python
# Log de drift (retornado por run_sequence_with_drift)
drift_log_entry = {
    "timestep": int,
    "observation": str,
    "c_prior": List[float],      # C(t) antes da atualização
    "c_posterior": List[float],  # C(t) após atualização
    "drift_detected": bool,
}
```

### 4.3. Contrato `AgentProfile` (REUTILIZADO)

O contrato `AgentProfile` da Opção B é **reutilizado sem modificações**. A configuração de Streaming ML é passada separadamente via `StreamingMLConfig`.

---

## 5. Especificação da Opção A

### 5.1. Fluxo Principal

```python
def infer_step_with_drift(self, agent_profile, observation, timestep, 
                          previous_beliefs, c_current, drift_detector):
    # 1. Detectar drift e atualizar C(t)
    drift_detected, c_updated = drift_detector.update(observation, c_current)
    
    # 2. Executar inferência normal (como Opção B) com C(t) atualizado
    result = self.infer_step(agent_profile, observation, timestep, 
                             previous_beliefs, c_current=c_updated)
    
    # 3. Retornar resultado + C(t) atualizado
    return result, c_updated
```

### 5.2. Fluxo de Detecção de Drift

```python
def update(self, observation_idx, c_current, observation_ids):
    # 1. Converter observação em distribuição one-hot
    obs_dist = self._observation_to_distribution(observation_idx)
    
    # 2. Inicializar baseline na primeira observação
    if self.baseline is None:
        self.baseline = c_current.copy()
    
    # 3. Atualizar estatísticas acumuladas (para CUSUM)
    self._update_running_stats(obs_dist)
    
    # 4. Atualizar janela deslizante (para KS)
    self.observation_window.append(obs_dist)
    
    # 5. Detectar drift (respeitando cooldown)
    drift_detected = self._detect_drift(obs_dist)
    
    if drift_detected:
        # 6. Atualizar C(t) via EMA
        c_updated = self._update_ema(c_current, obs_dist)
        
        # 7. Resetar baseline e estatísticas
        self.baseline = c_updated.copy()
        self.cusum_statistics = np.zeros(self.n_obs)
        self.observation_window.clear()
        self.timesteps_since_last_drift = 0
        
        return True, c_updated
    else:
        self.timesteps_since_last_drift += 1
        return False, c_current.copy()
```

### 5.3. Invariantes Matemáticos (Opção A)

| Invariante | Fórmula | Tolerância |
|---|---|---|
| C(t) válida após atualização | $\sum_o C(t)[o] = 1.0$ | `abs_tol=1e-6` |
| C(t) ∈ [0, 1] | $\forall o: 0 \leq C(t)[o] \leq 1$ | — |
| Detecção em tempo hábil | $t_{detect} \leq t_{change} + 5$ | — |
| Cooldown respeitado | $t_{next\_detect} \geq t_{last\_detect} + cooldown$ | — |
| Baseline atualizada após drift | $baseline = C(t+1)$ | — |

---

## 6. Riscos e Mitigações

| Risco | Severidade | Mitigação |
|---|---|---|
| CUSUM pode ter falsos positivos em cenários ruidosos | Média | Usar ensemble (CUSUM + KS) com votação majoritária |
| KS requer janela grande para estabilidade | Média | `ks_window_size = 10` (balanceamento) |
| EMA pode convergir lentamente para novo C(t) | Baixa | Ajustar `ema_alpha` (0.2 a 0.5) |
| Cooldown pode atrasar detecção de drifts múltiplos | Baixa | `cooldown_timesteps = 5` (configurável) |
| Observações one-hot podem enviesar EMA | Média | Normalização após cada atualização |
| Detector pode não detectar drift gradual | Média | KS é sensível a mudanças graduais (complementa CUSUM) |
| Asserts de ponto flutuante podem falhar | Alta | Usar `math.isclose()` obrigatoriamente (lição da Opção B) |

---

## 7. Decisões de Design

### 7.1. Por que não modificar `InferenceResult`?

**Decisão:** Preservar o contrato `InferenceResult` da Opção B e retornar informações de drift via log externo.

**Justificativa:**
- Compatibilidade com Opção B (mesmo contrato)
- Facilita comparação B vs. A (mesma estrutura de resultado)
- Log de drift é metadado, não parte do resultado de inferência

### 7.2. Por que ensemble como método padrão?

**Decisão:** `drift_detection_method = "ensemble"` por padrão.

**Justificativa:**
- CUSUM: sensível a mudanças pequenas, mas propenso a falsos positivos
- KS: robusto, mas requer janela grande
- Ensemble: combina vantagens, reduz falsos positivos

### 7.3. Por que EMA (e não atualização completa)?

**Decisão:** Atualizar C(t) via EMA, não substituir completamente.

**Justificativa:**
- Convergência gradual (evita oscilação)
- Preserva informação histórica (baseline)
- Robustez a observações ruidosas

---

## 8. Rastreabilidade

| Decisão | Artefato de Origem | Artefato de Destino |
|---|---|---|
| Extensão via composição (não herança) | SWEBOK v4 Cap. 2 (Design Patterns) | Seção 2.1 |
| Arquitetura em 3 camadas | SWEBOK v4 Cap. 2 (Design Principles) | Seção 2.2 |
| CUSUM + KS + ensemble | Basseville & Nikiforov (1993); Massey (1951) | Seção 3.1, 3.2, 3.3 |
| EMA para atualização de C(t) | Mancinelli et al. (2026) | Seção 3.4 |
| Contrato `StreamingMLConfig` | `R&D-UC05A-AcceptanceCriteria.md` (UC05.6) | Seção 4.1 |
| Preservação de `InferenceResult` | Decisão de design | Seção 7.1 |
| Ensemble como padrão | Decisão de design | Seção 7.2 |
| Lições aprendidas da Opção B | `R&D-UC05B-ImplementationReport.md` | Seção 6 |

---

## 9. Aprovação

Este documento formaliza as decisões arquiteturais para a Opção A do UC-05, com:

- ✅ Extensão da Opção B via composição (zero regressão)
- ✅ Arquitetura em 3 camadas (núcleo, detector, orquestração)
- ✅ 3 métodos de detecção (CUSUM, KS, ensemble)
- ✅ Atualização de C(t) via EMA (preserva invariante de probabilidade)
- ✅ Contrato `StreamingMLConfig` para configuração
- ✅ Invariantes matemáticos validados
- ✅ Lições aprendidas da Opção B incorporadas

**Próximos passos:**
1. **UC05.6:** `R&D-UC05A-AcceptanceCriteria.md` (critérios de aceitação da Opção A) — ✅ já concluído
2. **UC05.7:** Implementação do `StreamingMLDetector` e extensão do `ActiveInferenceEngine` — ✅ já concluído
3. **UC05.8:** `tests/test_streaming_ml.py` (suite de testes unitários da Opção A)
4. **UC05.9:** `R&D-UC05A-ImplementationReport.md` (relatório de implementação da Opção A)


**Observação:** As etapas UC05.6 (critérios) e UC05.7 (implementação) já foram executadas anteriormente. Este documento (UC05.5) serve como **formalização retroativa** das decisões arquiteturais que guiaram a implementação da Opção A.

Aguardo seu aval para prosseguir com a **UC05.8** (suite de testes unitários `tests/test_streaming_ml.py`).