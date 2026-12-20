"""Testes do GameTheoryEngine baseados nos critérios de aceitação do UC-04.

Rastreabilidade: R&D-UC04-AcceptanceCriteria.md (CA-01 a CA-10).
"""

from __future__ import annotations

import time

import pytest

from fairgame.contracts.v2 import (
    CournotSpec,
    GameResult,
    GameSpec,
    PayoffMatrix,
    ShapleySpec,
)
from fairgame.engines import GameTheoryEngine


# -----------------------------------------------------------------------------
# Fixtures de Cenários
# -----------------------------------------------------------------------------

@pytest.fixture
def shapley_3p_spec() -> GameSpec:
    """Cenário 1: Shapley com 3 jogadores (jogo de custos compartilhados)."""
    return GameSpec(
        game_id="SHAPLEY-3P",
        game_type="shapley",
        shapley_spec=ShapleySpec(
            players=["P1", "P2", "P3"],
            coalition_values={
                "P1": 10.0, "P2": 15.0, "P3": 20.0,
                "P1,P2": 22.0, "P1,P3": 27.0, "P2,P3": 32.0,
                "P1,P2,P3": 40.0,
            },
        ),
    )

@pytest.fixture
def pd_2x2_spec() -> GameSpec:
    """Cenário 2: Dilema do Prisioneiro (Nash 2×2)."""
    return GameSpec(
        game_id="PD-2X2",
        game_type="nash_2x2",
        payoff_matrix=PayoffMatrix(
            game_type="nash_2x2",
            players=["P1", "P2"],
            actions={"P1": ["C", "D"], "P2": ["C", "D"]},
            payoffs={
                "P1": {"C,C": {"P1": 3.0, "P2": 3.0}, "C,D": {"P1": 0.0, "P2": 5.0},
                       "D,C": {"P1": 5.0, "P2": 0.0}, "D,D": {"P1": 1.0, "P2": 1.0}},
                "P2": {"C,C": {"P1": 3.0, "P2": 3.0}, "C,D": {"P1": 0.0, "P2": 5.0},
                       "D,C": {"P1": 5.0, "P2": 0.0}, "D,D": {"P1": 1.0, "P2": 1.0}},
            },
        ),
    )

@pytest.fixture
def cournot_3a_spec() -> GameSpec:
    """Cenário 3a: Duopólio Simétrico (baseline)."""
    return GameSpec(
        game_id="COURNOT-2-SYM",
        game_type="cournot",
        cournot_spec=CournotSpec(
            demand_intercept=100.0, demand_slope=1.0,
            firms=["F1", "F2"],
            marginal_costs={"F1": 20.0, "F2": 20.0},
        ),
    )

@pytest.fixture
def cournot_3b_spec() -> GameSpec:
    """Cenário 3b: Duopólio Assimétrico (custos diferentes)."""
    return GameSpec(
        game_id="COURNOT-2-ASYM",
        game_type="cournot",
        cournot_spec=CournotSpec(
            demand_intercept=100.0, demand_slope=1.0,
            firms=["F1", "F2"],
            marginal_costs={"F1": 20.0, "F2": 30.0},
        ),
    )

@pytest.fixture
def cournot_3c_spec() -> GameSpec:
    """Cenário 3c: Oligopólio com 3 Firmas Simétricas."""
    return GameSpec(
        game_id="COURNOT-3-SYM",
        game_type="cournot",
        cournot_spec=CournotSpec(
            demand_intercept=100.0, demand_slope=1.0,
            firms=["F1", "F2", "F3"],
            marginal_costs={"F1": 20.0, "F2": 20.0, "F3": 20.0},
        ),
    )

@pytest.fixture
def cournot_3d_spec() -> GameSpec:
    """Cenário 3d: Corner Solution (firma sai do mercado)."""
    return GameSpec(
        game_id="COURNOT-2-CORNER",
        game_type="cournot",
        cournot_spec=CournotSpec(
            demand_intercept=100.0, demand_slope=1.0,
            firms=["F1", "F2"],
            marginal_costs={"F1": 20.0, "F2": 80.0},
        ),
    )

@pytest.fixture
def cournot_3e_spec() -> GameSpec:
    """Cenário 3e: Demanda com Parâmetros Diferentes."""
    return GameSpec(
        game_id="COURNOT-2-SCALE",
        game_type="cournot",
        cournot_spec=CournotSpec(
            demand_intercept=200.0, demand_slope=2.0,
            firms=["F1", "F2"],
            marginal_costs={"F1": 40.0, "F2": 40.0},
        ),
    )

@pytest.fixture
def cournot_3f_spec() -> GameSpec:
    """Cenário 3f: Oligopólio com Assimetria Moderada."""
    return GameSpec(
        game_id="COURNOT-3-MODASYM",
        game_type="cournot",
        cournot_spec=CournotSpec(
            demand_intercept=100.0, demand_slope=1.0,
            firms=["F1", "F2", "F3"],
            marginal_costs={"F1": 20.0, "F2": 20.0, "F3": 24.0},
        ),
    )


