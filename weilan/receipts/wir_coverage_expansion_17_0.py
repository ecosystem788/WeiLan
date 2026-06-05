"""Entry receipt for WIR-COVERAGE-EXPANSION 17.0."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.wir_incremental_operator_runtime_16_close import (
    build_wir_incremental_operator_runtime_16_close_sample,
)
from weilan.wir.coverage_expansion import (
    WIR_COVERAGE_EXPANSION_17_0_SOURCE_VERSION,
    WIR_COVERAGE_EXPANSION_17_0_VERSION,
    build_wir_coverage_expansion_entry_diff,
    build_wir_coverage_expansion_entry_guard,
    build_wir_coverage_expansion_entry_view,
    build_wir_coverage_expansion_source_bundle,
)


@dataclass(frozen=True)
class WirCoverageExpansion17_0Receipt:
    current_version: str
    source_version: str
    source_closed_loop_effect_ready: bool
    source_wir_incremental_operator_runtime_base_ready: bool
    source_output_id: str
    source_frame_id: str
    source_feedback_candidate_id: str
    source_baseline_candidate_id: str
    source_closed_loop_wir_diff_id: str
    source_feedback_return_wir_operator_id: str
    source_feedback_return_wir_event_id: str
    source_feedback_return_wir_guard_id: str
    source_incremental_wir_operator_id: str
    source_incremental_wir_event_id: str
    source_incremental_wir_guard_id: str
    source_feedback_return_wir_refs_present: bool
    source_incremental_operator_wir_refs_present: bool
    source_wir_state_verified: bool
    source_frame_boundary_verified: bool
    coverage_expansion_source_bundle_ready: bool
    entry_guard_passed: bool
    source_entry_wir_state_verified: bool
    entry_wir_dump_verifier_passed: bool
    entry_state_object_count: int
    entry_state_relation_count: int
    expected_entry_object_count: int
    expected_entry_relation_count: int
    boundary_definitions_started: bool
    feedback_to_next_frame_boundary_defined: bool
    semantic_attractor_export_boundary_defined: bool
    corpus_ingress_wir_boundary_defined: bool
    vector_score_bounded_as_evidence: bool
    external_content_bypasses_frame_guard: bool
    corpus_loaded: bool
    vector_connected: bool
    feedback_controller_started: bool
    runtime_execution_started: bool
    output_intent_created: bool
    real_output_created: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_0_ready: bool
    close_mode: str


def _source_wir_incremental_operator_runtime_base_ready(sample: Dict[str, object]) -> bool:
    memory_bundle = sample["memory_incremental_update_source_bundle"]
    memory_update = sample["short_family_slow_attractor_update"]
    memory_view = sample["memory_incremental_update_view"]
    wir_bundle = sample["wir_incremental_operator_runtime_source_bundle"]
    wir_guard = sample["wir_incremental_operator_runtime_guard"]
    wir_diff = sample["wir_incremental_operator_runtime_diff"]
    wir_view = sample["wir_incremental_operator_runtime_view"]
    return bool(
        wir_view.wir_incremental_operator_runtime_view_ready
        and memory_bundle.source_bundle_ready
        and memory_update.update_ready
        and memory_view.memory_incremental_update_ready
        and wir_bundle.source_bundle_ready
        and wir_guard.guard_passed
        and wir_diff.diff_ready
        and wir_view.source_closed_loop_effect_ready
        and wir_view.wir_operator_reads_verified_state
        and wir_view.wir_state_diff_created
        and wir_view.local_incremental_update_used
        and wir_view.full_replay_avoided
        and wir_view.dump_verifier_passed
        and wir_view.object_count_not_drifted
        and not wir_view.raw_text_leak
        and not wir_view.runtime_execution_unbounded
        and not wir_view.feedback_controller_started
        and not wir_view.memory_non_wir_update_used
        and not wir_view.corpus_loaded
        and not wir_view.vector_connected
        and not wir_view.frontend_started
        and not wir_view.scale_reentry_started
        and not wir_view.self_modification_performed
    )


def build_wir_coverage_expansion_17_0_sample() -> Dict[str, object]:
    """Build the 17.0 WIR coverage-expansion source entry from 16.close."""

    sample_16 = build_wir_incremental_operator_runtime_16_close_sample()
    closed_loop_view = sample_16["closed_loop_effect_view"]
    closed_loop_wir_diff = sample_16["closed_loop_wir_diff"]
    incremental_view = sample_16["wir_incremental_operator_runtime_view"]
    incremental_diff = sample_16["wir_incremental_operator_runtime_diff"]
    source_closed_loop_effect_ready = bool(
        sample_16["source_closed_loop_effect_ready"]
        and closed_loop_view.closed_loop_effect_view_ready
        and closed_loop_wir_diff.diff_ready
        and closed_loop_view.feedback_return_source_is_wir_authorized_output
        and closed_loop_view.feedback_return_enters_verified_frame
        and closed_loop_view.next_round_wir_diff_created
        and not closed_loop_view.feedback_controller_started
        and not closed_loop_view.runtime_execution_started
        and not closed_loop_view.corpus_loaded
        and not closed_loop_view.vector_connected
        and not closed_loop_view.scale_reentry_started
    )
    source_wir_incremental_operator_runtime_base_ready = (
        _source_wir_incremental_operator_runtime_base_ready(sample_16)
    )
    source_bundle = build_wir_coverage_expansion_source_bundle(
        source_closed_loop_effect_ready=source_closed_loop_effect_ready,
        source_wir_incremental_operator_runtime_base_ready=source_wir_incremental_operator_runtime_base_ready,
        closed_loop_view=closed_loop_view,
        closed_loop_wir_diff=closed_loop_wir_diff,
        incremental_view=incremental_view,
        incremental_diff=incremental_diff,
    )
    entry_guard = build_wir_coverage_expansion_entry_guard(
        bundle=source_bundle,
    )
    entry_diff = build_wir_coverage_expansion_entry_diff(
        bundle=source_bundle,
        guard=entry_guard,
    )
    entry_view = build_wir_coverage_expansion_entry_view(
        bundle=source_bundle,
        guard=entry_guard,
        diff=entry_diff,
    )

    return {
        "source_closed_loop_effect_ready": source_closed_loop_effect_ready,
        "source_wir_incremental_operator_runtime_base_ready": source_wir_incremental_operator_runtime_base_ready,
        "closed_loop_effect_view": closed_loop_view,
        "closed_loop_wir_diff": closed_loop_wir_diff,
        "wir_incremental_operator_runtime_view": incremental_view,
        "wir_incremental_operator_runtime_diff": incremental_diff,
        "wir_coverage_expansion_source_bundle": source_bundle,
        "wir_coverage_expansion_entry_guard": entry_guard,
        "wir_coverage_expansion_entry_diff": entry_diff,
        "wir_coverage_expansion_entry_view": entry_view,
    }


def generate_wir_coverage_expansion_17_0_receipt() -> Dict[str, object]:
    """Generate the WIR-COVERAGE-EXPANSION-17.0 receipt."""

    sample = build_wir_coverage_expansion_17_0_sample()
    bundle = sample["wir_coverage_expansion_source_bundle"]
    guard = sample["wir_coverage_expansion_entry_guard"]
    diff = sample["wir_coverage_expansion_entry_diff"]
    view = sample["wir_coverage_expansion_entry_view"]

    ready = all((
        view.wir_coverage_expansion_17_0_view_ready,
        bundle.coverage_expansion_source_bundle_ready,
        guard.guard_passed,
        diff.diff_ready,
        view.source_closed_loop_effect_ready,
        view.source_wir_incremental_operator_runtime_base_ready,
        view.source_feedback_return_wir_refs_present,
        view.source_incremental_operator_wir_refs_present,
        view.source_wir_state_verified,
        view.source_frame_boundary_verified,
        view.source_entry_wir_state_verified,
        view.entry_wir_dump_verifier_passed,
        not view.boundary_definitions_started,
        not view.feedback_to_next_frame_boundary_defined,
        not view.semantic_attractor_export_boundary_defined,
        not view.corpus_ingress_wir_boundary_defined,
        not view.vector_score_bounded_as_evidence,
        not view.external_content_bypasses_frame_guard,
        not view.corpus_loaded,
        not view.vector_connected,
        not view.feedback_controller_started,
        not view.runtime_execution_started,
        not view.output_intent_created,
        not view.real_output_created,
        not view.self_modification_performed,
    ))

    return asdict(WirCoverageExpansion17_0Receipt(
        current_version=WIR_COVERAGE_EXPANSION_17_0_VERSION,
        source_version=WIR_COVERAGE_EXPANSION_17_0_SOURCE_VERSION,
        source_closed_loop_effect_ready=view.source_closed_loop_effect_ready,
        source_wir_incremental_operator_runtime_base_ready=view.source_wir_incremental_operator_runtime_base_ready,
        source_output_id=bundle.source_output_id,
        source_frame_id=bundle.source_frame_id,
        source_feedback_candidate_id=bundle.source_feedback_candidate_id,
        source_baseline_candidate_id=bundle.source_baseline_candidate_id,
        source_closed_loop_wir_diff_id=bundle.source_closed_loop_wir_diff_id,
        source_feedback_return_wir_operator_id=bundle.source_feedback_return_wir_operator_id,
        source_feedback_return_wir_event_id=bundle.source_feedback_return_wir_event_id,
        source_feedback_return_wir_guard_id=bundle.source_feedback_return_wir_guard_id,
        source_incremental_wir_operator_id=bundle.source_incremental_wir_operator_id,
        source_incremental_wir_event_id=bundle.source_incremental_wir_event_id,
        source_incremental_wir_guard_id=bundle.source_incremental_wir_guard_id,
        source_feedback_return_wir_refs_present=view.source_feedback_return_wir_refs_present,
        source_incremental_operator_wir_refs_present=view.source_incremental_operator_wir_refs_present,
        source_wir_state_verified=view.source_wir_state_verified,
        source_frame_boundary_verified=view.source_frame_boundary_verified,
        coverage_expansion_source_bundle_ready=view.coverage_expansion_source_bundle_ready,
        entry_guard_passed=view.entry_guard_passed,
        source_entry_wir_state_verified=view.source_entry_wir_state_verified,
        entry_wir_dump_verifier_passed=view.entry_wir_dump_verifier_passed,
        entry_state_object_count=diff.state_object_count,
        entry_state_relation_count=diff.state_relation_count,
        expected_entry_object_count=diff.expected_object_count,
        expected_entry_relation_count=diff.expected_relation_count,
        boundary_definitions_started=view.boundary_definitions_started,
        feedback_to_next_frame_boundary_defined=view.feedback_to_next_frame_boundary_defined,
        semantic_attractor_export_boundary_defined=view.semantic_attractor_export_boundary_defined,
        corpus_ingress_wir_boundary_defined=view.corpus_ingress_wir_boundary_defined,
        vector_score_bounded_as_evidence=view.vector_score_bounded_as_evidence,
        external_content_bypasses_frame_guard=view.external_content_bypasses_frame_guard,
        corpus_loaded=view.corpus_loaded,
        vector_connected=view.vector_connected,
        feedback_controller_started=view.feedback_controller_started,
        runtime_execution_started=view.runtime_execution_started,
        output_intent_created=view.output_intent_created,
        real_output_created=view.real_output_created,
        self_modification_performed=view.self_modification_performed,
        wir_coverage_expansion_17_0_ready=ready,
        close_mode="source_entry_only_no_boundary_definition",
    ))


def main() -> None:
    receipt = generate_wir_coverage_expansion_17_0_receipt()
    print("=" * 60)
    print("=== WIR COVERAGE EXPANSION 17.0 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["wir_coverage_expansion_17_0_ready"]:
        print("WIR-COVERAGE-EXPANSION-17.0 PASSED")
    else:
        print("WIR-COVERAGE-EXPANSION-17.0 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
