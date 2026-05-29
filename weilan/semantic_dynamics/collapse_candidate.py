"""SEMANTIC-DYNAMICS-1.4: semantic collapse candidate schema.

This module turns collapse readiness into a read-only collapse candidate. It does
not release q, does not create CollapseEvent, does not regroup, and does not
write back into semantic memory.
"""

from dataclasses import dataclass

from weilan.kernel.dynamics import CompetitionField
from weilan.semantic_dynamics.collapse_readout import SemanticCollapseReadiness


CURRENT_COLLAPSE_CANDIDATE_VERSION = "SEMANTIC-DYNAMICS-1.4"
COLLAPSE_CANDIDATE_MODE = "discrete_jump_candidate_only"
Q_RELEASE_MODE = "excess_over_uniform_baseline_estimate_only"


@dataclass
class SemanticCollapseCandidate:
    """Read-only candidate for a future semantic collapse transition."""

    candidate_key: str
    source_dominant_carrier_key: str
    source_carrier_count: int
    source_dominance_score: float
    source_pressure_score: float
    source_entropy_score: float
    collapse_readiness_score: float
    collapse_candidate_ready: bool
    collapse_mode: str
    identity_reset_scope: str
    stable_semantic_memory_preserved: bool
    active_holder_identity_reset_required: bool
    old_holder_active_identity_continues: bool
    released_q_estimate: float
    q_release_mode: str
    regroup_required: bool
    regroup_candidate_generation_required: bool
    real_collapse_not_started: bool
    collapse_event_not_created: bool
    semantic_memory_not_mutated: bool


def semantic_released_q_estimate(competition_field: CompetitionField) -> float:
    """Estimate future released q without mutating any carrier."""

    carrier_count = int(competition_field.carrier_count)
    if carrier_count <= 0:
        return 0.0
    uniform_baseline = 1.0 / carrier_count
    dominance_score = max(float(competition_field.dominance_score), 0.0)
    return max(dominance_score - uniform_baseline, 0.0)


def build_semantic_collapse_candidate(
    competition_field: CompetitionField,
    collapse_readiness: SemanticCollapseReadiness,
    source_dominant_carrier_key: str,
) -> SemanticCollapseCandidate:
    """Build a read-only collapse candidate from semantic competition readout."""

    dominant_key = source_dominant_carrier_key or "none"
    candidate_key = f"semantic_collapse_candidate:{dominant_key}"
    return SemanticCollapseCandidate(
        candidate_key=candidate_key,
        source_dominant_carrier_key=source_dominant_carrier_key,
        source_carrier_count=int(competition_field.carrier_count),
        source_dominance_score=float(competition_field.dominance_score),
        source_pressure_score=float(competition_field.pressure_score),
        source_entropy_score=float(competition_field.entropy_score),
        collapse_readiness_score=collapse_readiness.collapse_readiness_score,
        collapse_candidate_ready=collapse_readiness.collapse_candidate_ready,
        collapse_mode=COLLAPSE_CANDIDATE_MODE,
        identity_reset_scope=collapse_readiness.identity_reset_scope,
        stable_semantic_memory_preserved=collapse_readiness.stable_semantic_memory_preserved,
        active_holder_identity_reset_required=collapse_readiness.active_holder_identity_reset_required,
        old_holder_active_identity_continues=False,
        released_q_estimate=semantic_released_q_estimate(competition_field),
        q_release_mode=Q_RELEASE_MODE,
        regroup_required=collapse_readiness.regroup_required,
        regroup_candidate_generation_required=True,
        real_collapse_not_started=True,
        collapse_event_not_created=True,
        semantic_memory_not_mutated=True,
    )


__all__ = [
    "COLLAPSE_CANDIDATE_MODE",
    "CURRENT_COLLAPSE_CANDIDATE_VERSION",
    "Q_RELEASE_MODE",
    "SemanticCollapseCandidate",
    "build_semantic_collapse_candidate",
    "semantic_released_q_estimate",
]
