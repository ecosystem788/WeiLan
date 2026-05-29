"""SEMANTIC-DYNAMICS-1.5 receipt.

This receipt verifies conserved semantic q, competition readout, collapse
readiness, collapse candidate schema, and read-only collapse shadow transition.
It does not mutate the real overlay, release q, create CollapseEvent, regroup,
load corpus, or write back to semantic memory.
"""

from dataclasses import asdict, dataclass
from typing import Any, Dict, Tuple

from weilan.kernel.existence import ExistenceBudget
from weilan.memory.semantic import SemanticAttractorItem
from weilan.semantic_dynamics.collapse_candidate import (
    build_semantic_collapse_candidate,
)
from weilan.semantic_dynamics.collapse_readout import (
    build_semantic_collapse_readiness,
)
from weilan.semantic_dynamics.collapse_shadow import (
    build_semantic_collapse_shadow_transition,
)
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


@dataclass
class SemanticDynamicsReceipt:
    """Receipt for SEMANTIC-DYNAMICS-1.5."""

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
    dominant_carrier_key: str
    dominance_score: float
    pressure_score: float
    entropy_score: float
    collapse_readiness_score: float
    collapse_candidate_ready: bool
    collapse_candidate_key: str
    shadow_transition_key: str
    source_dominant_carrier_key: str
    source_carrier_count: int
    released_q_estimate: float
    q_release_mode: str
    collapse_mode: str
    shadow_transition_mode: str
    identity_reset_scope: str
    stable_semantic_memory_preserved: bool
    active_holder_identity_reset_required: bool
    old_holder_active_identity_continues: bool
    regroup_required: bool
    regroup_candidate_generation_required: bool
    pre_total_q: float
    post_total_q: float
    q_conserved_after_shadow: bool
    pre_dominance_score: float
    post_dominance_score: float
    dominance_reduced: bool
    pre_pressure_score: float
    post_pressure_score: float
    pressure_reduced: bool
    pre_entropy_score: float
    post_entropy_score: float
    entropy_increased: bool
    post_q_distribution: Dict[str, float]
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
    real_overlay_not_mutated: bool
    real_collapse_not_started: bool
    collapse_event_not_created: bool
    q_release_not_started: bool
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
    """Build deterministic sample semantic attractors for receipt verification."""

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


