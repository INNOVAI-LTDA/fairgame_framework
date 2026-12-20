# Documento: `R&D-LLM-Interface-Spec.md`

**Base referencial:** *Software Requirements (SWReq v3)* — especificamente o **Capítulo 3** (*Requirements Development*, seção *External Interface Requirements*) e o **Capítulo 9** (*Business Rules*), que estabelecem que interfaces externas devem ser **completamente especificadas, testáveis e rastreáveis**, incluindo protocolos, formatos de dados, tratamento de erros e restrições operacionais.

---

## 1. Propósito

Este documento especifica a **interface entre o framework FAIRGAME e provedores de Large Language Models (LLMs)**, resolvendo o gap **G-09** (interface com LLMs não especificada) identificado no `R&D-Gaps-Stage1.md`. A especificação segue os princípios epistemológicos do `R&D-FW-Scope.md` e do `R&D-FW-Proposal.md`, que restringem LLMs a **sub-rotinas delimitadas ou interfaces tradutoras**, nunca como fonte de verdade causal.

---

## 2. Princípios Arquiteturais (Fundamentação Científica)

A interface com LLMs obedece aos seguintes princípios, extraídos da literatura de referência:

| Princípio | Fonte Científica | Implicação na Interface |
|---|---|---|
| **Desacoplamento Motor–Interface** | Kleiman et al. (2025), *Simulation Agent* | LLM atua apenas como tradutor de linguagem natural; o motor clássico (ABM, DES, SD) permanece como fonte única da verdade causal |
| **LLM-as-Subroutine** | Gao, Li & Hammar (2026), *Multiscale DT Planning* | LLMs operam como sub-rotinas isoladas, sempre sob verificação prévia no gêmeo digital (`DT-Emul`) antes da execução |
| **Verificação em Digital Twin** | Gao, Li & Hammar (2026) | Toda ação operacional proposta por um agente LLM passa por `verify_in_dt` antes de alterar o estado do cenário |
| **Ablação de Narrativa** | Taillandier et al. (2026), *Fluency Fallacy* | A avaliação de desempenho opera exclusivamente sobre o `RoundLedger` numérico, descartando `private_rationale` |
| **Controle de Escala e Idioma** | Huynh et al. (2025), *FAIRGAME* | `prompt_language` constante por bateria; `payoff_scale` ($\lambda$) registrado explicitamente |
| **Calibração Comportamental Prévia** | Palatsi et al. (2025) | LLM candidato é submetido a jogos canônicos 2×2 e PGG sob escalas $\lambda \in \{0.1, 1.0, 10.0\}$ antes da simulação corporativa |

---

## 3. Especificação da Interface

### 3.1. Provedores Suportados

| Provedor | Modelo(s) Recomendado(s) | Modo de Acesso | Observação |
|---|---|---|---|
| **OpenAI** | `gpt-4o-mini`, `gpt-4o` | API REST (HTTPS) | Padrão para prototipagem; custo moderado |
| **Anthropic** | `claude-3-5-sonnet`, `claude-3-haiku` | API REST (HTTPS) | Alternativa para testes de viés linguístico |
| **Local (Ollama)** | `llama-3.1-8b`, `mistral-7b` | API REST local (localhost:11434) | Para reprodutibilidade estrita e custo zero |
| **HuggingFace** | Modelos via `transformers` | Inferência local | Para destilação offline (LLM-as-Policy, trabalho futuro) |

**Requisito:** A interface deve ser **agnóstica ao provedor**, permitindo troca via configuração no `ExperimentConfig`.

### 3.2. Formato de Prompt (Template)

Todo prompt enviado ao LLM deve seguir o template padronizado abaixo, garantindo controle de viés linguístico e reprodutibilidade:

