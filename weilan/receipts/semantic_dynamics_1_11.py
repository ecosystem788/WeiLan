"""SEMANTIC-DYNAMICS-1.11 receipt.

This receipt runs a multi-cycle semantic overlay dry run from the 1.9 perturbed
regroup candidate state. Detailed per-cycle mechanics live in
weilan.semantic_dynamics.multi_cycle.
"""

from dataclasses import asdict, dataclass
from typing import Any, Dict, Tuple

from weilan.kernel.existence import ExistenceBudget
from weilan.memory.semantic import SemanticAttractorItem
from weilan.semantic_dynamics.collapse_apply import apply_semantic_overlay_collapse
from weilan.semantic_dynamics.collapse_candidate import build_semantic_collapse_candidate
from weilan.semantic_dynamics.collapse_readout import build_semantic_collapse_readiness
from weilan.semantic_dynamics.multi_cycle import (
    CURRENT_MULTI_CYCLE_VERSION,
    DEFAULT_DRY_RUN_CYCLE_COUNT,
    build_semantic_multi_cycle_dry_run,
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


CURRENT_VERSION = "SEMANTIC-DYNAMICS-1.11"


@dataclass
class SemanticDynamics111Receipt:
    """Compact receipt for multi-cycle overlay dry run."""

    current_version: str
    source_version: str
    multi_cycle_version: str
    cycle_count: int
    requested_cycle_count: int
    all_cycles_completed: bool
    all_q_conserved: bool
    max_total_q_error: float
    collapse_trigger_count: int
    collapse_blocked_count: int
    unexpected_collapse_count: int
    yield_count: int
    continue_count: int
    max_dominance_score: float
    max_pressure_score: float
    min_entropy_score: float
    distribution_drift_score: float
    blocked_yield_stop_ready: bool
    initial_q_values: Tuple[float, ...]
    final_q_values: Tuple[float, ...]
    multi_cycle_mode: str
    semantic_memory_not_mutated: bool
    runtime_not_started: bool
    corpus_not_loaded: bool
    output_not_created: bool
    cycle_indexes: Tuple[int, ...]
    cycle_q_conserved: Tuple[bool, ...]
    cycle_continue_flags: Tuple[bool, ...]
    cycle_yield_flags: Tuple[bool, ...]
    cycle_collapse_ready_flags: Tuple[bool, ...]
    cycle_collapse_applied_flags: Tuple[bool, ...]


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


def _build_1_9_perturbed_regroup_candidates() -> Any:
    budget = ExistenceBudget(total_q=1.0)
    overlay, _projection = build_semantic_dynamics_overlay(
        _build_triggered_semantic_attractors(),
        source_memory_ref="SEMANTIC-DYNAMICS-1.11.source_1_9_chain",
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
    perturbation = build_semantic_regroup_perturbation(regroup_candidates)
    return apply_semantic_regroup_perturbation(regroup_candidates, perturbation)


def generate_semantic_dynamics_1_11_receipt(
    cycle_count: int = DEFAULT_DRY_RUN_CYCLE_COUNT,
) -> Dict[str, Any]:
    """Generate SEMANTIC-DYNAMICS-1.11 receipt data."""

    initial_candidates = _build_1_9_perturbed_regroup_candidates()
    source_next = build_semantic_next_competition_readout(initial_candidates)
    dry_run = build_semantic_multi_cycle_dry_run(
        initial_candidates,
        cycle_count=cycle_count,
        allow_collapse=False,
    )
    blocked_yield_stop_ready = bool(
        dry_run.cycle_count >= 1
        and dry_run.collapse_blocked_count >= 1
        and dry_run.yield_count >= 1
        and dry_run.continue_count == 0
        and dry_run.unexpected_collapse_count == 0
        and all(not step.real_overlay_collapsed for step in dry_run.steps)
    )
    receipt = SemanticDynamics111Receipt(
        current_version=CURRENT_VERSION,
        source_version="SEMANTIC-DYNAMICS-1.10",
        multi_cycle_version=CURRENT_MULTI_CYCLE_VERSION,
        cycle_count=dry_run.cycle_count,
        requested_cycle_count=dry_run.requested_cycle_count,
        all_cycles_completed=dry_run.all_cycles_completed,
        all_q_conserved=dry_run.all_q_conserved,
        max_total_q_error=dry_run.max_total_q_error,
        collapse_trigger_count=dry_run.collapse_trigger_count,
        collapse_blocked_count=dry_run.collapse_blocked_count,
        unexpected_collapse_count=dry_run.unexpected_collapse_count,
        yield_count=dry_run.yield_count,
        continue_count=dry_run.continue_count,
        max_dominance_score=dry_run.max_dominance_score,
        max_pressure_score=dry_run.max_pressure_score,
        min_entropy_score=dry_run.min_entropy_score,
        distribution_drift_score=dry_run.distribution_drift_score,
        blocked_yield_stop_ready=blocked_yield_stop_ready,
        initial_q_values=dry_run.initial_q_values,
        final_q_values=dry_run.final_q_values,
        multi_cycle_mode=dry_run.multi_cycle_mode,
        semantic_memory_not_mutated=dry_run.semantic_memory_not_mutated,
        runtime_not_started=dry_run.runtime_not_started,
        corpus_not_loaded=dry_run.corpus_not_loaded,
        output_not_created=dry_run.output_not_created,
        cycle_indexes=tuple(step.cycle_index for step in dry_run.steps),
        cycle_q_conserved=tuple(step.q_conserved for step in dry_run.steps),
        cycle_continue_flags=tuple(step.cycle_continue_required for step in dry_run.steps),
        cycle_yield_flags=tuple(step.semantic_dynamics_yield_allowed for step in dry_run.steps),
        cycle_collapse_ready_flags=tuple(step.collapse_candidate_ready for step in dry_run.steps),
        cycle_collapse_applied_flags=tuple(step.real_overlay_collapsed for step in dry_run.steps),
    )
    receipt_data = asdict(receipt)
    receipt_data["source_1_9_cycle_continue_required"] = source_next.cycle_continue_required
    receipt_data["source_1_9_yield_allowed"] = source_next.semantic_dynamics_yield_allowed
    return receipt_data


if __name__ == "__main__":
    receipt = generate_semantic_dynamics_1_11_receipt()
    print("=== SEMANTIC DYNAMICS 1.11 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")
