# Documento: `R&D-ScientificPublication-Proposal.md`

**Proposta de Publicação Científica — Framework FAIRGAME e Descobertas dos UC-05 e UC-06**

**Data:** 23 de dezembro de 2026  
**Versão:** 1.0  
**Status:** ⏳ Proposta para avaliação

**Base referencial:** *SWEBOK v4* — capítulo 15 (*Software Engineering Documentation*), seção 15.2; *SWReq v3* — capítulo 31 (*Improving Your Requirements Processes*); *BABOK v3* — seção 10.27 (*Lessons Learned*).

---

## 1. Sumário Executivo

O framework FAIRGAME, após a implementação dos 6 motores de decisão (UC-01 a UC-06), possui **contribuições científicas publicáveis** em três dimensões:

1. **Contribuição de engenharia:** Framework multi-paradigma para tomada de decisão empresarial
2. **Contribuição metodológica:** Lições sobre validação rigorosa de motores matemáticos
3. **Contribuição empírica:** Descobertas sobre dependência contextual em teoria dos jogos e active inference

Este documento propõe **4 ângulos de publicação**, analisa viabilidade de cada um e recomenda o caminho mais estratégico.

---

## 2. Contribuições Científicas Identificadas

### 2.1. Contribuições do UC-05 (Active Inference + Streaming ML)

| # | Contribuição | Tipo | Evidência |
|---|---|---|---|
| C-05.1 | Implementação prática de Active Inference para decisão empresarial | Engenharia | `ActiveInferenceEngine` com VFE/EFE validados |
| C-05.2 | Detecção de concept drift via ensemble (CUSUM + KS) para atualização de preferências | Engenharia | `StreamingMLDetector` com 3 métodos |
| C-05.3 | **Descoberta metodológica:** EFE não é métrica adequada para comparar políticas em cenários de drift — acurácia de ação é mais apropriada | Metodológica | CA-18 reformulado após diagnóstico |
| C-05.4 | **Bug encontrado na fórmula do EFE** (sinal invertido) — lição sobre validação analítica | Metodológica | Validação com bandit two-armed revelou erro |
| C-05.5 | Comparação B vs. A com análise de trade-offs fundamentada em BABOK §10.33 | Engenharia | `R&D-UC05-ComparativeReport.md` |

### 2.2. Contribuições do UC-06 (Jogos Iterativos)

| # | Contribuição | Tipo | Evidência |
|---|---|---|---|
| C-06.1 | Implementação de 6 estratégias clássicas (ALLC, ALLD, TFT, RANDOM, GRIM, PAVLOV) | Engenharia | `IteratedGameEngine` com 25 testes |
| C-06.2 | **Descoberta científica:** Ranking de torneio depende do contexto populacional (TFT vence em 63 estratégias mas não em 4) | Empírica | `test_four_strategy_tournament_specific_ranking` |
| C-06.3 | Bug de colisão de strategy_id resolvido via player_ids únicos | Engenharia | `GameHistory` com `player_ids` separados |
| C-06.4 | Validação do resultado de Axelrod (1984) em subconjuntos específicos | Empírica | Ground truth analítico vs. simulação |

### 2.3. Contribuições Transversais

| # | Contribuição | Tipo | Evidência |
|---|---|---|---|
| C-T.1 | Framework multi-paradigma com 6 motores integrados | Engenharia | 131+ testes passando |
| C-T.2 | Metodologia de implementação incremental (UC-05: B → A) | Metodológica | `R&D-UC05-Planning.md` v3.0 |
| C-T.3 | Lições sobre validação de ground truth, asserts de float, bugs de modelagem | Metodológica | Relatórios de implementação |

---

## 3. Ângulos de Publicação Propostos

### 3.1. Ângulo 1: Artigo de Aplicação Prática (Framework Multi-Paradigma)

**Título sugerido:**  
*"FAIRGAME: A Multi-Paradigm Framework for Enterprise Decision-Making under Uncertainty"*

**Contribuição única:**  
Integração de 6 paradigmas de decisão (regras, Bayes, SD, ToJ estática, AIF, ToJ iterativa) em um framework unificado para modelagem empresarial.

**Target journals:**
- *Journal of Software Engineering and Applications* (JSEA)
- *Software: Practice and Experience* (Wiley)
- *IEEE Software* (mais competitivo)

