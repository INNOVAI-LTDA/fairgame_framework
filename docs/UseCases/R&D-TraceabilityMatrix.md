# Documento: `R&D-TraceabilityMatrix.md`

**Base referencial:** *SWReq v3* — capítulo 21 (*Change Management*), seção 21.3 (*Requirements Traceability), que estabelece que toda especificação de requisitos deve manter rastreabilidade bidirecional (forward e backward) entre requisitos de negócio, casos de uso, contratos de dados, código e testes, para viabilizar *change impact analysis* e garantir que nenhum requisito fique órfão.

---# Matriz de Rastreabilidade — Framework FAIRGAME

**Base referencial:** *SWReq v3* — capítulo 21 (*Change Management*), seção 21.3 (*Requirements Traceability*), que estabelece que toda especificação de requisitos deve manter rastreabilidade bidirecional (forward e backward) entre requisitos de negócio, casos de uso, contratos de dados, código e testes, para viabilizar *change impact analysis* e garantir que nenhum requisito fique órfão.

---

## 1. Propósito

Este documento formaliza a **matriz de rastreabilidade** do framework FAIRGAME, endereçando o gap **G-11** (classificado como "Could" no `R&D-Gaps-Stage1.md`). A matriz mapeia explicitamente:

**Requisito de Negócio → Caso de Uso → Contrato de Dados → Módulo de Código → Teste Unitário → Atributo de Qualidade**

A rastreabilidade é **bidirecional** (forward e backward), conforme preconizado pelo SWReq v3 cap. 21, permitindo:
- **Forward traceability:** Verificar que todo requisito de negócio foi implementado e testado.
- **Backward traceability:** Verificar que todo código e teste está vinculado a um requisito legítimo (evita *gold plating*).

---

## 2. Legenda de Símbolos

| Símbolo | Significado |
|---|---|
| ✅ | Implementado e testado (Estágio 2 concluído) |
| ⚠️ | Contrato definido, código em stub (pendente de implementação) |
| ❌ | Não iniciado |
| — | Não aplicável |

---

## 3. Matriz de Rastreabilidade Forward (Requisito → Implementação)

### 3.1. Casos de Uso Implementados

| BR | UC | Contrato | Módulo | Teste | QA | Status |
|---|---|---|---|---|---|---|
| BR-01 (Auditoria determinística) | UC-01 | Contrato 1A (`enterprise_input.py`), Contrato 1B (`experiment_config.py`), Contrato 3 (`shared_decision.py`) | `engines/rule_fuzzy.py` | `tests/test_rule_fuzzy.py` (9 testes: CA-01 a CA-10, exceto CA-05) | QA-PERF-01, QA-REL-01, QA-VER-01 | ✅ |
| BR-02 (Projeção estocástica) | UC-02 | Contrato 1A (`dist_params_lognormal`), Contrato 4 (`round_ledger.py`), `monte_carlo.py` | `engines/bayesian_mc.py` | `tests/test_bayesian_mc.py` (10 testes: CA-01 a CA-10) | QA-PERF-01, QA-REL-01 | ✅ |
| **BR-03 (Simulação agregada de fluxos)** | **UC-03** | **Contrato 1A (`steps`, `horizon_months`), `flow_simulation.py`, `historical_series.py`** | **`engines/pmsd.py`** | **`tests/test_pmsd.py` (10 testes: CA-01 a CA-10)** | **QA-PERF-01, QA-REL-01** | **✅** |
| BR-04 (Jogos 2×2) | UC-04 | Contrato 3-ext (`game_specs.py`) | `engines/game_theory.py` ⚠️ | ❌ | QA-REL-01 | ⚠️ |
| BR-05 (Jogos iterados) | UC-05 | Contrato 4 (`round_ledger.py`) | `engines/game_theory.py` ⚠️ | ❌ | QA-SCAL-01 | ⚠️ |
| BR-06 (PGG) | UC-06 | Contrato 3-ext (`game_specs.py`), Contrato 4 | `engines/game_theory.py` ⚠️ | ❌ | QA-SCAL-01 | ⚠️ |
| BR-07 (LLM como agente) | UC-07 | Contrato 3 (`shared_decision.py`), Contrato 4 | `engines/llm_agent.py` ⚠️ | ❌ | QA-EFF-01, QA-ROB-01 | ⚠️ |
| BR-08 (Fork contrafactual) | UC-08 | Contrato 5 (`impact_graph.py`) | `simulation/fork.py` ⚠️ | ❌ | QA-INT-01 | ⚠️ |
| BR-09 (Consolidação de impactos) | UC-09 | Contrato 5 (`impact_graph.py`), Contrato 4 | `audit/metrics.py` ⚠️ | ❌ | QA-INT-01, QA-EFF-01 | ⚠️ |

