"""SEMANTIC-DYNAMICS-1.8 receipt.

This receipt verifies gated real overlay collapse, post-collapse regroup candidate
schema, next competition readout, and effective delta yield gate. It does not
select a new holder, commit competition, create CollapseEvent, load corpus, or
write back to semantic memory.
"""

from dataclasses import asdict, dataclass
from typing import Any, Dict, Tuple

from weilan.kernel.existence import ExistenceBudget
from weilan.memory.semantic import SemanticAttractorItem
from weilan.semantic_dynamics.collapse_apply import apply_semantic_overlay_collapse
from weilan.semantic_dynamics.collapse_candidate import build_semantic_collapse_candidate
from weilan.semantic_dynamics.collapse_readout import build_semantic_collapse_readiness
from weilan.semantic_dynamics.collapse_shadow import build_semantic_collapse_shadow_transition
from weilan.semantic_dynamics.next_competition import build_semantic_next_competition_readout
from weilan.semantic_dynamics.projection import (
    CURRENT_VERSION,
    build_semantic_dynamics_overlay,
    stable_semantic_key,
)
from weilan.semantic_dynamics.readout import (
    build_semantic_competition_field,
    semantic_dominance_distribution,
    semantic_dominant_carrier_key,
    semantic_pressure_score,
)
from weilan.semantic_dynamics.regroup_candidate import build_semantic_regroup_candidates


@dataclass
class SemanticDynamicsReceipt:
    """Receipt for SEMANTIC-DYNAMICS-1.8."""

    current_version: str
    semantic_attractor_to_carrier_ready: bool
    semantic_overlay_ready: bool
    semantic_carrier_count: int
    projected_carrier_keys: Tuple[str, ...]
    carrier_q_unnormalized: bool
    semantic_q_normalized: bool
    semantic_q_conserved: bool
    semantic_total_q: float
    semantic_competition_readout_ready: bool
    semantic_pressure_readout_ready: bool
    semantic_collapse_readiness_ready: bool
    semantic_collapse_candidate_schema_ready: bool
    semantic_collapse_shadow_ready: bool
    semantic_real_overlay_collapse_ready: bool
    semantic_regroup_candidate_schema_ready: bool
    semantic_next_competition_readout_ready: bool
    normal_collapse_blocked_by_readiness: bool
    triggered_collapse_applied: bool
    dominant_carrier_key: str
    dominance_score: float
    pressure_score: float
    entropy_score: float
    collapse_readiness_score: float
    collapse_candidate_ready: bool
    collapse_candidate_key: str
    shadow_transition_key: str
    released_q_estimate: float
    normal_pre_q_distribution: Dict[str, float]
    normal_post_q_distribution: Dict[str, float]
    normal_source_overlay_not_mutated: bool
    triggered_candidate_ready: bool
    triggered_pre_total_q: float
    triggered_post_total_q: float
    triggered_q_conserved_after_apply: bool
    triggered_pre_q_distribution: Dict[str, float]
    triggered_post_q_distribution: Dict[str, float]
    triggered_pre_dominance_score: float
    triggered_post_dominance_score: float
    triggered_dominance_reduced: bool
    triggered_pre_pressure_score: float
    triggered_post_pressure_score: float
    triggered_pressure_reduced: bool
    triggered_pre_entropy_score: float
    triggered_post_entropy_score: float
    triggered_entropy_increased: bool
    source_apply_result_key: str
    regroup_candidate_count: int
    regroup_candidate_total_q: float
    regroup_q_conserved: bool
    regroup_candidate_keys: Tuple[str, ...]
    regroup_candidate_q_distribution: Dict[str, float]
    candidate_identity_mode: str
    source_carrier_lineage_only: bool
    next_competition_required: bool
    real_competition_not_started: bool
    new_holder_not_selected: bool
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
    next_competition_mode: str
    collapse_mode: str
    shadow_transition_mode: str
    apply_mode: str
    identity_reset_scope: str
    stable_semantic_memory_preserved: bool
    active_holder_identity_reset_required: bool
    old_holder_active_identity_continues: bool
    regroup_required: bool
    regroup_candidate_generation_required: bool
    carrier_support_preserved: bool
    carrier_lineage_preserved: bool
    real_semantic_memory_write_allowed: bool
    semantic_memory_not_mutated: bool
    q_normalization_started: bool
    competition_readout_started: bool
    competition_not_started_as_mutation: bool
    collapse_readout_started: bool
    collapse_candidate_schema_started: bool
    collapse_shadow_transition_started: bool
    real_overlay_collapse_started: bool
    regroup_candidate_schema_started: bool
    next_competition_readout_started: bool
    effective_delta_gate_started: bool
    collapse_event_created: bool
    regroup_not_started: bool
    corpus_not_loaded: bool
    runtime_not_started: bool
    wir_bridge_not_required: bool
    projection_id: str
    projection_total_q: float
    sample_source_keys: Tuple[str, ...]
    carrier_q_distribution: Dict[str, float]
    dominance_distribution: Dict[str, float]