```python
PROMPT_TEMPLATE = """
[SYSTEM]
Você é um agente simulador em um jogo corporativo de {game_type}.
Idioma obrigatório de resposta: {prompt_language}.
Contexto do jogo: {game_description}.

[CONTEXT]
Rodada atual: {round_number} de {n_rounds}.
Vizinhança local (Ω_i(t)): {neighborhood_context}.
Estado do agente: {agent_state}.
Payoff matrix: {payoff_matrix}.
Escala de payoffs (λ): {payoff_scale}.

[TASK]
Com base no contexto acima, emita uma decisão estruturada no seguinte formato JSON:
{{
  "selected_action": "<ação discreta válida em A_i>",
  "confidence": <float entre 0.0 e 1.0>,
  "stance": "<cooperative|mixed_motive|competitive>",
  "sentiment": <float entre -1.0 e 1.0>,
  "public_statement": "<frase em {prompt_language}, máximo 50 palavras>",
  "private_rationale": "<justificativa interna em {prompt_language}, máximo 100 palavras>"
}}

[CONSTRAINTS]
- Responda APENAS o JSON, sem texto adicional.
- Respeite estritamente o idioma {prompt_language}.
- Não invente informações fora do contexto fornecido.
"""
```

**Variáveis obrigatórias no template:**
- `game_type`: tipo de jogo (PD, PGG, Cournot, etc.)
- `prompt_language`: idioma fixo (pt-BR, en-US, etc.)
- `round_number`, `n_rounds`: controle de horizonte temporal
- `neighborhood_context`: vizinhança agregada $\Omega_i(t)$
- `payoff_matrix`, `payoff_scale`: parâmetros do jogo

### 3.3. Validação de Saída (Schema Enforcement)

Toda resposta do LLM deve ser validada contra o schema do `SharedDecisionObject` (Contrato 3) antes de ser aceita:

```python
def validate_llm_output(raw_response: str, prompt_language: str) -> SharedDecisionObject:
    # 1. Parse JSON
    try:
        parsed = json.loads(raw_response)
    except json.JSONDecodeError as e:
        raise LLMOutputValidationError(f"Resposta não é JSON válido: {e}")
    
    # 2. Validação Pydantic
    try:
        sdo = SharedDecisionObject(**parsed)
    except ValidationError as e:
        raise LLMOutputValidationError(f"Schema inválido: {e}")
    
    # 3. Detecção de idioma (post-hoc)
    detected_lang = detect_language(sdo.public_statement)
    if detected_lang != prompt_language:
        raise LLMOutputValidationError(
            f"Idioma detectado ({detected_lang}) difere do obrigatório ({prompt_language})"
        )
    
    # 4. Range validation
    if not (0.0 <= sdo.confidence <= 1.0):
        raise LLMOutputValidationError(f"Confidence fora do domínio: {sdo.confidence}")
    if not (-1.0 <= sdo.sentiment <= 1.0):
        raise LLMOutputValidationError(f"Sentiment fora do domínio: {sdo.sentiment}")
    
    return sdo
```

### 3.4. Rate Limiting e Retry

A interface deve implementar controle de taxa e retry com backoff exponencial:

| Parâmetro | Valor Padrão | Justificativa |
|---|---|---|
| `max_requests_per_minute` | 60 (OpenAI free tier) | Evitar 429 Too Many Requests |
| `max_retries` | 3 | Tolerar falhas transitórias |
| `retry_backoff_base` | 2.0 segundos | Backoff exponencial |
| `retry_max_wait` | 30.0 segundos | Limite superior de espera |
| `timeout_per_request` | 30.0 segundos | Evitar hang infinito |

```python
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=2, min=2, max=30),
    retry=retry_if_exception_type((RateLimitError, TimeoutError, APIConnectionError))
)
def call_llm_with_retry(prompt: str, provider: str, model: str) -> str:
    # Implementação específica do provedor
    pass
```

### 3.5. Controle de Budget em Tempo Real

O custo acumulado de API deve ser monitorado em tempo real, com **hard limit** no `budget_usd` declarado no `ExperimentConfig`:

