# Documento: `R&D-UC05-Planning.md` (Versão 3.0 — Cenário 2: Opções B + A)

**Base referencial:** *SWEBOK v4* — capítulos 2 (*Software Design*), 5 (*Software Construction*), 8 (*Software Testing*), 9 (*Software Quality*) e 15 (*Software Engineering Documentation*); *SWReq v3* — capítulos 3 (*Requirements Development*), 21 (*Change Management*) e 22 (*Testing Requirements*); *BABOK v3* — seção 6.2 (*Future State Description*).

---

## 1. Propósito e Escopo Definido

Este documento define o plano de implementação do **UC-05 (Active Inference + Streaming ML)**, que representa um salto qualitativo significativo em complexidade matemática e arquitetural em relação aos UCs anteriores (UC-01 a UC-04).

### 1.1. Decisão de Escopo (Cenário 2)

Após análise de impacto no objetivo principal do projeto (seção 4 do documento anterior), foi decidido implementar **apenas as Opções B e A**, excluindo a Opção C (Deep Learning).

**Justificativa da decisão:**
- **Maximiza alinhamento com objetivo** (score 9/10) entregando a essência do UC-05 (adaptação sob concept drift)
- **Minimiza risco técnico** ao evitar dependências pesadas (PyTorch)
- **Otimiza esforço** (5-7 semanas vs. 10-14 semanas), liberando tempo para UCs restantes
- **Valor publicável suficiente** para artigo de aplicação prática

### 1.2. Escopo Final

| Opção | Descrição | Complexidade | Esforço Estimado |
|---|---|---|---|
| **B** | Active Inference puro (VFE + EFE, sem Streaming ML) | Baixa | 2-3 semanas |
| **A** | Núcleo + Streaming ML simplificado (detecção de drift via CUSUM/KS) | Média | 3-4 semanas |

Cada opção será:
1. **Documentada individualmente** (arquitetura + critérios de aceitação)
2. **Implementada e testada** (motor + suite de testes unitários)
3. **Relatada** (relatório de implementação individual)

Ao final, um **relatório comparativo final** consolidará as 2 opções, permitindo análise de trade-offs (performance vs. capacidade de adaptação vs. complexidade).

---

## 2. Visão Geral das 2 Opções

### 2.1. Opção B — Active Inference Puro

**Escopo:**
- Implementação completa de VFE (Energia Livre Variacional) para atualização de crenças
- Implementação completa de EFE (Energia Livre Esperada) para seleção de políticas
- Matrizes do POMDP: A (verossimilhança), B (transição), C (preferências), D (inicial)
- C(t) estático (sem concept drift)

**Vantagens:**
- Escopo mínimo, mantém rigor científico
- Base sólida para validação matemática
- Sem dependências externas pesadas

**Desvantagens:**
- Perde a essência do UC-05 (adaptação sob drift)
- Não captura a contribuição de Mancinelli et al. (2026)

**Contribuição única:**
- Base matemática (VFE/EFE), inferência bayesiana, seleção de políticas por minimização de EFE

### 2.2. Opção A — Núcleo + Streaming ML Simplificado

**Escopo:**
- Tudo da Opção B
- Detecção de concept drift via métodos estatísticos (CUSUM, Kolmogorov-Smirnov, média móvel)
- Atualização de C(t) via média móvel exponencial
- Integração com `RoundLedger` para feedback temporal

**Vantagens:**
- Captura a essência do UC-05 (adaptação online)
- Escopo gerenciável
- Sem dependências pesadas (NumPy/SciPy apenas)

**Desvantagens:**
- Streaming ML não é state-of-the-art
- Pode não detectar drift complexo (não-linear)

**Contribuição única:**
- Detecção de concept drift, atualização online de C(t), adaptação a mudanças de regime

---

## 3. Plano de Implementação Detalhado (12 Etapas)

### 3.1. Fase 1 — Opção B (Active Inference Puro)

