# Documento: `R&D-UC04-AcceptanceCriteria.md` (UC04.1)

**Base referencial:** *SWReq v3* — capítulo 22 (*Testing Requirements*), que estabelece que critérios de aceitação devem ser **verificáveis, não ambíguos e rastreáveis** até os requisitos funcionais originais, e capítulo 3 (*Requirements Development*) para template estruturado de caso de uso.

---

## 1. Propósito

Este documento formaliza os critérios de aceitação do **UC-04 (Rateio Cooperativo e Equilíbrio de Mercado)**, estabelecendo o *ground truth analítico* contra o qual o `GameTheoryEngine` será aferido. Resolve os gaps **G-06** (critérios de aceitação não formalizados) e **G-07** (ausência de ground truth) para o motor de Teoria dos Jogos, seguindo a mesma metodologia aplicada aos UC-01, UC-02 e UC-03.

---

## 2. Template Estruturado do UC-04

| Campo | Descrição |
|---|---|
| **ID** | UC-04 |
| **Nome** | Rateio Cooperativo e Equilíbrio de Mercado |
| **Ator Primário** | Pesquisador / Gestor Estratégico |
| **Ator Secundário** | `GameTheoryEngine`, `GameSpec` |
| **Pré-condições** | (1) `GameSpec` configurado com `game_type` ∈ {Shapley, Cournot, PGG, 2×2}; (2) `players` e `payoff_matrix` ou `coalition_values` populados; (3) `seed` fixado para reprodutibilidade |
| **Pós-condições (sucesso)** | `GameResult` emitido com `shapley_values`, `nash_equilibrium`, `cournot_quantities`, `payoffs_at_equilibrium` e métricas de eficiência |
| **Fluxo Principal** | (1) Motor identifica o tipo de jogo; (2) para Shapley, calcula contribuição marginal de cada jogador; (3) para jogos 2×2, calcula equilíbrio de Nash (puro ou misto); (4) para Cournot, calcula equilíbrio de quantidades; (5) emite `GameResult` com atribuições e equilíbrios |
| **Fluxo Alternativo A** | Jogo cooperativo sem `coalition_values` → retorna erro de validação |
| **Fluxo Alternativo B** | Jogo 2×2 sem equilíbrio puro → calcula equilíbrio misto |
| **Exceção** | `GameSpec` malformado ou violação de contrato → exceção Pydantic, execução abortada |

---

## 3. Ground Truth Analítico

### 3.1. Valor de Shapley (Cooperativo)

Para um jogo cooperativo com jogadores $N = \{1, 2, ..., n\}$ e função de coalizão $v: 2^N \rightarrow \mathbb{R}$:

$$\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|!(n - |S| - 1)!}{n!} [v(S \cup \{i\}) - v(S)]$$

**Propriedades garantidas:**
- Eficiência: $\sum_{i=1}^n \phi_i(v) = v(N)$
- Simetria: jogadores equivalentes recebem valores iguais
- Aditividade: $\phi_i(v + w) = \phi_i(v) + \phi_i(w)$

### 3.2. Equilíbrio de Nash (2×2)

Para um jogo 2×2 com matriz de payoffs:
$$\begin{pmatrix} (a_{11}, b_{11}) & (a_{12}, b_{12}) \\ (a_{21}, b_{21}) & (a_{22}, b_{22}) \end{pmatrix}$$

**Nash puro:** par de estratégias $(s_1^*, s_2^*)$ onde nenhum jogador tem incentivo unilateral a desviar.

**Nash misto:** probabilidades $(p, 1-p)$ e $(q, 1-q)$ que equalizam os payoffs esperados.

### 3.3. Equilíbrio de Cournot (Oligopólio)

Para $n$ firmas com função de demanda inversa $P(Q) = a - bQ$ e custos marginais $c_i$:

$$q_i^* = \frac{a - 2c_i + \sum_{j \neq i} c_j}{b(n + 1)}$$

**Condição de corner solution:** Se $q_i^* < 0$, a firma $i$ sai do mercado ($q_i^* = 0$).

---

## 4. Cenários de Teste (Ground Truth Específico)

### 4.1. Cenário 1: Shapley com 3 jogadores (jogo de custos compartilhados)

- $v(\emptyset) = 0$
- $v(\{1\}) = 10, v(\{2\}) = 15, v(\{3\}) = 20$
- $v(\{1,2\}) = 22, v(\{1,3\}) = 27, v(\{2,3\}) = 32$
- $v(\{1,2,3\}) = 40$
- **Shapley esperado:** $\phi_1 = 8.33, \phi_2 = 13.33, \phi_3 = 18.33$ (soma = 40)

