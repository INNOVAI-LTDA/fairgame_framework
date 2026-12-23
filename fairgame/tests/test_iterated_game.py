"""Testes do IteratedGameEngine (UC-06) baseados nos critérios de aceitação.

Rastreabilidade: R&D-UC06-AcceptanceCriteria.md (CA-01 a CA-10).
Ground truth analítico baseado em Axelrod (1984) — The Evolution of Cooperation.
"""

from __future__ import annotations

import math
import time

import pytest

from fairgame.contracts.v2 import (
    GameHistory,
    IteratedGameSpec,
    PayoffMatrix,
    Strategy,
    TournamentResult,
    TournamentSpec,
)
from fairgame.engines import IteratedGameEngine


# -----------------------------------------------------------------------------
# Fixtures
# -----------------------------------------------------------------------------


@pytest.fixture
def pd_matrix() -> PayoffMatrix:
    """PayoffMatrix do Dilema do Prisioneiro clássico (Axelrod 1984).

    R=3, T=5, S=0, P=1.
    Valida: T > R > P > S (5 > 3 > 1 > 0) e 2R > T+S (6 > 5).
    """
    return PayoffMatrix(
        game_type="nash_2x2",
        players=["P1", "P2"],
        actions={"P1": ["C", "D"], "P2": ["C", "D"]},
        payoffs={
            "P1": {
                "C,C": {"P1": 3.0, "P2": 3.0},
                "C,D": {"P1": 0.0, "P2": 5.0},
                "D,C": {"P1": 5.0, "P2": 0.0},
                "D,D": {"P1": 1.0, "P2": 1.0},
            },
            "P2": {
                "C,C": {"P1": 3.0, "P2": 3.0},
                "C,D": {"P1": 0.0, "P2": 5.0},
                "D,C": {"P1": 5.0, "P2": 0.0},
                "D,D": {"P1": 1.0, "P2": 1.0},
            },
        },
    )


@pytest.fixture
def engine() -> IteratedGameEngine:
    """Motor de jogos iterativos com seed fixo."""
    return IteratedGameEngine(seed=42)


# -----------------------------------------------------------------------------
# CA-01: Motor executa N rodadas conforme especificado
# -----------------------------------------------------------------------------


class TestCA01_N_Rounds:
    def test_iterated_game_executes_n_rounds(self, engine, pd_matrix):
        """CA-01: O motor executa exatamente N rodadas."""
        spec = IteratedGameSpec(
            game_id="test_n_rounds",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.tit_for_tat(), Strategy.tit_for_tat()],
            n_rounds=50,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        assert history.total_rounds == 50
        assert len(history.rounds) == 50

    def test_tournament_executes_correct_total_rounds(self, engine, pd_matrix):
        """CA-01: Torneio executa n_matches × n_rounds_per_match rodadas."""
        spec = TournamentSpec(
            tournament_id="test_tournament_rounds",
            payoff_matrix=pd_matrix,
            strategies=[
                Strategy.all_cooperate(),
                Strategy.all_defect(),
                Strategy.tit_for_tat(),
            ],
            n_rounds_per_match=100,
            seed=42,
        )
        result = engine.run_tournament(spec)

        # 3 estratégias → 3 matches (C(3,2) = 3)
        assert result.total_matches == 3
        assert result.total_rounds == 300  # 3 × 100


# -----------------------------------------------------------------------------
# CA-02: Payoffs calculados corretamente (ground truth analítico)
# -----------------------------------------------------------------------------


