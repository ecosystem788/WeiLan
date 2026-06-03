"""WeiLan runtime bias pressure candidate layer.

RUNTIME-BIAS-PRESSURE-CANDIDATE-7.4 turns a guarded memory activation influence
into a light pressure candidate for later next-decision stages. It does not
change RuntimeDecision, apply suppression, create collapse/regroup candidates,
start execution, or write memory.
"""

from dataclasses import dataclass

from weilan.runtime.bias_anti_monopoly import RuntimeBiasAntiMonopolyView, RuntimeBiasAntiMonopolySignal

RUNTIME_BIAS_PRESSURE_CANDIDATE_7_4_VERSION = "RUNTIME-BIAS-PRESSURE-CANDIDATE-7.4"
RUNTIME_BIAS_PRESSURE_CANDIDATE_7_4_SOURCE_VERSION = "RUNTIME-BIAS-ANTI-MONOPOLY-GUARD-7.3"

PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE = "memory_activation_light_pressure"


@dataclass(frozen=True)
class RuntimeBiasPressureSignal:
    """Signal that can be compressed into a controlled pressure candidate."""

    signal_id: str
    source_anti_monopoly_view_id: str
    source_memory_bias_allowed: bool
    source_monopoly_risk_detected: bool
    pressure_kind: str
    pressure_strength: float
    pressure_cap: float
    pressure_within_cap: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    memory_bias_blocks_current_frame: bool
    memory_bias_forces_next_frame: bool
    signal_ready: bool


@dataclass(frozen=True)
class RuntimeBiasPressureCandidate:
    """Light pressure candidate for later next-decision influence."""

    candidate_id: str
    pressure_kind: str
    source_signal_id: str
    pressure_strength: float
    pressure_cap: float
    pressure_within_cap: bool
    next_decision_influence_allowed: bool = False
    collapse_candidate_created: bool = False
    regroup_candidate_created: bool = False
    suppression_applied: bool = False
    runtime_decision_changed: bool = False
    runtime_execution_started: bool = False
    memory_write_performed: bool = False
    output_created: bool = False
    candidate_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasPressureGuard:
    """Guard that keeps pressure candidate read-only and non-executing."""

    guard_id: str
    source_candidate_id: str
    source_anti_monopoly_guard_ready: bool
    pressure_candidate_ready: bool
    pressure_within_cap: bool
    next_decision_influence_allowed: bool = False
    collapse_candidate_created: bool = False
    regroup_candidate_created: bool = False
    suppression_applied: bool = False
    runtime_decision_changed: bool = False
    runtime_execution_started: bool = False
    memory_write_performed: bool = False
    output_created: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasPressureCandidateView:
    """View exposing controlled pressure candidate for later 8.x stages."""

    view_id: str
    source_guard_id: str
    source_candidate_id: str
    pressure_kind: str
    pressure_strength: float
    pressure_cap: float
    pressure_within_cap: bool
    memory_bias_allowed_to_remain: bool
    monopoly_risk_detected: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    memory_bias_blocks_current_frame: bool
    memory_bias_forces_next_frame: bool
    pressure_candidate_ready: bool
    next_decision_influence_allowed: bool
    collapse_candidate_created: bool
    regroup_candidate_created: bool
    suppression_applied: bool
    runtime_decision_changed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    pressure_candidate_view_ready: bool = True


