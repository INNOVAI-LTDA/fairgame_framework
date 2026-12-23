"""Contratos de dados para Jogos Iterativos (UC-06).

Define estratégias, especificações de jogos iterativos, resultados de rodadas,
históricos de jogos e torneios round-robin, seguindo a literatura clássica
de Axelrod (1984) e Nowak (2006).
"""

from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from fairgame.contracts.v2.game_specs import PayoffMatrix


# -----------------------------------------------------------------------------
# Contrato: Strategy
# -----------------------------------------------------------------------------


class Strategy(BaseModel):
    """Estratégia de jogo iterativo.

    Cada estratégia possui um identificador único, um nome legível e uma
    profundidade de memória (quantas rodadas anteriores são consideradas
    para tomada de decisão). memory_depth = -1 indica memória infinita.
    """

    model_config = ConfigDict(extra="forbid")

    strategy_id: str = Field(..., description="Identificador único da estratégia")
    name: str = Field(..., description="Nome legível da estratégia")
    memory_depth: int = Field(
        ...,
        ge=-1,
        description="Profundidade de memória (-1 = infinita)",
    )

    # ------------------------------------------------------------------
    # Factory methods para estratégias clássicas
    # ------------------------------------------------------------------

    @classmethod
    def all_cooperate(cls) -> "Strategy":
        """Always Cooperate (ALLC): coopera em todas as rodadas."""
        return cls(strategy_id="ALLC", name="Always Cooperate", memory_depth=0)

    @classmethod
    def all_defect(cls) -> "Strategy":
        """Always Defect (ALLD): trai em todas as rodadas."""
        return cls(strategy_id="ALLD", name="Always Defect", memory_depth=0)

    @classmethod
    def tit_for_tat(cls) -> "Strategy":
        """Tit-for-Tat (TFT): coopera na primeira rodada, depois copia o oponente."""
        return cls(strategy_id="TFT", name="Tit-for-Tat", memory_depth=1)

    @classmethod
    def random(cls) -> "Strategy":
        """Random: escolhe C ou D com probabilidade 50% cada."""
        return cls(strategy_id="RANDOM", name="Random", memory_depth=0)

    @classmethod
    def grim_trigger(cls) -> "Strategy":
        """Grim Trigger: coopera até primeira traição do oponente, depois trai sempre."""
        return cls(strategy_id="GRIM", name="Grim Trigger", memory_depth=-1)

    @classmethod
    def pavlov(cls) -> "Strategy":
        """Pavlov (Win-Stay, Lose-Shift): coopera se ambas fizeram mesma ação."""
        return cls(strategy_id="PAVLOV", name="Pavlov", memory_depth=1)

    @classmethod
    def get_classic_strategies(cls) -> List["Strategy"]:
        """Retorna lista das 6 estratégias clássicas."""
        return [
            cls.all_cooperate(),
            cls.all_defect(),
            cls.tit_for_tat(),
            cls.random(),
            cls.grim_trigger(),
            cls.pavlov(),
        ]


# -----------------------------------------------------------------------------
# Contrato: IteratedGameSpec
# -----------------------------------------------------------------------------


class IteratedGameSpec(BaseModel):
    """Especificação de um jogo iterativo entre 2 estratégias."""

    model_config = ConfigDict(extra="forbid")

    game_id: str
    payoff_matrix: PayoffMatrix
    strategies: List[Strategy] = Field(..., min_length=2, max_length=2)
    n_rounds: int = Field(..., ge=1, le=10000)
    seed: int = Field(default=42, ge=0)

    @model_validator(mode="after")
    def validate_payoff_matrix_is_pd(self) -> "IteratedGameSpec":
        """Valida que a matriz satisfaz condições de Dilema do Prisioneiro."""
        pm = self.payoff_matrix
        if pm.game_type != "nash_2x2":
            raise ValueError(
                f"PayoffMatrix deve ser 'nash_2x2', recebido '{pm.game_type}'"
            )

        # Extrai R, T, S, P da matriz
        R = pm.payoffs["P1"]["C,C"]["P1"]
        T = pm.payoffs["P1"]["D,C"]["P1"]
        S = pm.payoffs["P1"]["C,D"]["P1"]
        P = pm.payoffs["P1"]["D,D"]["P1"]

        if not (T > R > P > S):
            raise ValueError(
                f"Payoffs não satisfazem T > R > P > S: T={T}, R={R}, P={P}, S={S}"
            )
        if not (2 * R > T + S):
            raise ValueError(
                f"Payoffs não satisfazem 2R > T + S: 2R={2*R}, T+S={T+S}"
            )

        return self


