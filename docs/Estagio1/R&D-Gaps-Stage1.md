# Documento de Gaps do Estágio 1

**Base referencial:** *Software Requirements* (Wiegers & Beatty, 3ª ed.) — escolhida porque a atividade central agora é **análise e documentação de gaps de requisitos**, que é o núcleo do capítulo 3 (*Requirements Development*) e do capítulo 10 (*Nonfunctional Requirements*) do SWReq.

---

## 1. Metodologia de Identificação

Os gaps foram identificados por **inspeção comparativa** entre três artefatos:

| Artefato | Papel |
|---|---|
| `R&D-DataContract.md` | Especificação teórica dos contratos |
| `massa-ficticia-compras-edt.json` | Materialização prática dos dados |
| Execução real das Células 1-5 no Colab | Comportamento observado |

A classificação segue a taxonomia do SWReq (cap. 3): **funcional, não-funcional, interface, dado, processo**. A priorização usa MoSCoW (Must / Should / Could / Won't).

---

## 2. Matriz de Gaps Identificados

| ID | Categoria | Descrição | Severidade | Prioridade | Impacto no Estágio 2 |
|---|---|---|---|---|---|
| **G-01** | Dado | Divergência de nomenclatura: contrato diz `applies_to_steps`, JSON usa `governed_steps`. Contrato diz `temporal_knowledge_graph`, JSON usa `temporal_knowledge_graph_seed`. | Alta | **Must** | Risco de quebra em UCs que consomem o grafo (UC-02 a UC-09). |
| **G-02** | Dado | Espaços *trailing* nas chaves do JSON (ex: `"policy_id "`). Exigiu função `clean_dict_keys` ad hoc. | Média | **Should** | Indica ausência de contrato de serialização. Pode contaminar UCs com LLM. |
| **G-03** | Dado | Campos presentes no JSON mas ausentes no contrato original: `edge_id` (opcional), `kpis`, `evidences`, `experiment_id`, `n_rounds`, `prompt_language`, `budget_usd`. | Alta | **Must** | Contrato 1 e 2 estão sub-especificados em relação à massa real. |
| **G-04** | Não-funcional | Latência sub-milissegundo foi medida (~0.3 ms) mas **não há meta formal** no contrato. | Média | **Should** | Impossibilita *regression testing* de performance no Estágio 2. |
| **G-05** | Não-funcional | `budget_usd` existe como dado, mas **não há requisito de budget por experimento** como atributo de qualidade. | Alta | **Must** | UC-07 depende disso para *early stopping*. |
| **G-06** | Funcional | Critérios de aceitação do UC-01 **não foram formalizados** antes da implementação. A lógica fuzzy foi definida *ad hoc* durante o código. | Alta | **Must** | Impossibilita validação científica (TOST, ablação) no Estágio 2. |
| **G-07** | Funcional | Ausência de **ground truth** para os 10 passos. Não há "respostas esperadas" contra as quais aferir o `RuleFuzzyEngine`. | Alta | **Must** | Sem ground truth, não há como calcular precisão, recall ou KL-divergência. |
| **G-08** | Processo | Decisão *ad hoc*: passos sem política aplicável recebem `APPROVE` tácito. Não está documentado se isso é regra de negócio ou fallback. | Média | **Should** | Pode mascarar gargalos de governança no UC-08 (ImpactEdge). |
| **G-09** | Interface | Interface com LLMs (UC-07) **não especificada**: provedor, formato de prompt, rate limiting, fallback, controle de budget em tempo real. | Alta | **Must** | UC-07 não pode ser implementado sem essa especificação. |
| **G-10** | Processo | Reprodutibilidade **não verificada**: `seed=42` foi declarado, mas não há teste de que duas execuções produzem outputs idênticos. | Média | **Should** | Viola princípio de "auditável" declarado no escopo. |
| **G-11** | Processo | Ausência de **matriz de rastreabilidade** entre requisitos → casos de uso → contratos → código. | Baixa | **Could** | Dificulta *change impact analysis* (SWReq cap. 21). |
| **G-12** | Funcional | Tratamento de erros não especificado: comportamento em JSON malformado, step sem política, grafo desconexo. | Média | **Should** | Robustez do framework em produção. |

---

## 3. Análise de Causa Raiz

Agrupando os 12 gaps por causa raiz:

| Causa Raiz | Gaps Afetados | Frequência |
|---|---|---|
| **Contrato de dados desalinhado da implementação** | G-01, G-02, G-03 | 3/12 (25%) |
| **Requisitos não-funcionais não quantificados** | G-04, G-05 | 2/12 (17%) |
| **Critérios de aceitação e ground truth ausentes** | G-06, G-07 | 2/12 (17%) |
| **Decisões de design não documentadas** | G-08, G-12 | 2/12 (17%) |
| **Interfaces externas não especificadas** | G-09 | 1/12 (8%) |
| **Processos de validação e rastreabilidade ausentes** | G-10, G-11 | 2/12 (17%) |

**Insight crítico:** 50% dos gaps (G-01, G-03, G-06, G-07, G-09) são do tipo **Must** e estão concentrados em **contrato de dados** e **critérios de validação**. Isso confirma a hipótese inicial de que a especificação estava em ~60% de maturidade.

---

## 4. Plano de Ação para o Estágio 2

### 4.1. Pré-requisitos Obrigatórios (Must) — Antes de qualquer código do Estágio 2

| Ação | Artefato a Produzir | Responsável |
|---|---|---|
| Sincronizar `R&D-DataContract.md` com o JSON real | `R&D-DataContract-v2.md` | Usuário + Assistente |
| Definir contrato de serialização (encoding, normalização, schema versioning) | Seção nova no contrato v2 | Usuário + Assistente |
| Formalizar critérios de aceitação do UC-01 com ground truth | `R&D-UC01-AcceptanceCriteria.md` | Usuário + Assistente |
| Especificar interface com LLMs (provedor, prompt, fallback, budget) | `R&D-LLM-Interface-Spec.md` | Usuário |
| Quantificar requisitos não-funcionais (latência, budget, cobertura de testes) | `R&D-QualityAttributes.md` | Usuário + Assistente |

### 4.2. Ações Recomendadas (Should) — Durante o Estágio 2

| Ação | Artefato |
|---|---|
| Documentar decisão de "APPROVE tácito" como regra de negócio explícita | Seção de regras de negócio no contrato v2 |
| Implementar teste de reprodutibilidade (seed → output idêntico) | `test_reproducibility.py` |
| Especificar tratamento de erros para JSON malformado e grafo desconexo | Seção de *error handling* no contrato v2 |

### 4.3. Ações Opcionais (Could) — Pós-Estágio 2

| Ação | Artefato |
|---|---|
| Construir matriz de rastreabilidade requisitos → UCs → contratos → código | `R&D-TraceabilityMatrix.md` |

---

## 5. Gate de Transição Revisado

O gate original (seção 4 do `R&D-HybridPrototyping-Decision.md`) permanece, mas agora com **critérios de qualidade ampliados**:

| # | Critério Original | Critério Ampliado (pós-gaps) |
|---|---|---|
| 1 | Massa validada sem violações | Massa validada **+ contrato v2 sincronizado** |
| 2 | UC-01 executado com SDO emitido | UC-01 executado **+ critérios de aceitação formalizados + ground truth** |
| 3 | `R&D-Gaps-Stage1.md` produzido | `R&D-Gaps-Stage1.md` produzido **+ gaps Must endereçados** |
| 4 | Aval formal do usuário | Aval formal **+ interface LLM especificada + NFRs quantificados** |

---

## 6. Rastreabilidade

| Gap | Origem (SWReq) | Destino (Artefato) |
|---|---|---|
| G-01 a G-03 | Cap. 3 (Requirements Development) | `R&D-DataContract-v2.md` |
| G-04, G-05 | Cap. 10 (Nonfunctional Requirements) | `R&D-QualityAttributes.md` |
| G-06, G-07 | Cap. 3 + Cap. 22 (Acceptance Tests) | `R&D-UC01-AcceptanceCriteria.md` |
| G-08, G-12 | Cap. 9 (Business Rules) | Seção de regras de negócio no contrato v2 |
| G-09 | Cap. 3 (External Interfaces) | `R&D-LLM-Interface-Spec.md` |
| G-10, G-11 | Cap. 21 (Change Management) | `R&D-TraceabilityMatrix.md` |

---

## 7. Aprovação

Este documento registra **12 gaps** identificados durante a execução do Estágio 1, classificados por categoria e prioridade, com plano de ação para o Estágio 2. A transição para o protótipo evolutivo está condicionada ao endereçamento dos **5 gaps Must** (G-01, G-03, G-05, G-06, G-07, G-09).