def build_runtime_bias_pressure_signal(
    anti_monopoly_signal: RuntimeBiasAntiMonopolySignal,
    anti_monopoly_view: RuntimeBiasAntiMonopolyView,
    signal_id: str = "runtime_bias_pressure_candidate_7_4:signal",
) -> RuntimeBiasPressureSignal:
    """Build a light pressure signal from passed anti-monopoly state."""

    pressure_within_cap = bool(
        0.0 < anti_monopoly_signal.adoption_strength <= anti_monopoly_signal.adoption_cap
        and anti_monopoly_signal.memory_activation_within_budget
    )
    signal_ready = bool(
        anti_monopoly_view.anti_monopoly_guard_ready
        and anti_monopoly_view.memory_bias_allowed_to_remain
        and not anti_monopoly_view.monopoly_risk_detected
        and pressure_within_cap
        and anti_monopoly_view.current_frame_participation_preserved
        and anti_monopoly_view.competition_loop_preserved
        and not anti_monopoly_view.memory_bias_blocks_current_frame
        and not anti_monopoly_view.memory_bias_forces_next_frame
    )
    return RuntimeBiasPressureSignal(
        signal_id=signal_id,
        source_anti_monopoly_view_id=anti_monopoly_view.view_id,
        source_memory_bias_allowed=anti_monopoly_view.memory_bias_allowed_to_remain,
        source_monopoly_risk_detected=anti_monopoly_view.monopoly_risk_detected,
        pressure_kind=PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE,
        pressure_strength=anti_monopoly_signal.adoption_strength,
        pressure_cap=anti_monopoly_signal.adoption_cap,
        pressure_within_cap=pressure_within_cap,
        current_frame_participation_preserved=anti_monopoly_view.current_frame_participation_preserved,
        competition_loop_preserved=anti_monopoly_view.competition_loop_preserved,
        memory_bias_blocks_current_frame=anti_monopoly_view.memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=anti_monopoly_view.memory_bias_forces_next_frame,
        signal_ready=signal_ready,
    )


def build_runtime_bias_pressure_candidate(
    signal: RuntimeBiasPressureSignal,
    candidate_id: str = "runtime_bias_pressure_candidate_7_4:candidate",
) -> RuntimeBiasPressureCandidate:
    """Build a read-only pressure candidate for later stages."""

    candidate_ready = bool(
        signal.signal_ready
        and signal.pressure_kind == PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE
        and signal.pressure_within_cap
        and signal.current_frame_participation_preserved
        and signal.competition_loop_preserved
        and not signal.memory_bias_blocks_current_frame
        and not signal.memory_bias_forces_next_frame
    )
    return RuntimeBiasPressureCandidate(
        candidate_id=candidate_id,
        pressure_kind=signal.pressure_kind,
        source_signal_id=signal.signal_id,
        pressure_strength=signal.pressure_strength,
        pressure_cap=signal.pressure_cap,
        pressure_within_cap=signal.pressure_within_cap,
        next_decision_influence_allowed=False,
        collapse_candidate_created=False,
        regroup_candidate_created=False,
        suppression_applied=False,
        runtime_decision_changed=False,
        runtime_execution_started=False,
        memory_write_performed=False,
        output_created=False,
        candidate_ready=candidate_ready,
    )