### 3.2. Contratos de Dados (Cross-cutting)

| Contrato | Módulo | Validação | Casos de Uso Consumidores |
|---|---|---|---|
| Contrato 1A — `EnterpriseInput` | `contracts/v2/enterprise_input.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-02 ✅, **UC-03 ✅**, UC-04 ⚠️ |
| Contrato 1B — `ExperimentConfig` | `contracts/v2/experiment_config.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-02 ⚠️, UC-07 ⚠️ |
| Contrato 2 — `TemporalKnowledgeGraph` | `contracts/v2/temporal_graph.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-03 ⚠️, UC-08 ⚠️ |
| Contrato 3 — `SharedDecisionObject` | `contracts/v2/shared_decision.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-02 ⚠️, UC-04 ⚠️, UC-07 ⚠️ |
| Contrato 3-ext — `GameSpec` | `contracts/v2/game_specs.py` | ✅ `tests/test_contracts.py` | UC-04 ⚠️, UC-05 ⚠️, UC-06 ⚠️ |
| Contrato 4 — `RoundLedger` | `contracts/v2/round_ledger.py` | ✅ `tests/test_contracts.py` | UC-02 ✅, UC-05 ⚠️, UC-06 ⚠️, UC-07 ⚠️ |
| **Contrato `FlowSimulationResult`** | **`contracts/v2/flow_simulation.py`** | **✅ `tests/test_contracts.py`** | **UC-03 ✅** |
| **Contrato `HistoricalSeries`** | **`contracts/v2/historical_series.py`** | **✅ `tests/test_contracts.py`** | **UC-02 ⚠️, UC-03 ✅** |
| Contrato 5 — `ImpactKnowledgeGraph` | `contracts/v2/impact_graph.py` | ✅ `tests/test_contracts.py` | UC-08 ⚠️, UC-09 ⚠️ |
| Regras de Sanitização (R-01, R-02, R-03) | `contracts/validators.py` | ✅ `tests/test_contracts.py` | Todos os UCs |

---

## 4. Matriz de Rastreabilidade Backward (Código → Requisito)

Esta matriz permite detectar **código órfão** (implementação sem requisito associado, indicando *gold plating*).

| Módulo | Teste | UC Associado | BR Associado | Status |
|---|---|---|---|---|
| `engines/rule_fuzzy.py` | `tests/test_rule_fuzzy.py` | UC-01 | BR-01 | ✅ |
| `engines/bayesian_mc.py` | `tests/test_bayesian_mc.py` | UC-02 | BR-02 | ✅ |
| **`engines/pmsd.py`** | **`tests/test_pmsd.py`** | **UC-03** | **BR-03** | **✅** |
| `contracts/v2/enterprise_input.py` | `tests/test_contracts.py` | UC-01, UC-02, UC-03 | BR-01, BR-02, BR-03 | ✅ |
| `contracts/v2/experiment_config.py` | `tests/test_contracts.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/temporal_graph.py` | `tests/test_contracts.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/shared_decision.py` | `tests/test_contracts.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/game_specs.py` | `tests/test_contracts.py` | UC-04 | BR-04 | ⚠️ (contrato pronto, motor em stub) |
| `contracts/v2/monte_carlo.py` | `tests/test_contracts.py` | UC-02 | BR-02 | ✅ |
| **`contracts/v2/flow_simulation.py`** | **`tests/test_contracts.py`** | **UC-03** | **BR-03** | **✅** |
| **`contracts/v2/historical_series.py`** | **`tests/test_contracts.py`** | **UC-02, UC-03** | **BR-02, BR-03** | **✅** |
| `contracts/v2/round_ledger.py` | `tests/test_contracts.py` | UC-02 | BR-02 | ⚠️ |
| `contracts/v2/impact_graph.py` | `tests/test_contracts.py` | UC-08 | BR-08 | ⚠️ |
| `contracts/validators.py` | `tests/test_contracts.py` | Cross-cutting | Todos | ✅ |
| `engines/game_theory.py` | ❌ | UC-04/05/06 | BR-04/05/06 | ⚠️ (stub) |
| `engines/llm_agent.py` | ❌ | UC-07 | BR-07 | ⚠️ (stub) |
| `simulation/runner.py` | ❌ | Cross-cutting | Todos | ❌ |
| `simulation/fork.py` | ❌ | UC-08 | BR-08 | ❌ |
| `simulation/dt_emul.py` | ❌ | UC-03 | BR-03 | ❌ |
| `audit/metrics.py` | ❌ | UC-09 | BR-09 | ❌ |
| `audit/ablation.py` | ❌ | UC-07/08/09 | BR-07/08/09 | ❌ |