| Etapa | Entregável | SWEBOK Ref. | Duração Estimada |
|---|---|---|---|
| **UC05.0** | `R&D-UC05-ArchitectureDecision.md` — decisão arquitetural (equações VFE/EFE, contratos `AgentProfile`, `AIFMatrices`, `InferenceResult`) | Cap. 2 (Design) | 2 dias |
| **UC05.1** | `R&D-UC05B-AcceptanceCriteria.md` — critérios de aceitação + ground truth analítico (bandit two-armed) | Cap. 8 (Testing) | 2 dias |
| **UC05.2** | Contratos `AgentProfile`, `AIFMatrices`, `InferenceResult` + implementação do `ActiveInferenceEngine` (núcleo) | Cap. 5 (Construction) | 5 dias |
| **UC05.3** | `tests/test_active_inference.py` — suite de testes unitários (Opção B) | Cap. 8 (Testing) | 3 dias |
| **UC05.4** | `R&D-UC05B-ImplementationReport.md` — relatório de implementação da Opção B | Cap. 15 (Documentation) | 1 dia |

**Subtotal Fase 1:** 13 dias (~2.5 semanas)

### 3.2. Fase 2 — Opção A (Núcleo + Streaming ML Simplificado)

| Etapa | Entregável | SWEBOK Ref. | Duração Estimada |
|---|---|---|---|
| **UC05.5** | `R&D-UC05A-ArchitectureDecision.md` — extensão arquitetural (detecção de drift, atualização de C(t)) | Cap. 2 (Design) | 2 dias |
| **UC05.6** | `R&D-UC05A-AcceptanceCriteria.md` — critérios de aceitação + ground truth analítico (drift abrupto e gradual) | Cap. 8 (Testing) | 2 dias |
| **UC05.7** | Extensão do `ActiveInferenceEngine` com módulo `StreamingML` (detecção de drift via CUSUM/KS) | Cap. 5 (Construction) | 7 dias |
| **UC05.8** | `tests/test_streaming_ml.py` — suite de testes unitários (Opção A) | Cap. 8 (Testing) | 3 dias |
| **UC05.9** | `R&D-UC05A-ImplementationReport.md` — relatório de implementação da Opção A | Cap. 15 (Documentation) | 1 dia |

**Subtotal Fase 2:** 15 dias (~3 semanas)

### 3.3. Fase 3 — Consolidação

| Etapa | Entregável | SWEBOK Ref. | Duração Estimada |
|---|---|---|---|
| **UC05.10** | `R&D-UC05-ComparativeReport.md` — relatório comparativo final (B vs. A) | Cap. 15 (Documentation) | 3 dias |
| **UC05.11** | Atualização de `tests/test_quality_attributes.py` (QA-PERF-01, QA-REL-01 para as 2 opções) | Cap. 9 (Quality) | 1 dia |
| **UC05.12** | Atualização de `R&D-TraceabilityMatrix.md` (UC-05 → ✅) | SWReq Cap. 21 | 1 dia |

**Subtotal Fase 3:** 5 dias (~1 semana)

**Total geral:** 33 dias (~6.5 semanas)

---

## 4. Lições Aprendidas Incorporadas (dos UCs Anteriores)

### 4.1. Asserts de Ponto Flutuante

**Problema identificado:** Testes falharam por comparação direta de floats (`assert a == b`) nos UCs anteriores (especialmente UC-04, Cenários 3c e 3f de Cournot).

**Solução aplicada:** Usar `math.isclose()` ou tolerâncias explícitas:
```python
assert abs(result.value - expected) < 1e-6  # tolerância absoluta
assert math.isclose(result.value, expected, rel_tol=1e-6)  # tolerância relativa
```

**Aplicação no UC-05:**
- VFE e EFE são valores de ponto flutuante
- Crenças (distribuições de probabilidade) somam 1.0 (com tolerância)
- Energias podem ser negativas (valor epistêmico vs. pragmático)
- **Regra obrigatória:** Todos os asserts de floats devem usar `math.isclose()` ou tolerância explícita

