# Documento: `R&D-UC02-AcceptanceCriteria.md`

**Base referencial:** *SWReq v3* — capítulo 22 (*Testing Requirements*), que estabelece que critérios de aceitação devem ser **verificáveis, não ambíguos e rastreáveis** até os requisitos funcionais originais, e *SWEBOK v4* — capítulo 8 (*Software Testing*), seção 8.4 (*Test Techniques*), que preconiza testes estatísticos para motores estocásticos.

---

## 1. Propósito

Este documento formaliza os critérios de aceitação do **UC-02 (Projeção Probabilística de Prazos e Riscos)**, estabelecendo o *ground truth estatístico* contra o qual o `BayesianMCEngine` será aferido. Resolve os gaps **G-06** (critérios de aceitação não formalizados) e **G-07** (ausência de ground truth) para o motor estocástico, seguindo a mesma metodologia aplicada ao UC-01.

---

## 2. Template Estruturado do UC-02

Seguindo a prática recomendada pelo SWReq (cap. 3) para especificação de casos de uso:

| Campo | Descrição |
|---|---|
| **ID** | UC-02 |
| **Nome** | Projeção Probabilística de Prazos e Riscos |
| **Ator Primário** | Engenheiro de Dados / CFO |
| **Ator Secundário** | `SimulationRunner`, `BayesianMCEngine` |
| **Pré-condições** | (1) `EnterpriseInput` validado com `dist_params_lognormal` (μ, σ) em cada `ProcessStep`; (2) `ExperimentConfig.mc_iterations` definido (padrão 10.000); (3) `seed` fixado para reprodutibilidade |
| **Pós-condições (sucesso)** | Projeções consolidadas em faixas estatísticas (P10, P50, P90) para custos e durações, gravadas em formato compatível com `ImpactEdge.delta_p10_p50_p90` |
| **Fluxo Principal** | (1) Motor lê `dist_params_lognormal` de cada passo; (2) executa N iterações de Monte Carlo; (3) aplica atualização bayesiana MAP quando há dados observados; (4) calcula percentis P10, P50, P90 para durações e custos |
| **Fluxo Alternativo A** | Sem dados históricos para calibração → usa parâmetros iniciais sem atualização MAP |
| **Fluxo Alternativo B** | Atualização MAP com dados observados → ajusta (μ, σ) antes da propagação Monte Carlo |
| **Exceção** | JSON malformado ou violação de contrato → exceção Pydantic, execução abortada |

---

## 3. Ground Truth Estatístico (Verdade Fundamental)

O ground truth é derivado da **distribuição lognormal teórica** para cada passo, calculada a partir dos parâmetros (μ, σ) declarados na massa sintética.

### 3.1. Fórmula da Distribuição Lognormal

Para uma variável aleatória X ~ Lognormal(μ, σ):
- **Mediana (P50)** = e^μ
- **P10** = e^(μ - 1.282·σ)
- **P90** = e^(μ + 1.282·σ)
- **Média** = e^(μ + σ²/2)
- **Desvio-padrão** = √[(e^σ² - 1) · e^(2μ + σ²)]

### 3.2. Tabela de Ground Truth por Passo

| step_id | μ | σ | P10 Teórico | P50 Teórico (Mediana) | P90 Teórico |
|---|---|---|---|---|---|
| STEP-01 | 2.10 | 0.55 | 3.64 | 8.17 | 18.44 |
| STEP-02 | 1.95 | 0.50 | 3.58 | 7.03 | 14.68 |
| STEP-03 | 1.80 | 0.45 | 3.45 | 6.05 | 11.85 |
| STEP-04 | 1.65 | 0.60 | 2.54 | 5.20 | 11.94 |
| STEP-05 | 1.50 | 0.40 | 2.73 | 4.48 | 7.41 |
| STEP-06 | 0.95 | 0.50 | 1.38 | 2.59 | 4.86 |
| STEP-07 | 0.75 | 0.38 | 1.39 | 2.12 | 3.23 |
| STEP-08 | 0.65 | 0.40 | 1.22 | 1.92 | 3.02 |
| STEP-09 | 0.35 | 0.25 | 1.04 | 1.42 | 1.94 |
| STEP-10 | 0.30 | 0.20 | 1.05 | 1.35 | 1.74 |

*Nota: Valores em unidades normalizadas (ex: dias de duração ou fator de custo). A interpretação depende do contexto de negócio.*

### 3.3. Tolerância Aceitável para Monte Carlo

Dado que Monte Carlo é um método estocástico, os valores simulados devem convergir para os teóricos dentro de uma **tolerância estatística**:

- **Tolerância para P10, P50, P90:** ±5% do valor teórico
- **Justificativa:** Com 10.000 iterações, o erro padrão da estimativa de percentis é tipicamente < 2% para distribuições lognormais com σ < 1.0