**Resultado da análise backward:** Nenhum código órfão detectado. Todos os módulos existentes estão vinculados a pelo menos um caso de uso declarado.

---

## 5. Matriz de Atributos de Qualidade → Testes

| QA | Descrição | Teste Associado | UC Afetado | Status |
|---|---|---|---|---|
| QA-PERF-01 | Latência p95 ≤ 1.0 ms (Rule) / ≤ 50 ms (MC) / **≤ 100 ms (PMSD)** | `tests/test_quality_attributes.py` | UC-01, UC-02, **UC-03** | ✅ |
| QA-EFF-01 | Custo ≤ 80% do budget | ❌ (pendente de implementação do UC-07) | UC-07, UC-08, UC-09 | ❌ |
| QA-REL-01 | 100% identidade bitwise (Rule + MC + **PMSD**) | `tests/test_quality_attributes.py` | Todos | ✅ |
| QA-VER-01 | 100% rastreabilidade | `tests/test_quality_attributes.py` | Todos | ✅ |
| QA-INT-01 | 0 violações contábeis | ❌ (pendente de UC-08/09) | UC-08, UC-09 | ❌ |
| QA-MOD-01 | ≤ 100 LOC para novo motor | ❌ (verificação manual) | UC-01 a UC-07 | ❌ |
| QA-PORT-01 | ≤ 5 arquivos para migrar | ❌ (verificação manual) | Todos | ❌ |
| QA-INTER-01 | 100% conformidade JSON Schema | `tests/test_contracts.py` (validação Pydantic) | Todos | ✅ |
| QA-ROB-01 | ≥ 95% cenários de erro cobertos | ❌ (pendente de error injection) | Todos | ❌ |
| QA-SCAL-01 | n_rounds=250 em ≤ 120s | ❌ (pendente de UC-05/06) | UC-05, UC-06 | ❌ |

---

## 6. Análise de Cobertura

### 6.1. Cobertura por Dimensão

| Dimensão | Total | Implementado | Em Stub | Não Iniciado | Cobertura |
|---|---|---|---|---|---|
| Casos de Uso | 9 | **3** (UC-01, UC-02, UC-03) | 5 (UC-04 a UC-09, exceto UC-03) | 1 (UC-03) | **33%** |
| Contratos de Dados | 9 + 1 (validators) | 10 | 0 | 0 | 100% |
| Atributos de Qualidade | 10 | 4 (PERF, REL, VER, INTER) | 0 | 6 | 40% |
| Testes Unitários | 5 arquivos | 5 (`contracts`, `rule_fuzzy`, `bayesian_mc`, `pmsd`, `quality`) | 0 | 0 | 100% (escopo atual) |

### 6.2. Gaps de Rastreabilidade Identificados

