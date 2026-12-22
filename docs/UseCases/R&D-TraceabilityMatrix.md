# Documento Completo: `R&D-TraceabilityMatrix.md` (Versão Atualizada)

**Base referencial:** *SWReq v3* — capítulo 21 (*Change Management*), seção 21.3 (*Requirements Traceability*), que estabelece que toda especificação de requisitos deve manter rastreabilidade bidirecional (forward e backward) entre requisitos de negócio, casos de uso, contratos de dados, código e testes, para viabilizar *change impact analysis* e garantir que nenhum requisito fique órfão; *SWEBOK v4* — capítulo 9 (*Software Quality*), seção 9.3 (*Software Quality Measurement*).

---

## 1. Propósito

Este documento formaliza a **matriz de rastreabilidade** do framework FAIRGAME, endereçando o gap **G-11** (classificado como "Must" no `R&D-Gaps-Stage1.md`). A matriz mapeia explicitamente:

**Requisito de Negócio → Caso de Uso → Contrato de Dados → Módulo de Código → Teste Unitário → Atributo de Qualidade**

A rastreabilidade é **bidirecional** (forward e backward), conforme preconizado pelo SWReq v3 cap. 21, permitindo:
- **Forward traceability:** Verificar que todo requisito de negócio foi implementado e testado.
- **Backward traceability:** Verificar que todo código e teste está vinculado a um requisito legítimo (evita *gold plating*).

---

## 2. Legenda de Símbolos

| Símbolo | Significado |
|---|---|
| ✅ | Implementado e testado (Estágio 2 concluído) |
| ✅ (Opção B) | Implementado parcialmente — apenas Opção B concluída |
| ⚠️ | Contrato definido, código em stub (pendente de implementação) |
| ❌ | Não iniciado |
| ⏳ | Pendente (Opção A em planejamento) |
| — | Não aplicável |

---

## 3. Matriz de Rastreabilidade Forward (Requisito → Implementação)

### 3.1. Casos de Uso Implementados

| BR | UC | Contrato | Módulo | Teste | QA | Status |
|---|---|---|---|---|---|---|
| BR-01 (Auditoria determinística) | UC-01 | Contrato 1A, 1B, 3 | `engines/rule_fuzzy.py` | `tests/test_rule_fuzzy.py` (9 testes) | QA-PERF-01, QA-REL-01, QA-VER-01 | ✅ |
| BR-02 (Projeção estocástica) | UC-02 | Contrato 1A, 4, `monte_carlo.py` | `engines/bayesian_mc.py` | `tests/test_bayesian_mc.py` (10 testes) | QA-PERF-01, QA-REL-01 | ✅ |
| BR-03 (Simulação agregada) | UC-03 | Contrato 1A, `flow_simulation.py`, `historical_series.py` | `engines/pmsd.py` | `tests/test_pmsd.py` (10 testes) | QA-PERF-01, QA-REL-01 | ✅ |
| BR-04 (Rateio cooperativo e equilíbrio) | UC-04 | Contrato 3-ext (`game_specs.py`), `game_result.py` | `engines/game_theory.py` | `tests/test_game_theory.py` (14 testes) | QA-PERF-01, QA-REL-01 | ✅ |
| BR-05 (Decisão descentralizada sob concept drift) | UC-05 | `active_inference.py` (AIFMatrices, AgentProfile, InferenceResult, InferenceSequence) | `engines/active_inference.py` | `tests/test_active_inference.py` (17 testes) | QA-PERF-01, QA-REL-01 | ✅ (Opção B concluída; Opção A pendente) |
| BR-06 (Jogos iterados) | UC-06 | Contrato 4 (`round_ledger.py`) | `engines/game_theory.py` ⚠️ | ❌ | QA-SCAL-01 | ⚠️ |
| BR-07 (LLM como agente) | UC-07 | Contrato 3, Contrato 4 | `engines/llm_agent.py` ⚠️ | ❌ | QA-EFF-01, QA-ROB-01 | ⚠️ |
| BR-08 (Fork contrafactual) | UC-08 | Contrato 5 (`impact_graph.py`) | `simulation/fork.py` ⚠️ | ❌ | QA-INT-01 | ⚠️ |
| BR-09 (Consolidação de impactos) | UC-09 | Contrato 5, Contrato 4 | `audit/metrics.py` ⚠️ | ❌ | QA-INT-01, QA-EFF-01 | ⚠️ |

### 3.2. Contratos de Dados (Cross-cutting)