---

## 4. Critérios de Aceitação Formais (Testes Verificáveis)

Cada critério é **independente, verificável e rastreável** ao UC-02, conforme SWReq cap. 22:

| ID | Critério | Método de Verificação | Resultado Esperado |
|---|---|---|---|
| **CA-01** | O motor emite 1 resultado por passo com percentis P10, P50, P90 calculados. | Contagem de resultados e presença dos campos. | `len(results) == 10` e todos têm `p10`, `p50`, `p90`. |
| **CA-02** | Percentis calculados estão dentro de ±5% do valor teórico da distribuição lognormal. | Comparação entre valores simulados e teóricos. | `abs(simulated - theoretical) / theoretical <= 0.05` para todos os percentis. |
| **CA-03** | Reprodutibilidade: mesmo `seed` → mesmos percentis (QA-REL-01). | Executar duas vezes com `seed=42` e comparar outputs. | `output_1 == output_2` (identidade bitwise). |
| **CA-04** | Latência p95 ≤ 50 ms para 10.000 iterações × 10 passos. | Medição com `time.perf_counter()` sobre 100 execuções. | `latency_p95 <= 50.0` ms. |
| **CA-05** | Invariantes estatísticos: P10 ≤ P50 ≤ P90 para todos os passos. | Verificação de ordem. | `p10 <= p50 <= p90` para todos os resultados. |
| **CA-06** | Invariantes de domínio: todos os valores ≥ 0 (distribuição lognormal). | Verificação de domínio. | `p10 >= 0` e `p50 >= 0` e `p90 >= 0` para todos os resultados. |
| **CA-07** | Atualização MAP (se dados históricos disponíveis): parâmetros (μ, σ) ajustados antes da propagação. | Verificação de que `mu_updated` e `sigma_updated` diferem dos iniciais. | Campos `mu_posterior` e `sigma_posterior` presentes e diferentes dos priors. |
| **CA-08** | Formato de saída compatível com `ImpactEdge.delta_p10_p50_p90`. | Validação de schema. | Estrutura de saída mapeável para `ImpactEdge`. |
| **CA-09** | Índice de criticidade calculado para cada atividade. | Presença do campo `criticality_index`. | Campo presente e ∈ [0, 1]. |
| **CA-10** | Probabilidade de estouro de prazo/orçamento calculada. | Presença do campo `overrun_probability`. | Campo presente e ∈ [0, 1]. |

---

## 5. Matriz de Rastreabilidade

Conforme SWReq cap. 21 (*Change Management*), toda especificação deve manter rastreabilidade explícita:

| Requisito (UC-02) | Critério de Aceitação | Contrato de Dados (v2) | Código (Módulo) |
|---|---|---|---|
| Emitir projeções P10/P50/P90 | CA-01, CA-02, CA-05, CA-06 | `ProcessStep.dist_params_lognormal` | `engines/bayesian_mc.py` |
| Reprodutibilidade | CA-03 | `ExperimentConfig.seed` | `engines/bayesian_mc.py` |
| Performance | CA-04 | — (NFR) | `engines/bayesian_mc.py` |
| Atualização MAP | CA-07 | `historical_series_6m` (se presente) | `engines/bayesian_mc.py` |
| Formato de saída | CA-08 | `ImpactEdge.delta_p10_p50_p90` | `contracts/v2/impact_graph.py` |
| Criticidade e risco | CA-09, CA-10 | — (derivado) | `engines/bayesian_mc.py` |

---

## 6. Métricas de Validação Científica

Para o Estágio 2 (protótipo evolutivo), o ground truth habilita o cálculo de métricas de qualidade do motor:

| Métrica | Fórmula | Aplicação |
|---|---|---|
| **RMSE** | √[Σ(simulated - theoretical)² / N] | Erro quadrático médio entre valores simulados e teóricos |
| **MAPE** | (1/N) · Σ|simulated - theoretical| / theoretical · 100 | Erro percentual absoluto médio |
| **Convergência** | Plot de percentis vs. número de iterações | Verificação de que 10.000 iterações são suficientes |
| **Redução de RMSE vs. CPM** | (RMSE_CPM - RMSE_MC) / RMSE_CPM · 100 | Meta: ≥ 70% (Khoshkonesh et al., 2026) |

---

## 7. Aprovação e Gate de Transição

Este documento, em conjunto com o `R&D-DataContract-v2.md`, completa os **pré-requisitos obrigatórios (Must)** para a implementação do UC-02:

| Gap | Status |
|---|---|
| G-06 (critérios de aceitação) | ✅ Resolvido neste documento (seção 4) |
| G-07 (ground truth) | ✅ Resolvido neste documento (seção 3) |
