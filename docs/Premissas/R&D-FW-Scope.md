# Especificação de Escopo do Framework Experimental (EDT + Teoria dos Jogos)

A definição do contrato de dados, do catálogo de casos de uso e da arquitetura de anúncio científico estabelece o desenho técnico do framework experimental para *Enterprise Digital Twins* (EDTs) acoplados à Teoria dos Jogos. Para que a implementação inicial em laboratório computacional mantenha foco executivo e evite o acúmulo de complexidade não justificada, é indispensável delimitar explicitamente as fronteiras do sistema. Este documento especifica o que está **incluso** na primeira versão operacional do framework, o que está **deliberadamente excluído** por razões epistemológicas ou de engenharia e o que **pode ser incorporado em trabalhos futuros** à medida que o núcleo quantitativo for validado.

---

## 1. Visão Geral das Fronteiras do Framework

A delimitação de escopo do framework orienta-se pelo princípio da complexidade mínima viável: ancorar a simulação em um núcleo determinístico-probabilístico auditável, introduzir mecanismos matemáticos de Teoria dos Jogos apenas quando há conflito de incentivos ou alocação compartilhada e restringir modelos de linguagem a papéis calibrados e verificáveis. A Tabela 1 resume como cada dimensão técnica do projeto é tratada entre o escopo atual, as exclusões explícitas e o horizonte de evolução futura.