# -----------------------------------------------------------------------------
# Contrato: RoundOutcome
# -----------------------------------------------------------------------------


class RoundOutcome(BaseModel):
    """Resultado de uma rodada de jogo iterativo."""

    model_config = ConfigDict(extra="forbid")

    round_number: int = Field(..., ge=0)
    player_actions: Dict[str, str] = Field(
        ..., description="{strategy_id: action}"
    )
    player_payoffs: Dict[str, float] = Field(
        ..., description="{strategy_id: payoff}"
    )


# -----------------------------------------------------------------------------
# Contrato: GameHistory
# -----------------------------------------------------------------------------


class GameHistory(BaseModel):
    """Histórico completo de um jogo iterativo entre 2 jogadores."""

    model_config = ConfigDict(extra="forbid")

    game_id: str
    strategy_ids: List[str] = Field(..., min_length=2, max_length=2, description="Estratégias usadas (podem ser iguais)")
    player_ids: List[str] = Field(..., min_length=2, max_length=2, description="Identificadores únicos dos jogadores nesta partida (ex: 'TFT_P1', 'TFT_P2')")
    rounds: List[RoundOutcome]

    # Estatísticas agregadas (indexadas por player_id)
    total_scores: Dict[str, float] = Field(..., description="Score acumulado por jogador")
    average_scores: Dict[str, float] = Field(..., description="Score médio por rodada por jogador")
    cooperation_rate: Dict[str, float] = Field(..., description="Taxa de cooperação por jogador")
    total_rounds: int = Field(..., ge=1)

    # Metadados
    seed: int = Field(..., ge=0)

    @model_validator(mode="after")
    def validate_statistics(self) -> "GameHistory":
        """Valida invariantes das estatísticas agregadas."""
        import math

        # Todos os player_ids devem estar presentes nos dicionários
        for pid in self.player_ids:
            if pid not in self.total_scores:
                raise ValueError(f"player_id '{pid}' ausente em total_scores")
            if pid not in self.average_scores:
                raise ValueError(f"player_id '{pid}' ausente em average_scores")
            if pid not in self.cooperation_rate:
                raise ValueError(f"player_id '{pid}' ausente em cooperation_rate")

        # Taxa de cooperação ∈ [0, 1]
        for pid, rate in self.cooperation_rate.items():
            if not (0.0 <= rate <= 1.0):
                raise ValueError(f"cooperation_rate[{pid}] = {rate} fora de [0, 1]")

        # total_rounds == len(rounds)
        if self.total_rounds != len(self.rounds):
            raise ValueError(f"total_rounds ({self.total_rounds}) != len(rounds) ({len(self.rounds)})")

        # Score total ≈ soma dos payoffs por rodada (tolerância numérica)
        for pid in self.player_ids:
            computed_sum = sum(r.player_payoffs[pid] for r in self.rounds)
            if not math.isclose(self.total_scores[pid], computed_sum, abs_tol=1e-6):
                raise ValueError(f"total_scores[{pid}] != soma de payoffs")

        # average_score ≈ total_score / n_rounds
        for pid in self.player_ids:
            expected_avg = self.total_scores[pid] / self.total_rounds
            if not math.isclose(self.average_scores[pid], expected_avg, rel_tol=1e-6):
                raise ValueError(f"average_scores[{pid}] != expected {expected_avg}")

        return self


# -----------------------------------------------------------------------------
# Contrato: TournamentSpec
# -----------------------------------------------------------------------------