class TestCA02_PayoffsCorrect:
    def test_tft_vs_tft_cooperation(self, engine, pd_matrix):
        """CA-02: TFT vs TFT → ambos cooperam sempre → score = 600 cada (200 rodadas)."""
        spec = IteratedGameSpec(
            game_id="TFT_vs_TFT",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.tit_for_tat(), Strategy.tit_for_tat()],
            n_rounds=200,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        pid1, pid2 = history.player_ids
        assert math.isclose(history.total_scores[pid1], 600.0, abs_tol=1e-6)
        assert math.isclose(history.total_scores[pid2], 600.0, abs_tol=1e-6)

    def test_tft_vs_alld_exploitation(self, engine, pd_matrix):
        """CA-02: TFT vs ALLD → TFT coopera na 1ª rodada, depois ambos traem.

        Rodada 1: TFT=C, ALLD=D → TFT=0, ALLD=5
        Rodadas 2-200: TFT=D, ALLD=D → TFT=1, ALLD=1 (199 rodadas)
        Score TFT: 0 + 199 = 199
        Score ALLD: 5 + 199 = 204
        """
        spec = IteratedGameSpec(
            game_id="TFT_vs_ALLD",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.tit_for_tat(), Strategy.all_defect()],
            n_rounds=200,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        tft_pid = [p for p in history.player_ids if "TFT" in p][0]
        alld_pid = [p for p in history.player_ids if "ALLD" in p][0]

        assert math.isclose(history.total_scores[tft_pid], 199.0, abs_tol=1e-6)
        assert math.isclose(history.total_scores[alld_pid], 204.0, abs_tol=1e-6)

    def test_allc_vs_alld_total_exploitation(self, engine, pd_matrix):
        """CA-02: ALLC vs ALLD → ALLC sempre coopera, ALLD sempre trai.

        Score ALLC: 200 × 0 = 0
        Score ALLD: 200 × 5 = 1000
        """
        spec = IteratedGameSpec(
            game_id="ALLC_vs_ALLD",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.all_cooperate(), Strategy.all_defect()],
            n_rounds=200,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        allc_pid = [p for p in history.player_ids if "ALLC" in p][0]
        alld_pid = [p for p in history.player_ids if "ALLD" in p][0]

        assert math.isclose(history.total_scores[allc_pid], 0.0, abs_tol=1e-6)
        assert math.isclose(history.total_scores[alld_pid], 1000.0, abs_tol=1e-6)

    def test_round_payoffs_match_matrix(self, engine, pd_matrix):
        """CA-02: Cada rodada tem payoffs consistentes com a matriz."""
        spec = IteratedGameSpec(
            game_id="round_payoffs_check",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.tit_for_tat(), Strategy.all_defect()],
            n_rounds=10,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        # Rodada 0: TFT=C, ALLD=D → TFT=S=0, ALLD=T=5
        r0 = history.rounds[0]
        tft_pid = [p for p in history.player_ids if "TFT" in p][0]
        alld_pid = [p for p in history.player_ids if "ALLD" in p][0]

        assert r0.player_actions[tft_pid] == "C"
        assert r0.player_actions[alld_pid] == "D"
        assert math.isclose(r0.player_payoffs[tft_pid], 0.0, abs_tol=1e-9)
        assert math.isclose(r0.player_payoffs[alld_pid], 5.0, abs_tol=1e-9)

        # Rodada 1+: TFT=D, ALLD=D → ambos P=1
        for t in range(1, 10):
            rt = history.rounds[t]
            assert rt.player_actions[tft_pid] == "D"
            assert rt.player_actions[alld_pid] == "D"
            assert math.isclose(rt.player_payoffs[tft_pid], 1.0, abs_tol=1e-9)
            assert math.isclose(rt.player_payoffs[alld_pid], 1.0, abs_tol=1e-9)


# -----------------------------------------------------------------------------
# CA-03: Score total = soma de payoffs por rodada (invariante)
# -----------------------------------------------------------------------------


class TestCA03_ScoreInvariant:
    def test_total_score_equals_sum_of_round_payoffs(self, engine, pd_matrix):
        """CA-03: Score total = soma de payoffs por rodada (tolerância numérica)."""
        spec = IteratedGameSpec(
            game_id="score_invariant",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.tit_for_tat(), Strategy.random()],
            n_rounds=100,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        for pid in history.player_ids:
            computed_sum = sum(r.player_payoffs[pid] for r in history.rounds)
            assert math.isclose(history.total_scores[pid], computed_sum, abs_tol=1e-6)

    def test_average_score_equals_total_divided_by_rounds(self, engine, pd_matrix):
        """CA-03: average_score = total_score / n_rounds."""
        spec = IteratedGameSpec(
            game_id="avg_score_invariant",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.grim_trigger(), Strategy.pavlov()],
            n_rounds=150,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        for pid in history.player_ids:
            expected_avg = history.total_scores[pid] / history.total_rounds
            assert math.isclose(
                history.average_scores[pid], expected_avg, rel_tol=1e-6
            )


