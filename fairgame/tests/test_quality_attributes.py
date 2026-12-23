"""Testes de verificação dos atributos de qualidade (E2.6 / UC02.4 / UC03.4 / UC04.4).

Rastreabilidade: R&D-QualityAttributes.md (QA-PERF-01, QA-REL-01, QA-VER-01).
"""

from __future__ import annotations

import json
import time
import math
from typing import List

import pytest

from fairgame.contracts.v2 import (
    CournotSpec,
    GameSpec,
    SharedDecisionObject,
    ShapleySpec,
)
from fairgame.engines import BayesianMCEngine, GameTheoryEngine, PMSDEngine, RuleFuzzyEngine


# ==============================================================================
# QA-PERF-01: Performance (RuleFuzzyEngine)
# Meta: ≤ 1.0 ms (p95) para a massa completa de 10 passos.
# ==============================================================================


class TestQAPERF01_RuleFuzzy_Performance:
    def test_latency_p95_under_1ms(self, engine: RuleFuzzyEngine, enterprise_input):
        """Latência p95 de execução é ≤ 1.0 ms para a massa completa."""
        latencies_ms = []
        num_runs = 100
        
        for _ in range(num_runs):
            start = time.perf_counter()
            for step in enterprise_input.steps:
                engine.evaluate_step(step, enterprise_input.policies)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)
        
        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[p95_index]
        
        assert p95_latency <= 1.0, f"Latência p95 de {p95_latency:.3f} ms excede a meta de 1.0 ms."


# ==============================================================================
# QA-PERF-01 (Adaptado): Performance (BayesianMCEngine)
# Meta: ≤ 50.0 ms (p95) para 10.000 iterações × 10 passos.
# ==============================================================================


class TestQAPERF01_MC_Performance:
    def test_mc_latency_p95_under_50ms(self, enterprise_input):
        """Latência p95 do Monte Carlo é ≤ 50.0 ms para 10.000 iterações."""
        engine = BayesianMCEngine(seed=42)
        latencies_ms = []
        num_runs = 20
        
        for _ in range(num_runs):
            start = time.perf_counter()
            engine.run_monte_carlo(enterprise_input, mc_iterations=10000)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)
        
        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[min(p95_index, len(latencies_ms) - 1)]
        
        assert p95_latency <= 50.0, f"Latência p95 do MC de {p95_latency:.3f} ms excede a meta de 50.0 ms."


# ==============================================================================
# QA-PERF-01 (Adaptado): Performance (PMSDEngine)
# Meta: ≤ 100.0 ms (p95) para 18 meses × 1 processo.
# ==============================================================================


class TestQAPERF01_PMSD_Performance:
    def test_pmsd_latency_p95_under_100ms(self, enterprise_input):
        """Latência p95 do PMSD é ≤ 100.0 ms para 18 meses × 1 processo."""
        engine = PMSDEngine(seed=42)
        latencies_ms = []
        num_runs = 50
        
        for _ in range(num_runs):
            start = time.perf_counter()
            engine.run_simulation(enterprise_input)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)
        
        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[min(p95_index, len(latencies_ms) - 1)]
        
        assert p95_latency <= 100.0, f"Latência p95 do PMSD de {p95_latency:.3f} ms excede a meta de 100.0 ms."


# ==============================================================================
# QA-PERF-01 (Adaptado): Performance (GameTheoryEngine)
# Meta: ≤ 10.0 ms (p95) para jogos com até 15 jogadores ou 10 firmas.
# ==============================================================================


