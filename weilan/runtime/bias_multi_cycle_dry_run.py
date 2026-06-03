"""WeiLan runtime bias multi-cycle dry-run layer.

RUNTIME-BIAS-MULTI-CYCLE-DRY-RUN-7.5 carries the 7.4 pressure candidate from a
cycle-0 context into a cycle-1 dry read context. It proves cross-cycle
readability only; it does not allow next-decision influence, start a real cycle,
execute runtime side effects, write memory, or create output.
"""

from dataclasses import dataclass

from weilan.runtime.bias_pressure_candidate import RuntimeBiasPressureCandidateView

RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_VERSION = "RUNTIME-BIAS-MULTI-CYCLE-DRY-RUN-7.5"
RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_SOURCE_VERSION = "RUNTIME-BIAS-PRESSURE-CANDIDATE-7.4"


@dataclass(frozen=True)
class RuntimeBiasDryCycleHandoff:
    """Dry handoff carrying pressure candidate across one runtime cycle."""

    handoff_id: str
    source_pressure_candidate_view_id: str
    source_pressure_candidate_id: str
    cycle_from: int
    cycle_to: int
    pressure_candidate_carried: bool
    pressure_kind: str
    pressure_strength: float
    pressure_cap: float
    pressure_within_cap: bool
    real_cycle_started: bool = False
    next_decision_influence_allowed: bool = False
    handoff_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasDryCycleReadView:
    """Cycle-1 dry read view over carried pressure candidate."""

    read_view_id: str
    source_handoff_id: str
    cycle_index: int
    cycle_1_pressure_readable: bool
    pressure_kind: str
    pressure_strength: float
    pressure_cap: float
    pressure_within_cap: bool
    dry_context_ready: bool
    real_cycle_started: bool = False
    next_decision_influence_allowed: bool = False
    next_decision_changed: bool = False
    runtime_execution_started: bool = False


@dataclass(frozen=True)
class RuntimeBiasMultiCycleGuard:
    """Guard that keeps the multi-cycle run dry and non-influential."""

    guard_id: str
    source_read_view_id: str
    dry_cycle_count: int
    cycle_0_to_cycle_1_pressure_preserved: bool
    cycle_1_pressure_readable: bool
    real_cycle_started: bool = False
    next_decision_influence_allowed: bool = False
    next_decision_changed: bool = False
    runtime_decision_changed: bool = False
    runtime_execution_started: bool = False
    memory_write_performed: bool = False
    output_created: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasMultiCycleDryRunView:
    """View proving cross-cycle pressure readability without influence."""

    view_id: str
    source_guard_id: str
    source_handoff_id: str
    dry_cycle_count: int
    pressure_candidate_carried: bool
    cycle_0_pressure_candidate_ready: bool
    dry_cycle_handoff_ready: bool
    dry_cycle_read_view_ready: bool
    cycle_0_to_cycle_1_pressure_preserved: bool
    cycle_1_pressure_readable: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    memory_bias_blocks_current_frame: bool
    memory_bias_forces_next_frame: bool
    monopoly_risk_detected: bool
    real_cycle_started: bool
    next_decision_influence_allowed: bool
    next_decision_changed: bool
    runtime_decision_changed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    dry_run_view_ready: bool = True


def build_runtime_bias_dry_cycle_handoff(
    pressure_view: RuntimeBiasPressureCandidateView,
    handoff_id: str = "runtime_bias_multi_cycle_dry_run_7_5:handoff",
) -> RuntimeBiasDryCycleHandoff:
    """Carry the pressure candidate from cycle 0 to cycle 1 without influence."""

    handoff_ready = bool(
        pressure_view.pressure_candidate_view_ready
        and pressure_view.pressure_candidate_ready
        and pressure_view.pressure_within_cap
        and not pressure_view.next_decision_influence_allowed
        and not pressure_view.runtime_decision_changed
        and not pressure_view.runtime_execution_started
        and not pressure_view.memory_write_performed
        and not pressure_view.output_created
    )
    return RuntimeBiasDryCycleHandoff(
        handoff_id=handoff_id,
        source_pressure_candidate_view_id=pressure_view.view_id,
        source_pressure_candidate_id=pressure_view.source_candidate_id,
        cycle_from=0,
        cycle_to=1,
        pressure_candidate_carried=handoff_ready,
        pressure_kind=pressure_view.pressure_kind,
        pressure_strength=pressure_view.pressure_strength,
        pressure_cap=pressure_view.pressure_cap,
        pressure_within_cap=pressure_view.pressure_within_cap,
        real_cycle_started=False,
        next_decision_influence_allowed=False,
        handoff_ready=handoff_ready,
    )


def build_runtime_bias_dry_cycle_read_view(
    handoff: RuntimeBiasDryCycleHandoff,
    read_view_id: str = "runtime_bias_multi_cycle_dry_run_7_5:read_view",
) -> RuntimeBiasDryCycleReadView:
    """Build cycle-1 dry read view from handoff."""

    cycle_1_pressure_readable = bool(
        handoff.handoff_ready
        and handoff.pressure_candidate_carried
        and handoff.cycle_to == 1
        and handoff.pressure_within_cap
        and not handoff.real_cycle_started
        and not handoff.next_decision_influence_allowed
    )
    dry_context_ready = bool(cycle_1_pressure_readable)
    return RuntimeBiasDryCycleReadView(
        read_view_id=read_view_id,
        source_handoff_id=handoff.handoff_id,
        cycle_index=1,
        cycle_1_pressure_readable=cycle_1_pressure_readable,
        pressure_kind=handoff.pressure_kind,
        pressure_strength=handoff.pressure_strength,
        pressure_cap=handoff.pressure_cap,
        pressure_within_cap=handoff.pressure_within_cap,
        dry_context_ready=dry_context_ready,
        real_cycle_started=False,
        next_decision_influence_allowed=False,
        next_decision_changed=False,
        runtime_execution_started=False,
    )