def _build_sample_semantic_attractors() -> Dict[Tuple[Any, ...], SemanticAttractorItem]:
    attractor_a = SemanticAttractorItem(
        semantic_attractor_key=("semantic", "attractor", "alpha"),
        source_semantic_keys=(("semantic", "binding", "alpha", 1),),
        attractor_signature=("alpha", "stable", "structure"),
        binding_count=3,
        source_prestate_keys=(("prestate", "alpha", 1), ("prestate", "alpha", 2)),
        total_binding_strength=2.4,
        attractor_strength=0.8,
        attractor_level="receipt_sample",
    )
    attractor_b = SemanticAttractorItem(
        semantic_attractor_key=("semantic", "attractor", "beta"),
        source_semantic_keys=(("semantic", "binding", "beta", 1),),
        attractor_signature=("beta", "stable", "structure"),
        binding_count=2,
        source_prestate_keys=(("prestate", "beta", 1),),
        total_binding_strength=1.2,
        attractor_strength=0.4,
        attractor_level="receipt_sample",
    )
    return {
        attractor_a.semantic_attractor_key: attractor_a,
        attractor_b.semantic_attractor_key: attractor_b,
    }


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


def _build_chain(attractors: Dict[Tuple[Any, ...], SemanticAttractorItem], ref: str) -> Dict[str, Any]:
    budget = ExistenceBudget(total_q=1.0)
    overlay, projection = build_semantic_dynamics_overlay(
        attractors,
        source_memory_ref=ref,
        normalize_q=True,
        budget=budget,
    )
    carriers = overlay.carriers
    projected_carrier_keys = tuple(sorted(carriers.keys()))
    carrier_q_distribution = {
        carrier_key: carriers[carrier_key].q
        for carrier_key in projected_carrier_keys
    }
    competition_field = build_semantic_competition_field(carriers)
    dominance_distribution = semantic_dominance_distribution(carriers)
    dominant_carrier_key = semantic_dominant_carrier_key(carriers)
    pressure_score = semantic_pressure_score(carriers)
    collapse_readiness = build_semantic_collapse_readiness(competition_field)
    collapse_candidate = build_semantic_collapse_candidate(
        competition_field,
        collapse_readiness,
        source_dominant_carrier_key=dominant_carrier_key,
    )
    collapse_shadow = build_semantic_collapse_shadow_transition(
        carriers,
        competition_field,
        collapse_candidate,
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
        "overlay": overlay,
        "projection": projection,
        "carriers": carriers,
        "projected_carrier_keys": projected_carrier_keys,
        "carrier_q_distribution": carrier_q_distribution,
        "competition_field": competition_field,
        "dominance_distribution": dominance_distribution,
        "dominant_carrier_key": dominant_carrier_key,
        "pressure_score": pressure_score,
        "collapse_readiness": collapse_readiness,
        "collapse_candidate": collapse_candidate,
        "collapse_shadow": collapse_shadow,
        "collapsed_overlay": collapsed_overlay,
        "collapse_apply": collapse_apply,
        "regroup_candidates": regroup_candidates,
        "next_competition": next_competition,
    }


