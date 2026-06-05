"""WeiLan runtime bias anti-monopoly guard layer.

RUNTIME-BIAS-ANTI-MONOPOLY-GUARD-7.3 judges whether memory activation remains
a light frame-local bias. It does not suppress memory, create collapse/regroup
candidates, change RuntimeDecision, start execution, or write memory.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.runtime.bias_adoption_trace import RuntimeBiasAdoptionTraceView, RuntimeBiasAdoptionTrace

RUNTIME_BIAS_ANTI_MONOPOLY_GUARD_7_3_VERSION = "RUNTIME-BIAS-ANTI-MONOPOLY-GUARD-7.3"
RUNTIME_BIAS_ANTI_MONOPOLY_GUARD_7_3_SOURCE_VERSION = "RUNTIME-BIAS-ADOPTION-TRACE-7.2"


@dataclass(frozen=True)
class RuntimeBiasAntiMonopolySignal:
    """Signal for judging memory-bias monopoly risk."""

    signal_id: str
    source_trace_id: str
    memory_bias_promoted: bool
    adoption_strength: float
    adoption_cap: float
    monopoly_pressure: float
    monopoly_threshold: float
    current_frame_participation_preserved: bool
    memory_activation_within_budget: bool
    competition_loop_preserved: bool
    memory_bias_blocks_current_frame: bool
    memory_bias_forces_next_frame: bool
    old_attractor_monopoly_detected: bool
    repeated_promotion_detected: bool
    repeated_promotion_count: int
    signal_ready: bool


@dataclass(frozen=True)
class RuntimeBiasAntiMonopolyGuard:
    """Guard that judges risk without applying punishment or transition."""

    guard_id: str
    source_signal_id: str
    anti_monopoly_judgment_allowed: bool
    monopoly_risk_detected: bool
    memory_bias_allowed_to_remain: bool
    suppression_applied: bool = False
    collapse_candidate_created: bool = False
    regroup_candidate_created: bool = False
    runtime_decision_changed: bool = False
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    memory_write_performed: bool = False
    output_created: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasAntiMonopolyView:
    """Anti-monopoly result view for later pressure/collapse stages."""

    view_id: str
    source_guard_id: str
    source_trace_id: str
    monopoly_pressure: float
    monopoly_threshold: float
    monopoly_risk_detected: bool
    memory_bias_allowed_to_remain: bool
    current_frame_participation_preserved: bool
    memory_activation_within_budget: bool
    competition_loop_preserved: bool
    memory_bias_blocks_current_frame: bool
    memory_bias_forces_next_frame: bool
    old_attractor_monopoly_detected: bool
    suppression_applied: bool
    collapse_candidate_created: bool
    regroup_candidate_created: bool
    runtime_decision_changed: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    anti_monopoly_guard_ready: bool = True


def build_runtime_bias_anti_monopoly_signal(
    adoption_trace: RuntimeBiasAdoptionTrace,
    trace_view: RuntimeBiasAdoptionTraceView,
    previous_adoption_traces: Tuple[RuntimeBiasAdoptionTrace, ...] = (),
    signal_id: str = "runtime_bias_anti_monopoly_guard_7_3:signal",
    monopoly_threshold: float = 0.8,
    repeated_promotion_threshold: int = 2,
) -> RuntimeBiasAntiMonopolySignal:
    """Build a frame-aware anti-monopoly signal from 7.2 trace."""

    monopoly_pressure = (
        adoption_trace.adoption_strength / adoption_trace.adoption_cap
        if adoption_trace.adoption_cap > 0.0
        else 1.0
    )
    memory_activation_within_budget = bool(
        adoption_trace.adoption_strength_within_cap
        and monopoly_pressure < monopoly_threshold
    )
    current_frame_participation_preserved = bool(
        trace_view.baseline_candidate_traced
        and trace_view.adopted_ordering_traced
        and not adoption_trace.runtime_decision_changed
    )
    competition_loop_preserved = bool(
        trace_view.anti_monopoly_trace_input_ready
        and not adoption_trace.decision_override_allowed
        and not adoption_trace.guard_override_allowed
        and not adoption_trace.runtime_execution_started
    )
    memory_bias_blocks_current_frame = bool(
        not current_frame_participation_preserved
        or adoption_trace.decision_override_allowed
    )
    memory_bias_forces_next_frame = bool(
        adoption_trace.runtime_decision_changed
        or adoption_trace.runtime_execution_started
    )
    repeated_promotion_count = int(bool(adoption_trace.memory_bias_promoted))
    repeated_promotion_count += sum(
        1
        for previous_trace in previous_adoption_traces
        if previous_trace.memory_bias_promoted
        and previous_trace.memory_bias_candidate_id == adoption_trace.memory_bias_candidate_id
    )
    repeated_promotion_detected = bool(
        adoption_trace.memory_bias_promoted
        and repeated_promotion_count >= max(int(repeated_promotion_threshold), 2)
    )
    old_attractor_monopoly_detected = bool(
        monopoly_pressure >= monopoly_threshold
        or memory_bias_blocks_current_frame
        or memory_bias_forces_next_frame
        or repeated_promotion_detected
    )
    signal_ready = bool(
        adoption_trace.trace_ready
        and trace_view.trace_view_ready
        and trace_view.anti_monopoly_trace_input_ready
    )

    return RuntimeBiasAntiMonopolySignal(
        signal_id=signal_id,
        source_trace_id=adoption_trace.trace_id,
        memory_bias_promoted=adoption_trace.memory_bias_promoted,
        adoption_strength=adoption_trace.adoption_strength,
        adoption_cap=adoption_trace.adoption_cap,
        monopoly_pressure=monopoly_pressure,
        monopoly_threshold=monopoly_threshold,
        current_frame_participation_preserved=current_frame_participation_preserved,
        memory_activation_within_budget=memory_activation_within_budget,
        competition_loop_preserved=competition_loop_preserved,
        memory_bias_blocks_current_frame=memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=memory_bias_forces_next_frame,
        old_attractor_monopoly_detected=old_attractor_monopoly_detected,
        repeated_promotion_detected=repeated_promotion_detected,
        repeated_promotion_count=repeated_promotion_count,
        signal_ready=signal_ready,
    )


def build_runtime_bias_anti_monopoly_guard(
    signal: RuntimeBiasAntiMonopolySignal,
    adoption_trace: RuntimeBiasAdoptionTrace,
    guard_id: str = "runtime_bias_anti_monopoly_guard_7_3:guard",
) -> RuntimeBiasAntiMonopolyGuard:
    """Judge monopoly risk without applying suppression/collapse/regroup."""

    monopoly_risk_detected = bool(signal.old_attractor_monopoly_detected)
    memory_bias_allowed_to_remain = bool(
        signal.signal_ready
        and signal.memory_bias_promoted
        and signal.memory_activation_within_budget
        and signal.current_frame_participation_preserved
        and signal.competition_loop_preserved
        and not monopoly_risk_detected
    )
    guard_passed = bool(
        signal.signal_ready
        and not monopoly_risk_detected
        and memory_bias_allowed_to_remain
        and not adoption_trace.runtime_decision_changed
        and not adoption_trace.decision_override_allowed
        and not adoption_trace.guard_override_allowed
        and not adoption_trace.runtime_execution_started
        and not adoption_trace.memory_write_performed
        and not adoption_trace.output_created
    )

    return RuntimeBiasAntiMonopolyGuard(
        guard_id=guard_id,
        source_signal_id=signal.signal_id,
        anti_monopoly_judgment_allowed=True,
        monopoly_risk_detected=monopoly_risk_detected,
        memory_bias_allowed_to_remain=memory_bias_allowed_to_remain,
        suppression_applied=False,
        collapse_candidate_created=False,
        regroup_candidate_created=False,
        runtime_decision_changed=False,
        decision_override_allowed=False,
        guard_override_allowed=False,
        runtime_execution_started=False,
        memory_write_performed=False,
        output_created=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_anti_monopoly_view(
    signal: RuntimeBiasAntiMonopolySignal,
    guard: RuntimeBiasAntiMonopolyGuard,
    adoption_trace: RuntimeBiasAdoptionTrace,
    trace_view: RuntimeBiasAdoptionTraceView,
    view_id: str = "runtime_bias_anti_monopoly_guard_7_3:view",
) -> RuntimeBiasAntiMonopolyView:
    """Build anti-monopoly guard view."""

    anti_monopoly_guard_ready = bool(
        guard.guard_passed
        and guard.anti_monopoly_judgment_allowed
        and not guard.monopoly_risk_detected
        and guard.memory_bias_allowed_to_remain
        and signal.current_frame_participation_preserved
        and signal.memory_activation_within_budget
        and signal.competition_loop_preserved
        and not signal.memory_bias_blocks_current_frame
        and not signal.memory_bias_forces_next_frame
        and not signal.old_attractor_monopoly_detected
        and not guard.suppression_applied
        and not guard.collapse_candidate_created
        and not guard.regroup_candidate_created
        and not adoption_trace.runtime_decision_changed
        and not adoption_trace.decision_override_allowed
        and not adoption_trace.guard_override_allowed
        and not adoption_trace.runtime_execution_started
        and not adoption_trace.memory_write_performed
        and not adoption_trace.output_created
        and not trace_view.corpus_loaded
        and not trace_view.vector_connected
        and not trace_view.frontend_started
    )

    return RuntimeBiasAntiMonopolyView(
        view_id=view_id,
        source_guard_id=guard.guard_id,
        source_trace_id=adoption_trace.trace_id,
        monopoly_pressure=signal.monopoly_pressure,
        monopoly_threshold=signal.monopoly_threshold,
        monopoly_risk_detected=guard.monopoly_risk_detected,
        memory_bias_allowed_to_remain=guard.memory_bias_allowed_to_remain,
        current_frame_participation_preserved=signal.current_frame_participation_preserved,
        memory_activation_within_budget=signal.memory_activation_within_budget,
        competition_loop_preserved=signal.competition_loop_preserved,
        memory_bias_blocks_current_frame=signal.memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=signal.memory_bias_forces_next_frame,
        old_attractor_monopoly_detected=signal.old_attractor_monopoly_detected,
        suppression_applied=guard.suppression_applied,
        collapse_candidate_created=guard.collapse_candidate_created,
        regroup_candidate_created=guard.regroup_candidate_created,
        runtime_decision_changed=guard.runtime_decision_changed,
        decision_override_allowed=guard.decision_override_allowed,
        guard_override_allowed=guard.guard_override_allowed,
        runtime_execution_started=guard.runtime_execution_started,
        memory_write_performed=guard.memory_write_performed,
        output_created=guard.output_created,
        corpus_loaded=trace_view.corpus_loaded,
        vector_connected=trace_view.vector_connected,
        frontend_started=trace_view.frontend_started,
        anti_monopoly_guard_ready=anti_monopoly_guard_ready,
    )


__all__ = [
    "RUNTIME_BIAS_ANTI_MONOPOLY_GUARD_7_3_SOURCE_VERSION",
    "RUNTIME_BIAS_ANTI_MONOPOLY_GUARD_7_3_VERSION",
    "RuntimeBiasAntiMonopolyGuard",
    "RuntimeBiasAntiMonopolySignal",
    "RuntimeBiasAntiMonopolyView",
    "build_runtime_bias_anti_monopoly_guard",
    "build_runtime_bias_anti_monopoly_signal",
    "build_runtime_bias_anti_monopoly_view",
]
