"""Motor de Decisão Determinístico com Lógica Fuzzy (UC-01)."""

from __future__ import annotations

from typing import List

from fairgame.contracts.v2.enterprise_input import Policy, ProcessStep
from fairgame.contracts.v2.shared_decision import SharedDecisionObject


class RuleFuzzyEngine:
    """
    Motor de auditoria determinística de alçadas com lógica fuzzy.
    
    Avalia passos de processo contra políticas de governança, calculando o grau 
    de pertinência à violação (μ) e comparando com o limiar fuzzy (θ).
    """

    def evaluate_step(self, step: ProcessStep, policies: List[Policy]) -> List[SharedDecisionObject]:
        """
        Avalia um único passo de processo contra as políticas aplicáveis.

        Args:
            step: O passo de processo a ser avaliado.
            policies: Lista de todas as políticas de governança.

        Returns:
            Lista de SharedDecisionObject representando as decisões para este passo.
        """
        decisions = []
        
        # Encontrar políticas que governam este passo
        applicable_policies = [p for p in policies if step.step_id in p.governed_steps]
        
        if not applicable_policies:
            # Fluxo Alternativo A: Sem política aplicável → aprovação tácita
            decisions.append(SharedDecisionObject(
                step_id=step.step_id,
                policy_id=None,
                selected_action="APPROVE",
                confidence=1.0,
                stance="cooperative",
                sentiment=0.5,
                public_statement=f"Passo {step.step_id} aprovado (sem política restritiva aplicável).",
                private_rationale="Nenhuma regra de alçada ou compliance vincula este passo."
            ))
            return decisions

        for policy in applicable_policies:
            cost = step.monthly_cost
            limit = policy.approval_limit
            theta = policy.fuzzy_threshold
            
            # Cálculo do grau de pertinência à violação (μ)
            if limit == 0.0:
                # Fluxo Alternativo B: Regra estrita (ex: 3-Way Match). Qualquer custo > 0 é violação total.
                mu = 1.0 if cost > 0.0 else 0.0
            else:
                # Excesso relativo normalizado. Ex: 50% acima do limite -> μ = 1.0
                excess_ratio = max(0.0, (cost - limit) / limit)
                mu = min(1.0, excess_ratio * 2.0) 
            
            # Máquina de estados de decisão baseada no limiar fuzzy (θ)
            if mu == 0.0:
                action = "APPROVE"
                confidence = 1.0
                stance = "cooperative"
                sentiment = 0.8
                statement = f"APROVADO: Custo (R$ {cost:,.2f}) dentro da alçada (R$ {limit:,.2f})."
                rationale = f"μ={mu:.2f} < θ={theta}. Conformidade total."
                
            elif mu < theta:
                action = "ESCALATE"
                confidence = round(1.0 - mu, 3)
                stance = "mixed_motive"
                sentiment = 0.0
                statement = f"ESCALONAR: Custo (R$ {cost:,.2f}) excede levemente a alçada (R$ {limit:,.2f}). Revisão necessária."
                rationale = f"μ={mu:.2f} < θ={theta}. Violação parcial, dentro da zona de tolerância fuzzy."
                
            else:
                action = "BLOCK"
                confidence = round(mu, 3)
                stance = "competitive"
                sentiment = -0.8
                statement = f"BLOQUEADO: Custo (R$ {cost:,.2f}) viola severamente a alçada (R$ {limit:,.2f})."
                rationale = f"μ={mu:.2f} >= θ={theta}. Violação crítica detectada pelo motor fuzzy."

            decisions.append(SharedDecisionObject(
                step_id=step.step_id,
                policy_id=policy.policy_id,
                selected_action=action,
                confidence=confidence,
                stance=stance,
                sentiment=sentiment,
                public_statement=statement,
                private_rationale=rationale
            ))
            
        return decisions