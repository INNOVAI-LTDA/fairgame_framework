# Documento: `R&D-UC03-AcceptanceCriteria.md` (UC03.1)

**Base referencial:** *SWReq v3* — capítulo 22 (*Testing Requirements*), que estabelece que critérios de aceitação devem ser **verificáveis, não ambíguos e rastreáveis** até os requisitos funcionais originais, e capítulo 3 (*Requirements Development*) para template estruturado de caso de uso.

---

## 1. Propósito

Este documento formaliza os critérios de aceitação do **UC-03 (Simulação Agregada de Fluxos — PMSD)**, estabelecendo o *ground truth analítico* contra o qual o `PMSDEngine` será aferido. Resolve os gaps **G-06** (critérios de aceitação não formalizados) e **G-07** (ausência de ground truth) para o motor de System Dynamics, seguindo a mesma metodologia aplicada aos UC-01 e UC-02.

---

## 2. Template Estruturado do UC-03

| Campo | Descrição |
|---|---|
| **ID** | UC-03 |
| **Nome** | Simulação Agregada de Fluxos (Process Mining + System Dynamics) |
| **Ator Primário** | Especialista de Processos / Controller |
| **Ator Secundário** | `PMSDEngine`, `TemporalKnowledgeGraph` |
| **Pré-condições** | (1) `EnterpriseInput` validado com `steps`, `policies` e `horizon_months`; (2) `TemporalKnowledgeGraph` com nós `Processo` e `Passo` populados; (3) `seed` fixado para reprodutibilidade; (4) série histórica opcional (`historical_series_6m`) para calibração |
| **Pós-condições (sucesso)** | `FlowSimulationResult` emitido para cada processo, contendo séries temporais de estoque, vazão, saturação, custo unitário e análise de ruptura de estoque |
| **Fluxo Principal** | (1) Motor agrupa passos por `process_id`; (2) para cada processo, calcula capacidade baseline a partir de `team_hours` e `monthly_volume`; (3) itera mês a mês (Euler) atualizando estoque, vazão e saturação; (4) detecta rupturas quando `fila_pedidos > capacidade`; (5) calcula backlog e tempo de recuperação |
| **Fluxo Alternativo A** | Sem série histórica → usa parâmetros iniciais dos `ProcessStep` |
| **Fluxo Alternativo B** | Com série histórica → calibra capacidade e demanda via média móvel dos últimos 6 meses |
| **Exceção** | JSON malformado ou violação de contrato → exceção Pydantic, execução abortada |

---

## 3. Equações de System Dynamics (Ground Truth Analítico)

### 3.1. Modelo Estoque-Fluxo (SFD)

Para cada processo `p` (ex: `PROC-COMPRAS`), o motor resolve as seguintes equações de diferença via **integração de Euler determinística**:

| Variável | Tipo | Equação | Unidade |
|---|---|---|---|
| `S[t]` (estoque/fila) | Stock | `S[t] = S[t-1] + E[t] - V[t]` | unidades |
| `E[t]` (entradas) | Flow | `E[t] = monthly_volume × (1 + sazonalidade[t])` | unidades/mês |
| `V[t]` (vazão/saídas) | Flow | `V[t] = min(C, S[t] / τ)` | unidades/mês |
| `C` (capacidade) | Parameter | `C = team_hours_total / τ` | unidades/mês |
| `τ` (tempo médio processamento) | Parameter | `τ = Σ(team_hours) / Σ(monthly_volume)` | h/unidade |
| `σ[t]` (saturação) | Derived | `σ[t] = V[t] / C` | adimensional |
| `cu[t]` (custo unitário) | Derived | `cu[t] = monthly_cost_total / V[t]` | BRL/unidade |
| `B[t]` (backlog) | Derived | `B[t] = max(0, S[t] - C)` | unidades |
| `R[t]` (ruptura) | Derived | `R[t] = 1 se S[t] > C, senão 0` | booleano |

### 3.2. Condições Iniciais e Parâmetros

