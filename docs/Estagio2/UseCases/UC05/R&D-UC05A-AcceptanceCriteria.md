# Documento: `R&D-UC05A-AcceptanceCriteria.md` (UC05.6)

**Base referencial:** *SWReq v3* — capítulo 22 (*Testing Requirements*), que estabelece que critérios de aceitação devem ser **verificáveis, não ambíguos e rastreáveis** até os requisitos funcionais originais, e capítulo 3 (*Requirements Development*) para template estruturado de caso de uso; *SWEBOK v4* — capítulo 8 (*Software Testing*), seção 8.4 (*Test Techniques*), que preconiza testes analíticos para motores matemáticos.

---

## 1. Propósito

Este documento formaliza os critérios de aceitação da **Opção A do UC-05 (Active Inference + Streaming ML Simplificado)**, estabelecendo o *ground truth analítico* contra o qual a extensão do `ActiveInferenceEngine` com detecção de concept drift será aferida. A Opção A estende a Opção B (já validada) com:

- ✅ Detecção de concept drift em C(t) via métodos estatísticos (CUSUM, KS)
- ✅ Atualização online de C(t) via média móvel exponencial (EMA)
- ✅ Adaptação da política após detecção de drift

**Escopo da Opção A:**
- ✅ Tudo da Opção B (VFE + EFE, matrizes A/B/C/D)
- ✅ Módulo `StreamingMLDetector` (CUSUM, KS, ensemble)
- ✅ Atualização de C(t) via EMA
- ❌ Integração com `RoundLedger` (postergada para consolidação)
- ❌ Deep Learning (Opção C — fora do escopo)

---

## 2. Template Estruturado do UC-05 (Opção A)

| Campo | Descrição |
|---|---|
| **ID** | UC-05 (Opção A) |
| **Nome** | Decisão Descentralizada — Active Inference + Streaming ML |
| **Ator Primário** | Agente Autônomo de Filial |
| **Ator Secundário** | `ActiveInferenceEngine` (estendido), `StreamingMLDetector`, `AgentProfile` |
| **Pré-condições** | (1) `AgentProfile` com `aif_matrices` validadas; (2) `seed` fixado; (3) `drift_detection_method` configurado (CUSUM, KS ou ensemble); (4) `drift_threshold` e `ema_alpha` definidos |
| **Pós-condições (sucesso)** | `InferenceResult` emitido com `drift_detected`, `c_prior`, `c_posterior` preenchidos; C(t) atualizado via EMA após detecção |
| **Fluxo Principal** | (1) Agente recebe observação $O_t$; (2) `StreamingMLDetector` atualiza estatísticas; (3) se drift detectado, C(t) é atualizado via EMA; (4) inferência normal (VFE/EFE) é executada com C(t) atualizado; (5) `InferenceResult` enriquecido com informações de drift |
| **Fluxo Alternativo A** | Drift detectado → C(t) atualizado → baseline do detector resetado |
| **Fluxo Alternativo B** | Sem drift → C(t) permanece inalterado |
| **Exceção** | `AgentProfile` malformado ou matrizes inválidas → exceção Pydantic, execução abortada |

---

## 3. Ground Truth Analítico

### 3.1. Detecção de Drift via CUSUM

**Fórmula:**
$$S_t = \max(0, S_{t-1} + (x_t - \mu_0) - k)$$

Onde:
- $x_t$: observação no tempo $t$ (distribuição empírica)
- $\mu_0$: média de referência (baseline)
- $k$: tolerância (tipicamente $k = 0.5 \cdot \delta / \sigma$)
- Drift detectado quando $S_t > h$ (threshold)

**Ground Truth para Cenário de Drift Abrupto:**
- Baseline: $C = [0.9, 0.1]$ (preferência por O0)
- Mudança em t=20: $C = [0.1, 0.9]$ (preferência por O1)
- Detecção esperada: $t_{detect} \in [20, 25]$ (≤ 5 timesteps após mudança)

### 3.2. Detecção de Drift via Kolmogorov-Smirnov (KS)

**Fórmula:**
$$D_{KS} = \max_x |F_n(x) - F_0(x)|$$

Onde:
- $F_n(x)$: distribuição empírica acumulada (janela deslizante)
- $F_0(x)$: distribuição de referência (baseline)
- Drift detectado quando $D_{KS} > D_{critical}(\alpha)$ para nível de significância $\alpha$

### 3.3. Atualização de C(t) via EMA

**Fórmula:**
$$C(t+1) = \alpha \cdot C_{observed}(t) + (1 - \alpha) \cdot C(t)$$

Onde:
- $\alpha \in (0, 1]$: fator de suavização (tipicamente $\alpha = 0.2$)
- $C_{observed}(t)$: distribuição empírica das observações recentes

