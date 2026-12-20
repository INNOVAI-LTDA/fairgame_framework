"""Contrato de saída do BayesianMCEngine (UC-02).

Representa projeções probabilísticas de um passo de processo, compatível
com ImpactEdge.delta_p10_p50_p90 (Contrato 5).
"""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class StepProjection(BaseModel):
    """Projeção probabilística de um único passo de processo."""

    model_config = ConfigDict(extra="forbid")

    step_id: str
    mu_prior: float = Field(..., description="Parâmetro μ antes da atualização MAP")
    sigma_prior: float = Field(..., description="Parâmetro σ antes da atualização MAP")
    mu_posterior: float = Field(..., description="Parâmetro μ após atualização MAP (ou igual ao prior se sem dados)")
    sigma_posterior: float = Field(..., description="Parâmetro σ após atualização MAP (ou igual ao prior se sem dados)")
    p10: float = Field(..., ge=0, description="Percentil 10 da distribuição projetada")
    p50: float = Field(..., ge=0, description="Percentil 50 (mediana) da distribuição projetada")
    p90: float = Field(..., ge=0, description="Percentil 90 da distribuição projetada")
    criticality_index: float = Field(..., ge=0, le=1, description="Índice de criticidade normalizado [0, 1]")
    overrun_probability: float = Field(..., ge=0, le=1, description="Probabilidade de estouro de prazo/orçamento [0, 1]")
    mc_iterations_used: int = Field(..., ge=1, description="Número de iterações Monte Carlo efetivamente executadas")
    seed_used: int = Field(..., ge=0, description="Seed utilizada para reprodutibilidade")


class MonteCarloProjection(BaseModel):
    """Resultado consolidado da execução do BayesianMCEngine."""

    model_config = ConfigDict(extra="forbid")

    experiment_id: str
    step_projections: List[StepProjection]
    total_mc_iterations: int = Field(..., ge=1)
    seed: int = Field(..., ge=0)
    map_update_applied: bool = Field(..., description="True se atualização MAP foi aplicada; False se usou apenas priors")