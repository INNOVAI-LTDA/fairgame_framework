# Especificação da Massa de Dados Fictícia e Guia de Execução no Framework (Piloto Compras)

A validação de software do framework experimental de *Enterprise Digital Twins* (EDTs) acoplados à Teoria dos Jogos requer uma base de dados sintética que exercite integralmente os cinco contratos de dados sem depender de integrações com ERPs reais. O arquivo `massa-ficticia-compras-edt.json` foi estruturado para cumprir esse papel sobre um processo piloto ligado diretamente ao fluxo de caixa: **Compras Corporativas (*Procurement-to-Pay*)**. Este documento especifica a arquitetura interna dessa massa de dados, detalha cada entidade e parâmetro contido no JSON e estabelece o roteiro operacional para carregá-la, validá-la e executá-la no laboratório em Python no Google Colab.

---

## 1. Visão Estrutural da Massa de Dados (`massa-ficticia-compras-edt.json`)

O arquivo JSON organiza os dados sintéticos em sete blocos raiz projetados para manter integridade referencial entre a entrada corporativa, o grafo de conhecimento temporal, a parametrização de jogos e a série histórica de calibração. Conforme definido no contrato de dados do framework, essa separação permite que motores determinísticos, estocásticos e estratégicos consumam exatamente a mesma base factual. A Tabela 1 mapeia cada bloco do arquivo ao contrato correspondente e aos casos de uso que ele habilita.

| Bloco Raiz no JSON | Contrato Consumidor | Conteúdo Sintético Fornecido | Casos de Uso Habilitados |
| :--- | :--- | :--- | :--- |
| `metadata` | Controle de Versão | Identificação da massa sintética (`massa_ficticia_piloto_compras`, v1.0.0) e escopo do piloto. | Rastreabilidade do experimento |
| `enterprise_input` | Contrato 1 (`EnterpriseInput`) | 10 passos operacionais, 4 políticas de alçada, 4 KPIs e 4 evidências documentais fictícias. | UC-01, UC-02, UC-03, UC-08 |
| `experiment_config` | Contrato 1 (`ExperimentConfig`) | Semente (`42`), 30 rodadas, 10.000 iterações Monte Carlo, idioma (`pt`), teto de US\$ 15,00 e 3 cenários. | UC-02, UC-07, UC-08, UC-09 |
| `temporal_knowledge_graph_seed` | Contrato 2 (`TemporalKnowledgeGraph`) | 8 nós tipados, 17 arestas semânticas e 3 nós marcados com `is_hub = true` (top 10%). | UC-01, UC-03, UC-07, UC-09 |
| `game_specs` | Contrato 3 (`GameSpec`) | 3 jogos formais: Dilema do Prisioneiro (`PD`), Bem Público (`PGG`) e coalizões de Shapley. | UC-04, UC-07, UC-09 |
| `agent_profiles` | Contrato 3 (`AgentProfile`) | 5 perfis cobrindo os quatro motores (`rule_based`, `active_inference`, `marl`, `llm`). | UC-04, UC-05, UC-06, UC-07 |
| `historical_series_6m` | Contratos 2 e 4 (*Backtesting* / MAP) | Série mensal sintética de 6 meses (`2026-06` a `2026-11`) para os 4 KPIs do piloto. | UC-02, UC-03 e calibração retrospectiva |

Essa organização garante que uma única carga de arquivo permita testar desde a conformidade determinística até simulações híbridas com auditoria estatística.

---

## 2. Especificação Detalhada dos Blocos de Entrada

Para que a implementação em Python (*Pydantic* ou *dataclasses* tipadas) valide corretamente os esquemas antes de iniciar a simulação, cada bloco do JSON respeita os tipos e domínios exigidos pelo dicionário de dados do framework.

### 2.1 Entrada Corporativa (`enterprise_input`)

O bloco `enterprise_input` define a organização fictícia `org-piloto-compras-v1` com horizonte financeiro padrão `horizon_months = 18`. Ele contém quatro listas principais: passos operacionais (`steps`), políticas de governança (`policies`), indicadores (`kpis`) e evidências (`evidences`).

Os dez passos operacionais (`STEP-01` a `STEP-10`) descrevem o fluxo completo de *Procurement-to-Pay*, vinculando cada atividade a um processo (`PROC-COMPRAS`), uma capacidade, um ator (`actor_id`), um sistema (`system_id`), volumes mensais, custos diretos, horas alocadas e parâmetros iniciais Lognormais (`dist_params_lognormal` $= (\mu_i, \sigma_i)$) para o motor de Monte Carlo. A Tabela 2 detalha os dez passos incluídos na massa.