class TournamentSpec(BaseModel):
    """Especificação de um torneio round-robin."""

    model_config = ConfigDict(extra="forbid")

    tournament_id: str
    payoff_matrix: PayoffMatrix
    strategies: List[Strategy] = Field(..., min_length=2)
    n_rounds_per_match: int = Field(..., ge=1, le=10000)
    seed: int = Field(default=42, ge=0)

    @model_validator(mode="after")
    def validate_payoff_matrix_is_pd(self) -> "TournamentSpec":
        """Valida que a matriz satisfaz condições de Dilema do Prisioneiro."""
        pm = self.payoff_matrix
        if pm.game_type != "nash_2x2":
            raise ValueError(
                f"PayoffMatrix deve ser 'nash_2x2', recebido '{pm.game_type}'"
            )

        R = pm.payoffs["P1"]["C,C"]["P1"]
        T = pm.payoffs["P1"]["D,C"]["P1"]
        S = pm.payoffs["P1"]["C,D"]["P1"]
        P = pm.payoffs["P1"]["D,D"]["P1"]

        if not (T > R > P > S):
            raise ValueError(
                f"Payoffs não satisfazem T > R > P > S: T={T}, R={R}, P={P}, S={S}"
            )
        if not (2 * R > T + S):
            raise ValueError(
                f"Payoffs não satisfazem 2R > T + S: 2R={2*R}, T+S={T+S}"
            )

        return self


# -----------------------------------------------------------------------------
# Contrato: TournamentResult
# -----------------------------------------------------------------------------


class TournamentResult(BaseModel):
    """Resultado de um torneio round-robin."""

    model_config = ConfigDict(extra="forbid")

    tournament_id: str
    strategy_ids: List[str]

    # Resultados por match (chave: "{S1}_vs_{S2}")
    match_histories: Dict[str, GameHistory]

    # Resultados agregados
    final_scores: Dict[str, float] = Field(
        ..., description="Score total por estratégia no torneio"
    )
    final_ranking: List[str] = Field(
        ..., description="Estratégias ordenadas por score (maior primeiro)"
    )

    # Métricas do torneio
    overall_cooperation_rate: float = Field(..., ge=0.0, le=1.0)
    total_matches: int = Field(..., ge=1)
    total_rounds: int = Field(..., ge=1)

    # Metadados
    seed: int = Field(..., ge=0)
    computation_time_ms: float = Field(..., ge=0)

    @model_validator(mode="after")
    def validate_tournament_invariants(self) -> "TournamentResult":
        """Valida invariantes do torneio."""
        import math

        n = len(self.strategy_ids)
        expected_matches = n * (n - 1) // 2

        # Número correto de matches
        if len(self.match_histories) != expected_matches:
            raise ValueError(
                f"total_matches ({len(self.match_histories)}) != "
                f"esperado ({expected_matches}) para {n} estratégias"
            )

        # Ranking tem todas as estratégias
        if set(self.final_ranking) != set(self.strategy_ids):
            raise ValueError(
                f"final_ranking não contém todas as estratégias"
            )

        # Ranking ordenado por score (decrescente)
        for i in range(len(self.final_ranking) - 1):
            s1 = self.final_ranking[i]
            s2 = self.final_ranking[i + 1]
            if self.final_scores[s1] + 1e-9 < self.final_scores[s2]:
                raise ValueError(
                    f"Ranking incorreto: {s1} (score={self.final_scores[s1]}) "
                    f"deveria estar antes de {s2} (score={self.final_scores[s2]})"
                )

        # Todos os strategy_ids presentes em final_scores
        for sid in self.strategy_ids:
            if sid not in self.final_scores:
                raise ValueError(f"strategy_id '{sid}' ausente em final_scores")

        # total_rounds = total_matches * n_rounds_per_match
        # (inferido a partir dos match_histories)
        if self.match_histories:
            first_history = next(iter(self.match_histories.values()))
            rounds_per_match = first_history.total_rounds
            expected_total_rounds = expected_matches * rounds_per_match
            if self.total_rounds != expected_total_rounds:
                raise ValueError(
                    f"total_rounds ({self.total_rounds}) != "
                    f"esperado ({expected_total_rounds})"
                )

        return self