"""Contrato 5 — ImpactKnowledgeGraph e AuditMetrics (consolidação de impactos)."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from pydantic import BaseModel, ConfigDict, Field


class ImpactEdge(BaseModel):
    """Aresta de impacto entre cenários As-Is e To-Be."""

    model_config = ConfigDict(extra="forbid")

    edge_id: str
    source_scenario: str
    target_scenario: str
    delta_p10: float
    delta_p50: float
    delta_p90: float
    payback_month_range: Tuple[float, float]
    shapley_attribution: Dict[str, float]


class AuditMetrics(BaseModel):
    """Métricas de auditoria da simulação."""

    model_config = ConfigDict(extra="forbid")

    tost_equivalent: bool
    wasserstein_dist: float = Field(..., ge=0)
    inferred_intent: Optional[str] = None
    calibration_passed: Optional[bool] = None
    total_api_cost_usd: float = Field(default=0.0, ge=0)
    total_latency_ms: float = Field(default=0.0, ge=0)


class ImpactKnowledgeGraph(BaseModel):
    """Grafo de impacto consolidado."""

    model_config = ConfigDict(extra="forbid")

    experiment_id: str
    edges: List[ImpactEdge]
    audit_metrics: AuditMetrics