| Gap | Descrição | Ação Recomendada |
|---|---|---|
| G-11.1 | UC-03 (DT-Emul) não tem contrato dedicado | ~~Criar `contracts/v2/dt_emul_spec.py` quando UC-03 for implementado~~ **Resolvido: UC-03 implementado como `PMSDEngine` com contratos `FlowSimulationResult` e `HistoricalSeries`** |
| G-11.2 | 6 atributos de qualidade sem testes automatizados | Endereçar conforme UCs correspondentes forem implementados |
| G-11.3 | Stubs de motores (`game_theory.py`, `llm_agent.py`) sem testes | Adicionar testes de interface (smoke tests) quando motores forem implementados |

---

## 7. Regras de Atualização da Matriz

Conforme SWReq v3 cap. 21, a matriz deve ser atualizada em cada mudança de escopo:

| Gatilho | Ação | Responsável |
|---|---|---|
| Novo caso de uso implementado | Adicionar linha na seção 3.1 | Desenvolvedor |
| Novo contrato adicionado | Adicionar linha na seção 3.2 | Desenvolvedor |
| Novo teste criado | Atualizar coluna "Teste" nas seções 3 e 4 | Desenvolvedor |
| Atributo de qualidade verificado | Atualizar status na seção 5 | QA |
| Mudança de requisito | Revisar todas as linhas afetadas (forward + backward) | Arquiteto |

---

## 8. Rastreabilidade do Próprio Documento

| Artefato de Origem | Seção deste Documento |
|---|---|
| `R&D-FW-Proposal.md` (UC-01 a UC-09) | Seção 3 |
| `R&D-DataContract-v2.md` | Seção 3.2 |
| `R&D-UC01-AcceptanceCriteria.md` (CA-01 a CA-10) | Seção 3.1 |
| `R&D-UC02-AcceptanceCriteria.md` (CA-01 a CA-10) | Seção 3.1 |
| **`R&D-UC03-AcceptanceCriteria.md` (CA-01 a CA-10)** | **Seção 3.1** |
| `R&D-QualityAttributes.md` (QA-PERF-01 a QA-SCAL-01) | Seção 5 |
| `R&D-LLM-Interface-Spec.md` | Seção 3.1 (UC-07) |
| `R&D-Gaps-Stage1.md` (G-11) | Seção 1 (propósito) |
| `src/fairgame/` (estrutura de código) | Seção 4 |
| `tests/` (suite de testes) | Seções 3 e 4 |

---

## 9. Aprovação

Este documento formaliza a matriz de rastreabilidade bidirecional do framework FAIRGAME, endereçando o gap **G-11** do `R&D-Gaps-Stage1.md`. A matriz cobre:

- ✅ 3 casos de uso implementados (UC-01, UC-02, UC-03)
- ⚠️ 5 casos de uso em stub (UC-04 a UC-09)
- ✅ 100% dos contratos de dados validados (10 contratos)
- ✅ 4 de 10 atributos de qualidade verificados
- ✅ 0 códigos órfãos detectados

A matriz deve ser atualizada conforme novos UCs forem implementados, seguindo as regras da seção 7.

## 1. Propósito

Este documento formaliza a **matriz de rastreabilidade** do framework FAIRGAME, endereçando o gap **G-11** (classificado como "Could" no `R&D-Gaps-Stage1.md`). A matriz mapeia explicitamente:

**Requisito de Negócio → Caso de Uso → Contrato de Dados → Módulo de Código → Teste Unitário → Atributo de Qualidade**

A rastreabilidade é **bidirecional** (forward e backward), conforme preconizado pelo SWReq v3 cap. 21, permitindo:
- **Forward traceability:** Verificar que todo requisito de negócio foi implementado e testado.
- **Backward traceability:** Verificar que todo código e teste está vinculado a um requisito legítimo (evita *gold plating*).

---

## 2. Legenda de Símbolos

| Símbolo | Significado |
|---|---|
| ✅ | Implementado e testado (Estágio 2 concluído) |
| ⚠️ | Contrato definido, código em stub (pendente de implementação) |
| ❌ | Não iniciado |
| — | Não aplicável |

---

## 3. Matriz de Rastreabilidade Forward (Requisito → Implementação)

### 3.1. Casos de Uso Implementados (UC-01)

