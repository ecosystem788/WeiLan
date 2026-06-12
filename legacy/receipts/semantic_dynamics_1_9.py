"""SEMANTIC-DYNAMICS-1.9 receipt.

This receipt verifies that a yielded semantic regroup state can be reopened by a
controlled difference injection. It does not select a holder, does not commit
competition, does not create output, does not load runtime, and does not write
back to semantic memory.
"""

from dataclasses import asdict, dataclass
from typing import Any, Dict, Tuple

from weilan.kernel.existence import ExistenceBudget
from weilan.memory.semantic import SemanticAttractorItem
from weilan.semantic_dynamics.collapse_apply import apply_semantic_overlay_collapse
from weilan.semantic_dynamics.collapse_candidate import build_semantic_collapse_candidate
from weilan.semantic_dynamics.collapse_readout import build_semantic_collapse_readiness
from weilan.semantic_dynamics.next_competition import build_semantic_next_competition_readout
from weilan.semantic_dynamics.perturbation import (
    CURRENT_PERTURBATION_VERSION,
    apply_semantic_regroup_perturbation,
    build_semantic_regroup_perturbation,
)
from weilan.semantic_dynamics.projection import build_semantic_dynamics_overlay
from weilan.semantic_dynamics.readout import (
    build_semantic_competition_field,
    semantic_dominant_carrier_key,
)
from weilan.semantic_dynamics.regroup_candidate import build_semantic_regroup_candidates


CURRENT_VERSION = "SEMANTIC-DYNAMICS-1.9"


@dataclass
class SemanticDynamics19Receipt:
    """Receipt for regroup perturbation and difference injection."""

    current_version: str
    source_version: str
    perturbation_version: str
    source_1_8_yield_allowed: bool
    source_1_8_cycle_continue_required: bool
    source_1_8_next_holder_candidate_ready: bool
    source_1_8_effective_delta_score: float
    perturbation_ready: bool
    perturbation_applied: bool
    perturbation_key: str
    perturbation_mode: str
    target_candidate_key: str
    perturbation_strength: float
    applied_perturbation_strength: float
    pre_perturbation_total_q: float
    post_perturbation_total_q: float
    perturbation_q_conserved: bool
    difference_injected: bool
    source_regroup_candidates_not_mutated: bool
    pre_q_distribution: Dict[str, float]
    post_q_distribution: Dict[str, float]
    perturbed_regroup_candidate_count: int
    perturbed_regroup_total_q: float
    perturbed_regroup_q_conserved: bool
    pre_effective_delta_below_output_relevance: bool
    post_effective_delta_below_output_relevance: bool
    post_effective_delta_score: float
    post_cycle_continue_required: bool
    post_semantic_dynamics_yield_allowed: bool
    post_next_holder_candidate_ready: bool
    real_holder_not_selected: bool
    real_competition_not_committed: bool
    real_competition_not_started: bool
    new_holder_not_selected: bool
    next_holder_not_committed: bool
    semantic_memory_not_mutated: bool
    runtime_not_started: bool
    corpus_not_loaded: bool
    output_not_created: bool
    stable_semantic_memory_preserved: bool
    old_holder_active_identity_continues: bool
    q_conserved_through_chain: bool


def _build_triggered_semantic_attractors() -> Dict[Tuple[Any, ...], SemanticAttractorItem]:
    attractor_a = SemanticAttractorItem(
        semantic_attractor_key=("semantic", "attractor", "alpha"),
        source_semantic_keys=(("semantic", "binding", "alpha", 1),),
        attractor_signature=("alpha", "stable", "structure"),
        binding_count=9,
        source_prestate_keys=(("prestate", "alpha", 1), ("prestate", "alpha", 2)),
        total_binding_strength=9.0,
        attractor_strength=0.95,
        attractor_level="receipt_triggered_sample",
    )
    attractor_b = SemanticAttractorItem(
        semantic_attractor_key=("semantic", "attractor", "beta"),
        source_semantic_keys=(("semantic", "binding", "beta", 1),),
        attractor_signature=("beta", "stable", "structure"),
        binding_count=1,
        source_prestate_keys=(("prestate", "beta", 1),),
        total_binding_strength=0.5,
        attractor_strength=0.05,
        attractor_level="receipt_triggered_sample",
    )
    return {
        attractor_a.semantic_attractor_key: attractor_a,
        attractor_b.semantic_attractor_key: attractor_b,
    }


