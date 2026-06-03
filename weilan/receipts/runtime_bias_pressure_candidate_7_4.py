"""Receipt for RUNTIME-BIAS-PRESSURE-CANDIDATE-7.4."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.runtime_bias_anti_monopoly_guard_7_3 import build_runtime_bias_anti_monopoly_guard_7_3_sample
from weilan.runtime.bias_pressure_candidate import (
    PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE,
    RUNTIME_BIAS_PRESSURE_CANDIDATE_7_4_SOURCE_VERSION,
    RUNTIME_BIAS_PRESSURE_CANDIDATE_7_4_VERSION,
    build_runtime_bias_pressure_candidate,
    build_runtime_bias_pressure_candidate_view,
    build_runtime_bias_pressure_guard,
    build_runtime_bias_pressure_signal,
)


@dataclass(frozen=True)
class RuntimeBiasPressureCandidate74Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_anti_monopoly_guard_7_3_ready: bool
    anti_monopoly_guard_passed: bool
    monopoly_risk_detected: bool
    memory_bias_allowed_to_remain: bool
    pressure_signal_ready: bool
    pressure_candidate_ready: bool
    pressure_candidate_view_ready: bool
    pressure_kind: str
    pressure_strength: float
    pressure_cap: float
    pressure_within_cap: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    memory_bias_blocks_current_frame: bool
    memory_bias_forces_next_frame: bool
    next_decision_influence_allowed: bool
    suppression_applied: bool
    collapse_candidate_created: bool
    regroup_candidate_created: bool
    runtime_decision_changed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_bias_pressure_candidate_7_4_ready: bool
    close_mode: str


def build_runtime_bias_pressure_candidate_7_4_sample() -> Dict[str, object]:
    """Build the real 7.4 pressure candidate object bundle."""

    sample = build_runtime_bias_anti_monopoly_guard_7_3_sample()
    anti_monopoly_signal = sample["runtime_bias_anti_monopoly_signal"]
    anti_monopoly_view = sample["runtime_bias_anti_monopoly_view"]

    pressure_signal = build_runtime_bias_pressure_signal(
        anti_monopoly_signal=anti_monopoly_signal,
        anti_monopoly_view=anti_monopoly_view,
    )
    pressure_candidate = build_runtime_bias_pressure_candidate(
        signal=pressure_signal,
    )
    pressure_guard = build_runtime_bias_pressure_guard(
        anti_monopoly_view=anti_monopoly_view,
        candidate=pressure_candidate,
    )
    pressure_view = build_runtime_bias_pressure_candidate_view(
        anti_monopoly_view=anti_monopoly_view,
        candidate=pressure_candidate,
        guard=pressure_guard,
    )

    sample.update({
        "runtime_bias_pressure_signal": pressure_signal,
        "runtime_bias_pressure_candidate": pressure_candidate,
        "runtime_bias_pressure_guard": pressure_guard,
        "runtime_bias_pressure_candidate_view": pressure_view,
    })
    return sample


def generate_runtime_bias_pressure_candidate_7_4_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-BIAS-PRESSURE-CANDIDATE-7.4 receipt."""

    sample = build_runtime_bias_pressure_candidate_7_4_sample()
    anti_monopoly_signal = sample["runtime_bias_anti_monopoly_signal"]
    anti_monopoly_guard = sample["runtime_bias_anti_monopoly_guard"]
    anti_monopoly_view = sample["runtime_bias_anti_monopoly_view"]
    pressure_signal = sample["runtime_bias_pressure_signal"]
    pressure_candidate = sample["runtime_bias_pressure_candidate"]
    pressure_guard = sample["runtime_bias_pressure_guard"]
    pressure_view = sample["runtime_bias_pressure_candidate_view"]

    source_ready = bool(
        anti_monopoly_guard.guard_passed
        and anti_monopoly_view.anti_monopoly_guard_ready
        and anti_monopoly_guard.memory_bias_allowed_to_remain
        and not anti_monopoly_guard.monopoly_risk_detected
        and not anti_monopoly_guard.runtime_decision_changed
        and not anti_monopoly_guard.runtime_execution_started
    )

    ready = all((
        source_ready,
        anti_monopoly_guard.guard_passed,
        not anti_monopoly_guard.monopoly_risk_detected,
        anti_monopoly_guard.memory_bias_allowed_to_remain,
        pressure_signal.signal_ready,
        pressure_candidate.candidate_ready,
        pressure_guard.guard_passed,
        pressure_view.pressure_candidate_view_ready,
        pressure_candidate.pressure_kind == PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE,
        pressure_candidate.pressure_strength == anti_monopoly_signal.adoption_strength,
        pressure_candidate.pressure_cap == anti_monopoly_signal.adoption_cap,
        pressure_candidate.pressure_within_cap,
        pressure_view.current_frame_participation_preserved,
        pressure_view.competition_loop_preserved,
        not pressure_view.memory_bias_blocks_current_frame,
        not pressure_view.memory_bias_forces_next_frame,
        not pressure_view.next_decision_influence_allowed,
        not pressure_view.suppression_applied,
        not pressure_view.collapse_candidate_created,
        not pressure_view.regroup_candidate_created,
        not pressure_view.runtime_decision_changed,
        not pressure_view.runtime_execution_started,
        not pressure_view.memory_write_performed,
        not pressure_view.output_created,
        not pressure_view.corpus_loaded,
        not pressure_view.vector_connected,
        not pressure_view.frontend_started,
    ))

    return asdict(RuntimeBiasPressureCandidate74Receipt(
        current_version=RUNTIME_BIAS_PRESSURE_CANDIDATE_7_4_VERSION,
        source_version=RUNTIME_BIAS_PRESSURE_CANDIDATE_7_4_SOURCE_VERSION,
        source_runtime_bias_anti_monopoly_guard_7_3_ready=source_ready,
        anti_monopoly_guard_passed=anti_monopoly_guard.guard_passed,
        monopoly_risk_detected=anti_monopoly_guard.monopoly_risk_detected,
        memory_bias_allowed_to_remain=anti_monopoly_guard.memory_bias_allowed_to_remain,
        pressure_signal_ready=pressure_signal.signal_ready,
        pressure_candidate_ready=pressure_candidate.candidate_ready,
        pressure_candidate_view_ready=pressure_view.pressure_candidate_view_ready,
        pressure_kind=pressure_candidate.pressure_kind,
        pressure_strength=pressure_candidate.pressure_strength,
        pressure_cap=pressure_candidate.pressure_cap,
        pressure_within_cap=pressure_candidate.pressure_within_cap,
        current_frame_participation_preserved=pressure_view.current_frame_participation_preserved,
        competition_loop_preserved=pressure_view.competition_loop_preserved,
        memory_bias_blocks_current_frame=pressure_view.memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=pressure_view.memory_bias_forces_next_frame,
        next_decision_influence_allowed=pressure_view.next_decision_influence_allowed,
        suppression_applied=pressure_view.suppression_applied,
        collapse_candidate_created=pressure_view.collapse_candidate_created,
        regroup_candidate_created=pressure_view.regroup_candidate_created,
        runtime_decision_changed=pressure_view.runtime_decision_changed,
        runtime_execution_started=pressure_view.runtime_execution_started,
        memory_write_performed=pressure_view.memory_write_performed,
        output_created=pressure_view.output_created,
        corpus_loaded=pressure_view.corpus_loaded,
        vector_connected=pressure_view.vector_connected,
        frontend_started=pressure_view.frontend_started,
        runtime_bias_pressure_candidate_7_4_ready=ready,
        close_mode="memory_activation_light_pressure_candidate_only_no_next_decision_influence",
    ))


def main() -> None:
    receipt = generate_runtime_bias_pressure_candidate_7_4_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS PRESSURE CANDIDATE 7.4 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_pressure_candidate_7_4_ready"]:
        print("RUNTIME-BIAS-PRESSURE-CANDIDATE-7.4 PASSED")
    else:
        print("RUNTIME-BIAS-PRESSURE-CANDIDATE-7.4 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