### 4.2. Validação de Dados na Massa Sintética

**Problema identificado:** Ground truth calculado manualmente estava incorreto (UC-04, Cenários 3c e 3f de Cournot). Fórmulas de Cournot para $n \geq 3$ foram derivadas incorretamente.

**Solução aplicada:**
- Derivar ground truth analiticamente (FOC para Cournot)
- Validar com múltiplos cenários sintéticos
- Usar cálculo dinâmico quando possível (CA-03 do UC-01)

**Aplicação no UC-05:**
- Cenários sintéticos com solução analítica conhecida (bandit two-armed)
- Validação de matrizes (soma das linhas = 1.0 com tolerância)
- Múltiplos cenários de drift (abrupto, gradual)
- **Regra obrigatória:** Ground truth deve ser derivado analiticamente e validado com pelo menos 2 cenários independentes

### 4.3. Documentação de Melhores Práticas de Colab

**Problema identificado:** Conflitos de `sys.path` e cache de módulos causaram falhas em notebooks de validação.

**Solução aplicada:** `R&D-Colab-BestPractices.md` com template padrão para notebooks.

**Aplicação no UC-05:**
- Usar template padrão em todos os notebooks de validação
- Limpeza abrangente do cache de módulos (`sys.modules.pop()` para todos os módulos contendo "fairgame")
- Gerenciamento robusto do `sys.path` (remover caminhos incorretos, inserir correto)
- **Regra obrigatória:** Todos os notebooks devem seguir o template de `R&D-Colab-BestPractices.md`

### 4.4. Tratamento de Corner Solutions e Casos Limite

**Problema identificado:** UC-04 (Cournot) revelou que corner solutions (firma sai do mercado) requerem algoritmo iterativo, não fórmula direta.

**Solução aplicada:** Eliminação iterativa de firmas ineficientes, recalculando equilíbrio com $n$ dinâmico.

**Aplicação no UC-05:**
- Validação de matrizes de probabilidade (soma = 1.0)
- Tratamento de casos onde VFE não converge (fallback para crenças uniformes)
- Detecção de drift em cenários com poucos dados (fallback para métodos estatísticos robustos)
- **Regra obrigatória:** Todos os algoritmos iterativos devem ter critério de parada e tratamento de não-convergência

---

## 5. Estratégia de Testes Ampliada

### 5.1. Suite de Testes por Opção

| Opção | Arquivo de Teste | Nº Esperado de Testes | Foco |
|---|---|---|---|
| B | `tests/test_active_inference.py` | 15+ | VFE, EFE, crenças, ações, reprodutibilidade |
| A | `tests/test_streaming_ml.py` | 12+ | Detecção de drift, atualização de C(t), adaptação |

### 5.2. Critérios de Qualidade para Asserts (Obrigatórios)

1. **Ponto flutuante:** Sempre usar `math.isclose()` ou tolerâncias explícitas (nunca `==`)
   ```python
   # ERRADO
   assert result.vfe == expected_vfe
   
   # CORRETO
   assert math.isclose(result.vfe, expected_vfe, rel_tol=1e-6)
   ```

2. **Matrizes de probabilidade:** Validar soma das linhas = 1.0 com tolerância
   ```python
   for row in matrix:
       assert math.isclose(sum(row), 1.0, abs_tol=1e-6)
   ```

3. **Energias:** VFE ≥ 0, EFE pode ser negativo (valor epistêmico vs. pragmático)
   ```python
   assert result.vfe >= 0.0
   # EFE pode ser negativo (não validar >= 0)
   ```

4. **Crenças:** Todas as probabilidades ∈ [0, 1] e somam 1.0
   ```python
   assert all(0.0 <= p <= 1.0 for p in result.posterior_beliefs)
   assert math.isclose(sum(result.posterior_beliefs), 1.0, abs_tol=1e-6)
   ```

5. **Drift:** Detecção deve ocorrer dentro de N timesteps após a mudança
   ```python
   assert drift_detected_at <= change_timestep + 5
   ```

