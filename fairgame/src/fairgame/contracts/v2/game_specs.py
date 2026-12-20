"""Contrato de entrada do GameTheoryEngine (UC-04).

Especificação de jogos cooperativos (Shapley) e não-cooperativos
(Nash 2×2, Cournot) baseada nos 4 pilares formais de Hao et al. (2026).
"""

from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class PayoffMatrix(BaseModel):
    """Matriz de payoffs para jogos 2×2."""

    model_config = ConfigDict(extra="forbid")

    game_type: str = Field(..., description="'nash_2x2'")
    players: List[str] = Field(..., min_length=2, max_length=2)
    actions: Dict[str, List[str]] = Field(
        ..., description="{player_id: [action_ids]}"
    )
    payoffs: Dict[str, Dict[str, Dict[str, float]]] = Field(
        ...,
        description="{player_id: {action_combo: {player_id: payoff}}}",
    )
    payoff_scale: float = Field(default=1.0, gt=0, description="Escala λ > 0")


class CournotSpec(BaseModel):
    """Especificação de jogo de Cournot (oligopólio)."""

    model_config = ConfigDict(extra="forbid")

    demand_intercept: float = Field(..., gt=0, description="Parâmetro 'a' da demanda P = a - bQ")
    demand_slope: float = Field(..., gt=0, description="Parâmetro 'b' da demanda P = a - bQ")
    firms: List[str] = Field(..., min_length=2, description="Lista de firmas")
    marginal_costs: Dict[str, float] = Field(
        ..., description="{firm_id: c_i} (custo marginal)"
    )


class ShapleySpec(BaseModel):
    """Especificação de jogo cooperativo (Valor de Shapley)."""

    model_config = ConfigDict(extra="forbid")

    players: List[str] = Field(..., min_length=2, description="Lista de jogadores")
    coalition_values: Dict[str, float] = Field(
        ...,
        description="{coalition_key: v(S)} onde coalition_key é string ordenada (ex: '1,2,3')",
    )


class GameSpec(BaseModel):
    """Especificação completa de um jogo para o GameTheoryEngine."""

    model_config = ConfigDict(extra="forbid")

    game_id: str
    game_type: str = Field(
        ..., description="'shapley', 'nash_2x2' ou 'cournot'"
    )

    # Especificações específicas por tipo (uma deve ser preenchida)
    payoff_matrix: Optional[PayoffMatrix] = None
    cournot_spec: Optional[CournotSpec] = None
    shapley_spec: Optional[ShapleySpec] = None

    # Metadados
    n_rounds: Optional[int] = Field(default=None, gt=0)
    neighborhood: Optional[Dict[str, List[str]]] = None