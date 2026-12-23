"""Motor de Jogos Iterativos (UC-06).

Implementa jogos repetidos com memória limitada, estratégias clássicas
(ALLC, ALLD, TFT, RANDOM, GRIM, PAVLOV) e torneios round-robin.

Baseado em:
- Axelrod (1984) — The Evolution of Cooperation
- Nowak (2006) — Five Rules for the Evolution of Cooperation
"""

from __future__ import annotations

import time
from typing import Dict, List, Optional, Tuple

import numpy as np

from fairgame.contracts.v2.game_specs import PayoffMatrix
from fairgame.contracts.v2.iterated_game import (
    GameHistory,
    IteratedGameSpec,
    RoundOutcome,
    Strategy,
    TournamentResult,
    TournamentSpec,
)


class _StrategyState:
    """Estado interno de uma estratégia durante um jogo.

    Mantém histórico de ações próprias e do oponente, além de flags
    específicas de cada estratégia (ex: GRIM trigger).
    """

    def __init__(self, strategy: Strategy, seed: int):
        self.strategy = strategy
        self.my_actions: List[str] = []
        self.opponent_actions: List[str] = []
        self._rng = np.random.default_rng(seed)
        # Flag específica para GRIM
        self._grim_triggered: bool = False

    def record(self, my_action: str, opponent_action: str) -> None:
        """Registra ações da rodada atual."""
        self.my_actions.append(my_action)
        self.opponent_actions.append(opponent_action)

    def decide(self) -> str:
        """Decide próxima ação baseado no histórico."""
        sid = self.strategy.strategy_id

        if sid == "ALLC":
            return "C"
        elif sid == "ALLD":
            return "D"
        elif sid == "TFT":
            if not self.opponent_actions:
                return "C"  # primeira rodada: coopera
            return self.opponent_actions[-1]
        elif sid == "RANDOM":
            return "C" if self._rng.random() < 0.5 else "D"
        elif sid == "GRIM":
            if self._grim_triggered:
                return "D"
            if self.opponent_actions and "D" in self.opponent_actions:
                self._grim_triggered = True
                return "D"
            return "C"
        elif sid == "PAVLOV":
            if not self.my_actions:
                return "C"  # primeira rodada: coopera
            # Win-stay, lose-shift simplificado: coopera se ambas fizeram mesma ação
            return "C" if self.my_actions[-1] == self.opponent_actions[-1] else "D"
        else:
            raise ValueError(f"Estratégia desconhecida: {sid}")


