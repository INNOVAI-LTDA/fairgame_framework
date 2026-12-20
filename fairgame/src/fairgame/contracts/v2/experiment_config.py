"""Contrato 1B — ExperimentConfig (controle experimental)."""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field


class ScenarioLever(BaseModel):
    """Alavanca de cenário contrafactual (As-Is ou To-Be)."""

    model_config = ConfigDict(extra="forbid")

    scenario_id: str
    initiative_budget: float = Field(..., ge=0)
    deploy_months: int = Field(..., ge=0)
    adoption_rate: float = Field(..., ge=0, le=1, description="Taxa de adoção ∈ [0,1]")


class ExperimentConfig(BaseModel):
    """Parâmetros de controle do experimento."""

    model_config = ConfigDict(extra="forbid")

    experiment_id: str
    seed: int = Field(..., ge=0)
    n_rounds: int = Field(..., gt=25, description="T > 25 para jogos iterados")
    mc_iterations: int = Field(default=10000, ge=100)
    prompt_language: str
    budget_usd: float = Field(..., gt=0)
    scenarios: List[ScenarioLever] = Field(default_factory=list)