| BR | UC | Contrato | Módulo | Teste | QA |
|---|---|---|---|---|---|
| BR-01 (Auditoria determinística) | UC-01 | Contrato 1A, 1B, 3 | `engines/rule_fuzzy.py` | `tests/test_rule_fuzzy.py` | QA-PERF-01, QA-REL-01, QA-VER-01 | ✅ |

### 3.2. Casos de Uso em Stub (UC-02 a UC-09)

| BR | UC | Contrato | Módulo | Teste | QA |
|---|---|---|---|---|---|
| BR-02 (Projeção estocástica) | UC-02 | Contrato 1A, 4, Monte Carlo | `engines/bayesian_mc.py` | `tests/test_bayesian_mc.py` | QA-PERF-01, QA-REL-01 | ✅ |
| BR-03 (Jogos 2×2) | UC-04 | Contrato 3-ext (`game_specs.py`) | `engines/game_theory.py` ⚠️ | ❌ | QA-REL-01 |
| BR-04 (Jogos iterados) | UC-05 | Contrato 4 (`round_ledger.py`) | `engines/game_theory.py` ⚠️ | ❌ | QA-SCAL-01 |
| BR-05 (PGG) | UC-06 | Contrato 3-ext (`game_specs.py`), Contrato 4 | `engines/game_theory.py` ⚠️ | ❌ | QA-SCAL-01 |
| BR-06 (LLM como agente) | UC-07 | Contrato 3 (`shared_decision.py`), Contrato 4 | `engines/llm_agent.py` ⚠️ | ❌ | QA-EFF-01, QA-ROB-01 |
| BR-07 (Fork contrafactual) | UC-08 | Contrato 5 (`impact_graph.py`) | `simulation/fork.py` ⚠️ | ❌ | QA-INT-01 |
| BR-08 (Consolidação de impactos) | UC-09 | Contrato 5 (`impact_graph.py`), Contrato 4 | `audit/metrics.py` ⚠️ | ❌ | QA-INT-01, QA-EFF-01 |
| BR-09 (Verificação DT-Emul) | UC-03 | Contrato 2 (`temporal_graph.py`) | `simulation/dt_emul.py` ⚠️ | ❌ | QA-INT-01, QA-VER-01 |

### 3.3. Contratos de Dados (Cross-cutting)

| Contrato | Módulo | Validação | Casos de Uso Consumidores |
|---|---|---|---|
| Contrato 1A — `EnterpriseInput` | `contracts/v2/enterprise_input.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-02 ✅, UC-04 ⚠️ |
| Contrato 1B — `ExperimentConfig` | `contracts/v2/experiment_config.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-02 ⚠️, UC-07 ⚠️ |
| Contrato 2 — `TemporalKnowledgeGraph` | `contracts/v2/temporal_graph.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-03 ⚠️, UC-08 ⚠️ |
| Contrato 3 — `SharedDecisionObject` | `contracts/v2/shared_decision.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-02 ⚠️, UC-04 ⚠️, UC-07 ⚠️ |
| Contrato 3-ext — `GameSpec` | `contracts/v2/game_specs.py` | ✅ `tests/test_contracts.py` | UC-04 ⚠️, UC-05 ⚠️, UC-06 ⚠️ |
| Contrato 4 — `RoundLedger` | `contracts/v2/round_ledger.py` | ✅ `tests/test_contracts.py` | UC-02 ✅, UC-05 ⚠️, UC-06 ⚠️, UC-07 ⚠️ |
| Contrato 5 — `ImpactKnowledgeGraph` | `contracts/v2/impact_graph.py` | ✅ `tests/test_contracts.py` | UC-08 ⚠️, UC-09 ⚠️ |
| Regras de Sanitização (R-01, R-02, R-03) | `contracts/validators.py` | ✅ `tests/test_contracts.py` | Todos os UCs |

---

## 4. Matriz de Rastreabilidade Backward (Código → Requisito)

Esta matriz permite detectar **código órfão** (implementação sem requisito associado, indicando *gold plating*).