6. **Validação de massa sintética:** Sempre verificar se os dados de entrada estão corretos antes de testar
   ```python
   # Verificar se matriz A é válida (soma das linhas = 1.0)
   for row in agent_profile.aif_matrices.A:
       assert math.isclose(sum(row), 1.0, abs_tol=1e-6)
   ```

### 5.3. Cenários de Teste

#### 5.3.1. Opção B (Active Inference Puro)

**Cenário 1: Bandit Two-Armed (aprendizado de ação ótima)**
- Estados: {S0, S1}
- Observações: {O0, O1}
- Ações: {A0, A1}
- Matriz A: identidade (observações revelam estado perfeitamente)
- Matriz B: identidade (ações não mudam estado)
- Matriz C: preferência por O0
- Matriz D: uniforme (incerteza inicial)
- **Comportamento esperado:** Agente aprende qual ação leva a O0 e a seleciona consistentemente após ~10 timesteps
- **Validação:** Ação selecionada converge para ação ótima; VFE diminui ao longo do tempo

**Cenário 2: Exploração vs. Exploração (valor epistêmico)**
- POMDP com incerteza inicial alta (D uniforme)
- Matriz A: não-identidade (observações ruidosas)
- **Comportamento esperado:** Agente explora ações para reduzir incerteza (valor epistêmico) antes de explorar (valor pragmático)
- **Validação:** EFE reflete trade-off epistêmico-pragmático; crenças convergem para distribuição concentrada

**Cenário 3: Reprodutibilidade (QA-REL-01)**
- Mesmo POMDP, mesmo seed
- **Comportamento esperado:** Duas execuções produzem resultados idênticos
- **Validação:** `assert result1 == result2` (serialização determinística)

#### 5.3.2. Opção A (Núcleo + Streaming ML)

**Cenário 4: Detecção de Drift Abrupto**
- Mesmo POMDP do Cenário 1, mas C(t) muda abruptamente no timestep 50 (preferência muda de O0 para O1)
- **Comportamento esperado:** Drift detectado em ≤ 5 timesteps, C(t) atualizado, agente adapta política
- **Validação:** `drift_detected == True` em timestep ≤ 55; C(t) converge para nova preferência

**Cenário 5: Detecção de Drift Gradual**
- C(t) muda gradualmente ao longo de 20 timesteps (transição suave de O0 para O1)
- **Comportamento esperado:** Drift detectado, C(t) atualizado gradualmente
- **Validação:** Detecção ocorre durante a transição; C(t) segue a mudança

**Cenário 6: Robustez a Ruído (sem drift real)**
- POMDP estável, mas observações ruidosas
- **Comportamento esperado:** Nenhum drift falso detectado
- **Validação:** `drift_detected == False` em todos os timesteps

**Cenário 7: Comparação B vs. A**
- Mesmo cenário de drift abrupto, comparando Opção B (sem adaptação) vs. Opção A (com adaptação)
- **Comportamento esperado:** Opção A detecta drift e adapta; Opção B continua com política sub-ótima
- **Validação:** Opção A tem VFE menor que Opção B após o drift

---

## 6. Estimativa de Esforço

| Fase | Opção | Complexidade | Esforço Estimado | Dependências |
|---|---|---|---|---|
| 1 | B | Baixa | 2.5 semanas | Nenhuma |
| 2 | A | Média | 3 semanas | Fase 1 |
| 3 | Consolidação | Baixa | 1 semana | Fases 1 e 2 |
| **Total** | — | — | **6.5 semanas** | — |

---

## 7. Riscos e Mitigações