### 4.2. Cenário 2: Dilema do Prisioneiro (Nash 2×2)

- Payoffs: (C,C)=(3,3), (C,D)=(0,5), (D,C)=(5,0), (D,D)=(1,1)
- **Nash puro esperado:** (D, D) com payoffs (1, 1)

### 4.3. Cenários de Cournot (6 casos distintos)

#### **Cenário 3a: Duopólio Simétrico (baseline)**
- $a = 100, b = 1, c_1 = c_2 = 20, n = 2$
- **Quantidades esperadas:** $q_1^* = q_2^* = 26.67$
- **Preço de mercado:** $P^* = 46.67$
- **Lucros:** $\pi_1 = \pi_2 = 711.11$
- **Firmas ativas:** 2
- **Validação:** Propriedade de simetria ($q_1 = q_2$, $\pi_1 = \pi_2$)

#### **Cenário 3b: Duopólio Assimétrico (custos diferentes)**
- $a = 100, b = 1, c_1 = 20, c_2 = 30, n = 2$
- **Quantidades esperadas:** $q_1^* = 30.00, q_2^* = 20.00$
- **Preço de mercado:** $P^* = 50.00$
- **Lucros:** $\pi_1 = 900.00, \pi_2 = 400.00$
- **Firmas ativas:** 2
- **Validação:** Firma mais eficiente produz mais e lucra mais

#### **Cenário 3c: Oligopólio com 3 Firmas Simétricas**
- $a = 100, b = 1, c_1 = c_2 = c_3 = 20, n = 3$
- **Quantidades esperadas:** $q_i^* = 25.00$ para cada firma
- **Preço de mercado:** $P^* = 25.00$
- **Lucros:** $\pi_i = 125.00$ para cada firma
- **Firmas ativas:** 3
- **Validação:** Generalização para $n > 2$; preço converge ao custo marginal

#### **Cenário 3d: Corner Solution (firma sai do mercado)**
- $a = 100, b = 1, c_1 = 20, c_2 = 80, n = 2$
- **Quantidades esperadas:** $q_1^* = 46.67, q_2^* = 0$ (truncado)
- **Preço de mercado:** $P^* = 53.33$
- **Lucros:** $\pi_1 = 1555.56, \pi_2 = 0$
- **Firmas ativas:** 1
- **Validação:** Tratamento correto de corner solution ($q_i^* < 0 \rightarrow 0$)

#### **Cenário 3e: Demanda com Parâmetros Diferentes**
- $a = 200, b = 2, c_1 = c_2 = 40, n = 2$
- **Quantidades esperadas:** $q_i^* = 26.67$
- **Preço de mercado:** $P^* = 93.33$
- **Lucros:** $\pi_i = 1422.22$
- **Firmas ativas:** 2
- **Validação:** Robustez a diferentes escalas de demanda

#### **Cenário 3f: Oligopólio com Assimetria Moderada**
- $a = 100, b = 1, c_1 = 20, c_2 = 20, c_3 = 24, n = 3$
- **Quantidades esperadas:** $q_1^* = 26.00, q_2^* = 26.00, q_3^* = 23.00$
- **Preço de mercado:** $P^* = 25.00$
- **Lucros:** $\pi_1 = 130.00, \pi_2 = 130.00, \pi_3 = 23.00$
- **Firmas ativas:** 3
- **Validação:** Efeito de assimetria de custos em oligopólio

### 4.4. Matriz de Cobertura dos Cenários de Cournot

| Cenário | n | Simetria | Corner Solution | Parâmetros | Propriedade Testada |
|---|---|---|---|---|---|
| 3a | 2 | ✅ | ❌ | baseline | Simetria básica |
| 3b | 2 | ❌ | ❌ | baseline | Assimetria de custos |
| 3c | 3 | ✅ | ❌ | baseline | Generalização para $n > 2$ |
| 3d | 2 | ❌ | ✅ | baseline | Corner solution |
| 3e | 2 | ✅ | ❌ | $a=200, b=2$ | Robustez a escala |
| 3f | 3 | ❌ | ❌ | $c_3=24$ | Assimetria moderada |

---

## 5. Critérios de Aceitação Formais (Testes Verificáveis)

