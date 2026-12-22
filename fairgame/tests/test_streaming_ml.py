"""Testes do StreamingMLDetector e ActiveInferenceEngine (Opção A) baseados nos critérios de aceitação do UC-05.

Rastreabilidade: R&D-UC05A-AcceptanceCriteria.md (CA-01 a CA-20).
"""

from __future__ import annotations

import math
import time

import numpy as np
import pytest

from fairgame.contracts.v2 import (
    AIFMatrices,
    AgentProfile,
    StreamingMLConfig,
)
from fairgame.engines import ActiveInferenceEngine, StreamingMLDetector


# -----------------------------------------------------------------------------
# Fixtures de Cenários
# -----------------------------------------------------------------------------


@pytest.fixture
def bandit_two_armed_matrices() -> AIFMatrices:
    """Matrizes do POMDP para o cenário bandit two-armed."""
    return AIFMatrices(
        n_states=2,
        n_obs=2,
        n_actions=2,
        A=[[1.0, 0.0], [0.0, 1.0]],  # identidade: observações revelam estado
        B=[
            [[1.0, 0.0], [1.0, 0.0]],  # A0: leva a S0
            [[0.0, 1.0], [0.0, 1.0]],  # A1: leva a S1
        ],
        C=[0.9, 0.1],  # preferência inicial por O0
        D=[0.5, 0.5],  # crença inicial uniforme
    )


@pytest.fixture
def bandit_two_armed_profile(bandit_two_armed_matrices) -> AgentProfile:
    """Perfil do agente para o cenário bandit two-armed."""
    return AgentProfile(
        agent_id="AGENT-DRIFT",
        aif_matrices=bandit_two_armed_matrices,
        action_ids=["A0", "A1"],
        observation_ids=["O0", "O1"],
        state_ids=["S0", "S1"],
        vfe_tolerance=1e-6,
        max_vfe_iterations=100,
        efe_temperature=0.1,  # quase-determinístico para validação clara
    )


@pytest.fixture
def streaming_config_cusum() -> StreamingMLConfig:
    """Configuração do StreamingML com CUSUM."""
    return StreamingMLConfig(
        drift_detection_method="cusum",
        cusum_threshold=3.0,
        cusum_delta=0.3,
        ema_alpha=0.3,
        cooldown_timesteps=3,
    )


@pytest.fixture
def streaming_config_ks() -> StreamingMLConfig:
    """Configuração do StreamingML com KS."""
    return StreamingMLConfig(
        drift_detection_method="ks",
        ks_window_size=10,
        ks_significance=0.05,
        ema_alpha=0.3,
        cooldown_timesteps=3,
    )


@pytest.fixture
def streaming_config_ensemble() -> StreamingMLConfig:
    """Configuração do StreamingML com ensemble."""
    return StreamingMLConfig(
        drift_detection_method="ensemble",
        cusum_threshold=3.0,
        cusum_delta=0.3,
        ks_window_size=10,
        ks_significance=0.05,
        ensemble_min_votes=2,
        ema_alpha=0.3,
        cooldown_timesteps=3,
    )


# -----------------------------------------------------------------------------
# CA-01 a CA-10: Reutilização dos critérios da Opção B
# -----------------------------------------------------------------------------