| Risco | Severidade | Mitigação |
|---|---|---|
| Streaming ML pode não detectar drift em tempo hábil | Média | Usar múltiplos métodos (ensemble: CUSUM + KS + média móvel) |
| Ground truth de VFE/EFE difícil de validar | Alta | Usar cenários sintéticos com solução analítica conhecida (bandit two-armed) |
| Performance com muitos estados/ações | Média | Limitar a n_states ≤ 20, n_actions ≤ 10 |
| Complexidade matemática pode levar a erros de implementação | Alta | Implementar passo a passo, validar cada componente isoladamente |
| Asserts de ponto flutuante podem falhar | Alta | Usar `math.isclose()` obrigatoriamente; validar massa sintética antes dos testes |
| VFE pode não convergir | Média | Implementar critério de parada e fallback para crenças uniformes |

---

## 8. Critérios de Sucesso por Opção

### 8.1. Opção B (Active Inference Puro)

- [ ] VFE minimizado corretamente (crenças atualizadas)
- [ ] EFE calculado para todas as políticas
- [ ] Ação selecionada minimiza EFE
- [ ] Reprodutibilidade (QA-REL-01)
- [ ] Performance ≤ 50 ms (QA-PERF-01)
- [ ] Cobertura de testes ≥ 80%
- [ ] Todos os asserts de ponto flutuante usam `math.isclose()` ou tolerância explícita
- [ ] Matriz de probabilidade validada (soma = 1.0)

### 8.2. Opção A (Núcleo + Streaming ML)

- [ ] Todos os critérios da Opção B
- [ ] Drift abrupto detectado em ≤ 5 timesteps após mudança
- [ ] Drift gradual detectado durante a transição
- [ ] C(t) atualizado corretamente
- [ ] Agente adapta política após drift
- [ ] Performance ≤ 100 ms (QA-PERF-01)
- [ ] Cobertura de testes ≥ 80%
- [ ] Comparação B vs. A: Opção A tem VFE menor após drift
- [ ] Nenhum drift falso detectado em cenário estável

---

## 9. Matriz de Rastreabilidade

| Decisão | Artefato de Origem | Artefato de Destino |
|---|---|---|
| Redução de escopo para 2 opções (B + A) | Decisão do usuário (Cenário 2) | Este documento (seção 1.1) |
| Ordem de implementação (B → A) | Decisão do usuário | Este documento (seção 3) |
| Lições aprendidas dos UCs anteriores | `R&D-Colab-BestPractices.md`, UC-04 (Cournot) | Este documento (seção 4) |
| Estratégia de testes ampliada | Decisão do usuário | Este documento (seção 5) |
| Critérios de sucesso por opção | SWEBOK v4 Cap. 9 (Quality) | Este documento (seção 8) |
| Justificativa da decisão | Análise de impacto (documento anterior) | Este documento (seção 1.1) |

---

## 10. Comparação com Versão Anterior (v2.0)

| Aspecto | Versão 2.0 (B + A + C) | Versão 3.0 (B + A) |
|---|---|---|
| Número de opções | 3 | 2 |
| Número de etapas | 17 | 12 |
| Esforço total | 10-14 semanas | 6.5 semanas |
| Dependências externas | NumPy + SciPy + PyTorch | NumPy + SciPy |
| Risco técnico | Alto (PyTorch, convergência) | Médio |
| Valor publicável | Alto (comparativo B vs A vs C) | Médio (comparativo B vs A) |
| Alinhamento com objetivo | 10/10 | 9/10 |
| Entrega do critério de ativação | Completa + state-of-the-art | Completa |

**Ganho da redução de escopo:**
- Economia de 3.5-7.5 semanas
- Redução de risco técnico (sem PyTorch)
- Liberação de tempo para UCs restantes (UC-06 a UC-09)

**Perda da redução de escopo:**
- Ganho marginal de ~10% em acurácia de detecção de drift (Opção C)
- Publicação em periódico de alto impacto (NeurIPS/ICML) não viável

---

## 11. Aprovação

Este documento formaliza o plano de implementação do UC-05, com escopo reduzido para 2 opções sequenciais (B → A), com documentação, implementação e relatórios individuais, culminando em um relatório comparativo final.

**Próximo passo:** Iniciar a **UC05.0** (documento de decisão arquitetural).
