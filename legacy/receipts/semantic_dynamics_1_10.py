"""SEMANTIC-DYNAMICS-1.10 receipt.

This receipt verifies one transient-overlay cycle closure after 1.9 perturbation.
It does not start runtime, does not write back to semantic memory, does not select
a real holder, does not commit real competition, and does not create output.
"""

from dataclasses import asdict, dataclass
from typing import Any, Dict, Tuple

from weilan.kernel.existence import ExistenceBudget
from weilan.memory.semantic import SemanticAttractorItem
from weilan.semantic_dynamics.collapse_apply import apply_semantic_overlay_collapse
from weilan.semantic_dynamics.collapse_candidate import build_semantic_collapse_candidate
from weilan.semantic_dynamics.collapse_readout import build_semantic_collapse_readiness
from weilan.semantic_dynamics.cycle_closure import (
    CURRENT_CYCLE_CLOSURE_VERSION,
    build_semantic_cycle_closure_readout,
)
from weilan.semantic_dynamics.next_competition import build_semantic_next_competition_readout
from weilan.semantic_dynamics.perturbation import (
    apply_semantic_regroup_perturbation,
    build_semantic_regroup_perturbation,
)
from weilan.semantic_dynamics.projection import build_semantic_dynamics_overlay
from weilan.semantic_dynamics.readout import (
    build_semantic_competition_field,
    semantic_dominant_carrier_key,
)
from weilan.semantic_dynamics.regroup_candidate import build_semantic_regroup_candidates


CURRENT_VERSION = "SEMANTIC-DYNAMICS-1.10"


@dataclass
class SemanticDynamics110Receipt:
    """Receipt for one transient-overlay cycle closure pass."""

    current_version: str
    source_version: str
    cycle_closure_version: str
    source_1_9_cycle_continue_required: bool
    source_1_9_yield_allowed: bool
    source_1_9_next_holder_candidate_ready: bool
    source_1_9_effective_delta_score: float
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
    closure_blocked_and_yielded: bool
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
    cycle_closure_mode: str
    transient_q_distribution: Dict[str, float]
    regroup_q_distribution: Dict[str, float]
    next_q_distribution: Dict[str, float]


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


def _build_1_9_perturbed_regroup_candidates() -> Dict[str, Any]:
    budget = ExistenceBudget(total_q=1.0)
    overlay, projection = build_semantic_dynamics_overlay(
        _build_triggered_semantic_attractors(),
        source_memory_ref="SEMANTIC-DYNAMICS-1.10.source_1_9_chain",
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
    regroup_candidates = build_semantic_regroup_candidates(collapsed_overlay, collapse_apply)
    source_next = build_semantic_next_competition_readout(regroup_candidates)
    perturbation = build_semantic_regroup_perturbation(regroup_candidates)
    perturbed_regroup_candidates = apply_semantic_regroup_perturbation(
        regroup_candidates,
        perturbation,
    )
    post_next = build_semantic_next_competition_readout(perturbed_regroup_candidates)
    return {
        "budget": budget,
        "projection": projection,
        "source_next": source_next,
        "perturbation": perturbation,
        "perturbed_regroup_candidates": perturbed_regroup_candidates,
        "post_next": post_next,
    }


def generate_semantic_dynamics_1_10_receipt() -> Dict[str, Any]:
    """Generate SEMANTIC-DYNAMICS-1.10 receipt data."""

    source_chain = _build_1_9_perturbed_regroup_candidates()
    source_1_9_next = source_chain["post_next"]
    perturbed_regroup_candidates = source_chain["perturbed_regroup_candidates"]
    closure = build_semantic_cycle_closure_readout(perturbed_regroup_candidates)
    details = closure.details
    closure_blocked_and_yielded = bool(
        closure.closure_apply_blocked_by_readiness
        and not closure.closure_real_overlay_collapsed
        and not closure.closure_regroup_candidate_ready
        and closure.closure_regroup_candidate_count == 0
        and closure.closure_next_yield_allowed
        and not closure.closure_next_cycle_continue_required
    )

    receipt = SemanticDynamics110Receipt(
        current_version=CURRENT_VERSION,
        source_version="SEMANTIC-DYNAMICS-1.9",
        cycle_closure_version=CURRENT_CYCLE_CLOSURE_VERSION,
        source_1_9_cycle_continue_required=source_1_9_next.cycle_continue_required,
        source_1_9_yield_allowed=source_1_9_next.semantic_dynamics_yield_allowed,
        source_1_9_next_holder_candidate_ready=source_1_9_next.next_holder_candidate_ready,
        source_1_9_effective_delta_score=source_1_9_next.next_effective_delta_score,
        transient_overlay_ready=closure.transient_overlay_ready,
        transient_carrier_count=closure.transient_carrier_count,
        transient_total_q=closure.transient_total_q,
        transient_q_conserved=closure.transient_q_conserved,
        closure_competition_readout_ready=closure.closure_competition_readout_ready,
        closure_dominant_carrier_key=closure.closure_dominant_carrier_key,
        closure_dominance_score=closure.closure_dominance_score,
        closure_pressure_score=closure.closure_pressure_score,
        closure_entropy_score=closure.closure_entropy_score,
        closure_collapse_readiness_ready=closure.closure_collapse_readiness_ready,
        closure_collapse_readiness_score=closure.closure_collapse_readiness_score,
        closure_collapse_candidate_schema_ready=closure.closure_collapse_candidate_schema_ready,
        closure_collapse_candidate_ready=closure.closure_collapse_candidate_ready,
        closure_apply_ready=closure.closure_apply_ready,
        closure_apply_blocked_by_readiness=closure.closure_apply_blocked_by_readiness,
        closure_real_overlay_collapsed=closure.closure_real_overlay_collapsed,
        closure_apply_q_conserved=closure.closure_apply_q_conserved,
        closure_regroup_candidate_ready=closure.closure_regroup_candidate_ready,
        closure_regroup_candidate_count=closure.closure_regroup_candidate_count,
        closure_regroup_q_conserved=closure.closure_regroup_q_conserved,
        closure_next_competition_readout_ready=closure.closure_next_competition_readout_ready,
        closure_next_effective_delta_score=closure.closure_next_effective_delta_score,
        closure_next_cycle_continue_required=closure.closure_next_cycle_continue_required,
        closure_next_yield_allowed=closure.closure_next_yield_allowed,
        closure_next_holder_candidate_ready=closure.closure_next_holder_candidate_ready,
        closure_q_conserved=closure.closure_q_conserved,
        closure_blocked_and_yielded=closure_blocked_and_yielded,
        stable_semantic_memory_preserved=closure.stable_semantic_memory_preserved,
        source_overlay_not_mutated=closure.source_overlay_not_mutated,
        real_holder_not_selected=closure.real_holder_not_selected,
        real_competition_not_committed=closure.real_competition_not_committed,
        real_competition_not_started=closure.real_competition_not_started,
        new_holder_not_selected=closure.new_holder_not_selected,
        next_holder_not_committed=closure.next_holder_not_committed,
        semantic_memory_not_mutated=closure.semantic_memory_not_mutated,
        runtime_not_started=closure.runtime_not_started,
        corpus_not_loaded=closure.corpus_not_loaded,
        output_not_created=closure.output_not_created,
        cycle_closure_mode=closure.cycle_closure_mode,
        transient_q_distribution=details["transient_q_distribution"],
        regroup_q_distribution=details["regroup_q_distribution"],
        next_q_distribution=details["next_q_distribution"],
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_semantic_dynamics_1_10_receipt()
    print("=== SEMANTIC DYNAMICS 1.10 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
