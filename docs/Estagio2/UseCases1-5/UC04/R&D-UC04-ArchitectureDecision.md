# Documento Atualizado: `R&D-UC04-ArchitectureDecision.md` (UC04.0)

**Base referencial:** *SWEBOK v4* — capítulo 2 (*Software Design*), seção 2.2 (*Design Concepts*) e seção 2.4 (*Design Patterns*), e *SWReq v3* — capítulo 3 (*Requirements Development*), seção 3.2 (*Testing Requirements*).

---

## 1. Contexto e Decisão Arquitetural

### 1.1. Nome do Motor

**Decisão:** O motor do UC-04 será denominado **`GameTheoryEngine`**, refletindo o paradigma de Teoria dos Jogos Clássica & Cooperativa descrito em Hao et al. (2026).

**Justificativa:** O nome é consistente com os outros motores (`RuleFuzzyEngine`, `BayesianMCEngine`, `PMSDEngine`) e captura tanto o aspecto cooperativo (Shapley) quanto o não-cooperativo (Nash, Cournot, PGG).

### 1.2. Paradigma de Modelagem

Conforme `R&D-FW-Proposal.md` e `R&D-UseCase.md`, o UC-04 opera no **Nível 5** do framework:

| Característica | Descrição |
|---|---|
| **Paradigma** | Teoria dos Jogos Clássica & Cooperativa |
| **Entrada** | `GameSpec` com `game_type`, `players`, `payoff_matrix`, `coalition_values` |
| **Modelagem** | 4 pilares formais (Jogadores, Estratégias, Payoffs, Informação) |
| **Saída** | `GameResult` com `shapley_values`, `nash_equilibrium`, `cournot_quantities` |
| **Referência** | Hao et al. (2026); Hady et al. (2025); Sun et al. (2025) |

---

## 2. Equações de Teoria dos Jogos

### 2.1. Valor de Shapley (Cooperativo)

Para um jogo cooperativo com jogadores $N = \{1, 2, ..., n\}$ e função de coalizão $v: 2^N \rightarrow \mathbb{R}$:

$$\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|!(n - |S| - 1)!}{n!} [v(S \cup \{i\}) - v(S)]$$

**Propriedades garantidas:**
- Eficiência: $\sum_{i=1}^n \phi_i(v) = v(N)$
- Simetria: jogadores equivalentes recebem valores iguais
- Aditividade: $\phi_i(v + w) = \phi_i(v) + \phi_i(w)$

### 2.2. Equilíbrio de Nash (2×2)

Para um jogo 2×2 com matriz de payoffs:
$$\begin{pmatrix} (a_{11}, b_{11}) & (a_{12}, b_{12}) \\ (a_{21}, b_{21}) & (a_{22}, b_{22}) \end{pmatrix}$$

**Nash puro:** par de estratégias $(s_1^*, s_2^*)$ onde nenhum jogador tem incentivo unilateral a desviar.

**Nash misto:** probabilidades $(p, 1-p)$ e $(q, 1-q)$ que equalizam os payoffs esperados.

### 2.3. Equilíbrio de Cournot (Oligopólio)

Para $n$ firmas com função de demanda inversa $P(Q) = a - bQ$ e custos marginais $c_i$:

$$q_i^* = \frac{a - 2c_i + \sum_{j \neq i} c_j}{b(n + 1)}$$

**Condição de corner solution:** Se $q_i^* < 0$, a firma $i$ sai do mercado ($q_i^* = 0$).

---

## 3. Contrato de Saída: `GameResult`

```python
class GameResult(BaseModel):
    game_id: str
    game_type: str  # "shapley", "nash_2x2", "cournot", "pgg"
    
    # Cooperativo
    shapley_values: Optional[Dict[str, float]] = None  # {player_id: phi_i}
    efficiency: Optional[float] = None  # sum(phi_i) / v(N)
    
    # Não-cooperativo
    nash_equilibrium: Optional[Dict[str, Any]] = None  # estratégias de equilíbrio
    payoffs_at_equilibrium: Optional[Dict[str, float]] = None
    
    # Cournot
    cournot_quantities: Optional[Dict[str, float]] = None  # {firm_id: q_i*}
    market_price: Optional[float] = None
    total_welfare: Optional[float] = None
    firms_active: Optional[int] = None  # número de firmas com q_i* > 0
    
    # Metadados
    seed: int
    computation_time_ms: float
```

---

## 4. Cenários de Teste (Ground Truth Analítico)

### 4.1. Cenário 1: Shapley com 3 jogadores (jogo de custos compartilhados)

- $v(\emptyset) = 0$
- $v(\{1\}) = 10, v(\{2\}) = 15, v(\{3\}) = 20$
- $v(\{1,2\}) = 22, v(\{1,3\}) = 27, v(\{2,3\}) = 32$
- $v(\{1,2,3\}) = 40$
- **Shapley esperado:** $\phi_1 = 9.67, \phi_2 = 13.33, \phi_3 = 17.00$ (soma = 40)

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

#### **Cenário 3f: Oligopólio Grande (5 firmas simétricas)**
- $a = 100, b = 1, c_i = 20, n = 5$
- **Quantidades esperadas:** $q_i^* = 13.33$ para cada firma
- **Preço de mercado:** $P^* = 33.33$
- **Lucros:** $\pi_i = 177.78$ para cada firma
- **Firmas ativas:** 5
- **Validação:** Comportamento assintótico (preço → custo marginal quando $n \rightarrow \infty$)

### 4.4. Matriz de Cobertura dos Cenários de Cournot

| Cenário | n | Simetria | Corner Solution | Parâmetros | Propriedade Testada |
|---|---|---|---|---|---|
| 3a | 2 | ✅ | ❌ | baseline | Simetria básica |
| 3b | 2 | ❌ | ❌ | baseline | Assimetria de custos |
| 3c | 3 | ✅ | ❌ | baseline | Generalização para $n > 2$ |
| 3d | 2 | ❌ | ✅ | baseline | Corner solution |
| 3e | 2 | ✅ | ❌ | $a=200, b=2$ | Robustez a escala |
| 3f | 5 | ✅ | ❌ | baseline | Comportamento assintótico |

---

## 5. Riscos Identificados

| Risco | Severidade | Mitigação |
|---|---|---|
| Cálculo de Shapley tem complexidade $O(2^n)$ | Alta | Limitar a $n \leq 15$ jogadores; documentar limite |
| Nash misto pode não existir ou ser não-único | Média | Retornar todos os equilíbrios encontrados; flag de não-unicidade |
| Cournot corner solution requer truncamento | Média | Implementar $q_i^* = \max(0, q_i^*)$ e validar com Cenário 3d |
| `GameSpec` atual não tem campo `coalition_values` | Alta | Estender o contrato com campo opcional |
| Fórmula de Cournot assume linearidade | Média | Documentar premissa; validar com Cenários 3a-3f |

---

## 6. Rastreabilidade

| Decisão | Artefato de Origem | Artefato de Destino |
|---|---|---|
| Nome do motor: `GameTheoryEngine` | `R&D-FW-Proposal.md` (UC-04) | Este documento (seção 1.1) |
| Equações de Shapley, Nash, Cournot | Hao et al. (2026) | Este documento (seção 2) |
| Contrato `GameResult` | `R&D-UseCase.md` (UC-04) | Este documento (seção 3) |
| 6 cenários de Cournot | Ground truth analítico expandido | Este documento (seção 4.3) |
