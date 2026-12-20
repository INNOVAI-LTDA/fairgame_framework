"""Contrato de saída do GameTheoryEngine (UC-04).

Representa o resultado da análise de jogos cooperativos (Shapley) e
não-cooperativos (Nash, Cournot), incluindo atribuições de valor,
equilíbrios estratégicos e métricas de eficiência.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class NashEquilibrium(BaseModel):
    """Equilíbrio de Nash (puro ou misto) de um jogo 2×2."""

    model_config = ConfigDict(extra="forbid")

    equilibrium_type: str = Field(..., description="'pure' ou 'mixed'")
    strategies: Dict[str, str] = Field(
        ..., description="{player_id: action_id} para Nash puro"
    )
    mixed_strategies: Optional[Dict[str, Dict[str, float]]] = Field(
        default=None,
        description="{player_id: {action_id: probability}} para Nash misto",
    )
    payoffs: Dict[str, float] = Field(
        ..., description="{player_id: payoff_no_equilíbrio}"
    )


class GameResult(BaseModel):
    """Resultado da análise de um jogo pelo GameTheoryEngine."""

    model_config = ConfigDict(extra="forbid")

    game_id: str
    game_type: str = Field(
        ..., description="'shapley', 'nash_2x2' ou 'cournot'"
    )

    # Cooperativo (Shapley)
    shapley_values: Optional[Dict[str, float]] = Field(
        default=None, description="{player_id: phi_i}"
    )
    efficiency: Optional[float] = Field(
        default=None, description="sum(phi_i) / v(N) (deve ser 1.0)"
    )
    grand_coalition_value: Optional[float] = Field(
        default=None, description="v(N)"
    )

    # Não-cooperativo (Nash 2×2)
    nash_equilibria: Optional[List[NashEquilibrium]] = Field(
        default=None, description="Lista de equilíbrios encontrados"
    )

    # Cournot (oligopólio)
    cournot_quantities: Optional[Dict[str, float]] = Field(
        default=None, description="{firm_id: q_i*}"
    )
    market_price: Optional[float] = Field(
        default=None, description="P* = a - b*Q*"
    )
    total_welfare: Optional[float] = Field(
        default=None, description="Bem-estar total (soma dos lucros + excedente)"
    )
    firms_active: Optional[int] = Field(
        default=None, description="Número de firmas com q_i* > 0"
    )
    profits: Optional[Dict[str, float]] = Field(
        default=None, description="{firm_id: pi_i*}"
    )

    # Metadados
    seed: int = Field(..., ge=0)
    computation_time_ms: float = Field(..., ge=0)