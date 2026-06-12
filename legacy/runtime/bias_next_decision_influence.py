"""WeiLan runtime bias next-decision influence layer.

RUNTIME-BIAS-NEXT-DECISION-INFLUENCE-8.0 lets a cycle-1 dry-read pressure
candidate change a next-decision candidate under anti-monopoly and cap checks.
It does not finalize RuntimeDecision, start runtime execution, write memory, or
create output.
"""

from dataclasses import dataclass

from weilan.runtime.bias_anti_monopoly import RuntimeBiasAntiMonopolyView
from weilan.runtime.bias_multi_cycle_dry_run import RuntimeBiasDryCycleReadView, RuntimeBiasMultiCycleDryRunView
from weilan.runtime.bias_pressure_candidate import PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE

RUNTIME_BIAS_NEXT_DECISION_INFLUENCE_8_0_VERSION = "RUNTIME-BIAS-NEXT-DECISION-INFLUENCE-8.0"
RUNTIME_BIAS_NEXT_DECISION_INFLUENCE_8_0_SOURCE_VERSION = "RUNTIME-BIAS-MULTI-CYCLE-DRY-RUN-7.5"

NEXT_DECISION_CANDIDATE_KIND_BASELINE = "baseline_next_decision_candidate"
NEXT_DECISION_CANDIDATE_KIND_MEMORY_PRESSURE_INFLUENCED = "memory_pressure_influenced_next_decision_candidate"


@dataclass(frozen=True)
class RuntimeBiasNextDecisionCandidate:
    """Side-effect-free next-decision candidate shell."""

    candidate_id: str
    candidate_kind: str
    candidate_type: str
    source_ref: str
    base_score: float
    pressure_adjustment: float
    final_score: float
    pressure_kind: str
    payload_ref_only: bool = True
    candidate_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasNextDecisionInfluenceGuard:
    """Guard pressure influence before the next-decision candidate changes."""

    guard_id: str
    source_dry_run_view_id: str
    source_anti_monopoly_view_id: str
    pressure_readable: bool
    anti_monopoly_guard_checked: bool
    monopoly_risk_detected: bool
    memory_bias_allowed_to_remain: bool
    pressure_within_cap: bool
    influence_strength: float
    influence_cap: float
    influence_within_cap: bool
    next_decision_influence_allowed: bool
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_start_allowed: bool = False
    memory_write_allowed: bool = False
    output_create_allowed: bool = False
    guard_override_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasNextDecisionInfluenceView:
    """View proving pressure changed only the next-decision candidate."""

    view_id: str
    source_guard_id: str
    source_baseline_candidate_id: str
    source_influenced_candidate_id: str
    pressure_kind: str
    pressure_strength: float
    pressure_cap: float
    pressure_readable: bool
    anti_monopoly_guard_checked: bool
    influence_within_cap: bool
    baseline_candidate: RuntimeBiasNextDecisionCandidate
    influenced_candidate: RuntimeBiasNextDecisionCandidate
    next_decision_candidate_changed: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    influence_view_ready: bool = True


def build_runtime_bias_baseline_next_decision_candidate(
    dry_run_view: RuntimeBiasMultiCycleDryRunView,
    candidate_id: str = "runtime_bias_next_decision_influence_8_0:candidate:baseline",
) -> RuntimeBiasNextDecisionCandidate:
    """Build the pre-influence next-decision candidate."""

    candidate_ready = bool(
        dry_run_view.dry_run_view_ready
        and dry_run_view.cycle_1_pressure_readable
        and not dry_run_view.next_decision_changed
        and not dry_run_view.runtime_decision_changed
        and not dry_run_view.runtime_execution_started
        and not dry_run_view.memory_write_performed
        and not dry_run_view.output_created
    )
    return RuntimeBiasNextDecisionCandidate(
        candidate_id=candidate_id,
        candidate_kind=NEXT_DECISION_CANDIDATE_KIND_BASELINE,
        candidate_type="continue_competition_candidate",
        source_ref=dry_run_view.view_id,
        base_score=1.0,
        pressure_adjustment=0.0,
        final_score=1.0,
        pressure_kind="none",
        payload_ref_only=True,
        candidate_ready=candidate_ready,
    )