class TestQAPERF01_GameTheory_Performance:
    def test_game_theory_latency_p95_under_10ms(self):
        """Latência p95 do GameTheory é ≤ 10.0 ms para jogos padrão."""
        engine = GameTheoryEngine(seed=42)
        latencies_ms = []
        num_runs = 100
        
        # Especificações de teste representativas
        specs = [
            GameSpec(
                game_id="TEST-SHAPLEY",
                game_type="shapley",
                shapley_spec=ShapleySpec(
                    players=["P1", "P2", "P3"],
                    coalition_values={"P1": 10.0, "P2": 15.0, "P3": 20.0, "P1,P2": 22.0, "P1,P3": 27.0, "P2,P3": 32.0, "P1,P2,P3": 40.0},
                ),
            ),
            GameSpec(
                game_id="TEST-COURNOT",
                game_type="cournot",
                cournot_spec=CournotSpec(
                    demand_intercept=100.0, demand_slope=1.0,
                    firms=["F1", "F2", "F3"],
                    marginal_costs={"F1": 20.0, "F2": 20.0, "F3": 20.0},
                ),
            ),
        ]
        
        for _ in range(num_runs):
            start = time.perf_counter()
            for spec in specs:
                engine.solve_game(spec)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)
        
        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[min(p95_index, len(latencies_ms) - 1)]
        
        assert p95_latency <= 10.0, f"Latência p95 do GameTheory de {p95_latency:.3f} ms excede a meta de 10.0 ms."


# ==============================================================================
# QA-REL-01: Reliability (Reprodutibilidade Determinística)
# Meta: 100% de identidade bitwise entre execuções com o mesmo seed.
# ==============================================================================


class TestQAREL01_Reproducibility:
    def test_rule_fuzzy_bitwise_identity(self, engine: RuleFuzzyEngine, enterprise_input):
        """RuleFuzzy: Duas execuções consecutivas produzem outputs serializados idênticos."""
        def run_and_serialize() -> str:
            decisions: List[SharedDecisionObject] = []
            for step in enterprise_input.steps:
                decisions.extend(engine.evaluate_step(step, enterprise_input.policies))
            return json.dumps([d.model_dump() for d in decisions], sort_keys=True, ensure_ascii=False)
        
        assert run_and_serialize() == run_and_serialize()

    def test_mc_bitwise_identity(self, enterprise_input):
        """BayesianMC: Mesmo seed produz percentis e projeções idênticos."""
        engine1 = BayesianMCEngine(seed=42)
        engine2 = BayesianMCEngine(seed=42)
        
        proj1 = engine1.run_monte_carlo(enterprise_input, mc_iterations=10000)
        proj2 = engine2.run_monte_carlo(enterprise_input, mc_iterations=10000)
        
        dump1 = json.dumps([sp.model_dump() for sp in proj1.step_projections], sort_keys=True)
        dump2 = json.dumps([sp.model_dump() for sp in proj2.step_projections], sort_keys=True)
        
        assert dump1 == dump2, "Falha na reprodutibilidade do Monte Carlo: outputs não são idênticos."

    def test_pmsd_bitwise_identity(self, enterprise_input):
        """PMSD: Mesmo seed produz séries temporais idênticas."""
        engine1 = PMSDEngine(seed=42)
        engine2 = PMSDEngine(seed=42)
        
        results1 = engine1.run_simulation(enterprise_input)
        results2 = engine2.run_simulation(enterprise_input)
        
        dump1 = json.dumps([{"stock_series": r.stock_series, "flow_series": r.flow_series} for r in results1], sort_keys=True)
        dump2 = json.dumps([{"stock_series": r.stock_series, "flow_series": r.flow_series} for r in results2], sort_keys=True)
        
        assert dump1 == dump2, "Falha na reprodutibilidade do PMSD: séries não são idênticas."

    def test_game_theory_bitwise_identity(self):
        """GameTheory: Mesmo seed produz equilíbrios e atribuições idênticos."""
        engine1 = GameTheoryEngine(seed=42)
        engine2 = GameTheoryEngine(seed=42)
        
        spec = GameSpec(
            game_id="TEST-REPRO",
            game_type="cournot",
            cournot_spec=CournotSpec(
                demand_intercept=100.0, demand_slope=1.0,
                firms=["F1", "F2"],
                marginal_costs={"F1": 20.0, "F2": 20.0},
            ),
        )
        
        r1 = engine1.solve_game(spec)
        r2 = engine2.solve_game(spec)
        
        assert r1.cournot_quantities == r2.cournot_quantities
        assert r1.market_price == r2.market_price


