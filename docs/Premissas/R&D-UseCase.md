# Casos de Uso do Framework de Experimentação (EDT + Teoria dos Jogos)

A definição do contrato de dados estabelece como informações corporativas e parâmetros experimentais transitam entre módulos, mas a validação prática do laboratório no Google Colab exige especificar **como** esses contratos são acionados em cenários reais de modelagem e análise. Este relatório apresenta o catálogo inicial de casos de uso do framework, cobrindo sistematicamente todo o espectro de paradigmas de *Enterprise Digital Twins* (EDTs) — dos modelos determinísticos baseados em regras até arquiteturas híbridas multiagentes com *Active Inference*, Aprendizado por Reforço Multiagente (MARL) e *Large Language Models* (LLMs). Além das modelagens, o documento detalha como o usuário ou cliente configura simulações *what-if* e visualiza o impacto causal das decisões sobre os indicadores financeiros e operacionais da empresa, encerrando com um diagrama de sequência ponta a ponta que ilustra a execução completa no framework.

---

## 1. Matriz de Cobertura das Modelagens de EDT

De acordo com a taxonomia compilada para Digital Twins Corporativos, a escolha do motor de modelagem deve obedecer a uma progressão disciplinada de complexidade: inicia-se por núcleos transparentes e auditáveis antes de avançar para agentes autônomos ou redes generativas, evitando a introdução de complexidade não justificada. Cada paradigma suportado pelo framework opera sobre o mesmo `TemporalKnowledgeGraph` ($\mathcal{G}_t$) e reporta resultados sob o mesmo `ImpactKnowledgeGraph`, permitindo comparar abordagens distintas em condições controladas.

A Tabela 1 mapeia os nove casos de uso do catálogo aos seus respectivos paradigmas de modelagem, classes do contrato de dados e referências metodológicas.

| Código | Caso de Uso | Paradigma de Modelagem EDT | Motor / Classe Principal | Referência Metodológica |
| :--- | :--- | :--- | :--- | :--- |
| **UC-01** | Auditoria de Alçadas e Conformidade Operacional | Determinístico (Regras) + Lógica *Fuzzy* | `RuleFuzzyEngine` | *HySecTwin* (Holmes et al., 2026) |
| **UC-02** | Projeção Probabilística de Prazos e Riscos Financeiros | Atualização Bayesiana + Monte Carlo | `SimulationRunner` (`run_monte_carlo`) | *Bayesian-Monte Carlo* (Khoshkonesh et al., 2026) |
| **UC-03** | Simulação Agregada de Fluxos de Processo (*As-Is*) | *Process Mining* + *System Dynamics* (PMSD) | `TemporalKnowledgeGraph` + Fluxos | *PMSD* (Pourbafrani & van der Aalst, 2020); *Involving before Evolving* (Fiter et al., 2026) |
| **UC-04** | Rateio Cooperativo de Ganhos e Equilíbrio de Mercado | Teoria dos Jogos Clássica & Cooperativa | `GameSpec` (`Shapley`, `Cournot`, `PGG`) | *Hao et al. (2026)*; *MARL/RAO* (Shapley) |
| **UC-05** | Decisão Descentralizada sob Incerteza e *Concept Drift* | *Active Inference* (POMDP) + *Streaming ML* | `ActiveInferenceEngine` | *Mancinelli et al. (2026)* |
| **UC-06** | Alocação Dinâmica de Recursos em Rede Corporativa | MARL / Dec-POMDP (CTDE e DTDE) | `DecisionEngine` (`marl`) | *MARL for RAO* (arXiv:2504.21048) |
| **UC-07** | Simulação Híbrida em Rede com Calibração e Auditoria | Híbrido (ABM/DT Clássico + Agentes LLM) | `LLMAgentEngine` + `AuditMetrics` | *AgoraSim* (Chen, 2026); *NetworkGames* (Qiu, 2025); *FAIRGAME* (Huynh et al., 2025); *Multiscale DT* (Gao et al., 2026) |
| **UC-08** | Parametrização de Cenário *What-If* Financeiro e Projeção em Faixas | Simulação Contrafactual de Portfólio | `ScenarioLever` + `ImpactEdge` | *Value OS*; Protótipo de Cenários (*As-Is* vs. *To-Be*) |
| **UC-09** | Simulação *What-If* Topológica e Visualização no Grafo de Impacto | Intervenção em Rede + Sensibilidade de *Payoff* | `TemporalKnowledgeGraph` + `ImpactKnowledgeGraph` | *NetworkGames*; *FAIRGAME*; *Alympics* (Mao et al., 2023) |