def _build_1_8_yield_chain() -> Dict[str, Any]:
    budget = ExistenceBudget(total_q=1.0)
    overlay, projection = build_semantic_dynamics_overlay(
        _build_triggered_semantic_attractors(),
        source_memory_ref="SEMANTIC-DYNAMICS-1.9.source_1_8_yield_chain",
        normalize_q=True,
        budget=budget,
    )
    competition_field = build_semantic_competition_field(overlay.carriers)
    dominant_carrier_key = semantic_dominant_carrier_key(overlay.carriers)
    collapse_readiness = build_semantic_collapse_readiness(competition_field)
    collapse_candidate = build_semantic_collapse_candidate(
        competition_field,
        collapse_readiness,
        source_dominant_carrier_key=dominant_carrier_key,
    )
    collapsed_overlay, collapse_apply = apply_semantic_overlay_collapse(
        overlay,
        competition_field,
        collapse_candidate,
    )
    regroup_candidates = build_semantic_regroup_candidates(
        collapsed_overlay,
        collapse_apply,
    )
    next_competition = build_semantic_next_competition_readout(regroup_candidates)
    return {
        "budget": budget,
        "projection": projection,
        "overlay": overlay,
        "collapse_apply": collapse_apply,
        "regroup_candidates": regroup_candidates,
        "next_competition": next_competition,
    }


def generate_semantic_dynamics_1_9_receipt() -> Dict[str, Any]:
    """Generate SEMANTIC-DYNAMICS-1.9 receipt data."""

    source_chain = _build_1_8_yield_chain()
    source_next = source_chain["next_competition"]
    source_regroup_candidates = source_chain["regroup_candidates"]

    perturbation = build_semantic_regroup_perturbation(source_regroup_candidates)
    perturbed_regroup_candidates = apply_semantic_regroup_perturbation(
        source_regroup_candidates,
        perturbation,
    )
    post_next = build_semantic_next_competition_readout(perturbed_regroup_candidates)

    source_q_after = dict(source_regroup_candidates.regroup_candidate_q_distribution)
    source_regroup_candidates_not_mutated = source_q_after == perturbation.pre_q_distribution

    receipt = SemanticDynamics19Receipt(
        current_version=CURRENT_VERSION,
        source_version="SEMANTIC-DYNAMICS-1.8",
        perturbation_version=CURRENT_PERTURBATION_VERSION,
        source_1_8_yield_allowed=source_next.semantic_dynamics_yield_allowed,
        source_1_8_cycle_continue_required=source_next.cycle_continue_required,
        source_1_8_next_holder_candidate_ready=source_next.next_holder_candidate_ready,
        source_1_8_effective_delta_score=source_next.next_effective_delta_score,
        perturbation_ready=True,
        perturbation_applied=perturbation.difference_injected,
        perturbation_key=perturbation.perturbation_key,
        perturbation_mode=perturbation.perturbation_mode,
        target_candidate_key=perturbation.target_candidate_key,
        perturbation_strength=perturbation.perturbation_strength,
        applied_perturbation_strength=perturbation.applied_perturbation_strength,
        pre_perturbation_total_q=perturbation.pre_total_q,
        post_perturbation_total_q=perturbation.post_total_q,
        perturbation_q_conserved=perturbation.q_conserved,
        difference_injected=perturbation.difference_injected,
        source_regroup_candidates_not_mutated=source_regroup_candidates_not_mutated,
        pre_q_distribution=perturbation.pre_q_distribution,
        post_q_distribution=perturbation.post_q_distribution,
        perturbed_regroup_candidate_count=perturbed_regroup_candidates.regroup_candidate_count,
        perturbed_regroup_total_q=perturbed_regroup_candidates.regroup_candidate_total_q,
        perturbed_regroup_q_conserved=perturbed_regroup_candidates.regroup_q_conserved,
        pre_effective_delta_below_output_relevance=source_next.effective_delta_below_output_relevance,
        post_effective_delta_below_output_relevance=post_next.effective_delta_below_output_relevance,
        post_effective_delta_score=post_next.next_effective_delta_score,
        post_cycle_continue_required=post_next.cycle_continue_required,
        post_semantic_dynamics_yield_allowed=post_next.semantic_dynamics_yield_allowed,
        post_next_holder_candidate_ready=post_next.next_holder_candidate_ready,
        real_holder_not_selected=post_next.real_holder_not_selected,
        real_competition_not_committed=post_next.real_competition_not_committed,
        real_competition_not_started=perturbed_regroup_candidates.real_competition_not_started,
        new_holder_not_selected=perturbed_regroup_candidates.new_holder_not_selected,
        next_holder_not_committed=post_next.next_holder_not_committed,
        semantic_memory_not_mutated=post_next.semantic_memory_not_mutated,
        runtime_not_started=True,
        corpus_not_loaded=True,
        output_not_created=True,
        stable_semantic_memory_preserved=perturbed_regroup_candidates.stable_semantic_memory_preserved,
        old_holder_active_identity_continues=perturbed_regroup_candidates.old_holder_active_identity_continues,
        q_conserved_through_chain=(
            source_chain["budget"].check_conserved(source_next.next_candidate_q_distribution)
            and perturbation.q_conserved
            and perturbed_regroup_candidates.regroup_q_conserved
            and post_next.next_q_conserved
        ),
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_semantic_dynamics_1_9_receipt()
    print("=== SEMANTIC DYNAMICS 1.9 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
