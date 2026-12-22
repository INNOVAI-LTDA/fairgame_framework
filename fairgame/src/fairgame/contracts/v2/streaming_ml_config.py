"""Configuração do módulo de Streaming ML para detecção de concept drift (UC-05 Opção A).

Define os hiperparâmetros dos detectores de drift (CUSUM, KS, ensemble)
e da atualização online de C(t) via EMA.
"""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StreamingMLConfig(BaseModel):
    """Configuração do detector de concept drift e atualização de C(t)."""

    model_config = ConfigDict(extra="forbid")

    # Método de detecção
    drift_detection_method: str = Field(
        default="ensemble",
        description="'cusum', 'ks' ou 'ensemble'",
    )

    # Hiperparâmetros do CUSUM
    cusum_threshold: float = Field(
        default=5.0,
        gt=0,
        description="Threshold h para detecção (S_t > h → drift)",
    )
    cusum_tolerance: Optional[float] = Field(
        default=None,
        gt=0,
        description="Tolerância k (se None, calculado automaticamente como 0.5 * delta)",
    )
    cusum_delta: float = Field(
        default=0.5,
        gt=0,
        description="Magnitude mínima de mudança detectável (usado se k=None)",
    )

    # Hiperparâmetros do KS
    ks_window_size: int = Field(
        default=10,
        ge=3,
        description="Tamanho da janela deslizante para distribuição empírica",
    )
    ks_significance: float = Field(
        default=0.05,
        gt=0,
        lt=1,
        description="Nível de significância α para o teste KS",
    )

    # Hiperparâmetros do ensemble
    ensemble_min_votes: int = Field(
        default=2,
        ge=1,
        le=2,
        description="Mínimo de métodos que devem concordar para drift (1 ou 2)",
    )

    # Hiperparâmetros da EMA
    ema_alpha: float = Field(
        default=0.2,
        gt=0,
        le=1.0,
        description="Fator de suavização para atualização de C(t)",
    )

    # Cooldown para evitar detecções repetidas
    cooldown_timesteps: int = Field(
        default=5,
        ge=0,
        description="Timesteps sem detecção após um drift (evita oscilação)",
    )

    @model_validator(mode="after")
    def validate_method_and_parameters(self) -> "StreamingMLConfig":
        """Valida consistência entre método e parâmetros."""
        if self.drift_detection_method not in ("cusum", "ks", "ensemble"):
            raise ValueError(
                f"Método inválido: {self.drift_detection_method}. "
                "Use 'cusum', 'ks' ou 'ensemble'."
            )

        if self.drift_detection_method == "ensemble" and self.ensemble_min_votes > 2:
            raise ValueError(
                f"ensemble_min_votes={self.ensemble_min_votes} excede número de métodos (2)"
            )

        return self