# -----------------------------------------------------------------------------
# CA-01: Total de resultados emitidos
# -----------------------------------------------------------------------------
class TestCA01_OneResultPerSpec:
    def test_one_result_per_game_spec(self):
        """O motor emite exatamente 1 GameResult por GameSpec fornecido."""
        engine = GameTheoryEngine(seed=42)
        spec = GameSpec(
            game_id="TEST",
            game_type="shapley",
            shapley_spec=ShapleySpec(
                players=["P1", "P2"],
                coalition_values={"P1": 10.0, "P2": 15.0, "P1,P2": 30.0},
            ),
        )
        result = engine.solve_game(spec)
        assert isinstance(result, GameResult)
        assert result.game_id == "TEST"


# -----------------------------------------------------------------------------
# CA-02: Eficiência de Shapley (soma = v(N))
# -----------------------------------------------------------------------------
class TestCA02_ShapleyEfficiency:
    def test_shapley_values_sum_to_grand_coalition(self, shapley_3p_spec):
        """Soma dos valores de Shapley é igual ao valor da grande coalizão."""
        engine = GameTheoryEngine(seed=42)
        result = engine.solve_game(shapley_3p_spec)

        grand_coalition_value = 40.0
        shapley_sum = sum(result.shapley_values.values())

        assert abs(shapley_sum - grand_coalition_value) < 1e-6
        assert abs(result.efficiency - 1.0) < 1e-6


# -----------------------------------------------------------------------------
# CA-03: Equilíbrio de Nash (não-desvio unilateral)
# -----------------------------------------------------------------------------
class TestCA03_NashEquilibrium:
    def test_prisoners_dilemma_nash_is_defect_defect(self, pd_2x2_spec):
        """No Dilema do Prisioneiro, o Nash puro é (D, D)."""
        engine = GameTheoryEngine(seed=42)
        result = engine.solve_game(pd_2x2_spec)

        assert len(result.nash_equilibria) >= 1
        nash = result.nash_equilibria[0]
        assert nash.equilibrium_type == "pure"
        assert nash.strategies["P1"] == "D"
        assert nash.strategies["P2"] == "D"
        assert nash.payoffs["P1"] == 1.0
        assert nash.payoffs["P2"] == 1.0


# -----------------------------------------------------------------------------
# CA-04: Equilíbrio de Cournot (fórmula analítica)
# -----------------------------------------------------------------------------
class TestCA04_CournotAnalytical:
    def test_cournot_3a_symmetric_duopoly(self, cournot_3a_spec):
        """Cenário 3a: q* = 26.67, P* = 46.67 para duopólio simétrico."""
        engine = GameTheoryEngine(seed=42)
        result = engine.solve_game(cournot_3a_spec)

        assert abs(result.cournot_quantities["F1"] - 26.67) < 1e-2
        assert abs(result.cournot_quantities["F2"] - 26.67) < 1e-2
        assert abs(result.market_price - 46.67) < 1e-2

    def test_cournot_3b_asymmetric_duopoly(self, cournot_3b_spec):
        """Cenário 3b: q1* = 30.00, q2* = 20.00 para duopólio assimétrico."""
        engine = GameTheoryEngine(seed=42)
        result = engine.solve_game(cournot_3b_spec)

        assert abs(result.cournot_quantities["F1"] - 30.00) < 1e-2
        assert abs(result.cournot_quantities["F2"] - 20.00) < 1e-2
        assert abs(result.market_price - 50.00) < 1e-2

    def test_cournot_3c_three_firm_symmetric(self, cournot_3c_spec):
        """Cenário 3c: q_i* = 20.00, P* = 40.00 para oligopólio com 3 firmas."""
        engine = GameTheoryEngine(seed=42)
        result = engine.solve_game(cournot_3c_spec)

        for firm in ["F1", "F2", "F3"]:
            assert abs(result.cournot_quantities[firm] - 20.00) < 1e-2
        assert abs(result.market_price - 40.00) < 1e-2

    def test_cournot_3e_demand_scale(self, cournot_3e_spec):
        """Cenário 3e: q_i* = 26.67, P* = 93.33 com demanda escalada."""
        engine = GameTheoryEngine(seed=42)
        result = engine.solve_game(cournot_3e_spec)

        for firm in ["F1", "F2"]:
            assert abs(result.cournot_quantities[firm] - 26.67) < 1e-2
        assert abs(result.market_price - 93.33) < 1e-2

    def test_cournot_3f_moderate_asymmetry(self, cournot_3f_spec):
        """Cenário 3f: q1*=q2*=21.00, q3*=17.00 com assimetria moderada."""
        engine = GameTheoryEngine(seed=42)
        result = engine.solve_game(cournot_3f_spec)

        assert abs(result.cournot_quantities["F1"] - 21.00) < 1e-2
        assert abs(result.cournot_quantities["F2"] - 21.00) < 1e-2
        assert abs(result.cournot_quantities["F3"] - 17.00) < 1e-2


