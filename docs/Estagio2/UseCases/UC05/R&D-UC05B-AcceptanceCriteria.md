# Documento: `R&D-UC05B-AcceptanceCriteria.md` (UC05.1)

**Base referencial:** *SWReq v3* — capítulo 22 (*Testing Requirements*), que estabelece que critérios de aceitação devem ser **verificáveis, não ambíguos e rastreáveis** até os requisitos funcionais originais, e capítulo 3 (*Requirements Development*) para template estruturado de caso de uso; *SWEBOK v4* — capítulo 8 (*Software Testing*), seção 8.4 (*Test Techniques*), que preconiza testes analíticos para motores matemáticos.

---

## 1. Propósito

Este documento formaliza os critérios de aceitação da **Opção B do UC-05 (Active Inference Puro)**, estabelecendo o *ground truth analítico* contra o qual o núcleo do `ActiveInferenceEngine` será aferido. A Opção B implementa **apenas VFE e EFE**, sem Streaming ML (C(t) estático).

**Escopo da Opção B:**
- ✅ Minimização de VFE (atualização de crenças)
- ✅ Minimização de EFE (seleção de políticas)
- ✅ Matrizes A, B, C, D estáticas
- ❌ Detecção de concept drift (exclusivo da Opção A)
- ❌ Atualização online de C(t) (exclusivo da Opção A)

---

## 2. Template Estruturado do UC-05 (Opção B)

| Campo | Descrição |
|---|---|
| **ID** | UC-05 (Opção B) |
| **Nome** | Decisão Descentralizada — Active Inference Puro |
| **Ator Primário** | Agente Autônomo de Filial |
| **Ator Secundário** | `ActiveInferenceEngine`, `AgentProfile` |
| **Pré-condições** | (1) `AgentProfile` com `aif_matrices` (A, B, C, D) validadas; (2) `seed` fixado para reprodutibilidade; (3) C(t) estático ao longo do tempo |
| **Pós-condições (sucesso)** | `InferenceResult` emitido com crenças atualizadas, VFE, EFE por política, ação selecionada |
| **Fluxo Principal** | (1) Agente recebe observação $O_t$; (2) calcula prior a partir de B e crença anterior; (3) minimiza VFE para atualizar crenças $q(D_t)$; (4) calcula EFE para cada política; (5) seleciona política que minimiza EFE; (6) emite ação correspondente |
| **Fluxo Alternativo A** | VFE não converge dentro de `max_vfe_iterations` → retorna `converged=False` e usa crenças uniformes como fallback |
| **Exceção** | `AgentProfile` malformado ou matrizes inválidas → exceção Pydantic, execução abortada |

---

## 3. Ground Truth Analítico

### 3.1. Bandit Two-Armed (Cenário com Solução Analítica Conhecida)

**Configuração:**
- Estados: $D \in \{S_0, S_1\}$ (2 estados)
- Observações: $O \in \{O_0, O_1\}$ (2 observações)
- Ações: $u \in \{A_0, A_1\}$ (2 ações/políticas)

**Matrizes:**

$$A = \begin{pmatrix} 1.0 & 0.0 \\ 0.0 & 1.0 \end{pmatrix} \quad \text{(observações revelam estado perfeitamente)}$$

$$B[A_0] = B[A_1] = \begin{pmatrix} 1.0 & 0.0 \\ 0.0 & 1.0 \end{pmatrix} \quad \text{(ações não mudam estado)}$$

$$C = \begin{pmatrix} 0.9 \\ 0.1 \end{pmatrix} \quad \text{(preferência por } O_0 \text{)}$$

$$D = \begin{pmatrix} 0.5 \\ 0.5 \end{pmatrix} \quad \text{(crença inicial uniforme)}$$

**Comportamento Esperado (Ground Truth):**

1. **Timestep 0:** Agente recebe $O_0$. Como $A$ é identidade, posterior = prior = $D$.
   - $q(D_0) = (0.5, 0.5)$
   - VFE = $D_{KL}[q || p] - \ln p(O_0) = 0 - \ln(0.5) = 0.693$ (aprox.)

2. **Timesteps 1-10:** Agente aprende que $A_0$ leva a $S_0$ (que produz $O_0$ preferido).
   - EFE de $A_0$ diminui (mais alinhado com C)
   - EFE de $A_1$ permanece alto (produz $O_1$ não preferido)
   - Ação selecionada converge para $A_0$

3. **Convergência:** Após ~10 timesteps, $q(D_t)$ converge para $(1.0, 0.0)$ se o ambiente sempre produz $O_0$.

### 3.2. Fórmula de VFE (Free Energy)

$$F = \sum_{d} q(d) \left[ \ln q(d) - \ln p(O_t | d) - \ln p(d) \right]$$

Onde:
- $q(d)$: crença aproximada (posterior)
- $p(O_t | d)$: verossimilhança (linha da matriz A)
- $p(d)$: prior (derivado de B e crença anterior)