Os casos de uso a seguir detalham o funcionamento operacional de cada uma dessas abordagens, especificando atores, entradas contratuais, dinâmica de execução e saídas esperadas.

---

## 2. Casos de Uso das Modelagens de Enterprise Digital Twin (UC-01 a UC-07)

Esta seção cobre todas as modelagens suportadas pelo framework para representar o comportamento estrutural, estocástico e estratégico da organização no laboratório de experimentos.

### UC-01: Auditoria de Alçadas e Conformidade Operacional (Determinístico + *Fuzzy*)

Este caso de uso endereça a camada fundamental de governança da EDT, inspirada no framework *HySecTwin* (Holmes et al., 2026), combinando inferência determinística baseada em regras explícitas (*if/else*) com raciocínio *fuzzy* sobre o modelo semântico de conhecimento.

* **Atores:** Analista de Governança / Controller e `RuleFuzzyEngine`.
* **Pré-condições:** `EnterpriseInput` validado com políticas `PolicyRule` (`approval_limit` e `fuzzy_threshold` $\theta \in [0, 1]$) e `TemporalKnowledgeGraph` ($\mathcal{G}_t$) assimilado.
* **Fluxo Principal:**
  1. O motor lê os estados dinâmicos dos nós `Passo` e `Processo` (volumes mensais, custos diretos e horas alocadas).
  2. As regras determinísticas avaliam violações rígidas de alçada financeira (`monthly_cost > approval_limit`).
  3. Em paralelo, funções de pertinência *fuzzy* calculam graus de risco contínuos (por exemplo, sobrecarga de horas ou desvio de custo próximo ao limite) e disparam alertas quando superam `fuzzy_threshold`.
  4. Cada decisão é encapsulada em um `SharedDecisionObject` com `selected_action` discreta (por exemplo, `APPROVE`, `ESCALATE`, `BLOCK`) e latência sub-milissegundo.
* **Saída e Impacto:** Lista auditável e totalmente interpretável de gargalos de conformidade sem uso de modelos caixa-preta, alimentando os indicadores de risco operacional no `ImpactKnowledgeGraph`.

### UC-02: Projeção Probabilística de Prazos e Riscos Financeiros (Bayesiano + Monte Carlo)

Substituindo estimativas pontuais frágeis por distribuições de probabilidade, este caso de uso aplica a metodologia *Bayesian-Monte Carlo* (Khoshkonesh et al., 2026) ao grafo de atividades da empresa.

* **Atores:** Engenheiro de Dados / CFO e `SimulationRunner`.
* **Pré-condições:** Nós do grafo `Processo` e `Passo` populados com parâmetros estocásticos iniciais `dist_params` $= (\mu_i, \sigma_i)$ e histórico recente para calibração retrospectiva (*backtesting*).
* **Fluxo Principal:**
  1. Quando novas observações operacionais chegam ao grafo, o módulo realiza atualização recursiva bayesiana (estimativa MAP) sobre $(\mu_i, \sigma_i)$.
  2. O `SimulationRunner` executa `run_monte_carlo(mc_iterations=10000)` propagando as distribuições lognormais ao longo das dependências do grafo organizacional.
  3. O motor calcula o índice de criticidade de cada atividade e a probabilidade de estouro de prazo ou orçamento.
* **Saída e Impacto:** Projeções consolidadas em faixas estatísticas (**P10**, **P50**, **P90**) gravadas em `ImpactEdge.delta_p10_p50_p90`, permitindo que a empresa avalie o risco real antes de aprovar investimentos.

### UC-03: Simulação Agregada de Fluxos de Processo (*Process Mining* + *System Dynamics*)

Seguindo os princípios de *PMSD* (Pourbafrani & van der Aalst, 2020) e da engenharia enxuta *Involving before Evolving* (Fiter et al., 2026), este caso de uso modela departamentos como Finanças ou Compras em nível agregado, sem exigir a instanciação individual de centenas de agentes.

* **Atores:** Especialista de Processos e `TemporalKnowledgeGraph`.
* **Pré-condições:** Logs ou séries mensais de `ProcessStepInput` (`monthly_volume`, `team_hours`, `monthly_cost`) vinculados às entidades `Processo` e `Sistema`.
* **Fluxo Principal:**
  1. Os dados históricos de entrada são convertidos em variáveis agregadas de estoque (fila de pedidos, faturas em aberto), taxas de fluxo (vazão mensal) e atrasos estruturais.
  2. O protótipo enxuto simula a dinâmica temporal do departamento escolhido ao longo de `horizon_months`, identificando acúmulo de filas e pontos de saturação de capacidade da equipe.
  3. O comportamento agregado serve de *baseline* rápido para validar hipóteses com os *stakeholders* antes de evoluir para uma ontologia federada completa.
