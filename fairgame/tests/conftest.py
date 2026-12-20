"""Fixtures compartilhadas para a suite de testes do FAIRGAME."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import pytest

from fairgame.contracts.v2 import (
    EnterpriseInput,
    ExperimentConfig,
    TemporalKnowledgeGraph,
)
from fairgame.contracts.validators import sanitize_and_fill_edge_ids
from fairgame.engines import RuleFuzzyEngine


# Caminho da massa sintética (ajustável via variável de ambiente ou fixture)
MASS_DATA_PATH = Path(
    "/content/drive/MyDrive/PROJETOS/ValueOS/R&D/Data/massa-ficticia-compras-edt.json"
)


@pytest.fixture(scope="session")
def raw_mass_data() -> Dict[str, Any]:
    """Carrega o JSON bruto da massa sintética."""
    if not MASS_DATA_PATH.exists():
        pytest.skip(f"Massa sintética não encontrada em {MASS_DATA_PATH}")
    with open(MASS_DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="session")
def sanitized_data(raw_mass_data: Dict[str, Any]) -> Dict[str, Any]:
    """Aplica R-01 (trim) e R-03 (edge_id fallback)."""
    return sanitize_and_fill_edge_ids(raw_mass_data)


@pytest.fixture(scope="session")
def enterprise_input(sanitized_data: Dict[str, Any]) -> EnterpriseInput:
    """Contrato 1A validado."""
    return EnterpriseInput(**sanitized_data["enterprise_input"])


@pytest.fixture(scope="session")
def experiment_config(sanitized_data: Dict[str, Any]) -> ExperimentConfig:
    """Contrato 1B validado."""
    return ExperimentConfig(**sanitized_data["experiment_config"])


@pytest.fixture(scope="session")
def temporal_graph(sanitized_data: Dict[str, Any]) -> TemporalKnowledgeGraph:
    """Contrato 2 validado."""
    return TemporalKnowledgeGraph(**sanitized_data["temporal_knowledge_graph_seed"])


@pytest.fixture(scope="session")
def engine() -> RuleFuzzyEngine:
    """Instância do RuleFuzzyEngine."""
    return RuleFuzzyEngine()


@pytest.fixture(scope="session")
def all_decisions(engine: RuleFuzzyEngine, enterprise_input: EnterpriseInput):
    """Executa o motor sobre todos os passos e retorna a lista de SDOs."""
    decisions = []
    for step in enterprise_input.steps:
        decisions.extend(engine.evaluate_step(step, enterprise_input.policies))
    return decisions