def build_runtime_bias_pressure_guard(
    anti_monopoly_view: RuntimeBiasAntiMonopolyView,
    candidate: RuntimeBiasPressureCandidate,
    guard_id: str = "runtime_bias_pressure_candidate_7_4:guard",
) -> RuntimeBiasPressureGuard:
    """Guard pressure candidate from becoming a decision influence in 7.4."""

    guard_passed = bool(
        anti_monopoly_view.anti_monopoly_guard_ready
        and candidate.candidate_ready
        and candidate.pressure_within_cap
        and not candidate.next_decision_influence_allowed
        and not candidate.collapse_candidate_created
        and not candidate.regroup_candidate_created
        and not candidate.suppression_applied
        and not candidate.runtime_decision_changed
        and not candidate.runtime_execution_started
        and not candidate.memory_write_performed
        and not candidate.output_created
    )
    return RuntimeBiasPressureGuard(
        guard_id=guard_id,
        source_candidate_id=candidate.candidate_id,
        source_anti_monopoly_guard_ready=anti_monopoly_view.anti_monopoly_guard_ready,
        pressure_candidate_ready=candidate.candidate_ready,
        pressure_within_cap=candidate.pressure_within_cap,
        next_decision_influence_allowed=False,
        collapse_candidate_created=False,
        regroup_candidate_created=False,
        suppression_applied=False,
        runtime_decision_changed=False,
        runtime_execution_started=False,
        memory_write_performed=False,
        output_created=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_pressure_candidate_view(
    anti_monopoly_view: RuntimeBiasAntiMonopolyView,
    candidate: RuntimeBiasPressureCandidate,
    guard: RuntimeBiasPressureGuard,
    view_id: str = "runtime_bias_pressure_candidate_7_4:view",
) -> RuntimeBiasPressureCandidateView:
    """Build the pressure candidate view for later next-decision stages."""

    pressure_candidate_view_ready = bool(
        guard.guard_passed
        and candidate.candidate_ready
        and candidate.pressure_within_cap
        and anti_monopoly_view.memory_bias_allowed_to_remain
        and not anti_monopoly_view.monopoly_risk_detected
        and anti_monopoly_view.current_frame_participation_preserved
        and anti_monopoly_view.competition_loop_preserved
        and not anti_monopoly_view.memory_bias_blocks_current_frame
        and not anti_monopoly_view.memory_bias_forces_next_frame
        and not guard.next_decision_influence_allowed
        and not guard.collapse_candidate_created
        and not guard.regroup_candidate_created
        and not guard.suppression_applied
        and not guard.runtime_decision_changed
        and not guard.runtime_execution_started
        and not guard.memory_write_performed
        and not guard.output_created
        and not anti_monopoly_view.corpus_loaded
        and not anti_monopoly_view.vector_connected
        and not anti_monopoly_view.frontend_started
    )
    return RuntimeBiasPressureCandidateView(
        view_id=view_id,
        source_guard_id=guard.guard_id,
        source_candidate_id=candidate.candidate_id,
        pressure_kind=candidate.pressure_kind,
        pressure_strength=candidate.pressure_strength,
        pressure_cap=candidate.pressure_cap,
        pressure_within_cap=candidate.pressure_within_cap,
        memory_bias_allowed_to_remain=anti_monopoly_view.memory_bias_allowed_to_remain,
        monopoly_risk_detected=anti_monopoly_view.monopoly_risk_detected,
        current_frame_participation_preserved=anti_monopoly_view.current_frame_participation_preserved,
        competition_loop_preserved=anti_monopoly_view.competition_loop_preserved,
        memory_bias_blocks_current_frame=anti_monopoly_view.memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=anti_monopoly_view.memory_bias_forces_next_frame,
        pressure_candidate_ready=candidate.candidate_ready,
        next_decision_influence_allowed=guard.next_decision_influence_allowed,
        collapse_candidate_created=guard.collapse_candidate_created,
        regroup_candidate_created=guard.regroup_candidate_created,
        suppression_applied=guard.suppression_applied,
        runtime_decision_changed=guard.runtime_decision_changed,
        runtime_execution_started=guard.runtime_execution_started,
        memory_write_performed=guard.memory_write_performed,
        output_created=guard.output_created,
        corpus_loaded=anti_monopoly_view.corpus_loaded,
        vector_connected=anti_monopoly_view.vector_connected,
        frontend_started=anti_monopoly_view.frontend_started,
        pressure_candidate_view_ready=pressure_candidate_view_ready,
    )


__all__ = [
    "PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE",
    "RUNTIME_BIAS_PRESSURE_CANDIDATE_7_4_SOURCE_VERSION",
    "RUNTIME_BIAS_PRESSURE_CANDIDATE_7_4_VERSION",
    "RuntimeBiasPressureCandidate",
    "RuntimeBiasPressureCandidateView",
    "RuntimeBiasPressureGuard",
    "RuntimeBiasPressureSignal",
    "build_runtime_bias_pressure_candidate",
    "build_runtime_bias_pressure_candidate_view",
    "build_runtime_bias_pressure_guard",
    "build_runtime_bias_pressure_signal",
]
