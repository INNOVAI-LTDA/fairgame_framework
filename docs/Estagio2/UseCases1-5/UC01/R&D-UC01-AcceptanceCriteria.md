# 📄 Artefato: `R&D-UC01-AcceptanceCriteria.md`

**Base referencial:** *Software Requirements (SWReq v3)* — especificamente o **Capítulo 22** (*Testing Requirements*) e o **Capítulo 3** (*Requirements Development*), que definem que critérios de aceitação devem ser **verificáveis, não ambíguos e rastreáveis** até os requisitos funcionais originais.

---

## 1. Propósito

Este documento formaliza os critérios de aceitação do **UC-01 (Auditoria Determinística + Fuzzy)**, estabelecendo o *ground truth* contra o qual o `RuleFuzzyEngine` será aferido. Resolve os gaps **G-06** (critérios de aceitação não formalizados) e **G-07** (ausência de ground truth) identificados no `R&D-Gaps-Stage1.md`.

---

## 2. Template Estruturado do UC-01

Seguindo a prática recomendada pelo SWReq (cap. 3) para especificação de casos de uso:

| Campo | Descrição |
|---|---|
| **ID** | UC-01 |
| **Nome** | Auditoria Determinística de Alçadas com Lógica Fuzzy |
| **Ator Primário** | Engenheiro de Processos / Auditor de Compliance |
| **Ator Secundário** | `RuleFuzzyEngine`, `TemporalKnowledgeGraph` |
| **Pré-condições** | (1) `FWInputContract` validado via Pydantic (Contrato v2); (2) `steps` e `policies` populados; (3) `seed` definido no `ExperimentConfig`. |
| **Pós-condições (sucesso)** | Lista de `SharedDecisionObject` emitida para cada `step_id`, com `selected_action` ∈ {APPROVE, ESCALATE, BLOCK}, latência < 1 ms, e rastreabilidade completa ao `policy_id` aplicável. |
| **Fluxo Principal** | (1) Motor itera sobre cada `step`; (2) identifica `policies` aplicáveis via `governed_steps`; (3) calcula `μ` (grau de pertinência à violação); (4) compara `μ` com `θ` (`fuzzy_threshold`); (5) emite `SharedDecisionObject` com ação, confiança, stance, sentiment e rationale. |
| **Fluxo Alternativo A** | Passo sem política aplicável → `APPROVE` tácito com `confidence=1.0` e rationale explícito. |
| **Fluxo Alternativo B** | Política com `approval_limit=0` → `μ=1.0` se `monthly_cost > 0` (regra estrita de 3-Way Match). |
| **Exceção** | JSON malformado ou violação de contrato → exceção Pydantic, execução abortada. |

---

## 3. Ground Truth (Verdade Fundamental)

O ground truth é derivado da **aplicação determinística** da função de pertinência fuzzy definida no `RuleFuzzyEngine`:

$$\mu = \min\left(1.0,\; \max\left(0.0,\; \frac{\text{cost} - \text{limit}}{\text{limit}}\right) \times 2.0\right)$$

Com a regra de decisão:
- `μ = 0.0` → **APPROVE** (conformidade total)
- `0 < μ < θ` → **ESCALATE** (violação parcial, zona de tolerância)
- `μ ≥ θ` → **BLOCK** (violação crítica)

### 3.1. Tabela de Ground Truth por Passo

| step_id | monthly_cost | policy_id | limit | θ | μ (calculado) | Ação Esperada | Confidence Esperada | Stance Esperado |
|---|---|---|---|---|---|---|---|---|
| STEP-01 | 4.200 | *(nenhuma)* | — | — | — | **APPROVE** | 1.000 | cooperative |
| STEP-02 | 8.400 | POL-ALCADA-N1 | 15.000 | 0.65 | 0.000 | **APPROVE** | 1.000 | cooperative |
| STEP-03 | 15.200 | POL-COMPLIANCE-3COT | 25.000 | 0.75 | 0.000 | **APPROVE** | 1.000 | cooperative |
| STEP-04 | 7.600 | POL-COMPLIANCE-3COT | 25.000 | 0.75 | 0.000 | **APPROVE** | 1.000 | cooperative |
| STEP-05 | 11.200 | POL-ALCADA-N2 | 100.000 | 0.80 | 0.000 | **APPROVE** | 1.000 | cooperative |
| STEP-06 | 6.800 | POL-ALCADA-N2 | 100.000 | 0.80 | 0.000 | **APPROVE** | 1.000 | cooperative |
| STEP-07 | 9.100 | POL-ALCADA-N1 | 15.000 | 0.65 | 0.000 | **APPROVE** | 1.000 | cooperative |
| STEP-08 | 9.100 | POL-3WAY-MATCH | 0 | 0.90 | 1.000 | **BLOCK** | 1.000 | competitive |
| STEP-09 | 7.000 | POL-3WAY-MATCH | 0 | 0.90 | 1.000 | **BLOCK** | 1.000 | competitive |
| STEP-10 | 3.500 | POL-3WAY-MATCH | 0 | 0.90 | 1.000 | **BLOCK** | 1.000 | competitive |

**Distribuição esperada no output:** 7 APPROVE, 0 ESCALATE, 3 BLOCK (total: 11 SDOs, pois STEP-01 gera 1 SDO tácito).

