# Documento: `R&D-UC03-ArchitectureDecision.md` (UC03.0)

**Base referencial:** *SWEBOK v4* — capítulo 2 (*Software Design*), seção 2.2 (*Design Concepts*) e seção 2.4 (*Design Patterns*), que estabelecem que decisões arquiteturais devem ser **documentadas, rastreáveis e fundamentadas em requisitos**.

---

## 1. Contexto e Decisão Arquitetural

### 1.1. Nome do Motor

**Decisão:** O motor do UC-03 será denominado **`PMSDEngine`** (Process Mining + System Dynamics Engine), refletindo o paradigma híbrido descrito em Pourbafrani & van der Aalst (2020) e Fiter et al. (2026).

**Justificativa:** O nome `PMSDEngine` é mais preciso que `AggregateFlowEngine` porque:
- Captura a dualidade Process Mining (extração de SD-Logs de event logs) + System Dynamics (modelagem estoque-fluxo)
- Alinha-se com a nomenclatura acadêmica do Nível 3 do framework
- Diferencia-se claramente dos outros motores: `RuleFuzzyEngine` (UC-01), `BayesianMCEngine` (UC-02)

### 1.2. Paradigma de Modelagem

Conforme `R&D-FW-Proposal.md` e `R&D-UseCase.md`, o UC-03 opera no **Nível 3** do framework:

| Característica | Descrição |
|---|---|
| **Paradigma** | Process Mining + System Dynamics (PMSD) |
| **Entrada** | Event logs corporativos convertidos em SD-Logs (variáveis agregadas) |
| **Modelagem** | Diagramas de Laços Causais (CLD) e Estoque-Fluxo (SFD) |
| **Saída** | Curvas temporais de vazão, custo unitário, saturação e ruptura de estoque |
| **Referência** | Pourbafrani & van der Aalst (2020); Fiter et al. (2026) |

---

## 2. Equações de System Dynamics (PMSD)

Para cada processo (ex: `PROC-COMPRAS`), o `PMSDEngine` modelará a dinâmica temporal usando equações de estoque-fluxo:

### 2.1. Variáveis de Estado (Stocks)

| Variável | Descrição | Unidade | Equação de Atualização |
|---|---|---|---|
| `fila_pedidos[t]` | Estoque de pedidos pendentes | unidades | `fila_pedidos[t] = fila_pedidos[t-1] + entradas[t] - saídas[t]` |
| `faturas_abertas[t]` | Faturas não conciliadas | unidades | `faturas_abertas[t] = faturas_abertas[t-1] + faturas_recebidas[t] - faturas_conciliadas[t]` |

### 2.2. Taxas de Fluxo (Flows)

| Variável | Descrição | Unidade | Equação |
|---|---|---|---|
| `vazao_mensal[t]` | Vazão de processamento | unidades/mês | `vazao_mensal[t] = min(capacidade[t], fila_pedidos[t] / tempo_medio_processamento)` |
| `entradas[t]` | Novos pedidos recebidos | unidades/mês | `entradas[t] = monthly_volume` (do `ProcessStep`) |
| `saídas[t]` | Pedidos processados | unidades/mês | `saídas[t] = vazao_mensal[t]` |

### 2.3. Atrasos Estruturais (Delays)

| Variável | Descrição | Unidade | Equação |
|---|---|---|---|
| `tempo_medio_processamento` | Tempo médio para processar 1 unidade | meses/unidade | `tempo_medio_processamento = team_hours / monthly_volume` |
| `capacidade[t]` | Capacidade máxima de processamento | unidades/mês | `capacidade[t] = team_hours[t] / tempo_medio_processamento` |

### 2.4. Indicadores Derivados

| Variável | Descrição | Unidade | Equação |
|---|---|---|---|
| `saturacao[t]` | Razão entre vazão e capacidade | adimensional | `saturacao[t] = vazao_mensal[t] / capacidade[t]` |
| `custo_unitario[t]` | Custo operacional por unidade processada | BRL/unidade | `custo_unitario[t] = monthly_cost / vazao_mensal[t]` |
| `ruptura_estoque[t]` | **NOVO**: Indica se há falta de capacidade para processar a fila | booleano | `ruptura_estoque[t] = (fila_pedidos[t] > capacidade[t])` |

---

## 3. Análise de Ruptura de Estoque (Stockout Detection)

### 3.1. Definição

**Ruptura de estoque** ocorre quando a demanda acumulada (`fila_pedidos`) excede a capacidade de processamento (`capacidade`), resultando em:
- Acúmulo de pedidos não processados
- Aumento do tempo de ciclo (cycle time)
- Potencial perda de SLA (Service Level Agreement)