| `step_id` | Nome do Passo | `actor_id` | `system_id` | Volume Mensal | Custo Mensal (BRL) | Horas / Mês | `dist_params_lognormal` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `STEP-01` | Abertura de Requisição de Compra | `ACT-SOLICITANTE` | `SYS-PORTAL-REQ` | 420,0 | 4.200,00 | 140,0 | `(0.45, 0.35)` |
| `STEP-02` | Triagem e Validação Orçamentária | `ACT-ANALISTA-CTRL` | `SYS-ERP-FIN` | 420,0 | 8.400,00 | 180,0 | `(0.85, 0.42)` |
| `STEP-03` | Cotação e Seleção de Fornecedores | `ACT-COMPRADOR-SR` | `SYS-EPROCUREMENT` | 380,0 | 15.200,00 | 310,0 | `(1.45, 0.55)` |
| `STEP-04` | Análise de Risco e Compliance | `ACT-COMPLIANCE` | `SYS-GRC` | 190,0 | 7.600,00 | 120,0 | `(1.10, 0.48)` |
| `STEP-05` | Negociação Contratual | `ACT-COMPRADOR-SR` | `SYS-CLM` | 140,0 | 11.200,00 | 190,0 | `(1.65, 0.60)` |
| `STEP-06` | Aprovação de Alçada Executiva | `ACT-DIRETOR-FIN` | `SYS-ERP-FIN` | 95,0 | 6.800,00 | 55,0 | `(0.95, 0.50)` |
| `STEP-07` | Emissão de Ordem de Compra | `ACT-COMPRADOR-JR` | `SYS-ERP-FIN` | 360,0 | 5.400,00 | 110,0 | `(0.35, 0.25)` |
| `STEP-08` | Recebimento Físico e Conferência Fiscal | `ACT-ALMOXARIFE` | `SYS-WMS` | 350,0 | 9.100,00 | 220,0 | `(0.75, 0.38)` |
| `STEP-09` | Conciliação de Fatura (*3-Way Match*) | `ACT-ANALISTA-CTRL` | `SYS-ERP-FIN` | 350,0 | 7.000,00 | 160,0 | `(0.65, 0.40)` |
| `STEP-10` | Liquidação e Pagamento | `ACT-TESOUREIRO` | `SYS-ERP-FIN` | 350,0 | 3.500,00 | 75,0 | `(0.30, 0.20)` |

Para governar esses passos no motor determinístico e *fuzzy* (UC-01), a lista `policies` declara quatro regras com limites de alçada (`approval_limit`) e limiares de pertinência (`fuzzy_threshold`): `POL-ALCADA-N1` (limite 15.000,00 e $\theta = 0{,}65$ sobre `STEP-02` e `STEP-07`), `POL-ALCADA-N2` (limite 100.000,00 e $\theta = 0{,}80$ sobre `STEP-05` e `STEP-06`), `POL-COMPLIANCE-3COT` (limite 25.000,00 e $\theta = 0{,}75$ sobre `STEP-03` e `STEP-04`) e `POL-3WAY-MATCH` (limite 0,00 e $\theta = 0{,}90$ sobre `STEP-08`, `STEP-09` e `STEP-10`).

Por fim, a lista `kpis` define quatro indicadores mensuráveis, cada um obrigatoriamente ancorado a um registro na lista `evidences` para satisfazer a invariante de rastreabilidade: `KPI-CYCLE-TIME` (tempo médio de ciclo, de 14,2 para 8,5 dias, via `EV-001`), `KPI-COST-PER-PO` (custo por ordem de compra, de R\$ 217,78 para R\$ 145,00, via `EV-002`), `KPI-COMPLIANCE-RATE` (taxa de conformidade, de 86,5% para 97,0%, via `EV-003`) e `KPI-CASH-SAVINGS` (economia mensal líquida, de R\$ 48.000,00 para R\$ 92.000,00, via `EV-004`).

### 2.2 Controles Experimentais e Cenários (`experiment_config`)

