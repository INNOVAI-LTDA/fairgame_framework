"""Contrato 4 — RoundLedger (registro de uma rodada de simulação)."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from .shared_decision import SharedDecisionObject


class RoundLedger(BaseModel):
    """Registro de uma rodada de simulação."""

    model_config = ConfigDict(extra="forbid")

    round_number: int = Field(..., ge=1)
    experiment_id: str
    scenario_id: str
    decisions: List[SharedDecisionObject]
    dt_emul_verified: bool = False
    dt_emul_rejected: bool = False
    llm_degraded: bool = False
    api_cost_usd: float = Field(default=0.0, ge=0)
    latency_ms: float = Field(default=0.0, ge=0)
    seed: int
    private_rationale_ablated: bool = False