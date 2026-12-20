# 📄 Artefato: `R&D-DataContract-v2.md`

## 1. Propósito e Escopo
Este documento define a versão 2 do Contrato de Dados do Framework FAIRGAME (EDT + Teoria dos Jogos). Ele substitui integralmente a versão 1, incorporando as correções de nomenclatura, a inclusão de campos omitidos e as regras de sanitização identificadas durante o Estágio 1 (Protótipo *Throw-away*), resolvendo os gaps **G-01, G-02 e G-03**.

## 2. Regras de Normalização e Sanitização (Pré-condição de Ingestão)
Conforme identificado no gap **G-02**, o sistema deve aplicar uma transformação de normalização antes da validação do esquema:
- **Regra R-01 (Trim de Chaves):** Todas as chaves de objetos JSON devem ter espaços em branco no início e no final removidos (`key.strip()`) antes da validação Pydantic.
- **Regra R-02 (Encoding):** O arquivo de entrada deve estar estritamente em UTF-8.
- **Regra R-03 (Fallback de Arestas):** Se `edge_id` não estiver presente em uma aresta do grafo, o sistema deve gerá-lo deterministicamente como `"{source_id}->{target_id}:{relation_type}"`.

## 3. Especificação dos Contratos (Pydantic / JSON Schema)

### 3.1. Contrato Raiz (`FWInputContract`)
Ponto de entrada único para qualquer execução do framework.
```python
class FWInputContract(BaseModel):
    metadata: Dict[str, Any]               # Ex: dataset_name, version, generation_date
    enterprise_input: EnterpriseInput        # Contrato 1A: Dados operacionais
    experiment_config: ExperimentConfig      # Contrato 1B: Controle experimental
    temporal_knowledge_graph_seed: TemporalKnowledgeGraph  # Contrato 2: Grafo inicial (G-01 corrigido)
```

### 3.2. Contrato 1A: `EnterpriseInput` (Dados Operacionais)
*Alterações da v1: Adicionados `kpis` e `evidences` como opcionais (G-03).*
```python
class ProcessStep(BaseModel):
    step_id: str                             # Ex: "STEP-01"
    name: str
    process_id: str
    capability_id: str
    actor_id: str
    system_id: str
    monthly_volume: float = Field(..., ge=0)
    monthly_cost: float = Field(..., ge=0)
    team_hours: float = Field(..., ge=0)
    dist_params_lognormal: List[float] = Field(..., min_length=2, max_length=2) # [mu, sigma]

class Policy(BaseModel):
    policy_id: str                           # Ex: "POL-ALCADA-01"
    name: Optional[str] = None
    approval_limit: float = Field(..., ge=0)
    fuzzy_threshold: float = Field(..., ge=0, le=1) # θ ∈ [0,1]
    governed_steps: List[str]                # G-01 corrigido: era 'applies_to_steps'

class EnterpriseInput(BaseModel):
    org_id: str
    horizon_months: int = Field(..., ge=1)
    steps: List[ProcessStep]
    policies: List[Policy]
    kpis: Optional[List[Dict[str, Any]]] = None      # G-03 adicionado
    evidences: Optional[List[Dict[str, Any]]] = None # G-03 adicionado
```

### 3.3. Contrato 1B: `ExperimentConfig` (Controle Experimental)
*Alterações da v1: Estrutura expandida para suportar os campos reais do JSON (G-03).*
```python
class ScenarioLever(BaseModel):
    scenario_id: str
    initiative_budget: float = Field(..., ge=0)
    deploy_months: int = Field(..., ge=0)
    adoption_rate: float = Field(..., ge=0, le=1)

class ExperimentConfig(BaseModel):
    experiment_id: str                       # G-03 adicionado
    seed: int = Field(..., ge=0)
    n_rounds: int = Field(..., gt=25)        # T > 25 para jogos iterados
    mc_iterations: int = Field(default=10000, ge=100)
    prompt_language: str                     # G-03 adicionado (ex: "pt-BR")
    budget_usd: float = Field(..., gt=0)     # G-03 adicionado (G-05 mitigado)
    scenarios: List[ScenarioLever] = Field(default_factory=list)
```

### 3.4. Contrato 2: `TemporalKnowledgeGraph`
*Alterações da v1: Renomeado no contrato raiz para `temporal_knowledge_graph_seed` (G-01) e `edge_id` tornado opcional (G-03).*
```python
class GraphNode(BaseModel):
    node_id: str
    entity_type: str                         # Ex: "Processo", "Ator", "Sistema"
    static_attrs: Dict[str, Any]
    dynamic_state: Dict[str, Any]
    timestamp: datetime
    dist_params: Optional[List[float]] = None
    is_hub: bool = False

class GraphEdge(BaseModel):
    source_id: str
    target_id: str
    relation_type: str
    edge_id: Optional[str] = None            # G-03: Tornado opcional, gerado por R-03 se ausente

class TemporalKnowledgeGraph(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
```

## 4. Matriz de Rastreabilidade de Correções (v1 → v2)

| Gap Original | Ação no Contrato v2 | Seção de Referência |
|---|---|---|
| **G-01** (Nomenclatura) | `applies_to_steps` → `governed_steps`; `temporal_knowledge_graph` → `temporal_knowledge_graph_seed` | 3.2, 3.4 |
| **G-02** (Trailing Spaces) | Adicionada Regra R-01 de sanitização pré-validação como invariantes do sistema | 2 |
| **G-03** (Campos Ausentes) | Adicionados `experiment_id`, `n_rounds`, `prompt_language`, `budget_usd`, `kpis`, `evidences`; `edge_id` como `Optional` | 3.2, 3.3, 3.4 |

## 5. Validação e Próximos Passos
Este contrato v2 é agora a **fonte única da verdade estrutural** para o Estágio 2. Qualquer desvio no JSON de entrada deve ser tratado como erro de validação, a menos que uma nova versão deste contrato seja formalizada.