# -----------------------------------------------------------------------------
# CA-05: Corner solutions (q_i* = max(0, q_i*))
# -----------------------------------------------------------------------------
class TestCA05_CornerSolution:
    def test_cournot_3d_firm_exits_market(self, cournot_3d_spec):
        """Cenário 3d: firma com custo alto sai do mercado (q* = 0)."""
        engine = GameTheoryEngine(seed=42)
        result = engine.solve_game(cournot_3d_spec)

        assert abs(result.cournot_quantities["F1"] - 40.00) < 1e-2
        assert result.cournot_quantities["F2"] == 0.0
        assert abs(result.market_price - 60.00) < 1e-2


# -----------------------------------------------------------------------------
# CA-06: Reprodutibilidade (QA-REL-01)
# -----------------------------------------------------------------------------
class TestCA06_Reproducibility:
    def test_same_seed_produces_identical_results(self, shapley_3p_spec, cournot_3a_spec, pd_2x2_spec):
        """Mesmo seed produz resultados idênticos para todos os tipos de jogo."""
        engine1 = GameTheoryEngine(seed=42)
        engine2 = GameTheoryEngine(seed=42)

        for spec in [shapley_3p_spec, cournot_3a_spec, pd_2x2_spec]:
            r1 = engine1.solve_game(spec)
            r2 = engine2.solve_game(spec)

            assert r1.game_id == r2.game_id
            assert r1.game_type == r2.game_type

            if r1.shapley_values is not None:
                assert r1.shapley_values == r2.shapley_values

            if r1.cournot_quantities is not None:
                assert r1.cournot_quantities == r2.cournot_quantities
                assert r1.market_price == r2.market_price


# -----------------------------------------------------------------------------
# CA-07: Performance (Latência p95 ≤ 10 ms)
# -----------------------------------------------------------------------------
class TestCA07_Performance:
    def test_latency_p95_under_10ms(self, shapley_3p_spec, cournot_3a_spec, pd_2x2_spec):
        """Latência p95 é ≤ 10 ms para jogos com até 15 jogadores."""
        engine = GameTheoryEngine(seed=42)
        latencies_ms = []
        num_runs = 100
        specs = [shapley_3p_spec, cournot_3a_spec, pd_2x2_spec]

        for _ in range(num_runs):
            start = time.perf_counter()
            for spec in specs:
                engine.solve_game(spec)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)

        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[min(p95_index, len(latencies_ms) - 1)]

        assert p95_latency <= 10.0, f"Latência p95 de {p95_latency:.3f} ms excede a meta de 10.0 ms."


# -----------------------------------------------------------------------------
# CA-08: Simetria de Shapley (jogadores equivalentes recebem valores iguais)
# -----------------------------------------------------------------------------
class TestCA08_ShapleySymmetry:
    def test_symmetric_players_get_equal_values(self):
        """Jogadores simétricos recebem valores de Shapley iguais."""
        spec = GameSpec(
            game_id="SHAPLEY-SYM",
            game_type="shapley",
            shapley_spec=ShapleySpec(
                players=["P1", "P2", "P3"],
                coalition_values={
                    "P1": 10.0, "P2": 10.0, "P3": 10.0,
                    "P1,P2": 20.0, "P1,P3": 20.0, "P2,P3": 20.0,
                    "P1,P2,P3": 30.0,
                },
            ),
        )

        engine = GameTheoryEngine(seed=42)
        result = engine.solve_game(spec)

        values = list(result.shapley_values.values())
        assert all(abs(v - values[0]) < 1e-6 for v in values)


# -----------------------------------------------------------------------------
# CA-09: firms_active reflete corretamente firmas com q_i* > 0
# -----------------------------------------------------------------------------
class TestCA09_FirmsActive:
    def test_firms_active_count(self, cournot_3a_spec, cournot_3d_spec, cournot_3c_spec):
        """firms_active conta corretamente firmas com q_i* > 0."""
        engine = GameTheoryEngine(seed=42)

        assert engine.solve_game(cournot_3a_spec).firms_active == 2
        assert engine.solve_game(cournot_3d_spec).firms_active == 1
        assert engine.solve_game(cournot_3c_spec).firms_active == 3


# -----------------------------------------------------------------------------
# CA-10: market_price = a - b*Q*
# -----------------------------------------------------------------------------
class TestCA10_MarketPrice:
    def test_market_price_formula(self, cournot_3a_spec, cournot_3b_spec, cournot_3c_spec, cournot_3d_spec):
        """market_price é calculado corretamente como P* = a - b*Q*."""
        engine = GameTheoryEngine(seed=42)
        test_cases = [
            (cournot_3a_spec, 100.0, 1.0),
            (cournot_3b_spec, 100.0, 1.0),
            (cournot_3c_spec, 100.0, 1.0),
            (cournot_3d_spec, 100.0, 1.0),
        ]

        for spec, a, b in test_cases:
            result = engine.solve_game(spec)
            Q = sum(result.cournot_quantities.values())
            expected_price = a - b * Q
            assert abs(result.market_price - expected_price) < 1e-6