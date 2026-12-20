# Contrato de Dados Inicial do Framework de Experimentação (EDT + Teoria dos Jogos)

A construção de um laboratório reprodutível de experimentos para *Enterprise Digital Twins* (EDTs) com Teoria dos Jogos exige que a troca de informações entre módulos ocorra por meio de contratos explícitos, tipados e auditáveis. Seguindo o princípio de separação entre **especificação declarativa** e **execução procedural** adotado em plataformas como *FAIRGAME* (Huynh et al., 2025) e *NetworkGames* (Qiu, 2025), este relatório estabelece a primeira versão do contrato de dados do framework. O documento organiza o ciclo completo — do *input* corporativo bruto até o grafo de impacto pós-simulação — por meio de um dicionário de dados detalhado, um diagrama de classes e um diagrama entidade-relacionamento em código Mermaid, servindo de especificação base para a implementação em Google Colab.

---

## 1. Visão Arquitetural do Fluxo de Dados e Contratos

O framework estrutura-se em cinco camadas sequenciais de dados, concebidas para garantir que modelos determinísticos, probabilísticos, de Teoria dos Jogos e agentes baseados em *Large Language Models* (LLMs) operem sobre a mesma base factual e produzam saídas comparáveis. Conforme sistematizado em *AgoraSim* (Chen, 2026) e nos modelos de referência de EDT, a padronização dos esquemas de entrada e decisão impede a chamada *Fluency Fallacy* — garantindo que toda avaliação seja feita sobre registros numéricos e ações discretas (*ledgers*), e não sobre justificativas textuais.

A Tabela 1 sintetiza os cinco contratos de dados que compõem o pipeline experimental, explicitando sua responsabilidade funcional, o formato de intercâmbio esperado e a fundamentação metodológica na literatura.

