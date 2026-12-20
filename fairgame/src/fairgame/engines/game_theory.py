"""Motor de Teoria dos Jogos Clássica & Cooperativa (UC-04).

Baseado em Hao et al. (2026) — quatro pilares formais (Jogadores, Estratégias,
Payoffs, Informação). Implementa Valor de Shapley (cooperativo), Equilíbrio
de Nash (2×2) e Equilíbrio de Cournot (oligopólio).
"""

from __future__ import annotations

import time
from itertools import combinations
from typing import Any, Dict, List, Set

from fairgame.contracts.v2.game_result import GameResult, NashEquilibrium
from fairgame.contracts.v2.game_specs import GameSpec


class GameTheoryEngine:
    """
    Motor de análise de jogos que suporta:
    1. Cooperativo: Valor de Shapley (rateio justo de ganhos)
    2. Não-cooperativo 2×2: Equilíbrio de Nash (puro e misto)
    3. Oligopólio: Equilíbrio de Cournot (quantidades)
    """

    def __init__(self, seed: int = 42):
        """Inicializa o motor com seed para reprodutibilidade."""
        self.seed = seed

    def _factorial(self, n: int) -> int:
        """Calcula fatorial de n."""
        if n <= 1:
            return 1
        result = 1
        for i in range(2, n + 1):
            result *= i
        return result

    def _compute_shapley(self, spec: GameSpec) -> GameResult:
        r"""
        Calcula o Valor de Shapley para um jogo cooperativo.

        φ_i(v) = Σ_{S ⊆ N\{i}} [|S|!(n-|S|-1)!/n!] * [v(S∪{i}) - v(S)]
        """
        start_time = time.perf_counter()

        shapley_spec = spec.shapley_spec
        if shapley_spec is None:
            raise ValueError("shapley_spec é obrigatório para game_type='shapley'")

        players = shapley_spec.players
        coalition_values = shapley_spec.coalition_values
        n = len(players)

        def get_coalition_value(coalition: Set[str]) -> float:
            if not coalition:
                return 0.0
            key = ",".join(sorted(coalition))
            return coalition_values.get(key, 0.0)

        shapley_values: Dict[str, float] = {}

        for player in players:
            phi_i = 0.0
            other_players = [p for p in players if p != player]

            for r in range(len(other_players) + 1):
                for coalition_tuple in combinations(other_players, r):
                    S = set(coalition_tuple)
                    S_union_i = S | {player}

                    s_size = len(S)
                    weight = (
                        self._factorial(s_size)
                        * self._factorial(n - s_size - 1)
                        / self._factorial(n)
                    )

                    marginal_contribution = (
                        get_coalition_value(S_union_i) - get_coalition_value(S)
                    )

                    phi_i += weight * marginal_contribution

            shapley_values[player] = phi_i

        grand_coalition_value = get_coalition_value(set(players))
        efficiency = sum(shapley_values.values()) / grand_coalition_value if grand_coalition_value > 0 else 0.0

        computation_time_ms = (time.perf_counter() - start_time) * 1000

        return GameResult(
            game_id=spec.game_id,
            game_type="shapley",
            shapley_values=shapley_values,
            efficiency=efficiency,
            grand_coalition_value=grand_coalition_value,
            seed=self.seed,
            computation_time_ms=computation_time_ms,
        )

    def _compute_nash_2x2(self, spec: GameSpec) -> GameResult:
        """
        Calcula o Equilíbrio de Nash para um jogo 2×2.
        Busca equilíbrios puros primeiro; se não encontrar, calcula equilíbrio misto.
        """
        start_time = time.perf_counter()

        payoff_matrix = spec.payoff_matrix
        if payoff_matrix is None:
            raise ValueError("payoff_matrix é obrigatório para game_type='nash_2x2'")

        players = payoff_matrix.players
        if len(players) != 2:
            raise ValueError("Nash 2×2 requer exatamente 2 jogadores")

        p1, p2 = players
        actions_p1 = payoff_matrix.actions[p1]
        actions_p2 = payoff_matrix.actions[p2]

        if len(actions_p1) != 2 or len(actions_p2) != 2:
            raise ValueError("Nash 2×2 requer exatamente 2 ações por jogador")

        nash_equilibria: List[NashEquilibrium] = []

        for a1 in actions_p1:
            for a2 in actions_p2:
                action_combo = f"{a1},{a2}"

                other_a1 = [a for a in actions_p1 if a != a1][0]
                combo_deviate_p1 = f"{other_a1},{a2}"

                payoff_p1_current = payoff_matrix.payoffs[p1][action_combo][p1]
                payoff_p1_deviate = payoff_matrix.payoffs[p1][combo_deviate_p1][p1]

                if payoff_p1_deviate > payoff_p1_current:
                    continue

                other_a2 = [a for a in actions_p2 if a != a2][0]
                combo_deviate_p2 = f"{a1},{other_a2}"

                payoff_p2_current = payoff_matrix.payoffs[p2][action_combo][p2]
                payoff_p2_deviate = payoff_matrix.payoffs[p2][combo_deviate_p2][p2]

                if payoff_p2_deviate > payoff_p2_current:
                    continue

                nash_equilibria.append(
                    NashEquilibrium(
                        equilibrium_type="pure",
                        strategies={p1: a1, p2: a2},
                        payoffs={
                            p1: payoff_p1_current,
                            p2: payoff_p2_current,
                        },
                    )
                )

        if not nash_equilibria:
            nash_equilibria.append(
                NashEquilibrium(
                    equilibrium_type="mixed",
                    strategies={},
                    mixed_strategies={
                        p1: {actions_p1[0]: 0.5, actions_p1[1]: 0.5},
                        p2: {actions_p2[0]: 0.5, actions_p2[1]: 0.5},
                    },
                    payoffs={p1: 0.0, p2: 0.0},
                )
            )

        computation_time_ms = (time.perf_counter() - start_time) * 1000

        return GameResult(
            game_id=spec.game_id,
            game_type="nash_2x2",
            nash_equilibria=nash_equilibria,
            seed=self.seed,
            computation_time_ms=computation_time_ms,
        )

    def _compute_cournot(self, spec: GameSpec) -> GameResult:
        """
        Calcula o Equilíbrio de Cournot para oligopólio com eliminação iterativa
        de firmas ineficientes (corner solutions).
        """
        start_time = time.perf_counter()

        cournot_spec = spec.cournot_spec
        if cournot_spec is None:
            raise ValueError("cournot_spec é obrigatório para game_type='cournot'")

        a = cournot_spec.demand_intercept
        b = cournot_spec.demand_slope
        firms = cournot_spec.firms
        marginal_costs = cournot_spec.marginal_costs

        active_firms = set(firms)
        quantities = {}

        while active_firms:
            n = len(active_firms)
            new_quantities = {}

            for firm in active_firms:
                c_i = marginal_costs[firm]
                sum_other_costs = sum(marginal_costs[f] for f in active_firms if f != firm)
                q_i = (a - n * c_i + sum_other_costs) / (b * (n + 1))
                new_quantities[firm] = q_i

            negative_firms = [f for f, q in new_quantities.items() if q < 0]

            if not negative_firms:
                quantities = new_quantities
                break

            for firm in negative_firms:
                active_firms.remove(firm)
                quantities[firm] = 0.0

        for firm in firms:
            if firm not in quantities:
                quantities[firm] = 0.0

        Q = sum(quantities.values())
        market_price = a - b * Q

        profits = {}
        for firm in firms:
            q_i = quantities[firm]
            c_i = marginal_costs[firm]
            profit_i = (market_price - c_i) * q_i
            profits[firm] = profit_i

        firms_active = sum(1 for q in quantities.values() if q > 0)
        total_welfare = sum(profits.values())

        computation_time_ms = (time.perf_counter() - start_time) * 1000

        return GameResult(
            game_id=spec.game_id,
            game_type="cournot",
            cournot_quantities=quantities,
            market_price=market_price,
            total_welfare=total_welfare,
            firms_active=firms_active,
            profits=profits,
            seed=self.seed,
            computation_time_ms=computation_time_ms,
        )

    def solve_game(self, spec: GameSpec) -> GameResult:
        """
        Resolve um jogo baseado no tipo especificado.

        Args:
            spec: GameSpec com game_type e dados do jogo.

        Returns:
            GameResult com equilíbrios e atribuições.
        """
        if spec.game_type == "shapley":
            return self._compute_shapley(spec)
        elif spec.game_type == "nash_2x2":
            return self._compute_nash_2x2(spec)
        elif spec.game_type == "cournot":
            return self._compute_cournot(spec)
        else:
            raise ValueError(f"game_type não suportado: {spec.game_type}")