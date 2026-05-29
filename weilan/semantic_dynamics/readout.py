"""SEMANTIC-DYNAMICS-1.2: semantic competition readout.

This module reads dominance, pressure and entropy from normalized semantic
carriers. It does not mutate carriers, does not collapse, and does not write
back into semantic memory.
"""

import math
from typing import Dict, Tuple

from weilan.kernel.dynamics import CompetitionField
from weilan.semantic_dynamics.carrier import SemanticCarrier


CURRENT_READOUT_VERSION = "SEMANTIC-DYNAMICS-1.2"


def semantic_q_distribution(carriers: Dict[str, SemanticCarrier]) -> Dict[str, float]:
    """Return non-negative carrier q values in stable key order."""

    return {
        carrier_key: max(float(carriers[carrier_key].q), 0.0)
        for carrier_key in sorted(carriers.keys())
    }


def semantic_dominance_distribution(
    carriers: Dict[str, SemanticCarrier],
) -> Dict[str, float]:
    """Return normalized per-carrier dominance readout."""

    q_distribution = semantic_q_distribution(carriers)
    total_q = sum(q_distribution.values())
    if total_q <= 0.0:
        return {carrier_key: 0.0 for carrier_key in q_distribution.keys()}
    return {
        carrier_key: q_value / total_q
        for carrier_key, q_value in q_distribution.items()
    }


def semantic_dominant_carrier_key(carriers: Dict[str, SemanticCarrier]) -> str:
    """Return the carrier key with highest q, using key order as tie breaker."""

    q_distribution = semantic_q_distribution(carriers)
    if not q_distribution:
        return ""
    return max(q_distribution.keys(), key=lambda key: (q_distribution[key], key))


def _normalized_entropy(values: Tuple[float, ...]) -> float:
    positive_values = tuple(value for value in values if value > 0.0)
    count = len(values)
    if count <= 1 or not positive_values:
        return 0.0
    total = sum(positive_values)
    if total <= 0.0:
        return 0.0
    entropy = 0.0
    for value in positive_values:
        probability = value / total
        entropy -= probability * math.log(probability)
    return entropy / math.log(count)


def semantic_pressure_score(carriers: Dict[str, SemanticCarrier]) -> float:
    """Return pressure as the gap between the first and second q values."""

    q_values = sorted(semantic_q_distribution(carriers).values(), reverse=True)
    if len(q_values) <= 1:
        return 0.0
    return max(q_values[0] - q_values[1], 0.0)


def build_semantic_competition_field(
    carriers: Dict[str, SemanticCarrier],
) -> CompetitionField:
    """Build a read-only semantic competition field from carriers."""

    dominance_distribution = semantic_dominance_distribution(carriers)
    dominance_values = tuple(dominance_distribution.values())
    dominance_score = max(dominance_values) if dominance_values else 0.0
    entropy_score = _normalized_entropy(dominance_values)
    pressure_score = semantic_pressure_score(carriers)
    return CompetitionField(
        carrier_count=len(carriers),
        dominance_score=dominance_score,
        entropy_score=entropy_score,
        pressure_score=pressure_score,
    )


__all__ = [
    "CURRENT_READOUT_VERSION",
    "build_semantic_competition_field",
    "semantic_dominance_distribution",
    "semantic_dominant_carrier_key",
    "semantic_pressure_score",
    "semantic_q_distribution",
]
