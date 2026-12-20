"""Testes do BayesianMCEngine baseados nos critérios de aceitação do UC-02.

Rastreabilidade: R&D-UC02-AcceptanceCriteria.md (CA-01 a CA-10).
"""

from __future__ import annotations

import math
import time

import pytest

from fairgame.contracts.v2 import MonteCarloProjection
from fairgame.engines import BayesianMCEngine


def _theoretical_percentiles(mu: float, sigma: float) -> tuple[float, float, float]:
    """Calcula os percentis teóricos P10, P50, P90 de uma distribuição lognormal."""
    z_10 = -1.28155
    z_90 = 1.28155
    
    p10 = math.exp(mu + z_10 * sigma)
    p50 = math.exp(mu)
    p90 = math.exp(mu + z_90 * sigma)
    
    return p10, p50, p90


# -----------------------------------------------------------------------------
# CA-01: Total de projeções emitidas
# -----------------------------------------------------------------------------


class TestCA01_TotalProjections:
    def test_one_projection_per_step(self, enterprise_input):
        """O motor emite exatamente 1 projeção por passo."""
        engine = BayesianMCEngine(seed=42)
        projection = engine.run_monte_carlo(enterprise_input, mc_iterations=1000)
        
        assert len(projection.step_projections) == len(enterprise_input.steps)


# -----------------------------------------------------------------------------
# CA-02: Percentis dentro de ±5% do valor teórico
# -----------------------------------------------------------------------------


class TestCA02_TheoreticalConvergence:
    def test_percentiles_within_5_percent_of_theoretical(self, enterprise_input):
        """Percentis calculados estão dentro de ±5% do valor teórico da distribuição lognormal."""
        engine = BayesianMCEngine(seed=42)
        # Usar um número alto de iterações para garantir convergência estatística
        projection = engine.run_monte_carlo(enterprise_input, mc_iterations=50000)
        
        for sp in projection.step_projections:
            mu = sp.mu_posterior
            sigma = sp.sigma_posterior
            
            th_p10, th_p50, th_p90 = _theoretical_percentiles(mu, sigma)
            tolerance = 0.05
            
            assert abs(sp.p10 - th_p10) / th_p10 <= tolerance, (
                f"{sp.step_id} P10 diverge: simulado={sp.p10:.3f}, teórico={th_p10:.3f}"
            )
            assert abs(sp.p50 - th_p50) / th_p50 <= tolerance, (
                f"{sp.step_id} P50 diverge: simulado={sp.p50:.3f}, teórico={th_p50:.3f}"
            )
            assert abs(sp.p90 - th_p90) / th_p90 <= tolerance, (
                f"{sp.step_id} P90 diverge: simulado={sp.p90:.3f}, teórico={th_p90:.3f}"
            )


# -----------------------------------------------------------------------------
# CA-03: Reprodutibilidade (QA-REL-01)
# -----------------------------------------------------------------------------


class TestCA03_Reproducibility:
    def test_same_seed_produces_identical_percentiles(self, enterprise_input):
        """Mesmo seed produz percentis idênticos."""
        engine1 = BayesianMCEngine(seed=42)
        engine2 = BayesianMCEngine(seed=42)
        
        proj1 = engine1.run_monte_carlo(enterprise_input, mc_iterations=1000)
        proj2 = engine2.run_monte_carlo(enterprise_input, mc_iterations=1000)
        
        for sp1, sp2 in zip(proj1.step_projections, proj2.step_projections):
            assert sp1.p10 == sp2.p10
            assert sp1.p50 == sp2.p50
            assert sp1.p90 == sp2.p90


# -----------------------------------------------------------------------------
# CA-04: Performance (Latência p95 ≤ 50 ms)
# -----------------------------------------------------------------------------


class TestCA04_Performance:
    def test_latency_p95_under_50ms(self, enterprise_input):
        """Latência p95 de execução é ≤ 50 ms para 10.000 iterações × 10 passos."""
        engine = BayesianMCEngine(seed=42)
        latencies_ms = []
        num_runs = 20  # Amostra para p95
        
        for _ in range(num_runs):
            start = time.perf_counter()
            engine.run_monte_carlo(enterprise_input, mc_iterations=10000)
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)
        
        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[min(p95_index, len(latencies_ms) - 1)]
        
        assert p95_latency <= 50.0, (
            f"Latência p95 de {p95_latency:.3f} ms excede a meta de 50.0 ms."
        )