| ID | Critério | Método de Verificação | Resultado Esperado |
|---|---|---|---|
| **CA-01** | O motor emite 1 `GameResult` por `GameSpec` fornecido. | Contagem de resultados. | `len(results) == len(game_specs)` |
| **CA-02** | Para jogos cooperativos (Shapley), a soma dos valores de Shapley é igual ao valor da grande coalizão (eficiência). | Verificação de $\sum \phi_i = v(N)$. | `abs(sum(shapley_values) - v(N)) < 1e-6` |
| **CA-03** | Para jogos 2×2, o equilíbrio de Nash detectado satisfaz a condição de não-desvio unilateral. | Verificação de que nenhum jogador tem incentivo a desviar. | Para cada jogador $i$, $u_i(s_i^*, s_{-i}^*) \geq u_i(s_i, s_{-i}^*)$ para todo $s_i$. |
| **CA-04** | Para jogos de Cournot, as quantidades de equilíbrio satisfazem a fórmula analítica. | Comparação com ground truth dos Cenários 3a-3f. | `abs(q_simulated - q_theoretical) < 1e-3` |
| **CA-05** | Corner solutions são tratadas corretamente: $q_i^* = \max(0, q_i^*)$. | Verificação do Cenário 3d. | $q_2^* = 0$ quando $c_2 = 80$ |
| **CA-06** | Reprodutibilidade: mesmo `seed` → mesmos resultados (QA-REL-01). | Executar duas vezes com `seed=42` e comparar outputs. | `output_1 == output_2` (identidade bitwise) |
| **CA-07** | Performance: latência p95 ≤ 10 ms para jogos com até 15 jogadores (Shapley) ou 10 firmas (Cournot). | Medição com `time.perf_counter()` sobre 100 execuções. | `latency_p95 <= 10.0` ms |
| **CA-08** | Para jogos cooperativos, jogadores simétricos recebem valores iguais (simetria). | Verificação de $\phi_i = \phi_j$ quando $i$ e $j$ são equivalentes. | `abs(shapley[i] - shapley[j]) < 1e-6` |
| **CA-09** | O campo `firms_active` reflete corretamente o número de firmas com $q_i^* > 0$. | Contagem de firmas ativas no Cenário 3d. | `firms_active == 1` |
| **CA-10** | O campo `market_price` é calculado corretamente como $P^* = a - bQ^*$. | Verificação da fórmula de preço para todos os cenários de Cournot. | `abs(market_price - (a - b*Q)) < 1e-3` |

---

## 6. Matriz de Rastreabilidade

| Requisito (UC-04) | Critério de Aceitação | Contrato de Dados (v2) | Código (Módulo) |
|---|---|---|---|
| Emitir `GameResult` por jogo | CA-01 | `GameSpec`, `GameResult` | `engines/game_theory.py` |
| Eficiência de Shapley | CA-02 | `GameSpec.coalition_values` | `engines/game_theory.py` |
| Equilíbrio de Nash | CA-03 | `GameSpec.payoff_matrix` | `engines/game_theory.py` |
| Equilíbrio de Cournot | CA-04, CA-10 | `GameSpec.players`, `GameSpec.costs` | `engines/game_theory.py` |
| Corner solutions | CA-05, CA-09 | `GameResult.cournot_quantities` | `engines/game_theory.py` |
| Reprodutibilidade | CA-06 | `ExperimentConfig.seed` | `engines/game_theory.py` |
| Performance | CA-07 | — (NFR) | `engines/game_theory.py` |
| Simetria de Shapley | CA-08 | `GameSpec.coalition_values` | `engines/game_theory.py` |

---

## 7. Métricas de Validação Científica

Para o Estágio 2 (protótipo evolutivo), o ground truth habilita o cálculo de métricas de qualidade do motor:

| Métrica | Fórmula | Aplicação |
|---|---|---|
| **Erro de Eficiência** | $|\sum \phi_i - v(N)|$ | Verificação da propriedade de eficiência (deve ser ~0) |
| **Desvio de Nash** | $\max_i |u_i(s^*) - u_i(s_i, s_{-i}^*)|$ | Verificação de que nenhum jogador tem incentivo a desviar |
| **Erro de Cournot** | $|q_i^* - q_i^{theoretical}|$ | Comparação com solução analítica |
| **Acurácia de Corner** | VP + VN / Total | % de firmas classificadas corretamente como ativas/inativas |

---

## 8. Aprovação e Gate de Transição

Este documento, em conjunto com o `R&D-UC04-ArchitectureDecision.md`, completa os **pré-requisitos obrigatórios (Must)** para a implementação do UC-04:

| Gap | Status |
|---|---|
| G-06 (critérios de aceitação) | ✅ Resolvido neste documento (seção 5) |
| G-07 (ground truth) | ✅ Resolvido neste documento (seções 3 e 4) |