### 3.3. Fórmula de EFE (Expected Free Energy)

$$G(\pi) = \underbrace{\mathbb{E}_{q(O, D | \pi)}[\ln q(D | O, \pi) - \ln q(D | \pi)]}_{\text{Valor epistêmico}} - \underbrace{\mathbb{E}_{q(O | \pi)}[\ln C(O) - \ln q(O | \pi)]}_{\text{Valor pragmático}}$$

Onde:
- **Valor epistêmico:** Informação ganha ao executar $\pi$ (redução de incerteza)
- **Valor pragmático:** Quão bem $\pi$ atende às preferências $C$

**Seleção de política:** $\pi^* = \arg\min_\pi G(\pi)$

---

## 4. Critérios de Aceitação Formais (Testes Verificáveis)

Cada critério é **independente, verificável e rastreável** ao UC-05 (Opção B), conforme SWReq cap. 22:

| ID | Critério | Método de Verificação | Resultado Esperado |
|---|---|---|---|
| **CA-01** | O motor emite 1 `InferenceResult` por timestep. | Contagem de resultados. | `len(results) == n_timesteps` |
| **CA-02** | Crenças atualizadas somam 1.0 (invariante de probabilidade). | Verificação de soma com tolerância. | `abs(sum(posterior_beliefs) - 1.0) < 1e-6` |
| **CA-03** | VFE é não-negativa ($F \geq 0$). | Verificação de domínio. | `vfe >= -1e-9` (tolerância numérica) |
| **CA-04** | EFE é calculado para todas as políticas. | Presença de chaves no dicionário. | `len(efe_per_policy) == n_actions` |
| **CA-05** | Ação selecionada minimiza EFE. | Comparação com mínimo. | `efe_per_policy[selected_policy] == min(efe_per_policy.values())` |
| **CA-06** | Reprodutibilidade: mesmo `seed` → mesmos resultados (QA-REL-01). | Executar duas vezes com `seed=42` e comparar. | `result_1 == result_2` (serialização determinística) |
| **CA-07** | Performance: latência p95 ≤ 50 ms para 100 timesteps. | Medição com `time.perf_counter()`. | `latency_p95 <= 50.0` ms |
| **CA-08** | Matrizes de entrada válidas (soma das linhas = 1.0). | Validação de A, B, C, D. | Todas as linhas somam 1.0 com `abs_tol=1e-6` |
| **CA-09** | Bandit two-armed converge para ação ótima ($A_0$) após ≤ 10 timesteps. | Verificação de convergência. | `selected_action == "A0"` para $t \geq 10$ |
| **CA-10** | VFE converge dentro de `max_vfe_iterations` ou retorna `converged=False`. | Verificação de flag. | `converged == True` ou fallback para crenças uniformes |

---

## 5. Cenários de Teste (Ground Truth Específico)

### 5.1. Cenário 1: Bandit Two-Armed (Aprendizado de Ação Ótima)

**Configuração:** Conforme seção 3.1.

**Comportamento Esperado:**
- Timesteps 0-5: Agente explora ações (EFE similar para $A_0$ e $A_1$)
- Timesteps 6-10: Agente converge para $A_0$ (EFE de $A_0$ < EFE de $A_1$)
- Timesteps 11+: Agente seleciona $A_0$ consistentemente

**Validação:** CA-05, CA-09

### 5.2. Cenário 2: Exploração vs. Exploração (Valor Epistêmico)

**Configuração:**
- Matriz A: não-identidade (observações ruidosas)
  $$A = \begin{pmatrix} 0.8 & 0.2 \\ 0.3 & 0.7 \end{pmatrix}$$
- Matriz D: uniforme (incerteza inicial alta)

**Comportamento Esperado:**
- Agente explora ações para reduzir incerteza (valor epistêmico alto)
- EFE reflete trade-off epistêmico-pragmático
- Crenças convergem para distribuição concentrada após ~20 timesteps

**Validação:** CA-04, CA-10

### 5.3. Cenário 3: Reprodutibilidade (QA-REL-01)

**Configuração:** Mesmo POMDP, mesmo seed.

**Comportamento Esperado:**
- Duas execuções produzem resultados idênticos
- Serialização determinística (JSON com `sort_keys=True`)

**Validação:** CA-06

### 5.4. Cenário 4: Invariantes Matemáticos

**Configuração:** Qualquer POMDP válido.

**Comportamento Esperado:**
- Soma das crenças = 1.0 (com tolerância)
- VFE ≥ 0 (com tolerância numérica)
- Todas as probabilidades ∈ [0, 1]

**Validação:** CA-02, CA-03, CA-08

### 5.5. Cenário 5: Convergência de VFE

**Configuração:** POMDP com observações ruidosas.

**Comportamento Esperado:**
- VFE diminui ao longo dos timesteps
- `converged == True` dentro de `max_vfe_iterations`