# ==============================================================================
# QA-VER-01: Verifiability (Auditabilidade de Decisões)
# Meta: 100% dos SDOs emitidos devem ter rastreabilidade completa.
# ==============================================================================


class TestQAVER01_Verifiability:
    def test_complete_traceability_in_all_sdos(self, engine: RuleFuzzyEngine, enterprise_input):
        """100% dos SDOs possuem step_id, policy_id e rationale não vazio."""
        decisions: List[SharedDecisionObject] = []
        for step in enterprise_input.steps:
            decisions.extend(engine.evaluate_step(step, enterprise_input.policies))
            
        for sdo in decisions:
            assert sdo.step_id, "step_id está vazio ou ausente"
            assert "policy_id" in sdo.model_dump(), "policy_id ausente no schema"
            assert isinstance(sdo.private_rationale, str) and len(sdo.private_rationale.strip()) > 0
            assert isinstance(sdo.public_statement, str) and len(sdo.public_statement.strip()) > 0
            
# ==============================================================================
# QA-PERF-01 (Adaptado): Performance (ActiveInferenceEngine)
# Meta: ≤ 50.0 ms (p95) para 100 timesteps.
# ==============================================================================


class TestQAPERF01_AIF_Performance:
    def test_aif_latency_p95_under_50ms(self):
        """Latência p95 do ActiveInference é ≤ 50.0 ms para 100 timesteps."""
        from fairgame.contracts.v2 import AIFMatrices, AgentProfile
        from fairgame.engines import ActiveInferenceEngine
        
        # Configuração do bandit two-armed
        aif_matrices = AIFMatrices(
            n_states=2,
            n_obs=2,
            n_actions=2,
            A=[[1.0, 0.0], [0.0, 1.0]],
            B=[
                [[1.0, 0.0], [1.0, 0.0]],
                [[0.0, 1.0], [0.0, 1.0]],
            ],
            C=[0.9, 0.1],
            D=[0.5, 0.5],
        )
        
        agent_profile = AgentProfile(
            agent_id="AGENT-PERF-TEST",
            aif_matrices=aif_matrices,
            action_ids=["A0", "A1"],
            observation_ids=["O0", "O1"],
            state_ids=["S0", "S1"],
            vfe_tolerance=1e-6,
            max_vfe_iterations=100,
            efe_temperature=1.0,
        )
        
        engine = ActiveInferenceEngine(seed=42)
        observations = ["O0"] * 100
        latencies_ms = []
        num_runs = 50
        
        for _ in range(num_runs):
            start = time.perf_counter()
            engine.run_sequence(agent_profile, observations)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)
        
        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[min(p95_index, len(latencies_ms) - 1)]
        
        assert p95_latency <= 50.0, (
            f"Latência p95 do AIF de {p95_latency:.3f} ms excede a meta de 50.0 ms."
        )


# ==============================================================================
# QA-REL-01: Reliability (Reprodutibilidade Determinística)
# Adicionar método test_aif_bitwise_identity à classe TestQAREL01_Reproducibility
# ==============================================================================


class TestQAREL01_Reproducibility:
    # ... (métodos existentes mantidos) ...
    
    def test_aif_bitwise_identity(self):
        """ActiveInference: Mesmo seed produz sequências idênticas."""
        from fairgame.contracts.v2 import AIFMatrices, AgentProfile
        from fairgame.engines import ActiveInferenceEngine
        
        aif_matrices = AIFMatrices(
            n_states=2,
            n_obs=2,
            n_actions=2,
            A=[[1.0, 0.0], [0.0, 1.0]],
            B=[
                [[1.0, 0.0], [1.0, 0.0]],
                [[0.0, 1.0], [0.0, 1.0]],
            ],
            C=[0.9, 0.1],
            D=[0.5, 0.5],
        )
        
        agent_profile = AgentProfile(
            agent_id="AGENT-REL-TEST",
            aif_matrices=aif_matrices,
            action_ids=["A0", "A1"],
            observation_ids=["O0", "O1"],
            state_ids=["S0", "S1"],
            vfe_tolerance=1e-6,
            max_vfe_iterations=100,
            efe_temperature=1.0,
        )
        
        engine1 = ActiveInferenceEngine(seed=42)
        engine2 = ActiveInferenceEngine(seed=42)
        
        observations = ["O0"] * 15
        sequence1 = engine1.run_sequence(agent_profile, observations)
        sequence2 = engine2.run_sequence(agent_profile, observations)
        
        # Verificar identidade bitwise das sequências
        for r1, r2 in zip(sequence1.results, sequence2.results):
            assert r1.posterior_beliefs == r2.posterior_beliefs
            assert r1.prior_beliefs == r2.prior_beliefs
            assert r1.selected_action == r2.selected_action
            assert r1.selected_policy == r2.selected_policy
            assert math.isclose(r1.vfe, r2.vfe, rel_tol=1e-9)
            assert r1.efe_per_policy == r2.efe_per_policy
            