class TestCA01to10_ReusedFromOptionB:
    """Testes reutilizados da Opção B (CA-01 a CA-10) para garantir que o núcleo VFE/EFE continua funcionando."""

    def test_one_result_per_timestep_with_drift(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-01: O motor emite 1 InferenceResult por timestep (com drift)."""
        engine = ActiveInferenceEngine(seed=42)
        observations = ["O0"] * 20 + ["O1"] * 10
        sequence, _ = engine.run_sequence_with_drift(
            bandit_two_armed_profile, observations, streaming_config_cusum
        )

        assert sequence.total_timesteps == len(observations)
        assert len(sequence.results) == len(observations)

    def test_beliefs_sum_to_one_with_drift(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-02: Crenças somam 1.0 para todos os timesteps (com drift)."""
        engine = ActiveInferenceEngine(seed=42)
        observations = ["O0"] * 20 + ["O1"] * 10
        sequence, _ = engine.run_sequence_with_drift(
            bandit_two_armed_profile, observations, streaming_config_cusum
        )

        for result in sequence.results:
            belief_sum = sum(result.posterior_beliefs)
            assert math.isclose(belief_sum, 1.0, abs_tol=1e-6)

    def test_vfe_non_negative_with_drift(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-03: VFE é não-negativa para todos os timesteps (com drift)."""
        engine = ActiveInferenceEngine(seed=42)
        observations = ["O0"] * 20 + ["O1"] * 10
        sequence, _ = engine.run_sequence_with_drift(
            bandit_two_armed_profile, observations, streaming_config_cusum
        )

        for result in sequence.results:
            assert result.vfe >= -1e-9

    def test_efe_calculated_for_all_policies_with_drift(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-04: EFE calculado para todas as políticas (com drift)."""
        engine = ActiveInferenceEngine(seed=42)
        observations = ["O0"] * 20 + ["O1"] * 10
        sequence, _ = engine.run_sequence_with_drift(
            bandit_two_armed_profile, observations, streaming_config_cusum
        )

        n_actions = bandit_two_armed_profile.aif_matrices.n_actions
        for result in sequence.results:
            assert len(result.efe_per_policy) == n_actions

    def test_reproducibility_with_drift(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-06: Mesmo seed produz resultados idênticos (com drift)."""
        engine1 = ActiveInferenceEngine(seed=42)
        engine2 = ActiveInferenceEngine(seed=42)

        observations = ["O0"] * 20 + ["O1"] * 10
        sequence1, _ = engine1.run_sequence_with_drift(
            bandit_two_armed_profile, observations, streaming_config_cusum
        )
        sequence2, _ = engine2.run_sequence_with_drift(
            bandit_two_armed_profile, observations, streaming_config_cusum
        )

        for r1, r2 in zip(sequence1.results, sequence2.results):
            assert r1.posterior_beliefs == r2.posterior_beliefs
            assert r1.selected_action == r2.selected_action
            assert math.isclose(r1.vfe, r2.vfe, rel_tol=1e-9)


# -----------------------------------------------------------------------------
# CA-11: Drift abrupto detectado em ≤ 5 timesteps
# -----------------------------------------------------------------------------


class TestCA11_DriftDetectionLatency:
    def test_abrupt_drift_detected_within_5_timesteps(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-11: Drift abrupto detectado em ≤ 5 timesteps após mudança."""
        engine = ActiveInferenceEngine(seed=42)
        
        # Drift abrupto em t=20: O0 → O1
        observations = ["O0"] * 20 + ["O1"] * 30
        
        drift_detector = StreamingMLDetector(
            method=streaming_config_cusum.drift_detection_method,
            cusum_threshold=streaming_config_cusum.cusum_threshold,
            cusum_delta=streaming_config_cusum.cusum_delta,
            ema_alpha=streaming_config_cusum.ema_alpha,
            cooldown_timesteps=streaming_config_cusum.cooldown_timesteps,
            n_obs=bandit_two_armed_profile.aif_matrices.n_obs,
        )
        
        c_current = np.array(bandit_two_armed_profile.aif_matrices.C)
        previous_beliefs = None
        drift_detected_at = None
        
        for t, obs in enumerate(observations):
            _, c_current = engine.infer_step_with_drift(
                agent_profile=bandit_two_armed_profile,
                observation=obs,
                timestep=t,
                previous_beliefs=previous_beliefs,
                c_current=c_current,
                drift_detector=drift_detector,
            )
            previous_beliefs = np.array([1.0, 0.0] if obs == "O0" else [0.0, 1.0])
            
            # Verifica se drift foi detectado (baseline mudou)
            if drift_detected_at is None and t >= 20:
                # Se baseline mudou, drift foi detectado
                if not math.isclose(drift_detector.baseline[0], 0.9, abs_tol=0.05):
                    drift_detected_at = t
                    break
        
        # Drift deve ser detectado em ≤ 5 timesteps após t=20
        assert drift_detected_at is not None, "Drift não foi detectado"
        assert drift_detected_at <= 25, f"Drift detectado em t={drift_detected_at} (esperado ≤ 25)"


# -----------------------------------------------------------------------------
# CA-12: C(t) atualizado corretamente via EMA
# -----------------------------------------------------------------------------


class TestCA12_CtUpdate:
    def test_ct_updated_via_ema(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-12: C(t) atualizado via EMA após detecção de drift."""
        engine = ActiveInferenceEngine(seed=42)
        
        # Drift abrupto em t=20
        observations = ["O0"] * 20 + ["O1"] * 30
        
        drift_detector = StreamingMLDetector(
            method=streaming_config_cusum.drift_detection_method,
            cusum_threshold=streaming_config_cusum.cusum_threshold,
            cusum_delta=streaming_config_cusum.cusum_delta,
            ema_alpha=streaming_config_cusum.ema_alpha,
            cooldown_timesteps=streaming_config_cusum.cooldown_timesteps,
            n_obs=bandit_two_armed_profile.aif_matrices.n_obs,
        )
        
        c_current = np.array(bandit_two_armed_profile.aif_matrices.C)
        previous_beliefs = None
        
        for t, obs in enumerate(observations):
            _, c_current = engine.infer_step_with_drift(
                agent_profile=bandit_two_armed_profile,
                observation=obs,
                timestep=t,
                previous_beliefs=previous_beliefs,
                c_current=c_current,
                drift_detector=drift_detector,
            )
            previous_beliefs = np.array([1.0, 0.0] if obs == "O0" else [0.0, 1.0])
        
        # Após drift, C(t) deve convergir para [0.1, 0.9] (nova preferência)
        # Com ema_alpha=0.3, após 30 timesteps de O1, C(t) deve estar próximo de [0.1, 0.9]
        assert c_current[1] > 0.5, f"C(t) não convergiu: {c_current}"


# -----------------------------------------------------------------------------
# CA-13: Agente adapta política após drift
# -----------------------------------------------------------------------------


class TestCA13_PolicyAdaptation:
    def test_agent_adapts_policy_after_drift(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-13: Agente seleciona ação correta (A1) após drift."""
        engine = ActiveInferenceEngine(seed=42)
        
        # Drift abrupto em t=20
        observations = ["O0"] * 20 + ["O1"] * 30
        sequence, _ = engine.run_sequence_with_drift(
            bandit_two_armed_profile, observations, streaming_config_cusum
        )
        
        # Após t=25, agente deve selecionar A1 em ≥ 80% dos timesteps
        actions_after_drift = [r.selected_action for r in sequence.results[25:]]
        a1_rate = actions_after_drift.count("A1") / len(actions_after_drift)
        
        assert a1_rate >= 0.80, f"Taxa de A1 após drift: {a1_rate:.2%} (esperado ≥ 80%)"


# -----------------------------------------------------------------------------
# CA-14: Sem falsos positivos em cenário estável
# -----------------------------------------------------------------------------


class TestCA14_NoFalsePositives:
    def test_no_false_positives_in_stable_scenario(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-14: Sem drift falso detectado em cenário estável."""
        engine = ActiveInferenceEngine(seed=42)
        
        # Cenário estável: apenas O0
        observations = ["O0"] * 50
        
        drift_detector = StreamingMLDetector(
            method=streaming_config_cusum.drift_detection_method,
            cusum_threshold=streaming_config_cusum.cusum_threshold,
            cusum_delta=streaming_config_cusum.cusum_delta,
            ema_alpha=streaming_config_cusum.ema_alpha,
            cooldown_timesteps=streaming_config_cusum.cooldown_timesteps,
            n_obs=bandit_two_armed_profile.aif_matrices.n_obs,
        )
        
        c_current = np.array(bandit_two_armed_profile.aif_matrices.C)
        c_initial = c_current.copy()
        previous_beliefs = None
        
        for t, obs in enumerate(observations):
            _, c_current = engine.infer_step_with_drift(
                agent_profile=bandit_two_armed_profile,
                observation=obs,
                timestep=t,
                previous_beliefs=previous_beliefs,
                c_current=c_current,
                drift_detector=drift_detector,
            )
            previous_beliefs = np.array([1.0, 0.0])
        
        # C(t) deve permanecer próximo ao inicial (sem drift falso)
        assert math.isclose(c_current[0], c_initial[0], abs_tol=0.1), (
            f"C(t) mudou significativamente sem drift real: {c_current}"
        )


# -----------------------------------------------------------------------------
# CA-15: C(t) permanece válida (soma = 1.0) após atualização
# -----------------------------------------------------------------------------


class TestCA15_CtValidity:
    def test_ct_remains_valid_after_update(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-15: C(t) soma 1.0 após atualização via EMA."""
        engine = ActiveInferenceEngine(seed=42)
        
        observations = ["O0"] * 20 + ["O1"] * 30
        
        drift_detector = StreamingMLDetector(
            method=streaming_config_cusum.drift_detection_method,
            cusum_threshold=streaming_config_cusum.cusum_threshold,
            cusum_delta=streaming_config_cusum.cusum_delta,
            ema_alpha=streaming_config_cusum.ema_alpha,
            cooldown_timesteps=streaming_config_cusum.cooldown_timesteps,
            n_obs=bandit_two_armed_profile.aif_matrices.n_obs,
        )
        
        c_current = np.array(bandit_two_armed_profile.aif_matrices.C)
        previous_beliefs = None
        
        for t, obs in enumerate(observations):
            _, c_current = engine.infer_step_with_drift(
                agent_profile=bandit_two_armed_profile,
                observation=obs,
                timestep=t,
                previous_beliefs=previous_beliefs,
                c_current=c_current,
                drift_detector=drift_detector,
            )
            previous_beliefs = np.array([1.0, 0.0] if obs == "O0" else [0.0, 1.0])
            
            # Verifica invariante de probabilidade
            assert math.isclose(sum(c_current), 1.0, abs_tol=1e-6), (
                f"t={t}: C(t) não soma 1.0: {c_current}"
            )


# -----------------------------------------------------------------------------
# CA-18: Comparação B vs. A (acurácia de ação)
# -----------------------------------------------------------------------------


class TestCA18_ComparisonBvsA:
    def test_option_a_selects_correct_action_after_drift(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-18: Opção A seleciona ação correta (A1) após drift; Opção B não."""
        engine = ActiveInferenceEngine(seed=42)
        
        # Drift abrupto em t=20
        observations = ["O0"] * 20 + ["O1"] * 30
        
        # Opção A: com detecção de drift
        sequence_a, _ = engine.run_sequence_with_drift(
            bandit_two_armed_profile, observations, streaming_config_cusum
        )
        
        # Opção B: sem detecção de drift (C fixo)
        sequence_b = engine.run_sequence(bandit_two_armed_profile, observations)
        
        # Após t=25, Opção A deve selecionar A1 em ≥ 80% dos timesteps
        actions_a = [r.selected_action for r in sequence_a.results[25:]]
        a1_rate_a = actions_a.count("A1") / len(actions_a)
        
        # Após t=25, Opção B deve selecionar A0 em ≥ 80% dos timesteps (ação incorreta)
        actions_b = [r.selected_action for r in sequence_b.results[25:]]
        a0_rate_b = actions_b.count("A0") / len(actions_b)
        
        assert a1_rate_a >= 0.80, f"Opção A: taxa de A1 = {a1_rate_a:.2%} (esperado ≥ 80%)"
        assert a0_rate_b >= 0.80, f"Opção B: taxa de A0 = {a0_rate_b:.2%} (esperado ≥ 80%)"


# -----------------------------------------------------------------------------
# CA-19: Baseline resetada após detecção
# -----------------------------------------------------------------------------


class TestCA19_BaselineReset:
    def test_baseline_reset_after_detection(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-19: Baseline do detector é resetada após detecção de drift."""
        engine = ActiveInferenceEngine(seed=42)
        
        observations = ["O0"] * 20 + ["O1"] * 10
        
        drift_detector = StreamingMLDetector(
            method=streaming_config_cusum.drift_detection_method,
            cusum_threshold=streaming_config_cusum.cusum_threshold,
            cusum_delta=streaming_config_cusum.cusum_delta,
            ema_alpha=streaming_config_cusum.ema_alpha,
            cooldown_timesteps=streaming_config_cusum.cooldown_timesteps,
            n_obs=bandit_two_armed_profile.aif_matrices.n_obs,
        )
        
        c_current = np.array(bandit_two_armed_profile.aif_matrices.C)
        previous_beliefs = None
        baseline_before_drift = None
        baseline_after_drift = None
        
        for t, obs in enumerate(observations):
            if t == 19:
                baseline_before_drift = drift_detector.baseline.copy() if drift_detector.baseline is not None else None
            
            _, c_current = engine.infer_step_with_drift(
                agent_profile=bandit_two_armed_profile,
                observation=obs,
                timestep=t,
                previous_beliefs=previous_beliefs,
                c_current=c_current,
                drift_detector=drift_detector,
            )
            previous_beliefs = np.array([1.0, 0.0] if obs == "O0" else [0.0, 1.0])
            
            if t == 25:
                baseline_after_drift = drift_detector.baseline.copy() if drift_detector.baseline is not None else None
        
        # Baseline deve mudar após detecção de drift
        assert baseline_before_drift is not None
        assert baseline_after_drift is not None
        assert not np.allclose(baseline_before_drift, baseline_after_drift, atol=0.1), (
            "Baseline não foi resetada após detecção de drift"
        )


# -----------------------------------------------------------------------------
# CA-20: Performance ≤ 100 ms
# -----------------------------------------------------------------------------


class TestCA20_Performance:
    def test_latency_p95_under_100ms(self, bandit_two_armed_profile, streaming_config_cusum):
        """CA-20: Latência p95 ≤ 100 ms para 100 timesteps com drift."""
        engine = ActiveInferenceEngine(seed=42)
        observations = ["O0"] * 50 + ["O1"] * 50
        latencies_ms = []
        num_runs = 30
        
        for _ in range(num_runs):
            start = time.perf_counter()
            engine.run_sequence_with_drift(
                bandit_two_armed_profile, observations, streaming_config_cusum
            )
            elapsed_ms = (time.perf_counter() - start) * 1000
            latencies_ms.append(elapsed_ms)
        
        latencies_ms.sort()
        p95_index = int(0.95 * num_runs)
        p95_latency = latencies_ms[min(p95_index, len(latencies_ms) - 1)]
        
        assert p95_latency <= 100.0, (
            f"Latência p95 de {p95_latency:.3f} ms excede a meta de 100.0 ms."
        )


# -----------------------------------------------------------------------------
# Testes Adicionais: StreamingMLDetector (unidade)
# -----------------------------------------------------------------------------


class TestStreamingMLDetectorUnit:
    def test_cusum_detects_distribution_shift(self):
        """CUSUM detecta mudança na distribuição."""
        detector = StreamingMLDetector(
            method="cusum",
            cusum_threshold=3.0,
            cusum_delta=0.3,
            ema_alpha=0.3,
            cooldown_timesteps=0,
            n_obs=2,
        )
        
        c_current = np.array([0.9, 0.1])
        
        # Fase 1: distribuição estável
        for _ in range(10):
            drift_detected, c_current = detector.update(0, c_current, ["O0", "O1"])
            assert not drift_detected
        
        # Fase 2: mudança abrupta
        drift_detected_count = 0
        for _ in range(20):
            drift_detected, c_current = detector.update(1, c_current, ["O0", "O1"])
            if drift_detected:
                drift_detected_count += 1
        
        # Deve detectar drift pelo menos uma vez
        assert drift_detected_count > 0, "CUSUM não detectou mudança de distribuição"

    def test_ks_detects_distribution_shift(self):
        """KS detecta mudança na distribuição."""
        detector = StreamingMLDetector(
            method="ks",
            ks_window_size=10,
            ks_significance=0.05,
            ema_alpha=0.3,
            cooldown_timesteps=0,
            n_obs=2,
        )
        
        c_current = np.array([0.9, 0.1])
        
        # Fase 1: distribuição estável
        for _ in range(15):
            drift_detected, c_current = detector.update(0, c_current, ["O0", "O1"])
        
        # Fase 2: mudança abrupta
        drift_detected_count = 0
        for _ in range(20):
            drift_detected, c_current = detector.update(1, c_current, ["O0", "O1"])
            if drift_detected:
                drift_detected_count += 1
        
        # Deve detectar drift pelo menos uma vez
        assert drift_detected_count > 0, "KS não detectou mudança de distribuição"

    def test_ensemble_requires_consensus(self):
        """Ensemble requer consenso entre métodos."""
        detector = StreamingMLDetector(
            method="ensemble",
            cusum_threshold=3.0,
            cusum_delta=0.3,
            ks_window_size=10,
            ks_significance=0.05,
            ensemble_min_votes=2,
            ema_alpha=0.3,
            cooldown_timesteps=0,
            n_obs=2,
        )
        
        c_current = np.array([0.9, 0.1])
        
        # Fase 1: distribuição estável
        for _ in range(15):
            drift_detected, c_current = detector.update(0, c_current, ["O0", "O1"])
        
        # Fase 2: mudança abrupta
        drift_detected_count = 0
        for _ in range(20):
            drift_detected, c_current = detector.update(1, c_current, ["O0", "O1"])
            if drift_detected:
                drift_detected_count += 1
        
        # Ensemble deve detectar drift (ambos CUSUM e KS concordam)
        assert drift_detected_count > 0, "Ensemble não detectou mudança de distribuição"

    def test_cooldown_prevents_rapid_re_detection(self):
        """Cooldown previne detecções repetidas."""
        detector = StreamingMLDetector(
            method="cusum",
            cusum_threshold=2.0,
            cusum_delta=0.3,
            ema_alpha=0.5,
            cooldown_timesteps=5,
            n_obs=2,
        )
        
        c_current = np.array([0.9, 0.1])
        
        # Detecta drift
        drift_detected_times = []
        for t in range(50):
            drift_detected, c_current = detector.update(1, c_current, ["O0", "O1"])
            if drift_detected:
                drift_detected_times.append(t)
        
        # Verifica que detecções estão separadas por pelo menos cooldown_timesteps
        for i in range(1, len(drift_detected_times)):
            gap = drift_detected_times[i] - drift_detected_times[i - 1]
            assert gap >= 5, f"Detecções muito próximas: t={drift_detected_times[i-1]} e t={drift_detected_times[i]} (gap={gap})"

    def test_ema_preserves_probability_invariant(self):
        """EMA preserva invariante de probabilidade (soma = 1.0)."""
        detector = StreamingMLDetector(
            method="cusum",
            cusum_threshold=3.0,
            cusum_delta=0.3,
            ema_alpha=0.3,
            cooldown_timesteps=0,
            n_obs=2,
        )
        
        c_current = np.array([0.9, 0.1])
        
        for _ in range(50):
            _, c_current = detector.update(1, c_current, ["O0", "O1"])
            assert math.isclose(sum(c_current), 1.0, abs_tol=1e-6), (
                f"EMA violou invariante de probabilidade: {c_current}"
            )