* **Saída e Impacto:** Curvas temporais de vazão, custo unitário e capacidade ociosa ou saturada por processo, orientando onde intervenções geram maior alavancagem.

### UC-04: Rateio Cooperativo de Ganhos e Equilíbrio de Mercado (Teoria dos Jogos Clássica)

Este caso de uso aplica os quatro pilares formais sistematizados por Hao et al. (2026) — **Jogadores, Estratégias, *Payoffs* e Informação** — para resolver conflitos de alocação entre departamentos ou simular competição estratégica sem agentes generativos.

* **Atores:** Pesquisador / Gestor Estratégico e `GameSpec`.
* **Pré-condições:** `GameSpec` configurado com `game_type` (`Shapley`, `Cournot`, `PGG` ou jogos de matriz 2×2), `interaction_mode` (`cooperative`, `competitive` ou `mixed_motive`) e `payoff_matrix`.
* **Fluxo Principal:**
  1. Em cenários **cooperativos** (como compartilhamento de infraestrutura ou iniciativas transversais), o método `compute_shapley(coalition_values)` calcula a contribuição marginal justa de cada área ou projeto, garantindo que $\sum \phi_i$ corresponda ao ganho total da coalizão.
  2. Em cenários **não cooperativos ou de motivo misto**, cada `AgentProfile` (`engine_type = "rule_based"`) pondera seu ganho privado versus o coletivo por meio de `alpha_self_interest` ($\alpha_i \in [0, 1]$), convergindo para equilíbrios analíticos (como o equilíbrio de Nash ou de Cournot).
* **Saída e Impacto:** Atribuição justa de ROI em `ImpactEdge.shapley_attribution` e previsão analítica de equilíbrio, que também serve como *baseline* de referência para auditar modelos baseados em IA.

### UC-05: Decisão Descentralizada sob Incerteza e *Concept Drift* (*Active Inference* + *Streaming ML*)

Baseado na arquitetura de Mancinelli et al. (2026), este caso de uso modela unidades de negócio ou filiais como agentes descentralizados de *Active Inference* (AIF) operando em ambientes parcialmente observáveis e não estacionários.

* **Atores:** `ActiveInferenceEngine` e `SimulationRunner`.
* **Pré-condições:** `AgentProfile` configurado com `engine_type = "active_inference"` e `aif_matrices` contendo as distribuições categóricas **A** (verossimilhança de observação $p(O_t | D_t)$), **B** (transição $p(D_{t+1} | D_t, u_t)$), **C** (preferências a priori) e **D** (estado inicial).
* **Fluxo Principal:**
  1. A cada rodada $t$, o agente recebe uma observação ruidosa do ambiente corporativo e atualiza suas crenças sobre o estado latente $D_t$ minimizando a Energia Livre Variacional (*VFE*), incluindo inferência contextual para detectar mudanças de regime (por exemplo, queda abrupta de demanda).
  2. O módulo de *Streaming Machine Learning* (`streaming_ml_srp`, baseado em *Streaming Random Patches*) atualiza continuamente as preferências **C**$(t)$ diante de *concept drift*.
  3. O agente seleciona a política que minimiza a Energia Livre Esperada (*EFE*), equilibrando automaticamente ações pragmáticas (lucro/custo) e ações epistêmicas (investigar ou auditar um indicador incerto antes de decidir).
* **Saída e Impacto:** Sequência de decisões descentralizadas registradas no `RoundLedger` com rastreamento explícito do estado epistêmico e adaptação contínua sem necessidade de retreinamento em lote.

### UC-06: Alocação Dinâmica de Recursos em Rede Corporativa (MARL / Dec-POMDP)

Inspirado na taxonomia de *Multi-Agent Reinforcement Learning for Resource Allocation Optimization* (arXiv:2504.21048), este caso de uso otimiza a distribuição dinâmica de recursos compartilhados (orçamento de nuvem, capacidade de atendimento, estoque) sob observabilidade parcial.