O bloco `experiment_config` parametriza a execução `exp-piloto-compras-001` com semente determinística `seed = 42`, horizonte estratégico `n_rounds = 30` (atendendo à regra $T > 25$ para jogos iterados), `mc_iterations = 10000`, idioma fixo `prompt_language = "pt"` e teto de custo `budget_usd = 15.0`. Além do *baseline* `as_is` (orçamento 0,00, prazo 0 meses, adoção 1,0), o bloco define dois ramos contrafactuais (`ScenarioLever`) para testar intervenções *To-Be*: `to_be_automacao_triagem` (orçamento de R\$ 180.000,00, implantação em 3 meses e taxa de adoção de 0,85) e `to_be_hub_incentivo` (orçamento de R\$ 240.000,00, implantação em 4 meses e adoção de 0,90).

### 2.3 Semente do Grafo Temporal e Topologia (`temporal_knowledge_graph_seed`)

A semente do grafo fornece o estado inicial versionado em `2026-12-15T09:00:00Z` com 8 nós de exemplo cobrindo entidades de `Capacidade`, `Processo`, `Ator` e `Sistema`, conectados por 17 arestas que exercitam os seis tipos semânticos do contrato (`EXECUTES`, `USES`, `GOVERNS`, `MEASURES`, `PROVES` e `INTERACTS`). Três nós centrais são declarados explicitamente com `is_hub = true` segundo o critério dos 10% de maior grau (`ACT-COMPRADOR-SR`, `SYS-ERP-FIN` e `ACT-ANALISTA-CTRL`), permitindo testar imediatamente os efeitos de *Hub Determinism* no UC-09.

### 2.4 Camada Estratégica e Série Histórica (`game_specs`, `agent_profiles` e `historical_series_6m`)

Para exercitar a camada de Teoria dos Jogos (Contrato 3), a massa inclui três especificações em `game_specs` e cinco perfis em `agent_profiles`:

* **Jogos Formais (`game_specs`):** `GAME-PD-COMPRAS` modela um Dilema do Prisioneiro (`PD`) de motivo misto com matriz `(R=3.0, S=0.0, T=5.0, P=1.0)`, `payoff_scale = 1.0` e observabilidade parcial; `GAME-PGG-ORCAMENTO` configura um *Public Goods Game* (`PGG`) cooperativo com `endowment = 10.0`, `cost = 1.0` e multiplicador de sinergia `pgg_synergy_r = 1.8`; e `GAME-SHAPLEY-SAVINGS` fornece a tabela completa das sete coalizões não vazias entre `ACT-COMPRADOR-SR`, `ACT-ANALISTA-CTRL` e `ACT-COMPLIANCE`, totalizando R\$ 44.000,00 na grande coalizão.
* **Perfis de Agentes (`agent_profiles`):** Os cinco atores cobrem todos os motores previstos na interface `DecisionEngine`: `ACT-COMPLIANCE` e `ACT-DIRETOR-FIN` operam em `rule_based` ($\alpha = 0{,}25$ e $0{,}35$, perfil `C`); `ACT-ANALISTA-CTRL` utiliza `active_inference` ($\alpha = 0{,}40$) com matrizes categóricas completas `A`, `B`, `C` e `D`; `ACT-COMPRADOR-SR` utiliza `marl` ($\alpha = 0{,}55$, perfil `S`); e `ACT-SOLICITANTE` utiliza `llm` ($\alpha = 0{,}70$, perfil `ENTP`).
* **Série Histórica (`historical_series_6m`):** Contém seis observações mensais de `2026-06` a `2026-11`, mostrando redução gradual do tempo de ciclo de 15,1 para 14,2 dias, queda do custo por ordem de R\$ 225,40 para R\$ 217,78, aumento da conformidade de 84,0% para 86,5% e crescimento da economia mensal de R\$ 41.200,00 para R\$ 48.000,00.

Com todos os blocos estruturais definidos, a execução no laboratório segue uma sequência fixa de quatro fases que consome esses parâmetros de ponta a ponta.

---

## 3. Como Executar a Massa de Dados no Framework (Passo a Passo)

A execução no Google Colab segue exatamente o fluxo sequencial do diagrama de sequência do framework, dividido em quatro fases encadeadas sobre o arquivo `massa-ficticia-compras-edt.json`.

### 3.1 Fase 0 — Carregamento e Validação de Invariantes Contratuais

Ao carregar o JSON em Python, o módulo de entrada deve instanciar os modelos tipados (`EnterpriseInput` e `ExperimentConfig`) e executar `validate_accounting_invariants()` antes de qualquer simulação. Essa etapa verifica que todos os valores de `monthly_volume`, `monthly_cost` e `team_hours` nos dez passos são não negativos, que todo `kpi_id` referencia um `evidence_id` existente em `evidences`, que `n_rounds` excede 25 rodadas, que `budget_usd` é estritamente positivo e que `adoption_rate` permanece em $[0, 1]$. Qualquer violação deve interromper a execução imediatamente.