# ==============================================================================
# QA-PERF-01 (Adaptado): Performance (ActiveInferenceEngine — Opção A com drift)
# Meta: ≤ 100.0 ms (p95) para 100 timesteps com drift.
# ==============================================================================


class TestQAPERF01_AIF_WithDrift_Performance:
    def test_aif_with_drift_latency_p95_under_100ms(self):
        """Latência p95 do ActiveInference com drift é ≤ 100.0 ms para 100 timesteps."""
        from fairgame.contracts.v2 import AIFMatrices, AgentProfile, StreamingMLConfig
        from fairgame.engines import ActiveInferenceEngine
        
        # Configuração do bandit two-armed
        aif_matrices = AIFMatrices(
            n_states=2,
            n_obs=2,
            n_actions=2,
            A=[[1.0, 0.0], [0.0, 1.0]],
            B=[
                [[1.0, 0.0], [1.0, 0.0]],
                [[0.0, 1.0], [0.0, 1.0]],
            ],
            C=[0.9, 0.1],
            D=[0.5, 0.5],
        )
        
        agent_profile = AgentProfile(
            agent_id="AGENT-PERF-DRIFT-TEST",
            aif_matrices=aif_matrices,
            action_ids=["A0", "A1"],
            observation_ids=["O0", "O1"],
            state_ids=["S0", "S1"],
            vfe_tolerance=1e-6,
            max_vfe_iterations=100,
            efe_temperature=0.1,
        )
        
        streaming_config = StreamingMLConfig(
            drift_detection_method="cusum",
            cusum_threshold=3.0,
            cusum_delta=0.3,
            ema_alpha=0.3,
            cooldown_timesteps=3,
        )
        
        engine = ActiveInferenceEngine(seed=42)
        # Cenário com drift abrupto em t=50
        observations = ["O0"] * 50 + ["O1"] * 50
        latencies_ms = []
        num_runs = 30
        
        for _ in range(num_runs):
            start = time.perf_counter()
            engine.run_sequence_with_drift(agent_profile, observations, streaming_config)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)
        
        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[min(p95_index, len(latencies_ms) - 1)]
        
        assert p95_latency <= 100.0, (
            f"Latência p95 do AIF com drift de {p95_latency:.3f} ms excede a meta de 100.0 ms."
        )


# ==============================================================================
# QA-REL-01: Reliability (Reprodutibilidade Determinística)
# Adicionar método test_aif_with_drift_bitwise_identity à classe TestQAREL01_Reproducibility
# ==============================================================================


