# Documento: `R&D-MasterIndex.md`

**Índice Mestre Consolidado de Artefatos — Framework FAIRGAME**

**Data:** 23 de dezembro de 2026  
**Versão:** 1.0  
**Status:** ✅ Consolidado

**Base referencial:** *SWEBOK v4* — capítulo 15 (*Software Engineering Documentation*), seção 15.2 (*Documentation Media, Styles, and Structures*); *SWReq v3* — capítulo 10 (*Documenting the requirements*), seção 10.2 (*SRS Template*); *BABOK v3* — seção 7.2 (*Trace Requirements*) e seção 10.27 (*Lessons Learned*).

---

## 1. Propósito

Este documento serve como **ponto único de entrada** para todos os artefatos produzidos durante o desenvolvimento do framework FAIRGAME. Ele organiza os 30+ documentos de R&D, o código fonte, a suite de testes e os templates em uma estrutura lógica e navegável, facilitando:

- **Onboarding** de novos colaboradores
- **Referência cruzada** entre documentos relacionados
- **Auditoria** de rastreabilidade (forward e backward)
- **Reutilização** de padrões e templates em projetos futuros

---

## 2. Visão Geral do Projeto

### 2.1. Objetivo do Framework

O **FAIRGAME** (Framework for AI-Regulated Game-theoretic Modeling of Enterprises) é um framework Python para modelagem de decisões empresariais sob múltiplos paradigmas: regras determinísticas, inferência bayesiana, dinâmica de sistemas, teoria dos jogos (estática e iterativa) e active inference com streaming ML.

### 2.2. Status Atual (Estágio 2 Concluído)

| Dimensão | Meta | Alcançado | Status |
|---|---|---|---|
| Motores implementados | 6 | 6 | ✅ |
| Contratos de dados | 24 | 24 | ✅ |
| Testes unitários | 100+ | 131+ | ✅ |
| Cobertura de UCs | 66% | 66% (6/9) | ⚠️ |
| Atributos de qualidade | 50% | 50% (5/10) | ⚠️ |

### 2.3. Motores Production-Ready

| Nível | Motor | UC | Paradigma |
|---|---|---|---|
| 1 | `RuleFuzzyEngine` | UC-01 | Regras Rete + Fuzzy |
| 2 | `BayesianMCEngine` | UC-02 | Bayesiano + Monte Carlo |
| 3 | `PMSDEngine` | UC-03 | System Dynamics |
| 4 | `GameTheoryEngine` | UC-04 | Teoria dos Jogos (estática) |
| 5 | `ActiveInferenceEngine` | UC-05 | Active Inference + Streaming ML |
| 6 | `IteratedGameEngine` | UC-06 | Teoria dos Jogos (iterativa) |

---

## 3. Documentos de Governança

### 3.1. Decisões Estratégicas

| Documento | Finalidade | Data |
|---|---|---|
| `R&D-HybridPrototyping-Decision.md` | Formaliza abordagem híbrida de prototipagem (throw-away + evolutivo) conforme BABOK §10.36 | 2026-12-17 |
| `R&D-Stage2-Transition.md` | Gate de transição do Estágio 1 para o Estágio 2 | 2026-12-17 |

### 3.2. Análise de Gaps

| Documento | Finalidade | Data |
|---|---|---|
| `R&D-Gaps-Stage1.md` | 12 gaps identificados no Estágio 1, classificados por prioridade (Must/Should/Could) | 2026-12-17 |

**Status dos gaps:** Todos os 12 gaps resolvidos no Estágio 2.

### 3.3. Planejamento

| Documento | Finalidade | Data |
|---|---|---|
| `R&D-UC05-Planning.md` (v3.0) | Planejamento do UC-05 com escopo reduzido para 2 opções sequenciais (B → A) | 2026-12-23 |

---

## 4. Especificações de Requisitos

### 4.1. Contratos de Dados

| Documento | Finalidade | Data |
|---|---|---|
| `R&D-DataContract-v2.md` | Contrato de dados sincronizado com JSON real, com regras de sanitização | 2026-12-17 |

### 4.2. Critérios de Aceitação por UC

