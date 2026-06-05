"""Close receipt for WIR-INCREMENTAL-OPERATOR-RUNTIME 16.x."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.memory.incremental_update import (
    build_memory_incremental_update_source_bundle,
    build_memory_incremental_update_view,
    build_short_family_slow_attractor_incremental_update,
)
from weilan.receipts.closed_loop_effect_15_close import (
    build_closed_loop_effect_15_close_sample,
)
from weilan.wir.incremental_operator_runtime import (
    WIR_INCREMENTAL_OPERATOR_RUNTIME_16_CLOSE_SOURCE_VERSION,
    WIR_INCREMENTAL_OPERATOR_RUNTIME_16_CLOSE_VERSION,
    build_wir_incremental_operator_runtime_diff,
    build_wir_incremental_operator_runtime_guard,
    build_wir_incremental_operator_runtime_source_bundle,
    build_wir_incremental_operator_runtime_view,
)


@dataclass(frozen=True)
class WirIncrementalOperatorRuntime16CloseReceipt:
    current_version: str
    source_version: str
    source_closed_loop_effect_ready: bool
    source_output_id: str
    source_frame_id: str
    source_feedback_candidate_id: str
    source_baseline_candidate_id: str
    source_closed_loop_wir_diff_id: str
    source_closed_loop_wir_operator_id: str
    source_closed_loop_wir_event_id: str
    source_closed_loop_wir_guard_id: str
    memory_incremental_update_ready: bool
    short_family_slow_attractor_update_created: bool
    wir_operator_reads_verified_state: bool
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    wir_state_diff_created: bool
    local_incremental_update_used: bool
    full_replay_avoided: bool
    dump_verifier_passed: bool
    object_count_not_drifted: bool
    state_object_count: int
    state_relation_count: int
    expected_object_count: int
    expected_relation_count: int
    raw_text_leak: bool
    runtime_execution_unbounded: bool
    feedback_controller_started: bool
    memory_non_wir_update_used: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    scale_reentry_started: bool
    self_modification_performed: bool
    wir_incremental_operator_runtime_base_ready: bool
    close_mode: str


def build_wir_incremental_operator_runtime_16_close_sample() -> Dict[str, object]:
    """Build the 16.x WIR incremental operator runtime bundle from 15.close."""

    closed_loop_sample = build_closed_loop_effect_15_close_sample()
    closed_loop_view = closed_loop_sample["closed_loop_effect_view"]
    baseline_candidate = closed_loop_sample["closed_loop_baseline_candidate"]
    feedback_candidate = closed_loop_sample["closed_loop_feedback_candidate"]
    closed_loop_wir_diff = closed_loop_sample["closed_loop_wir_diff"]

    source_closed_loop_effect_ready = bool(
        closed_loop_view.closed_loop_effect_view_ready
        and baseline_candidate.candidate_ready
        and feedback_candidate.candidate_ready
        and closed_loop_wir_diff.diff_ready
        and closed_loop_view.feedback_return_source_is_wir_authorized_output
        and closed_loop_view.feedback_return_enters_verified_frame
        and closed_loop_view.next_round_candidate_layer_changed
        and closed_loop_view.next_round_differs_from_baseline
        and closed_loop_view.next_round_wir_diff_created
        and not closed_loop_view.feedback_overrides_competition
        and not closed_loop_view.feedback_controller_started
        and not closed_loop_view.runtime_execution_started
        and not closed_loop_view.memory_write_performed
        and not closed_loop_view.corpus_loaded
        and not closed_loop_view.vector_connected
        and not closed_loop_view.frontend_started
        and not closed_loop_view.scale_reentry_started
    )

    memory_bundle = build_memory_incremental_update_source_bundle(
        source_closed_loop_effect_ready=source_closed_loop_effect_ready,
        closed_loop_view=closed_loop_view,
        baseline_candidate=baseline_candidate,
        feedback_candidate=feedback_candidate,
        closed_loop_wir_diff=closed_loop_wir_diff,
    )
    memory_update = build_short_family_slow_attractor_incremental_update(
        bundle=memory_bundle,
    )
    memory_view = build_memory_incremental_update_view(
        bundle=memory_bundle,
        update=memory_update,
    )
    wir_bundle = build_wir_incremental_operator_runtime_source_bundle(
        memory_bundle=memory_bundle,
        memory_update=memory_update,
        memory_view=memory_view,
    )
    wir_guard = build_wir_incremental_operator_runtime_guard(
        bundle=wir_bundle,
    )
    wir_diff = build_wir_incremental_operator_runtime_diff(
        bundle=wir_bundle,
        guard=wir_guard,
        update=memory_update,
    )
    wir_view = build_wir_incremental_operator_runtime_view(
        bundle=wir_bundle,
        guard=wir_guard,
        diff=wir_diff,
    )

    return {
        "source_closed_loop_effect_ready": source_closed_loop_effect_ready,
        "closed_loop_effect_view": closed_loop_view,
        "closed_loop_baseline_candidate": baseline_candidate,
        "closed_loop_feedback_candidate": feedback_candidate,
        "closed_loop_wir_diff": closed_loop_wir_diff,
        "memory_incremental_update_source_bundle": memory_bundle,
        "short_family_slow_attractor_update": memory_update,
        "memory_incremental_update_view": memory_view,
        "wir_incremental_operator_runtime_source_bundle": wir_bundle,
        "wir_incremental_operator_runtime_guard": wir_guard,
        "wir_incremental_operator_runtime_diff": wir_diff,
        "wir_incremental_operator_runtime_view": wir_view,
    }


def generate_wir_incremental_operator_runtime_16_close_receipt() -> Dict[str, object]:
    """Generate the WIR-INCREMENTAL-OPERATOR-RUNTIME-16.close receipt."""

    sample = build_wir_incremental_operator_runtime_16_close_sample()

    closed_loop_view = sample["closed_loop_effect_view"]
    memory_bundle = sample["memory_incremental_update_source_bundle"]
    memory_update = sample["short_family_slow_attractor_update"]
    memory_view = sample["memory_incremental_update_view"]
    wir_bundle = sample["wir_incremental_operator_runtime_source_bundle"]
    wir_guard = sample["wir_incremental_operator_runtime_guard"]
    wir_diff = sample["wir_incremental_operator_runtime_diff"]
    wir_view = sample["wir_incremental_operator_runtime_view"]

    ready = all((
        wir_view.wir_incremental_operator_runtime_view_ready,
        memory_bundle.source_bundle_ready,
        memory_update.update_ready,
        memory_view.memory_incremental_update_ready,
        wir_bundle.source_bundle_ready,
        wir_guard.guard_passed,
        wir_diff.diff_ready,
        wir_view.source_closed_loop_effect_ready,
        wir_view.wir_operator_reads_verified_state,
        wir_view.wir_state_diff_created,
        wir_view.local_incremental_update_used,
        wir_view.full_replay_avoided,
        wir_view.dump_verifier_passed,
        wir_view.object_count_not_drifted,
        not wir_view.raw_text_leak,
        not wir_view.runtime_execution_unbounded,
        not wir_view.feedback_controller_started,
        not wir_view.memory_non_wir_update_used,
        not wir_view.corpus_loaded,
        not wir_view.vector_connected,
        not wir_view.frontend_started,
        not wir_view.scale_reentry_started,
        not wir_view.self_modification_performed,
    ))

    return asdict(WirIncrementalOperatorRuntime16CloseReceipt(
        current_version=WIR_INCREMENTAL_OPERATOR_RUNTIME_16_CLOSE_VERSION,
        source_version=WIR_INCREMENTAL_OPERATOR_RUNTIME_16_CLOSE_SOURCE_VERSION,
        source_closed_loop_effect_ready=wir_view.source_closed_loop_effect_ready,
        source_output_id=closed_loop_view.source_output_id,
        source_frame_id=closed_loop_view.source_frame_id,
        source_feedback_candidate_id=wir_view.source_feedback_candidate_id,
        source_baseline_candidate_id=memory_bundle.source_baseline_candidate_id,
        source_closed_loop_wir_diff_id=memory_bundle.source_wir_diff_id,
        source_closed_loop_wir_operator_id=memory_bundle.source_wir_operator_id,
        source_closed_loop_wir_event_id=memory_bundle.source_wir_event_id,
        source_closed_loop_wir_guard_id=memory_bundle.source_wir_guard_id,
        memory_incremental_update_ready=memory_view.memory_incremental_update_ready,
        short_family_slow_attractor_update_created=memory_view.short_family_slow_attractor_update_created,
        wir_operator_reads_verified_state=wir_view.wir_operator_reads_verified_state,
        wir_operator_id=wir_view.wir_operator_id,
        wir_event_id=wir_view.wir_event_id,
        wir_guard_id=wir_view.wir_guard_id,
        wir_state_diff_created=wir_view.wir_state_diff_created,
        local_incremental_update_used=wir_view.local_incremental_update_used,
        full_replay_avoided=wir_view.full_replay_avoided,
        dump_verifier_passed=wir_view.dump_verifier_passed,
        object_count_not_drifted=wir_view.object_count_not_drifted,
        state_object_count=wir_diff.state_object_count,
        state_relation_count=wir_diff.state_relation_count,
        expected_object_count=wir_diff.expected_object_count,
        expected_relation_count=wir_diff.expected_relation_count,
        raw_text_leak=wir_view.raw_text_leak,
        runtime_execution_unbounded=wir_view.runtime_execution_unbounded,
        feedback_controller_started=wir_view.feedback_controller_started,
        memory_non_wir_update_used=wir_view.memory_non_wir_update_used,
        corpus_loaded=wir_view.corpus_loaded,
        vector_connected=wir_view.vector_connected,
        frontend_started=wir_view.frontend_started,
        scale_reentry_started=wir_view.scale_reentry_started,
        self_modification_performed=wir_view.self_modification_performed,
        wir_incremental_operator_runtime_base_ready=ready,
        close_mode="wir_driven_short_family_slow_attractor_incremental_update_only",
    ))


def main() -> None:
    receipt = generate_wir_incremental_operator_runtime_16_close_receipt()
    print("=" * 60)
    print("=== WIR INCREMENTAL OPERATOR RUNTIME 16 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["wir_incremental_operator_runtime_base_ready"]:
        print("WIR-INCREMENTAL-OPERATOR-RUNTIME-16.close PASSED")
    else:
        print("WIR-INCREMENTAL-OPERATOR-RUNTIME-16.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