# -----------------------------------------------------------------------------
# CA-04: Taxa de cooperação ∈ [0, 1]
# -----------------------------------------------------------------------------


class TestCA04_CooperationRate:
    def test_cooperation_rate_in_unit_interval(self, engine, pd_matrix):
        """CA-04: Taxa de cooperação ∈ [0, 1] para todas as estratégias."""
        spec = IteratedGameSpec(
            game_id="coop_rate_unit",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.tit_for_tat(), Strategy.random()],
            n_rounds=200,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        for pid, rate in history.cooperation_rate.items():
            assert 0.0 <= rate <= 1.0, f"cooperation_rate[{pid}] = {rate} fora de [0, 1]"

    def test_cooperation_rate_matches_action_count(self, engine, pd_matrix):
        """CA-04: coop_rate = (# ações C) / n_rounds."""
        spec = IteratedGameSpec(
            game_id="coop_rate_count",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.all_cooperate(), Strategy.all_defect()],
            n_rounds=100,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        allc_pid = [p for p in history.player_ids if "ALLC" in p][0]
        alld_pid = [p for p in history.player_ids if "ALLD" in p][0]

        assert math.isclose(history.cooperation_rate[allc_pid], 1.0, abs_tol=1e-6)
        assert math.isclose(history.cooperation_rate[alld_pid], 0.0, abs_tol=1e-6)


# -----------------------------------------------------------------------------
# CA-05: Torneio round-robin executa todos os pares
# -----------------------------------------------------------------------------


class TestCA05_RoundRobin:
    def test_tournament_executes_all_pairs(self, engine, pd_matrix):
        """CA-05: Torneio com N estratégias executa C(N,2) matches."""
        for n_strategies in [2, 3, 4, 5]:
            strategies = Strategy.get_classic_strategies()[:n_strategies]
            spec = TournamentSpec(
                tournament_id=f"round_robin_{n_strategies}",
                payoff_matrix=pd_matrix,
                strategies=strategies,
                n_rounds_per_match=50,
                seed=42,
            )
            result = engine.run_tournament(spec)

            expected_matches = n_strategies * (n_strategies - 1) // 2
            assert result.total_matches == expected_matches
            assert len(result.match_histories) == expected_matches


# -----------------------------------------------------------------------------
# CA-06: Ranking final ordenado por score total
# -----------------------------------------------------------------------------


class TestCA06_RankingOrdered:
    def test_ranking_is_sorted_by_score_descending(self, engine, pd_matrix):
        """CA-06: Ranking final está ordenado por score total (decrescente)."""
        spec = TournamentSpec(
            tournament_id="ranking_check",
            payoff_matrix=pd_matrix,
            strategies=Strategy.get_classic_strategies()[:4],
            n_rounds_per_match=100,
            seed=42,
        )
        result = engine.run_tournament(spec)

        for i in range(len(result.final_ranking) - 1):
            s1 = result.final_ranking[i]
            s2 = result.final_ranking[i + 1]
            # Permite empates (tolerância numérica)
            assert result.final_scores[s1] + 1e-9 >= result.final_scores[s2]

    def test_ranking_contains_all_strategies(self, engine, pd_matrix):
        """CA-06: Ranking contém todas as estratégias do torneio."""
        strategies = Strategy.get_classic_strategies()[:5]
        spec = TournamentSpec(
            tournament_id="ranking_all",
            payoff_matrix=pd_matrix,
            strategies=strategies,
            n_rounds_per_match=50,
            seed=42,
        )
        result = engine.run_tournament(spec)

        assert set(result.final_ranking) == set(s.strategy_id for s in strategies)
        assert len(result.final_ranking) == len(strategies)


