"""SEMANTIC-DYNAMICS-1.3: semantic collapse readiness readout.

This module reads whether a semantic competition field is near a discrete
collapse boundary. It does not create CollapseEvent, does not reset memory, and
does not write back into semantic memory.
"""

from dataclasses import dataclass

from weilan.kernel.dynamics import CompetitionField


CURRENT_COLLAPSE_READOUT_VERSION = "SEMANTIC-DYNAMICS-1.3"
COLLAPSE_MODE = "discrete_jump_readout_only"
IDENTITY_RESET_SCOPE = "active_holder_slot"
DEFAULT_COLLAPSE_READINESS_THRESHOLD = 0.1


@dataclass
class SemanticCollapseReadiness:
    """Read-only collapse readiness for semantic dynamics."""

    collapse_readiness_score: float
    collapse_candidate_ready: bool
    collapse_mode: str
    identity_reset_scope: str
    stable_semantic_memory_preserved: bool
    active_holder_identity_reset_required: bool
    regroup_required: bool
    real_collapse_not_started: bool
    collapse_event_not_created: bool
    semantic_memory_not_mutated: bool


def semantic_collapse_readiness_score(
    competition_field: CompetitionField,
) -> float:
    """Return readiness score from dominance, pressure, and low entropy."""

    dominance_score = max(float(competition_field.dominance_score), 0.0)
    pressure_score = max(float(competition_field.pressure_score), 0.0)
    entropy_score = min(max(float(competition_field.entropy_score), 0.0), 1.0)
    concentration_score = 1.0 - entropy_score
    return dominance_score * pressure_score * concentration_score


def build_semantic_collapse_readiness(
    competition_field: CompetitionField,
    threshold: float = DEFAULT_COLLAPSE_READINESS_THRESHOLD,
) -> SemanticCollapseReadiness:
    """Build read-only semantic collapse readiness.

    Semantic collapse maps the low-level identity reset rule onto the active
    holder slot. Stable semantic memory is preserved; the current active holder
    identity must not continue across a future real collapse transition.
    """

    readiness_score = semantic_collapse_readiness_score(competition_field)
    return SemanticCollapseReadiness(
        collapse_readiness_score=readiness_score,
        collapse_candidate_ready=readiness_score >= threshold,
        collapse_mode=COLLAPSE_MODE,
        identity_reset_scope=IDENTITY_RESET_SCOPE,
        stable_semantic_memory_preserved=True,
        active_holder_identity_reset_required=True,
        regroup_required=True,
        real_collapse_not_started=True,
        collapse_event_not_created=True,
        semantic_memory_not_mutated=True,
    )


__all__ = [
    "COLLAPSE_MODE",
    "CURRENT_COLLAPSE_READOUT_VERSION",
    "DEFAULT_COLLAPSE_READINESS_THRESHOLD",
    "IDENTITY_RESET_SCOPE",
    "SemanticCollapseReadiness",
    "build_semantic_collapse_readiness",
    "semantic_collapse_readiness_score",
]