class TestQAREL01_Reproducibility:
    # ... (métodos existentes mantidos: rule_fuzzy, mc, pmsd, game_theory, aif) ...
    
    def test_aif_with_drift_bitwise_identity(self):
        """ActiveInference com drift: Mesmo seed produz sequências idênticas."""
        from fairgame.contracts.v2 import AIFMatrices, AgentProfile, StreamingMLConfig
        from fairgame.engines import ActiveInferenceEngine
        
        aif_matrices = AIFMatrices(
            n_states=2,
            n_obs=2,
            n_actions=2,
            A=[[1.0, 0.0], [0.0, 1.0]],
            B=[
                [[1.0, 0.0], [1.0, 0.0]],
                [[0.0, 1.0], [0.0, 1.0]],
            ],
            C=[0.9, 0.1],
            D=[0.5, 0.5],
        )
        
        agent_profile = AgentProfile(
            agent_id="AGENT-REL-DRIFT-TEST",
            aif_matrices=aif_matrices,
            action_ids=["A0", "A1"],
            observation_ids=["O0", "O1"],
            state_ids=["S0", "S1"],
            vfe_tolerance=1e-6,
            max_vfe_iterations=100,
            efe_temperature=0.1,
        )
        
        streaming_config = StreamingMLConfig(
            drift_detection_method="cusum",
            cusum_threshold=3.0,
            cusum_delta=0.3,
            ema_alpha=0.3,
            cooldown_timesteps=3,
        )
        
        engine1 = ActiveInferenceEngine(seed=42)
        engine2 = ActiveInferenceEngine(seed=42)
        
        # Cenário com drift abrupto em t=20
        observations = ["O0"] * 20 + ["O1"] * 30
        sequence1, _ = engine1.run_sequence_with_drift(agent_profile, observations, streaming_config)
        sequence2, _ = engine2.run_sequence_with_drift(agent_profile, observations, streaming_config)
        
        # Verificar identidade bitwise das sequências
        for r1, r2 in zip(sequence1.results, sequence2.results):
            assert r1.posterior_beliefs == r2.posterior_beliefs
            assert r1.prior_beliefs == r2.prior_beliefs
            assert r1.selected_action == r2.selected_action
            assert r1.selected_policy == r2.selected_policy
            assert math.isclose(r1.vfe, r2.vfe, rel_tol=1e-9)
            assert r1.efe_per_policy == r2.efe_per_policy

# ==============================================================================
# QA-PERF-01 (Adaptado): Performance (IteratedGameEngine — match simples)
# Meta: ≤ 50.0 ms (p95) para 1 jogo iterativo de 200 rodadas.
# ==============================================================================


class TestQAPERF01_IteratedGame_Performance:
    def test_iterated_game_latency_p95_under_50ms(self):
        """Latência p95 do IteratedGameEngine é ≤ 50.0 ms para 1 jogo de 200 rodadas."""
        from fairgame.contracts.v2 import (
            IteratedGameSpec,
            PayoffMatrix,
            Strategy,
        )
        from fairgame.engines import IteratedGameEngine

        pd_matrix = PayoffMatrix(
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

        spec = IteratedGameSpec(
            game_id="PERF_MATCH",
            payoff_matrix=pd_matrix,
            strategies=[Strategy.tit_for_tat(), Strategy.all_defect()],
            n_rounds=200,
            seed=42,
        )

        engine = IteratedGameEngine(seed=42)
        latencies_ms = []
        num_runs = 50

        for _ in range(num_runs):
            start = time.perf_counter()
            engine.run_iterated_game(spec)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)

        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[min(p95_index, len(latencies_ms) - 1)]

        assert p95_latency <= 50.0, (
            f"Latência p95 do IteratedGame (match 200 rodadas) de "
            f"{p95_latency:.3f} ms excede a meta de 50.0 ms."
        )


# ==============================================================================
# QA-PERF-01 (Adaptado): Performance (IteratedGameEngine — torneio pequeno)
# Meta: ≤ 100.0 ms (p95) para torneio com 4 estratégias × 100 rodadas.
# ==============================================================================


class TestQAPERF01_IteratedTournament_Performance:
    def test_iterated_tournament_latency_p95_under_100ms(self):
        """Latência p95 do IteratedGameEngine é ≤ 100.0 ms para torneio 4×100."""
        from fairgame.contracts.v2 import (
            PayoffMatrix,
            Strategy,
            TournamentSpec,
        )
        from fairgame.engines import IteratedGameEngine

        pd_matrix = PayoffMatrix(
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

        spec = TournamentSpec(
            tournament_id="PERF_TOURNAMENT",
            payoff_matrix=pd_matrix,
            strategies=[
                Strategy.all_cooperate(),
                Strategy.all_defect(),
                Strategy.tit_for_tat(),
                Strategy.random(),
            ],
            n_rounds_per_match=100,
            seed=42,
        )

        engine = IteratedGameEngine(seed=42)
        latencies_ms = []
        num_runs = 30

        for _ in range(num_runs):
            start = time.perf_counter()
            engine.run_tournament(spec)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)

        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[min(p95_index, len(latencies_ms) - 1)]

        assert p95_latency <= 100.0, (
            f"Latência p95 do IteratedTournament (4×100) de "
            f"{p95_latency:.3f} ms excede a meta de 100.0 ms."
        )


