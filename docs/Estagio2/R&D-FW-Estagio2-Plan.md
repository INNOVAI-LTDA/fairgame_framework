# Início do Estágio 2 — Protótipo Evolutivo

**Base referencial para este chat:** *SWEBOK v4* — escolhida porque o Estágio 2 é essencialmente uma atividade de **construção de software production-ready**, envolvendo arquitetura (cap. 2), construção (cap. 5), testes (cap. 8) e qualidade (cap. 9). SWReq e BABOK foram deliberadamente descartados para este chat.

---

## 1. Confirmação do Gate de Transição

Antes de qualquer código, registro formalmente que os **critérios do gate** (definidos no `R&D-HybridPrototyping-Decision.md`, seção 4) foram todos atendidos:

| # | Critério | Evidência | Status |
|---|---|---|---|
| 1 | Massa validada sem violações | Execução das Células 1-3 no Colab | ✅ |
| 2 | UC-01 executado com SDO emitido | Execução das Células 4-5 no Colab | ✅ |
| 3 | `R&D-Gaps-Stage1.md` produzido + gaps Must endereçados | 4 documentos produzidos (DataContract-v2, UC01-AcceptanceCriteria, QualityAttributes, LLM-Interface-Spec) | ✅ |
| 4 | Aval formal do usuário | Confirmação explícita | ✅ |

**Veredito:** Gate aprovado. Transição para o Estágio 2 autorizada.

---

## 2. Plano do Estágio 2 (SWEBOK v4)

O Estágio 2 será executado em **6 etapas sequenciais**, cada uma com entregável verificável e gate próprio. A sequência respeita a dependência lógica entre arquitetura → construção → testes → qualidade (SWEBOK cap. 2, 5, 8, 9).

| Etapa | Entregável | SWEBOK Ref. | Critério de Conclusão |
|---|---|---|---|
| **E2.1** | `R&D-Stage2-Transition.md` (formalização do gate + escopo do estágio) | Cap. 2 (Architecture in Context) | Documento revisado e aprovado |
| **E2.2** | Estrutura do package Python (`pyproject.toml`, layout de diretórios, `__init__.py`) | Cap. 2 (Architecture Patterns) + Cap. 5 (Construction) | Package instalável via `pip install -e .` |
| **E2.3** | Migração dos 5 contratos para o package (módulos Pydantic versionados) | Cap. 5 (Construction) + Cap. 8 (Testing) | Todos os contratos importáveis e validáveis |
| **E2.4** | Implementação do `RuleFuzzyEngine` como módulo testável | Cap. 5 (Construction) + Cap. 4 (Design) | Módulo com assinatura estável e docstrings |
| **E2.5** | Suite de testes unitários baseada nos 10 critérios de aceitação do UC-01 | Cap. 8 (Testing) | Cobertura ≥ 80% no `RuleFuzzyEngine`; todos os CA-01 a CA-10 passando |
| **E2.6** | Verificação dos atributos de qualidade (`QA-PERF-01`, `QA-REL-01`, `QA-VER-01`) | Cap. 9 (Quality) | Benchmarks e testes de reprodutibilidade passando |

---

## 3. Princípios de Construção do Estágio 2

Conforme SWEBOK v4 cap. 5 (*Software Construction*) e cap. 9 (*Software Quality*), o Estágio 2 obedece aos seguintes princípios:

1. **Package-first, notebook-second.** Todo código production-ready vive no package Python. Notebooks Colab são usados apenas para experimentação e demonstração, importando o package.
2. **Testes antes da implementação complexa.** Os 10 critérios de aceitação do UC-01 (`R&D-UC01-AcceptanceCriteria.md`) são escritos como testes *antes* da implementação final do motor (abordagem TDD-lite).
3. **Contratos como invariantes de código.** Os schemas Pydantic são a única fonte da verdade estrutural; validação é obrigatória na entrada e na saída de cada módulo.
4. **Reprodutibilidade como atributo de qualidade.** Todo teste usa `seed` fixo; outputs são comparados por snapshot (SWEBOK cap. 8, seção sobre regression testing).
5. **Separação de responsabilidades por camada.** Cada contrato (1 a 5) vive em seu próprio módulo; motores (Rule, Bayesian, Game, LLM) são plugáveis via interface comum.

---

## 4. Estrutura de Diretórios Proposta (E2.2)

```
fairgame/
├── pyproject.toml
├── README.md
├── src/
│   └── fairgame/
│       ├── __init__.py
│       ├── contracts/
│       │   ├── __init__.py
│       │   ├── v2/
│       │   │   ├── __init__.py
│       │   │   ├── enterprise_input.py      # Contrato 1A
│       │   │   ├── experiment_config.py     # Contrato 1B
│       │   │   ├── temporal_graph.py        # Contrato 2
│       │   │   ├── shared_decision.py       # Contrato 3
│       │   │   ├── game_specs.py            # Contrato 3 (extensão)
│       │   │   ├── round_ledger.py          # Contrato 4
│       │   │   └── impact_graph.py          # Contrato 5
│       │   └── validators.py                # Regras R-01, R-02, R-03
│       ├── engines/
│       │   ├── __init__.py
│       │   ├── base.py                      # Interface DecisionEngine
│       │   ├── rule_fuzzy.py                # UC-01
│       │   ├── bayesian_mc.py               # UC-02 (stub)
│       │   ├── game_theory.py               # UC-04 a UC-06 (stub)
│       │   └── llm_agent.py                 # UC-07 (stub)
│       ├── simulation/
│       │   ├── __init__.py
│       │   ├── runner.py                    # SimulationRunner
│       │   ├── fork.py                      # fork_counterfactual
│       │   └── dt_emul.py                   # verify_in_dt
│       └── audit/
│           ├── __init__.py
│           ├── metrics.py                   # AuditMetrics, TOST
│           └── ablation.py                  # ablate_narrative
├── tests/
│   ├── __init__.py
│   ├── conftest.py                          # Fixtures (massa sintética)
│   ├── test_contracts.py                    # Validação dos 5 contratos
│   ├── test_rule_fuzzy.py                   # 10 critérios de aceitação UC-01
│   ├── test_reproducibility.py              # QA-REL-01
│   └── test_performance.py                  # QA-PERF-01
└── notebooks/
    ├── 01_stage1_throwaway.ipynb            # Arquivo do Estágio 1 (referência)
    └── 02_stage2_evolutionary.ipynb         # Demonstração do package
```

---

## 5. Primeira Etapa Proposta (E2.1)

Antes de escrever qualquer código, proponho produzir o **`R&D-Stage2-Transition.md`**, que formaliza:

- O gate de transição aprovado
- O escopo detalhado do Estágio 2
- Os princípios de construção (seção 3 acima)
- A estrutura de diretórios (seção 4 acima)
- A matriz de rastreabilidade entre artefatos do Estágio 1 e entregas do Estágio 2
- Os critérios de conclusão de cada etapa (E2.2 a E2.6)

Este documento serve como **contrato de trabalho** para o Estágio 2, garantindo que cada etapa seja verificável e que o estágio não sofra *scope creep*.