| Parâmetro | Valor Padrão | Justificativa |
|---|---|---|
| `S[0]` (estoque inicial) | `monthly_volume` (1 mês de fila) | Estado estacionário inicial |
| `sazonalidade[t]` | 0.0 (baseline) ou variação ±20% | Choque controlado para testar ruptura |
| `horizon_months` | 18 (da massa sintética) | Conforme `EnterpriseInput` |
| `seed` | 42 (do `ExperimentConfig`) | Reprodutibilidade |

### 3.3. Ground Truth para a Massa Sintética (PROC-COMPRAS)

Agregando os 10 passos do processo `PROC-COMPRAS`:

| Métrica | Valor Agregado |
|---|---|
| `monthly_volume_total` | 420 + 420 + 420 + 420 + 420 + 420 + 360 + 350 + 350 + 350 = **3.930 unidades/mês** |
| `team_hours_total` | 140 + 180 + 160 + 140 + 160 + 150 + 110 + 220 + 160 + 130 = **1.550 h/mês** |
| `monthly_cost_total` | 4.200 + 8.400 + 15.200 + 7.600 + 11.200 + 6.800 + 5.400 + 9.100 + 7.000 + 3.900 = **78.800 BRL/mês** |
| `τ` (tempo médio) | 1.550 / 3.930 = **0.394 h/unidade** |
| `C` (capacidade) | 1.550 / 0.394 = **3.930 unidades/mês** |
| `σ` (saturação baseline) | 3.930 / 3.930 = **1.00 (100%)** |
| `cu` (custo unitário baseline) | 78.800 / 3.930 = **20.05 BRL/unidade** |

**Insight crítico:** No baseline, o processo opera em **saturação de 100%**, o que significa que qualquer choque de demanda (> 0%) ou redução de capacidade gerará ruptura de estoque. Este é o cenário esperado para validar a análise de ruptura.

---

## 4. Critérios de Aceitação Formais (Testes Verificáveis)

| ID | Critério | Método de Verificação | Resultado Esperado |
|---|---|---|---|
| **CA-01** | O motor emite 1 `FlowSimulationResult` por processo distinto no `EnterpriseInput`. | Contagem de resultados agrupados por `process_id`. | `len(results) == len(set(step.process_id for step in steps))` |
| **CA-02** | Cada série temporal tem comprimento igual a `horizon_months`. | Verificação de `len(series) == horizon_months` para todas as séries. | `len(stock_series) == len(flow_series) == len(saturation_series) == horizon_months` |
| **CA-03** | Invariantes de domínio: estoque ≥ 0, vazão ≥ 0, saturação ≥ 0, custo unitário ≥ 0. | Verificação de domínio em todas as séries. | Todos os valores ≥ 0 |
| **CA-04** | Conservação de massa: `S[t] = S[t-1] + E[t] - V[t]` para todo `t`. | Verificação da equação de balanço para cada mês. | `abs(S[t] - (S[t-1] + E[t] - V[t])) < 1e-6` |
| **CA-05** | Reprodutibilidade: mesmo `seed` → mesmas séries temporais (QA-REL-01). | Executar duas vezes com `seed=42` e comparar outputs. | `output_1 == output_2` (identidade bitwise) |
| **CA-06** | Performance: latência p95 ≤ 100 ms para 18 meses × 1 processo. | Medição com `time.perf_counter()` sobre 50 execuções. | `latency_p95 <= 100.0` ms |
| **CA-07** | Detecção de ruptura: `stockout_series[t] = True` se e somente se `S[t] > C`. | Verificação da condição de ruptura para cada mês. | `stockout_series[t] == (stock_series[t] > capacity)` |
| **CA-08** | Cálculo de backlog: `backlog_series[t] = max(0, S[t] - C)`. | Verificação da fórmula de backlog para cada mês. | `backlog_series[t] == max(0, stock_series[t] - C)` |
| **CA-09** | Identificação de meses de ruptura: `stockout_months` lista os meses (1-indexed) onde `R[t] = 1`. | Verificação de consistência entre `stockout_series` e `stockout_months`. | `stockout_months == [t+1 for t, r in enumerate(stockout_series) if r]` |
| **CA-10** | Tempo de recuperação: `recovery_months` é o número de meses consecutivos após a última ruptura até `S[t] ≤ C`. | Verificação do cálculo de recuperação. | `recovery_months` calculado corretamente via iteração |

