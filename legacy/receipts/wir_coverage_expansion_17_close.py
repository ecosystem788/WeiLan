"""Close receipt for WIR-COVERAGE-EXPANSION 17.x."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.wir_coverage_expansion_17_4 import (
    build_wir_coverage_expansion_17_4_sample,
)

WIR_COVERAGE_EXPANSION_17_CLOSE_VERSION = "WIR-COVERAGE-EXPANSION-17.close"
WIR_COVERAGE_EXPANSION_17_CLOSE_SOURCE_VERSION = "WIR-COVERAGE-EXPANSION-17.4"


@dataclass(frozen=True)
class WirCoverageExpansion17CloseReceipt:
    current_version: str
    source_version: str
    source_closed_loop_effect_ready: bool
    source_wir_incremental_operator_runtime_base_ready: bool
    wir_coverage_expansion_17_0_ready: bool
    wir_coverage_expansion_17_1_ready: bool
    wir_coverage_expansion_17_2_ready: bool
    wir_coverage_expansion_17_3_ready: bool
    wir_coverage_expansion_17_4_ready: bool
    coverage_expansion_source_bundle_ready: bool
    source_entry_wir_state_verified: bool
    entry_wir_dump_verifier_passed: bool
    feedback_to_next_frame_wir_boundary_defined: bool
    feedback_boundary_wir_state_verified: bool
    feedback_boundary_dump_verifier_passed: bool
    semantic_attractor_export_wir_boundary_defined: bool
    semantic_boundary_wir_state_verified: bool
    semantic_boundary_dump_verifier_passed: bool
    corpus_ingress_wir_boundary_defined: bool
    corpus_payload_ref_only: bool
    corpus_enters_verified_frame_slice: bool
    corpus_ingress_wir_state_verified: bool
    corpus_ingress_dump_verifier_passed: bool
    vector_evidence_wir_boundary_defined: bool
    vector_score_bounded_as_evidence: bool
    vector_score_ref_only: bool
    vector_score_enters_verified_frame_slice: bool
    vector_score_projects_to_bounded_pressure: bool
    vector_evidence_wir_state_verified: bool
    vector_evidence_dump_verifier_passed: bool
    total_wir_state_object_count: int
    expected_total_wir_state_object_count: int
    total_wir_state_relation_count: int
    expected_total_wir_state_relation_count: int
    all_wir_states_verified: bool
    all_dump_verifiers_passed: bool
    all_operator_refs_present: bool
    external_content_bypasses_frame_guard: bool
    external_content_treated_as_truth: bool
    semantic_export_treated_as_external_truth: bool
    semantic_export_reads_corpus: bool
    semantic_export_reads_vector: bool
    corpus_text_materialized: bool
    corpus_loaded: bool
    vector_connected: bool
    retrieval_started: bool
    vector_score_treated_as_truth: bool
    vector_score_value_materialized: bool
    vector_score_creates_runtime_decision: bool
    vector_score_creates_output_intent: bool
    vector_score_creates_real_output: bool
    runtime_execution_started: bool
    feedback_controller_started: bool
    output_intent_created_by_17x: bool
    real_output_created_by_17x: bool
    memory_write_performed: bool
    semantic_memory_mutated: bool
    frontend_started: bool
    scale_reentry_started: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_close_ready: bool
    close_mode: str


def build_wir_coverage_expansion_17_close_sample() -> Dict[str, object]:
    """Build the full 17.x WIR coverage-expansion chain from 17.4."""

    sample_17_4 = build_wir_coverage_expansion_17_4_sample()
    sample_17_3 = sample_17_4["wir_coverage_expansion_17_3_sample"]
    sample_17_2 = sample_17_3["wir_coverage_expansion_17_2_sample"]
    sample_17_1 = sample_17_2["wir_coverage_expansion_17_1_sample"]
    sample_17_0 = sample_17_1["wir_coverage_expansion_17_0_sample"]

    return {
        "wir_coverage_expansion_17_4_sample": sample_17_4,
        "wir_coverage_expansion_17_3_sample": sample_17_3,
        "wir_coverage_expansion_17_2_sample": sample_17_2,
        "wir_coverage_expansion_17_1_sample": sample_17_1,
        "wir_coverage_expansion_17_0_sample": sample_17_0,
        "wir_coverage_expansion_source_bundle": sample_17_0["wir_coverage_expansion_source_bundle"],
        "wir_coverage_expansion_entry_diff": sample_17_0["wir_coverage_expansion_entry_diff"],
        "wir_coverage_expansion_entry_view": sample_17_0["wir_coverage_expansion_entry_view"],
        "wir_feedback_to_next_frame_boundary_diff": sample_17_1["wir_feedback_to_next_frame_boundary_diff"],
        "wir_feedback_to_next_frame_boundary_view": sample_17_1["wir_feedback_to_next_frame_boundary_view"],
        "wir_semantic_attractor_export_boundary_diff": sample_17_2["wir_semantic_attractor_export_boundary_diff"],
        "wir_semantic_attractor_export_boundary_view": sample_17_2["wir_semantic_attractor_export_boundary_view"],
        "wir_corpus_ingress_boundary_diff": sample_17_3["wir_corpus_ingress_boundary_diff"],
        "wir_corpus_ingress_boundary_view": sample_17_3["wir_corpus_ingress_boundary_view"],
        "wir_vector_evidence_boundary_diff": sample_17_4["wir_vector_evidence_boundary_diff"],
        "wir_vector_evidence_boundary_view": sample_17_4["wir_vector_evidence_boundary_view"],
    }


def _generate_wir_coverage_expansion_17_close_receipt_from_sample(
    sample: Dict[str, object],
) -> Dict[str, object]:
    source_bundle = sample["wir_coverage_expansion_source_bundle"]
    entry_diff = sample["wir_coverage_expansion_entry_diff"]
    entry_view = sample["wir_coverage_expansion_entry_view"]
    feedback_diff = sample["wir_feedback_to_next_frame_boundary_diff"]
    feedback_view = sample["wir_feedback_to_next_frame_boundary_view"]
    semantic_diff = sample["wir_semantic_attractor_export_boundary_diff"]
    semantic_view = sample["wir_semantic_attractor_export_boundary_view"]
    corpus_diff = sample["wir_corpus_ingress_boundary_diff"]
    corpus_view = sample["wir_corpus_ingress_boundary_view"]
    vector_diff = sample["wir_vector_evidence_boundary_diff"]
    vector_view = sample["wir_vector_evidence_boundary_view"]

    wir_coverage_expansion_17_0_ready = bool(
        entry_view.wir_coverage_expansion_17_0_view_ready
        and source_bundle.coverage_expansion_source_bundle_ready
        and entry_diff.diff_ready
    )
    wir_coverage_expansion_17_1_ready = bool(
        feedback_view.wir_coverage_expansion_17_1_view_ready
        and feedback_diff.diff_ready
    )
    wir_coverage_expansion_17_2_ready = bool(
        semantic_view.wir_coverage_expansion_17_2_view_ready
        and semantic_diff.diff_ready
    )
    wir_coverage_expansion_17_3_ready = bool(
        corpus_view.wir_coverage_expansion_17_3_view_ready
        and corpus_diff.diff_ready
    )
    wir_coverage_expansion_17_4_ready = bool(
        vector_view.wir_coverage_expansion_17_4_view_ready
        and vector_diff.diff_ready
    )

    total_wir_state_object_count = (
        entry_diff.state_object_count
        + feedback_diff.state_object_count
        + semantic_diff.state_object_count
        + corpus_diff.state_object_count
        + vector_diff.state_object_count
    )
    expected_total_wir_state_object_count = (
        entry_diff.expected_object_count
        + feedback_diff.expected_object_count
        + semantic_diff.expected_object_count
        + corpus_diff.expected_object_count
        + vector_diff.expected_object_count
    )
    total_wir_state_relation_count = (
        entry_diff.state_relation_count
        + feedback_diff.state_relation_count
        + semantic_diff.state_relation_count
        + corpus_diff.state_relation_count
        + vector_diff.state_relation_count
    )
    expected_total_wir_state_relation_count = (
        entry_diff.expected_relation_count
        + feedback_diff.expected_relation_count
        + semantic_diff.expected_relation_count
        + corpus_diff.expected_relation_count
        + vector_diff.expected_relation_count
    )

    all_wir_states_verified = bool(
        entry_view.source_entry_wir_state_verified
        and feedback_view.feedback_boundary_wir_state_verified
        and semantic_view.semantic_boundary_wir_state_verified
        and corpus_view.corpus_ingress_wir_state_verified
        and vector_view.vector_evidence_wir_state_verified
    )
    all_dump_verifiers_passed = bool(
        entry_view.entry_wir_dump_verifier_passed
        and feedback_view.feedback_boundary_dump_verifier_passed
        and semantic_view.semantic_boundary_dump_verifier_passed
        and corpus_view.corpus_ingress_dump_verifier_passed
        and vector_view.vector_evidence_dump_verifier_passed
    )
    all_operator_refs_present = bool(
        entry_diff.wir_operator_id
        and feedback_diff.wir_operator_id
        and semantic_diff.wir_operator_id
        and corpus_diff.wir_operator_id
        and vector_diff.wir_operator_id
        and entry_diff.wir_event_id
        and feedback_diff.wir_event_id
        and semantic_diff.wir_event_id
        and corpus_diff.wir_event_id
        and vector_diff.wir_event_id
        and entry_diff.wir_guard_id
        and feedback_diff.wir_guard_id
        and semantic_diff.wir_guard_id
        and corpus_diff.wir_guard_id
        and vector_diff.wir_guard_id
    )

    external_content_bypasses_frame_guard = bool(
        entry_view.external_content_bypasses_frame_guard
        or feedback_view.external_content_bypasses_frame_guard
        or semantic_view.external_content_bypasses_frame_guard
        or corpus_view.external_content_bypasses_frame_guard
        or vector_view.external_content_bypasses_frame_guard
    )
    corpus_loaded = bool(
        source_bundle.corpus_loaded
        or entry_view.corpus_loaded
        or feedback_view.corpus_loaded
        or semantic_view.corpus_loaded
        or corpus_view.corpus_loaded
        or vector_view.corpus_loaded
    )
    vector_connected = bool(
        source_bundle.vector_connected
        or entry_view.vector_connected
        or feedback_view.vector_connected
        or semantic_view.vector_connected
        or corpus_view.vector_connected
        or vector_view.vector_connected
    )
    retrieval_started = bool(corpus_view.retrieval_started or vector_view.retrieval_started)
    runtime_execution_started = bool(
        source_bundle.runtime_execution_started
        or entry_view.runtime_execution_started
        or feedback_view.runtime_execution_started
        or semantic_view.runtime_execution_started
        or corpus_view.runtime_execution_started
        or vector_view.runtime_execution_started
    )
    feedback_controller_started = bool(
        source_bundle.feedback_controller_started
        or entry_view.feedback_controller_started
        or feedback_view.feedback_controller_started
    )
    output_intent_created_by_17x = bool(
        entry_view.output_intent_created
        or feedback_view.output_intent_created
        or semantic_view.semantic_export_creates_output_intent
        or corpus_view.output_intent_created
        or vector_view.vector_score_creates_output_intent
    )
    real_output_created_by_17x = bool(
        entry_view.real_output_created
        or feedback_view.real_output_created
        or semantic_view.semantic_export_creates_real_output
        or corpus_view.real_output_created
        or vector_view.vector_score_creates_real_output
    )
    memory_write_performed = bool(
        feedback_view.memory_write_performed
        or corpus_view.memory_write_performed
        or vector_view.memory_write_performed
    )
    semantic_memory_mutated = bool(
        semantic_view.semantic_memory_mutated
        or corpus_view.semantic_memory_mutated
        or vector_view.semantic_memory_mutated
    )
    self_modification_performed = bool(
        source_bundle.self_modification_performed
        or entry_view.self_modification_performed
        or feedback_view.self_modification_performed
        or semantic_view.self_modification_performed
        or corpus_view.self_modification_performed
        or vector_view.self_modification_performed
    )

    frontend_started = False
    scale_reentry_started = False

    ready = all((
        wir_coverage_expansion_17_0_ready,
        wir_coverage_expansion_17_1_ready,
        wir_coverage_expansion_17_2_ready,
        wir_coverage_expansion_17_3_ready,
        wir_coverage_expansion_17_4_ready,
        source_bundle.source_closed_loop_effect_ready,
        source_bundle.source_wir_incremental_operator_runtime_base_ready,
        source_bundle.coverage_expansion_source_bundle_ready,
        entry_view.source_entry_wir_state_verified,
        entry_view.entry_wir_dump_verifier_passed,
        feedback_view.feedback_to_next_frame_wir_boundary_defined,
        feedback_view.feedback_boundary_wir_state_verified,
        feedback_view.feedback_boundary_dump_verifier_passed,
        semantic_view.semantic_attractor_export_wir_boundary_defined,
        semantic_view.semantic_boundary_wir_state_verified,
        semantic_view.semantic_boundary_dump_verifier_passed,
        corpus_view.corpus_ingress_wir_boundary_defined,
        corpus_view.corpus_payload_ref_only,
        corpus_view.corpus_enters_verified_frame_slice,
        corpus_view.corpus_ingress_wir_state_verified,
        corpus_view.corpus_ingress_dump_verifier_passed,
        vector_view.vector_evidence_wir_boundary_defined,
        vector_view.vector_score_bounded_as_evidence,
        vector_view.vector_score_ref_only,
        vector_view.vector_score_enters_verified_frame_slice,
        vector_view.vector_score_projects_to_bounded_pressure,
        vector_view.vector_evidence_wir_state_verified,
        vector_view.vector_evidence_dump_verifier_passed,
        total_wir_state_object_count == expected_total_wir_state_object_count,
        total_wir_state_relation_count == expected_total_wir_state_relation_count,
        all_wir_states_verified,
        all_dump_verifiers_passed,
        all_operator_refs_present,
        not external_content_bypasses_frame_guard,
        not corpus_view.external_content_treated_as_truth,
        not semantic_view.semantic_export_treated_as_external_truth,
        not semantic_view.semantic_export_reads_corpus,
        not semantic_view.semantic_export_reads_vector,
        not corpus_view.corpus_text_materialized,
        not corpus_loaded,
        not vector_connected,
        not retrieval_started,
        not vector_view.vector_score_treated_as_truth,
        not vector_view.vector_score_value_materialized,
        not vector_view.vector_score_creates_runtime_decision,
        not vector_view.vector_score_creates_output_intent,
        not vector_view.vector_score_creates_real_output,
        not runtime_execution_started,
        not feedback_controller_started,
        not output_intent_created_by_17x,
        not real_output_created_by_17x,
        not memory_write_performed,
        not semantic_memory_mutated,
        not frontend_started,
        not scale_reentry_started,
        not self_modification_performed,
    ))

    return asdict(WirCoverageExpansion17CloseReceipt(
        current_version=WIR_COVERAGE_EXPANSION_17_CLOSE_VERSION,
        source_version=WIR_COVERAGE_EXPANSION_17_CLOSE_SOURCE_VERSION,
        source_closed_loop_effect_ready=source_bundle.source_closed_loop_effect_ready,
        source_wir_incremental_operator_runtime_base_ready=source_bundle.source_wir_incremental_operator_runtime_base_ready,
        wir_coverage_expansion_17_0_ready=wir_coverage_expansion_17_0_ready,
        wir_coverage_expansion_17_1_ready=wir_coverage_expansion_17_1_ready,
        wir_coverage_expansion_17_2_ready=wir_coverage_expansion_17_2_ready,
        wir_coverage_expansion_17_3_ready=wir_coverage_expansion_17_3_ready,
        wir_coverage_expansion_17_4_ready=wir_coverage_expansion_17_4_ready,
        coverage_expansion_source_bundle_ready=source_bundle.coverage_expansion_source_bundle_ready,
        source_entry_wir_state_verified=entry_view.source_entry_wir_state_verified,
        entry_wir_dump_verifier_passed=entry_view.entry_wir_dump_verifier_passed,
        feedback_to_next_frame_wir_boundary_defined=feedback_view.feedback_to_next_frame_wir_boundary_defined,
        feedback_boundary_wir_state_verified=feedback_view.feedback_boundary_wir_state_verified,
        feedback_boundary_dump_verifier_passed=feedback_view.feedback_boundary_dump_verifier_passed,
        semantic_attractor_export_wir_boundary_defined=semantic_view.semantic_attractor_export_wir_boundary_defined,
        semantic_boundary_wir_state_verified=semantic_view.semantic_boundary_wir_state_verified,
        semantic_boundary_dump_verifier_passed=semantic_view.semantic_boundary_dump_verifier_passed,
        corpus_ingress_wir_boundary_defined=corpus_view.corpus_ingress_wir_boundary_defined,
        corpus_payload_ref_only=corpus_view.corpus_payload_ref_only,
        corpus_enters_verified_frame_slice=corpus_view.corpus_enters_verified_frame_slice,
        corpus_ingress_wir_state_verified=corpus_view.corpus_ingress_wir_state_verified,
        corpus_ingress_dump_verifier_passed=corpus_view.corpus_ingress_dump_verifier_passed,
        vector_evidence_wir_boundary_defined=vector_view.vector_evidence_wir_boundary_defined,
        vector_score_bounded_as_evidence=vector_view.vector_score_bounded_as_evidence,
        vector_score_ref_only=vector_view.vector_score_ref_only,
        vector_score_enters_verified_frame_slice=vector_view.vector_score_enters_verified_frame_slice,
        vector_score_projects_to_bounded_pressure=vector_view.vector_score_projects_to_bounded_pressure,
        vector_evidence_wir_state_verified=vector_view.vector_evidence_wir_state_verified,
        vector_evidence_dump_verifier_passed=vector_view.vector_evidence_dump_verifier_passed,
        total_wir_state_object_count=total_wir_state_object_count,
        expected_total_wir_state_object_count=expected_total_wir_state_object_count,
        total_wir_state_relation_count=total_wir_state_relation_count,
        expected_total_wir_state_relation_count=expected_total_wir_state_relation_count,
        all_wir_states_verified=all_wir_states_verified,
        all_dump_verifiers_passed=all_dump_verifiers_passed,
        all_operator_refs_present=all_operator_refs_present,
        external_content_bypasses_frame_guard=external_content_bypasses_frame_guard,
        external_content_treated_as_truth=corpus_view.external_content_treated_as_truth,
        semantic_export_treated_as_external_truth=semantic_view.semantic_export_treated_as_external_truth,
        semantic_export_reads_corpus=semantic_view.semantic_export_reads_corpus,
        semantic_export_reads_vector=semantic_view.semantic_export_reads_vector,
        corpus_text_materialized=corpus_view.corpus_text_materialized,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        retrieval_started=retrieval_started,
        vector_score_treated_as_truth=vector_view.vector_score_treated_as_truth,
        vector_score_value_materialized=vector_view.vector_score_value_materialized,
        vector_score_creates_runtime_decision=vector_view.vector_score_creates_runtime_decision,
        vector_score_creates_output_intent=vector_view.vector_score_creates_output_intent,
        vector_score_creates_real_output=vector_view.vector_score_creates_real_output,
        runtime_execution_started=runtime_execution_started,
        feedback_controller_started=feedback_controller_started,
        output_intent_created_by_17x=output_intent_created_by_17x,
        real_output_created_by_17x=real_output_created_by_17x,
        memory_write_performed=memory_write_performed,
        semantic_memory_mutated=semantic_memory_mutated,
        frontend_started=frontend_started,
        scale_reentry_started=scale_reentry_started,
        self_modification_performed=self_modification_performed,
        wir_coverage_expansion_17_close_ready=ready,
        close_mode="wir_coverage_expansion_boundary_definition_complete_no_external_reentry",
    ))


def generate_wir_coverage_expansion_17_close_receipt() -> Dict[str, object]:
    """Generate the WIR-COVERAGE-EXPANSION-17.close receipt."""

    return _generate_wir_coverage_expansion_17_close_receipt_from_sample(
        build_wir_coverage_expansion_17_close_sample(),
    )


def main() -> None:
    receipt = generate_wir_coverage_expansion_17_close_receipt()
    print("=" * 60)
    print("=== WIR COVERAGE EXPANSION 17 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["wir_coverage_expansion_17_close_ready"]:
        print("WIR-COVERAGE-EXPANSION-17.close PASSED")
    else:
        print("WIR-COVERAGE-EXPANSION-17.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
