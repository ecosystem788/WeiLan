"""Receipt for RUNTIME-BIAS-MULTI-CYCLE-DRY-RUN-7.5."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.runtime_bias_pressure_candidate_7_4 import build_runtime_bias_pressure_candidate_7_4_sample
from weilan.runtime.bias_multi_cycle_dry_run import (
    RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_SOURCE_VERSION,
    RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_VERSION,
    build_runtime_bias_dry_cycle_handoff,
    build_runtime_bias_dry_cycle_read_view,
    build_runtime_bias_multi_cycle_dry_run_view,
    build_runtime_bias_multi_cycle_guard,
)
from weilan.runtime.bias_pressure_candidate import PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE


@dataclass(frozen=True)
class RuntimeBiasMultiCycleDryRun75Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_pressure_candidate_7_4_ready: bool
    pressure_candidate_ready: bool
    pressure_kind: str
    pressure_within_cap: bool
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
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_bias_multi_cycle_dry_run_7_5_ready: bool
    close_mode: str


def build_runtime_bias_multi_cycle_dry_run_7_5_sample() -> Dict[str, object]:
    """Build the real 7.5 multi-cycle dry-run object bundle."""

    sample = build_runtime_bias_pressure_candidate_7_4_sample()
    pressure_view = sample["runtime_bias_pressure_candidate_view"]

    handoff = build_runtime_bias_dry_cycle_handoff(pressure_view=pressure_view)
    read_view = build_runtime_bias_dry_cycle_read_view(handoff=handoff)
    guard = build_runtime_bias_multi_cycle_guard(
        pressure_view=pressure_view,
        handoff=handoff,
        read_view=read_view,
    )
    dry_run_view = build_runtime_bias_multi_cycle_dry_run_view(
        pressure_view=pressure_view,
        handoff=handoff,
        read_view=read_view,
        guard=guard,
    )

    sample.update({
        "runtime_bias_dry_cycle_handoff": handoff,
        "runtime_bias_dry_cycle_read_view": read_view,
        "runtime_bias_multi_cycle_guard": guard,
        "runtime_bias_multi_cycle_dry_run_view": dry_run_view,
    })
    return sample


def generate_runtime_bias_multi_cycle_dry_run_7_5_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-BIAS-MULTI-CYCLE-DRY-RUN-7.5 receipt."""

    sample = build_runtime_bias_multi_cycle_dry_run_7_5_sample()
    pressure_view = sample["runtime_bias_pressure_candidate_view"]
    handoff = sample["runtime_bias_dry_cycle_handoff"]
    read_view = sample["runtime_bias_dry_cycle_read_view"]
    guard = sample["runtime_bias_multi_cycle_guard"]
    dry_run_view = sample["runtime_bias_multi_cycle_dry_run_view"]

    source_ready = bool(
        pressure_view.pressure_candidate_view_ready
        and pressure_view.pressure_candidate_ready
        and pressure_view.pressure_kind == PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE
        and pressure_view.pressure_within_cap
        and not pressure_view.next_decision_influence_allowed
        and not pressure_view.runtime_decision_changed
        and not pressure_view.runtime_execution_started
    )

    ready = all((
        source_ready,
        pressure_view.pressure_candidate_ready,
        pressure_view.pressure_kind == PRESSURE_KIND_MEMORY_ACTIVATION_LIGHT_PRESSURE,
        pressure_view.pressure_within_cap,
        handoff.handoff_ready,
        read_view.dry_context_ready,
        guard.guard_passed,
        dry_run_view.dry_run_view_ready,
        dry_run_view.pressure_candidate_carried,
        dry_run_view.cycle_0_pressure_candidate_ready,
        dry_run_view.dry_cycle_handoff_ready,
        dry_run_view.dry_cycle_read_view_ready,
        dry_run_view.cycle_0_to_cycle_1_pressure_preserved,
        dry_run_view.cycle_1_pressure_readable,
        dry_run_view.current_frame_participation_preserved,
        dry_run_view.competition_loop_preserved,
        not dry_run_view.memory_bias_blocks_current_frame,
        not dry_run_view.memory_bias_forces_next_frame,
        not dry_run_view.monopoly_risk_detected,
        not dry_run_view.real_cycle_started,
        not dry_run_view.next_decision_influence_allowed,
        not dry_run_view.next_decision_changed,
        not dry_run_view.runtime_decision_changed,
        not dry_run_view.runtime_execution_started,
        not dry_run_view.memory_write_performed,
        not dry_run_view.output_created,
        not dry_run_view.corpus_loaded,
        not dry_run_view.vector_connected,
        not dry_run_view.frontend_started,
    ))

    return asdict(RuntimeBiasMultiCycleDryRun75Receipt(
        current_version=RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_VERSION,
        source_version=RUNTIME_BIAS_MULTI_CYCLE_DRY_RUN_7_5_SOURCE_VERSION,
        source_runtime_bias_pressure_candidate_7_4_ready=source_ready,
        pressure_candidate_ready=pressure_view.pressure_candidate_ready,
        pressure_kind=pressure_view.pressure_kind,
        pressure_within_cap=pressure_view.pressure_within_cap,
        dry_cycle_count=dry_run_view.dry_cycle_count,
        pressure_candidate_carried=dry_run_view.pressure_candidate_carried,
        cycle_0_pressure_candidate_ready=dry_run_view.cycle_0_pressure_candidate_ready,
        dry_cycle_handoff_ready=dry_run_view.dry_cycle_handoff_ready,
        dry_cycle_read_view_ready=dry_run_view.dry_cycle_read_view_ready,
        cycle_0_to_cycle_1_pressure_preserved=dry_run_view.cycle_0_to_cycle_1_pressure_preserved,
        cycle_1_pressure_readable=dry_run_view.cycle_1_pressure_readable,
        current_frame_participation_preserved=dry_run_view.current_frame_participation_preserved,
        competition_loop_preserved=dry_run_view.competition_loop_preserved,
        memory_bias_blocks_current_frame=dry_run_view.memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=dry_run_view.memory_bias_forces_next_frame,
        monopoly_risk_detected=dry_run_view.monopoly_risk_detected,
        real_cycle_started=dry_run_view.real_cycle_started,
        next_decision_influence_allowed=dry_run_view.next_decision_influence_allowed,
        next_decision_changed=dry_run_view.next_decision_changed,
        runtime_decision_changed=dry_run_view.runtime_decision_changed,
        runtime_execution_started=dry_run_view.runtime_execution_started,
        memory_write_performed=dry_run_view.memory_write_performed,
        output_created=dry_run_view.output_created,
        corpus_loaded=dry_run_view.corpus_loaded,
        vector_connected=dry_run_view.vector_connected,
        frontend_started=dry_run_view.frontend_started,
        runtime_bias_multi_cycle_dry_run_7_5_ready=ready,
        close_mode="pressure_candidate_cross_cycle_readability_only_no_next_decision_influence",
    ))


def main() -> None:
    receipt = generate_runtime_bias_multi_cycle_dry_run_7_5_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS MULTI CYCLE DRY RUN 7.5 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_multi_cycle_dry_run_7_5_ready"]:
        print("RUNTIME-BIAS-MULTI-CYCLE-DRY-RUN-7.5 PASSED")
    else:
        print("RUNTIME-BIAS-MULTI-CYCLE-DRY-RUN-7.5 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