def build_runtime_bias_multi_cycle_guard(
    pressure_view: RuntimeBiasPressureCandidateView,
    handoff: RuntimeBiasDryCycleHandoff,
    read_view: RuntimeBiasDryCycleReadView,
    guard_id: str = "runtime_bias_multi_cycle_dry_run_7_5:guard",
) -> RuntimeBiasMultiCycleGuard:
    """Guard dry-run cross-cycle pressure readability."""

    cycle_0_to_cycle_1_pressure_preserved = bool(
        pressure_view.source_candidate_id == handoff.source_pressure_candidate_id
        and pressure_view.pressure_kind == read_view.pressure_kind
        and pressure_view.pressure_strength == read_view.pressure_strength
        and pressure_view.pressure_cap == read_view.pressure_cap
        and pressure_view.pressure_within_cap == read_view.pressure_within_cap
    )
    guard_passed = bool(
        pressure_view.pressure_candidate_view_ready
        and handoff.handoff_ready
        and read_view.dry_context_ready
        and cycle_0_to_cycle_1_pressure_preserved
        and read_view.cycle_1_pressure_readable
        and not read_view.next_decision_influence_allowed
        and not read_view.next_decision_changed
        and not read_view.runtime_execution_started
        and not pressure_view.runtime_decision_changed
        and not pressure_view.runtime_execution_started
        and not pressure_view.memory_write_performed
        and not pressure_view.output_created
    )
    return RuntimeBiasMultiCycleGuard(
        guard_id=guard_id,
        source_read_view_id=read_view.read_view_id,
        dry_cycle_count=2,
        cycle_0_to_cycle_1_pressure_preserved=cycle_0_to_cycle_1_pressure_preserved,
        cycle_1_pressure_readable=read_view.cycle_1_pressure_readable,
        real_cycle_started=False,
        next_decision_influence_allowed=False,
        next_decision_changed=False,
        runtime_decision_changed=False,
        runtime_execution_started=False,
        memory_write_performed=False,
        output_created=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_multi_cycle_dry_run_view(
    pressure_view: RuntimeBiasPressureCandidateView,
    handoff: RuntimeBiasDryCycleHandoff,
    read_view: RuntimeBiasDryCycleReadView,
    guard: RuntimeBiasMultiCycleGuard,
    view_id: str = "runtime_bias_multi_cycle_dry_run_7_5:view",
) -> RuntimeBiasMultiCycleDryRunView:
    """Build dry-run view for 7.5."""

    dry_run_view_ready = bool(
        guard.guard_passed
        and handoff.handoff_ready
        and read_view.dry_context_ready
        and handoff.pressure_candidate_carried
        and read_view.cycle_1_pressure_readable
        and guard.cycle_0_to_cycle_1_pressure_preserved
        and pressure_view.current_frame_participation_preserved
        and pressure_view.competition_loop_preserved
        and not pressure_view.memory_bias_blocks_current_frame
        and not pressure_view.memory_bias_forces_next_frame
        and not pressure_view.monopoly_risk_detected
        and not guard.real_cycle_started
        and not guard.next_decision_influence_allowed
        and not guard.next_decision_changed
        and not guard.runtime_decision_changed
        and not guard.runtime_execution_started
        and not guard.memory_write_performed
        and not guard.output_created
        and not pressure_view.corpus_loaded
        and not pressure_view.vector_connected
        and not pressure_view.frontend_started
    )
    return RuntimeBiasMultiCycleDryRunView(
        view_id=view_id,
        source_guard_id=guard.guard_id,
        source_handoff_id=handoff.handoff_id,
        dry_cycle_count=guard.dry_cycle_count,
        pressure_candidate_carried=handoff.pressure_candidate_carried,
        cycle_0_pressure_candidate_ready=pressure_view.pressure_candidate_ready,
        dry_cycle_handoff_ready=handoff.handoff_ready,
        dry_cycle_read_view_ready=read_view.dry_context_ready,
        cycle_0_to_cycle_1_pressure_preserved=guard.cycle_0_to_cycle_1_pressure_preserved,
        cycle_1_pressure_readable=read_view.cycle_1_pressure_readable,
        current_frame_participation_preserved=pressure_view.current_frame_participation_preserved,
        competition_loop_preserved=pressure_view.competition_loop_preserved,
        memory_bias_blocks_current_frame=pressure_view.memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=pressure_view.memory_bias_forces_next_frame,
        monopoly_risk_detected=pressure_view.monopoly_risk_detected,
        real_cycle_started=guard.real_cycle_started,
        next_decision_influence_allowed=guard.next_decision_influence_allowed,
        next_decision_changed=guard.next_decision_changed,
        runtime_decision_changed=guard.runtime_decision_changed,
        runtime_execution_started=guard.runtime_execution_started,
        memory_write_performed=guard.memory_write_performed,
        output_created=guard.output_created,
        corpus_loaded=pressure_view.corpus_loaded,
        vector_connected=pressure_view.vector_connected,
        frontend_started=pressure_view.frontend_started,
        dry_run_view_ready=dry_run_view_ready,
    )


__all__ = [
    "RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_SOURCE_VERSION",
    "RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_VERSION",
    "RuntimeBiasDryCycleHandoff",
    "RuntimeBiasDryCycleReadView",
    "RuntimeBiasMultiCycleDryRunView",
    "RuntimeBiasMultiCycleGuard",
    "build_runtime_bias_dry_cycle_handoff",
    "build_runtime_bias_dry_cycle_read_view",
    "build_runtime_bias_multi_cycle_dry_run_view",
    "build_runtime_bias_multi_cycle_guard",
]
