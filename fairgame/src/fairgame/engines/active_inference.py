"""Motor de Active Inference (UC-05 — Opção B: núcleo puro).

Baseado em Friston (2010) e Mancinelli et al. (2026). Implementa:
- Minimização de VFE (Energia Livre Variacional) para atualização de crenças
- Minimização de EFE (Energia Livre Esperada) para seleção de políticas
- Matrizes POMDP: A (verossimilhança), B (transição), C (preferências), D (inicial)

Esta é a Opção B (Active Inference puro, sem Streaming ML).
"""

from __future__ import annotations

import math
import time
from typing import List, Optional, Tuple

import numpy as np

from fairgame.contracts.v2.active_inference import (
    AgentProfile,
    AIFMatrices,
    InferenceResult,
    InferenceSequence,
)


class ActiveInferenceEngine:
    """Motor de Active Inference (Opção B — sem Streaming ML).

    Implementa inferência bayesiana ativa via minimização de VFE/EFE
    em ambientes parcialmente observáveis (POMDP).
    """

    # Constante numérica para evitar log(0)
    EPSILON = 1e-12

    def __init__(self, seed: int = 42):
        """Inicializa o motor com seed para reprodutibilidade."""
        self.seed = seed
        self._rng = np.random.default_rng(seed)

    def _safe_log(self, x: np.ndarray) -> np.ndarray:
        """Logaritmo seguro (evita log(0))."""
        return np.log(np.maximum(x, self.EPSILON))

    def _normalize(self, x: np.ndarray) -> np.ndarray:
        """Normaliza vetor para soma = 1.0 (distribuição de probabilidade)."""
        total = x.sum()
        if total <= 0:
            # Fallback: distribuição uniforme
            return np.ones_like(x) / len(x)
        return x / total

    def _compute_prior(
        self,
        previous_beliefs: np.ndarray,
        B: np.ndarray,
        action_idx: Optional[int] = None,
    ) -> np.ndarray:
        """Calcula prior p(D_t) a partir de crença anterior e matriz B.

        Para uma ação específica: prior[d'] = Σ_d B[a, d, d'] * beliefs[d]
        Para ação esperada (média sobre políticas): usa crença anterior diretamente.
        """
        if action_idx is not None:
            # Transição determinística sob ação específica
            # B[action_idx] tem forma [n_states, n_states] onde B[a][d][d'] = p(d'|d, a)
            transition_matrix = B[action_idx]  # [n_states, n_states]
            # prior[d'] = Σ_d B[a][d][d'] * beliefs[d]
            prior = transition_matrix.T @ previous_beliefs
        else:
            # Sem ação específica: prior = crença anterior (modelo de persistência)
            prior = previous_beliefs.copy()

        return self._normalize(prior)

    def _compute_vfe(
        self,
        observation_idx: int,
        posterior: np.ndarray,
        prior: np.ndarray,
        A: np.ndarray,
    ) -> float:
        """Calcula Energia Livre Variacional (VFE).

        F = Σ_d q(d) [ln q(d) - ln p(O|d) - ln p(d)]

        Onde:
        - q(d): posterior (crença aproximada)
        - p(O|d): verossimilhança (linha da matriz A)
        - p(d): prior
        """
        likelihood = A[:, observation_idx]  # p(O|d) para cada estado d

        log_q = self._safe_log(posterior)
        log_likelihood = self._safe_log(likelihood)
        log_prior = self._safe_log(prior)

        # F = Σ q(d) * [ln q(d) - ln p(O|d) - ln p(d)]
        vfe = float(np.sum(posterior * (log_q - log_likelihood - log_prior)))

        return vfe

    def _minimize_vfe(
        self,
        observation_idx: int,
        prior: np.ndarray,
        A: np.ndarray,
        tolerance: float,
        max_iterations: int,
    ) -> Tuple[np.ndarray, float, int, bool]:
        """Minimiza VFE via iteração de ponto fixo (message passing).

        Atualização: q(d) ∝ p(O|d) * p(d)
        (Solução fechada para inferência bayesiana exata)

        Returns:
            (posterior, vfe, iterations, converged)
        """
        likelihood = A[:, observation_idx]

        # Solução analítica (Bayes exato): q(d) ∝ p(O|d) * p(d)
        posterior_unnormalized = likelihood * prior
        posterior = self._normalize(posterior_unnormalized)

        # Calcular VFE na solução
        vfe = self._compute_vfe(observation_idx, posterior, prior, A)

        # Para o caso de Bayes exato, converge em 1 iteração
        return posterior, vfe, 1, True

    def _compute_efe_for_policy(
        self,
        policy_action_idx: int,
        posterior: np.ndarray,
        B: np.ndarray,
        C: np.ndarray,
        A: np.ndarray,
    ) -> Tuple[float, float, float]:
        """Calcula EFE para uma política específica.

        G(π) = valor_epistêmico - valor_pragmático

        Onde:
        - valor_epistêmico: E[ln q(D|O) - ln q(D)] (redução de incerteza)
        - valor_pragmático: E[ln C(O) - ln q(O)] (alinhamento com preferências)

        Returns:
            (efe_total, valor_epistêmico, valor_pragmático)
        """
        n_states = len(posterior)
        n_obs = len(C)

        # Calcular estado esperado no próximo timestep sob a política
        # predicted_state[d'] = Σ_d B[a][d][d'] * posterior[d]
        transition_matrix = B[policy_action_idx]
        predicted_state = self._normalize(transition_matrix.T @ posterior)

        # Calcular observações esperadas: q(O) = Σ_d A[d][O] * predicted_state[d]
        predicted_obs = self._normalize(A.T @ predicted_state)

        # Valor pragmático: -E[ln C(O)] + E[ln q(O)]
        # = -Σ_O q(O) * [ln C(O) - ln q(O)]
        # Quanto menor, melhor alinhado com preferências
        log_C = self._safe_log(C)
        log_q_obs = self._safe_log(predicted_obs)
        pragmatic_value = float(np.sum(predicted_obs * (log_q_obs - log_C)))

        # Valor epistêmico: redução de incerteza (information gain)
        # = E[ln q(D|O) - ln q(D)]
        # Aproximação: entropia do posterior vs. entropia do predicted_state
        entropy_posterior = -float(np.sum(posterior * self._safe_log(posterior)))
        entropy_predicted = -float(np.sum(predicted_state * self._safe_log(predicted_state)))
        epistemic_value = entropy_predicted - entropy_posterior

        # EFE total = epistêmico - pragmático
        # (minimizar EFE = maximizar valor pragmático e reduzir incerteza)
        efe = epistemic_value - pragmatic_value

        return efe, epistemic_value, pragmatic_value

    def _select_policy(
        self,
        efe_per_policy: dict,
        temperature: float,
    ) -> str:
        """Seleciona política que minimiza EFE via softmax.

        Para temperature → 0: seleção greedy (min EFE)
        Para temperature → ∞: seleção uniforme
        """
        policy_ids = list(efe_per_policy.keys())
        efe_values = np.array([efe_per_policy[p] for p in policy_ids])

        # Softmax sobre -EFE (porque queremos minimizar EFE)
        neg_efe = -efe_values
        neg_efe_shifted = neg_efe - neg_efe.max()  # estabilidade numérica
        exp_efe = np.exp(neg_efe_shifted / temperature)
        probabilities = exp_efe / exp_efe.sum()

        # Seleção determinística baseada no seed
        selected_idx = int(self._rng.choice(len(policy_ids), p=probabilities))
        return policy_ids[selected_idx]

    def infer_step(
        self,
        agent_profile: AgentProfile,
        observation: str,
        timestep: int,
        previous_beliefs: Optional[np.ndarray] = None,
    ) -> InferenceResult:
        """Executa um passo de inferência ativa.

        Args:
            agent_profile: Perfil do agente com matrizes A, B, C, D.
            observation: Observação recebida no timestep atual.
            timestep: Índice do timestep (0-indexed).
            previous_beliefs: Crenças do timestep anterior (ou None para usar D).

        Returns:
            InferenceResult com crenças atualizadas, VFE, EFE e ação selecionada.
        """
        start_time = time.perf_counter()

        matrices = agent_profile.aif_matrices
        A = np.array(matrices.A)
        B = np.array(matrices.B)
        C = np.array(matrices.C)
        D = np.array(matrices.D)

        # Converter observação para índice
        if observation not in agent_profile.observation_ids:
            raise ValueError(f"Observação desconhecida: {observation}")
        obs_idx = agent_profile.observation_ids.index(observation)

        # 1. Calcular prior (a partir de crença anterior ou D)
        if previous_beliefs is None:
            prior = D.copy()
        else:
            prior = previous_beliefs.copy()

        # 2. Minimizar VFE para atualizar crenças
        posterior, vfe, vfe_iters, converged = self._minimize_vfe(
            observation_idx=obs_idx,
            prior=prior,
            A=A,
            tolerance=agent_profile.vfe_tolerance,
            max_iterations=agent_profile.max_vfe_iterations,
        )

        # 3. Calcular EFE para cada política (ação)
        efe_per_policy = {}
        for action_idx, action_id in enumerate(agent_profile.action_ids):
            efe, _, _ = self._compute_efe_for_policy(
                policy_action_idx=action_idx,
                posterior=posterior,
                B=B,
                C=C,
                A=A,
            )
            efe_per_policy[action_id] = efe

        # 4. Selecionar política que minimiza EFE
        selected_policy = self._select_policy(
            efe_per_policy=efe_per_policy,
            temperature=agent_profile.efe_temperature,
        )
        selected_action = selected_policy  # No caso mais simples, política = ação

        computation_time_ms = (time.perf_counter() - start_time) * 1000

        return InferenceResult(
            agent_id=agent_profile.agent_id,
            timestep=timestep,
            posterior_beliefs=posterior.tolist(),
            prior_beliefs=prior.tolist(),
            vfe=vfe,
            efe_per_policy=efe_per_policy,
            selected_action=selected_action,
            selected_policy=selected_policy,
            observation=observation,
            seed=self.seed,
            computation_time_ms=computation_time_ms,
            vfe_iterations_used=vfe_iters,
            converged=converged,
        )

    def run_sequence(
        self,
        agent_profile: AgentProfile,
        observations: List[str],
    ) -> InferenceSequence:
        """Executa sequência de inferência ativa ao longo de múltiplos timesteps.

        Args:
            agent_profile: Perfil do agente.
            observations: Lista de observações (uma por timestep).

        Returns:
            InferenceSequence com resultados de todos os timesteps.
        """
        results: List[InferenceResult] = []
        previous_beliefs: Optional[np.ndarray] = None

        for t, observation in enumerate(observations):
            result = self.infer_step(
                agent_profile=agent_profile,
                observation=observation,
                timestep=t,
                previous_beliefs=previous_beliefs,
            )
            results.append(result)
            previous_beliefs = np.array(result.posterior_beliefs)

        # Estatísticas agregadas
        vfe_values = [r.vfe for r in results]
        comp_times = [r.computation_time_ms for r in results]
        convergence_flags = [r.converged for r in results]

        return InferenceSequence(
            agent_id=agent_profile.agent_id,
            results=results,
            total_timesteps=len(results),
            mean_vfe=sum(vfe_values) / len(vfe_values),
            mean_computation_time_ms=sum(comp_times) / len(comp_times),
            convergence_rate=sum(convergence_flags) / len(convergence_flags),
            seed=self.seed,
        )