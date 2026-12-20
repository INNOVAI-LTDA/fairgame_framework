# Documento: `R&D-QualityAttributes.md`

**Base referencial:** *Software Requirements (SWReq v3)* — especificamente o **Capítulo 14** (*Beyond Functionality*), que estabelece o procedimento para explorar, definir e especificar atributos de qualidade de software usando a linguagem Planguage de Gilb, e o **Capítulo 2** (*Requirements from the Customer's Perspective*) para identificação de stakeholders e suas expectativas de qualidade.

---

## 1. Propósito

Este documento quantifica os **atributos de qualidade não-funcionais** do framework FAIRGAME (EDT + Teoria dos Jogos), resolvendo os gaps **G-04** (latência sem meta formal), **G-05** (budget como NFR) e **G-10** (reprodutibilidade não verificada) identificados no `R&D-Gaps-Stage1.md`. Segue a notação **Planguage** de Tom Gilb (SWReq cap. 14, p. 287) para garantir que cada atributo seja **mensurável, testável e rastreável**.

---

## 2. Metodologia de Seleção de Atributos

Conforme SWReq cap. 14, a seleção de atributos relevantes deve envolver um corte transversal de stakeholders. Para o framework FAIRGAME, os stakeholders identificados são:

| Stakeholder | Preocupação Primária de Qualidade |
|---|---|
| Pesquisador / Cientista de Dados | Reprodutibilidade, verifiabilidade, integridade |
| Engenheiro de Processos / Auditor | Performance, confiabilidade, robustez |
| Arquiteto de IA | Interoperabilidade, modificabilidade, portabilidade |
| Gestor Estratégico | Eficiência (custo), escalabilidade |
| Mantenedor do Framework | Modificabilidade, reusabilidade, portabilidade |

A matriz de relevância (SWReq Figura 14-1) resultante selecionou **10 atributos** como críticos para o projeto.

---

## 3. Especificação dos Atributos de Qualidade (Planguage)

Cada atributo é especificado usando os campos Planguage padrão: **Scale** (unidade), **Meter** (método de medição), **Minimum** (limiar aceitável), **Target** (meta desejada), **Outstanding** (excelência).

### 3.1. Performance (Tempo de Resposta do Motor Determinístico)

| Campo | Especificação |
|---|---|
| **Tag** | `QA-PERF-01` |
| **Scale** | Milissegundos (ms) de wall-clock time |
| **Meter** | `time.perf_counter()` em Python, medido sobre 100 execuções consecutivas do `RuleFuzzyEngine.evaluate_step()` com a massa de 10 passos |
| **Minimum** | ≤ 5.0 ms (p95) para a massa completa de 10 passos |
| **Target** | ≤ 1.0 ms (p95) |
| **Outstanding** | ≤ 0.3 ms (p95) |
| **Past** | ~0.3 ms medido no Estágio 1 (Célula 5) |
| **Gap resolvido** | G-04 |

### 3.2. Efficiency (Custo Financeiro por Experimento)

| Campo | Especificação |
|---|---|
| **Tag** | `QA-EFF-01` |
| **Scale** | Dólares americanos (USD) de custo acumulado de API |
| **Meter** | Soma de `api_cost_usd` em todos os `RoundLedger` de um `SimulationRun`, comparada ao `budget_usd` declarado no `ExperimentConfig` |
| **Minimum** | Custo acumulado nunca excede `budget_usd` (hard limit) |
| **Target** | Custo acumulado ≤ 80% do `budget_usd` em 95% dos experimentos |
| **Outstanding** | Custo acumulado ≤ 60% do `budget_usd` com ganho analítico mensurável (TOST p < 0.05) |
| **Gap resolvido** | G-05 |

### 3.3. Reliability (Reprodutibilidade Determinística)

| Campo | Especificação |
|---|---|
| **Tag** | `QA-REL-01` |
| **Scale** | Taxa de identidade bitwise entre execuções (0.0 a 1.0) |
| **Meter** | Executar o mesmo `ExperimentConfig` (mesmo `seed`, mesmos dados) duas vezes; comparar serialização JSON de todos os `SharedDecisionObject` e `RoundLedger` |
| **Minimum** | 100% de identidade (determinismo estrito) |
| **Target** | 100% |
| **Outstanding** | 100% + documentação de todas as fontes de não-determinismo (ex: hash de dict, ordem de iteração) |
| **Past** | Não verificado formalmente no Estágio 1 |
| **Gap resolvido** | G-10 |

### 3.4. Verifiability (Auditabilidade de Decisões)

| Campo | Especificação |
|---|---|
| **Tag** | `QA-VER-01` |
| **Scale** | Percentual de `SharedDecisionObject` com rastreabilidade completa (step_id + policy_id + rationale) |
| **Meter** | Validação Pydantic do contrato de saída; contagem de SDOs com todos os campos obrigatórios preenchidos |
| **Minimum** | 100% dos SDOs emitidos devem ter rastreabilidade completa |
| **Target** | 100% |
| **Outstanding** | 100% + geração automática de relatório de auditoria em formato legível (PDF/Markdown) |

### 3.5. Integrity (Invariantes Contábeis)

| Campo | Especificação |
|---|---|
| **Tag** | `QA-INT-01` |
| **Scale** | Número de violações de invariantes contábeis por execução |
| **Meter** | Verificação pós-execução de: (i) soma de `shapley_attribution` = ganho total; (ii) `delta_p10 ≤ delta_p50 ≤ delta_p90`; (iii) `payback_month_range[0] ≤ payback_month_range[1]` |
| **Minimum** | 0 violações |
| **Target** | 0 |
| **Outstanding** | 0 + testes de propriedade (property-based testing) com Hypothesis cobrindo 10.000 combinações |

### 3.6. Modifiability (Extensibilidade de Motores)

| Campo | Especificação |
|---|---|
| **Tag** | `QA-MOD-01` |
| **Scale** | Número de linhas de código (LOC) para adicionar um novo motor de decisão compatível |
| **Meter** | Contagem de LOC necessárias para implementar um novo `DecisionEngine` que emite `SharedDecisionObject` válido, sem modificar o núcleo do framework |
| **Minimum** | ≤ 200 LOC |
| **Target** | ≤ 100 LOC |
| **Outstanding** | ≤ 50 LOC (apenas overrides de método) |

### 3.7. Portability (Colab → Produção)

| Campo | Especificação |
|---|---|
| **Tag** | `QA-PORT-01` |
| **Scale** | Número de modificações necessárias para migrar do Colab para um package Python instalável |
| **Meter** | Contagem de arquivos/células que precisam ser refatorados para transformar o notebook em package com `pyproject.toml`, testes unitários e CI/CD |
| **Minimum** | ≤ 10 arquivos modificados |
| **Target** | ≤ 5 arquivos |
| **Outstanding** | ≤ 2 arquivos (apenas reorganização de diretórios) |

### 3.8. Interoperability (Contratos de Dados)

| Campo | Especificação |
|---|---|
| **Tag** | `QA-INTER-01` |
| **Scale** | Percentual de conformidade com JSON Schema publicado |
| **Meter** | Validação de arquivos JSON de entrada contra o schema Pydantic (Contrato v2) |
| **Minimum** | 100% de conformidade ou falha explícita com mensagem de erro |
| **Target** | 100% |
| **Outstanding** | 100% + schema versioning com backward compatibility documentada |

### 3.9. Robustness (Tratamento de Erros)

| Campo | Especificação |
|---|---|
| **Tag** | `QA-ROB-01` |
| **Scale** | Percentual de cenários de erro cobertos com tratamento explícito |
| **Meter** | Matriz de cenários de erro (JSON malformado, grafo desconexo, step sem política, LLM indisponível) × cobertura de código com try/except ou validação |
| **Minimum** | ≥ 80% dos cenários cobertos |
| **Target** | ≥ 95% |
| **Outstanding** | 100% + testes de mutação (mutation testing) |
| **Gap relacionado** | G-12 |

### 3.10. Scalability (Jogos Iterados Longos)

| Campo | Especificação |
|---|---|
| **Tag** | `QA-SCAL-01` |
| **Scale** | Número máximo de rodadas (`n_rounds`) executáveis em tempo hábil |
| **Meter** | Tempo de execução de um `SimulationRun` com `n_rounds` variando de 25 a 500, medido em ambiente Colab padrão (T4 GPU ou CPU) |
| **Minimum** | `n_rounds = 100` em ≤ 60 segundos |
| **Target** | `n_rounds = 250` em ≤ 120 segundos |
| **Outstanding** | `n_rounds = 500` em ≤ 300 segundos com early stopping |

---

## 4. Matriz de Trade-offs (SWReq cap. 14, p. 288)

Conforme SWReq, atributos de qualidade frequentemente entram em conflito. A matriz abaixo documenta os trade-offs explícitos para o framework FAIRGAME:

| Atributo A | Atributo B | Natureza do Conflito | Resolução Adotada |
|---|---|---|---|
| **Performance** | **Verifiability** | Auditoria completa (rationale + trace) adiciona overhead | Priorizar verifiability; performance é secundária para motores determinísticos (já são sub-ms) |
| **Efficiency** | **Scalability** | Mais rodadas = mais custo de API | Hard limit em `budget_usd`; early stopping se custo acumulado > 80% do budget |
| **Reliability** | **Modifiability** | Determinismo estrito limita uso de bibliotecas não-determinísticas | Priorizar reliability; motores devem ser deterministicamente reprodutíveis |
| **Portability** | **Performance** | Otimizações específicas de plataforma (GPU) reduzem portabilidade | Manter portabilidade (CPU-only no Colab); otimizações GPU são opcionais |
| **Robustness** | **Performance** | Validação extensiva de entrada adiciona latência | Aceitar overhead de validação Pydantic (tipicamente < 1ms) |

---

## 5. Matriz de Rastreabilidade

| Atributo | Gap Resolvido | Contrato Relacionado | Caso de Uso Afetado |
|---|---|---|---|
| `QA-PERF-01` | G-04 | Contrato 3 (`SharedDecisionObject`) | UC-01 |
| `QA-EFF-01` | G-05 | Contrato 1B (`ExperimentConfig.budget_usd`) | UC-07, UC-08, UC-09 |
| `QA-REL-01` | G-10 | Contrato 1B (`ExperimentConfig.seed`) | Todos |
| `QA-VER-01` | — | Contrato 3 (`SharedDecisionObject`) | UC-01 a UC-09 |
| `QA-INT-01` | — | Contrato 5 (`ImpactEdge`, `AuditMetrics`) | UC-08, UC-09 |
| `QA-MOD-01` | — | Interface `DecisionEngine` | UC-01 a UC-07 |
| `QA-PORT-01` | — | — (arquitetural) | Todos |
| `QA-INTER-01` | G-01, G-02, G-03 | Contrato v2 (todos) | Todos |
| `QA-ROB-01` | G-12 | Contrato v2 (validação) | Todos |
| `QA-SCAL-01` | — | Contrato 1B (`n_rounds`) | UC-06, UC-07 |

---

## 6. Critérios de Verificação (Testes)

Cada atributo deve ser verificado por pelo menos um teste automatizado no Estágio 2:

| Atributo | Tipo de Teste | Ferramenta Sugerida |
|---|---|---|
| `QA-PERF-01` | Benchmark | `pytest-benchmark` |
| `QA-EFF-01` | Integração | Mock de API com contagem de tokens |
| `QA-REL-01` | Regressão | `pytest` com comparação de snapshots |
| `QA-VER-01` | Unitário | `pytest` + validação Pydantic |
| `QA-INT-01` | Propriedade | `hypothesis` (property-based testing) |
| `QA-MOD-01` | Arquitetural | Revisão de código + contagem de LOC |
| `QA-PORT-01` | Manual | Checklist de migração |
| `QA-INTER-01` | Contract testing | `pydantic` + JSON Schema validation |
| `QA-ROB-01` | Error injection | `pytest` com fixtures de erro |
| `QA-SCAL-01` | Stress test | `pytest` com parametrização de `n_rounds` |

---

## 7. Aprovação

Este documento quantifica **10 atributos de qualidade** do framework FAIRGAME, resolvendo os gaps **G-04, G-05 e G-10** identificados no Estágio 1. Cada atributo é especificado em Planguage, com metas mensuráveis e critérios de verificação automatizáveis.
