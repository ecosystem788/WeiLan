"""SEMANTIC-DYNAMICS-1.6: gated real overlay collapse apply.

This module applies a semantic collapse only inside a new SemanticDynamicsOverlay
and only when collapse_candidate_ready is true. It does not mutate the source
overlay, does not create CollapseEvent, does not regroup, and does not write
back into semantic memory.
"""

from dataclasses import dataclass, replace
from typing import Dict

from weilan.kernel.dynamics import CompetitionField
from weilan.semantic_dynamics.carrier import SemanticCarrier, SemanticDynamicsOverlay
from weilan.semantic_dynamics.collapse_candidate import SemanticCollapseCandidate
from weilan.semantic_dynamics.collapse_shadow import build_semantic_collapse_shadow_transition
from weilan.semantic_dynamics.readout import build_semantic_competition_field


CURRENT_COLLAPSE_APPLY_VERSION = "SEMANTIC-DYNAMICS-1.6"
COLLAPSE_APPLY_MODE = "gated_real_overlay_collapse"


@dataclass
class SemanticCollapseApplyResult:
    """Result of a gated semantic overlay collapse apply attempt."""

    apply_result_key: str
    source_candidate_key: str
    collapse_candidate_ready: bool
    collapse_apply_blocked_by_readiness: bool
    real_overlay_collapsed: bool
    pre_total_q: float
    post_total_q: float
    q_conserved_after_apply: bool
    pre_q_distribution: Dict[str, float]
    post_q_distribution: Dict[str, float]
    pre_dominance_score: float
    post_dominance_score: float
    dominance_reduced: bool
    pre_pressure_score: float
    post_pressure_score: float
    pressure_reduced: bool
    pre_entropy_score: float
    post_entropy_score: float
    entropy_increased: bool
    identity_reset_scope: str
    stable_semantic_memory_preserved: bool
    old_holder_active_identity_continues: bool
    source_overlay_not_mutated: bool
    collapse_event_created: bool
    regroup_not_started: bool
    semantic_memory_not_mutated: bool
    apply_mode: str


def _stable_q_distribution(carriers: Dict[str, SemanticCarrier]) -> Dict[str, float]:
    return {
        carrier_key: max(float(carriers[carrier_key].q), 0.0)
        for carrier_key in sorted(carriers.keys())
    }


def _replace_overlay_q(
    overlay: SemanticDynamicsOverlay,
    post_q_distribution: Dict[str, float],
) -> SemanticDynamicsOverlay:
    post_carriers = {
        carrier_key: replace(
            carrier,
            q=post_q_distribution.get(carrier_key, carrier.q),
        )
        for carrier_key, carrier in overlay.carriers.items()
    }
    return SemanticDynamicsOverlay(
        carriers=post_carriers,
        collapse_event_refs=overlay.collapse_event_refs,
        regroup_event_refs=overlay.regroup_event_refs,
        real_semantic_memory_write_allowed=overlay.real_semantic_memory_write_allowed,
    )


def apply_semantic_overlay_collapse(
    overlay: SemanticDynamicsOverlay,
    competition_field: CompetitionField,
    collapse_candidate: SemanticCollapseCandidate,
) -> tuple:
    """Apply a gated overlay collapse and return new overlay plus result.

    If the candidate is not ready, the returned overlay is the source overlay and
    collapse_apply_blocked_by_readiness is true. If ready, a new overlay receives
    the shadow post-q distribution.
    """

    pre_distribution = _stable_q_distribution(overlay.carriers)
    pre_total_q = sum(pre_distribution.values())
    shadow = build_semantic_collapse_shadow_transition(
        overlay.carriers,
        competition_field,
        collapse_candidate,
    )

    if not collapse_candidate.collapse_candidate_ready:
        post_overlay = overlay
        post_distribution = dict(pre_distribution)
        post_field = competition_field
        blocked_by_readiness = True
        real_overlay_collapsed = False
    else:
        post_overlay = _replace_overlay_q(overlay, shadow.post_q_distribution)
        post_distribution = _stable_q_distribution(post_overlay.carriers)
        post_field = build_semantic_competition_field(post_overlay.carriers)
        blocked_by_readiness = False
        real_overlay_collapsed = True

    post_total_q = sum(post_distribution.values())
    source_overlay_not_mutated = pre_distribution == _stable_q_distribution(overlay.carriers)
    result = SemanticCollapseApplyResult(
        apply_result_key=f"semantic_collapse_apply:{collapse_candidate.candidate_key}",
        source_candidate_key=collapse_candidate.candidate_key,
        collapse_candidate_ready=collapse_candidate.collapse_candidate_ready,
        collapse_apply_blocked_by_readiness=blocked_by_readiness,
        real_overlay_collapsed=real_overlay_collapsed,
        pre_total_q=pre_total_q,
        post_total_q=post_total_q,
        q_conserved_after_apply=abs(post_total_q - pre_total_q) <= 1e-9,
        pre_q_distribution=pre_distribution,
        post_q_distribution=post_distribution,
        pre_dominance_score=float(competition_field.dominance_score),
        post_dominance_score=float(post_field.dominance_score),
        dominance_reduced=float(post_field.dominance_score) < float(competition_field.dominance_score),
        pre_pressure_score=float(competition_field.pressure_score),
        post_pressure_score=float(post_field.pressure_score),
        pressure_reduced=float(post_field.pressure_score) < float(competition_field.pressure_score),
        pre_entropy_score=float(competition_field.entropy_score),
        post_entropy_score=float(post_field.entropy_score),
        entropy_increased=float(post_field.entropy_score) > float(competition_field.entropy_score),
        identity_reset_scope=collapse_candidate.identity_reset_scope,
        stable_semantic_memory_preserved=collapse_candidate.stable_semantic_memory_preserved,
        old_holder_active_identity_continues=collapse_candidate.old_holder_active_identity_continues,
        source_overlay_not_mutated=source_overlay_not_mutated,
        collapse_event_created=False,
        regroup_not_started=True,
        semantic_memory_not_mutated=True,
        apply_mode=COLLAPSE_APPLY_MODE,
    )
    return post_overlay, result


__all__ = [
    "COLLAPSE_APPLY_MODE",
    "CURRENT_COLLAPSE_APPLY_VERSION",
    "SemanticCollapseApplyResult",
    "apply_semantic_overlay_collapse",
]