# -----------------------------------------------------------------------------
# CA-05: Invariantes estatísticos (P10 ≤ P50 ≤ P90)
# -----------------------------------------------------------------------------


class TestCA05_StatisticalInvariants:
    def test_percentiles_are_ordered(self, enterprise_input):
        """P10 ≤ P50 ≤ P90 para todos os passos."""
        engine = BayesianMCEngine(seed=42)
        projection = engine.run_monte_carlo(enterprise_input, mc_iterations=1000)
        
        for sp in projection.step_projections:
            assert sp.p10 <= sp.p50 <= sp.p90, (
                f"{sp.step_id} invariantes violados: P10={sp.p10}, P50={sp.p50}, P90={sp.p90}"
            )


# -----------------------------------------------------------------------------
# CA-06: Invariantes de domínio (valores ≥ 0)
# -----------------------------------------------------------------------------


class TestCA06_DomainInvariants:
    def test_all_values_non_negative(self, enterprise_input):
        """Todos os valores de percentis são ≥ 0."""
        engine = BayesianMCEngine(seed=42)
        projection = engine.run_monte_carlo(enterprise_input, mc_iterations=1000)
        
        for sp in projection.step_projections:
            assert sp.p10 >= 0.0
            assert sp.p50 >= 0.0
            assert sp.p90 >= 0.0


# -----------------------------------------------------------------------------
# CA-07: Atualização MAP
# -----------------------------------------------------------------------------


class TestCA07_MAPUpdate:
    def test_map_update_adjusts_parameters_when_data_provided(self, enterprise_input):
        """Parâmetros (μ, σ) são ajustados quando dados históricos são fornecidos."""
        engine = BayesianMCEngine(seed=42)
        
        # Dados históricos artificiais para STEP-01 (log desses valores tem média ~2.8)
        historical_series = {
            "STEP-01": [15.0, 18.0, 20.0, 22.0, 19.0]
        }
        
        projection = engine.run_monte_carlo(
            enterprise_input, 
            mc_iterations=1000, 
            historical_series=historical_series
        )
        
        step_01_proj = next(sp for sp in projection.step_projections if sp.step_id == "STEP-01")
        
        assert step_01_proj.mu_posterior != step_01_proj.mu_prior
        assert step_01_proj.sigma_posterior != step_01_proj.sigma_prior
        assert projection.map_update_applied is True


# -----------------------------------------------------------------------------
# CA-08: Formato de saída compatível com ImpactEdge
# -----------------------------------------------------------------------------


class TestCA08_OutputFormat:
    def test_output_is_compatible_with_impact_edge(self, enterprise_input):
        """A estrutura de saída é mapeável para ImpactEdge.delta_p10_p50_p90."""
        engine = BayesianMCEngine(seed=42)
        projection = engine.run_monte_carlo(enterprise_input, mc_iterations=1000)
        
        for sp in projection.step_projections:
            assert isinstance(sp.p10, float)
            assert isinstance(sp.p50, float)
            assert isinstance(sp.p90, float)


# -----------------------------------------------------------------------------
# CA-09: Índice de criticidade
# -----------------------------------------------------------------------------


class TestCA09_CriticalityIndex:
    def test_criticality_index_is_calculated(self, enterprise_input):
        """Índice de criticidade é calculado e está no domínio [0, 1]."""
        engine = BayesianMCEngine(seed=42)
        projection = engine.run_monte_carlo(enterprise_input, mc_iterations=1000)
        
        for sp in projection.step_projections:
            assert 0.0 <= sp.criticality_index <= 1.0, (
                f"{sp.step_id} criticality_index={sp.criticality_index} fora de [0, 1]"
            )


# -----------------------------------------------------------------------------
# CA-10: Probabilidade de estouro
# -----------------------------------------------------------------------------


class TestCA10_OverrunProbability:
    def test_overrun_probability_is_calculated(self, enterprise_input):
        """Probabilidade de estouro é calculada e está no domínio [0, 1]."""
        engine = BayesianMCEngine(seed=42)
        projection = engine.run_monte_carlo(enterprise_input, mc_iterations=1000)
        
        for sp in projection.step_projections:
            assert 0.0 <= sp.overrun_probability <= 1.0, (
                f"{sp.step_id} overrun_probability={sp.overrun_probability} fora de [0, 1]"
            )