# 📄 Artefato: `R&D-Stage2-Transition.md` (Etapa E2.1)

**Base referencial:** *SWEBOK v4* — capítulo 2 (*Software Design*), capítulo 5 (*Software Construction*), capítulo 8 (*Software Testing*) e capítulo 9 (*Software Quality*).

---

## 1. Formalização do Gate de Transição

O gate definido no `R&D-HybridPrototyping-Decision.md` (seção 4) foi cumprido integralmente:

| # | Critério | Evidência | Status |
|---|---|---|---|
| 1 | Massa validada sem violações | Células 1-3 do notebook do Estágio 1 | ✅ |
| 2 | UC-01 executado com SDO emitido | Células 4-5 do notebook do Estágio 1 | ✅ |
| 3 | `R&D-Gaps-Stage1.md` produzido + gaps Must endereçados | 4 documentos produzidos | ✅ |
| 4 | Aval formal do usuário | Confirmação explícita | ✅ |

**Veredito:** Gate aprovado. Transição para o Estágio 2 autorizada.

---

## 2. Escopo do Estágio 2

O Estágio 2 consiste na **construção de um package Python production-ready** para o framework FAIRGAME, migrando o código *throw-away* do Estágio 1 para uma estrutura testável, versionada e auditável. O escopo é estritamente limitado às 6 etapas abaixo, sem expansões.

| Etapa | Entregável | SWEBOK Ref. |
|---|---|---|
| **E2.1** | `R&D-Stage2-Transition.md` (este documento) | Cap. 2 |
| **E2.2** | Estrutura do package Python (`pyproject.toml`, layout, `__init__.py`) | Cap. 2 + Cap. 5 |
| **E2.3** | Migração dos 5 contratos para o package (módulos Pydantic versionados) | Cap. 5 + Cap. 8 |
| **E2.4** | Implementação do `RuleFuzzyEngine` como módulo testável | Cap. 5 + Cap. 4 |
| **E2.5** | Suite de testes unitários baseada nos 10 critérios de aceitação do UC-01 | Cap. 8 |
| **E2.6** | Verificação dos atributos de qualidade (`QA-PERF-01`, `QA-REL-01`, `QA-VER-01`) | Cap. 9 |

---

## 3. Princípios de Construção

O Estágio 2 obedece aos seguintes princípios, derivados do SWEBOK v4 cap. 5 e cap. 9:

1. **Package-first, notebook-second.** Todo código production-ready vive no package Python. Notebooks Colab são usados apenas para experimentação e demonstração, importando o package.
2. **Testes antes da implementação complexa.** Os 10 critérios de aceitação do UC-01 (`R&D-UC01-AcceptanceCriteria.md`) são escritos como testes antes da implementação final do motor.
3. **Contratos como invariantes de código.** Os schemas Pydantic são a única fonte da verdade estrutural; validação é obrigatória na entrada e na saída de cada módulo.
4. **Reprodutibilidade como atributo de qualidade.** Todo teste usa `seed` fixo; outputs são comparados por snapshot.
5. **Separação de responsabilidades por camada.** Cada contrato (1 a 5) vive em seu próprio módulo; motores são plugáveis via interface comum.

---

## 4. Estrutura de Diretórios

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
│       │   │   ├── enterprise_input.py
│       │   │   ├── experiment_config.py
│       │   │   ├── temporal_graph.py
│       │   │   ├── shared_decision.py
│       │   │   ├── game_specs.py
│       │   │   ├── round_ledger.py
│       │   │   └── impact_graph.py
│       │   └── validators.py
│       ├── engines/
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── rule_fuzzy.py
│       │   ├── bayesian_mc.py
│       │   ├── game_theory.py
│       │   └── llm_agent.py
│       ├── simulation/
│       │   ├── __init__.py
│       │   ├── runner.py
│       │   ├── fork.py
│       │   └── dt_emul.py
│       └── audit/
│           ├── __init__.py
│           ├── metrics.py
│           └── ablation.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_contracts.py
│   ├── test_rule_fuzzy.py
│   ├── test_reproducibility.py
│   └── test_performance.py
└── notebooks/
    ├── 01_stage1_throwaway.ipynb
    └── 02_stage2_evolutionary.ipynb
```

---

## 5. Matriz de Rastreabilidade (Estágio 1 → Estágio 2)

| Artefato do Estágio 1 | Entrega do Estágio 2 | Etapa |
|---|---|---|
| `R&D-DataContract-v2.md` | Módulos em `src/fairgame/contracts/v2/` | E2.3 |
| `R&D-UC01-AcceptanceCriteria.md` | `tests/test_rule_fuzzy.py` (10 critérios) | E2.5 |
| `R&D-QualityAttributes.md` (`QA-PERF-01`, `QA-REL-01`, `QA-VER-01`) | `tests/test_performance.py`, `tests/test_reproducibility.py` | E2.6 |
| `R&D-LLM-Interface-Spec.md` | Stub em `src/fairgame/engines/llm_agent.py` | E2.4 (interface apenas) |
| `R&D-Gaps-Stage1.md` (G-01 a G-12) | Todos os gaps Must endereçados nos módulos e testes | E2.2 a E2.6 |
| Notebook do Estágio 1 (Células 1-5) | `notebooks/01_stage1_throwaway.ipynb` (arquivado) | — |

---

## 6. Critérios de Conclusão por Etapa

| Etapa | Critério de Conclusão |
|---|---|
| **E2.1** | Este documento revisado e aprovado |
| **E2.2** | Package instalável via `pip install -e .` sem erros |
| **E2.3** | Todos os 5 contratos importáveis e validáveis contra a massa sintética |
| **E2.4** | Módulo `RuleFuzzyEngine` com assinatura estável e docstrings |
| **E2.5** | Cobertura ≥ 80% no `RuleFuzzyEngine`; todos os CA-01 a CA-10 passando |
| **E2.6** | Benchmarks (`QA-PERF-01`) e testes de reprodutibilidade (`QA-REL-01`) passando |

---

## 7. Aprovação

Este documento formaliza a transição do Estágio 1 (throw-away) para o Estágio 2 (evolutivo), definindo escopo, princípios, estrutura e critérios de conclusão estritos para as 6 etapas planejadas.