# -----------------------------------------------------------------------------
# CA-07: Resultado de torneio específico (subconjunto de 4 estratégias)
# -----------------------------------------------------------------------------


class TestCA07_TournamentOutcome:
    def test_four_strategy_tournament_specific_ranking(self, engine, pd_matrix):
        """CA-07: Torneio com ALLC, ALLD, TFT, RANDOM → ranking específico.

        Nota: Neste subconjunto específico (sem outras estratégias 'boas'),
        ALLD vence por explorar ALLC intensamente. Este é o resultado
        matematicamente correto para este subconjunto, diferente do torneio
        original de Axelrod (63 estratégias) onde TFT vence.
        """
        spec = TournamentSpec(
            tournament_id="AXELROD_SUBSET_4",
            payoff_matrix=pd_matrix,
            strategies=[
                Strategy.all_cooperate(),
                Strategy.all_defect(),
                Strategy.tit_for_tat(),
                Strategy.random(),
            ],
            n_rounds_per_match=200,
            seed=42,
        )
        result = engine.run_tournament(spec)

        # Ranking esperado: ALLD > RANDOM > TFT > ALLC
        assert result.final_ranking[0] == "ALLD"
        assert result.final_ranking[1] == "RANDOM"
        assert result.final_ranking[2] == "TFT"
        assert result.final_ranking[3] == "ALLC"

        # ALLC deve ter o menor score (explorada por todas)
        assert result.final_scores["ALLC"] < result.final_scores["TFT"]
        assert result.final_scores["ALLC"] < result.final_scores["ALLD"]

    def test_tournament_with_nice_strategies_all_cooperate(self, engine, pd_matrix):
        """CA-07: Torneio com estratégias 'boas' (nice) → todas empatam.

        Quando o torneio tem apenas estratégias que cooperam inicialmente
        (TFT, PAVLOV, GRIM, ALLC), todas cooperam mutuamente e têm o mesmo score.
        Isso demonstra que TFT performa tão bem quanto qualquer outra estratégia
        'boa' em ambientes cooperativos.
        """
        spec = TournamentSpec(
            tournament_id="NICE_STRATEGIES",
            payoff_matrix=pd_matrix,
            strategies=[
                Strategy.tit_for_tat(),
                Strategy.pavlov(),
                Strategy.grim_trigger(),
                Strategy.all_cooperate(),
            ],
            n_rounds_per_match=200,
            seed=42,
        )
        result = engine.run_tournament(spec)

        # Todas as estratégias devem ter o mesmo score (cooperação mútua)
        expected_score = 200 * 3 * 3  # 200 rodadas × R=3 × 3 matches
        for sid in result.strategy_ids:
            assert math.isclose(result.final_scores[sid], expected_score, abs_tol=1e-6)

        # Taxa de cooperação geral deve ser 100%
        assert math.isclose(result.overall_cooperation_rate, 1.0, abs_tol=1e-6)


# -----------------------------------------------------------------------------
# CA-08: Estratégias com memória funcionam corretamente
# -----------------------------------------------------------------------------


