"""Módulo de Streaming ML para detecção de concept drift (UC-05 Opção A).

Implementa três métodos de detecção:
1. CUSUM (Cumulative Sum) — detecção de mudança na média
2. KS (Kolmogorov-Smirnov) — teste não-paramétrico de distribuição
3. Ensemble — votação majoritária entre CUSUM e KS

E atualização online de C(t) via EMA (Exponential Moving Average).

Baseado em:
- Basseville & Nikiforov (1993) — CUSUM
- Massey (1951) — KS test
- Mancinelli et al. (2026) — Streaming ML para Active Inference
"""

from __future__ import annotations

import math
from typing import List, Optional, Tuple

import numpy as np


class StreamingMLDetector:
    """Detector de concept drift com múltiplos métodos e atualização de C(t)."""

    def __init__(
        self,
        method: str = "ensemble",
        cusum_threshold: float = 5.0,
        cusum_tolerance: Optional[float] = None,
        cusum_delta: float = 0.5,
        ks_window_size: int = 10,
        ks_significance: float = 0.05,
        ensemble_min_votes: int = 2,
        ema_alpha: float = 0.2,
        cooldown_timesteps: int = 5,
        n_obs: int = 2,
    ):
        """Inicializa o detector com os hiperparâmetros configurados."""
        self.method = method
        self.cusum_threshold = cusum_threshold
        self.cusum_delta = cusum_delta
        self.ks_window_size = ks_window_size
        self.ks_significance = ks_significance
        self.ensemble_min_votes = ensemble_min_votes
        self.ema_alpha = ema_alpha
        self.cooldown_timesteps = cooldown_timesteps
        self.n_obs = n_obs

        # Tolerância do CUSUM (calculada automaticamente se None)
        self.cusum_tolerance = (
            cusum_tolerance if cusum_tolerance is not None else 0.5 * cusum_delta
        )

        # Estado interno
        self.baseline: Optional[np.ndarray] = None  # C de referência
        self.cusum_statistics: np.ndarray = np.zeros(n_obs)  # S_t para cada observação
        self.observation_window: List[np.ndarray] = []  # janela deslizante para KS
        self.timesteps_since_last_drift: int = cooldown_timesteps  # inicia liberado

        # Estatísticas acumuladas para cálculo automático de sigma (CUSUM)
        self._running_sum: np.ndarray = np.zeros(n_obs)
        self._running_sq_sum: np.ndarray = np.zeros(n_obs)
        self._running_count: int = 0

    def _compute_running_sigma(self) -> np.ndarray:
        """Calcula desvio padrão acumulado para ajuste automático do CUSUM."""
        if self._running_count < 2:
            return np.ones(self.n_obs)  # fallback
        mean = self._running_sum / self._running_count
        variance = (self._running_sq_sum / self._running_count) - mean**2
        variance = np.maximum(variance, 1e-12)  # evita divisão por zero
        return np.sqrt(variance)

    def _update_running_stats(self, observation_distribution: np.ndarray) -> None:
        """Atualiza estatísticas acumuladas para cálculo de sigma."""
        self._running_sum += observation_distribution
        self._running_sq_sum += observation_distribution**2
        self._running_count += 1

    def _cusum_detect(self, observation_distribution: np.ndarray) -> bool:
        """Detecta drift via CUSUM (Cumulative Sum).

        S_t = max(0, S_{t-1} + (x_t - mu_0) - k)
        Drift detectado se S_t > h para qualquer dimensão.
        """
        if self.baseline is None:
            return False

        sigma = self._compute_running_sigma()
        k = self.cusum_tolerance * sigma  # tolerância adaptativa

        # Atualiza estatística CUSUM para cada dimensão
        innovation = observation_distribution - self.baseline
        self.cusum_statistics = np.maximum(
            0.0, self.cusum_statistics + np.abs(innovation) - k
        )

        # Drift detectado se qualquer dimensão exceder threshold
        return bool(np.any(self.cusum_statistics > self.cusum_threshold))

    def _ks_detect(self, observation_distribution: np.ndarray) -> bool:
        """Detecta drift via teste KS (Kolmogorov-Smirnov) de 2 amostras.

        Compara distribuição empírica (janela) com baseline.
        """
        if self.baseline is None:
            return False

        if len(self.observation_window) < self.ks_window_size:
            return False

        # Constrói distribuição empírica da janela
        window_array = np.array(self.observation_window[-self.ks_window_size :])
        empirical_distribution = window_array.mean(axis=0)

        # Estatística KS: máxima diferença absoluta entre CDFs
        # Para distribuições categóricas, CDF é soma acumulada
        cdf_empirical = np.cumsum(empirical_distribution)
        cdf_baseline = np.cumsum(self.baseline)
        d_ks = float(np.max(np.abs(cdf_empirical - cdf_baseline)))

        # Valor crítico aproximado para KS de 2 amostras (n1=n2=window_size)
        # Fórmula de Massey (1951): c(alpha) * sqrt((n1+n2)/(n1*n2))
        # Para alpha=0.05, c ≈ 1.36
        n = self.ks_window_size
        c_alpha = 1.36 if self.ks_significance == 0.05 else 1.22  # simplificação
        d_critical = c_alpha * math.sqrt(2.0 / n)

        return d_ks > d_critical

    def _ensemble_detect(self, observation_distribution: np.ndarray) -> bool:
        """Detecta drift via votação entre CUSUM e KS."""
        cusum_vote = self._cusum_detect(observation_distribution)
        ks_vote = self._ks_detect(observation_distribution)

        votes = sum([cusum_vote, ks_vote])
        return votes >= self.ensemble_min_votes

    def _detect_drift(self, observation_distribution: np.ndarray) -> bool:
        """Dispatch para o método de detecção configurado."""
        # Respeita cooldown após última detecção
        if self.timesteps_since_last_drift < self.cooldown_timesteps:
            return False

        if self.method == "cusum":
            return self._cusum_detect(observation_distribution)
        elif self.method == "ks":
            return self._ks_detect(observation_distribution)
        elif self.method == "ensemble":
            return self._ensemble_detect(observation_distribution)
        else:
            raise ValueError(f"Método desconhecido: {self.method}")

    def _update_ema(
        self, c_current: np.ndarray, observation_distribution: np.ndarray
    ) -> np.ndarray:
        """Atualiza C(t) via EMA (Exponential Moving Average).

        C(t+1) = alpha * C_observed + (1 - alpha) * C(t)
        Garante que C(t+1) permanece como distribuição de probabilidade.
        """
        c_updated = (
            self.ema_alpha * observation_distribution + (1.0 - self.ema_alpha) * c_current
        )
        # Normaliza para garantir soma = 1.0 (invariante de probabilidade)
        total = c_updated.sum()
        if total > 0:
            c_updated = c_updated / total
        else:
            c_updated = np.ones_like(c_updated) / len(c_updated)
        return c_updated

    def _observation_to_distribution(
        self, observation_idx: int, observation_ids: List[str]
    ) -> np.ndarray:
        """Converte observação discreta em distribuição one-hot."""
        distribution = np.zeros(self.n_obs)
        distribution[observation_idx] = 1.0
        return distribution

    def update(
        self,
        observation_idx: int,
        c_current: np.ndarray,
        observation_ids: List[str],
    ) -> Tuple[bool, np.ndarray]:
        """Atualiza o detector e retorna (drift_detected, c_updated).

        Args:
            observation_idx: Índice da observação recebida.
            c_current: Preferências atuais C(t).
            observation_ids: Lista de IDs das observações.

        Returns:
            (drift_detected, c_updated): Flag de drift e C(t) atualizado.
        """
        observation_distribution = self._observation_to_distribution(
            observation_idx, observation_ids
        )

        # Inicializa baseline na primeira observação
        if self.baseline is None:
            self.baseline = c_current.copy()

        # Atualiza estatísticas acumuladas
        self._update_running_stats(observation_distribution)

        # Atualiza janela deslizante para KS
        self.observation_window.append(observation_distribution)
        if len(self.observation_window) > self.ks_window_size * 2:
            self.observation_window = self.observation_window[-self.ks_window_size * 2 :]

        # Detecta drift
        drift_detected = self._detect_drift(observation_distribution)

        if drift_detected:
            # Atualiza C(t) via EMA
            c_updated = self._update_ema(c_current, observation_distribution)

            # Reseta baseline e estatísticas do detector
            self.baseline = c_updated.copy()
            self.cusum_statistics = np.zeros(self.n_obs)
            self.observation_window.clear()
            self.timesteps_since_last_drift = 0

            return True, c_updated
        else:
            self.timesteps_since_last_drift += 1
            return False, c_current.copy()

    def reset(self) -> None:
        """Reseta o estado interno do detector."""
        self.baseline = None
        self.cusum_statistics = np.zeros(self.n_obs)
        self.observation_window.clear()
        self.timesteps_since_last_drift = self.cooldown_timesteps
        self._running_sum = np.zeros(self.n_obs)
        self._running_sq_sum = np.zeros(self.n_obs)
        self._running_count = 0