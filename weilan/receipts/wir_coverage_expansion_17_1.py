"""Receipt for WIR-COVERAGE-EXPANSION 17.1 feedback boundary."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.wir_coverage_expansion_17_0 import (
    build_wir_coverage_expansion_17_0_sample,
)
from weilan.wir.coverage_expansion import (
    WIR_COVERAGE_EXPANSION_17_1_SOURCE_VERSION,
    WIR_COVERAGE_EXPANSION_17_1_VERSION,
    build_wir_feedback_to_next_frame_boundary_definition,
    build_wir_feedback_to_next_frame_boundary_diff,
    build_wir_feedback_to_next_frame_boundary_guard,
    build_wir_feedback_to_next_frame_boundary_view,
)


@dataclass(frozen=True)
class WirCoverageExpansion17_1Receipt:
    current_version: str
    source_version: str
    source_wir_coverage_expansion_17_0_ready: bool
    source_closed_loop_effect_ready: bool
    source_wir_incremental_operator_runtime_base_ready: bool
    source_frame_id: str
    source_feedback_candidate_id: str
    source_feedback_return_wir_operator_id: str
    source_feedback_return_wir_event_id: str
    source_feedback_return_wir_guard_id: str
    feedback_return_source_is_wir_authorized: bool
    feedback_return_enters_verified_frame: bool
    feedback_payload_ref_only: bool
    feedback_to_next_frame_wir_boundary_defined: bool
    next_frame_feedback_slice_boundary_defined: bool
    next_round_candidate_pressure_boundary_defined: bool
    feedback_boundary_wir_operator_id: str
    feedback_boundary_wir_event_id: str
    feedback_boundary_wir_guard_id: str
    feedback_boundary_wir_state_verified: bool
    feedback_boundary_dump_verifier_passed: bool
    feedback_boundary_state_object_count: int
    feedback_boundary_state_relation_count: int
    expected_feedback_boundary_object_count: int
    expected_feedback_boundary_relation_count: int
    semantic_attractor_export_boundary_defined: bool
    corpus_ingress_wir_boundary_defined: bool
    vector_score_bounded_as_evidence: bool
    external_content_bypasses_frame_guard: bool
    feedback_controller_started: bool
    current_runtime_candidate_changed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_intent_created: bool
    real_output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_1_ready: bool
    close_mode: str


def build_wir_coverage_expansion_17_1_sample() -> Dict[str, object]:
    """Build the 17.1 feedback-to-next-frame WIR boundary from 17.0."""

    sample_17_0 = build_wir_coverage_expansion_17_0_sample()
    source_bundle = sample_17_0["wir_coverage_expansion_source_bundle"]
    entry_view = sample_17_0["wir_coverage_expansion_entry_view"]

    boundary_definition = build_wir_feedback_to_next_frame_boundary_definition(
        bundle=source_bundle,
        entry_view=entry_view,
    )
    boundary_guard = build_wir_feedback_to_next_frame_boundary_guard(
        definition=boundary_definition,
    )
    boundary_diff = build_wir_feedback_to_next_frame_boundary_diff(
        definition=boundary_definition,
        guard=boundary_guard,
    )
    boundary_view = build_wir_feedback_to_next_frame_boundary_view(
        bundle=source_bundle,
        entry_view=entry_view,
        definition=boundary_definition,
        guard=boundary_guard,
        diff=boundary_diff,
    )

    return {
        "wir_coverage_expansion_17_0_sample": sample_17_0,
        "wir_coverage_expansion_source_bundle": source_bundle,
        "wir_coverage_expansion_entry_view": entry_view,
        "wir_feedback_to_next_frame_boundary_definition": boundary_definition,
        "wir_feedback_to_next_frame_boundary_guard": boundary_guard,
        "wir_feedback_to_next_frame_boundary_diff": boundary_diff,
        "wir_feedback_to_next_frame_boundary_view": boundary_view,
    }


def generate_wir_coverage_expansion_17_1_receipt() -> Dict[str, object]:
    """Generate the WIR-COVERAGE-EXPANSION-17.1 receipt."""

    sample = build_wir_coverage_expansion_17_1_sample()
    source_bundle = sample["wir_coverage_expansion_source_bundle"]
    boundary_definition = sample["wir_feedback_to_next_frame_boundary_definition"]
    boundary_guard = sample["wir_feedback_to_next_frame_boundary_guard"]
    boundary_diff = sample["wir_feedback_to_next_frame_boundary_diff"]
    boundary_view = sample["wir_feedback_to_next_frame_boundary_view"]

    ready = all((
        boundary_view.wir_coverage_expansion_17_1_view_ready,
        boundary_definition.definition_ready,
        boundary_guard.guard_passed,
        boundary_diff.diff_ready,
        boundary_view.source_wir_coverage_expansion_17_0_ready,
        boundary_view.source_closed_loop_effect_ready,
        boundary_view.source_wir_incremental_operator_runtime_base_ready,
        boundary_view.feedback_return_source_is_wir_authorized,
        boundary_view.feedback_return_enters_verified_frame,
        boundary_view.feedback_payload_ref_only,
        boundary_view.feedback_to_next_frame_wir_boundary_defined,
        boundary_view.next_frame_feedback_slice_boundary_defined,
        boundary_view.next_round_candidate_pressure_boundary_defined,
        boundary_view.feedback_boundary_wir_state_verified,
        boundary_view.feedback_boundary_dump_verifier_passed,
        not boundary_view.semantic_attractor_export_boundary_defined,
        not boundary_view.corpus_ingress_wir_boundary_defined,
        not boundary_view.vector_score_bounded_as_evidence,
        not boundary_view.external_content_bypasses_frame_guard,
        not boundary_view.feedback_controller_started,
        not boundary_view.current_runtime_candidate_changed,
        not boundary_view.runtime_execution_started,
        not boundary_view.memory_write_performed,
        not boundary_view.output_intent_created,
        not boundary_view.real_output_created,
        not boundary_view.corpus_loaded,
        not boundary_view.vector_connected,
        not boundary_view.self_modification_performed,
    ))

    return asdict(WirCoverageExpansion17_1Receipt(
        current_version=WIR_COVERAGE_EXPANSION_17_1_VERSION,
        source_version=WIR_COVERAGE_EXPANSION_17_1_SOURCE_VERSION,
        source_wir_coverage_expansion_17_0_ready=boundary_view.source_wir_coverage_expansion_17_0_ready,
        source_closed_loop_effect_ready=boundary_view.source_closed_loop_effect_ready,
        source_wir_incremental_operator_runtime_base_ready=boundary_view.source_wir_incremental_operator_runtime_base_ready,
        source_frame_id=boundary_definition.source_frame_id,
        source_feedback_candidate_id=boundary_definition.source_feedback_candidate_id,
        source_feedback_return_wir_operator_id=source_bundle.source_feedback_return_wir_operator_id,
        source_feedback_return_wir_event_id=source_bundle.source_feedback_return_wir_event_id,
        source_feedback_return_wir_guard_id=source_bundle.source_feedback_return_wir_guard_id,
        feedback_return_source_is_wir_authorized=boundary_view.feedback_return_source_is_wir_authorized,
        feedback_return_enters_verified_frame=boundary_view.feedback_return_enters_verified_frame,
        feedback_payload_ref_only=boundary_view.feedback_payload_ref_only,
        feedback_to_next_frame_wir_boundary_defined=boundary_view.feedback_to_next_frame_wir_boundary_defined,
        next_frame_feedback_slice_boundary_defined=boundary_view.next_frame_feedback_slice_boundary_defined,
        next_round_candidate_pressure_boundary_defined=boundary_view.next_round_candidate_pressure_boundary_defined,
        feedback_boundary_wir_operator_id=boundary_diff.wir_operator_id,
        feedback_boundary_wir_event_id=boundary_diff.wir_event_id,
        feedback_boundary_wir_guard_id=boundary_diff.wir_guard_id,
        feedback_boundary_wir_state_verified=boundary_view.feedback_boundary_wir_state_verified,
        feedback_boundary_dump_verifier_passed=boundary_view.feedback_boundary_dump_verifier_passed,
        feedback_boundary_state_object_count=boundary_diff.state_object_count,
        feedback_boundary_state_relation_count=boundary_diff.state_relation_count,
        expected_feedback_boundary_object_count=boundary_diff.expected_object_count,
        expected_feedback_boundary_relation_count=boundary_diff.expected_relation_count,
        semantic_attractor_export_boundary_defined=boundary_view.semantic_attractor_export_boundary_defined,
        corpus_ingress_wir_boundary_defined=boundary_view.corpus_ingress_wir_boundary_defined,
        vector_score_bounded_as_evidence=boundary_view.vector_score_bounded_as_evidence,
        external_content_bypasses_frame_guard=boundary_view.external_content_bypasses_frame_guard,
        feedback_controller_started=boundary_view.feedback_controller_started,
        current_runtime_candidate_changed=boundary_view.current_runtime_candidate_changed,
        runtime_execution_started=boundary_view.runtime_execution_started,
        memory_write_performed=boundary_view.memory_write_performed,
        output_intent_created=boundary_view.output_intent_created,
        real_output_created=boundary_view.real_output_created,
        corpus_loaded=boundary_view.corpus_loaded,
        vector_connected=boundary_view.vector_connected,
        self_modification_performed=boundary_view.self_modification_performed,
        wir_coverage_expansion_17_1_ready=ready,
        close_mode="feedback_to_next_frame_boundary_definition_only",
    ))


def main() -> None:
    receipt = generate_wir_coverage_expansion_17_1_receipt()
    print("=" * 60)
    print("=== WIR COVERAGE EXPANSION 17.1 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["wir_coverage_expansion_17_1_ready"]:
        print("WIR-COVERAGE-EXPANSION-17.1 PASSED")
    else:
        print("WIR-COVERAGE-EXPANSION-17.1 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
