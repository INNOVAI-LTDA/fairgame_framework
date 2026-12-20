"""Testes de validação dos contratos de dados (E2.3)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from fairgame.contracts.v2 import (
    EnterpriseInput,
    ExperimentConfig,
    Policy,
    ProcessStep,
    SharedDecisionObject,
    TemporalKnowledgeGraph,
)


# -----------------------------------------------------------------------------
# Testes de domínio (invariantes de campo)
# -----------------------------------------------------------------------------


class TestProcessStepDomain:
    def test_monthly_cost_negative_rejected(self):
        with pytest.raises(ValidationError):
            ProcessStep(
                step_id="X", name="X", process_id="X", capability_id="X",
                actor_id="X", system_id="X",
                monthly_volume=1.0, monthly_cost=-100.0, team_hours=1.0,
                dist_params_lognormal=[0.0, 1.0],
            )

    def test_monthly_volume_negative_rejected(self):
        with pytest.raises(ValidationError):
            ProcessStep(
                step_id="X", name="X", process_id="X", capability_id="X",
                actor_id="X", system_id="X",
                monthly_volume=-1.0, monthly_cost=1.0, team_hours=1.0,
                dist_params_lognormal=[0.0, 1.0],
            )

    def test_dist_params_wrong_length_rejected(self):
        with pytest.raises(ValidationError):
            ProcessStep(
                step_id="X", name="X", process_id="X", capability_id="X",
                actor_id="X", system_id="X",
                monthly_volume=1.0, monthly_cost=1.0, team_hours=1.0,
                dist_params_lognormal=[0.0],  # deve ter 2
            )


class TestPolicyDomain:
    def test_fuzzy_threshold_above_one_rejected(self):
        with pytest.raises(ValidationError):
            Policy(
                policy_id="X", approval_limit=1000.0,
                fuzzy_threshold=1.5, governed_steps=["STEP-01"],
            )

    def test_fuzzy_threshold_negative_rejected(self):
        with pytest.raises(ValidationError):
            Policy(
                policy_id="X", approval_limit=1000.0,
                fuzzy_threshold=-0.1, governed_steps=["STEP-01"],
            )


class TestSharedDecisionObjectDomain:
    def test_confidence_above_one_rejected(self):
        with pytest.raises(ValidationError):
            SharedDecisionObject(
                step_id="X", selected_action="APPROVE", confidence=1.5,
                stance="cooperative", sentiment=0.0,
                public_statement="ok", private_rationale="ok",
            )

    def test_sentiment_out_of_range_rejected(self):
        with pytest.raises(ValidationError):
            SharedDecisionObject(
                step_id="X", selected_action="APPROVE", confidence=0.5,
                stance="cooperative", sentiment=2.0,
                public_statement="ok", private_rationale="ok",
            )


class TestExperimentConfigDomain:
    def test_n_rounds_le_25_rejected(self):
        with pytest.raises(ValidationError):
            ExperimentConfig(
                experiment_id="X", seed=42, n_rounds=20,
                prompt_language="pt-BR", budget_usd=10.0,
            )

    def test_budget_zero_rejected(self):
        with pytest.raises(ValidationError):
            ExperimentConfig(
                experiment_id="X", seed=42, n_rounds=30,
                prompt_language="pt-BR", budget_usd=0.0,
            )


# -----------------------------------------------------------------------------
# Testes de extra="forbid"
# -----------------------------------------------------------------------------


class TestExtraFieldsForbidden:
    def test_process_step_rejects_extra(self):
        with pytest.raises(ValidationError, match="extra_forbidden"):
            ProcessStep(
                step_id="X", name="X", process_id="X", capability_id="X",
                actor_id="X", system_id="X",
                monthly_volume=1.0, monthly_cost=1.0, team_hours=1.0,
                dist_params_lognormal=[0.0, 1.0],
                campo_extra=42,
            )

    def test_policy_rejects_extra(self):
        with pytest.raises(ValidationError, match="extra_forbidden"):
            Policy(
                policy_id="X", approval_limit=1000.0,
                fuzzy_threshold=0.5, governed_steps=["STEP-01"],
                campo_extra=42,
            )

    def test_shared_decision_rejects_extra(self):
        with pytest.raises(ValidationError, match="extra_forbidden"):
            SharedDecisionObject(
                step_id="X", selected_action="APPROVE", confidence=1.0,
                stance="cooperative", sentiment=0.5,
                public_statement="ok", private_rationale="ok",
                campo_extra=42,
            )


# -----------------------------------------------------------------------------
# Testes de massa sintética (integração)
# -----------------------------------------------------------------------------


class TestMassDataValidation:
    def test_enterprise_input_loads(self, enterprise_input):
        assert len(enterprise_input.steps) == 10
        assert len(enterprise_input.policies) == 4

    def test_experiment_config_loads(self, experiment_config):
        assert experiment_config.seed == 42
        assert experiment_config.n_rounds > 25
        assert experiment_config.budget_usd > 0

    def test_temporal_graph_loads(self, temporal_graph):
        assert len(temporal_graph.nodes) > 0
        assert len(temporal_graph.edges) > 0
        assert temporal_graph.timestamp is not None