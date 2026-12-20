"""Contratos de dados versão 2 (estabilizados no Estágio 1).

Re-exporta todos os modelos para facilitar o uso:
    from fairgame.contracts.v2 import FWInputContract, SharedDecisionObject
"""

from .enterprise_input import EnterpriseInput, Policy, ProcessStep
from .experiment_config import ExperimentConfig, ScenarioLever
from .flow_simulation import FlowSimulationResult
from .game_result import GameResult, NashEquilibrium  # NOVO
from .game_specs import CournotSpec, GameSpec, PayoffMatrix, ShapleySpec  # ATUALIZADO
from .historical_series import HistoricalDataPoint, HistoricalSeries
from .impact_graph import AuditMetrics, ImpactEdge, ImpactKnowledgeGraph
from .monte_carlo import MonteCarloProjection, StepProjection
from .round_ledger import RoundLedger
from .shared_decision import SharedDecisionObject
from .temporal_graph import GraphEdge, GraphNode, TemporalKnowledgeGraph

__all__ = [
    "EnterpriseInput",
    "Policy",
    "ProcessStep",
    "ExperimentConfig",
    "ScenarioLever",
    "TemporalKnowledgeGraph",
    "GraphNode",
    "GraphEdge",
    "SharedDecisionObject",
    "GameSpec",
    "PayoffMatrix",
    "CournotSpec",
    "ShapleySpec",
    "GameResult",
    "NashEquilibrium",
    "RoundLedger",
    "ImpactEdge",
    "AuditMetrics",
    "ImpactKnowledgeGraph",
    "MonteCarloProjection",
    "StepProjection",
    "FlowSimulationResult",
    "HistoricalSeries",
    "HistoricalDataPoint",
]