"""Contrato de saída do PMSDEngine (UC-03).

Representa o resultado da simulação de fluxos agregados para um processo
ao longo do horizonte temporal, incluindo análise de ruptura de estoque.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field


class FlowSimulationResult(BaseModel):
    """Resultado da simulação PMSD para um processo ao longo do horizonte."""

    model_config = ConfigDict(extra="forbid")

    process_id: str
    horizon_months: int = Field(..., ge=1)

    # Séries temporais
    stock_series: List[float] = Field(..., description="fila_pedidos[t] (estoque)")
    flow_series: List[float] = Field(..., description="vazao_mensal[t] (flow)")
    saturation_series: List[float] = Field(..., description="saturacao[t] (σ)")
    unit_cost_series: List[float] = Field(..., description="custo_unitario[t] (BRL/unidade)")

    # Análise de ruptura de estoque
    stockout_series: List[bool] = Field(..., description="ruptura_estoque[t] (R[t])")
    backlog_series: List[float] = Field(..., description="backlog[t] (B[t])")
    stockout_months: List[int] = Field(..., description="Meses com ruptura (1-indexed)")
    max_backlog: float = Field(..., ge=0, description="Maior backlog acumulado")
    recovery_months: int = Field(..., ge=0, description="Meses para zerar backlog após última ruptura")

    # Metadados
    seed: int = Field(..., ge=0)
    initial_stock: float = Field(..., ge=0, description="Estoque inicial (t=0)")
    capacity: float = Field(..., ge=0, description="Capacidade mensal do processo")