**Escopo:**
- Visão geral do framework
- Arquitetura multi-paradigma
- Casos de uso integrados
- Métricas de qualidade (performance, reprodutibilidade)

**Viabilidade:** ⚠️ **Média**
- ✅ Amplo escopo, fácil de escrever
- ⚠️ Contribuição incremental (outros frameworks multi-paradigma existem)
- ⚠️ Pode ser visto como "survey" disfarçado

**Esforço estimado:** 8-10 semanas

---

### 3.2. Ângulo 2: Artigo Específico sobre UC-05 (Active Inference Adaptativo)

**Título sugerido:**  
*"Adaptive Decision-Making under Concept Drift: An Active Inference Approach for Enterprise Filials"*

**Contribuição única:**  
Aplicação de Active Inference com detecção de drift via ensemble (CUSUM + KS) para adaptação de preferências em ambientes não estacionários.

**Target journals:**
- *Applied Soft Computing* (Elsevier)
- *Expert Systems with Applications* (Elsevier)
- *Neural Computing and Applications* (Springer)

**Escopo:**
- Fundamentação teórica (Free Energy Principle)
- Algoritmo de detecção de drift (ensemble CUSUM + KS)
- Atualização de C(t) via EMA
- Validação com cenários sintéticos (drift abrupto/gradual)
- Comparação B vs. A com análise de trade-offs

**Viabilidade:** ✅ **Alta**
- ✅ Contribuição clara (aplicação de AIF em contexto empresarial)
- ✅ Validação rigorosa (17+18 testes, ground truth analítico)
- ✅ Descoberta metodológica relevante (EFE vs. acurácia de ação)
- ⚠️ Requer fundamentação teórica sólida (Friston, 2010)

**Esforço estimado:** 10-12 semanas

---

### 3.3. Ângulo 3: Artigo Específico sobre UC-06 (Contexto Populacional em Torneios)

**Título sugerido:**  
*"Contextual Emergence of Cooperation in Iterated Games: Empirical Validation of Axelrod's Tournament in Restricted Populations"*

**Contribuição única:**  
Demonstração empírica de que o ranking de torneios de estratégias depende criticamente do contexto populacional, validando/refinando resultados clássicos de Axelrod (1984).

**Target journals:**
- *Journal of Artificial Societies and Social Simulation* (JASSS)
- *Adaptive Behavior* (SAGE)
- *Autonomous Agents and Multi-Agent Systems* (Springer)

**Escopo:**
- Revisão de Axelrod (1984) e Nowak (2006)
- Implementação de 6 estratégias clássicas
- Experimentos com subconjuntos populacionais (4, 5, 10, 63 estratégias)
- Análise estatística do ranking em diferentes contextos
- Implicações para modelagem empresarial

**Viabilidade:** ✅ **Alta**
- ✅ Contribuição empírica clara (validação de resultado clássico)
- ✅ Descoberta interessante (TFT vence em população grande, mas não em pequena)
- ✅ Metodologia rigorosa (25 testes, ground truth analítico)
- ⚠️ Requer análise estatística robusta (múltiplos cenários)

**Esforço estimado:** 8-10 semanas

---

### 3.4. Ângulo 4: Artigo Metodológico (Validação de Motores Matemáticos)

**Título sugerido:**  
*"Rigorous Validation of Mathematical Engines: Lessons from Implementing Active Inference and Iterated Games in Python"*

**Contribuição única:**  
Lições aprendidas sobre validação de motores matemáticos: asserts de ponto flutuante, ground truth analítico, bugs de modelagem, reprodutibilidade.

**Target journals:**
- *Journal of Software Engineering Research and Practice*
- *Empirical Software Engineering* (Springer)
- *IEEE Transactions on Software Engineering* (mais competitivo)

**Escopo:**
- Metodologia de validação (ground truth, invariantes, asserts)
- Casos de estudo (bug do EFE no UC-05, colisão de strategy_id no UC-06)
- Lições sobre reprodutibilidade (QA-REL-01)
- Boas práticas para implementação de motores matemáticos

**Viabilidade:** ⚠️ **Média-Baixa**
- ✅ Contribuição metodológica relevante
- ⚠️ Público-alvo restrito (engenheiros de software)
- ⚠️ Pode ser visto como "tutorial" avançado
- ⚠️ Journals de SE podem não aceitar sem avaliação empírica ampla