**Ground Truth para Atualização:**
- Antes do drift: $C = [0.9, 0.1]$
- Após drift (t=20): $C_{observed} = [0.1, 0.9]$
- Após 1 atualização ($\alpha = 0.2$): $C(21) = 0.2 \cdot [0.1, 0.9] + 0.8 \cdot [0.9, 0.1] = [0.74, 0.26]$
- Após 5 atualizações: $C(25) \approx [0.28, 0.72]$ (convergência gradual)

---

## 4. Cenários de Teste (Ground Truth Específico)

### 4.1. Cenário 1: Drift Abrupto (CUSUM)

**Configuração:**
- POMDP: bandit two-armed (mesmo da Opção B)
- C(t) muda abruptamente em t=20: $[0.9, 0.1] \rightarrow [0.1, 0.9]$
- Método de detecção: CUSUM
- Threshold: $h = 5.0$

**Comportamento Esperado:**
- t=0 a t=19: Agente seleciona A0 (alinhado com C=[0.9, 0.1])
- t=20 a t=25: Drift detectado, C(t) atualizado via EMA
- t=26+: Agente seleciona A1 (alinhado com novo C=[0.1, 0.9])

**Validação:**
- `drift_detected == True` em $t \in [20, 25]$
- `c_posterior` converge gradualmente para [0.1, 0.9]
- Ação selecionada muda de A0 para A1 após adaptação

### 4.2. Cenário 2: Drift Gradual (KS)

**Configuração:**
- Mesmo POMDP
- C(t) muda gradualmente de t=20 a t=30: $[0.9, 0.1] \rightarrow [0.1, 0.9]$
- Método de detecção: KS
- Nível de significância: $\alpha = 0.05$

**Comportamento Esperado:**
- Detecção ocorre durante a transição (t ∈ [22, 28])
- C(t) atualizado gradualmente via EMA
- Ação selecionada transiciona de A0 para A1

**Validação:**
- `drift_detected == True` em $t \in [22, 28]$
- `c_posterior` segue a mudança gradual

### 4.3. Cenário 3: Sem Drift (Baseline Estável)

**Configuração:**
- Mesmo POMDP
- C(t) constante: $[0.9, 0.1]$
- Método: ensemble (CUSUM + KS)

**Comportamento Esperado:**
- Nenhum drift detectado em todos os timesteps
- C(t) permanece inalterado
- Agente seleciona A0 consistentemente

**Validação:**
- `drift_detected == False` para todo $t$
- `c_prior == c_posterior` para todo $t$

### 4.4. Cenário 4: Ruído sem Drift (Teste de Falsos Positivos)

**Configuração:**
- POMDP com observações ruidosas (matriz A não-identidade)
- C(t) constante: $[0.9, 0.1]$
- Método: ensemble

**Comportamento Esperado:**
- Nenhum drift falso detectado (taxa de falsos positivos < 5%)

**Validação:**
- `drift_detected == False` em ≥ 95% dos timesteps

### 4.5. Cenário 5: Comparação B vs. A

**Configuração:**
- Mesmo cenário de drift abrupto (Cenário 1)
- Executar com Opção B (sem Streaming ML) e Opção A (com Streaming ML)

**Comportamento Esperado:**
- Opção B: continua selecionando A0 (política sub-ótima após drift)
- Opção A: detecta drift, atualiza C(t), seleciona A1

**Validação:**
- Opção A tem VFE menor que Opção B após t=25
- Opção A seleciona A1 em ≥ 80% dos timesteps após t=25

---

## 5. Critérios de Aceitação Formais (Testes Verificáveis)

| ID | Critério | Método de Verificação | Resultado Esperado |
|---|---|---|---|
| **CA-01** a **CA-10** | Todos os critérios da Opção B continuam válidos | Re-execução de `tests/test_active_inference.py` | Todos passam |
| **CA-11** | Drift abrupto detectado em ≤ 5 timesteps após mudança | Verificação de `drift_detected` no Cenário 1 | `drift_detected == True` em $t \in [20, 25]$ |
| **CA-12** | C(t) atualizado corretamente via EMA após detecção | Comparação de `c_posterior` com cálculo manual | `abs(c_posterior - c_expected) < 1e-3` |
| **CA-13** | Agente adapta política após drift | Verificação de ação selecionada no Cenário 1 | Ação muda de A0 para A1 após t=25 |
| **CA-14** | Sem falsos positivos em cenário estável | Verificação de `drift_detected` no Cenário 3 | `drift_detected == False` para todo $t$ |
| **CA-15** | C(t) permanece válida (soma = 1.0) após atualização | Verificação de invariante | `math.isclose(sum(c_posterior), 1.0, abs_tol=1e-6)` |
| **CA-16** | Detecção de drift gradual ocorre durante transição | Verificação no Cenário 2 | `drift_detected == True` em $t \in [22, 28]$ |
| **CA-17** | Ensemble (CUSUM + KS) tem melhor acurácia que métodos individuais | Comparação no Cenário 1 | Ensemble detecta drift em ≤ timesteps dos métodos individuais |
| **CA-18** | Opção A tem VFE menor que Opção B após drift | Comparação no Cenário 5 | `vfe_A < vfe_B` para $t \geq 25$ |
| **CA-19** | Baseline do detector é resetado após detecção | Verificação de estado interno | `detector.baseline == c_posterior` após detecção |
| **CA-20** | Performance: latência p95 ≤ 100 ms para 100 timesteps com drift | Medição com `time.perf_counter()` | `latency_p95 <= 100.0` ms |