def build_runtime_bias_next_decision_influence_guard(
    dry_run_view: RuntimeBiasMultiCycleDryRunView,
    read_view: RuntimeBiasDryCycleReadView,
    anti_monopoly_view: RuntimeBiasAntiMonopolyView,
    guard_id: str = "runtime_bias_next_decision_influence_8_0:guard",
) -> RuntimeBiasNextDecisionInfluenceGuard:
    """Check pressure readability, anti-monopoly state, and cap before influence."""

    pressure_readable = bool(
        dry_run_view.dry_run_view_ready
        and dry_run_view.cycle_1_pressure_readable
        and read_view.dry_context_ready
        and read_view.cycle_1_pressure_readable
        and dry_run_view.pressure_candidate_carried
        and read_view.pressure_kind == PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE
        and read_view.pressure_within_cap
        and not dry_run_view.next_decision_influence_allowed
        and not dry_run_view.next_decision_changed
        and not read_view.next_decision_influence_allowed
        and not read_view.next_decision_changed
    )
    anti_monopoly_guard_checked = bool(
        anti_monopoly_view.anti_monopoly_guard_ready
        and anti_monopoly_view.memory_bias_allowed_to_remain
        and not anti_monopoly_view.monopoly_risk_detected
        and anti_monopoly_view.current_frame_participation_preserved
        and anti_monopoly_view.competition_loop_preserved
        and not anti_monopoly_view.memory_bias_blocks_current_frame
        and not anti_monopoly_view.memory_bias_forces_next_frame
    )
    influence_strength = read_view.pressure_strength if pressure_readable else 0.0
    influence_cap = read_view.pressure_cap if pressure_readable else 0.0
    influence_within_cap = bool(0.0 < influence_strength <= influence_cap)
    guard_passed = bool(
        pressure_readable
        and anti_monopoly_guard_checked
        and influence_within_cap
        and not dry_run_view.real_cycle_started
        and not dry_run_view.runtime_decision_changed
        and not dry_run_view.runtime_execution_started
        and not dry_run_view.memory_write_performed
        and not dry_run_view.output_created
        and not dry_run_view.corpus_loaded
        and not dry_run_view.vector_connected
        and not dry_run_view.frontend_started
    )
    return RuntimeBiasNextDecisionInfluenceGuard(
        guard_id=guard_id,
        source_dry_run_view_id=dry_run_view.view_id,
        source_anti_monopoly_view_id=anti_monopoly_view.view_id,
        pressure_readable=pressure_readable,
        anti_monopoly_guard_checked=anti_monopoly_guard_checked,
        monopoly_risk_detected=anti_monopoly_view.monopoly_risk_detected,
        memory_bias_allowed_to_remain=anti_monopoly_view.memory_bias_allowed_to_remain,
        pressure_within_cap=read_view.pressure_within_cap,
        influence_strength=influence_strength,
        influence_cap=influence_cap,
        influence_within_cap=influence_within_cap,
        next_decision_influence_allowed=guard_passed,
        runtime_decision_finalize_allowed=False,
        runtime_execution_start_allowed=False,
        memory_write_allowed=False,
        output_create_allowed=False,
        guard_override_allowed=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_influenced_next_decision_candidate(
    baseline_candidate: RuntimeBiasNextDecisionCandidate,
    guard: RuntimeBiasNextDecisionInfluenceGuard,
    candidate_id: str = "runtime_bias_next_decision_influence_8_0:candidate:memory_pressure",
) -> RuntimeBiasNextDecisionCandidate:
    """Apply guarded pressure to a candidate score without finalizing a decision."""

    candidate_ready = bool(
        baseline_candidate.candidate_ready
        and guard.guard_passed
        and guard.next_decision_influence_allowed
        and guard.influence_within_cap
        and not guard.runtime_decision_finalize_allowed
        and not guard.runtime_execution_start_allowed
        and not guard.memory_write_allowed
        and not guard.output_create_allowed
        and not guard.guard_override_allowed
    )
    pressure_adjustment = guard.influence_strength if candidate_ready else 0.0
    return RuntimeBiasNextDecisionCandidate(
        candidate_id=candidate_id,
        candidate_kind=NEXT_DECISION_CANDIDATE_KIND_MEMORY_PRESSURE_INFLUENCED,
        candidate_type=baseline_candidate.candidate_type,
        source_ref=guard.guard_id,
        base_score=baseline_candidate.base_score,
        pressure_adjustment=pressure_adjustment,
        final_score=baseline_candidate.base_score + pressure_adjustment,
        pressure_kind=PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE if candidate_ready else "none",
        payload_ref_only=baseline_candidate.payload_ref_only,
        candidate_ready=candidate_ready,
    )


def build_runtime_bias_next_decision_influence_view(
    dry_run_view: RuntimeBiasMultiCycleDryRunView,
    read_view: RuntimeBiasDryCycleReadView,
    guard: RuntimeBiasNextDecisionInfluenceGuard,
    baseline_candidate: RuntimeBiasNextDecisionCandidate,
    influenced_candidate: RuntimeBiasNextDecisionCandidate,
    view_id: str = "runtime_bias_next_decision_influence_8_0:view",
) -> RuntimeBiasNextDecisionInfluenceView:
    """Build the 8.0 next-decision influence evidence view."""

    next_decision_candidate_changed = bool(
        baseline_candidate.candidate_ready
        and influenced_candidate.candidate_ready
        and baseline_candidate.candidate_id != influenced_candidate.candidate_id
        and baseline_candidate.final_score != influenced_candidate.final_score
        and influenced_candidate.pressure_adjustment > 0.0
    )
    influence_view_ready = bool(
        guard.guard_passed
        and guard.pressure_readable
        and guard.anti_monopoly_guard_checked
        and guard.influence_within_cap
        and next_decision_candidate_changed
        and not guard.runtime_decision_finalize_allowed
        and not guard.runtime_execution_start_allowed
        and not guard.memory_write_allowed
        and not guard.output_create_allowed
        and not dry_run_view.runtime_decision_changed
        and not dry_run_view.runtime_execution_started
        and not dry_run_view.memory_write_performed
        and not dry_run_view.output_created
        and not dry_run_view.corpus_loaded
        and not dry_run_view.vector_connected
        and not dry_run_view.frontend_started
    )
    return RuntimeBiasNextDecisionInfluenceView(
        view_id=view_id,
        source_guard_id=guard.guard_id,
        source_baseline_candidate_id=baseline_candidate.candidate_id,
        source_influenced_candidate_id=influenced_candidate.candidate_id,
        pressure_kind=read_view.pressure_kind,
        pressure_strength=read_view.pressure_strength,
        pressure_cap=read_view.pressure_cap,
        pressure_readable=guard.pressure_readable,
        anti_monopoly_guard_checked=guard.anti_monopoly_guard_checked,
        influence_within_cap=guard.influence_within_cap,
        baseline_candidate=baseline_candidate,
        influenced_candidate=influenced_candidate,
        next_decision_candidate_changed=next_decision_candidate_changed,
        runtime_decision_finalized=False,
        runtime_execution_started=False,
        memory_write_performed=False,
        output_created=False,
        corpus_loaded=dry_run_view.corpus_loaded,
        vector_connected=dry_run_view.vector_connected,
        frontend_started=dry_run_view.frontend_started,
        influence_view_ready=influence_view_ready,
    )


__all__ = [
    "NEXT_DECISION_CANDIDATE_KIND_BASELINE",
    "NEXT_DECISION_CANDIDATE_KIND_MEMORY_PRESSURE_INFLUENCED",
    "RUNTIME_BIAS_NEXT_DECISION_INFLUENCE_8_0_SOURCE_VERSION",
    "RUNTIME_BIAS_NEXT_DECISION_INFLUENCE_8_0_VERSION",
    "RuntimeBiasNextDecisionCandidate",
    "RuntimeBiasNextDecisionInfluenceGuard",
    "RuntimeBiasNextDecisionInfluenceView",
    "build_runtime_bias_baseline_next_decision_candidate",
    "build_runtime_bias_influenced_next_decision_candidate",
    "build_runtime_bias_next_decision_influence_guard",
    "build_runtime_bias_next_decision_influence_view",
]
