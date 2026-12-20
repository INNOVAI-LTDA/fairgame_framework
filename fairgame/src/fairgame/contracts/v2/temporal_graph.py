"""Contrato 2 — TemporalKnowledgeGraph (semente do grafo de conhecimento temporal)."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class GraphNode(BaseModel):
    """Nó do grafo de conhecimento temporal."""

    model_config = ConfigDict(extra="forbid")

    node_id: str
    entity_type: str = Field(
        ..., description="Ex: 'Processo', 'Ator', 'Sistema', 'Passo'"
    )
    static_attrs: Dict[str, Any]
    dynamic_state: Dict[str, Any]
    timestamp: datetime
    dist_params: Optional[List[float]] = None
    is_hub: bool = False


class GraphEdge(BaseModel):
    """Aresta do grafo de conhecimento temporal."""

    model_config = ConfigDict(extra="forbid")

    source_id: str
    target_id: str
    relation_type: str
    edge_id: Optional[str] = Field(
        default=None,
        description="Gerado deterministicamente por R-03 se ausente",
    )


class TopologySummary(BaseModel):
    """Resumo da topologia e identificação de hubs do grafo."""

    model_config = ConfigDict(extra="forbid")

    hub_threshold_top_pct: float = Field(..., ge=0.0, le=1.0, description="Percentil para definição de hub (ex: 0.10)")
    declared_hub_nodes: List[str] = Field(..., description="Lista explícita de nós marcados como hubs")


class TemporalKnowledgeGraph(BaseModel):
    """Grafo de conhecimento temporal (semente)."""

    model_config = ConfigDict(extra="forbid")

    timestamp: datetime = Field(..., description="Carimbo temporal da semente do grafo")
    topology_summary: TopologySummary
    nodes: List[GraphNode]
    edges: List[GraphEdge]