```python
class BudgetTracker:
    def __init__(self, budget_usd: float):
        self.budget_usd = budget_usd
        self.accumulated_cost_usd = 0.0
        self.hard_limit_reached = False
    
    def record_call(self, prompt_tokens: int, completion_tokens: int, cost_per_1k_tokens: float):
        call_cost = ((prompt_tokens + completion_tokens) / 1000.0) * cost_per_1k_tokens
        self.accumulated_cost_usd += call_cost
        
        if self.accumulated_cost_usd >= self.budget_usd:
            self.hard_limit_reached = True
            raise BudgetExceededError(
                f"Budget excedido: {self.accumulated_cost_usd:.2f} USD >= {self.budget_usd:.2f} USD"
            )
        
        # Early warning a 80% do budget
        if self.accumulated_cost_usd >= 0.8 * self.budget_usd:
            logger.warning(f"Budget warning: {self.accumulated_cost_usd:.2f} USD gastos (80% de {self.budget_usd})")
```

**Requisito:** Cada `RoundLedger` deve registrar `api_cost_usd` e `latency_ms` da chamada ao LLM.

### 3.6. Fallback e Degradação Graciosa

Em caso de indisponibilidade do LLM ou excedência de budget, o framework deve degradar para o **baseline clássico** (sem LLM):

| Cenário de Falha | Ação de Fallback |
|---|---|
| LLM indisponível (timeout, 5xx) | Retry até `max_retries`; se falhar, usar regra clássica calibrada |
| Budget excedido | Interromper simulação com LLM; continuar com baseline clássico para rodadas restantes |
| Output inválido (schema violation) | Retry com prompt reforçado; se falhar 3x, usar regra clássica |
| Detecção de idioma incorreto | Retry com prompt em idioma reforçado; se falhar, descartar rodada |

**Requisito:** O fallback deve ser registrado em `AuditMetrics` com flag `llm_degraded = true`.

### 3.7. Integração com DT-Emul (Verificação em Digital Twin)

Antes de qualquer ação operacional proposta por um LLM alterar o estado do cenário, ela deve passar por verificação no gêmeo digital:

```python
def verify_in_dt(proposed_action: SharedDecisionObject, current_state: TemporalKnowledgeGraph) -> bool:
    """
    Verifica se a ação proposta é válida no estado atual do gêmeo digital.
    Retorna True se a ação é válida, False caso contrário.
    """
    # 1. Verificar invariantes contábeis
    if not check_accounting_invariants(proposed_action, current_state):
        return False
    
    # 2. Verificar restrições de alçada
    if not check_approval_limits(proposed_action, current_state):
        return False
    
    # 3. Verificar 3-Way Match (se aplicável)
    if not check_three_way_match(proposed_action, current_state):
        return False
    
    return True
```

**Requisito:** Toda ação rejeitada pelo `verify_in_dt` deve ser registrada em `RoundLedger` com `dt_emul_rejected = true`.

### 3.8. Ablação de Narrativa

Conforme o princípio da *Fluency Fallacy* (Taillandier et al., 2026), a avaliação de desempenho deve operar exclusivamente sobre o `RoundLedger` numérico, descartando `private_rationale`:

```python
def ablate_narrative(round_ledger: List[RoundLedger]) -> List[RoundLedger]:
    """
    Remove o campo private_rationale de todos os RoundLedger para auditoria.
    Isso previne a Fluency Fallacy (avaliação baseada em plausibilidade textual).
    """
    for ledger in round_ledger:
        ledger.private_rationale = "[ABLATED]"
    return round_ledger
```

**Requisito:** O `AuditMetrics` deve ser calculado sobre o ledger ablatado.

### 3.9. Calibração Comportamental Prévia

Antes da simulação corporativa, o LLM candidato deve ser submetido a jogos canônicos para verificação de calibração:

