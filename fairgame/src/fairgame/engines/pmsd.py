"""Motor de Simulação Agregada de Fluxos (Process Mining + System Dynamics).

Baseado em Pourbafrani & van der Aalst (2020) e Fiter et al. (2026).
Modela a dinâmica temporal de processos organizacionais usando equações
de estoque-fluxo (System Dynamics) com análise de ruptura de estoque.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from fairgame.contracts.v2.enterprise_input import EnterpriseInput, ProcessStep
from fairgame.contracts.v2.flow_simulation import FlowSimulationResult


class PMSDEngine:
    """
    Motor de simulação PMSD que modela a dinâmica temporal de processos
    usando equações de estoque-fluxo (System Dynamics).
    """

    def __init__(self, seed: int = 42):
        """Inicializa o motor com seed para reprodutibilidade."""
        self.seed = seed

    def _aggregate_process_metrics(
        self, steps: List[ProcessStep]
    ) -> Tuple[float, float, float, float]:
        """
        Agrega métricas de todos os passos de um processo.

        Returns:
            (monthly_volume_total, team_hours_total, monthly_cost_total, tau)
        """
        monthly_volume_total = sum(s.monthly_volume for s in steps)
        team_hours_total = sum(s.team_hours for s in steps)
        monthly_cost_total = sum(s.monthly_cost for s in steps)

        # τ = tempo médio de processamento (h/unidade)
        tau = team_hours_total / monthly_volume_total if monthly_volume_total > 0 else 1.0

        return monthly_volume_total, team_hours_total, monthly_cost_total, tau

    def _simulate_process(
        self,
        process_id: str,
        steps: List[ProcessStep],
        horizon_months: int,
        demand_shock: Optional[Dict[int, float]] = None,
    ) -> FlowSimulationResult:
        """
        Simula a dinâmica temporal de um processo usando equações de estoque-fluxo.

        Args:
            process_id: Identificador do processo.
            steps: Lista de passos pertencentes ao processo.
            horizon_months: Horizonte de simulação em meses.
            demand_shock: Dicionário {month_index: shock_factor} para choques de demanda.
                         Ex: {3: 0.3} significa +30% de demanda no mês 3.

        Returns:
            FlowSimulationResult com séries temporais e análise de ruptura.
        """
        demand_shock = demand_shock or {}

        # Agregar métricas do processo
        monthly_volume, team_hours, monthly_cost, tau = self._aggregate_process_metrics(steps)

        # Capacidade mensal (unidades/mês)
        capacity = team_hours / tau if tau > 0 else monthly_volume

        # Condição inicial: estoque = 1 mês de demanda (estado estacionário)
        initial_stock = monthly_volume

        # Séries temporais
        stock_series: List[float] = []
        flow_series: List[float] = []
        saturation_series: List[float] = []
        unit_cost_series: List[float] = []
        stockout_series: List[bool] = []
        backlog_series: List[float] = []

        # Estado inicial
        stock = initial_stock

        # Simulação mês a mês (integração de Euler)
        for t in range(horizon_months):
            # Entradas (demanda) com choque opcional
            shock_factor = demand_shock.get(t, 0.0)
            entries = monthly_volume * (1.0 + shock_factor)

            # Vazão (flow) limitada pela capacidade e pelo estoque disponível
            flow = min(capacity, stock / tau) if tau > 0 else min(capacity, stock)

            # Saturação
            saturation = flow / capacity if capacity > 0 else 0.0

            # Custo unitário
            unit_cost = monthly_cost / flow if flow > 0 else float("inf")

            # Ruptura de estoque e backlog
            stockout = stock > capacity
            backlog = max(0.0, stock - capacity)

            # Atualizar séries
            stock_series.append(stock)
            flow_series.append(flow)
            saturation_series.append(saturation)
            unit_cost_series.append(unit_cost)
            stockout_series.append(stockout)
            backlog_series.append(backlog)

            # Atualizar estoque para o próximo mês (equação de balanço)
            stock = stock + entries - flow

            # Garantir que estoque não seja negativo (não permite "estoque negativo")
            if stock < 0:
                stock = 0.0

        # Identificar meses de ruptura (1-indexed)
        stockout_months = [t + 1 for t, r in enumerate(stockout_series) if r]

        # Calcular backlog máximo
        max_backlog = max(backlog_series) if backlog_series else 0.0

        # Calcular tempo de recuperação (meses após a última ruptura até S[t] <= C)
        recovery_months = 0
        if stockout_months:
            last_stockout_month = stockout_months[-1]  # 1-indexed
            # Contar meses consecutivos após a última ruptura até recuperação
            for t in range(last_stockout_month, horizon_months):
                if stock_series[t] <= capacity:
                    recovery_months = t - last_stockout_month + 1
                    break
            else:
                # Se não recuperou até o fim do horizonte
                recovery_months = horizon_months - last_stockout_month + 1

        return FlowSimulationResult(
            process_id=process_id,
            horizon_months=horizon_months,
            stock_series=stock_series,
            flow_series=flow_series,
            saturation_series=saturation_series,
            unit_cost_series=unit_cost_series,
            stockout_series=stockout_series,
            backlog_series=backlog_series,
            stockout_months=stockout_months,
            max_backlog=max_backlog,
            recovery_months=recovery_months,
            seed=self.seed,
            initial_stock=initial_stock,
            capacity=capacity,
        )

    def run_simulation(
        self,
        enterprise_input: EnterpriseInput,
        demand_shocks: Optional[Dict[str, Dict[int, float]]] = None,
    ) -> List[FlowSimulationResult]:
        """
        Executa simulação PMSD para todos os processos do EnterpriseInput.

        Args:
            enterprise_input: Dados operacionais da organização.
            demand_shocks: Dicionário {process_id: {month_index: shock_factor}}.
                          Ex: {"PROC-COMPRAS": {3: 0.3}} aplica +30% de demanda
                          no mês 3 para o processo PROC-COMPRAS.

        Returns:
            Lista de FlowSimulationResult, um por processo distinto.
        """
        demand_shocks = demand_shocks or {}

        # Agrupar passos por process_id
        process_steps: Dict[str, List[ProcessStep]] = defaultdict(list)
        for step in enterprise_input.steps:
            process_steps[step.process_id].append(step)

        # Simular cada processo
        results: List[FlowSimulationResult] = []
        for process_id, steps in process_steps.items():
            process_shocks = demand_shocks.get(process_id, {})
            result = self._simulate_process(
                process_id=process_id,
                steps=steps,
                horizon_months=enterprise_input.horizon_months,
                demand_shock=process_shocks,
            )
            results.append(result)

        return results