---

## 6. Matriz de Rastreabilidade

| Requisito (UC-05 Opção A) | Critério de Aceitação | Contrato de Dados | Código (Módulo) |
|---|---|---|---|
| Critérios da Opção B | CA-01 a CA-10 | `AgentProfile`, `InferenceResult` | `engines/active_inference.py` |
| Detecção de drift abrupto | CA-11 | `InferenceResult.drift_detected` | `engines/streaming_ml.py` |
| Atualização de C(t) via EMA | CA-12, CA-15 | `InferenceResult.c_posterior` | `engines/streaming_ml.py` |
| Adaptação de política | CA-13 | `InferenceResult.selected_action` | `engines/active_inference.py` |
| Sem falsos positivos | CA-14 | `InferenceResult.drift_detected` | `engines/streaming_ml.py` |
| Detecção de drift gradual | CA-16 | `InferenceResult.drift_detected` | `engines/streaming_ml.py` |
| Ensemble superior | CA-17 | `InferenceResult.drift_detected` | `engines/streaming_ml.py` |
| Comparação B vs. A | CA-18 | `InferenceResult.vfe` | `engines/active_inference.py` |
| Reset de baseline | CA-19 | — (estado interno) | `engines/streaming_ml.py` |
| Performance | CA-20 | — (NFR) | `engines/active_inference.py` |

---

## 7. Métricas de Validação Científica

Para a Opção A, o ground truth habilita o cálculo de métricas de qualidade do motor:

| Métrica | Fórmula | Aplicação |
|---|---|---|
| **Latência de Detecção** | $t_{detect} - t_{change}$ | Tempo entre mudança e detecção (meta: ≤ 5 timesteps) |
| **Acurácia de Detecção** | $\frac{VP + VN}{Total}$ | % de timesteps classificados corretamente como drift/não-drift |
| **Taxa de Falsos Positivos** | $\frac{FP}{FP + TN}$ | % de falsos alarmes (meta: < 5%) |
| **Taxa de Falsos Negativos** | $\frac{FN}{FN + TP}$ | % de drifts não detectados (meta: < 10%) |
| **Erro de Atualização de C(t)** | $D_{KL}[C_{simulated} \| C_{expected}]$ | Divergência entre C(t) simulado e esperado |
| **Ganho de VFE (A vs. B)** | $VFE_B - VFE_A$ | Melhoria na qualidade da inferência após drift |

---

## 8. Regras para Asserts de Ponto Flutuante (Obrigatórias)

Conforme lições aprendidas da Opção B, **todos os asserts de float devem usar `math.isclose()` ou tolerância explícita**:

```python
# Atualização de C(t) via EMA
assert math.isclose(c_posterior[0], 0.74, abs_tol=1e-3)
assert math.isclose(sum(c_posterior), 1.0, abs_tol=1e-6)

# Detecção de drift
assert drift_detected_at <= change_timestep + 5

# Comparação de VFE (Opção A vs. B)
assert vfe_A < vfe_B - 1e-6  # diferença significativa
```

---

## 9. Validação de Massa Sintética (Obrigatória)

Antes de executar testes, **validar que os cenários de drift estão corretamente configurados**:

```python
def validate_drift_scenario(c_prior, c_change, change_timestep):
    """Valida que o cenário de drift está configurado corretamente."""
    # Verificar se C(t) muda no timestep esperado
    assert change_timestep > 0
    assert math.isclose(sum(c_prior), 1.0, abs_tol=1e-6)
    assert math.isclose(sum(c_change), 1.0, abs_tol=1e-6)
    # Verificar se há mudança significativa
    assert sum(abs(a - b) for a, b in zip(c_prior, c_change)) > 0.5
```

---

## 10. Aprovação e Gate de Transição

Este documento, em conjunto com o `R&D-UC05A-ArchitectureDecision.md` (a ser gerado na UC05.5), completa os **pré-requisitos obrigatórios (Must)** para a implementação da Opção A do UC-05:

| Gap | Status |
|---|---|
| G-06 (critérios de aceitação) | ✅ Resolvido neste documento (seção 5) |
| G-07 (ground truth) | ✅ Resolvido neste documento (seções 3 e 4) |

