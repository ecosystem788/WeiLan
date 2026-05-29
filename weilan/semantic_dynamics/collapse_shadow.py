"""SEMANTIC-DYNAMICS-1.5: semantic collapse shadow transition.

This module previews a discrete collapse q redistribution without mutating the
real overlay. It does not create CollapseEvent, does not regroup, and does not
write back into semantic memory.
"""

import math
from dataclasses import dataclass
from typing import Dict, Tuple

from weilan.kernel.dynamics import CompetitionField
from weilan.semantic_dynamics.carrier import SemanticCarrier
from weilan.semantic_dynamics.collapse_candidate import SemanticCollapseCandidate


CURRENT_COLLAPSE_SHADOW_VERSION = "SEMANTIC-DYNAMICS-1.5"
SHADOW_TRANSITION_MODE = "discrete_jump_shadow_only"
Q_CONSERVATION_TOLERANCE = 1e-9


@dataclass
class SemanticCollapseShadowTransition:
    """Read-only shadow transition for a future semantic collapse."""

    shadow_transition_key: str
    source_candidate_key: str
    source_dominant_carrier_key: str
    pre_total_q: float
    post_total_q: float
    released_q_estimate: float
    pre_dominance_score: float
    post_dominance_score: float
    pre_pressure_score: float
    post_pressure_score: float
    pre_entropy_score: float
    post_entropy_score: float
    dominance_reduced: bool
    pressure_reduced: bool
    entropy_increased: bool
    q_conserved: bool
    identity_reset_scope: str
    stable_semantic_memory_preserved: bool
    old_holder_active_identity_continues: bool
    post_q_distribution: Dict[str, float]
    shadow_transition_mode: str
    real_overlay_not_mutated: bool
    real_collapse_not_started: bool
    collapse_event_not_created: bool
    regroup_not_started: bool
    semantic_memory_not_mutated: bool


def _stable_q_distribution(carriers: Dict[str, SemanticCarrier]) -> Dict[str, float]:
    return {
        carrier_key: max(float(carriers[carrier_key].q), 0.0)
        for carrier_key in sorted(carriers.keys())
    }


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


def _dominance_score(q_distribution: Dict[str, float]) -> float:
    values = tuple(q_distribution.values())
    total = sum(values)
    if total <= 0.0 or not values:
        return 0.0
    return max(values) / total


def _pressure_score(q_distribution: Dict[str, float]) -> float:
    values = sorted(q_distribution.values(), reverse=True)
    if len(values) <= 1:
        return 0.0
    return max(values[0] - values[1], 0.0)


def _entropy_score(q_distribution: Dict[str, float]) -> float:
    total = sum(q_distribution.values())
    if total <= 0.0:
        return 0.0
    normalized_values = tuple(value / total for value in q_distribution.values())
    return _normalized_entropy(normalized_values)


def build_shadow_post_q_distribution(
    carriers: Dict[str, SemanticCarrier],
    collapse_candidate: SemanticCollapseCandidate,
) -> Dict[str, float]:
    """Return a shadow post-collapse q distribution without mutating carriers."""

    pre_distribution = _stable_q_distribution(carriers)
    dominant_key = collapse_candidate.source_dominant_carrier_key
    if dominant_key not in pre_distribution:
        return dict(pre_distribution)

    other_keys = tuple(key for key in pre_distribution.keys() if key != dominant_key)
    if not other_keys:
        return dict(pre_distribution)

    dominant_q = pre_distribution[dominant_key]
    release_q = min(max(collapse_candidate.released_q_estimate, 0.0), dominant_q)
    post_distribution = dict(pre_distribution)
    post_distribution[dominant_key] = dominant_q - release_q
    per_other_release = release_q / len(other_keys)
    for other_key in other_keys:
        post_distribution[other_key] = post_distribution[other_key] + per_other_release

    pre_total = sum(pre_distribution.values())
    post_total = sum(post_distribution.values())
    if post_total > 0.0 and pre_total > 0.0:
        scale = pre_total / post_total
        post_distribution = {
            key: value * scale
            for key, value in post_distribution.items()
        }
    return post_distribution


def build_semantic_collapse_shadow_transition(
    carriers: Dict[str, SemanticCarrier],
    competition_field: CompetitionField,
    collapse_candidate: SemanticCollapseCandidate,
) -> SemanticCollapseShadowTransition:
    """Build a read-only collapse shadow transition."""

    pre_distribution = _stable_q_distribution(carriers)
    post_distribution = build_shadow_post_q_distribution(carriers, collapse_candidate)
    pre_total_q = sum(pre_distribution.values())
    post_total_q = sum(post_distribution.values())
    post_dominance = _dominance_score(post_distribution)
    post_pressure = _pressure_score(post_distribution)
    post_entropy = _entropy_score(post_distribution)
    shadow_key = f"semantic_collapse_shadow:{collapse_candidate.candidate_key}"
    return SemanticCollapseShadowTransition(
        shadow_transition_key=shadow_key,
        source_candidate_key=collapse_candidate.candidate_key,
        source_dominant_carrier_key=collapse_candidate.source_dominant_carrier_key,
        pre_total_q=pre_total_q,
        post_total_q=post_total_q,
        released_q_estimate=collapse_candidate.released_q_estimate,
        pre_dominance_score=float(competition_field.dominance_score),
        post_dominance_score=post_dominance,
        pre_pressure_score=float(competition_field.pressure_score),
        post_pressure_score=post_pressure,
        pre_entropy_score=float(competition_field.entropy_score),
        post_entropy_score=post_entropy,
        dominance_reduced=post_dominance < float(competition_field.dominance_score),
        pressure_reduced=post_pressure < float(competition_field.pressure_score),
        entropy_increased=post_entropy > float(competition_field.entropy_score),
        q_conserved=abs(post_total_q - pre_total_q) <= Q_CONSERVATION_TOLERANCE,
        identity_reset_scope=collapse_candidate.identity_reset_scope,
        stable_semantic_memory_preserved=collapse_candidate.stable_semantic_memory_preserved,
        old_holder_active_identity_continues=collapse_candidate.old_holder_active_identity_continues,
        post_q_distribution=post_distribution,
        shadow_transition_mode=SHADOW_TRANSITION_MODE,
        real_overlay_not_mutated=True,
        real_collapse_not_started=True,
        collapse_event_not_created=True,
        regroup_not_started=True,
        semantic_memory_not_mutated=True,
    )


__all__ = [
    "CURRENT_COLLAPSE_SHADOW_VERSION",
    "Q_CONSERVATION_TOLERANCE",
    "SHADOW_TRANSITION_MODE",
    "SemanticCollapseShadowTransition",
    "build_semantic_collapse_shadow_transition",
    "build_shadow_post_q_distribution",
]