def generate_semantic_dynamics_receipt() -> Dict[str, Any]:
    """Generate SEMANTIC-DYNAMICS-1.5 receipt data."""

    sample_attractors = _build_sample_semantic_attractors()
    budget = ExistenceBudget(total_q=1.0)
    overlay, projection = build_semantic_dynamics_overlay(
        sample_attractors,
        source_memory_ref="SEMANTIC-DYNAMICS-1.5.receipt",
        normalize_q=True,
        budget=budget,
    )
    carriers = overlay.carriers
    projected_carrier_keys = tuple(sorted(carriers.keys()))
    carrier_q_distribution = {
        carrier_key: carriers[carrier_key].q
        for carrier_key in projected_carrier_keys
    }
    semantic_total_q = sum(carrier_q_distribution.values())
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

    carrier_support_preserved = all(
        carriers[f"semantic_carrier:{stable_semantic_key(key)}"].support_strength
        == attractor.attractor_strength
        for key, attractor in sample_attractors.items()
    )
    carrier_lineage_preserved = all(
        carriers[f"semantic_carrier:{stable_semantic_key(key)}"].source_semantic_keys
        for key in sample_attractors.keys()
    )
    real_overlay_not_mutated = all(
        carriers[carrier_key].q == carrier_q_distribution[carrier_key]
        for carrier_key in projected_carrier_keys
    )

    receipt = SemanticDynamicsReceipt(
        current_version=CURRENT_VERSION,
        semantic_attractor_to_carrier_ready=len(carriers) == len(sample_attractors),
        semantic_overlay_ready=overlay is not None and isinstance(overlay.carriers, dict),
        semantic_carrier_count=len(carriers),
        projected_carrier_keys=projected_carrier_keys,
        carrier_q_unnormalized=all(carrier.q == 0.0 for carrier in carriers.values()),
        semantic_q_normalized=all(carrier.q > 0.0 for carrier in carriers.values()),
        semantic_q_conserved=budget.check_conserved(carrier_q_distribution),
        semantic_total_q=semantic_total_q,
        semantic_competition_readout_ready=competition_field.carrier_count == len(carriers),
        semantic_pressure_readout_ready=pressure_score == competition_field.pressure_score,
        semantic_collapse_readiness_ready=collapse_readiness.collapse_mode == "discrete_jump_readout_only",
        semantic_collapse_candidate_schema_ready=collapse_candidate.collapse_mode == "discrete_jump_candidate_only",
        semantic_collapse_shadow_ready=collapse_shadow.shadow_transition_mode == "discrete_jump_shadow_only",
        dominant_carrier_key=dominant_carrier_key,
        dominance_score=competition_field.dominance_score,
        pressure_score=competition_field.pressure_score,
        entropy_score=competition_field.entropy_score,
        collapse_readiness_score=collapse_readiness.collapse_readiness_score,
        collapse_candidate_ready=collapse_candidate.collapse_candidate_ready,
        collapse_candidate_key=collapse_candidate.candidate_key,
        shadow_transition_key=collapse_shadow.shadow_transition_key,
        source_dominant_carrier_key=collapse_candidate.source_dominant_carrier_key,
        source_carrier_count=collapse_candidate.source_carrier_count,
        released_q_estimate=collapse_candidate.released_q_estimate,
        q_release_mode=collapse_candidate.q_release_mode,
        collapse_mode=collapse_candidate.collapse_mode,
        shadow_transition_mode=collapse_shadow.shadow_transition_mode,
        identity_reset_scope=collapse_candidate.identity_reset_scope,
        stable_semantic_memory_preserved=collapse_candidate.stable_semantic_memory_preserved,
        active_holder_identity_reset_required=collapse_candidate.active_holder_identity_reset_required,
        old_holder_active_identity_continues=collapse_candidate.old_holder_active_identity_continues,
        regroup_required=collapse_candidate.regroup_required,
        regroup_candidate_generation_required=collapse_candidate.regroup_candidate_generation_required,
        pre_total_q=collapse_shadow.pre_total_q,
        post_total_q=collapse_shadow.post_total_q,
        q_conserved_after_shadow=collapse_shadow.q_conserved,
        pre_dominance_score=collapse_shadow.pre_dominance_score,
        post_dominance_score=collapse_shadow.post_dominance_score,
        dominance_reduced=collapse_shadow.dominance_reduced,
        pre_pressure_score=collapse_shadow.pre_pressure_score,
        post_pressure_score=collapse_shadow.post_pressure_score,
        pressure_reduced=collapse_shadow.pressure_reduced,
        pre_entropy_score=collapse_shadow.pre_entropy_score,
        post_entropy_score=collapse_shadow.post_entropy_score,
        entropy_increased=collapse_shadow.entropy_increased,
        post_q_distribution=collapse_shadow.post_q_distribution,
        carrier_support_preserved=carrier_support_preserved,
        carrier_lineage_preserved=carrier_lineage_preserved,
        real_semantic_memory_write_allowed=overlay.real_semantic_memory_write_allowed,
        semantic_memory_not_mutated=collapse_shadow.semantic_memory_not_mutated,
        q_normalization_started=True,
        competition_readout_started=True,
        competition_not_started_as_mutation=True,
        collapse_readout_started=True,
        collapse_candidate_schema_started=True,
        collapse_shadow_transition_started=True,
        real_overlay_not_mutated=real_overlay_not_mutated and collapse_shadow.real_overlay_not_mutated,
        real_collapse_not_started=collapse_shadow.real_collapse_not_started,
        collapse_event_not_created=collapse_shadow.collapse_event_not_created,
        q_release_not_started=True,
        regroup_not_started=collapse_shadow.regroup_not_started,
        corpus_not_loaded=True,
        runtime_not_started=True,
        wir_bridge_not_required=True,
        projection_id=projection.projection_id,
        projection_total_q=projection.total_q,
        sample_source_keys=tuple(stable_semantic_key(key) for key in sample_attractors.keys()),
        carrier_q_distribution=carrier_q_distribution,
        dominance_distribution=dominance_distribution,
    )
    return asdict(receipt)


if __name__ == "__main__":
    receipt = generate_semantic_dynamics_receipt()
    print("=== SEMANTIC DYNAMICS RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