* **Atores:** `DecisionEngine` (`engine_type = "marl"`) e `SimulationRunner`.
* **Pré-condições:** Ambiente formulado como um Dec-POMDP $\langle S, \{A_i\}, T, r, \{O_i\}, \mathcal{O}, N, \gamma \rangle$, com definição do paradigma de treinamento: **CTDE** (treinamento centralizado com execução descentralizada) ou **DTDE** (totalmente descentralizado para preservar privacidade entre áreas).
* **Fluxo Principal:**
  1. Cada agente recebe apenas sua observação local $o_i$ a partir do nó correspondente no `TemporalKnowledgeGraph`.
  2. A política treinada mapeia a observação local para uma ação de alocação $a_i$ e retorna o `SharedDecisionObject`.
  3. O ambiente calcula a transição conjunta e a recompensa global ou decomposta, prevenindo gargalos e sobrecarga simultânea de recursos compartilhados.
* **Saída e Impacto:** Políticas adaptativas de alocação em tempo real registradas no `RoundLedger`, superando métodos estáticos quando a demanda oscila rapidamente.

### UC-07: Simulação Híbrida em Rede com Calibração e Auditoria Anti-Complexidade (ABM + LLMs)

Este caso de uso integra as contribuições de *AgoraSim* (Chen, 2026), *NetworkGames* (Qiu, 2025), *FAIRGAME* (Huynh et al., 2025), Palatsi et al. (2025) e *Multiscale DT Planning* (Gao, Li & Hammar, 2026) para incorporar agentes LLM de forma segura, calibrada e auditável.

* **Atores:** Pesquisador / Arquiteto de IA, `LLMAgentEngine`, `SimulationRunner` e `ImpactKnowledgeGraph`.
* **Pré-condições:** `ExperimentConfig` com `n_rounds > 25`, `seed` fixada, `prompt_language` explícito e `budget_usd` definido; grafo $\mathcal{G}_t$ com nós `is_hub = true` identificados nos 10% de maior grau.
* **Fluxo Principal:**
  1. **Calibração Comportamental Prévia:** Antes da simulação corporativa, o LLM candidato é submetido a jogos canônicos 2×2 e *Public Goods Games* sob escalas $\lambda \in \{0.1, 1.0, 10.0\}$ para verificar se replica perfis humanos ou converge ao equilíbrio de Nash (Palatsi et al., 2025) e se apresenta vieses linguísticos (Huynh et al., 2025).
  2. **Execução Híbrida em Rede:** Agentes LLM com perfis discretos (`personality_code`, como taxonomia MBTI) e agentes clássicos interagem em rodadas discretas, agregando o contexto local da vizinhança $\Omega_i(t)$ no grafo e emitindo o `SharedDecisionObject`.
  3. **Verificação em Digital Twin (`DT-Emul`):** Toda ação operacional proposta por um agente LLM passa por `verify_in_dt` antes de alterar o estado do cenário, bloqueando ações inválidas (Gao, Li & Hammar, 2026).
  4. **Auditoria Anti-Complexidade:** Ao final, `AuditMetrics` executa ablação de narrativa (ignorando `private_rationale`), classifica intenções estratégicas (`ALLC`, `ALLD`, `TFT`, `WSLS`) com limiar de confiança $\ge 0.9$ e aplica o teste de equivalência **TOST** (`tost_equivalent`) contra o *baseline* sem LLM.
* **Saída e Impacto:** Se o agente LLM for estatisticamente equivalente ao modelo clássico (`tost_equivalent = true`), ele é descartado por ser complexidade redundante; caso contrário, seus ganhos líquidos são validados com controle estrito de custo (`api_cost_usd`) e latência.

---

## 3. Casos de Uso de Simulação *What-If* e Visualização de Impactos (UC-08 e UC-09)

Além de executar os motores de modelagem, o propósito central do framework para o cliente é permitir a exploração interativa de cenários **what-if** e tornar visível como cada decisão altera os indicadores reais da empresa. Os dois casos de uso abaixo detalham esse fluxo de experimentação contrafactual.

### UC-08: Definição de Cenários *What-If* Financeiro-Operacionais e Projeção em Faixas

Este caso de uso traduz a lógica de decisão executiva do *Value OS* e do protótipo de cenários (*As-Is* vs. *To-Be*) para o motor experimental do framework, permitindo ao gestor testar alavancas de investimento e visualizar o efeito no caixa.

