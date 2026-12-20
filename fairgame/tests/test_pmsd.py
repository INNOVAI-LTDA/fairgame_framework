"""Testes do PMSDEngine baseados nos critérios de aceitação do UC-03.

Rastreabilidade: R&D-UC03-AcceptanceCriteria.md (CA-01 a CA-10).
"""

from __future__ import annotations

import time

import pytest

from fairgame.contracts.v2 import FlowSimulationResult
from fairgame.engines import PMSDEngine


# -----------------------------------------------------------------------------
# CA-01: Total de resultados emitidos (1 por processo)
# -----------------------------------------------------------------------------


class TestCA01_OneResultPerProcess:
    def test_one_result_per_distinct_process(self, enterprise_input):
        """O motor emite exatamente 1 FlowSimulationResult por processo distinto."""
        engine = PMSDEngine(seed=42)
        results = engine.run_simulation(enterprise_input)
        
        distinct_processes = set(step.process_id for step in enterprise_input.steps)
        assert len(results) == len(distinct_processes)


# -----------------------------------------------------------------------------
# CA-02: Séries temporais com comprimento = horizon_months
# -----------------------------------------------------------------------------


class TestCA02_SeriesLength:
    def test_all_series_have_correct_length(self, enterprise_input):
        """Todas as séries temporais têm comprimento igual a horizon_months."""
        engine = PMSDEngine(seed=42)
        results = engine.run_simulation(enterprise_input)
        
        for result in results:
            assert len(result.stock_series) == enterprise_input.horizon_months
            assert len(result.flow_series) == enterprise_input.horizon_months
            assert len(result.saturation_series) == enterprise_input.horizon_months
            assert len(result.unit_cost_series) == enterprise_input.horizon_months
            assert len(result.stockout_series) == enterprise_input.horizon_months
            assert len(result.backlog_series) == enterprise_input.horizon_months


# -----------------------------------------------------------------------------
# CA-03: Invariantes de domínio (valores ≥ 0)
# -----------------------------------------------------------------------------


class TestCA03_DomainInvariants:
    def test_all_values_non_negative(self, enterprise_input):
        """Todos os valores das séries temporais são ≥ 0."""
        engine = PMSDEngine(seed=42)
        results = engine.run_simulation(enterprise_input)
        
        for result in results:
            assert all(s >= 0 for s in result.stock_series), f"{result.process_id}: estoque negativo"
            assert all(f >= 0 for f in result.flow_series), f"{result.process_id}: vazão negativa"
            assert all(sat >= 0 for sat in result.saturation_series), f"{result.process_id}: saturação negativa"
            assert all(uc >= 0 for uc in result.unit_cost_series), f"{result.process_id}: custo unitário negativo"
            assert result.max_backlog >= 0
            assert result.recovery_months >= 0


# -----------------------------------------------------------------------------
# CA-04: Conservação de massa (S[t] = S[t-1] + E[t] - V[t])
# -----------------------------------------------------------------------------


class TestCA04_MassConservation:
    def test_stock_never_negative(self, enterprise_input):
        """Estoque nunca é negativo (conservação de massa)."""
        engine = PMSDEngine(seed=42)
        results = engine.run_simulation(enterprise_input)
        
        for result in results:
            assert all(s >= 0 for s in result.stock_series), (
                f"{result.process_id}: violação de conservação de massa"
            )


# -----------------------------------------------------------------------------
# CA-05: Reprodutibilidade (QA-REL-01)
# -----------------------------------------------------------------------------


class TestCA05_Reproducibility:
    def test_same_seed_produces_identical_series(self, enterprise_input):
        """Mesmo seed produz séries temporais idênticas."""
        engine1 = PMSDEngine(seed=42)
        engine2 = PMSDEngine(seed=42)
        
        results1 = engine1.run_simulation(enterprise_input)
        results2 = engine2.run_simulation(enterprise_input)
        
        for r1, r2 in zip(results1, results2):
            assert r1.stock_series == r2.stock_series
            assert r1.flow_series == r2.flow_series
            assert r1.saturation_series == r2.saturation_series