**Esforço estimado:** 6-8 semanas

---

## 4. Comparação e Recomendação

### 4.1. Matriz de Decisão

| Critério | Peso | Ângulo 1 (Framework) | Ângulo 2 (UC-05) | Ângulo 3 (UC-06) | Ângulo 4 (Metodológico) |
|---|---|---|---|---|---|
| Clareza da contribuição | 25% | 6/10 | 9/10 | 8/10 | 7/10 |
| Viabilidade de publicação | 25% | 5/10 | 8/10 | 8/10 | 5/10 |
| Esforço necessário | 20% | 6/10 | 5/10 | 6/10 | 8/10 |
| Impacto potencial | 20% | 6/10 | 8/10 | 7/10 | 5/10 |
| Alinhamento com objetivos | 10% | 7/10 | 9/10 | 7/10 | 6/10 |
| **Score ponderado** | **100%** | **5.95** | **7.45** | **7.25** | **6.10** |

### 4.2. Recomendação

**Recomendação principal:** **Ângulo 2 (UC-05 — Active Inference Adaptativo)**

**Justificativa:**
1. **Maior score ponderado** (7.45/10)
2. **Contribuição clara e relevante:** aplicação de AIF em contexto empresarial com detecção de drift
3. **Validação rigorosa:** 35 testes passando, ground truth analítico, lições metodológicas
4. **Descoberta metodológica:** EFE vs. acurácia de ação (CA-18 reformulado)
5. **Target journals de alto impacto:** *Applied Soft Computing*, *Expert Systems with Applications*

**Recomendação secundária:** **Ângulo 3 (UC-06 — Contexto Populacional)**

**Justificativa:**
- Score quase igual ao Ângulo 2 (7.25 vs. 7.45)
- Contribuição empírica interessante (validação de Axelrod)
- Pode ser publicado em paralelo ou como follow-up

---

## 5. Roteiro de Execução (Ângulo 2 Recomendado)

### 5.1. Fase 1 — Preparação (4 semanas)

| Etapa | Entregável | Duração |
|---|---|---|
| 1.1 | Revisão bibliográfica aprofundada (Friston, 2010; Mancinelli et al., 2026; Basseville & Nikiforov, 1993) | 1 semana |
| 1.2 | Definição de target journal e análise de requisitos | 3 dias |
| 1.3 | Estrutura do artigo (abstract, introduction, related work, methodology, experiments, results, discussion, conclusion) | 3 dias |
| 1.4 | Seleção de figuras e tabelas (arquitetura, fluxos, resultados) | 1 semana |

### 5.2. Fase 2 — Escrita (6 semanas)

| Etapa | Entregável | Duração |
|---|---|---|
| 2.1 | Escrita da Introduction e Related Work | 1 semana |
| 2.2 | Escrita da Methodology (algoritmo de detecção de drift, EMA) | 1.5 semanas |
| 2.3 | Escrita dos Experiments (cenários sintéticos, ground truth) | 1.5 semanas |
| 2.4 | Escrita dos Results e Discussion (comparação B vs. A, análise de trade-offs) | 1.5 semanas |
| 2.5 | Escrita da Conclusion e Abstract | 0.5 semana |

### 5.3. Fase 3 — Revisão e Submissão (2 semanas)

| Etapa | Entregável | Duração |
|---|---|---|
| 3.1 | Revisão interna (co-autores, se houver) | 1 semana |
| 3.2 | Revisão de inglês (se necessário) | 3 dias |
| 3.3 | Formatação conforme template do journal | 2 dias |
| 3.4 | Submissão | 1 dia |

**Total estimado:** 12 semanas (3 meses)

---

## 6. Estrutura Preliminar do Artigo (Ângulo 2)

### 6.1. Título
*"Adaptive Decision-Making under Concept Drift: An Active Inference Approach for Enterprise Filials"*

### 6.2. Abstract (150-250 palavras)
- Contexto: tomada de decisão empresarial sob incerteza e mudanças de regime
- Problema: preferências estáticas tornam-se sub-ótimas sob concept drift
- Solução: Active Inference com detecção de drift via ensemble (CUSUM + KS) e atualização de C(t) via EMA
- Contribuição: framework FAIRGAME com motor `ActiveInferenceEngine` validado
- Resultados: detecção de drift em ≤ 5 timesteps, adaptação de política com acurácia ≥ 80%