---

## 5. Matriz de Rastreabilidade

| Requisito (UC-03) | Critério de Aceitação | Contrato de Dados (v2) | Código (Módulo) |
|---|---|---|---|
| Emitir `FlowSimulationResult` por processo | CA-01 | `EnterpriseInput`, `FlowSimulationResult` | `engines/pmsd.py` |
| Séries temporais completas | CA-02 | `FlowSimulationResult.*_series` | `engines/pmsd.py` |
| Invariantes de domínio | CA-03 | `FlowSimulationResult` (Pydantic `ge=0`) | `engines/pmsd.py` |
| Conservação de massa | CA-04 | — (invariante físico) | `engines/pmsd.py` |
| Reprodutibilidade | CA-05 | `ExperimentConfig.seed` | `engines/pmsd.py` |
| Performance | CA-06 | — (NFR) | `engines/pmsd.py` |
| Detecção de ruptura | CA-07 | `FlowSimulationResult.stockout_series` | `engines/pmsd.py` |
| Cálculo de backlog | CA-08 | `FlowSimulationResult.backlog_series` | `engines/pmsd.py` |
| Meses de ruptura | CA-09 | `FlowSimulationResult.stockout_months` | `engines/pmsd.py` |
| Tempo de recuperação | CA-10 | `FlowSimulationResult.recovery_months` | `engines/pmsd.py` |

---

## 6. Métricas de Validação Científica

Para o Estágio 2 (protótipo evolutivo), o ground truth habilita o cálculo de métricas de qualidade do motor:

| Métrica | Fórmula | Aplicação |
|---|---|---|
| **Erro de Balanço de Massa** | `max(abs(S[t] - (S[t-1] + E[t] - V[t])))` | Verificação de conservação (deve ser ~0) |
| **Desvio de Saturação** | `abs(σ_simulado - σ_teorico)` | Validação do modelo de capacidade |
| **Acurácia de Ruptura** | `VP + VN / Total` | % de meses classificados corretamente como ruptura/não-ruptura |
| **Precisão de Backlog** | `abs(backlog_simulado - backlog_teorico) / backlog_teorico` | Erro relativo no cálculo de backlog |
| **Tempo de Convergência** | Meses até `S[t]` estabilizar (variação < 1%) | Verificação de equilíbrio do sistema |

---

## 7. Cenários de Teste (Ground Truth Específico)

### 7.1. Cenário 1: Baseline (Sem Choque)
- **Entrada:** `sazonalidade[t] = 0.0` para todo `t`
- **Comportamento Esperado:** Sistema em equilíbrio, `S[t] ≈ S[0]`, `σ[t] ≈ 1.0`, `R[t] = False` para todo `t`
- **Validação:** CA-04 (conservação), CA-07 (sem rupturas)

### 7.2. Cenário 2: Choque de Demanda (+30%)
- **Entrada:** `sazonalidade[t] = 0.3` para `t ∈ [3, 6]`
- **Comportamento Esperado:** Ruptura nos meses 3-6, backlog acumulado, recuperação nos meses 7+
- **Validação:** CA-07 (ruptura detectada), CA-08 (backlog > 0), CA-09 (meses 3-6 listados), CA-10 (tempo de recuperação calculado)

### 7.3. Cenário 3: Redução de Capacidade (-20%)
- **Entrada:** `team_hours_total` reduzido em 20%
- **Comportamento Esperado:** Capacidade cai para 3.144 unidades/mês, saturação > 1.0, ruptura persistente
- **Validação:** CA-03 (saturação ≥ 0), CA-07 (ruptura), CA-08 (backlog crescente)

---

## 8. Aprovação e Gate de Transição

Este documento, em conjunto com o `R&D-UC03-ArchitectureDecision.md`, completa os **pré-requisitos obrigatórios (Must)** para a implementação do UC-03:

| Gap | Status |
|---|---|
| G-06 (critérios de aceitação) | ✅ Resolvido neste documento (seção 4) |
| G-07 (ground truth) | ✅ Resolvido neste documento (seções 3 e 7) |