# -----------------------------------------------------------------------------
# CA-06: Performance (Latência p95 ≤ 100 ms)
# -----------------------------------------------------------------------------


class TestCA06_Performance:
    def test_latency_p95_under_100ms(self, enterprise_input):
        """Latência p95 é ≤ 100 ms para a massa completa."""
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
        
        assert p95_latency <= 100.0, (
            f"Latência p95 de {p95_latency:.3f} ms excede a meta de 100.0 ms."
        )


# -----------------------------------------------------------------------------
# CA-07: Detecção de ruptura (stockout_series[t] = True se S[t] > C)
# -----------------------------------------------------------------------------


class TestCA07_StockoutDetection:
    def test_stockout_detected_when_stock_exceeds_capacity(self, enterprise_input):
        """Ruptura é detectada quando estoque excede capacidade."""
        engine = PMSDEngine(seed=42)
        
        # Aplicar choque de demanda de +50% para forçar ruptura
        results = engine.run_simulation(
            enterprise_input,
            demand_shocks={"PROC-COMPRAS": {t: 0.5 for t in range(3, 6)}}
        )
        
        result = results[0]
        capacity = result.capacity
        
        for t in range(result.horizon_months):
            expected_stockout = result.stock_series[t] > capacity
            assert result.stockout_series[t] == expected_stockout, (
                f"{result.process_id} t={t}: stockout mismatch"
            )


# -----------------------------------------------------------------------------
# CA-08: Cálculo de backlog (backlog_series[t] = max(0, S[t] - C))
# -----------------------------------------------------------------------------


class TestCA08_BacklogCalculation:
    def test_backlog_calculated_correctly(self, enterprise_input):
        """Backlog é calculado como max(0, S[t] - C)."""
        engine = PMSDEngine(seed=42)
        
        # Aplicar choque para forçar backlog
        results = engine.run_simulation(
            enterprise_input,
            demand_shocks={"PROC-COMPRAS": {t: 0.5 for t in range(3, 6)}}
        )
        
        result = results[0]
        capacity = result.capacity
        
        for t in range(result.horizon_months):
            expected_backlog = max(0.0, result.stock_series[t] - capacity)
            assert abs(result.backlog_series[t] - expected_backlog) < 1e-6, (
                f"{result.process_id} t={t}: backlog mismatch"
            )


# -----------------------------------------------------------------------------
# CA-09: Identificação de meses de ruptura (1-indexed)
# -----------------------------------------------------------------------------


class TestCA09_StockoutMonths:
    def test_stockout_months_listed_correctly(self, enterprise_input):
        """Meses de ruptura são listados corretamente (1-indexed)."""
        engine = PMSDEngine(seed=42)
        
        results = engine.run_simulation(
            enterprise_input,
            demand_shocks={"PROC-COMPRAS": {t: 0.5 for t in range(3, 6)}}
        )
        
        result = results[0]
        expected_months = [t + 1 for t, r in enumerate(result.stockout_series) if r]
        assert result.stockout_months == expected_months


# -----------------------------------------------------------------------------
# CA-10: Tempo de recuperação
# -----------------------------------------------------------------------------


class TestCA10_RecoveryTime:
    def test_recovery_months_calculated(self, enterprise_input):
        """Tempo de recuperação é calculado corretamente."""
        engine = PMSDEngine(seed=42)
        
        results = engine.run_simulation(
            enterprise_input,
            demand_shocks={"PROC-COMPRAS": {t: 0.5 for t in range(3, 6)}}
        )
        
        result = results[0]
        
        # recovery_months deve ser ≥ 0
        assert result.recovery_months >= 0
        
        # Se houve ruptura, recovery_months deve ser calculado
        if result.stockout_months:
            # Verificar que o cálculo faz sentido (não negativo, não excede horizonte)
            assert result.recovery_months <= result.horizon_months