### 3.2 Fase 1 — Assimilação no Grafo Temporal e *Baseline* Determinístico-Probabilístico

Com a entrada validada, o método `assimilate(EnterpriseInput)` constrói o `TemporalKnowledgeGraph` ($\mathcal{G}_t$) em memória, unindo os passos e políticas de `enterprise_input` aos nós e arestas de `temporal_knowledge_graph_seed` e confirmando a marcação `is_hub = true` nos 10% de nós de maior grau. Em seguida, o `SimulationRunner` executa três rotinas sobre o cenário `as_is`:

1. **Auditoria de Regras e *Fuzzy* (UC-01):** O `RuleFuzzyEngine` avalia os dez passos contra as quatro políticas em `policies`, verificando violações de `approval_limit` e calculando graus de pertinência frente a `fuzzy_threshold`.
2. **Calibração Bayesiana e *Backtesting* (UC-02 e UC-03):** Os dados de `historical_series_6m` alimentam a atualização *Maximum A Posteriori* (MAP) sobre os parâmetros `dist_params_lognormal` e executam a calibração retrospectiva ($\mathcal{G}_{t-6} \rightarrow \mathcal{G}_t$) para confirmar que o modelo reproduz o estado observado em `2026-11`.
3. **Propagação de Monte Carlo (UC-02):** Utilizando `seed = 42`, `run_monte_carlo(10000)` amostra 10.000 trajetórias ao longo de `horizon_months = 18` e grava as faixas de referência `P10`, `P50` e `P90` do cenário *As-Is*.

### 3.3 Fase 2 — *Fork* Contrafactual (*What-If*) e *Loop* Estratégico

Para avaliar os cenários de mudança, o `SimulationRunner` aciona `fork_counterfactual(ScenarioLever)` para `to_be_automacao_triagem` e `to_be_hub_incentivo`, gerando cópias isoladas $\mathcal{G}_t'$ sem alterar o grafo base. Quando o experimento envolve interação estratégica entre os atores de `agent_profiles`, o simulador executa um *loop* discreto de `round_t = 1` até `n_rounds = 30`:

1. **Consulta de Vizinhança e Decisão:** Para cada agente, `get_neighbor_context(node_id, t)` agrega o comportamento recente dos vizinhos conectados por `INTERACTS`, e o respectivo `DecisionEngine` (`rule_based`, `active_inference`, `marl` ou `llm`) retorna um `SharedDecisionObject` padronizado.
2. **Emulação em Digital Twin (*DT-Emul*):** Antes de aplicar qualquer ação operacional ao estado $\mathcal{G}_t'$, `verify_in_dt(selected_action)` valida se a decisão respeita as alçadas e invariantes do gêmeo, atribuindo `dt_emul_verified = true` ou bloqueando ações inválidas.
3. **Resolução de *Payoffs* e Registro em *Ledger*:** `GameSpec.compute_payoffs()` calcula o retorno da rodada segundo `GAME-PD-COMPRAS` ou `GAME-PGG-ORCAMENTO`, e cada decisão é gravada em `RoundLedger` com `api_cost_usd` e `latency_ms`, interrompendo o *loop* caso o custo acumulado atinja `budget_usd = 15.0`.

### 3.4 Fase 3 — Consolidação do Grafo de Impacto e Auditoria Estatística

Ao término das 30 rodadas e das 10.000 iterações de Monte Carlo, o `ImpactKnowledgeGraph` compara $\mathcal{G}_{t+18}'$ contra $\mathcal{G}_{t+18}$ e consolida três saídas finais:

1. **Arestas de Impacto (`ImpactEdge`):** Calcula `delta_p10_p50_p90` para cada um dos quatro KPIs e estima `payback_month_range` considerando `initiative_budget`, `deploy_months` e `adoption_rate`.
2. **Rateio Cooperativo via Shapley:** Executa `compute_shapley()` sobre as sete coalizões de `GAME-SHAPLEY-SAVINGS` para atribuir a parcela justa (`shapley_attribution`) de cada área sobre os R\$ 44.000,00 de ganho conjunto.
3. **Auditoria Anti-Complexidade (`AuditMetrics`):** Descarta o campo `private_rationale` de todos os registros do `RoundLedger` (ablação de narrativa) e executa `run_tost_equivalence()` ($p < 0{,}05$) comparando as trajetórias geradas com `ACT-SOLICITANTE` (`llm`) contra um *baseline* puramente clássico, além de calcular a distância de Wasserstein-1 e classificar intenções estratégicas (`ALLC`, `ALLD`, `TFT`, `WSLS`, `Emergent`) com limiar de confiança $\ge 0{,}9$.

