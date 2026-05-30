"""SEMANTIC-DYNAMICS-1.8: next competition readout and effective delta gate.

This module reads the next competition field from regroup candidates and decides
whether the remaining effective delta is relevant enough to continue the cycle.
It does not select a real holder, does not commit competition, and does not
write back into semantic memory.
"""

import math
from dataclasses import dataclass
from typing import Dict, Tuple

from weilan.semantic_dynamics.regroup_candidate import SemanticRegroupCandidateSet


CURRENT_NEXT_COMPETITION_VERSION = "SEMANTIC-DYNAMICS-1.8"
NEXT_COMPETITION_MODE = "readout_with_effective_delta_gate"
DEFAULT_EFFECTIVE_DELTA_THRESHOLD = 1e-6


@dataclass
class SemanticNextCompetitionReadout:
    """Read-only next-cycle competition field from regroup candidates."""

    source_regroup_candidate_count: int
    source_regroup_total_q: float
    next_candidate_count: int
    next_competition_total_q: float
    next_q_conserved: bool
    next_candidate_q_distribution: Dict[str, float]
    next_dominant_candidate_key: str
    next_dominance_score: float
    next_pressure_score: float
    next_entropy_score: float
    next_effective_delta_score: float
    effective_delta_threshold: float
    next_holder_candidate_ready: bool
    effective_delta_below_output_relevance: bool
    cycle_continue_required: bool
    semantic_dynamics_yield_allowed: bool
    next_holder_not_committed: bool
    real_holder_not_selected: bool
    real_competition_not_committed: bool
    semantic_memory_not_mutated: bool
    next_competition_mode: str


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


def _normalized_distribution(q_distribution: Dict[str, float]) -> Dict[str, float]:
    total_q = sum(q_distribution.values())
    if total_q <= 0.0:
        return {key: 0.0 for key in q_distribution.keys()}
    return {key: value / total_q for key, value in q_distribution.items()}


def _pressure_score(q_distribution: Dict[str, float]) -> float:
    values = sorted(q_distribution.values(), reverse=True)
    if len(values) <= 1:
        return 0.0
    return max(values[0] - values[1], 0.0)


def _dominant_key(q_distribution: Dict[str, float]) -> str:
    if not q_distribution:
        return ""
    return max(q_distribution.keys(), key=lambda key: (q_distribution[key], key))


def _uniform_baseline(candidate_count: int) -> float:
    if candidate_count <= 0:
        return 0.0
    return 1.0 / float(candidate_count)


def build_semantic_next_competition_readout(
    regroup_candidates: SemanticRegroupCandidateSet,
    effective_delta_threshold: float = DEFAULT_EFFECTIVE_DELTA_THRESHOLD,
) -> SemanticNextCompetitionReadout:
    """Build next competition readout and decide whether the cycle should yield."""

    q_distribution = dict(regroup_candidates.regroup_candidate_q_distribution)
    next_total_q = sum(q_distribution.values())
    normalized = _normalized_distribution(q_distribution)
    normalized_values = tuple(normalized.values())
    next_candidate_count = len(q_distribution)
    next_dominance = max(normalized_values) if normalized_values else 0.0
    next_pressure = _pressure_score(normalized)
    next_entropy = _normalized_entropy(normalized_values)
    uniform_baseline = _uniform_baseline(next_candidate_count)
    next_effective_delta = max(next_dominance - uniform_baseline, 0.0) + next_pressure
    below_output_relevance = next_effective_delta <= effective_delta_threshold
    next_holder_candidate_ready = not below_output_relevance
    return SemanticNextCompetitionReadout(
        source_regroup_candidate_count=regroup_candidates.regroup_candidate_count,
        source_regroup_total_q=regroup_candidates.regroup_candidate_total_q,
        next_candidate_count=next_candidate_count,
        next_competition_total_q=next_total_q,
        next_q_conserved=abs(next_total_q - regroup_candidates.regroup_candidate_total_q) <= 1e-9,
        next_candidate_q_distribution=q_distribution,
        next_dominant_candidate_key=_dominant_key(q_distribution),
        next_dominance_score=next_dominance,
        next_pressure_score=next_pressure,
        next_entropy_score=next_entropy,
        next_effective_delta_score=next_effective_delta,
        effective_delta_threshold=effective_delta_threshold,
        next_holder_candidate_ready=next_holder_candidate_ready,
        effective_delta_below_output_relevance=below_output_relevance,
        cycle_continue_required=not below_output_relevance,
        semantic_dynamics_yield_allowed=below_output_relevance,
        next_holder_not_committed=True,
        real_holder_not_selected=True,
        real_competition_not_committed=True,
        semantic_memory_not_mutated=True,
        next_competition_mode=NEXT_COMPETITION_MODE,
    )


__all__ = [
    "CURRENT_NEXT_COMPETITION_VERSION",
    "DEFAULT_EFFECTIVE_DELTA_THRESHOLD",
    "NEXT_COMPETITION_MODE",
    "SemanticNextCompetitionReadout",
    "build_semantic_next_competition_readout",
]