### 6.3. Seções Principais

1. **Introduction** (1 página)
   - Motivação: filiais empresariais sob mudanças bruscas de regime
   - Problema: preferências estáticas tornam-se sub-ótimas
   - Contribuição: Active Inference com Streaming ML

2. **Related Work** (2 páginas)
   - Free Energy Principle (Friston, 2010)
   - Active Inference em robótica e controle
   - Detecção de concept drift (CUSUM, KS, ensemble)
   - Lacuna: aplicação em contexto empresarial

3. **Methodology** (3 páginas)
   - Formulação do POMDP (matrizes A, B, C, D)
   - Minimização de VFE (atualização de crenças)
   - Minimização de EFE (seleção de políticas)
   - Detecção de drift via ensemble (CUSUM + KS)
   - Atualização de C(t) via EMA

4. **Experiments** (2 páginas)
   - Cenários sintéticos (bandit two-armed)
   - Drift abrupto e gradual
   - Ground truth analítico
   - Métricas: latência de detecção, acurácia de ação, VFE

5. **Results** (2 páginas)
   - Comparação Opção B (sem drift) vs. Opção A (com drift)
   - Taxa de detecção de drift
   - Adaptação de política
   - Análise de trade-offs (performance vs. capacidade de adaptação)

6. **Discussion** (1 página)
   - Descoberta metodológica: EFE vs. acurácia de ação
   - Lições sobre validação de ground truth
   - Limitações e trabalho futuro

7. **Conclusion** (0.5 página)
   - Resumo das contribuições
   - Implicações para modelagem empresarial

### 6.4. Figuras e Tabelas

| Tipo | Descrição | Quantidade |
|---|---|---|
| Figura | Arquitetura do `ActiveInferenceEngine` (3 camadas) | 1 |
| Figura | Fluxo de detecção de drift (CUSUM + KS + ensemble) | 1 |
| Figura | Evolução de C(t) sob drift abrupto | 1 |
| Figura | Comparação de políticas (Opção B vs. A) | 1 |
| Tabela | Hiperparâmetros do detector de drift | 1 |
| Tabela | Resultados de detecção (latência, acurácia) | 1 |
| Tabela | Comparação B vs. A (VFE, acurácia, performance) | 1 |

---

## 7. Rastreabilidade

| Artefato de Origem | Seção deste Documento |
|---|---|
| `R&D-UC05-ComparativeReport.md` | Seção 2.1 (Contribuições UC-05) |
| `R&D-UC06-ImplementationReport.md` | Seção 2.2 (Contribuições UC-06) |
| `R&D-ExecutiveReport-Stage2.md` (v3.0) | Seção 2.3 (Contribuições Transversais) |
| `R&D-UC05B-AcceptanceCriteria.md` | Seção 3.2 (Ângulo 2) |
| `R&D-UC06-AcceptanceCriteria.md` | Seção 3.3 (Ângulo 3) |
| `R&D-Colab-BestPractices.md` | Seção 3.4 (Ângulo 4) |
| SWEBOK v4 Cap. 15 | Seção 1 (Base referencial) |
| BABOK v3 §10.27 | Seção 1 (Lessons Learned) |

---

## 8. Aprovação

Este documento propõe 4 ângulos de publicação científica sobre o framework FAIRGAME, com recomendação do **Ângulo 2 (Active Inference Adaptativo)** como o mais viável e impactante.

**Próximos passos:**
1. Avaliar os 4 ângulos propostos
2. Confirmar o ângulo escolhido (recomendado: Ângulo 2)
3. Iniciar Fase 1 (Preparação) do roteiro de execução
4. Definir co-autores (se houver)
5. Selecionar target journal definitivo

---


Documento `R&D-ScientificPublication-Proposal.md` (versão 1.0) concluído com:

✅ **4 ângulos de publicação propostos:**
1. Framework multi-paradigma (viabilidade média)
2. Active Inference adaptativo (viabilidade alta) ← **Recomendado**
3. Contexto populacional em torneios (viabilidade alta)
4. Validação de motores matemáticos (viabilidade média-baixa)

✅ **Matriz de decisão** com score ponderado
✅ **Roteiro de execução** detalhado (12 semanas)
✅ **Estrutura preliminar** do artigo (Ângulo 2)
✅ **Rastreabilidade** completa
