"""SEMANTIC-DYNAMICS-1.10: cycle closure through transient overlay.

This module projects perturbed regroup candidates into a transient semantic overlay
and reconnects the readout chain:

transient overlay -> competition readout -> collapse readiness -> collapse
candidate -> gated collapse apply -> regroup candidates -> next competition.

It does not write back into semantic memory, does not select a real holder, does
not commit real competition, does not create output, and does not start runtime.
"""

from dataclasses import dataclass
from typing import Any, Dict, Tuple

from weilan.semantic_dynamics.carrier import SemanticCarrier, SemanticDynamicsOverlay
from weilan.semantic_dynamics.collapse_apply import apply_semantic_overlay_collapse
from weilan.semantic_dynamics.collapse_candidate import build_semantic_collapse_candidate
from weilan.semantic_dynamics.collapse_readout import build_semantic_collapse_readiness
from weilan.semantic_dynamics.next_competition import build_semantic_next_competition_readout
from weilan.semantic_dynamics.perturbation import SemanticPerturbedRegroupCandidateSet
from weilan.semantic_dynamics.readout import (
    build_semantic_competition_field,
    semantic_dominant_carrier_key,
)
from weilan.semantic_dynamics.regroup_candidate import build_semantic_regroup_candidates


CURRENT_CYCLE_CLOSURE_VERSION = "SEMANTIC-DYNAMICS-1.10"
TRANSIENT_OVERLAY_MODE = "perturbed_regroup_candidates_to_transient_overlay"
CYCLE_CLOSURE_MODE = "transient_overlay_cycle_closure_readout"
Q_CONSERVATION_TOLERANCE = 1e-9


@dataclass
class SemanticTransientOverlayProjection:
    """Projection receipt from perturbed regroup candidates to transient overlay."""

    projection_key: str
    source_perturbation_key: str
    source_candidate_count: int
    transient_carrier_count: int
    transient_total_q: float
    source_total_q: float
    transient_q_conserved: bool
    projected_carrier_keys: Tuple[str, ...]
    transient_q_distribution: Dict[str, float]
    transient_overlay_mode: str
    source_regroup_candidates_not_mutated: bool
    stable_semantic_memory_preserved: bool
    transient_overlay_not_written_to_memory: bool
    real_competition_not_started: bool
    real_holder_not_selected: bool
    output_not_created: bool
    runtime_not_started: bool


@dataclass
class SemanticCycleClosureReadout:
    """Receipt object for one transient-overlay closure pass."""

    closure_key: str
    source_perturbation_key: str
    transient_overlay_ready: bool
    transient_carrier_count: int
    transient_total_q: float
    transient_q_conserved: bool
    closure_competition_readout_ready: bool
    closure_dominant_carrier_key: str
    closure_dominance_score: float
    closure_pressure_score: float
    closure_entropy_score: float
    closure_collapse_readiness_ready: bool
    closure_collapse_readiness_score: float
    closure_collapse_candidate_schema_ready: bool
    closure_collapse_candidate_ready: bool
    closure_apply_ready: bool
    closure_apply_blocked_by_readiness: bool
    closure_real_overlay_collapsed: bool
    closure_apply_q_conserved: bool
    closure_regroup_candidate_ready: bool
    closure_regroup_candidate_count: int
    closure_regroup_q_conserved: bool
    closure_next_competition_readout_ready: bool
    closure_next_effective_delta_score: float
    closure_next_cycle_continue_required: bool
    closure_next_yield_allowed: bool
    closure_next_holder_candidate_ready: bool
    closure_q_conserved: bool
    cycle_closure_mode: str
    stable_semantic_memory_preserved: bool
    source_overlay_not_mutated: bool
    real_holder_not_selected: bool
    real_competition_not_committed: bool
    real_competition_not_started: bool
    new_holder_not_selected: bool
    next_holder_not_committed: bool
    semantic_memory_not_mutated: bool
    runtime_not_started: bool
    corpus_not_loaded: bool
    output_not_created: bool
    details: Dict[str, Any]