---

## 4. Critérios de Aceitação Formais (Testes Verificáveis)

Cada critério é **independente, verificável e rastreável** ao UC-01, conforme SWReq cap. 22:

| ID | Critério | Método de Verificação | Resultado Esperado |
|---|---|---|---|
| **CA-01** | O motor emite exatamente 10 `SharedDecisionObject` para a massa de 10 passos. | Contagem de elementos na lista de saída. | `len(decisions) == 10` |
| **CA-02** | Cada SDO contém os campos obrigatórios: `step_id`, `selected_action`, `confidence`, `stance`, `sentiment`, `public_statement`, `private_rationale`. | Validação Pydantic contra o `SharedDecisionObject` schema. | Zero erros de validação. |
| **CA-03** | A distribuição de ações é **consistente com o ground truth fuzzy calculado deterministicamente** a partir dos dados reais (7 APPROVE, 0 ESCALATE, 3 BLOCK). | Cálculo de μ para cada (step, policy) e comparação com θ. | `Counter(actions) == {APPROVE: 7, BLOCK: 3}` |
| **CA-04** | STEP-08, STEP-09, STEP-10 são classificados como BLOCK com `confidence=1.0` e `stance=competitive`. | Inspeção dos SDOs correspondentes. | `action == BLOCK` e `confidence == 1.0` e `stance == competitive` para os três passos. |
| **CA-05** | *(Removido — não há passos com ESCALATE na massa real)* | — | — |
| **CA-06** | STEP-01 (sem política) recebe APPROVE tácito com rationale explícito. | Inspeção do SDO de STEP-01. | `action == APPROVE`, `policy_id is None`, e `"Nenhuma regra"` em `private_rationale`. |
| **CA-07** | Latência de execução é < 1 ms para a massa completa. | Medição com `time.perf_counter()`. | `latency_ms < 1.0` |
| **CA-08** | Reprodutibilidade: duas execuções com `seed=42` produzem outputs idênticos. | Comparação byte-a-byte dos SDOs serializados. | `output_1 == output_2` |
| **CA-09** | Nenhum `sentiment` viola o domínio [-1.0, 1.0]. | Validação Pydantic. | Zero erros de domínio. |
| **CA-10** | Nenhum `confidence` viola o domínio [0.0, 1.0]. | Validação Pydantic. | Zero erros de domínio. |

---

## 5. Matriz de Rastreabilidade

Conforme SWReq cap. 21 (*Change Management*), toda especificação deve manter rastreabilidade explícita:

| Requisito (UC-01) | Critério de Aceitação | Contrato de Dados (v2) | Código (Célula) |
|---|---|---|---|
| Emitir SDO para cada passo | CA-01, CA-02 | `SharedDecisionObject` (Contrato 3) | Célula 4 |
| Calcular μ determinístico | CA-03, CA-04, CA-05 | `Policy.fuzzy_threshold`, `ProcessStep.monthly_cost` | Célula 4 (lógica fuzzy) |
| Tratar passos sem política | CA-06 | `Policy.governed_steps` | Célula 4 (fluxo alternativo A) |
| Latência sub-milissegundo | CA-07 | — (NFR) | Célula 5 (`time.perf_counter`) |
| Reprodutibilidade | CA-08 | `ExperimentConfig.seed` | Célula 5 |
| Invariantes de domínio | CA-09, CA-10 | `SharedDecisionObject.confidence`, `sentiment` | Célula 4 (Pydantic validators) |

---

## 6. Métricas de Validação Científica

Para o Estágio 2 (protótipo evolutivo), o ground truth habilita o cálculo de métricas de qualidade do motor:

| Métrica | Fórmula | Aplicação |
|---|---|---|
| **Acurácia** | `(VP + VN) / Total` | % de decisões corretas vs. ground truth |
| **Precisão (BLOCK)** | `VP / (VP + FP)` | % de BLOCKs emitidos que são realmente violações |
| **Recall (BLOCK)** | `VP / (VP + FN)` | % de violações reais que foram detectadas como BLOCK |
| **KL-Divergência** | `Σ P(x) log(P(x)/Q(x))` | Divergência entre distribuição de μ esperada vs. observada (para ablação de narrativa no UC-08) |
| **TOST** | Teste de equivalência de dois um-lados | Validação estatística de que o motor fuzzy é equivalente a um auditor humano especialista (δ = 0.10) |

---

## 7. Aprovação e Gate de Transição

Este documento, em conjunto com o `R&D-DataContract-v2.md`, completa os **pré-requisitos obrigatórios (Must)** identificados no plano de ação do `R&D-Gaps-Stage1.md`:

| Gap | Status |
|---|---|
| G-01, G-02, G-03 (contrato de dados) | ✅ Resolvido em `R&D-DataContract-v2.md` |
| G-06 (critérios de aceitação) | ✅ Resolvido neste documento (seção 4) |
| G-07 (ground truth) | ✅ Resolvido neste documento (seção 3) |

**Gaps Must restantes** (a serem endereçados antes do Estágio 2):
- G-05 (budget por experimento como NFR quantificado) → `R&D-QualityAttributes.md`
- G-09 (interface com LLMs) → `R&D-LLM-Interface-Spec.md`
