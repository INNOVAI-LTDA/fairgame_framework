"""Motor de Projeção Probabilística Bayesiana + Monte Carlo (UC-02).

Baseado em Khoshkonesh et al. (2026) — Bayesian-Monte Carlo para projeção
de prazos e riscos em grafos de atividades organizacionais.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional

import numpy as np

from fairgame.contracts.v2.enterprise_input import EnterpriseInput, ProcessStep
from fairgame.contracts.v2.monte_carlo import MonteCarloProjection, StepProjection


class BayesianMCEngine:
    """
    Motor de projeção probabilística que combina:
    1. Atualização Bayesiana MAP (Maximum A Posteriori) sobre parâmetros (μ, σ)
    2. Propagação Monte Carlo de distribuições lognormais
    3. Cálculo de percentis P10/P50/P90, criticidade e probabilidade de estouro
    """

    def __init__(self, seed: int = 42):
        """Inicializa o motor com seed para reprodutibilidade."""
        self.seed = seed
        self._rng = np.random.default_rng(seed)

    def _update_map(
        self,
        mu_prior: float,
        sigma_prior: float,
        historical_observations: Optional[List[float]],
    ) -> tuple[float, float]:
        """
        Atualização Bayesiana MAP sobre parâmetros (μ, σ) da distribuição lognormal.

        Se não houver observações históricas, retorna os priors inalterados.
        Se houver, aplica estimativa MAP para distribuição lognormal:
        - μ_MAP = mean(log(observations))
        - σ_MAP = std(log(observations))
        """
        if not historical_observations or len(historical_observations) < 2:
            return mu_prior, sigma_prior

        # Filtrar valores válidos (> 0 para logaritmo)
        valid_obs = [x for x in historical_observations if x > 0]
        if len(valid_obs) < 2:
            return mu_prior, sigma_prior

        log_obs = np.log(valid_obs)
        mu_map = float(np.mean(log_obs))
        sigma_map = float(np.std(log_obs, ddof=1))

        # Garantir sigma > 0
        if sigma_map <= 0:
            sigma_map = sigma_prior

        return mu_map, sigma_map

    def _compute_percentiles(
        self, mu: float, sigma: float, mc_iterations: int
    ) -> tuple[float, float, float, np.ndarray]:
        """
        Executa Monte Carlo e calcula percentis P10, P50, P90.

        Retorna (p10, p50, p90, samples) para permitir análise adicional.
        """
        # Amostragem da distribuição lognormal
        samples = self._rng.lognormal(mean=mu, sigma=sigma, size=mc_iterations)

        p10 = float(np.percentile(samples, 10))
        p50 = float(np.percentile(samples, 50))
        p90 = float(np.percentile(samples, 90))

        return p10, p50, p90, samples

    def _compute_criticality(
        self, p90: float, all_p90_values: List[float]
    ) -> float:
        """
        Calcula índice de criticidade normalizado [0, 1].

        Criticidade = (p90 do passo - min_p90) / (max_p90 - min_p90)
        Se todos os p90 forem iguais, retorna 0.5 (criticidade neutra).
        """
        if not all_p90_values:
            return 0.5

        min_p90 = min(all_p90_values)
        max_p90 = max(all_p90_values)

        if max_p90 == min_p90:
            return 0.5

        return (p90 - min_p90) / (max_p90 - min_p90)

    def _compute_overrun_probability(
        self, samples: np.ndarray, threshold: float
    ) -> float:
        """
        Calcula probabilidade de estouro (valor exceder threshold).

        overrun_probability = P(X > threshold) = 1 - CDF(threshold)
        """
        if threshold <= 0:
            return 1.0

        exceed_count = np.sum(samples > threshold)
        return float(exceed_count / len(samples))

    def run_monte_carlo(
        self,
        enterprise_input: EnterpriseInput,
        mc_iterations: int = 10000,
        historical_series: Optional[Dict[str, List[float]]] = None,
        overrun_thresholds: Optional[Dict[str, float]] = None,
    ) -> MonteCarloProjection:
        """
        Executa projeção Monte Carlo para todos os passos do EnterpriseInput.

        Args:
            enterprise_input: Dados operacionais da organização.
            mc_iterations: Número de iterações Monte Carlo por passo (padrão: 10.000).
            historical_series: Dicionário {step_id: [observações]} para atualização MAP.
            overrun_thresholds: Dicionário {step_id: threshold} para cálculo de estouro.

        Returns:
            MonteCarloProjection com projeções P10/P50/P90 para cada passo.
        """
        # Resetar RNG para garantir reprodutibilidade
        self._rng = np.random.default_rng(self.seed)

        historical_series = historical_series or {}
        overrun_thresholds = overrun_thresholds or {}

        step_projections: List[StepProjection] = []
        all_p90_values: List[float] = []

        # Primeira passagem: calcular P90 para todos os passos (necessário para criticidade)
        temp_projections: List[tuple] = []
        for step in enterprise_input.steps:
            mu_prior, sigma_prior = step.dist_params_lognormal[0], step.dist_params_lognormal[1]

            # Atualização MAP (se houver dados históricos)
            historical_obs = historical_series.get(step.step_id)
            mu_post, sigma_post = self._update_map(mu_prior, sigma_prior, historical_obs)

            # Monte Carlo
            p10, p50, p90, samples = self._compute_percentiles(
                mu_post, sigma_post, mc_iterations
            )
            all_p90_values.append(p90)
            temp_projections.append((step, mu_prior, sigma_prior, mu_post, sigma_post, p10, p50, p90, samples))

        # Segunda passagem: calcular criticidade e overrun, construir StepProjections
        for (step, mu_prior, sigma_prior, mu_post, sigma_post, p10, p50, p90, samples) in temp_projections:
            criticality = self._compute_criticality(p90, all_p90_values)

            threshold = overrun_thresholds.get(step.step_id, p90 * 1.2)  # Default: 20% acima do P90
            overrun_prob = self._compute_overrun_probability(samples, threshold)

            step_proj = StepProjection(
                step_id=step.step_id,
                mu_prior=mu_prior,
                sigma_prior=sigma_prior,
                mu_posterior=mu_post,
                sigma_posterior=sigma_post,
                p10=p10,
                p50=p50,
                p90=p90,
                criticality_index=criticality,
                overrun_probability=overrun_prob,
                mc_iterations_used=mc_iterations,
                seed_used=self.seed,
            )
            step_projections.append(step_proj)

        # Verificar se MAP foi aplicado
        map_applied = any(
            sp.mu_posterior != sp.mu_prior or sp.sigma_posterior != sp.sigma_prior
            for sp in step_projections
        )

        return MonteCarloProjection(
            experiment_id=f"EXP-MC-{self.seed}",
            step_projections=step_projections,
            total_mc_iterations=mc_iterations * len(enterprise_input.steps),
            seed=self.seed,
            map_update_applied=map_applied,
        )