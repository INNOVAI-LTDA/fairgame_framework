# Estágio 0 — Documento de Decisão Metodológica

**Arquivo proposto:** `R&D-HybridPrototyping-Decision.md`

**Base referencial:** BABOK v3, seção 10.36 *Prototyping* (p. 323)

---

## 1. Contexto da Decisão

O framework experimental de Enterprise Digital Twins (EDT) + Teoria dos Jogos encontra-se em fase de concepção com os seguintes artefatos consolidados:

| Artefato | Estado |
|---|---|
| Contrato de dados (5 contratos tipados) | ✅ Consolidado |
| Catálogo de casos de uso (UC-01 a UC-09) | ⚠️ Sub-especificado |
| Massa de dados sintética (piloto Compras) | ✅ Consolidada |
| Requisitos não-funcionais quantificados | ❌ Ausentes |
| Protocolo de validação científica | ❌ Ausente |

Dada a maturidade assimétrica dos artefatos, a implementação direta em código production-ready apresentaria risco elevado de retrabalho. A decisão registrada neste documento é adotar uma **estratégia híbrida de prototipagem em dois estágios**, conforme fundamentado abaixo.

---

## 2. Fundamentação Teórica (BABOK v3)

O BABOK Guide v3 distingue formalmente duas modalidades de prototipagem na seção 10.36:

| Modalidade | Objetivo | Características | Risco Principal |
|---|---|---|---|
| **Throw-away (descartável)** | Esclarecer requisitos ambíguos, validar entendimento, uncover gaps | Código simples, não production-ready, descartado após validação | Pressão para "apenas finalizar" e entregar como produto |
| **Evolutionary (evolutivo)** | Construir solução funcional que evolui incrementalmente | Production tools desde o início, arquitetura robusta, código maintainable | Over-engineering quando requisitos ainda são incertos |

A escolha entre as duas modalidades deve considerar: (i) estabilidade dos requisitos, (ii) maturidade dos contratos de dados, (iii) existência de massa de dados para validação, e (iv) criticidade dos atributos de qualidade não-funcionais.

---

## 3. Decisão: Abordagem Híbrida em Dois Estágios

### 3.1. Estágio 1 — Protótipo Throw-away

**Objetivo:** Validar contratos de dados e identificar gaps antes de investir em arquitetura complexa.

**Escopo:**
- Implementação isolada dos Contratos 1 (`EnterpriseInput` + `ExperimentConfig`) e 2 (`TemporalKnowledgeGraph`)
- Validação da massa de dados sintética (`massa-ficticia-compras-edt.json`) contra os esquemas Pydantic
- Execução do UC-01 (auditoria determinística de alçadas + lógica fuzzy) como prova de conceito
- Ambiente: Google Colab, sem testes unitários formais, sem CI/CD

**Critérios de sucesso:**
1. Todos os blocos do JSON carregam sem violação de invariantes contratuais
2. O `RuleFuzzyEngine` emite `SharedDecisionObject` com latência sub-milissegundo
3. Gaps de requisitos identificados são documentados em `R&D-Gaps-Stage1.md`

**Entregável:** Notebook Colab funcional + documento de gaps. Código é **descartado** após a validação.

**Duração estimada:** 1–2 sessões de trabalho.

### 3.2. Estágio 2 — Protótipo Evolutivo

**Objetivo:** Construir base production-ready para experimentos científicos, incorporando o aprendizado do Estágio 1.

**Pré-condição obrigatória:** Validação formal do Estágio 1 pelo usuário + documento de gaps endereçado.

**Escopo:**
- Refinamento dos casos de uso UC-01 a UC-09 em template estruturado (ator, pré/pós-condições, fluxos, critérios de aceitação)
- Definição de requisitos não-funcionais quantificados (performance, precisão, reprodutibilidade, custo)
- Implementação da arquitetura em camadas com testes unitários
- Adição incremental dos Contratos 3, 4 e 5
- Protocolo de validação científica (datasets, métricas, ground truth)

**Critérios de sucesso:**
1. Cobertura de testes unitários ≥ 80% nos motores UC-01 a UC-04
2. Reprodutibilidade garantida (mesmo `seed` → mesmo output)
3. Protocolo de validação científica documentado e executável

**Entregável:** Package Python instalável + suite de testes + documentação de requisitos refinada.

---

## 4. Gate de Transição entre Estágios

A passagem do Estágio 1 para o Estágio 2 está condicionada ao cumprimento cumulativo dos seguintes critérios:

| # | Critério | Evidência |
|---|---|---|
| 1 | Massa de dados sintética validada sem violações contratuais | Output do notebook do Estágio 1 |
| 2 | UC-01 executado end-to-end com `SharedDecisionObject` emitido | Print/plot do notebook |
| 3 | Documento `R&D-Gaps-Stage1.md` produzido e revisado | Artefato markdown |
| 4 | Aval formal do usuário para prosseguir | Confirmação explícita |

Se qualquer critério falhar, o Estágio 1 é estendido até a resolução. O Estágio 2 **não começa** sem o gate aprovado.

---

## 5. Rastreabilidade

| Decisão | Artefato de Origem | Artefato de Destino |
|---|---|---|
| Adoção de abordagem híbrida | `R&D-FW-Proposal.md`, `R&D-FW-Scope.md`, `R&D-DataContract.md` | Este documento (`R&D-HybridPrototyping-Decision.md`) |
| Escopo do Estágio 1 | `R&R-FictMassData-Spec.md`, `R&D-UseCase.md` (UC-01) | Notebook Colab do Estágio 1 |
| Gate de transição | BABOK v3 §10.36 (Prototyping) | `R&D-Gaps-Stage1.md` (a ser produzido) |

---

## 6. Riscos e Mitigações

| Risco | Severidade | Mitigação |
|---|---|---|
| Pressão para pular o Estágio 1 e ir direto ao evolutivo | Alta | Gate formal com critérios explícitos (seção 4) |
| Gaps identificados no Estágio 1 não serem endereçados antes do Estágio 2 | Média | Documento `R&D-Gaps-Stage1.md` é pré-condição obrigatória |
| Código do Estágio 1 ser reutilizado indevidamente no Estágio 2 | Baixa | Marcação explícita no notebook como "throw-away — não reutilizar" |
| Escopo do Estágio 1 expandir além do planejado (scope creep) | Média | Escopo restrito a Contratos 1+2 e UC-01 apenas |

---

## 7. Aprovação

Este documento registra a decisão metodológica de adotar prototipagem híbrida em dois estágios para o framework experimental EDT + Teoria dos Jogos. A implementação começa pelo **Estágio 1 (throw-away)**, com gate obrigatório antes da transição para o **Estágio 2 (evolutivo)**.

