"""Contrato 1A — EnterpriseInput (dados operacionais da organização)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ProcessStep(BaseModel):
    """Passo de processo operacional com métricas e parâmetros estocásticos."""

    model_config = ConfigDict(extra="forbid")

    step_id: str = Field(..., description="Identificador único do passo (ex: STEP-01)")
    name: str
    process_id: str
    capability_id: str
    actor_id: str
    system_id: str
    monthly_volume: float = Field(..., ge=0, description="Volume mensal >= 0")
    monthly_cost: float = Field(..., ge=0, description="Custo mensal em BRL >= 0")
    team_hours: float = Field(..., ge=0, description="Horas da equipe >= 0")
    dist_params_lognormal: List[float] = Field(
        ...,
        min_length=2,
        max_length=2,
        description="Parâmetros [mu, sigma] da distribuição lognormal",
    )


class Policy(BaseModel):
    """Política de governança (alçada, compliance ou 3-Way Match)."""

    model_config = ConfigDict(extra="forbid")

    policy_id: str
    name: Optional[str] = None
    approval_limit: float = Field(..., ge=0, description="Limite financeiro de alçada")
    fuzzy_threshold: float = Field(
        ..., ge=0, le=1, description="Limiar de pertinência fuzzy θ ∈ [0,1]"
    )
    governed_steps: List[str] = Field(
        ..., description="Lista de step_ids governados pela política"
    )


class EnterpriseInput(BaseModel):
    """Dados operacionais da organização."""

    model_config = ConfigDict(extra="forbid")

    org_id: str
    horizon_months: int = Field(..., ge=1)
    steps: List[ProcessStep]
    policies: List[Policy]
    kpis: Optional[List[Dict[str, Any]]] = None
    evidences: Optional[List[Dict[str, Any]]] = None