def generate_semantic_dynamics_receipt() -> Dict[str, Any]:
    """Generate SEMANTIC-DYNAMICS-1.8 receipt data."""

    sample_attractors = _build_sample_semantic_attractors()
    normal = _build_chain(sample_attractors, "SEMANTIC-DYNAMICS-1.8.normal.receipt")
    triggered = _build_chain(_build_triggered_semantic_attractors(), "SEMANTIC-DYNAMICS-1.8.triggered.receipt")

    carriers = normal["carriers"]
    projection = normal["projection"]
    budget = normal["budget"]
    competition_field = normal["competition_field"]
    collapse_candidate = normal["collapse_candidate"]
    collapse_shadow = normal["collapse_shadow"]
    collapse_apply = normal["collapse_apply"]
    triggered_apply = triggered["collapse_apply"]
    regroup_candidates = triggered["regroup_candidates"]
    next_competition = triggered["next_competition"]
    semantic_total_q = sum(normal["carrier_q_distribution"].values())

    carrier_support_preserved = all(
        carriers[f"semantic_carrier:{stable_semantic_key(key)}"].support_strength
        == attractor.attractor_strength
        for key, attractor in sample_attractors.items()
    )
    carrier_lineage_preserved = all(
        carriers[f"semantic_carrier:{stable_semantic_key(key)}"].source_semantic_keys
        for key in sample_attractors.keys()
    )

    receipt = SemanticDynamicsReceipt(
        current_version=CURRENT_VERSION,
        semantic_attractor_to_carrier_ready=len(carriers) == len(sample_attractors),
        semantic_overlay_ready=normal["overlay"] is not None and isinstance(normal["overlay"].carriers, dict),
        semantic_carrier_count=len(carriers),
        projected_carrier_keys=normal["projected_carrier_keys"],
        carrier_q_unnormalized=all(carrier.q == 0.0 for carrier in carriers.values()),
        semantic_q_normalized=all(carrier.q > 0.0 for carrier in carriers.values()),
        semantic_q_conserved=budget.check_conserved(normal["carrier_q_distribution"]),
        semantic_total_q=semantic_total_q,
        semantic_competition_readout_ready=competition_field.carrier_count == len(carriers),
        semantic_pressure_readout_ready=normal["pressure_score"] == competition_field.pressure_score,
        semantic_collapse_readiness_ready=normal["collapse_readiness"].collapse_mode == "discrete_jump_readout_only",
        semantic_collapse_candidate_schema_ready=collapse_candidate.collapse_mode == "discrete_jump_candidate_only",
        semantic_collapse_shadow_ready=collapse_shadow.shadow_transition_mode == "discrete_jump_shadow_only",
        semantic_real_overlay_collapse_ready=triggered_apply.real_overlay_collapsed,
        semantic_regroup_candidate_schema_ready=regroup_candidates.regroup_candidate_count > 0,
        semantic_next_competition_readout_ready=next_competition.next_competition_mode == "readout_with_effective_delta_gate",
        normal_collapse_blocked_by_readiness=collapse_apply.collapse_apply_blocked_by_readiness,
        triggered_collapse_applied=triggered_apply.real_overlay_collapsed,
        dominant_carrier_key=normal["dominant_carrier_key"],
        dominance_score=competition_field.dominance_score,
        pressure_score=competition_field.pressure_score,
        entropy_score=competition_field.entropy_score,
        collapse_readiness_score=normal["collapse_readiness"].collapse_readiness_score,
        collapse_candidate_ready=collapse_candidate.collapse_candidate_ready,
        collapse_candidate_key=collapse_candidate.candidate_key,
        shadow_transition_key=collapse_shadow.shadow_transition_key,
        released_q_estimate=collapse_candidate.released_q_estimate,
        normal_pre_q_distribution=collapse_apply.pre_q_distribution,
        normal_post_q_distribution=collapse_apply.post_q_distribution,
        normal_source_overlay_not_mutated=collapse_apply.source_overlay_not_mutated,
        triggered_candidate_ready=triggered["collapse_candidate"].collapse_candidate_ready,
        triggered_pre_total_q=triggered_apply.pre_total_q,
        triggered_post_total_q=triggered_apply.post_total_q,
        triggered_q_conserved_after_apply=triggered_apply.q_conserved_after_apply,
        triggered_pre_q_distribution=triggered_apply.pre_q_distribution,
        triggered_post_q_distribution=triggered_apply.post_q_distribution,
        triggered_pre_dominance_score=triggered_apply.pre_dominance_score,
        triggered_post_dominance_score=triggered_apply.post_dominance_score,
        triggered_dominance_reduced=triggered_apply.dominance_reduced,
        triggered_pre_pressure_score=triggered_apply.pre_pressure_score,
        triggered_post_pressure_score=triggered_apply.post_pressure_score,
        triggered_pressure_reduced=triggered_apply.pressure_reduced,
        triggered_pre_entropy_score=triggered_apply.pre_entropy_score,
        triggered_post_entropy_score=triggered_apply.post_entropy_score,
        triggered_entropy_increased=triggered_apply.entropy_increased,
        source_apply_result_key=regroup_candidates.source_apply_result_key,
        regroup_candidate_count=regroup_candidates.regroup_candidate_count,
        regroup_candidate_total_q=regroup_candidates.regroup_candidate_total_q,
        regroup_q_conserved=regroup_candidates.regroup_q_conserved,
        regroup_candidate_keys=regroup_candidates.regroup_candidate_keys,
        regroup_candidate_q_distribution=regroup_candidates.regroup_candidate_q_distribution,
        candidate_identity_mode=regroup_candidates.candidate_identity_mode,
        source_carrier_lineage_only=regroup_candidates.source_carrier_lineage_only,
        next_competition_required=regroup_candidates.next_competition_required,
        real_competition_not_started=regroup_candidates.real_competition_not_started,
        new_holder_not_selected=regroup_candidates.new_holder_not_selected,
        next_candidate_count=next_competition.next_candidate_count,
        next_competition_total_q=next_competition.next_competition_total_q,
        next_q_conserved=next_competition.next_q_conserved,
        next_candidate_q_distribution=next_competition.next_candidate_q_distribution,
        next_dominant_candidate_key=next_competition.next_dominant_candidate_key,
        next_dominance_score=next_competition.next_dominance_score,
        next_pressure_score=next_competition.next_pressure_score,
        next_entropy_score=next_competition.next_entropy_score,
        next_effective_delta_score=next_competition.next_effective_delta_score,
        effective_delta_threshold=next_competition.effective_delta_threshold,
        next_holder_candidate_ready=next_competition.next_holder_candidate_ready,
        effective_delta_below_output_relevance=next_competition.effective_delta_below_output_relevance,
        cycle_continue_required=next_competition.cycle_continue_required,
        semantic_dynamics_yield_allowed=next_competition.semantic_dynamics_yield_allowed,
        next_holder_not_committed=next_competition.next_holder_not_committed,
        real_holder_not_selected=next_competition.real_holder_not_selected,
        real_competition_not_committed=next_competition.real_competition_not_committed,
        next_competition_mode=next_competition.next_competition_mode,
        collapse_mode=collapse_candidate.collapse_mode,
        shadow_transition_mode=collapse_shadow.shadow_transition_mode,
        apply_mode=triggered_apply.apply_mode,
        identity_reset_scope=regroup_candidates.identity_reset_scope,
        stable_semantic_memory_preserved=regroup_candidates.stable_semantic_memory_preserved,
        active_holder_identity_reset_required=collapse_candidate.active_holder_identity_reset_required,
        old_holder_active_identity_continues=regroup_candidates.old_holder_active_identity_continues,
        regroup_required=collapse_candidate.regroup_required,
        regroup_candidate_generation_required=collapse_candidate.regroup_candidate_generation_required,
        carrier_support_preserved=carrier_support_preserved,
        carrier_lineage_preserved=carrier_lineage_preserved,
        real_semantic_memory_write_allowed=normal["overlay"].real_semantic_memory_write_allowed,
        semantic_memory_not_mutated=next_competition.semantic_memory_not_mutated,
        q_normalization_started=True,
        competition_readout_started=True,
        competition_not_started_as_mutation=True,
        collapse_readout_started=True,
        collapse_candidate_schema_started=True,
        collapse_shadow_transition_started=True,
        real_overlay_collapse_started=True,
        regroup_candidate_schema_started=True,
        next_competition_readout_started=True,
        effective_delta_gate_started=True,
        collapse_event_created=triggered_apply.collapse_event_created,
        regroup_not_started=triggered_apply.regroup_not_started,
        corpus_not_loaded=True,
        runtime_not_started=True,
        wir_bridge_not_required=True,
        projection_id=projection.projection_id,
        projection_total_q=projection.total_q,
        sample_source_keys=tuple(stable_semantic_key(key) for key in sample_attractors.keys()),
        carrier_q_distribution=normal["carrier_q_distribution"],
        dominance_distribution=normal["dominance_distribution"],
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_semantic_dynamics_receipt()
    print("=== SEMANTIC DYNAMICS RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
