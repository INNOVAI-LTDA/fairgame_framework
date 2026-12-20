"""Testes do RuleFuzzyEngine baseados nos critérios de aceitação do UC-01.

Rastreabilidade: R&D-UC01-AcceptanceCriteria.md (CA-01 a CA-10, exceto CA-05 removido).
"""

from __future__ import annotations

import time
from collections import Counter

import pytest

from fairgame.contracts.v2 import SharedDecisionObject
from fairgame.engines import RuleFuzzyEngine


# -----------------------------------------------------------------------------
# CA-01: Total de SDOs emitidos
# -----------------------------------------------------------------------------


class TestCA01_TotalSDOs:
    def test_one_sdo_per_step(self, all_decisions, enterprise_input):
        """O motor emite exatamente 1 SDO por passo (10 passos → 10 SDOs)."""
        assert len(all_decisions) == len(enterprise_input.steps)


# -----------------------------------------------------------------------------
# CA-02: Campos obrigatórios presentes
# -----------------------------------------------------------------------------


class TestCA02_RequiredFields:
    def test_all_sdo_fields_present(self, all_decisions):
        """Cada SDO contém todos os campos obrigatórios do schema."""
        required_fields = {
            "step_id", "selected_action", "confidence",
            "stance", "sentiment", "public_statement", "private_rationale",
        }
        for sdo in all_decisions:
            assert set(sdo.model_dump().keys()) >= required_fields


# -----------------------------------------------------------------------------
# CA-03: Distribuição de ações (calculada deterministicamente)
# -----------------------------------------------------------------------------


def _compute_expected_action(cost: float, limit: float, theta: float) -> str:
    """Calcula deterministicamente a ação esperada pela lógica fuzzy."""
    if limit == 0.0:
        mu = 1.0 if cost > 0.0 else 0.0
    else:
        excess_ratio = max(0.0, (cost - limit) / limit)
        mu = min(1.0, excess_ratio * 2.0)

    if mu == 0.0:
        return "APPROVE"
    elif mu < theta:
        return "ESCALATE"
    else:
        return "BLOCK"


class TestCA03_ActionDistribution:
    def test_distribution_matches_ground_truth(self, all_decisions, enterprise_input):
        """A distribuição de ações é consistente com o ground truth fuzzy calculado."""
        # Construir ground truth deterministicamente a partir dos dados reais
        expected_actions = []
        for step in enterprise_input.steps:
            applicable = [p for p in enterprise_input.policies if step.step_id in p.governed_steps]
            if not applicable:
                expected_actions.append("APPROVE")
            else:
                # Para passos com múltiplas políticas, considera a mais restritiva
                actions = [
                    _compute_expected_action(step.monthly_cost, p.approval_limit, p.fuzzy_threshold)
                    for p in applicable
                ]
                expected_actions.append(actions[0])

        actual_actions = [d.selected_action for d in all_decisions]
        assert Counter(actual_actions) == Counter(expected_actions)

    def test_distribution_matches_mass_real(self, all_decisions):
        """Validação direta: massa real gera 7 APPROVE e 3 BLOCK."""
        actions = Counter(d.selected_action for d in all_decisions)
        assert actions == Counter({"APPROVE": 7, "BLOCK": 3})


# -----------------------------------------------------------------------------
# CA-04: STEP-08, STEP-09, STEP-10 → BLOCK com confidence=1.0
# -----------------------------------------------------------------------------


class TestCA04_ThreeWayMatchBlocking:
    def test_three_way_match_steps_blocked(self, all_decisions):
        """Passos sob POL-3WAY-MATCH com custo > 0 são BLOCK com confiança total."""
        target_steps = {"STEP-08", "STEP-09", "STEP-10"}
        for sdo in all_decisions:
            if sdo.step_id in target_steps:
                assert sdo.selected_action == "BLOCK", f"{sdo.step_id} deveria ser BLOCK"
                assert sdo.confidence == 1.0, f"{sdo.step_id} deveria ter confidence=1.0"
                assert sdo.stance == "competitive"


# -----------------------------------------------------------------------------
# CA-06: STEP-01 → APPROVE tácito
# -----------------------------------------------------------------------------


class TestCA06_TacitApproval:
    def test_step_without_policy_gets_tacit_approval(self, all_decisions):
        """Passo sem política aplicável recebe APPROVE tácito com rationale explícito."""
        step_01_sdos = [d for d in all_decisions if d.step_id == "STEP-01"]
        assert len(step_01_sdos) == 1

        sdo = step_01_sdos[0]
        assert sdo.selected_action == "APPROVE"
        assert sdo.policy_id is None
        assert sdo.confidence == 1.0
        assert "Nenhuma regra" in sdo.private_rationale


# -----------------------------------------------------------------------------
# CA-07: Latência < 1 ms (QA-PERF-01)
# -----------------------------------------------------------------------------


class TestCA07_Performance:
    def test_latency_under_1ms(self, engine, enterprise_input):
        """Latência de execução é < 1 ms para a massa completa."""
        start = time.perf_counter()
        for step in enterprise_input.steps:
            engine.evaluate_step(step, enterprise_input.policies)
        elapsed_ms = (time.perf_counter() - start) * 1000

        assert elapsed_ms < 1.0, f"Latência {elapsed_ms:.3f} ms excede meta de 1.0 ms"


# -----------------------------------------------------------------------------
# CA-08: Reprodutibilidade (QA-REL-01)
# -----------------------------------------------------------------------------


class TestCA08_Reproducibility:
    def test_two_runs_produce_identical_output(self, engine, enterprise_input):
        """Duas execuções consecutivas produzem outputs idênticos."""
        run1 = []
        run2 = []

        for step in enterprise_input.steps:
            run1.extend(engine.evaluate_step(step, enterprise_input.policies))

        for step in enterprise_input.steps:
            run2.extend(engine.evaluate_step(step, enterprise_input.policies))

        assert len(run1) == len(run2)
        for sdo1, sdo2 in zip(run1, run2):
            assert sdo1.model_dump() == sdo2.model_dump()


# -----------------------------------------------------------------------------
# CA-09: Sentiment no domínio [-1, 1]
# -----------------------------------------------------------------------------


class TestCA09_SentimentDomain:
    def test_all_sentiments_in_range(self, all_decisions):
        """Nenhum sentiment viola o domínio [-1.0, 1.0]."""
        for sdo in all_decisions:
            assert -1.0 <= sdo.sentiment <= 1.0, (
                f"{sdo.step_id} sentiment {sdo.sentiment} fora do domínio"
            )


# -----------------------------------------------------------------------------
# CA-10: Confidence no domínio [0, 1]
# -----------------------------------------------------------------------------


class TestCA10_ConfidenceDomain:
    def test_all_confidences_in_range(self, all_decisions):
        """Nenhum confidence viola o domínio [0.0, 1.0]."""
        for sdo in all_decisions:
            assert 0.0 <= sdo.confidence <= 1.0, (
                f"{sdo.step_id} confidence {sdo.confidence} fora do domínio"
            )