class IteratedGameEngine:
    """Motor de Jogos Iterativos (UC-06).

    Suporta jogos repetidos com memória limitada e torneios round-robin.
    """

    def __init__(self, seed: int = 42):
        """Inicializa o motor com seed para reprodutibilidade."""
        self.seed = seed
        self._rng = np.random.default_rng(seed)

    def _extract_payoffs(self, pm: PayoffMatrix) -> Dict[str, float]:
        """Extrai R, T, S, P da PayoffMatrix."""
        return {
            "R": pm.payoffs["P1"]["C,C"]["P1"],  # ambos cooperam
            "T": pm.payoffs["P1"]["D,C"]["P1"],  # P1 trai, P2 coopera
            "S": pm.payoffs["P1"]["C,D"]["P1"],  # P1 coopera, P2 trai
            "P": pm.payoffs["P1"]["D,D"]["P1"],  # ambos traem
        }

    def _compute_round_payoffs(
        self, action1: str, action2: str, payoff_values: Dict[str, float]
    ) -> Tuple[float, float]:
        """Calcula payoffs de uma rodada dado o perfil de ações."""
        if action1 == "C" and action2 == "C":
            return payoff_values["R"], payoff_values["R"]
        elif action1 == "D" and action2 == "C":
            return payoff_values["T"], payoff_values["S"]
        elif action1 == "C" and action2 == "D":
            return payoff_values["S"], payoff_values["T"]
        elif action1 == "D" and action2 == "D":
            return payoff_values["P"], payoff_values["P"]
        else:
            raise ValueError(f"Ações inválidas: {action1}, {action2}")

    def run_iterated_game(self, spec: IteratedGameSpec) -> GameHistory:
        """Executa um jogo iterativo entre 2 estratégias."""
        start_time = time.perf_counter()

        s1, s2 = spec.strategies
        sid1, sid2 = s1.strategy_id, s2.strategy_id

        # Gerar player_ids únicos para evitar colisão de chaves em dicionários
        if sid1 == sid2:
            pid1 = f"{sid1}_P1"
            pid2 = f"{sid2}_P2"
        else:
            pid1 = sid1
            pid2 = sid2
            
        player_ids = [pid1, pid2]

        # Inicializa estados das estratégias com seeds diferentes (mas determinísticos)
        state1 = _StrategyState(s1, seed=spec.seed)
        state2 = _StrategyState(s2, seed=spec.seed + 1)

        payoff_values = self._extract_payoffs(spec.payoff_matrix)

        rounds: List[RoundOutcome] = []
        total_payoffs = {pid1: 0.0, pid2: 0.0}
        cooperation_count = {pid1: 0, pid2: 0}

        for t in range(spec.n_rounds):
            # 1. Cada estratégia decide sua ação
            action1 = state1.decide()
            action2 = state2.decide()

            # 2. Calcular payoffs
            payoff1, payoff2 = self._compute_round_payoffs(action1, action2, payoff_values)

            # 3. Registrar rodada (usando player_ids)
            rounds.append(
                RoundOutcome(
                    round_number=t,
                    player_actions={pid1: action1, pid2: action2},
                    player_payoffs={pid1: payoff1, pid2: payoff2},
                )
            )

            # 4. Atualizar estatísticas
            total_payoffs[pid1] += payoff1
            total_payoffs[pid2] += payoff2
            if action1 == "C":
                cooperation_count[pid1] += 1
            if action2 == "C":
                cooperation_count[pid2] += 1

            # 5. Registrar ações nos estados
            state1.record(action1, action2)
            state2.record(action2, action1)

        # 6. Calcular estatísticas agregadas
        n_rounds = spec.n_rounds
        average_scores = {
            pid1: total_payoffs[pid1] / n_rounds,
            pid2: total_payoffs[pid2] / n_rounds,
        }
        cooperation_rate = {
            pid1: cooperation_count[pid1] / n_rounds,
            pid2: cooperation_count[pid2] / n_rounds,
        }

        computation_time_ms = (time.perf_counter() - start_time) * 1000

        return GameHistory(
            game_id=spec.game_id,
            strategy_ids=[sid1, sid2],
            player_ids=player_ids,
            rounds=rounds,
            total_scores=total_payoffs,
            average_scores=average_scores,
            cooperation_rate=cooperation_rate,
            total_rounds=n_rounds,
            seed=spec.seed,
        )

    def run_tournament(self, spec: TournamentSpec) -> TournamentResult:
        """Executa um torneio round-robin entre N estratégias.

        Cada par de estratégias joga n_rounds_per_match rodadas.

        Args:
            spec: Especificação do torneio.

        Returns:
            TournamentResult com histórico de todos os matches e ranking final.
        """
        start_time = time.perf_counter()

        strategies = spec.strategies
        n = len(strategies)
        match_histories: Dict[str, GameHistory] = {}
        final_scores: Dict[str, float] = {s.strategy_id: 0.0 for s in strategies}

        total_matches = 0
        total_rounds = 0

        # Round-robin: todos contra todos (sem repetir pares)
        for i in range(n):
            for j in range(i + 1, n):
                s1 = strategies[i]
                s2 = strategies[j]

                # Cria seed determinístico para este match específico
                match_seed = spec.seed + i * 1000 + j

                game_spec = IteratedGameSpec(
                    game_id=f"{s1.strategy_id}_vs_{s2.strategy_id}",
                    payoff_matrix=spec.payoff_matrix,
                    strategies=[s1, s2],
                    n_rounds=spec.n_rounds_per_match,
                    seed=match_seed,
                )

                history = self.run_iterated_game(game_spec)
                match_key = f"{s1.strategy_id}_vs_{s2.strategy_id}"
                match_histories[match_key] = history

                # Acumula scores
                final_scores[s1.strategy_id] += history.total_scores[s1.strategy_id]
                final_scores[s2.strategy_id] += history.total_scores[s2.strategy_id]

                total_matches += 1
                total_rounds += history.total_rounds

        # Ranking final (ordenado por score total, decrescente)
        final_ranking = sorted(
            final_scores.keys(), key=lambda sid: final_scores[sid], reverse=True
        )

        # Taxa de cooperação geral (média ponderada)
        total_cooperations = 0
        total_actions = 0
        for history in match_histories.values():
            for sid in history.strategy_ids:
                coop_count = int(round(history.cooperation_rate[sid] * history.total_rounds))
                total_cooperations += coop_count
                total_actions += history.total_rounds
        overall_cooperation_rate = total_cooperations / total_actions if total_actions > 0 else 0.0

        computation_time_ms = (time.perf_counter() - start_time) * 1000

        return TournamentResult(
            tournament_id=spec.tournament_id,
            strategy_ids=[s.strategy_id for s in strategies],
            match_histories=match_histories,
            final_scores=final_scores,
            final_ranking=final_ranking,
            overall_cooperation_rate=overall_cooperation_rate,
            total_matches=total_matches,
            total_rounds=total_rounds,
            seed=spec.seed,
            computation_time_ms=computation_time_ms,
        )