"""Contratos de dados versão 2 (estabilizados no Estágio 1)."""


from .iterated_game import (  # NOVO
    GameHistory,
    IteratedGameSpec,
    RoundOutcome,
    Strategy,
    TournamentResult,
    TournamentSpec,
)

from .active_inference import ( 
    AIFMatrices,
    AgentProfile,
    InferenceResult,
    InferenceSequence,
)
from .enterprise_input import EnterpriseInput, Policy, ProcessStep
from .experiment_config import ExperimentConfig, ScenarioLever
from .flow_simulation import FlowSimulationResult
from .game_result import GameResult, NashEquilibrium
from .game_specs import CournotSpec, GameSpec, PayoffMatrix, ShapleySpec
from .historical_series import HistoricalDataPoint, HistoricalSeries
from .impact_graph import AuditMetrics, ImpactEdge, ImpactKnowledgeGraph
from .monte_carlo import MonteCarloProjection, StepProjection
from .round_ledger import RoundLedger
from .shared_decision import SharedDecisionObject
from .temporal_graph import GraphEdge, GraphNode, TemporalKnowledgeGraph
from .streaming_ml_config import StreamingMLConfig

__all__ = [
    # Active Inference
    "AIFMatrices",
    "AgentProfile",
    "InferenceResult",
    "InferenceSequence",
    "StreamingMLConfig",
    # Enterprise
    "EnterpriseInput",
    "Policy",
    "ProcessStep",
    "ExperimentConfig",
    "ScenarioLever",
    # Temporal
    "TemporalKnowledgeGraph",
    "GraphNode",
    "GraphEdge",
    # Decisions
    "SharedDecisionObject",
    # Games
    "GameSpec",
    "PayoffMatrix",
    "CournotSpec",
    "ShapleySpec",
    "GameResult",
    "NashEquilibrium",
    # Ledger
    "RoundLedger",
    # Impact
    "ImpactEdge",
    "AuditMetrics",
    "ImpactKnowledgeGraph",
    # Monte Carlo
    "MonteCarloProjection",
    "StepProjection",
    # Flow
    "FlowSimulationResult",
    # Historical
    "HistoricalSeries",
    "HistoricalDataPoint",
    "GameHistory",
    "IteratedGameSpec",
    "RoundOutcome",
    "Strategy",
    "TournamentResult",
    "TournamentSpec",
]