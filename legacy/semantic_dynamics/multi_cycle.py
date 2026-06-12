"""SEMANTIC-DYNAMICS-1.11: multi-cycle dry run.

This module runs repeated semantic-dynamics overlay closure passes without
introducing new runtime, output, or memory-write behavior. It starts from a
regroup-candidate set, projects each cycle into a transient overlay, reads
competition/collapse readiness, applies the gated collapse path, regroups, and
feeds the resulting regroup candidates into the next cycle.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

from weilan.semantic_dynamics.collapse_apply import apply_semantic_overlay_collapse
from weilan.semantic_dynamics.collapse_candidate import build_semantic_collapse_candidate
from weilan.semantic_dynamics.collapse_readout import build_semantic_collapse_readiness
from weilan.semantic_dynamics.cycle_closure import (
    build_semantic_transient_overlay_from_regroup_candidates,
)
from weilan.semantic_dynamics.next_competition import build_semantic_next_competition_readout
from weilan.semantic_dynamics.perturbation import SemanticPerturbedRegroupCandidateSet
from weilan.semantic_dynamics.readout import (
    build_semantic_competition_field,
    semantic_dominant_carrier_key,
)
from weilan.semantic_dynamics.regroup_candidate import (
    SemanticRegroupCandidateSet,
    build_semantic_regroup_candidates,
)


CURRENT_MULTI_CYCLE_VERSION = "SEMANTIC-DYNAMICS-1.11"
MULTI_CYCLE_MODE = "semantic_overlay_multi_cycle_dry_run"
DEFAULT_DRY_RUN_CYCLE_COUNT = 5
Q_CONSERVATION_TOLERANCE = 1e-9


@dataclass
class SemanticMultiCycleStep:
    """Compact receipt for one dry-run cycle."""

    cycle_index: int
    input_candidate_count: int
    input_total_q: float
    transient_total_q: float
    post_regroup_total_q: float
    q_conserved: bool
    q_error: float
    dominance_score: float
    pressure_score: float
    entropy_score: float
    collapse_readiness_score: float
    collapse_candidate_ready: bool
    collapse_apply_blocked_by_readiness: bool
    real_overlay_collapsed: bool
    next_effective_delta_score: float
    cycle_continue_required: bool
    semantic_dynamics_yield_allowed: bool
    next_holder_candidate_ready: bool


@dataclass
class SemanticMultiCycleDryRun:
    """Summary receipt for repeated semantic overlay dry-run cycles."""

    run_key: str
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
    initial_q_values: Tuple[float, ...]
    final_q_values: Tuple[float, ...]
    multi_cycle_mode: str
    semantic_memory_not_mutated: bool
    runtime_not_started: bool
    corpus_not_loaded: bool
    output_not_created: bool
    steps: Tuple[SemanticMultiCycleStep, ...]


def _sorted_q_values(q_distribution: Dict[str, float]) -> Tuple[float, ...]:
    return tuple(sorted((float(value) for value in q_distribution.values()), reverse=True))


def _distribution_drift(
    initial_values: Tuple[float, ...],
    final_values: Tuple[float, ...],
) -> float:
    if len(initial_values) != len(final_values):
        return float("inf")
    if not initial_values:
        return 0.0
    return max(abs(a - b) for a, b in zip(initial_values, final_values))


def _as_perturbed_regroup_candidates(
    regroup_candidates: Any,
    cycle_index: int,
) -> SemanticPerturbedRegroupCandidateSet:
    if isinstance(regroup_candidates, SemanticPerturbedRegroupCandidateSet):
        return regroup_candidates
    source_key = getattr(
        regroup_candidates,
        "source_apply_result_key",
        f"semantic_multi_cycle_unknown_source:{cycle_index}",
    )
    return SemanticPerturbedRegroupCandidateSet(
        source_apply_result_key=regroup_candidates.source_apply_result_key,
        source_perturbation_key=f"semantic_multi_cycle:{cycle_index}:{source_key}",
        regroup_candidate_count=regroup_candidates.regroup_candidate_count,
        regroup_candidate_total_q=regroup_candidates.regroup_candidate_total_q,
        regroup_q_conserved=regroup_candidates.regroup_q_conserved,
        regroup_candidate_keys=regroup_candidates.regroup_candidate_keys,
        regroup_candidate_q_distribution=dict(regroup_candidates.regroup_candidate_q_distribution),
        candidate_identity_mode=regroup_candidates.candidate_identity_mode,
        identity_reset_scope=regroup_candidates.identity_reset_scope,
        old_holder_active_identity_continues=regroup_candidates.old_holder_active_identity_continues,
        stable_semantic_memory_preserved=regroup_candidates.stable_semantic_memory_preserved,
        source_carrier_lineage_only=regroup_candidates.source_carrier_lineage_only,
        next_competition_required=regroup_candidates.next_competition_required,
        real_competition_not_started=regroup_candidates.real_competition_not_started,
        new_holder_not_selected=regroup_candidates.new_holder_not_selected,
        semantic_memory_not_mutated=regroup_candidates.semantic_memory_not_mutated,
        candidates=regroup_candidates.candidates,
    )


def _run_one_multi_cycle_step(
    regroup_candidates: Any,
    cycle_index: int,
) -> tuple:
    candidate_set = _as_perturbed_regroup_candidates(regroup_candidates, cycle_index)
    input_total_q = float(candidate_set.regroup_candidate_total_q)
    transient_overlay, projection = build_semantic_transient_overlay_from_regroup_candidates(
        candidate_set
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
    next_regroup_candidates = build_semantic_regroup_candidates(post_overlay, collapse_apply)
    next_competition = build_semantic_next_competition_readout(next_regroup_candidates)
    post_total_q = float(next_regroup_candidates.regroup_candidate_total_q)
    q_error = abs(post_total_q - input_total_q)
    step = SemanticMultiCycleStep(
        cycle_index=cycle_index,
        input_candidate_count=candidate_set.regroup_candidate_count,
        input_total_q=input_total_q,
        transient_total_q=projection.transient_total_q,
        post_regroup_total_q=post_total_q,
        q_conserved=(
            projection.transient_q_conserved
            and collapse_apply.q_conserved_after_apply
            and next_regroup_candidates.regroup_q_conserved
            and next_competition.next_q_conserved
            and q_error <= Q_CONSERVATION_TOLERANCE
        ),
        q_error=q_error,
        dominance_score=competition_field.dominance_score,
        pressure_score=competition_field.pressure_score,
        entropy_score=competition_field.entropy_score,
        collapse_readiness_score=collapse_readiness.collapse_readiness_score,
        collapse_candidate_ready=collapse_candidate.collapse_candidate_ready,
        collapse_apply_blocked_by_readiness=collapse_apply.collapse_apply_blocked_by_readiness,
        real_overlay_collapsed=collapse_apply.real_overlay_collapsed,
        next_effective_delta_score=next_competition.next_effective_delta_score,
        cycle_continue_required=next_competition.cycle_continue_required,
        semantic_dynamics_yield_allowed=next_competition.semantic_dynamics_yield_allowed,
        next_holder_candidate_ready=next_competition.next_holder_candidate_ready,
    )
    return step, next_regroup_candidates


def build_semantic_multi_cycle_dry_run(
    initial_regroup_candidates: Any,
    cycle_count: int = DEFAULT_DRY_RUN_CYCLE_COUNT,
    allow_collapse: bool = False,
) -> SemanticMultiCycleDryRun:
    """Run repeated overlay-only semantic closure cycles."""

    requested_cycle_count = max(int(cycle_count), 0)
    current_candidates = initial_regroup_candidates
    initial_values = _sorted_q_values(current_candidates.regroup_candidate_q_distribution)
    steps: List[SemanticMultiCycleStep] = []

    for cycle_index in range(requested_cycle_count):
        if getattr(current_candidates, "regroup_candidate_count", 0) <= 0:
            break
        step, current_candidates = _run_one_multi_cycle_step(
            current_candidates,
            cycle_index,
        )
        steps.append(step)

    final_values = _sorted_q_values(current_candidates.regroup_candidate_q_distribution)
    max_total_q_error = max((step.q_error for step in steps), default=0.0)
    collapse_trigger_count = sum(1 for step in steps if step.real_overlay_collapsed)
    collapse_blocked_count = sum(1 for step in steps if step.collapse_apply_blocked_by_readiness)
    unexpected_collapse_count = 0 if allow_collapse else collapse_trigger_count
    yield_count = sum(1 for step in steps if step.semantic_dynamics_yield_allowed)
    continue_count = sum(1 for step in steps if step.cycle_continue_required)
    max_dominance_score = max((step.dominance_score for step in steps), default=0.0)
    max_pressure_score = max((step.pressure_score for step in steps), default=0.0)
    min_entropy_score = min((step.entropy_score for step in steps), default=1.0)

    return SemanticMultiCycleDryRun(
        run_key=f"semantic_multi_cycle_dry_run:{requested_cycle_count}",
        cycle_count=len(steps),
        requested_cycle_count=requested_cycle_count,
        all_cycles_completed=len(steps) == requested_cycle_count,
        all_q_conserved=all(step.q_conserved for step in steps),
        max_total_q_error=max_total_q_error,
        collapse_trigger_count=collapse_trigger_count,
        collapse_blocked_count=collapse_blocked_count,
        unexpected_collapse_count=unexpected_collapse_count,
        yield_count=yield_count,
        continue_count=continue_count,
        max_dominance_score=max_dominance_score,
        max_pressure_score=max_pressure_score,
        min_entropy_score=min_entropy_score,
        distribution_drift_score=_distribution_drift(initial_values, final_values),
        initial_q_values=initial_values,
        final_q_values=final_values,
        multi_cycle_mode=MULTI_CYCLE_MODE,
        semantic_memory_not_mutated=True,
        runtime_not_started=True,
        corpus_not_loaded=True,
        output_not_created=True,
        steps=tuple(steps),
    )


__all__ = [
    "CURRENT_MULTI_CYCLE_VERSION",
    "DEFAULT_DRY_RUN_CYCLE_COUNT",
    "MULTI_CYCLE_MODE",
    "Q_CONSERVATION_TOLERANCE",
    "SemanticMultiCycleDryRun",
    "SemanticMultiCycleStep",
    "build_semantic_multi_cycle_dry_run",
]