| Documento | UC | CAs | Ground Truth | Data |
|---|---|---|---|---|
| `R&D-UC01-AcceptanceCriteria.md` | UC-01 (RuleFuzzy) | 10 | Regras determinísticas | 2026-12-17 |
| `R&D-UC02-AcceptanceCriteria.md` | UC-02 (Bayesian MC) | 10 | Estatístico (distribuições) | 2026-12-17 |
| `R&D-UC03-AcceptanceCriteria.md` | UC-03 (PMSD) | 10 | Analítico (balanço de massa) | 2026-12-17 |
| `R&D-UC04-AcceptanceCriteria.md` | UC-04 (Game Theory) | 10 | Analítico (6 cenários de Cournot) | 2026-12-21 |
| `R&D-UC05B-AcceptanceCriteria.md` | UC-05 Opção B (AIF puro) | 10 | Analítico (bandit two-armed) | 2026-12-23 |
| `R&D-UC05A-AcceptanceCriteria.md` | UC-05 Opção A (AIF + Streaming ML) | 20 | Analítico (drift abrupto/gradual) | 2026-12-23 |
| `R&D-UC06-AcceptanceCriteria.md` | UC-06 (Iterated Games) | 10 | Analítico (Axelrod 1984) | 2026-12-23 |

### 4.3. Especificações de Interface

| Documento | Finalidade | Data |
|---|---|---|
| `R&D-LLM-Interface-Spec.md` | Especificação da interface com LLMs (UC-07) | 2026-12-17 |

---

## 5. Documentos de Arquitetura

### 5.1. Architecture Decisions por UC

| Documento | UC | Decisões-Chave | Data |
|---|---|---|---|
| `R&D-UC03-ArchitectureDecision.md` | UC-03 | PMSDEngine, equações diferenciais, balanço de massa | 2026-12-17 |
| `R&D-UC04-ArchitectureDecision.md` | UC-04 | GameTheoryEngine, Shapley, Nash, Cournot | 2026-12-21 |
| `R&D-UC05-ArchitectureDecision.md` | UC-05 Opção B | ActiveInferenceEngine, VFE, EFE, matrizes POMDP | 2026-12-23 |
| `R&D-UC05A-ArchitectureDecision.md` | UC-05 Opção A | StreamingMLDetector, CUSUM, KS, ensemble, EMA | 2026-12-23 |
| `R&D-UC06-ArchitectureDecision.md` | UC-06 | IteratedGameEngine, 6 estratégias clássicas, torneios | 2026-12-23 |

---

## 6. Relatórios de Implementação

### 6.1. Relatórios Individuais por UC

| Documento | UC | Conteúdo | Data |
|---|---|---|---|
| `R&D-UC05B-ImplementationReport.md` | UC-05 Opção B | Decisões, correções (fórmula do EFE), métricas, lições | 2026-12-23 |
| `R&D-UC05A-ImplementationReport.md` | UC-05 Opção A | Extensão via composição, CA-18 reformulado, métricas | 2026-12-23 |
| `R&D-UC06-ImplementationReport.md` | UC-06 | Correção de colisão de strategy_id, descobertas científicas | 2026-12-23 |

### 6.2. Relatórios Comparativos

| Documento | Finalidade | Data |
|---|---|---|
| `R&D-UC05-ComparativeReport.md` | Comparação B vs. A do UC-05 com análise de trade-offs (BABOK §10.33) | 2026-12-23 |

### 6.3. Relatórios Executivos

| Documento | Finalidade | Data |
|---|---|---|
| `R&D-ExecutiveReport-Stage2.md` (v3.0) | Consolidação final do Estágio 2 com 6 UCs implementados | 2026-12-23 |

---

## 7. Documentos de Qualidade

### 7.1. Atributos de Qualidade

| Documento | Finalidade | Data |
|---|---|---|
| `R&D-QualityAttributes.md` | 10 atributos de qualidade quantificados em Planguage (QA-PERF-01 a QA-SCAL-01) | 2026-12-17 |

### 7.2. Melhores Práticas

| Documento | Finalidade | Data |
|---|---|---|
| `R&D-Colab-BestPractices.md` | Melhores práticas para notebooks Colab (template oficial, lições aprendidas) | 2026-12-23 |

