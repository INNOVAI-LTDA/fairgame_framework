"""Contrato 3 (núcleo) — SharedDecisionObject (saída padronizada do motor de decisão)."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class SharedDecisionObject(BaseModel):
    """Objeto de decisão compartilhada emitido por qualquer DecisionEngine."""

    model_config = ConfigDict(extra="forbid")

    step_id: str
    policy_id: Optional[str] = None
    selected_action: str = Field(
        ..., description="APPROVE, ESCALATE ou BLOCK"
    )
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confiança [0, 1]")
    stance: str = Field(
        ..., description="cooperative, mixed_motive ou competitive"
    )
    sentiment: float = Field(..., ge=-1.0, le=1.0, description="Polaridade [-1, 1]")
    public_statement: str
    private_rationale: str