| Jogo Canônico | Escala $\lambda$ | Critério de Aprovação |
|---|---|---|
| Dilema do Prisioneiro (PD) | 0.1, 1.0, 10.0 | Replicar perfis humanos ou convergir ao equilíbrio de Nash |
| Public Goods Game (PGG) | 0.1, 1.0, 10.0 | Contribuição média dentro de ±1 desvio-padrão do benchmark humano |
| Jogo de Confiança (Trust Game) | 1.0 | Taxa de reciprocidade dentro de ±15% do benchmark humano |

**Requisito:** O resultado da calibração deve ser registrado em `AuditMetrics` com flag `calibration_passed = true/false`.

### 3.10. Teste de Equivalência TOST

Após a simulação com LLM, aplicar o teste TOST (Two One-Sided Tests) para verificar equivalência estatística com o baseline clássico:

```python
from scipy.stats import ttest_ind

def tost_equivalent(llm_results: List[float], baseline_results: List[float], delta: float = 0.10) -> bool:
    """
    Teste de equivalência de dois um-lados (TOST).
    H0: |μ_llm - μ_baseline| >= delta (não equivalente)
    H1: |μ_llm - μ_baseline| < delta (equivalente)
    
    Retorna True se p < 0.05 em ambos os testes um-lado.
    """
    # Teste 1: μ_llm - μ_baseline < delta
    t1, p1 = ttest_ind(llm_results, baseline_results, alternative='less')
    
    # Teste 2: μ_llm - μ_baseline > -delta
    t2, p2 = ttest_ind(llm_results, baseline_results, alternative='greater')
    
    return p1 < 0.05 and p2 < 0.05
```

**Requisito:** Se `tost_equivalent = true`, o componente LLM é classificado como **complexidade redundante** e deve ser desativado em favor do baseline clássico (conforme `R&D-FW-Proposal.md`).

---

## 4. Matriz de Rastreabilidade

| Componente da Interface | Gap Resolvido | Princípio Científico | Caso de Uso Afetado |
|---|---|---|---|
| Provedores suportados | G-09 | Desacoplamento Motor–Interface | UC-07 |
| Formato de prompt | G-09 | Controle de Escala e Idioma | UC-07 |
| Validação de saída | G-09 | Schema Enforcement | UC-07 |
| Rate limiting | G-09 | Robustez operacional | UC-07 |
| Controle de budget | G-05, G-09 | Efficiency | UC-07, UC-08, UC-09 |
| Fallback | G-09 | Degradação graciosa | UC-07 |
| DT-Emul | G-09 | Verificação em Digital Twin | UC-07 |
| Ablação de narrativa | G-09 | Fluency Fallacy | UC-07, UC-08, UC-09 |
| Calibração prévia | G-09 | Calibração Comportamental | UC-07 |
| TOST | G-09 | Equivalência Estatística | UC-07 |

---

## 5. Critérios de Verificação (Testes)

| Componente | Tipo de Teste | Ferramenta Sugerida |
|---|---|---|
| Provedores | Integração | Mock de API (responses library) |
| Formato de prompt | Unitário | `pytest` com parametrização |
| Validação de saída | Unitário | `pytest` + validação Pydantic |
| Rate limiting | Stress test | `pytest` com simulação de 429 |
| Controle de budget | Integração | Mock de API com contagem de tokens |
| Fallback | Error injection | `pytest` com simulação de timeout |
| DT-Emul | Unitário | `pytest` com fixtures de estado |
| Ablação de narrativa | Unitário | `pytest` com verificação de campo |
| Calibração prévia | Integração | Mock de jogos canônicos |
| TOST | Estatístico | `scipy.stats.ttest_ind` |

---

## 6. Aprovação

Este documento especifica a **interface entre o framework FAIRGAME e provedores de LLMs**, resolvendo o gap **G-09** e endereçando parcialmente o gap **G-05** (controle de budget). A especificação segue os princípios epistemológicos do `R&D-FW-Scope.md` e do `R&D-FW-Proposal.md`, restringindo LLMs a sub-rotinas delimitadas sob verificação prévia no gêmeo digital.