def _transient_carrier_key(candidate_key: str) -> str:
    return f"semantic_transient_carrier:{candidate_key}"


def _transient_q_distribution(carriers: Dict[str, SemanticCarrier]) -> Dict[str, float]:
    return {
        carrier_key: max(float(carriers[carrier_key].q), 0.0)
        for carrier_key in sorted(carriers.keys())
    }


def build_semantic_transient_overlay_from_regroup_candidates(
    perturbed_regroup_candidates: SemanticPerturbedRegroupCandidateSet,
) -> tuple:
    """Project perturbed regroup candidates into a transient overlay."""

    carriers: Dict[str, SemanticCarrier] = {}
    for candidate in perturbed_regroup_candidates.candidates:
        carrier_key = _transient_carrier_key(candidate.candidate_key)
        q_value = max(float(candidate.regroup_q_seed), 0.0)
        carriers[carrier_key] = SemanticCarrier(
            carrier_key=carrier_key,
            source_attractor_key=candidate.candidate_key,
            q=q_value,
            support_strength=q_value,
            binding_count=0,
            pressure=0.0,
            fatigue=0.0,
            dominance=0.0,
            source_semantic_keys=(candidate.source_carrier_key,),
            source_prestate_keys=(candidate.source_apply_result_key,),
        )

    overlay = SemanticDynamicsOverlay(
        carriers=carriers,
        collapse_event_refs=(),
        regroup_event_refs=(),
        real_semantic_memory_write_allowed=False,
    )
    distribution = _transient_q_distribution(carriers)
    transient_total_q = sum(distribution.values())
    source_total_q = float(perturbed_regroup_candidates.regroup_candidate_total_q)
    projection = SemanticTransientOverlayProjection(
        projection_key=(
            f"semantic_cycle_closure_transient_overlay:{perturbed_regroup_candidates.source_perturbation_key}"
        ),
        source_perturbation_key=perturbed_regroup_candidates.source_perturbation_key,
        source_candidate_count=perturbed_regroup_candidates.regroup_candidate_count,
        transient_carrier_count=len(carriers),
        transient_total_q=transient_total_q,
        source_total_q=source_total_q,
        transient_q_conserved=abs(transient_total_q - source_total_q) <= Q_CONSERVATION_TOLERANCE,
        projected_carrier_keys=tuple(sorted(carriers.keys())),
        transient_q_distribution=distribution,
        transient_overlay_mode=TRANSIENT_OVERLAY_MODE,
        source_regroup_candidates_not_mutated=True,
        stable_semantic_memory_preserved=perturbed_regroup_candidates.stable_semantic_memory_preserved,
        transient_overlay_not_written_to_memory=True,
        real_competition_not_started=True,
        real_holder_not_selected=True,
        output_not_created=True,
        runtime_not_started=True,
    )
    return overlay, projection