---

## 8. Rastreabilidade

### 8.1. Matriz de Rastreabilidade

| Documento | Finalidade | Versão | Data |
|---|---|---|---|
| `R&D-TraceabilityMatrix.md` | Matriz bidirecional requisito ↔ código ↔ teste | v3.0 | 2026-12-23 |

**Cobertura atual:**
- 6/9 UCs implementados (66%)
- 24/24 contratos validados (100%)
- 5/10 atributos de qualidade verificados (50%)
- 131+ testes unitários passando

---

## 9. Código Fonte

### 9.1. Estrutura do Package

```
src/fairgame/
├── __init__.py
├── contracts/
│   ├── __init__.py
│   ├── validators.py              # Regras de sanitização (R-01, R-02, R-03)
│   └── v2/
│       ├── __init__.py
│       ├── enterprise_input.py    # Contrato 1A (UC-01, UC-02, UC-03)
│       ├── experiment_config.py   # Contrato 1B (UC-01)
│       ├── temporal_graph.py      # Contrato 2 (UC-01)
│       ├── shared_decision.py     # Contrato 3 (UC-01)
│       ├── game_specs.py          # Contrato 3-ext (UC-04, UC-06)
│       ├── game_result.py         # Contrato UC-04
│       ├── active_inference.py    # Contratos UC-05 Opção B
│       ├── streaming_ml_config.py # Contrato UC-05 Opção A
│       ├── iterated_game.py       # Contratos UC-06
│       ├── round_ledger.py        # Contrato 4 (UC-02)
│       ├── impact_graph.py        # Contrato 5 (UC-08, UC-09)
│       ├── monte_carlo.py         # Contrato UC-02
│       ├── flow_simulation.py     # Contrato UC-03
│       └── historical_series.py   # Contrato UC-03
└── engines/
    ├── __init__.py
    ├── rule_fuzzy.py              # UC-01: RuleFuzzyEngine
    ├── bayesian_mc.py             # UC-02: BayesianMCEngine
    ├── pmsd.py                    # UC-03: PMSDEngine
    ├── game_theory.py             # UC-04: GameTheoryEngine
    ├── active_inference.py        # UC-05: ActiveInferenceEngine (Opção B + A)
    ├── streaming_ml.py            # UC-05: StreamingMLDetector (Opção A)
    └── iterated_game.py           # UC-06: IteratedGameEngine
```

### 9.2. Motores Implementados

| Motor | Arquivo | Linhas | Complexidade |
|---|---|---|---|
| RuleFuzzyEngine | `engines/rule_fuzzy.py` | ~250 | Baixa |
| BayesianMCEngine | `engines/bayesian_mc.py` | ~300 | Média |
| PMSDEngine | `engines/pmsd.py` | ~350 | Média |
| GameTheoryEngine | `engines/game_theory.py` | ~400 | Alta |
| ActiveInferenceEngine | `engines/active_inference.py` | ~350 | Alta |
| StreamingMLDetector | `engines/streaming_ml.py` | ~200 | Média |
| IteratedGameEngine | `engines/iterated_game.py` | ~300 | Média |

---

## 10. Suite de Testes

### 10.1. Estrutura de Testes

```
tests/
├── conftest.py                    # Fixtures compartilhadas
├── test_contracts.py              # Validação de schemas Pydantic (15+ testes)
├── test_rule_fuzzy.py             # UC-01 (9 testes)
├── test_bayesian_mc.py            # UC-02 (10 testes)
├── test_pmsd.py                   # UC-03 (10 testes)
├── test_game_theory.py            # UC-04 (14 testes)
├── test_active_inference.py       # UC-05 Opção B (17 testes)
├── test_streaming_ml.py           # UC-05 Opção A (18 testes)
├── test_iterated_game.py          # UC-06 (25 testes)
└── test_quality_attributes.py     # Atributos de qualidade (17 testes)
```

### 10.2. Cobertura por UC