### 3.2. Detecção

Para cada mês `t` no horizonte de simulação:

```python
if fila_pedidos[t] > capacidade[t]:
    ruptura_estoque[t] = True
    backlog[t] = fila_pedidos[t] - capacidade[t]
else:
    ruptura_estoque[t] = False
    backlog[t] = 0.0
```

### 3.3. Métricas de Ruptura

| Métrica | Descrição | Fórmula |
|---|---|---|
| `meses_com_ruptura` | Número de meses com ruptura | `sum(ruptura_estoque)` |
| `backlog_maximo` | Maior backlog acumulado | `max(backlog)` |
| `tempo_recuperacao` | Meses necessários para zerar backlog após ruptura | Calculado iterativamente |
| `custo_ruptura` | Custo estimado do backlog (horas extras, penalidades) | `backlog * custo_unitario * fator_penalidade` |

---

## 4. Contratos de Dados

### 4.1. Contrato de Entrada: `HistoricalSeries` (NOVO)

O bloco `historical_series_6m` existe no JSON (`R&R-FictMassData-Spec.md`), mas **não foi modelado no Contrato v2**. Precisamos criar este contrato.

```python
class HistoricalDataPoint(BaseModel):
    """Ponto de dados histórico para um KPI."""
    model_config = ConfigDict(extra="forbid")
    
    month: str  # Ex: "2026-06"
    value: float = Field(..., ge=0)

class HistoricalSeries(BaseModel):
    """Série histórica de 6 meses para calibração MAP e backtesting."""
    model_config = ConfigDict(extra="forbid")
    
    kpi_id: str
    data_points: List[HistoricalDataPoint] = Field(..., min_length=6, max_length=6)
```

### 4.2. Contrato de Saída: `FlowSimulationResult` (NOVO)

```python
class FlowSimulationResult(BaseModel):
    """Resultado da simulação PMSD para um processo ao longo do horizonte."""
    model_config = ConfigDict(extra="forbid")
    
    process_id: str
    horizon_months: int
    
    # Séries temporais
    stock_series: List[float] = Field(..., description="fila_pedidos[t]")
    flow_series: List[float] = Field(..., description="vazao_mensal[t]")
    saturation_series: List[float] = Field(..., description="saturacao[t]")
    unit_cost_series: List[float] = Field(..., description="custo_unitario[t]")
    
    # Análise de ruptura (NOVO)
    stockout_series: List[bool] = Field(..., description="ruptura_estoque[t]")
    backlog_series: List[float] = Field(..., description="backlog[t]")
    stockout_months: List[int] = Field(..., description="Meses com ruptura (1-indexed)")
    max_backlog: float = Field(..., ge=0, description="Maior backlog acumulado")
    recovery_months: int = Field(..., ge=0, description="Meses para zerar backlog após última ruptura")
    
    # Metadados
    seed: int
    initial_stock: float = Field(..., ge=0, description="Estoque inicial (t=0)")
```

---

## 5. Riscos e Mitigações

| Risco | Severidade | Mitigação |
|---|---|---|
| `historical_series_6m` não está no Contrato v2 | Alta | Criar contrato `HistoricalSeries` na UC03.2 |
| Equações de PMSD podem não convergir com dados sintéticos | Média | Validar com ground truth analítico simples (crescimento linear) |
| Saturação pode explodir se capacidade for subestimada | Média | Limitar saturação a [0, 3.0] com flag de alerta |
| Ruptura de estoque pode ser falsa positiva se capacidade for calculada incorretamente | Alta | Validar fórmula de capacidade com especialista de processo |

---

## 6. Rastreabilidade

| Decisão | Artefato de Origem | Artefato de Destino |
|---|---|---|
| Nome do motor: `PMSDEngine` | `R&D-FW-Proposal.md` (UC-03) | Este documento (seção 1.1) |
| Equações de System Dynamics | Pourbafrani & van der Aalst (2020) | Este documento (seção 2) |
| Análise de ruptura de estoque | Requisito do usuário | Este documento (seção 3) |
| Contrato `HistoricalSeries` | `R&R-FictMassData-Spec.md` | Este documento (seção 4.1) |
| Contrato `FlowSimulationResult` | `R&D-UseCase.md` (UC-03) | Este documento (seção 4.2) |

---

## 7. Aprovação

Este documento formaliza as decisões arquiteturais para a implementação do UC-03 (`PMSDEngine`), incluindo:
- Nome do motor e paradigma de modelagem
- Equações de System Dynamics (estoque, fluxo, atraso, saturação)
- **Análise de ruptura de estoque** (requisito adicional)
- Contratos de entrada (`HistoricalSeries`) e saída (`FlowSimulationResult`)