def build_semantic_cycle_closure_readout(
    perturbed_regroup_candidates: SemanticPerturbedRegroupCandidateSet,
) -> SemanticCycleClosureReadout:
    """Build one transient-overlay cycle closure readout."""

    transient_overlay, projection = build_semantic_transient_overlay_from_regroup_candidates(
        perturbed_regroup_candidates
    )
    competition_field = build_semantic_competition_field(transient_overlay.carriers)
    dominant_carrier_key = semantic_dominant_carrier_key(transient_overlay.carriers)
    collapse_readiness = build_semantic_collapse_readiness(competition_field)
    collapse_candidate = build_semantic_collapse_candidate(
        competition_field,
        collapse_readiness,
        source_dominant_carrier_key=dominant_carrier_key,
    )
    post_overlay, collapse_apply = apply_semantic_overlay_collapse(
        transient_overlay,
        competition_field,
        collapse_candidate,
    )
    regroup_candidates = build_semantic_regroup_candidates(post_overlay, collapse_apply)
    next_competition = build_semantic_next_competition_readout(regroup_candidates)

    closure_q_conserved = (
        projection.transient_q_conserved
        and collapse_apply.q_conserved_after_apply
        and regroup_candidates.regroup_q_conserved
        and next_competition.next_q_conserved
    )
    return SemanticCycleClosureReadout(
        closure_key=f"semantic_cycle_closure:{projection.source_perturbation_key}",
        source_perturbation_key=projection.source_perturbation_key,
        transient_overlay_ready=bool(transient_overlay.carriers),
        transient_carrier_count=projection.transient_carrier_count,
        transient_total_q=projection.transient_total_q,
        transient_q_conserved=projection.transient_q_conserved,
        closure_competition_readout_ready=competition_field.carrier_count == projection.transient_carrier_count,
        closure_dominant_carrier_key=dominant_carrier_key,
        closure_dominance_score=competition_field.dominance_score,
        closure_pressure_score=competition_field.pressure_score,
        closure_entropy_score=competition_field.entropy_score,
        closure_collapse_readiness_ready=collapse_readiness.collapse_mode == "discrete_jump_readout_only",
        closure_collapse_readiness_score=collapse_readiness.collapse_readiness_score,
        closure_collapse_candidate_schema_ready=collapse_candidate.collapse_mode == "discrete_jump_candidate_only",
        closure_collapse_candidate_ready=collapse_candidate.collapse_candidate_ready,
        closure_apply_ready=collapse_apply.apply_mode == "gated_real_overlay_collapse",
        closure_apply_blocked_by_readiness=collapse_apply.collapse_apply_blocked_by_readiness,
        closure_real_overlay_collapsed=collapse_apply.real_overlay_collapsed,
        closure_apply_q_conserved=collapse_apply.q_conserved_after_apply,
        closure_regroup_candidate_ready=regroup_candidates.regroup_candidate_count > 0,
        closure_regroup_candidate_count=regroup_candidates.regroup_candidate_count,
        closure_regroup_q_conserved=regroup_candidates.regroup_q_conserved,
        closure_next_competition_readout_ready=(
            next_competition.next_competition_mode == "readout_with_effective_delta_gate"
        ),
        closure_next_effective_delta_score=next_competition.next_effective_delta_score,
        closure_next_cycle_continue_required=next_competition.cycle_continue_required,
        closure_next_yield_allowed=next_competition.semantic_dynamics_yield_allowed,
        closure_next_holder_candidate_ready=next_competition.next_holder_candidate_ready,
        closure_q_conserved=closure_q_conserved,
        cycle_closure_mode=CYCLE_CLOSURE_MODE,
        stable_semantic_memory_preserved=projection.stable_semantic_memory_preserved,
        source_overlay_not_mutated=collapse_apply.source_overlay_not_mutated,
        real_holder_not_selected=next_competition.real_holder_not_selected,
        real_competition_not_committed=next_competition.real_competition_not_committed,
        real_competition_not_started=regroup_candidates.real_competition_not_started,
        new_holder_not_selected=regroup_candidates.new_holder_not_selected,
        next_holder_not_committed=next_competition.next_holder_not_committed,
        semantic_memory_not_mutated=next_competition.semantic_memory_not_mutated,
        runtime_not_started=True,
        corpus_not_loaded=True,
        output_not_created=True,
        details={
            "transient_q_distribution": projection.transient_q_distribution,
            "collapse_pre_q_distribution": collapse_apply.pre_q_distribution,
            "collapse_post_q_distribution": collapse_apply.post_q_distribution,
            "regroup_q_distribution": regroup_candidates.regroup_candidate_q_distribution,
            "next_q_distribution": next_competition.next_candidate_q_distribution,
        },
    )


__all__ = [
    "CURRENT_CYCLE_CLOSURE_VERSION",
    "CYCLE_CLOSURE_MODE",
    "Q_CONSERVATION_TOLERANCE",
    "SemanticCycleClosureReadout",
    "SemanticTransientOverlayProjection",
    "TRANSIENT_OVERLAY_MODE",
    "build_semantic_cycle_closure_readout",
    "build_semantic_transient_overlay_from_regroup_candidates",
]