* **Atores:** Usuário Executivo (CFO / Controller / Diretor) ou Advisor Sênior.
* **Pré-condições:** Grafo *As-Is* ($\mathcal{G}_t$) assimilado com `ProcessStepInput` (custos, volumes, horas) e `KPIIndicator` *baseline* vinculados a evidências (`evidence_id`).
* **Como o usuário determina o cenário *what-if*:**
  1. O usuário seleciona um processo alvo ligado ao caixa (por exemplo, Compras ou Cobrança) ou o portfólio completo.
  2. Instancia um `ScenarioLever` ajustando três alavancas explícitas: `initiative_budget` (orçamento investido), `deploy_months` (prazo de implantação em meses até o ritmo pleno) e `adoption_rate` (parcela das áreas que efetivamente adota a solução, $\in [0, 1]$).
  3. O `SimulationRunner` executa `fork_counterfactual(ScenarioLever)`, criando uma cópia isolada $\mathcal{G}_t'$ sem contaminar o estado *As-Is*, e roda tanto o cenário base quanto o contrafactual com a mesma `seed` e `mc_iterations = 10000`.
* **Como o usuário visualiza os impactos nos dados da empresa:**
  1. O `ImpactKnowledgeGraph` calcula os deltas entre $\mathcal{G}_{t+H}'$ e $\mathcal{G}_{t+H}$, gerando arestas `ImpactEdge` que ligam a alavanca simulada diretamente a cada `KPIIndicator` de entrada.
  2. Os resultados são apresentados em **faixas de incerteza (P10, P50, P90)** ao longo de 18 meses (`horizon_months`): curva de caixa acumulado mês a mês, faixa do mês em que o acumulado vira positivo (`payback_month_range`), caixa acumulado final e ROI sobre o investido.
  3. Um *Agente Advisor* sintetiza a explicação executiva ancorada exclusivamente nos números do `RoundLedger` e nas evidências de entrada, apoiando a decisão racional de **Continuar, Alterar ou Parar** o projeto.

### UC-09: Simulação *What-If* Topológica e Comportamental no Grafo Corporativo

Enquanto o UC-08 varia alavancas financeiras agregadas, este caso de uso permite ao usuário testar intervenções estruturais e estratégicas diretamente sobre a rede de atores e processos da empresa, revelando efeitos sistêmicos invisíveis em planilhas lineares.

* **Atores:** Arquiteto Organizacional / Pesquisador de Simulação.
* **Pré-condições:** `TemporalKnowledgeGraph` com arestas `INTERACTS` e `GOVERNS` mapeadas, nós centrais sinalizados (`is_hub = true`) e `GameSpec` configurado.
* **Como o usuário determina o cenário *what-if*:**
  1. **Intervenção em *Hubs* (*Hub Determinism*):** O usuário cria um *fork* alterando a política de decisão ou o perfil (`personality_code` ou `alpha_self_interest`) apenas dos 10% de nós mais conectados (`is_hub = true`), simulando, por exemplo, uma mudança de incentivo na liderança de uma área-chave (Qiu, 2025).
  2. **Perturbação Topológica (*Paradoxo da Conectividade*):** O usuário adiciona ou remove atalhos de comunicação entre áreas no grafo para testar se maior conectividade acelera a coordenação ou propaga comportamentos oportunistas (*vectors of exploitation*).
  3. **Teste de Sensibilidade de Incentivos:** O usuário varia `payoff_scale` ($\lambda$) ou o multiplicador de sinergia `pgg_synergy_r` para observar em que patamar de incentivo a cooperação entre departamentos se sustenta por mais de 25 rodadas.
* **Como o usuário visualiza os impactos nos dados da empresa:**
  1. O `ImpactKnowledgeGraph` projeta um subgrafo de impacto destacando quais `KPIIndicator` (custo operacional, tempo de ciclo, taxa de retrabalho) sofreram variação significativa (`delta_p10_p50_p90`) em decorrência da intervenção no nó *hub*.
  2. A atribuição via **Valor de Shapley** (`shapley_attribution`) exibe quanto da melhoria ou degradação global foi causada por cada área ou atalho alterado, enquanto os gráficos de trajetória do `RoundLedger` mostram a evolução da taxa de cooperação e da distância $W_1$ de Wasserstein ao longo das rodadas.

---

## 4. Diagrama de Sequência da Execução Completa (Mermaid)

Para ilustrar como todos os componentes do contrato de dados interagem em um experimento completo — desde a entrada dos dados da empresa e a definição de um cenário *what-if* até a execução híbrida com verificação em Digital Twin, auditoria estatística e entrega do grafo de impacto —, o diagrama de sequência abaixo consolida o fluxo ponta a ponta no framework.