| UC | Arquivo de Teste | Nº Testes | Cobertura |
|---|---|---|---|
| UC-01 | `test_rule_fuzzy.py` | 9 | > 80% |
| UC-02 | `test_bayesian_mc.py` | 10 | > 80% |
| UC-03 | `test_pmsd.py` | 10 | > 80% |
| UC-04 | `test_game_theory.py` | 14 | > 80% |
| UC-05 | `test_active_inference.py` + `test_streaming_ml.py` | 35 | > 80% |
| UC-06 | `test_iterated_game.py` | 25 | > 80% |
| Cross-cutting | `test_contracts.py` | 15+ | 100% |
| Quality | `test_quality_attributes.py` | 17 | 100% |
| **Total** | — | **131+** | **> 80%** |

---

## 11. Templates e Ferramentas

### 11.1. Templates de Validação

| Arquivo | Finalidade |
|---|---|
| `templatevalidacao_uc.py` | Template oficial de validação de UCs no Colab (3 células padrão) |

### 11.2. Notebooks de Validação

| Notebook | UC | Status |
|---|---|---|
| `notebooks/UC01_Validation.ipynb` | UC-01 | ✅ |
| `notebooks/UC02_Validation.ipynb` | UC-02 | ✅ |
| `notebooks/UC03_Validation.ipynb` | UC-03 | ✅ |
| `notebooks/UC04_Validation.ipynb` | UC-04 | ✅ |
| `notebooks/UC05B_Validation.ipynb` | UC-05 Opção B | ✅ |
| `notebooks/UC05A_Validation.ipynb` | UC-05 Opção A | ✅ |
| `notebooks/UC06_Validation.ipynb` | UC-06 | ✅ |

---

## 12. Referências Bibliográficas

### 12.1. Bases Referenciais Primárias

| Referência | Aplicação no Projeto |
|---|---|
| **SWEBOK v4** (IEEE Computer Society) | Cap. 2 (Design), 5 (Construction), 8 (Testing), 9 (Quality), 15 (Documentation) |
| **SWReq v3** (Karl Wiegers) | Cap. 3 (Requirements Development), 10 (Documenting), 21 (Change Management), 22 (Testing), 29 (Traceability) |
| **BABOK v3** (IIBA) | Seção 6.2 (Future State), 7.2 (Trace Requirements), 8.1 (Performance), 10.27 (Lessons Learned), 10.33 (Prioritization) |

### 12.2. Referências Científicas por UC

| UC | Referência | Aplicação |
|---|---|---|
| UC-02 | Brooks (1991) — Monte Carlo Methods | Simulação estocástica |
| UC-03 | Sterman (2000) — Business Dynamics | System Dynamics |
| UC-04 | Osborne & Rubinstein (1994) — Game Theory | Shapley, Nash, Cournot |
| UC-05 | Friston (2010); Mancinelli et al. (2026) | Active Inference, VFE, EFE |
| UC-05 | Basseville & Nikiforov (1993); Massey (1951) | CUSUM, KS test |
| UC-06 | Axelrod (1984); Nowak (2006) | Evolução da cooperação, torneios |

---

## 13. Histórico de Versões

| Versão | Data | Alterações | Autor |
|---|---|---|---|
| 1.0 | 2026-12-23 | Versão inicial consolidando 30+ artefatos do Estágio 2 | Desenvolvedor |

---

## 14. Aprovação

Este índice mestre consolida todos os artefatos produzidos durante o desenvolvimento do framework FAIRGAME no Estágio 2. Ele serve como:

1. **Ponto único de entrada** para navegação no projeto
2. **Ferramenta de auditoria** para rastreabilidade bidirecional
3. **Base para onboarding** de novos colaboradores
4. **Referência para reutilização** em projetos futuros

**Próximos passos recomendados:**
1. Manter este índice atualizado conforme novos UCs forem implementados
2. Adicionar links diretos entre documentos relacionados
3. Considerar automação da geração deste índice via script Python

---

Documento `R&D-MasterIndex.md` (versão 1.0) concluído com:

✅ **Estrutura consolidada:**
- 14 seções organizando todos os artefatos
- 30+ documentos catalogados
- Estrutura de código e testes documentada
- Referências bibliográficas por UC
- Histórico de versões

✅ **Facilitadores de navegação:**
- Tabelas resumidas por categoria
- Status atual do projeto
- Cobertura de testes e QAs
- Motores production-ready listados