# ==============================================================================
# QA-SCAL-01: Scalability (IteratedGameEngine — 5 estratégias × 250 rodadas)
# Meta: ≤ 120.0 s para 10 matches × 250 rodadas = 2500 rodadas totais.
# ==============================================================================


class TestQASCAL01_IteratedGame_Scalability:
    def test_tournament_5x250_under_120s(self):
        """Torneio com 5 estratégias × 250 rodadas executa em ≤ 120s."""
        from fairgame.contracts.v2 import (
            PayoffMatrix,
            Strategy,
            TournamentSpec,
        )
        from fairgame.engines import IteratedGameEngine

        pd_matrix = PayoffMatrix(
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

        spec = TournamentSpec(
            tournament_id="SCAL_TEST",
            payoff_matrix=pd_matrix,
            strategies=Strategy.get_classic_strategies()[:5],
            n_rounds_per_match=250,
            seed=42,
        )

        engine = IteratedGameEngine(seed=42)

        start = time.perf_counter()
        result = engine.run_tournament(spec)
        elapsed = time.perf_counter() - start

        # 5 estratégias → 10 matches × 250 rodadas = 2500 rodadas totais
        assert result.total_matches == 10
        assert result.total_rounds == 2500
        assert elapsed <= 120.0, (
            f"Tempo de execução {elapsed:.2f}s excede a meta de 120.0s "
            f"para 2500 rodadas totais."
        )


# ==============================================================================
# QA-REL-01: Reliability (Reprodutibilidade Determinística)
# Adicionar método test_iterated_game_bitwise_identity à classe TestQAREL01_Reproducibility
# ==============================================================================


class TestQAREL01_Reproducibility:
    # ... (métodos existentes mantidos: rule_fuzzy, mc, pmsd, game_theory, aif, aif_with_drift) ...

    def test_iterated_game_bitwise_identity(self):
        """IteratedGameEngine: Mesmo seed produz resultados idênticos."""
        from fairgame.contracts.v2 import (
            IteratedGameSpec,
            PayoffMatrix,
            Strategy,
            TournamentSpec,
        )
        from fairgame.engines import IteratedGameEngine

        pd_matrix = PayoffMatrix(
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

        spec = TournamentSpec(
            tournament_id="REL_TEST",
            payoff_matrix=pd_matrix,
            strategies=[
                Strategy.all_cooperate(),
                Strategy.all_defect(),
                Strategy.tit_for_tat(),
                Strategy.random(),
            ],
            n_rounds_per_match=100,
            seed=42,
        )

        engine1 = IteratedGameEngine(seed=42)
        engine2 = IteratedGameEngine(seed=42)

        r1 = engine1.run_tournament(spec)
        r2 = engine2.run_tournament(spec)

        # Verificar identidade bitwise
        assert r1.final_scores == r2.final_scores
        assert r1.final_ranking == r2.final_ranking
        assert math.isclose(
            r1.overall_cooperation_rate, r2.overall_cooperation_rate, rel_tol=1e-9
        )
        assert r1.total_matches == r2.total_matches
        assert r1.total_rounds == r2.total_rounds

        # Verificar que cada match history é idêntica
        for key in r1.match_histories:
            h1 = r1.match_histories[key]
            h2 = r2.match_histories[key]
            assert h1.total_scores == h2.total_scores
            assert h1.cooperation_rate == h2.cooperation_rate
            assert [r.player_actions for r in h1.rounds] == [
                r.player_actions for r in h2.rounds
            ]