class TestCA08_MemoryStrategies:
    def test_grim_trigger_permanent_retaliation(self, engine, pd_matrix):
        """CA-08: GRIM após traição do oponente, trai permanentemente.

        GRIM vs ALLD:
        - Rodada 1: GRIM=C, ALLD=D → GRIM=0, ALLD=5
        - Rodadas 2-200: GRIM=D, ALLD=D → GRIM=1, ALLD=1 (199 rodadas)
        Score GRIM: 199, Score ALLD: 204
        """
        spec = IteratedGameSpec(
            game_id="GRIM_vs_ALLD",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.grim_trigger(), Strategy.all_defect()],
            n_rounds=200,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        grim_pid = [p for p in history.player_ids if "GRIM" in p][0]
        alld_pid = [p for p in history.player_ids if "ALLD" in p][0]

        assert math.isclose(history.total_scores[grim_pid], 199.0, abs_tol=1e-6)
        assert math.isclose(history.total_scores[alld_pid], 204.0, abs_tol=1e-6)

        # Após rodada 1, GRIM deve trair sempre
        for t in range(1, 200):
            assert history.rounds[t].player_actions[grim_pid] == "D"

    def test_grim_cooperates_with_cooperator(self, engine, pd_matrix):
        """CA-08: GRIM vs ALLC → cooperação mútua permanente."""
        spec = IteratedGameSpec(
            game_id="GRIM_vs_ALLC",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.grim_trigger(), Strategy.all_cooperate()],
            n_rounds=100,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        grim_pid = [p for p in history.player_ids if "GRIM" in p][0]
        allc_pid = [p for p in history.player_ids if "ALLC" in p][0]

        # Ambos cooperam sempre
        for r in history.rounds:
            assert r.player_actions[grim_pid] == "C"
            assert r.player_actions[allc_pid] == "C"

        assert math.isclose(history.total_scores[grim_pid], 300.0, abs_tol=1e-6)
        assert math.isclose(history.total_scores[allc_pid], 300.0, abs_tol=1e-6)

    def test_pavlov_win_stay_lose_shift(self, engine, pd_matrix):
        """CA-08: PAVLOV (Win-Stay, Lose-Shift) contra TFT → cooperação mútua.

        Ambos começam cooperando. Como ambos fazem mesma ação, PAVLOV coopera.
        Convergência para cooperação mútua.
        """
        spec = IteratedGameSpec(
            game_id="PAVLOV_vs_TFT",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.pavlov(), Strategy.tit_for_tat()],
            n_rounds=200,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        pavlov_pid = [p for p in history.player_ids if "PAVLOV" in p][0]
        tft_pid = [p for p in history.player_ids if "TFT" in p][0]

        # Ambos devem ter score alto (cooperação mútua)
        assert history.total_scores[pavlov_pid] >= 590.0
        assert history.total_scores[tft_pid] >= 590.0


# -----------------------------------------------------------------------------
# CA-09: Performance QA-SCAL-01 (250 rodadas ≤ 120s)
# -----------------------------------------------------------------------------


class TestCA09_Performance:
    def test_tournament_250_rounds_under_120s(self, engine, pd_matrix):
        """CA-09: Torneio com 5 estratégias × 250 rodadas executa em ≤ 120s."""
        strategies = Strategy.get_classic_strategies()[:5]
        spec = TournamentSpec(
            tournament_id="PERF_TEST",
            payoff_matrix=pd_matrix,
            strategies=strategies,
            n_rounds_per_match=250,
            seed=42,
        )

        start = time.perf_counter()
        result = engine.run_tournament(spec)
        elapsed = time.perf_counter() - start

        # 5 estratégias → 10 matches × 250 rodadas = 2500 rodadas totais
        assert result.total_matches == 10
        assert result.total_rounds == 2500
        assert elapsed <= 120.0, f"Tempo de execução {elapsed:.2f}s excede 120s"


# -----------------------------------------------------------------------------
# CA-10: Reprodutibilidade (QA-REL-01)
# -----------------------------------------------------------------------------


class TestCA10_Reproducibility:
    def test_same_seed_produces_identical_results(self, engine, pd_matrix):
        """CA-10: Mesmo seed produz resultados idênticos (QA-REL-01)."""
        spec = IteratedGameSpec(
            game_id="repro_test",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.tit_for_tat(), Strategy.random()],
            n_rounds=100,
            seed=42,
        )

        engine1 = IteratedGameEngine(seed=42)
        engine2 = IteratedGameEngine(seed=42)

        h1 = engine1.run_iterated_game(spec)
        h2 = engine2.run_iterated_game(spec)

        assert h1.total_scores == h2.total_scores
        assert h1.cooperation_rate == h2.cooperation_rate
        assert [r.player_actions for r in h1.rounds] == [
            r.player_actions for r in h2.rounds
        ]

    def test_tournament_reproducibility(self, engine, pd_matrix):
        """CA-10: Torneio com mesmo seed produz ranking idêntico."""
        spec = TournamentSpec(
            tournament_id="repro_tournament",
            payoff_matrix=pd_matrix,
            strategies=Strategy.get_classic_strategies()[:4],
            n_rounds_per_match=100,
            seed=42,
        )

        engine1 = IteratedGameEngine(seed=42)
        engine2 = IteratedGameEngine(seed=42)

        r1 = engine1.run_tournament(spec)
        r2 = engine2.run_tournament(spec)

        assert r1.final_scores == r2.final_scores
        assert r1.final_ranking == r2.final_ranking
        assert math.isclose(
            r1.overall_cooperation_rate, r2.overall_cooperation_rate, rel_tol=1e-9
        )