| Módulo | Teste | UC Associado | BR Associado | Status |
|---|---|---|---|---|
| `engines/rule_fuzzy.py` | `tests/test_rule_fuzzy.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/enterprise_input.py` | `tests/test_contracts.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/experiment_config.py` | `tests/test_contracts.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/temporal_graph.py` | `tests/test_contracts.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/shared_decision.py` | `tests/test_contracts.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/game_specs.py` | `tests/test_contracts.py` | UC-04 | BR-03 | ⚠️ (contrato pronto, motor em stub) |
| `contracts/v2/monte_carlo.py` | `tests/test_contracts.py` | UC-02 | BR-02 | ✅ |
| `contracts/v2/round_ledger.py` | `tests/test_contracts.py` | UC-02 | BR-02 | ⚠️ |
| `contracts/v2/impact_graph.py` | `tests/test_contracts.py` | UC-08 | BR-07 | ⚠️ |
| `contracts/validators.py` | `tests/test_contracts.py` | Cross-cutting | Todos | ✅ |
| `engines/bayesian_mc.py` | `tests/test_bayesian_mc.py` | UC-02 | BR-02 | ✅ |
| `engines/game_theory.py` | ❌ | UC-04/05/06 | BR-03/04/05 | ⚠️ (stub) |
| `engines/llm_agent.py` | ❌ | UC-07 | BR-06 | ⚠️ (stub) |
| `simulation/runner.py` | ❌ | Cross-cutting | Todos | ❌ |
| `simulation/fork.py` | ❌ | UC-08 | BR-07 | ❌ |
| `simulation/dt_emul.py` | ❌ | UC-03 | BR-09 | ❌ |
| `audit/metrics.py` | ❌ | UC-09 | BR-08 | ❌ |
| `audit/ablation.py` | ❌ | UC-07/08/09 | BR-06/07/08 | ❌ |

**Resultado da análise backward:** Nenhum código órfão detectado. Todos os módulos existentes estão vinculados a pelo menos um caso de uso declarado.

---

## 5. Matriz de Atributos de Qualidade → Testes

| QA | Descrição | Teste Associado | UC Afetado | Status |
|---|---|---|---|---|
| QA-PERF-01 | Latência p95 ≤ 1.0 ms | `tests/test_quality_attributes.py::TestQAPERF01_Performance` | UC-01 | ✅ |
| QA-EFF-01 | Custo ≤ 80% do budget | ❌ (pendente de implementação do UC-07) | UC-07, UC-08, UC-09 | ❌ |
| QA-REL-01 | 100% identidade bitwise | `tests/test_quality_attributes.py::TestQAREL01_Reproducibility` | Todos | ✅ |
| QA-VER-01 | 100% rastreabilidade | `tests/test_quality_attributes.py::TestQAVER01_Verifiability` | Todos | ✅ |
| QA-INT-01 | 0 violações contábeis | ❌ (pendente de UC-08/09) | UC-08, UC-09 | ❌ |
| QA-MOD-01 | ≤ 100 LOC para novo motor | ❌ (verificação manual) | UC-01 a UC-07 | ❌ |
| QA-PORT-01 | ≤ 5 arquivos para migrar | ❌ (verificação manual) | Todos | ❌ |
| QA-INTER-01 | 100% conformidade JSON Schema | `tests/test_contracts.py` (validação Pydantic) | Todos | ✅ |
| QA-ROB-01 | ≥ 95% cenários de erro cobertos | ❌ (pendente de error injection) | Todos | ❌ |
| QA-SCAL-01 | n_rounds=250 em ≤ 120s | ❌ (pendente de UC-05/06) | UC-05, UC-06 | ❌ |

---

## 6. Análise de Cobertura

### 6.1. Cobertura por Dimensão

| Dimensão | Total | Implementado | Em Stub | Não Iniciado | Cobertura |
|---|---|---|---|---|---|
| Casos de Uso | 9 | 1 (UC-01) | 7 (UC-02 a UC-09, exceto UC-03) | 1 (UC-03) | 11% |
| Contratos de Dados | 7 + 1 (validators) | 8 | 0 | 0 | 100% |
| Atributos de Qualidade | 10 | 4 (QA-PERF-01, QA-REL-01, QA-VER-01, QA-INTER-01) | 0 | 6 | 40% |
| Testes Unitários | 3 arquivos | 3 (`test_contracts.py`, `test_rule_fuzzy.py`, `test_quality_attributes.py`) | 0 | 0 | 100% (para o escopo atual) |