| Dimensão Arquitetural | Incluso no Escopo Atual (v1 — Colab) | Não Incluso (Exclusões Deliberadas) | Trabalhos Futuros (Evolução) |
| :--- | :--- | :--- | :--- |
| **Ambiente e Dados de Entrada** | Laboratório Python no Google Colab, gerador sintético, processo piloto ligado ao caixa e protocolo mínimo (`EnterpriseInput`). | Integração direta em produção com ERPs/CRMs ou processos periféricos sem vínculo com evidências (`evidence_id`). | Conexão contínua com telemetria real, *event logs* densos em janelas de 7 dias e *Time-Series Foundation Models*. |
| **Representação Semântica** | `TemporalKnowledgeGraph` ($\mathcal{G}_t$) em memória com 8 entidades tipadas, 6 tipos de arestas e marcação de *hubs* (top 10%). | Modelagem ontológica corporativa completa e federada (*OML*) antes da validação do processo piloto. | Federação de múltiplos gêmeos departamentais (*Systems of Twinned Systems*) com contratos semânticos formais. |
| **Motores de Modelagem** | Espectro completo em laboratório (UC-01 a UC-07): Regras/*Fuzzy*, Bayes-Monte Carlo, PMSD, Jogos Clássicos/Shapley, AIF+SML, MARL e Híbrido ABM+LLM. | Enxames autônomos de agentes LLM em diálogo livre como fonte de verdade causal ou predição pontual quantitativa. | Compilação *offline* para *Small Language Models* locais (*LLM-as-Policy*) sem ajuste conversacional (RLHF/DPO). |
| **Dinâmica de Rede e Horizonte** | Grafos estáticos por execução com *forks* contrafactuais ($\mathcal{G}_t \rightarrow \mathcal{G}_t'$), horizonte de 18 meses e $T > 25$ rodadas em jogos iterados. | Jogos iterados curtos ($T \le 25$) para aprendizado de reputação ou execuções sem controle de semente (`seed`) e orçamento (`budget_usd`). | Horizontes longos ($> 100$ rodadas) com evolução dinâmica de arestas (homofilia) e controle de meia-vida de persona. |
| **Governança e Validação** | Invariantes contábeis, *backtesting* ($\mathcal{G}_{t-6} \rightarrow \mathcal{G}_t$), verificação *DT-Emul*, ablação de narrativa e teste TOST ($p < 0,05$). | Avaliação de desempenho baseada na plausibilidade textual de justificativas (`private_rationale`). | Tratamento formal de *misspecification* tática e protocolos de comunicação compatíveis com incentivos entre silos. |

Essa divisão assegura que a primeira entrega do laboratório seja testável de ponta a ponta sem exigir infraestrutura corporativa pesada nem depender de hipóteses não calibradas.

---

## 2. O que Está Incluso no Escopo Atual (v1 — Laboratório no Google Colab)

O escopo atual compreende todos os componentes necessários para construir, executar e auditar experimentos reproduzíveis no Google Colab, cobrindo desde a ingestão de dados corporativos mínimos até a entrega de projeções contrafactuais de impacto.

### 2.1 Infraestrutura de Laboratório e Protocolo de Entrada

A primeira versão do ambiente experimental é implementada em Python com validação automática de esquemas (via *Pydantic* ou *dataclasses* tipadas) no Google Colab. O escopo inclui um gerador de *input* sintético voltado a um processo inicial ligado diretamente ao fluxo de caixa — como Compras ou Cobrança — para validar o ciclo completo antes da exposição a dados reais complexos. Todo experimento exige a definição explícita dos controles de reprodutibilidade no contrato `ExperimentConfig`: semente aleatória (`seed`), horizonte financeiro padrão de 18 meses (`horizon_months`), `mc_iterations = 10000` para propagação estocástica, horizonte estratégico mínimo `n_rounds > 25` em jogos iterados, idioma fixo de *templates* (`prompt_language` em ISO 639-1) e teto de custo computacional (`budget_usd`).

### 2.2 Pipeline Completo de Dados em Cinco Contratos

Está integralmente incluso o fluxo sequencial estruturado em cinco contratos de dados interoperáveis, conforme especificado na documentação de contrato e no artigo arquitetural do projeto:

1. **Especificação Declarativa (`EnterpriseInput` e `ScenarioLever`):** Captura de passos operacionais (`ProcessStepInput` com ator, sistema, volume mensal, custo mensal e horas da equipe), políticas de governança (`PolicyRule` com limite de alçada `approval_limit` e limiar *fuzzy* `fuzzy_threshold` $\theta \in [0, 1]$), indicadores corporativos (`KPIIndicator` obrigatoriamente vinculados a um `evidence_id`) e alavancas contrafactuais (`initiative_budget`, `deploy_months` e `adoption_rate`).
2. **Grafo de Conhecimento Temporal (`TemporalKnowledgeGraph` $\mathcal{G}_t$):** Assimilação $\Phi_{\text{dados} \rightarrow \mathcal{G}}$ em oito entidades tipadas (`Capacidade`, `Processo`, `Passo`, `Ator`, `Política`, `Sistema`, `Métrica` e `Evidência`) e seis relações semânticas (`EXECUTES`, `USES`, `GOVERNS`, `MEASURES`, `PROVES` e `INTERACTS`). O módulo separa atributos invariantes (`static_attrs`) de estados versionados no tempo (`dynamic_state`), realiza atualização bayesiana *Maximum A Posteriori* (MAP) sobre `dist_params` $= (\mu_i, \sigma_i)$ e sinaliza obrigatoriamente `is_hub = true` para os 10% de nós mais conectados.
3. **Camada de Modelos e Jogos (`GameSpec` e `SharedDecisionObject`):** Parametrização dos quatro pilares da Teoria dos Jogos (`PD`, `PGG`, `SH`, `SG`, `Cournot`, `Shapley` e `MDP_Rollout`; modos `cooperative`, `competitive` e `mixed_motive`; escala de *payoffs* `payoff_scale` $\lambda \in \{0{,}1;\; 1{,}0;\; 10{,}0\}$; sinergia `pgg_synergy_r` e regime de `observability`) combinada ao polimorfismo da interface `DecisionEngine`, que obriga qualquer motor a emitir o mesmo objeto estruturado `SharedDecisionObject`.
4. **Simulador Contrafactual e Registro (`SimulationRunner`, `DT-Emul` e `RoundLedger`):** Execução do *baseline* determinístico-probabilístico, criação de ramificações isoladas via `fork_counterfactual(ScenarioLever)` ($\mathcal{G}_t \rightarrow \mathcal{G}_t'$), verificação operacional prévia via `verify_in_dt` (*DT-Emul*) bloqueando ações inválidas e registro tabular por rodada em `RoundLedger` com rastreamento de `api_cost_usd` e `latency_ms`.
5. **Grafo de Impacto e Auditoria (`ImpactKnowledgeGraph` e `AuditMetrics`):** Consolidação dos deltas entre cenários *As-Is* e *To-Be* em arestas `ImpactEdge` com faixas probabilísticas (`delta_p10_p50_p90`), faixa de retorno de caixa (`payback_month_range`) e atribuição justa via Valor de Shapley (`shapley_attribution`), acompanhadas das métricas de auditoria (`tost_equivalent`, `wasserstein_dist` e `inferred_intent`).

### 2.3 Espectro de Modelagens e Casos de Uso (UC-01 a UC-09)

O framework inclui suporte experimental para todo o catálogo de nove casos de uso documentados, permitindo comparar paradigmas sob a mesma base factual:

* **Modelagens Estruturais, Estocásticas e Estratégicas (UC-01 a UC-07):** Auditoria determinística de alçadas e lógica *fuzzy* (*HySecTwin*, UC-01); projeção probabilística bayesiana com Monte Carlo (UC-02); simulação agregada de fluxos por *Process Mining* e Dinâmica de Sistemas (*PMSD* + *Involving before Evolving*, UC-03); rateio cooperativo por Valor de Shapley e equilíbrios de Nash/Cournot/PGG (UC-04); decisão descentralizada com *Active Inference* e *Streaming Machine Learning* (*Streaming Random Patches*, UC-05); alocação dinâmica de recursos por MARL/Dec-POMDP sob paradigmas CTDE e DTDE (UC-06); e simulação híbrida em rede combinando agentes clássicos e LLMs calibrados com perfis discretos e verificação em *DT-Emul* (UC-07).
* **Experimentação Contrafactual *What-If* (UC-08 e UC-09):** Definição de cenários financeiro-operacionais ajustando orçamento, prazo e adoção para visualizar projeções em faixas P10/P50/P90 ao longo de 18 meses e apoiar decisões de **Continuar, Alterar ou Parar** (UC-08), bem como intervenções topológicas e comportamentais sobre os 10% de nós *hub*, atalhos de rede e escalas de incentivo $\lambda$ (UC-09).

### 2.4 Protocolo Obrigatório de Auditoria e Salvaguardas

Fazem parte indissociável do escopo v1 cinco verificações automáticas: validação de invariantes contábeis e vínculo documental (`evidence_id`) na entrada; calibração comportamental prévia de agentes LLM em matrizes 2×2 e *Public Goods Games* no idioma alvo; calibração retrospectiva (*backtesting* $\mathcal{G}_{t-6} \rightarrow \mathcal{G}_t$); ablação estrita de justificativas textuais (`private_rationale`) combinada ao teste de equivalência **TOST** ($p < 0{,}05$) contra *baselines* clássicos; e validação multinível separando aterramento contábil ($V_1$), constructos micro-comportamentais ($V_2$), auditoria de interações ($V_3$) e ajuste agregado ($V_4$).

Essas salvaguardas operam em conjunto com um conjunto de exclusões deliberadas que impedem o framework de absorver complexidade especulativa na fase inicial.

---

## 3. O que Não Está Incluso (Exclusões Deliberadas e Limites Operacionais)

Definir o que permanece fora do framework é tão crítico quanto especificar suas funcionalidades, pois protege o projeto contra armadilhas documentadas na literatura científica de EDTs e simulações com LLMs.

### 3.1 Simulações Puramente Generativas sem Lastro Mecanicista

Está explicitamente excluído o uso de enxames autônomos de agentes LLM em diálogo livre com memória vetorial RAG não estruturada como motor de verdade causal ou ferramenta de predição pontual quantitativa. Conforme demonstrado na revisão de Taillandier et al. (2026) e nos testes de Palatsi et al. (2025) e Huynh et al. (2025), essa abordagem expõe o sistema ao *Micro-to-Macro Validity Gap*, à *Fluency Fallacy*, à regressão à persona média (*Average Persona Convergence* com viés WEIRD), à *sycophancy* induzida por RLHF/DPO e a distorções severas por idioma e escala de *payoffs*. No framework, agentes LLM não substituem regras contábeis nem planejadores matemáticos; quando acionados, operam como sub-rotinas delimitadas ou interfaces tradutoras sujeitas ao teste TOST.

### 3.2 Controle Automático em Produção (*Short-Loop*)

O framework concebe a EDT como um *long-loop Digital Twin* voltado à experimentação em *sandbox* seguro e à deliberação executiva humana. Portanto, **não está incluso** o fechamento automático de malha sobre sistemas corporativos reais (como disparo autônomo de pagamentos, alterações diretas em tabelas de ERP/CRM ou implantação automática de software em produção). Toda saída do `ImpactKnowledgeGraph` destina-se a fundamentar a decisão humana explícita de continuar, alterar ou interromper uma iniciativa.

### 3.3 Federação Ontológica Corporativa Completa (*OML*) na Largada

Seguindo o princípio *Involving before Evolving* (Fiter et al., 2026), não está inclusa na fase inicial a construção de uma espinha dorsal ontológica federada em *Ontological Modeling Language* (OML) cobrindo todos os departamentos da empresa. Exigir alinhamento semântico integral entre silos antes de entregar valor financeiro mensurável eleva o risco de rejeição organizacional; por isso, a v1 concentra-se no grafo temporal em memória alimentado pelo protocolo mínimo de um processo piloto.

### 3.4 Avaliação Baseada em Narrativas e Execuções Não Reprodutíveis

Estão fora do escopo métricas de sucesso apoiadas na coerência discursiva de explicações geradas por IA (prevenção ao *physics washing* e ao *Formal Ledger Camouflage*). Igualmente excluídos estão experimentos sem semente fixada (`seed`), sem controle de idioma (`prompt_language`), sem teto orçamentário (`budget_usd`), jogos iterados com horizonte insuficiente ($T \le 25$ rodadas) para estabilização estratégica e processos periféricos sem métricas financeiras rastreáveis por `evidence_id`.

Ao mesmo tempo em que essas restrições blindam a primeira versão do laboratório, elas delimitam exatamente os desafios que poderão ser atacados em ciclos evolutivos posteriores.

---

## 4. O que Pode Ser Incluso em Trabalhos Futuros (Fronteiras em Aberto)

À medida que a primeira bateria experimental no Google Colab consolidar os *baselines* determinístico-probabilísticos e validar as comparações híbridas, quatro frentes de expansão mapeadas na literatura poderão ser incorporadas em ciclos futuros.

### 4.1 Federação Multi-Gêmeos (*SoTS* / *OML*) e Comunicação Compatível com Incentivos

Em estágios posteriores de maturidade, o grafo único departamental pode evoluir para uma arquitetura federada de *Systems of Twinned Systems* (SoTS) utilizando contratos formais em *OML* capazes de detectar degradação de fidelidade quando fontes heterogêneas são combinadas. Esse avanço exigirá o desenvolvimento de **protocolos de comunicação compatíveis com incentivos** sob observabilidade parcial, permitindo que múltiplos gêmeos departamentais troquem sinais e coordenem recursos sem expor dados sensíveis nem sofrer colapso de coordenação.

### 4.2 Horizontes Longos ($> 100$ Rodadas), Topologia Dinâmica e Meia-Vida de Persona

Enquanto o escopo inicial opera sobre redes fixas por execução e horizontes moderados ($T > 25$), trabalhos futuros podem estender sistematicamente os experimentos em rede e *FAIRGAME* para **horizontes longos acima de 100 rodadas** com **evolução dinâmica de arestas** — modelando a formação e dissolução adaptativa de conexões (*homofilia* organizacional). Essa extensão demandará também mecanismos explícitos de externalização de estado e controle da **meia-vida de aderência à persona** ($\tau_{1/2}(PAS)$) e da homogeneização dinâmica ($DHI(t)$) para evitar a deriva longitudinal dos agentes.

### 4.3 Tratamento de *Misspecification* Tática e Compilação para *SLMs* (*LLM-as-Policy*)

Duas evoluções técnicas concentram-se na robustez e eficiência da camada de inteligência artificial:

* **Mitigação de *Misspecification* Tática:** Desenvolvimento de métodos formais para detectar e corrigir especificações incorretas quando estimativas ou probabilidades extraídas de textos por LLMs alimentam grafos de decisão tática em planejadores *MDP/Rollout*.
* **Destilação para *Small Language Models* (*LLM-as-Policy*):** Compilação *offline* de políticas validadas em modelos de linguagem locais compactos e especializados, preferencialmente sem ajuste conversacional (RLHF/DPO), reduzindo drasticamente a latência e o custo de API por rodada (`api_cost_usd`) sem comprometer a diversidade comportamental.

### 4.4 Integração com Telemetria Contínua, *Event Logs* Densos e *Time-Series Foundation Models*

Por fim, o framework pode ser conectado a fluxos reais de telemetria e registros de eventos (*event logs*) corporativos, automatizando a extração de *SD-Logs* em janelas temporais estáveis (como agregações de 7 dias no *PMSD*), a atualização bayesiana contínua em tempo quase real e o acoplamento de *Time-Series Foundation Models* (como *TimesFM 2.5*) com interfaces visuais editáveis por especialistas (*splines* e bandas de incerteza). Em conjunto, essa camada permitirá padronizar a proveniência histórica e a comparação longitudinal de múltiplos cenários ao longo do ciclo de vida real dos projetos.

Para que nenhuma dessas extensões reintroduza complexidade injustificada, sua incorporação futura deve ser regulada por critérios explícitos de governança.

---

## 5. Critérios de Governança para Promoção de Escopo

A transição de qualquer item listado em trabalhos futuros para o núcleo operacional do framework deve obedecer a um critério objetivo de promoção, impedindo que a arquitetura retorne ao excesso de complexidade:

1. **Comprovação de Insuficiência do Núcleo Atual:** A adição de um novo motor, ontologia federada ou horizonte estendido só se justifica quando os Níveis 1 a 4 (regras, Bayes-Monte Carlo, PMSD) ou a camada estratégica clássica (Shapley, equilíbrio analítico, *Active Inference*) falharem em explicar o fenômeno observado no *backtesting* histórico.
2. **Aprovação nos Contratos de Validação:** Todo novo componente deve respeitar integralmente os contratos `SharedDecisionObject` e `RoundLedger`, preservar as invariantes contábeis de entrada e demonstrar ganho estatístico não redundante frente ao *baseline* clássico no teste de equivalência **TOST** ($p < 0{,}05$) sob ablação de narrativa.
3. **Viabilidade Econômica e Rastreabilidade:** O custo computacional e financeiro adicional (`api_cost_usd` e `latency_ms`) deve permanecer compatível com o retorno analítico mensurado sobre os indicadores (`KPIIndicator`) ligados às decisões de negócio.
