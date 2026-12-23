# Planejamento do UC-03 — Simulação Agregada de Fluxos (As-Is)

**Base referencial para este chat:** *SWEBOK v4* — capítulos 2 (*Software Design*), 5 (*Software Construction*), 8 (*Software Testing*) e 9 (*Software Quality*).

---

## 1. Análise do UC-03 e Diferenças Fundamentais

Antes de iniciar a implementação, preciso destacar que o UC-03 é **arquiteturalmente diferente** dos UC-01 e UC-02 já implementados:

| Dimensão | UC-01 (RuleFuzzy) | UC-02 (BayesianMC) | UC-03 (AggregateFlow) |
|---|---|---|---|
| **Natureza** | Motor de decisão | Motor de projeção | Motor de simulação temporal |
| **Saída** | `SharedDecisionObject` (por passo) | `MonteCarloProjection` (por passo) | **Curvas temporais** (por processo/departamento ao longo de `horizon_months`) |
| **Paradigma** | Regras + Fuzzy | Bayesiano + MC | **System Dynamics (PMSD)** |
| **Consumo de dados** | `steps` + `policies` | `steps.dist_params_lognormal` | `steps` + **`historical_series_6m`** |
| **Referência científica** | Holmes et al., 2026 | Khoshkonesh et al., 2026 | **Pourbafrani & van der Aalst, 2020; Fiter et al., 2026** |

### 1.1. Implicações Arquiteturais

1. **Novo contrato necessário:** O bloco `historical_series_6m` existe no JSON (`R&R-FictMassData-Spec.md`), mas **não foi modelado no Contrato v2**. Precisamos criar um contrato `HistoricalSeries` antes de implementar o motor.

2. **Novo contrato de saída:** O motor não emite SDOs nem projeções pontuais, mas **curvas temporais** (estoque, vazão, saturação ao longo de 18 meses). Precisamos de um contrato `FlowSimulationResult`.

3. **Nome do motor:** Seguindo o padrão dos UCs anteriores, o motor deve se chamar `AggregateFlowEngine` (análogo a `RuleFuzzyEngine` e `BayesianMCEngine`), não `TemporalKnowledgeGraph` (que é um contrato, não um motor).

4. **Dependência do numpy/scipy:** O motor de dinâmica de sistemas requer integração numérica (Euler ou Runge-Kutta para EDOs), o que justifica o uso de `numpy` já instalado.

---

## 2. Plano de Implementação (6 etapas)

| Etapa | Entregável | SWEBOK Ref. |
|---|---|---|
| **UC03.0** | `R&D-UC03-ArchitectureDecision.md` — decisão arquitetural (nome do motor, contratos novos, equações de estoque/fluxo) | Cap. 2 (Design) |
| **UC03.1** | `R&D-UC03-AcceptanceCriteria.md` — critérios de aceitação + ground truth analítico | Cap. 8 (Testing) |
| **UC03.2** | Novo contrato `HistoricalSeries` + `FlowSimulationResult` + implementação do `AggregateFlowEngine` | Cap. 5 (Construction) |
| **UC03.3** | `tests/test_aggregate_flow.py` — suite de testes unitários | Cap. 8 (Testing) |
| **UC03.4** | Atualização de `tests/test_quality_attributes.py` (QA-PERF-01, QA-REL-01 para motor de fluxo) | Cap. 9 (Quality) |
| **UC03.5** | Atualização de `R&D-TraceabilityMatrix.md` (UC-03 → ✅) | SWReq Cap. 21 |

---

## 3. Decisões Preliminares (para seu aval)

### 3.1. Equações de System Dynamics (PMSD)

Para cada processo (ex: `PROC-COMPRAS`), o motor modelará:

- **Estoque (Stock):** `fila_pedidos[t] = fila_pedidos[t-1] + entradas[t] - saídas[t]`
- **Taxa de fluxo (Flow):** `vazao_mensal[t] = min(capacidade[t], fila_pedidos[t] / tempo_medio_processamento)`
- **Atraso estrutural (Delay):** `tempo_medio_processamento = team_hours / monthly_volume`
- **Saturação:** `saturacao[t] = vazao_mensal[t] / capacidade[t]`

### 3.2. Saída Esperada

Para cada processo no horizonte de 18 meses:
- Série temporal de `fila_pedidos` (estoque)
- Série temporal de `vazao_mensal` (flow)
- Série temporal de `saturacao` (0 a 1+)
- Série temporal de `custo_unitario` (monthly_cost / vazao)
- Identificação de **pontos de saturação** (meses onde saturação > 1.0)

### 3.3. Contrato de Saída Proposto

```python
class FlowSimulationResult(BaseModel):
    process_id: str
    horizon_months: int
    stock_series: List[float]          # fila_pedidos[t]
    flow_series: List[float]           # vazao_mensal[t]
    saturation_series: List[float]     # saturacao[t]
    unit_cost_series: List[float]      # custo_unitario[t]
    saturation_months: List[int]       # meses onde saturacao > 1.0
    seed: int
```

---

## 4. Riscos Identificados

| Risco | Severidade | Mitigação |
|---|---|---|
| `historical_series_6m` não está no Contrato v2 | Alta | Criar contrato `HistoricalSeries` na UC03.2 |
| Equações de PMSD podem não convergir com dados sintéticos | Média | Validar com ground truth analítico simples (crescimento linear) |
| Saturação pode explodir se capacidade for subestimada | Média | Limitar saturação a [0, 3.0] com flag de alerta |