| Contrato | Módulo | Validação | Casos de Uso Consumidores |
|---|---|---|---|
| Contrato 1A — `EnterpriseInput` | `contracts/v2/enterprise_input.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-02 ✅, UC-03 ✅, UC-04 ⚠️ |
| Contrato 1B — `ExperimentConfig` | `contracts/v2/experiment_config.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-02 ⚠️, UC-07 ⚠️ |
| Contrato 2 — `TemporalKnowledgeGraph` | `contracts/v2/temporal_graph.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-03 ⚠️, UC-08 ⚠️ |
| Contrato 3 — `SharedDecisionObject` | `contracts/v2/shared_decision.py` | ✅ `tests/test_contracts.py` | UC-01 ✅, UC-02 ⚠️, UC-04 ⚠️, UC-07 ⚠️ |
| Contrato 3-ext — `GameSpec` | `contracts/v2/game_specs.py` | ✅ `tests/test_contracts.py` | UC-04 ✅, UC-06 ⚠️ |
| Contrato `AIFMatrices` | `contracts/v2/active_inference.py` | ✅ `tests/test_contracts.py` | UC-05 ✅ |
| Contrato `AgentProfile` | `contracts/v2/active_inference.py` | ✅ `tests/test_contracts.py` | UC-05 ✅ |
| Contrato `InferenceResult` | `contracts/v2/active_inference.py` | ✅ `tests/test_contracts.py` | UC-05 ✅ |
| Contrato `InferenceSequence` | `contracts/v2/active_inference.py` | ✅ `tests/test_contracts.py` | UC-05 ✅ |
| Contrato `GameResult` | `contracts/v2/game_result.py` | ✅ `tests/test_contracts.py` | UC-04 ✅ |
| Contrato 4 — `RoundLedger` | `contracts/v2/round_ledger.py` | ✅ `tests/test_contracts.py` | UC-02 ✅, UC-06 ⚠️, UC-07 ⚠️ |
| Contrato 5 — `ImpactKnowledgeGraph` | `contracts/v2/impact_graph.py` | ✅ `tests/test_contracts.py` | UC-08 ⚠️, UC-09 ⚠️ |
| Contrato `MonteCarloProjection` | `contracts/v2/monte_carlo.py` | ✅ `tests/test_contracts.py` | UC-02 ✅ |
| Contrato `FlowSimulationResult` | `contracts/v2/flow_simulation.py` | ✅ `tests/test_contracts.py` | UC-03 ✅ |
| Contrato `HistoricalSeries` | `contracts/v2/historical_series.py` | ✅ `tests/test_contracts.py` | UC-02 ⚠️, UC-03 ✅ |
| Regras de Sanitização (R-01, R-02, R-03) | `contracts/validators.py` | ✅ `tests/test_contracts.py` | Todos os UCs |

---

## 4. Matriz de Rastreabilidade Backward (Código → Requisito)

Esta matriz permite detectar **código órfão** (implementação sem requisito associado, indicando *gold plating*).

| Módulo | Teste | UC Associado | BR Associado | Status |
|---|---|---|---|---|
| `engines/rule_fuzzy.py` | `tests/test_rule_fuzzy.py` | UC-01 | BR-01 | ✅ |
| `engines/bayesian_mc.py` | `tests/test_bayesian_mc.py` | UC-02 | BR-02 | ✅ |
| `engines/pmsd.py` | `tests/test_pmsd.py` | UC-03 | BR-03 | ✅ |
| `engines/game_theory.py` | `tests/test_game_theory.py` | UC-04 | BR-04 | ✅ |
| `engines/active_inference.py` | `tests/test_active_inference.py` | UC-05 | BR-05 | ✅ |
| `contracts/v2/enterprise_input.py` | `tests/test_contracts.py` | UC-01, UC-02, UC-03 | BR-01, BR-02, BR-03 | ✅ |
| `contracts/v2/experiment_config.py` | `tests/test_contracts.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/temporal_graph.py` | `tests/test_contracts.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/shared_decision.py` | `tests/test_contracts.py` | UC-01 | BR-01 | ✅ |
| `contracts/v2/game_specs.py` | `tests/test_contracts.py` | UC-04 | BR-04 | ✅ |
| `contracts/v2/game_result.py` | `tests/test_contracts.py` | UC-04 | BR-04 | ✅ |
| `contracts/v2/active_inference.py` | `tests/test_contracts.py` | UC-05 | BR-05 | ✅ |
| `contracts/v2/monte_carlo.py` | `tests/test_contracts.py` | UC-02 | BR-02 | ✅ |
| `contracts/v2/flow_simulation.py` | `tests/test_contracts.py` | UC-03 | BR-03 | ✅ |
| `contracts/v2/historical_series.py` | `tests/test_contracts.py` | UC-02, UC-03 | BR-02, BR-03 | ✅ |
| `contracts/v2/round_ledger.py` | `tests/test_contracts.py` | UC-02 | BR-02 | ⚠️ |
| `contracts/v2/impact_graph.py` | `tests/test_contracts.py` | UC-08 | BR-08 | ⚠️ |
| `contracts/validators.py` | `tests/test_contracts.py` | Cross-cutting | Todos | ✅ |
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
| QA-PERF-01 | Latência p95 ≤ 1.0 ms (Rule) / ≤ 50 ms (MC, AIF) / ≤ 100 ms (PMSD) / ≤ 10 ms (Game) | `tests/test_quality_attributes.py` | UC-01, UC-02, UC-03, UC-04, UC-05 | ✅ |
| QA-EFF-01 | Custo ≤ 80% do budget | ❌ (pendente de implementação do UC-07) | UC-07, UC-08, UC-09 | ❌ |
| QA-REL-01 | 100% identidade bitwise (Rule + MC + PMSD + Game + AIF) | `tests/test_quality_attributes.py` | Todos | ✅ |
| QA-VER-01 | 100% rastreabilidade | `tests/test_quality_attributes.py` | Todos | ✅ |
| QA-INT-01 | 0 violações contábeis | ❌ (pendente de UC-08/09) | UC-08, UC-09 | ❌ |
| QA-MOD-01 | ≤ 100 LOC para novo motor | ❌ (verificação manual) | UC-01 a UC-07 | ❌ |
| QA-PORT-01 | ≤ 5 arquivos para migrar | ❌ (verificação manual) | Todos | ❌ |
| QA-INTER-01 | 100% conformidade JSON Schema | `tests/test_contracts.py` (validação Pydantic) | Todos | ✅ |
| QA-ROB-01 | ≥ 95% cenários de erro cobertos | ❌ (pendente de error injection) | Todos | ❌ |
| QA-SCAL-01 | n_rounds=250 em ≤ 120s | ❌ (pendente de UC-06) | UC-06 | ❌ |

---

## 6. Análise de Cobertura

### 6.1. Cobertura por Dimensão

| Dimensão | Total | Implementado | Em Stub | Não Iniciado | Cobertura |
|---|---|---|---|---|---|
| Casos de Uso | 9 | 5 (UC-01, UC-02, UC-03, UC-04, UC-05 Opção B) | 4 (UC-06, UC-07, UC-08, UC-09) | — | **55%** |
| Contratos de Dados | 16 + 1 (validators) | 17 | 0 | 0 | 100% |
| Atributos de Qualidade | 10 | 4 (PERF, REL, VER, INTER) | 0 | 6 | 40% |
| Testes Unitários | 8 arquivos | 8 | 0 | 0 | 100% (escopo atual) |

### 6.2. Gaps de Rastreabilidade Identificados

| Gap | Descrição | Ação Recomendada |
|---|---|---|
| G-11.1 | ~~UC-03 (DT-Emul) não tem contrato dedicado~~ | ✅ **Resolvido**: UC-03 implementado como `PMSDEngine` com contratos `FlowSimulationResult` e `HistoricalSeries` |
| G-11.2 | 6 atributos de qualidade sem testes automatizados | Endereçar conforme UCs correspondentes forem implementados |
| G-11.3 | Stubs de motores (`llm_agent.py`) sem testes | Adicionar testes de interface (smoke tests) quando motores forem implementados |
| G-11.4 | Ground truth matemático precisa de validação independente | Lição aprendida no UC-04 (Cournot n≥3) e UC-05 (fórmula do EFE) — re-derivação analítica obrigatória |
| G-11.5 | UC-05 parcialmente implementado (apenas Opção B) | UC-05 Opção A (Streaming ML) pendente; relatório da Opção B em `R&D-UC05B-ImplementationReport.md` |
| G-11.6 | Lições aprendidas do UC-05 não consolidadas | Documentadas em `R&D-UC05B-ImplementationReport.md` (seção 7) e `R&D-Colab-BestPractices.md` |

### 6.3. Status Consolidado por Opção (UC-05)

| Opção | Descrição | Status | Testes | Cobertura | Relatório |
|---|---|---|---|---|---|
| B | Active Inference Puro (VFE + EFE) | ✅ Concluída | 17 testes | > 80% | `R&D-UC05B-ImplementationReport.md` |
| A | Núcleo + Streaming ML (CUSUM, KS, EMA) | ⏳ Pendente | — | — | `R&D-UC05A-ImplementationReport.md` (a ser gerado) |
| C | Deep Learning (LSTM/GRU) | ❌ Fora do escopo | — | — | — |

**Gate de transição Opção B → Opção A:** Conforme documentado em `R&D-UC05B-ImplementationReport.md` (seção 8), todos os critérios de gate foram cumpridos.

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
| Nova opção de UC concluída | Atualizar seção 6.3 e gate de transição | Desenvolvedor |

---

## 8. Rastreabilidade do Próprio Documento

| Artefato de Origem | Seção deste Documento |
|---|---|
| `R&D-FW-Proposal.md` (UC-01 a UC-09) | Seção 3 |
| `R&D-DataContract-v2.md` | Seção 3.2 |
| `R&D-UC01-AcceptanceCriteria.md` (CA-01 a CA-10) | Seção 3.1 |
| `R&D-UC02-AcceptanceCriteria.md` (CA-01 a CA-10) | Seção 3.1 |
| `R&D-UC03-AcceptanceCriteria.md` (CA-01 a CA-10) | Seção 3.1 |
| `R&D-UC04-AcceptanceCriteria.md` (CA-01 a CA-10) | Seção 3.1 |
| `R&D-UC05B-AcceptanceCriteria.md` (CA-01 a CA-10) | Seção 3.1 |
| **`R&D-UC05B-ImplementationReport.md`** | **Seções 3.1, 6.2, 6.3** |
| `R&D-QualityAttributes.md` (QA-PERF-01 a QA-SCAL-01) | Seção 5 |
| `R&D-LLM-Interface-Spec.md` | Seção 3.1 (UC-07) |
| `R&D-Gaps-Stage1.md` (G-11) | Seção 1 (propósito) |
| `R&D-Colab-BestPractices.md` | Seção 6.2 (G-11.6) |
| `src/fairgame/` (estrutura de código) | Seção 4 |
| `tests/` (suite de testes) | Seções 3 e 4 |

---

## 9. Aprovação

Este documento formaliza a matriz de rastreabilidade bidirecional do framework FAIRGAME, endereçando o gap **G-11** do `R&D-Gaps-Stage1.md`. A matriz cobre:

- ✅ 5 casos de uso implementados (UC-01, UC-02, UC-03, UC-04, UC-05 Opção B)
- ⚠️ 4 casos de uso em stub (UC-06, UC-07, UC-08, UC-09)
- ⏳ 1 caso de uso parcialmente implementado (UC-05 Opção A pendente)
- ✅ 100% dos contratos de dados validados (17 contratos)
- ✅ 4 de 10 atributos de qualidade verificados
- ✅ 0 códigos órfãos detectados

**Gate de transição Opção B → Opção A do UC-05:** Conforme documentado em `R&D-UC05B-ImplementationReport.md` (seção 8), todos os critérios de gate foram cumpridos:
- Núcleo de VFE validado (CA-02, CA-03, CA-10)
- Núcleo de EFE validado (CA-04, CA-05 após correção)
- Reprodutibilidade garantida (QA-REL-01)
- Performance dentro da meta (QA-PERF-01, p95 ≤ 50 ms)
- Cobertura de testes ≥ 80%
- Zero códigos órfãos
- Erro de modelagem corrigido (fórmula do EFE)
- Lições aprendidas documentadas

A matriz deve ser atualizada conforme novos UCs forem implementados, seguindo as regras da seção 7.

---

## 10. Histórico de Revisões

| Versão | Data | Alterações | Autor |
|---|---|---|---|
| 1.0 | 2026-12-17 | Versão inicial (após UC-01) | Desenvolvedor |
| 1.1 | 2026-12-17 | Adição de UC-02 | Desenvolvedor |
| 1.2 | 2026-12-17 | Adição de UC-03 | Desenvolvedor |
| 1.3 | 2026-12-21 | Adição de UC-04 | Desenvolvedor |
| 1.4 | 2026-12-23 | Adição de UC-05 Opção B; criação da seção 6.3 (status por opção); adição de G-11.5 e G-11.6; referência ao `R&D-UC05B-ImplementationReport.md`; gate de transição documentado | Desenvolvedor |