# -----------------------------------------------------------------------------
# Testes adicionais: Validação de contratos
# -----------------------------------------------------------------------------


class TestContractValidation:
    def test_invalid_payoff_matrix_rejected(self, engine):
        """PayoffMatrix inválida (não-Dilema do Prisioneiro) é rejeitada."""
        # Matriz onde T < R (violando T > R > P > S)
        invalid_matrix = PayoffMatrix(
            game_type="nash_2x2",
            players=["P1", "P2"],
            actions={"P1": ["C", "D"], "P2": ["C", "D"]},
            payoffs={
                "P1": {
                    "C,C": {"P1": 5.0, "P2": 5.0},  # R=5
                    "C,D": {"P1": 0.0, "P2": 3.0},
                    "D,C": {"P1": 3.0, "P2": 0.0},  # T=3 < R=5 (inválido!)
                    "D,D": {"P1": 1.0, "P2": 1.0},
                },
                "P2": {
                    "C,C": {"P1": 5.0, "P2": 5.0},
                    "C,D": {"P1": 0.0, "P2": 3.0},
                    "D,C": {"P1": 3.0, "P2": 0.0},
                    "D,D": {"P1": 1.0, "P2": 1.0},
                },
            },
        )

        with pytest.raises(ValueError, match="T > R > P > S"):
            IteratedGameSpec(
                game_id="invalid",
                payoff_matrix=invalid_matrix,
                strategies=[Strategy.tit_for_tat(), Strategy.all_defect()],
                n_rounds=100,
                seed=42,
            )

    def test_strategy_factory_methods(self):
        """Factory methods de Strategy retornam estratégias corretas."""
        allc = Strategy.all_cooperate()
        assert allc.strategy_id == "ALLC"
        assert allc.memory_depth == 0

        alld = Strategy.all_defect()
        assert alld.strategy_id == "ALLD"
        assert alld.memory_depth == 0

        tft = Strategy.tit_for_tat()
        assert tft.strategy_id == "TFT"
        assert tft.memory_depth == 1

        random_s = Strategy.random()
        assert random_s.strategy_id == "RANDOM"
        assert random_s.memory_depth == 0

        grim = Strategy.grim_trigger()
        assert grim.strategy_id == "GRIM"
        assert grim.memory_depth == -1

        pavlov = Strategy.pavlov()
        assert pavlov.strategy_id == "PAVLOV"
        assert pavlov.memory_depth == 1

    def test_get_classic_strategies_returns_six(self):
        """get_classic_strategies retorna as 6 estratégias clássicas."""
        strategies = Strategy.get_classic_strategies()
        assert len(strategies) == 6
        ids = {s.strategy_id for s in strategies}
        assert ids == {"ALLC", "ALLD", "TFT", "RANDOM", "GRIM", "PAVLOV"}

    def test_player_ids_unique_when_same_strategy(self, engine, pd_matrix):
        """Player IDs são únicos mesmo quando estratégias são idênticas."""
        spec = IteratedGameSpec(
            game_id="same_strategy",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.tit_for_tat(), Strategy.tit_for_tat()],
            n_rounds=10,
            seed=42,
        )
        history = engine.run_iterated_game(spec)

        # player_ids devem ser únicos (TFT_P1, TFT_P2)
        assert len(set(history.player_ids)) == 2
        assert history.player_ids[0] != history.player_ids[1]

        # Todos os dicionários devem usar player_ids, não strategy_ids
        for pid in history.player_ids:
            assert pid in history.total_scores
            assert pid in history.average_scores
            assert pid in history.cooperation_rate