---

## 4. Mapeamento de Exercício por Caso de Uso (UC-01 a UC-09)

Durante os testes no Google Colab, cada caso de uso do catálogo do framework pode ser validado isoladamente selecionando os respectivos subconjuntos do arquivo JSON. A Tabela 3 resume o roteamento de dados e o critério de verificação de cada caso de uso.

| Caso de Uso | Chaves do JSON Consumidas | Resultado Esperado na Validação de Software |
| :--- | :--- | :--- |
| **UC-01** | `enterprise_input.steps`, `enterprise_input.policies` | Emissão de `SharedDecisionObject` (`APPROVE`, `ESCALATE`, `BLOCK`) com latência sub-milissegundo e alertas *fuzzy*. |
| **UC-02** | `steps[].dist_params_lognormal`, `historical_series_6m`, `mc_iterations` | Atualização MAP de $(\mu_i, \sigma_i)$ e geração das faixas `P10`, `P50` e `P90` em 18 meses. |
| **UC-03** | `enterprise_input.steps`, `historical_series_6m` | Curvas agregadas de vazão mensal, custo unitário e saturação de horas em `PROC-COMPRAS`. |
| **UC-04** | `game_specs` (`GAME-SHAPLEY-SAVINGS`, `GAME-PD-COMPRAS`) | Valores de Shapley somando exatamente R\$ 44.000,00 e equilíbrio de referência para `rule_based`. |
| **UC-05** | `agent_profiles` (`ACT-ANALISTA-CTRL` com `aif_matrices`) | Minimização de energia livre variacional/esperada com atualização contínua em `RoundLedger`. |
| **UC-06** | `agent_profiles` (`ACT-COMPRADOR-SR` com `engine_type = "marl"`) | Política de alocação sob observabilidade parcial registrada rodada a rodada no *ledger*. |
| **UC-07** | `agent_profiles` (`ACT-SOLICITANTE` `llm`), `experiment_config`, `DT-Emul` | Execução em 30 rodadas com `prompt_language = "pt"`, `budget_usd <= 15.0` e resultado de `tost_equivalent`. |
| **UC-08** | `experiment_config.scenarios`, `enterprise_input.kpis` | Arestas `ImpactEdge` com `delta_p10_p50_p90` e `payback_month_range` para `to_be_automacao_triagem`. |
| **UC-09** | `temporal_knowledge_graph_seed` (`is_hub = true`), `game_specs` | Sensibilidade de cooperação e impacto nos KPIs ao alterar o perfil dos 3 nós *hub* em `to_be_hub_incentivo`. |

Esse mapeamento permite executar testes unitários por motor antes de rodar a bateria integrada de ponta a ponta.

---

## 5. Critérios de Aceite para Validação do Software

A execução da massa `massa-ficticia-compras-edt.json` é considerada aprovada para validar o funcionamento do software no laboratório quando cinco condições objetivas são satisfeitas simultaneamente:

1. **Integridade de Entrada:** O carregador rejeita cópias adulteradas (por exemplo, com `monthly_cost < 0` ou `evidence_id` inexistente) e aceita a massa íntegra sem erros de tipagem.
2. **Reprodutibilidade Determinística:** Duas execuções consecutivas do cenário `as_is` e dos cenários `to_be_*` com `seed = 42` produzem exatamente os mesmos valores de `delta_p10_p50_p90` e `RoundLedger` para os motores clássicos.
3. **Respeito ao Orçamento e Emulação:** Nenhuma ação inválida perante `policies` recebe `dt_emul_verified = true`, e o somatório de `api_cost_usd` no `RoundLedger` nunca ultrapassa `budget_usd = 15.0`.
4. **Conservação Contábil no Rateio:** A soma das atribuições individuais calculadas sobre `GAME-SHAPLEY-SAVINGS` iguala exatamente R\$ 44.000,00.
5. **Independência de Narrativa na Auditoria:** A alteração ou remoção do texto de `private_rationale` no `RoundLedger` não provoca qualquer mudança nas métricas calculadas em `AuditMetrics` nem nas arestas de `ImpactKnowledgeGraph`.