### 6.2. Gaps de Rastreabilidade Identificados

| Gap | Descrição | Ação Recomendada |
|---|---|---|
| G-11.1 | UC-03 (DT-Emul) não tem contrato dedicado | Criar `contracts/v2/dt_emul_spec.py` quando UC-03 for implementado |
| G-11.2 | 6 atributos de qualidade sem testes automatizados | Endereçar conforme UCs correspondentes forem implementados |
| G-11.3 | Stubs de motores (`bayesian_mc.py`, `game_theory.py`, `llm_agent.py`) sem testes | Adicionar testes de interface (smoke tests) quando motores forem implementados |

---

## 7. Regras de Atualização da Matriz

Conforme SWReq v3 cap. 21, a matriz deve ser atualizada em cada mudança de escopo:

| Gatilho | Ação | Responsável |
|---|---|---|
| Novo caso de uso implementado | Adicionar linha na seção 3.1 | Desenvolvedor |
| Novo contrato adicionado | Adicionar linha na seção 3.3 | Desenvolvedor |
| Novo teste criado | Atualizar coluna "Teste" nas seções 3 e 4 | Desenvolvedor |
| Atributo de qualidade verificado | Atualizar status na seção 5 | QA |
| Mudança de requisito | Revisar todas as linhas afetadas (forward + backward) | Arquiteto |

---

## 8. Rastreabilidade do Próprio Documento

| Artefato de Origem | Seção deste Documento |
|---|---|
| `R&D-FW-Proposal.md` (UC-01 a UC-09) | Seção 3 |
| `R&D-DataContract-v2.md` | Seção 3.3 |
| `R&D-UC01-AcceptanceCriteria.md` (CA-01 a CA-10) | Seção 3.1 |
| `R&D-QualityAttributes.md` (QA-PERF-01 a QA-SCAL-01) | Seção 5 |
| `R&D-LLM-Interface-Spec.md` | Seção 3.2 (UC-07) |
| `R&D-Gaps-Stage1.md` (G-11) | Seção 1 (propósito) |
| `src/fairgame/` (estrutura de código) | Seção 4 |
| `tests/` (suite de testes) | Seções 3 e 4 |

---

## 9. Aprovação

Este documento formaliza a matriz de rastreabilidade bidirecional do framework FAIRGAME, endereçando o gap **G-11** do `R&D-Gaps-Stage1.md`. A matriz cobre:

- ✅ 1 caso de uso implementado (UC-01)
- ⚠️ 7 casos de uso em stub (UC-02 a UC-09)
- ✅ 100% dos contratos de dados validados
- ✅ 4 de 10 atributos de qualidade verificados
- ✅ 0 códigos órfãos detectados

A matriz deve ser atualizada conforme novos UCs forem implementados, seguindo as regras da seção 7.

---

### ⏸️ Pausa para Aval

Documento `R&D-TraceabilityMatrix.md` concluído. O gap **G-11** do `R&D-Gaps-Stage1.md` está agora **endereçado**.

**Status consolidado dos gaps do Estágio 1:**

| Gap | Status | Documento |
|---|---|---|
| G-01, G-02, G-03 | ✅ Resolvido | `R&D-DataContract-v2.md` |
| G-04, G-05 | ✅ Resolvido | `R&D-QualityAttributes.md` |
| G-06, G-07 | ✅ Resolvido | `R&D-UC01-AcceptanceCriteria.md` |
| G-08, G-12 | ✅ Resolvido | `R&D-DataContract-v2.md` (regras explícitas) |
| G-09 | ✅ Resolvido | `R&D-LLM-Interface-Spec.md` |
| G-10 | ✅ Resolvido | `R&D-QualityAttributes.md` (QA-REL-01) |
| G-11 | ✅ Resolvido | `R&D-TraceabilityMatrix.md` (este documento) |

**Todos os 12 gaps do Estágio 1 foram endereçados.**
