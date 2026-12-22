"""Contratos de dados para Active Inference (UC-05).

Define as matrizes do POMDP (A, B, C, D), perfil do agente e resultados
de inferência, seguindo a formulação de Friston (2010) e Mancinelli et al. (2026).
"""

from __future__ import annotations

from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AIFMatrices(BaseModel):
    """Matrizes do POMDP para Active Inference.

    A (verossimilhança): p(O|D) — probabilidade de observação dado estado
    B (transição): p(D'|D,u) — transição de estado sob ação
    C (preferências): p(O) — distribuição de preferência sobre observações
    D (inicial): p(D_0) — crença inicial sobre estado
    """

    model_config = ConfigDict(extra="forbid")

    # Matriz A: p(O|D) — dimensão [n_states][n_obs]
    A: List[List[float]]
    # Matriz B: p(D'|D,u) — dimensão [n_actions][n_states][n_states]
    B: List[List[List[float]]]
    # Matriz C: p(O) — dimensão [n_obs]
    C: List[float]
    # Matriz D: p(D_0) — dimensão [n_states]
    D: List[float]

    n_states: int = Field(..., ge=2, le=20)
    n_obs: int = Field(..., ge=2, le=20)
    n_actions: int = Field(..., ge=2, le=10)

    @model_validator(mode="after")
    def validate_matrices_dimensions_and_stochasticity(self) -> "AIFMatrices":
        """Valida dimensões e invariantes estocásticos das matrizes."""
        import math

        # Dimensões de A
        if len(self.A) != self.n_states:
            raise ValueError(f"A deve ter {self.n_states} linhas (estados)")
        for i, row in enumerate(self.A):
            if len(row) != self.n_obs:
                raise ValueError(f"A[{i}] deve ter {self.n_obs} colunas (observações)")
            row_sum = sum(row)
            if not math.isclose(row_sum, 1.0, abs_tol=1e-6):
                raise ValueError(f"A[{i}] deve somar 1.0 (soma={row_sum})")
            if any(p < 0 or p > 1 for p in row):
                raise ValueError(f"A[{i}] contém probabilidades fora de [0, 1]")

        # Dimensões de B
        if len(self.B) != self.n_actions:
            raise ValueError(f"B deve ter {self.n_actions} fatias (ações)")
        for a_idx, action_slice in enumerate(self.B):
            if len(action_slice) != self.n_states:
                raise ValueError(f"B[{a_idx}] deve ter {self.n_states} linhas")
            for s_idx, state_row in enumerate(action_slice):
                if len(state_row) != self.n_states:
                    raise ValueError(f"B[{a_idx}][{s_idx}] deve ter {self.n_states} colunas")
                row_sum = sum(state_row)
                if not math.isclose(row_sum, 1.0, abs_tol=1e-6):
                    raise ValueError(f"B[{a_idx}][{s_idx}] deve somar 1.0 (soma={row_sum})")
                if any(p < 0 or p > 1 for p in state_row):
                    raise ValueError(f"B[{a_idx}][{s_idx}] contém probabilidades fora de [0, 1]")

        # Dimensões de C
        if len(self.C) != self.n_obs:
            raise ValueError(f"C deve ter {self.n_obs} elementos")
        c_sum = sum(self.C)
        if not math.isclose(c_sum, 1.0, abs_tol=1e-6):
            raise ValueError(f"C deve somar 1.0 (soma={c_sum})")
        if any(p < 0 or p > 1 for p in self.C):
            raise ValueError("C contém probabilidades fora de [0, 1]")

        # Dimensões de D
        if len(self.D) != self.n_states:
            raise ValueError(f"D deve ter {self.n_states} elementos")
        d_sum = sum(self.D)
        if not math.isclose(d_sum, 1.0, abs_tol=1e-6):
            raise ValueError(f"D deve somar 1.0 (soma={d_sum})")
        if any(p < 0 or p > 1 for p in self.D):
            raise ValueError("D contém probabilidades fora de [0, 1]")

        return self


class AgentProfile(BaseModel):
    """Perfil de um agente de Active Inference."""

    model_config = ConfigDict(extra="forbid")

    agent_id: str
    engine_type: str = Field(default="active_inference", frozen=True)
    aif_matrices: AIFMatrices

    # Hiperparâmetros de inferência
    vfe_tolerance: float = Field(default=1e-6, gt=0)
    max_vfe_iterations: int = Field(default=100, ge=1, le=1000)
    efe_temperature: float = Field(default=1.0, gt=0)  # softmax temperature

    # Mapeamento de ações/observações para IDs legíveis
    action_ids: List[str] = Field(..., description="IDs das ações (tamanho = n_actions)")
    observation_ids: List[str] = Field(..., description="IDs das observações (tamanho = n_obs)")
    state_ids: List[str] = Field(..., description="IDs dos estados (tamanho = n_states)")

    @model_validator(mode="after")
    def validate_id_mappings(self) -> "AgentProfile":
        """Valida que os mapeamentos de IDs têm dimensões corretas."""
        if len(self.action_ids) != self.aif_matrices.n_actions:
            raise ValueError(
                f"action_ids deve ter {self.aif_matrices.n_actions} elementos"
            )
        if len(self.observation_ids) != self.aif_matrices.n_obs:
            raise ValueError(
                f"observation_ids deve ter {self.aif_matrices.n_obs} elementos"
            )
        if len(self.state_ids) != self.aif_matrices.n_states:
            raise ValueError(
                f"state_ids deve ter {self.aif_matrices.n_states} elementos"
            )
        return self


class InferenceResult(BaseModel):
    """Resultado de um passo de inferência ativa (Opção B — sem drift)."""

    model_config = ConfigDict(extra="forbid")

    agent_id: str
    timestep: int = Field(..., ge=0)

    # Crenças atualizadas (posterior sobre estados)
    posterior_beliefs: List[float] = Field(..., description="q(D_t)")

    # Prior usado (derivado de B e crença anterior)
    prior_beliefs: List[float] = Field(..., description="p(D_t) antes da observação")

    # Energias calculadas
    vfe: float = Field(..., description="Energia Livre Variacional")
    efe_per_policy: Dict[str, float] = Field(..., description="{policy_id: G(pi)}")

    # Ação e política selecionadas
    selected_action: str
    selected_policy: str

    # Observação recebida
    observation: str

    # Metadados
    seed: int = Field(..., ge=0)
    computation_time_ms: float = Field(..., ge=0)
    vfe_iterations_used: int = Field(..., ge=1)
    converged: bool = Field(..., description="VFE convergiu dentro da tolerância")


class InferenceSequence(BaseModel):
    """Sequência temporal de resultados de inferência ativa."""

    model_config = ConfigDict(extra="forbid")

    agent_id: str
    results: List[InferenceResult]

    # Estatísticas agregadas
    total_timesteps: int = Field(..., ge=1)
    mean_vfe: float = Field(..., ge=0)
    mean_computation_time_ms: float = Field(..., ge=0)
    convergence_rate: float = Field(..., ge=0, le=1, description="Fração de timesteps convergidos")

    # Metadados
    seed: int = Field(..., ge=0)