**Validação:** CA-10

### 5.6. Cenário 6: Tratamento de Observações Ruidosas

**Configuração:** Matriz A com ruído (não-identidade).

**Comportamento Esperado:**
- Crenças não convergem para delta (distribuição pontual)
- VFE permanece > 0 (incerteza residual)

**Validação:** CA-02, CA-03

---

## 6. Matriz de Rastreabilidade

| Requisito (UC-05 Opção B) | Critério de Aceitação | Contrato de Dados | Código (Módulo) |
|---|---|---|---|
| Emitir `InferenceResult` por timestep | CA-01 | `AgentProfile`, `InferenceResult` | `engines/active_inference.py` |
| Crenças válidas (soma = 1.0) | CA-02 | `InferenceResult.posterior_beliefs` | `engines/active_inference.py` |
| VFE não-negativa | CA-03 | `InferenceResult.vfe` | `engines/active_inference.py` |
| EFE calculado para todas políticas | CA-04 | `InferenceResult.efe_per_policy` | `engines/active_inference.py` |
| Ação selecionada minimiza EFE | CA-05 | `InferenceResult.selected_action` | `engines/active_inference.py` |
| Reprodutibilidade | CA-06 | `ExperimentConfig.seed` | `engines/active_inference.py` |
| Performance | CA-07 | — (NFR) | `engines/active_inference.py` |
| Matrizes válidas | CA-08 | `AIFMatrices` | `engines/active_inference.py` |
| Convergência em bandit two-armed | CA-09 | — (cenário sintético) | `engines/active_inference.py` |
| Convergência de VFE | CA-10 | `InferenceResult.converged` | `engines/active_inference.py` |

---

## 7. Métricas de Validação Científica

Para a Opção B, o ground truth habilita o cálculo de métricas de qualidade do motor:

| Métrica | Fórmula | Aplicação |
|---|---|---|
| **Erro de Crenças** | $D_{KL}[q_{simulated} || q_{theoretical}]$ | Comparação com solução analítica (bandit two-armed) |
| **Convergência de VFE** | $\Delta F = F_{t} - F_{t-1}$ | VFE deve diminuir monotonicamente (ou oscilar perto do mínimo) |
| **Acurácia de Ação** | $\frac{\text{timesteps com ação correta}}{\text{total timesteps}}$ | Meta: ≥ 90% após convergência |
| **Tempo de Convergência** | Timestep onde ação selecionada não muda mais | Meta: ≤ 10 timesteps para bandit two-armed |
| **Estabilidade Numérica** | $\max(|q(d) - q_{true}(d)|)$ | Meta: < 1e-3 para cenários com solução analítica |

---

## 8. Regras para Asserts de Ponto Flutuante (Obrigatórias)

Conforme lições aprendidas dos UCs anteriores (especialmente UC-04), **todos os asserts de float devem usar `math.isclose()` ou tolerância explícita**:

```python
# ERRADO (pode falhar por precisão numérica)
assert result.vfe == expected_vfe
assert sum(result.posterior_beliefs) == 1.0

# CORRETO (tolerância explícita)
import math
assert math.isclose(result.vfe, expected_vfe, rel_tol=1e-6)
assert math.isclose(sum(result.posterior_beliefs), 1.0, abs_tol=1e-6)

# CORRETO (tolerância absoluta para valores próximos de zero)
assert abs(result.vfe - expected_vfe) < 1e-9
```

---

## 9. Validação de Massa Sintética (Obrigatória)

Antes de executar testes, **validar que as matrizes de entrada são válidas**:

```python
def validate_aif_matrices(matrices: AIFMatrices):
    """Valida invariantes das matrizes do POMDP."""
    # Matriz A: soma das linhas = 1.0
    for row in matrices.A:
        assert math.isclose(sum(row), 1.0, abs_tol=1e-6), f"Linha de A não soma 1.0: {row}"
    
    # Matriz B: soma de cada "fatia" [a][d] = 1.0
    for action_slice in matrices.B:
        for state_row in action_slice:
            assert math.isclose(sum(state_row), 1.0, abs_tol=1e-6)
    
    # Matriz C: soma = 1.0
    assert math.isclose(sum(matrices.C), 1.0, abs_tol=1e-6)
    
    # Matriz D: soma = 1.0
    assert math.isclose(sum(matrices.D), 1.0, abs_tol=1e-6)
```

---

## 10. Aprovação e Gate de Transição

Este documento, em conjunto com o `R&D-UC05-ArchitectureDecision.md`, completa os **pré-requisitos obrigatórios (Must)** para a implementação da Opção B do UC-05:

| Gap | Status |
|---|---|
| G-06 (critérios de aceitação) | ✅ Resolvido neste documento (seção 4) |
| G-07 (ground truth) | ✅ Resolvido neste documento (seções 3 e 5) |

