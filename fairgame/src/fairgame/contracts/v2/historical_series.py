"""Contrato de dados históricos para calibração de motores estocásticos e PMSD.

Representa séries históricas de 6 meses para KPIs operacionais,
usadas para calibração MAP (UC-02) e backtesting (UC-03).
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, Field


class HistoricalDataPoint(BaseModel):
    """Ponto de dados histórico para um KPI."""

    model_config = ConfigDict(extra="forbid")

    month: str = Field(..., description="Mês no formato YYYY-MM (ex: '2026-06')")
    value: float = Field(..., ge=0, description="Valor do KPI no mês")


class HistoricalSeries(BaseModel):
    """Série histórica de 6 meses para calibração."""

    model_config = ConfigDict(extra="forbid")

    kpi_id: str = Field(..., description="Identificador do KPI (ex: 'monthly_volume', 'team_hours')")
    process_id: str = Field(..., description="Processo ao qual o KPI pertence")
    data_points: List[HistoricalDataPoint] = Field(
        ..., min_length=6, max_length=6, description="Exatamente 6 meses de dados"
    )