```mermaid
sequenceDiagram
    autonumber
    actor User as Usuário / Cliente
    participant Input as EnterpriseInput e ExperimentConfig
    participant TKG as TemporalKnowledgeGraph Gt
    participant Sim as SimulationRunner
    participant Game as GameSpec e DecisionEngine
    participant DT as DT-Emul Verificador
    participant Ledger as RoundLedger
    participant Impact as ImpactKnowledgeGraph

    User->>Input: Fornece dados As-Is (custos, volumes, KPIs) + ScenarioLever (what-if) + seed
    Input->>Input: validate_accounting_invariants()
    Input->>TKG: assimilate(EnterpriseInput)
    TKG->>TKG: Mapeia 8 entidades e marca is_hub (top 10%)

    Note over TKG,Sim: Fase 1 - Baseline Determinístico-Probabilístico
    Sim->>TKG: Lê parâmetros (mu_i, sigma_i) e regras fuzzy
    Sim->>Sim: run_monte_carlo(N=10000) + backtesting
    Sim-->>Ledger: Grava faixa baseline (P10, P50, P90)

    Note over TKG,Ledger: Fase 2 - Fork Contrafactual (What-If) e Loop Estratégico
    User->>Sim: Dispara cenário To-Be (orçamento, prazo, adoção ou intervenção em hub)
    Sim->>TKG: fork_counterfactual(ScenarioLever) -> Gt_cf

    loop Rodada t = 1 até T (T > 25)
        Sim->>TKG: get_neighbor_context(node_id, t) -> Omega_i(t)
        Sim->>Game: decide(context, GameSpec)
        Game-->>Sim: Retorna SharedDecisionObject (selected_action, stance, rationale)
        Sim->>DT: verify_in_dt(selected_action)
        alt Ação válida no Digital Twin
            DT-->>Sim: dt_emul_verified = true
            Sim->>Game: compute_payoffs(actions)
            Sim->>TKG: Atualiza dynamic_state em Gt_cf
        else Ação inválida ou violação de alçada
            DT-->>Sim: dt_emul_verified = false (bloqueio ou custo infinito)
        end
        Sim->>Ledger: Registra (round_t, action, payoff_realized, api_cost_usd, latency_ms)
        Sim->>Sim: Verifica teto budget_usd
    end

    Note over Ledger,Impact: Fase 3 - Consolidação, Auditoria e Visualização de Impacto
    Ledger->>Impact: Consolida trajetórias As-Is vs To-Be
    Impact->>Game: compute_shapley(coalition_values)
    Impact->>Impact: run_tost_equivalence(baseline, llm) + ablação de narrativa
    Impact->>Impact: Gera ImpactEdge (delta_p10_p50_p90, payback, shapley_attribution)
    Impact-->>User: Exibe Grafo de Impacto sobre KPIs, faixas em 18 meses e métricas de auditoria
```

Esse fluxo sequencial assegura que nenhuma hipótese *what-if* seja aceita sem passar primeiro pelo *baseline* probabilístico, pela verificação operacional no Digital Twin e pela auditoria estatística contra modelos clássicos.

---

## 5. Critérios de Seleção de Modelagem no Laboratório

Ao estruturar novos experimentos no Google Colab, a escolha entre os casos de uso **UC-01** a **UC-07** deve seguir um critério pragmático guiado pelo problema de negócio e pela evidência empírica das fontes:

1. **Quando parar no UC-01, UC-02 ou UC-03:** Se a pergunta do cliente envolve apenas conformidade de alçadas, projeção de caixa em faixas (P10/P50/P90) ou gargalos agregados de capacidade em um único departamento (como Compras ou Cobrança), os motores determinístico-*fuzzy*, *Bayesian-Monte Carlo* e *PMSD* resolvem o problema com custo computacional mínimo e transparência total.
2. **Quando acionar UC-04, UC-05 ou UC-06:** Quando a decisão envolve conflito de incentivos entre áreas, rateio de investimentos compartilhados (Valor de Shapley), ambientes com *concept drift* (*Active Inference* + *Streaming ML*) ou alocação descentralizada sob observabilidade parcial (MARL), a camada de Teoria dos Jogos matemática deve ser ativada antes de qualquer agente generativo.
3. **Quando justificar o UC-07:** O uso de agentes LLM em rede só deve ser promovido após passar pela calibração comportamental prévia e demonstrar ganho real no teste de equivalência **TOST** frente ao *baseline* clássico, garantindo que o custo adicional de API (`budget_usd`) se traduza em valor analítico mensurável nos cenários *what-if* (**UC-08** e **UC-09**).