| Ordem | Contrato / Módulo | Papel no Pipeline Experimental | Formato Base | Referência Metodológica Principal |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Input Corporativo & Configuração** (`EnterpriseInput` + `ExperimentConfig`) | Captura os dados mínimos da empresa (custos, volumes, horas, alçadas e indicadores) e os controles de reprodutibilidade do experimento. | JSON / YAML | *Value OS*, *FAIRGAME* (Huynh et al., 2025), *NetworkGames* (Qiu, 2025) |
| **2** | **Grafo de Conhecimento Temporal** (`TemporalKnowledgeGraph` $\mathcal{G}_t$) | Assimila o *input* bruto em 8 entidades tipadas com carimbo temporal, separando atributos estáticos de estados dinâmicos e parâmetros estocásticos. | Grafo em memória / JSON-LD | *Digital Twin Enterprise*, *Bayesian–Monte Carlo*, *HySecTwin* |
| **3** | **Contrato de Modelos e Jogos** (`GameSpec` + `SharedDecisionObject`) | Parametriza os 4 pilares da Teoria dos Jogos (jogadores, estratégias, *payoffs* e informação) e padroniza a interface de saída de qualquer agente ou regra. | Objetos tipados / Python | *Hao et al. (2026)*, *AgoraSim*, *Active Inference* (Mancinelli et al., 2026) |
| **4** | **Simulador Contrafactual e Ledger** (`SimulationRunner` + `RoundLedger`) | Executa *forks* de cenário ($\mathcal{G}_t \rightarrow \mathcal{G}_t'$) em horizonte discreto, registrando ações, crenças, emulação, latência e custo (`budget_usd`). | Log tabular / JSONL | *Alympics* (Mao et al., 2023), *Multiscale DT* (Gao et al., 2026) |
| **5** | **Grafo de Impacto Pós-Simulação** (`ImpactKnowledgeGraph`) | Consolida deltas entre cenários *As-Is* e *To-Be*, atribuição via Valor de Shapley e métricas de auditoria (TOST, Wasserstein-1, *DHI*) sobre os KPIs. | Grafo / Relatório estruturado | *Hady et al. (2025)*, *Palatsi et al. (2025)*, *Value OS* |

A partir dessa organização em cinco estágios, o dicionário de dados a seguir detalha cada entidade, seus atributos, tipos e restrições operacionais.

---

## 2. Dicionário de Dados do Framework

Para viabilizar a validação automática de esquemas antes da execução no Google Colab (por exemplo, implementando as estruturas em *Pydantic* ou *dataclasses* tipadas em Python), cada campo do framework é especificado com tipo primitivo ou composto, domínio de valores permitidos, obrigatoriedade e vínculo com o módulo consumidor. A Tabela 2 apresenta o dicionário de dados consolidado dos cinco contratos.

| Bloco | Entidade / Classe | Campo | Tipo | Domínio / Restrições | Obrigatório | Descrição e Papel no Pipeline |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Input** | `EnterpriseInput` | `org_id` | `string` | UUID ou slug único | Sim | Identificador da organização analisada no estado *As-Is*. |
| **1. Input** | `EnterpriseInput` | `horizon_months` | `int` | $\ge 1$ (padrão: `18`) | Sim | Horizonte financeiro de projeção de caixa e ROI. |
| **1. Input** | `ProcessStepInput` | `step_id` | `string` | Único por processo | Sim | Identificador de um passo operacional ligado a processo e capacidade. |
| **1. Input** | `ProcessStepInput` | `actor_id` | `string` | FK para `ActorNode` | Sim | Ator humano ou sistema responsável pela execução do passo. |
| **1. Input** | `ProcessStepInput` | `system_id` | `string` | FK para `SystemNode` | Sim | Sistema corporativo (ERP, CRM, planilha) que suporta o passo. |
| **1. Input** | `ProcessStepInput` | `monthly_volume` | `float` | $\ge 0$ | Sim | Volume mensal de transações ou execuções do passo. |
| **1. Input** | `ProcessStepInput` | `monthly_cost` | `float` | $\ge 0$ (moeda base) | Sim | Custo mensal direto (licenças, nuvem, operação) alocado ao passo. |
| **1. Input** | `ProcessStepInput` | `team_hours` | `float` | $\ge 0$ | Sim | Horas mensais da equipe alocadas ao passo. |
| **1. Input** | `PolicyRule` | `policy_id` | `string` | Único | Sim | Identificador de política de governança ou regra de alçada. |
| **1. Input** | `PolicyRule` | `approval_limit` | `float` | $\ge 0$ | Não | Limite financeiro de alçada antes de escalonamento hierárquico. |
| **1. Input** | `PolicyRule` | `fuzzy_threshold` | `float` | $\theta \in [0, 1]$ | Não | Limiar de pertinência *fuzzy* para disparo de alerta (*HySecTwin*). |
| **1. Input** | `KPIIndicator` | `kpi_id` | `string` | Único | Sim | Identificador do indicador corporativo monitorado (*baseline* vs. *To-Be*). |
| **1. Input** | `KPIIndicator` | `baseline_value` | `float` | Real | Sim | Valor atual medido no estado *As-Is*, sustentado por `evidence_id`. |
| **1. Input** | `KPIIndicator` | `target_value` | `float` | Real | Não | Meta de referência esperada após intervenção. |
| **1. Input** | `KPIIndicator` | `evidence_id` | `string` | Referência documental | Sim | Identificador da evidência (relatório, log ou entrevista) que sustenta o valor. |
| **1. Config** | `ExperimentConfig` | `experiment_id` | `string` | UUID | Sim | Identificador único da bateria experimental. |
| **1. Config** | `ExperimentConfig` | `seed` | `int` | $\ge 0$ | Sim | Semente aleatória determinística para reprodutibilidade (*NetworkGames*). |
| **1. Config** | `ExperimentConfig` | `n_rounds` | `int` | $> 25$ para jogos iterados | Sim | Número de rodadas discretas $T$ da simulação estratégica. |
| **1. Config** | `ExperimentConfig` | `mc_iterations` | `int` | Padrão: `10000` | Sim | Número de iterações $N$ do motor de Monte Carlo. |
| **1. Config** | `ExperimentConfig` | `prompt_language` | `string` | ISO 639-1 (`pt`, `en`, `vn`) | Sim | Idioma fixo dos *templates* de *prompt* para controlar viés linguístico. |
| **1. Config** | `ExperimentConfig` | `budget_usd` | `float` | $> 0$ | Sim | Teto financeiro de chamadas de API LLM por experimento (*AgoraSim*). |
| **1. Config** | `ScenarioLever` | `scenario_id` | `string` | `as_is` ou `to_be_*` | Sim | Identificador do ramo contrafactual analisado. |
| **1. Config** | `ScenarioLever` | `initiative_budget` | `float` | $\ge 0$ | Sim | Orçamento investido na iniciativa simulada (*To-Be*). |
| **1. Config** | `ScenarioLever` | `deploy_months` | `int` | $\ge 0$ | Sim | Prazo de implantação em meses até o início da captura de valor. |
| **1. Config** | `ScenarioLever` | `adoption_rate` | `float` | $[0, 1]$ | Sim | Taxa esperada de adoção pelas áreas impactadas. |
| **2. Grafo** | `GraphNode` | `node_id` | `string` | Único em $\mathcal{G}_t$ | Sim | Identificador do nó no Grafo de Conhecimento Temporal. |
| **2. Grafo** | `GraphNode` | `entity_type` | `enum` | `Capacidade`, `Processo`, `Passo`, `Ator`, `Política`, `Sistema`, `Métrica`, `Evidência` | Sim | Uma das oito entidades tipadas do grafo organizacional. |
| **2. Grafo** | `GraphNode` | `static_attrs` | `dict` | JSON serializável | Sim | Atributos estruturais invariantes durante a rodada. |
| **2. Grafo** | `GraphNode` | `dynamic_state` | `dict` | JSON serializável | Sim | Estado corrente atualizado a cada passo de tempo $t$. |
| **2. Grafo** | `GraphNode` | `timestamp` | `datetime` | ISO 8601 | Sim | Carimbo temporal que versiona o estado do nó em $\mathcal{G}_t$. |
| **2. Grafo** | `GraphNode` | `dist_params` | `tuple` | $(\mu_i, \sigma_i)$ Lognormal | Não | Parâmetros estocásticos atualizados via estimativa bayesiana MAP. |
| **2. Grafo** | `GraphNode` | `is_hub` | `bool` | Top 10% grau na rede | Sim | Sinaliza nós centrais críticos para o efeito de *Hub Determinism*. |
| **2. Grafo** | `GraphEdge` | `source_id` / `target_id` | `string` | FK para `GraphNode` | Sim | Aresta direcionada ou não direcionada entre entidades em $\mathcal{G}_t$. |
| **2. Grafo** | `GraphEdge` | `relation_type` | `enum` | `EXECUTES`, `USES`, `GOVERNS`, `MEASURES`, `PROVES`, `INTERACTS` | Sim | Semântica da ligação organizacional ou topológica. |
| **3. Jogo** | `GameSpec` | `game_type` | `enum` | `PD`, `PGG`, `SH`, `SG`, `Cournot`, `Shapley`, `MDP_Rollout` | Sim | Tipo de jogo ou modelo formal aplicado à interação. |
| **3. Jogo** | `GameSpec` | `interaction_mode` | `enum` | `cooperative`, `competitive`, `mixed_motive` | Sim | Estrutura de alinhamento entre jogadores (*Hao et al., 2026*). |
| **3. Jogo** | `GameSpec` | `payoff_matrix` | `dict` | Chaves `(R, S, T, P)` ou função dinâmica | Sim | Matriz base de *payoffs* ou regra de cálculo em grupo. |
| **3. Jogo** | `GameSpec` | `payoff_scale` | `float` | $\lambda \in \{0.1, 1.0, 10.0\}$ | Não | Fator de escala de *stakes* para auditoria de sensibilidade (*FAIRGAME*). |
| **3. Jogo** | `GameSpec` | `pgg_synergy_r` | `float` | $1 < r < N$ | Não | Fator multiplicador do bem público no *Public Goods Game*. |
| **3. Jogo** | `GameSpec` | `observability` | `enum` | `complete`, `partial` | Sim | Define se os jogadores observam o estado global ou apenas sinais locais. |
| **3. Jogo** | `AgentProfile` | `agent_id` | `string` | FK para `ActorNode` | Sim | Identificador do agente participante da simulação. |
| **3. Jogo** | `AgentProfile` | `engine_type` | `enum` | `rule_based`, `active_inference`, `marl`, `llm` | Sim | Motor decisório utilizado pelo agente (*AgoraSim*). |
| **3. Jogo** | `AgentProfile` | `alpha_self_interest` | `float` | $\alpha_i \in [0, 1]$ | Sim | Peso entre ganho privado e bem-estar coletivo em motivo misto. |
| **3. Jogo** | `AgentProfile` | `personality_code` | `string` | MBTI (16 tipos) ou `C`/`S` | Não | Perfil discreto para estratificação comportamental (*NetworkGames*). |
| **3. Jogo** | `AgentProfile` | `aif_matrices` | `dict` | Chaves `A`, `B`, `C`, `D` | Não | Matrizes categóricas do modelo generativo em *Active Inference*. |
| **3. Jogo** | `SharedDecisionObject` | `selected_action` | `string` | Ação discreta válida em $A_i$ | Sim | Escolha formal emitida na rodada, comum a regras clássicas e LLMs. |
| **3. Jogo** | `SharedDecisionObject` | `confidence` | `float` | $[0, 1]$ | Sim | Confiança associada à ação selecionada. |
| **3. Jogo** | `SharedDecisionObject` | `stance` | `string` | `cooperative`, `competitive`, `neutral` | Sim | Postura estratégica derivada da decisão. |
| **3. Jogo** | `SharedDecisionObject` | `sentiment` | `float` | $[-1, 1]$ | Não | Polaridade atribuída ao estado ou comunicação da rodada. |
| **3. Jogo** | `SharedDecisionObject` | `public_statement` | `string` | Texto (ou vazio) | Não | Mensagem pública enviada na rodada (quando há comunicação). |
| **3. Jogo** | `SharedDecisionObject` | `private_rationale` | `string` | Texto (isolado na auditoria) | Não | Justificativa interna, descartada durante a ablação de narrativa. |
| **4. Sim** | `RoundLedger` | `run_id` | `string` | FK para `SimulationRun` | Sim | Identificador da execução contrafactual ou *baseline*. |
| **4. Sim** | `RoundLedger` | `round_t` | `int` | $1 \le t \le T$ | Sim | Índice discreto da rodada de simulação. |
| **4. Sim** | `RoundLedger` | `agent_id` | `string` | FK para `AgentProfile` | Sim | Identificador do agente autor da decisão registrada na linha. |
| **4. Sim** | `RoundLedger` | `selected_action` | `string` | Ação discreta em $A_i$ | Sim | Ação extraída do `SharedDecisionObject` na rodada $t$. |
| **4. Sim** | `RoundLedger` | `neighbor_context` | `dict` | $\Omega_i(t)$ agregado | Não | Proporção de cooperação/deserção dos vizinhos no grafo em $t-1$. |
| **4. Sim** | `RoundLedger` | `payoff_realized` | `float` | Real | Sim | *Payoff* realizado para o agente $i$ após a resolução conjunta na rodada $t$. |
| **4. Sim** | `RoundLedger` | `dt_emul_verified` | `bool` | `true` / `false` | Sim | Indica se a ação operacional passou na emulação do DT (*Gao et al., 2026*). |
| **4. Sim** | `RoundLedger` | `api_cost_usd` | `float` | $\ge 0$ | Sim | Custo computacional ou de tokens consumido pelo agente na rodada. |
| **4. Sim** | `RoundLedger` | `latency_ms` | `float` | $\ge 0$ | Sim | Latência de inferência medida na rodada. |
| **5. Output** | `ImpactEdge` | `lever_id` | `string` | FK para `ScenarioLever` | Sim | Alavanca ou decisão estratégica simulada. |
| **5. Output** | `ImpactEdge` | `kpi_id` | `string` | FK para `KPIIndicator` | Sim | Indicador corporativo de entrada afetado pela decisão. |
| **5. Output** | `ImpactEdge` | `delta_p10_p50_p90` | `tuple` | 3 floats ordenados | Sim | Variação projetada do indicador em faixas de incerteza (P10, P50, P90). |
| **5. Output** | `ImpactEdge` | `payback_month_range` | `tuple` | `[m_min, m_max]` | Não | Faixa de meses até o caixa acumulado tornar-se positivo. |
| **5. Output** | `ImpactEdge` | `shapley_attribution` | `float` | $\sum \phi_i = \text{ganho total}$ | Sim | Parcela justa do impacto atribuída à iniciativa ou área via Shapley. |
| **5. Output** | `AuditMetrics` | `tost_equivalent` | `bool` | $p < 0.05$ no TOST | Sim | Indica se o agente LLM é estatisticamente equivalente ao *baseline* clássico. |
| **5. Output** | `AuditMetrics` | `wasserstein_dist` | `float` | $\ge 0$ | Não | Distância $W_1$ entre a distribuição simulada e o *benchmark* humano/Nash. |
| **5. Output** | `AuditMetrics` | `inferred_intent` | `enum` | `ALLC`, `ALLD`, `TFT`, `WSLS`, `Emergent` | Não | Estratégia canônica inferida via classificador ML com confiança $\ge 0.9$. |

Essa especificação tabular fornece os tipos e invariantes necessários para modelar o comportamento orientado a objetos do framework em Python, detalhado a seguir por meio do diagrama de classes.

---

## 3. Diagrama de Classes (Mermaid)

A arquitetura orientada a objetos do framework separa claramente **estado** (o grafo temporal e os perfis de entrada), **motor de decisão** (polimorfismo entre regras determinísticas/*fuzzy*, inferência bayesiana, *Active Inference*, algoritmos MARL e LLMs) e **orquestração contrafactual** (execução em *sandbox* com registro contínuo em *ledger*). O padrão central de interoperabilidade é o `SharedDecisionObject`, que obriga qualquer modelo — clássico ou generativo — a retornar exatamente a mesma estrutura de decisão por rodada, permitindo comparação estatística direta via teste *TOST* e auditoria livre de vieses textuais.

O código Mermaid a seguir representa as classes principais, seus atributos essenciais, métodos de contrato e relações de composição e herança.

```mermaid
classDiagram
    class EnterpriseInput {
        +string org_id
        +int horizon_months
        +list~ProcessStepInput~ steps
        +list~PolicyRule~ policies
        +list~KPIIndicator~ kpis
        +validate_accounting_invariants() bool
    }

    class ExperimentConfig {
        +string experiment_id
        +int seed
        +int n_rounds
        +int mc_iterations
        +string prompt_language
        +float budget_usd
        +list~ScenarioLever~ scenarios
    }

    class TemporalKnowledgeGraph {
        +datetime timestamp
        +dict~string, GraphNode~ nodes
        +list~GraphEdge~ edges
        +assimilate(EnterpriseInput) void
        +fork_counterfactual(ScenarioLever) TemporalKnowledgeGraph
        +get_neighbor_context(string node_id, int t) dict
        +identify_hubs(float top_pct) list~string~
    }

    class GraphNode {
        +string node_id
        +string entity_type
        +dict static_attrs
        +dict dynamic_state
        +tuple dist_params
        +bool is_hub
    }

    class DecisionEngine {
        <<abstract>>
        +string engine_type
        +decide(dict context, GameSpec game) SharedDecisionObject
    }

    class RuleFuzzyEngine {
        +list rules_rete
        +dict fuzzy_membership
        +decide(dict context, GameSpec game) SharedDecisionObject
    }

    class ActiveInferenceEngine {
        +dict matrices_ABCD
        +object streaming_ml_srp
        +minimize_vfe(dict obs) dict
        +decide(dict context, GameSpec game) SharedDecisionObject
    }

    class LLMAgentEngine {
        +string model_name
        +string personality_code
        +float temperature
        +decide(dict context, GameSpec game) SharedDecisionObject
    }

    class GameSpec {
        +string game_type
        +string interaction_mode
        +dict payoff_matrix
        +float payoff_scale
        +string observability
        +compute_payoffs(dict actions) dict
        +compute_shapley(dict coalition_values) dict
    }

    class SharedDecisionObject {
        +string selected_action
        +float confidence
        +string stance
        +float sentiment
        +string public_statement
        +string private_rationale
    }

    class SimulationRunner {
        +ExperimentConfig config
        +TemporalKnowledgeGraph base_graph
        +GameSpec game_spec
        +run_monte_carlo(int n_iter) dict
        +run_sandbox_loop() list~RoundLedger~
        +verify_in_dt(SharedDecisionObject action) bool
    }

    class RoundLedger {
        +string run_id
        +int round_t
        +string agent_id
        +string selected_action
        +dict neighbor_context
        +float payoff_realized
        +bool dt_emul_verified
        +float api_cost_usd
        +float latency_ms
    }

    class ImpactKnowledgeGraph {
        +string experiment_id
        +list~ImpactEdge~ impact_edges
        +AuditMetrics audit
        +compute_deltas(TemporalKnowledgeGraph base, TemporalKnowledgeGraph cf) void
        +run_tost_equivalence(list baseline, list llm) bool
    }

    EnterpriseInput --> TemporalKnowledgeGraph : assimilado em
    TemporalKnowledgeGraph *-- GraphNode : contém
    ExperimentConfig --> SimulationRunner : parametriza
    SimulationRunner --> TemporalKnowledgeGraph : executa fork
    SimulationRunner --> GameSpec : aplica regras
    SimulationRunner --> DecisionEngine : consulta agentes
    DecisionEngine <|-- RuleFuzzyEngine
    DecisionEngine <|-- ActiveInferenceEngine
    DecisionEngine <|-- LLMAgentEngine
    DecisionEngine ..> SharedDecisionObject : retorna
    SimulationRunner *-- RoundLedger : grava
    RoundLedger --> ImpactKnowledgeGraph : consolida em
```

Enquanto o diagrama de classes define o comportamento em memória e o polimorfismo dos motores durante a execução no notebook, a persistência dos experimentos, a comparação entre múltiplas sementes e o rastreamento de impactos exigem uma visão relacional clara das entidades armazenadas.

---

## 4. Diagrama Entidade-Relacionamento (Mermaid)

Para que o laboratório no Google Colab suporte baterias comparativas — variando sementes, arquiteturas de modelo, escalas de *payoff* ($\lambda$), idiomas e topologias de rede — sem perda de rastreabilidade, o armazenamento deve preservar o vínculo explícito entre a configuração do experimento, os nós do grafo assimilado, os registros de cada rodada e as arestas de impacto calculadas ao final. Dessa forma, torna-se possível auditar exatamente qual alavanca de negócio (`SCENARIO_LEVER`) alterou determinado indicador financeiro (`KPI_INDICATOR`) e qual foi o custo computacional associado.

O diagrama entidade-relacionamento abaixo modela essa estrutura de persistência em código Mermaid.

```mermaid
erDiagram
    ENTERPRISE_INPUT ||--o{ PROCESS_STEP_INPUT : "possui"
    ENTERPRISE_INPUT ||--o{ POLICY_RULE : "define"
    ENTERPRISE_INPUT ||--o{ KPI_INDICATOR : "monitora"
    ENTERPRISE_INPUT ||--|| TEMPORAL_GRAPH : "gera_as_is"

    TEMPORAL_GRAPH ||--|{ GRAPH_NODE : "contem"
    GRAPH_NODE ||--o{ GRAPH_EDGE : "origem_destino"
    GRAPH_NODE ||--o| AGENT_PROFILE : "instancia_ator"

    EXPERIMENT_CONFIG ||--|{ SCENARIO_LEVER : "configura"
    EXPERIMENT_CONFIG ||--|| GAME_SPEC : "define_jogo"
    EXPERIMENT_CONFIG ||--|{ SIMULATION_RUN : "executa"

    SCENARIO_LEVER ||--o{ SIMULATION_RUN : "origina_fork"
    SIMULATION_RUN ||--|{ ROUND_LEDGER : "registra_rodadas"
    AGENT_PROFILE ||--o{ ROUND_LEDGER : "emite_decisao"

    SIMULATION_RUN ||--|| IMPACT_GRAPH : "produz"
    IMPACT_GRAPH ||--|{ IMPACT_EDGE : "mapeia_efeitos"
    SCENARIO_LEVER ||--o{ IMPACT_EDGE : "alavanca"
    KPI_INDICATOR ||--o{ IMPACT_EDGE : "indicador_afetado"
    IMPACT_GRAPH ||--|| AUDIT_METRICS : "valida_por"

    ENTERPRISE_INPUT {
        string org_id PK
        int horizon_months
        datetime created_at
    }
    PROCESS_STEP_INPUT {
        string step_id PK
        string org_id FK
        string actor_id
        string system_id
        float monthly_volume
        float monthly_cost
        float team_hours
    }
    POLICY_RULE {
        string policy_id PK
        string org_id FK
        float approval_limit
        float fuzzy_threshold
    }
    KPI_INDICATOR {
        string kpi_id PK
        string org_id FK
        float baseline_value
        float target_value
        string evidence_id
    }
    TEMPORAL_GRAPH {
        string graph_id PK
        string org_id FK
        datetime snapshot_time
    }
    GRAPH_NODE {
        string node_id PK
        string graph_id FK
        string entity_type
        json static_attrs
        json dynamic_state
        bool is_hub
    }
    GRAPH_EDGE {
        string edge_id PK
        string source_node_id FK
        string target_node_id FK
        string relation_type
    }
    EXPERIMENT_CONFIG {
        string experiment_id PK
        int seed
        int n_rounds
        int mc_iterations
        string prompt_language
        float budget_usd
    }
    SCENARIO_LEVER {
        string scenario_id PK
        string experiment_id FK
        float initiative_budget
        int deploy_months
        float adoption_rate
    }
    GAME_SPEC {
        string game_id PK
        string experiment_id FK
        string game_type
        string interaction_mode
        float payoff_scale
        string observability
    }
    AGENT_PROFILE {
        string agent_id PK
        string node_id FK
        string engine_type
        float alpha_self_interest
        string personality_code
    }
    SIMULATION_RUN {
        string run_id PK
        string experiment_id FK
        string scenario_id FK
        bool is_baseline
        datetime executed_at
    }
    ROUND_LEDGER {
        string ledger_id PK
        string run_id FK
        string agent_id FK
        int round_t
        string selected_action
        float payoff_realized
        bool dt_emul_verified
        float api_cost_usd
    }
    IMPACT_GRAPH {
        string impact_id PK
        string run_id FK
        datetime generated_at
    }
    IMPACT_EDGE {
        string impact_edge_id PK
        string impact_id FK
        string lever_id FK
        string kpi_id FK
        json delta_p10_p50_p90
        float shapley_attribution
    }
    AUDIT_METRICS {
        string audit_id PK
        string impact_id FK
        bool tost_equivalent
        float wasserstein_dist
        string inferred_intent
    }
```

A definição conjunta desses dois diagramas e do dicionário de dados garante que o banco de dados ou o conjunto de *dataframes* em memória no Colab mantenha integridade referencial do início ao fim de cada experimento.

---

## 5. Regras de Validação, Invariantes e Próximos Passos de Implementação

Antes de iniciar a codificação do laboratório em Python no Google Colab, cinco invariantes contratuais devem ser implementadas como testes de validação automáticos na camada de entrada e de auditoria:

1. **Invariante Contábil e de Evidência:** Nenhum nó `KPIIndicator` ou `ProcessStepInput` pode entrar no simulador com valores negativos de volume, custo ou horas, e toda métrica *baseline* deve referenciar um identificador de evidência para preservar rastreabilidade executiva.
2. **Controle de Escala e Idioma:** Experimentos que incluam agentes LLM devem manter `prompt_language` constante por bateria e registrar explicitamente `payoff_scale` ($\lambda$), evitando distorções silenciosas documentadas no *FAIRGAME* (Huynh et al., 2025).
3. **Sinalização Obrigatória de *Hubs*:** A assimilação do `TemporalKnowledgeGraph` deve calcular o grau dos nós e marcar `is_hub = true` nos 10% mais conectados, permitindo isolar o efeito de *Hub Determinism* nas análises de rede (Qiu, 2025).
4. **Verificação em Digital Twin e Orçamento:** Toda ação operacional proposta por um agente deve passar pela verificação `verify_in_dt` antes de alterar o estado do cenário, atribuindo custo infinito ou bloqueio a ações inválidas (Gao, Li & Hammar, 2026) e interrompendo a execução caso o acumulado de `api_cost_usd` atinja `budget_usd` (Chen, 2026).
5. **Critério de Ablação e Equivalência:** O cálculo de `AuditMetrics` deve operar exclusivamente sobre os campos numéricos e ações discretas de `RoundLedger`, descartando `private_rationale` e aplicando o teste `tost_equivalent` contra o *baseline* clássico sem LLM antes de promover qualquer modelo complexo.

Com esse contrato de dados fechado, o próximo passo natural no Google Colab consiste em implementar os modelos tipados, criar um gerador de *input* sintético para um processo inicial ligado ao caixa (como Compras ou Cobrança) e validar a execução ponta a ponta do *baseline* determinístico-probabilístico antes de acoplar os módulos de Teoria dos Jogos.
