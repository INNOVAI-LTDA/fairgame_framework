"""Regras de sanitização e validação pré-ingestão (R-01, R-02, R-03)."""

from __future__ import annotations

from typing import Any, Dict, List, Union

from .v2.temporal_graph import GraphEdge


def clean_dict_keys(obj: Any) -> Any:
    """
    R-01: Remove espaços em branco no início e no fim de:
    - Todas as chaves de dicionário
    - Todos os valores string (inclusive dentro de listas)
    """
    if isinstance(obj, dict):
        return {k.strip(): clean_dict_keys(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_dict_keys(item) for item in obj]
    elif isinstance(obj, str):
        return obj.strip()
    return obj


def generate_edge_id(edge: GraphEdge) -> str:
    """R-03: Gera deterministicamente edge_id no formato '{source_id}->{target_id}:{relation_type}'."""
    return f"{edge.source_id}->{edge.target_id}:{edge.relation_type}"


def sanitize_and_fill_edge_ids(
    raw_data: Dict[str, Any],
) -> Dict[str, Any]:
    """Aplica R-01 (trim de chaves e valores) e R-03 (fallback de edge_id) em um dicionário bruto."""
    cleaned = clean_dict_keys(raw_data)

    tkg = cleaned.get("temporal_knowledge_graph_seed")
    if isinstance(tkg, dict) and "edges" in tkg:
        for edge_dict in tkg["edges"]:
            if not edge_dict.get("edge_id"):
                edge_dict["edge_id"] = (
                    f"{edge_dict['source_id']}->{edge_dict['target_id']}:"
                    f"{edge_dict['relation_type']}"
                )

    return cleaned