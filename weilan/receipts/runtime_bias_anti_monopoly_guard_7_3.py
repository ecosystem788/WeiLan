"""Receipt for RUNTIME-BIAS-ANTI-MONOPOLY-GUARD-7.3."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.runtime_bias_adoption_trace_7_2 import build_runtime_bias_adoption_trace_7_2_sample
from weilan.runtime.bias_anti_monopoly import (
    RUNTIME_BIAS_ANTI_MONOPOLY_GUARD_7_3_SOURCE_VERSION,
    RUNTIME_BIAS_ANTI_MONOPOLY_GUARD_7_3_VERSION,
    build_runtime_bias_anti_monopoly_guard,
    build_runtime_bias_anti_monopoly_signal,
    build_runtime_bias_anti_monopoly_view,
)


@dataclass(frozen=True)
class RuntimeBiasAntiMonopolyGuard73Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_adoption_trace_7_2_ready: bool
    anti_monopoly_trace_input_ready: bool
    anti_monopoly_judgment_allowed: bool
    memory_bias_promoted: bool
    adoption_strength: float
    adoption_cap: float
    monopoly_pressure: float
    monopoly_threshold: float
    memory_activation_within_budget: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    memory_bias_blocks_current_frame: bool
    memory_bias_forces_next_frame: bool
    repeated_promotion_detected: bool
    old_attractor_monopoly_detected: bool
    monopoly_risk_detected: bool
    memory_bias_allowed_to_remain: bool
    anti_monopoly_guard_passed: bool
    suppression_applied: bool
    collapse_candidate_created: bool
    regroup_candidate_created: bool
    runtime_decision_changed: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_bias_anti_monopoly_guard_7_3_ready: bool
    close_mode: str


def build_runtime_bias_anti_monopoly_guard_7_3_sample() -> Dict[str, object]:
    """Build the real 7.3 anti-monopoly guard object bundle."""

    sample = build_runtime_bias_adoption_trace_7_2_sample()
    adoption_trace = sample["runtime_bias_adoption_trace"]
    trace_view = sample["runtime_bias_adoption_trace_view"]

    signal = build_runtime_bias_anti_monopoly_signal(
        adoption_trace=adoption_trace,
        trace_view=trace_view,
    )
    guard = build_runtime_bias_anti_monopoly_guard(
        signal=signal,
        adoption_trace=adoption_trace,
    )
    view = build_runtime_bias_anti_monopoly_view(
        signal=signal,
        guard=guard,
        adoption_trace=adoption_trace,
        trace_view=trace_view,
    )

    sample.update({
        "runtime_bias_anti_monopoly_signal": signal,
        "runtime_bias_anti_monopoly_guard": guard,
        "runtime_bias_anti_monopoly_view": view,
    })
    return sample


def generate_runtime_bias_anti_monopoly_guard_7_3_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-BIAS-ANTI-MONOPOLY-GUARD-7.3 receipt."""

    sample = build_runtime_bias_anti_monopoly_guard_7_3_sample()
    adoption_trace = sample["runtime_bias_adoption_trace"]
    trace_view = sample["runtime_bias_adoption_trace_view"]
    signal = sample["runtime_bias_anti_monopoly_signal"]
    guard = sample["runtime_bias_anti_monopoly_guard"]
    view = sample["runtime_bias_anti_monopoly_view"]

    source_ready = bool(
        adoption_trace.trace_ready
        and trace_view.trace_view_ready
        and trace_view.anti_monopoly_trace_input_ready
        and not adoption_trace.runtime_decision_changed
        and not adoption_trace.decision_override_allowed
        and not adoption_trace.guard_override_allowed
        and not adoption_trace.runtime_execution_started
    )

    ready = all((
        source_ready,
        trace_view.anti_monopoly_trace_input_ready,
        guard.anti_monopoly_judgment_allowed,
        signal.signal_ready,
        signal.memory_bias_promoted,
        signal.memory_activation_within_budget,
        signal.current_frame_participation_preserved,
        signal.competition_loop_preserved,
        not signal.memory_bias_blocks_current_frame,
        not signal.memory_bias_forces_next_frame,
        not signal.repeated_promotion_detected,
        not signal.old_attractor_monopoly_detected,
        not guard.monopoly_risk_detected,
        guard.memory_bias_allowed_to_remain,
        guard.guard_passed,
        view.anti_monopoly_guard_ready,
        not guard.suppression_applied,
        not guard.collapse_candidate_created,
        not guard.regroup_candidate_created,
        not guard.runtime_decision_changed,
        not guard.decision_override_allowed,
        not guard.guard_override_allowed,
        not guard.runtime_execution_started,
        not guard.memory_write_performed,
        not guard.output_created,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.frontend_started,
    ))

    return asdict(RuntimeBiasAntiMonopolyGuard73Receipt(
        current_version=RUNTIME_BIAS_ANTI_MONOPOLY_GUARD_7_3_VERSION,
        source_version=RUNTIME_BIAS_ANTI_MONOPOLY_GUARD_7_3_SOURCE_VERSION,
        source_runtime_bias_adoption_trace_7_2_ready=source_ready,
        anti_monopoly_trace_input_ready=trace_view.anti_monopoly_trace_input_ready,
        anti_monopoly_judgment_allowed=guard.anti_monopoly_judgment_allowed,
        memory_bias_promoted=signal.memory_bias_promoted,
        adoption_strength=signal.adoption_strength,
        adoption_cap=signal.adoption_cap,
        monopoly_pressure=signal.monopoly_pressure,
        monopoly_threshold=signal.monopoly_threshold,
        memory_activation_within_budget=signal.memory_activation_within_budget,
        current_frame_participation_preserved=signal.current_frame_participation_preserved,
        competition_loop_preserved=signal.competition_loop_preserved,
        memory_bias_blocks_current_frame=signal.memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=signal.memory_bias_forces_next_frame,
        repeated_promotion_detected=signal.repeated_promotion_detected,
        old_attractor_monopoly_detected=signal.old_attractor_monopoly_detected,
        monopoly_risk_detected=guard.monopoly_risk_detected,
        memory_bias_allowed_to_remain=guard.memory_bias_allowed_to_remain,
        anti_monopoly_guard_passed=guard.guard_passed,
        suppression_applied=guard.suppression_applied,
        collapse_candidate_created=guard.collapse_candidate_created,
        regroup_candidate_created=guard.regroup_candidate_created,
        runtime_decision_changed=guard.runtime_decision_changed,
        decision_override_allowed=guard.decision_override_allowed,
        guard_override_allowed=guard.guard_override_allowed,
        runtime_execution_started=guard.runtime_execution_started,
        memory_write_performed=guard.memory_write_performed,
        output_created=guard.output_created,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        frontend_started=view.frontend_started,
        runtime_bias_anti_monopoly_guard_7_3_ready=ready,
        close_mode="memory_activation_light_bias_anti_monopoly_guard_only_no_suppression",
    ))


def main() -> None:
    receipt = generate_runtime_bias_anti_monopoly_guard_7_3_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS ANTI MONOPOLY GUARD 7.3 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_anti_monopoly_guard_7_3_ready"]:
        print("RUNTIME-BIAS-ANTI-MONOPOLY-GUARD-7.3 PASSED")
    else:
        print("RUNTIME-BIAS-ANTI-MONOPOLY-GUARD-7.3 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
