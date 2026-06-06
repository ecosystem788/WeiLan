"""Receipt for WIR-COVERAGE-EXPANSION 17.3 corpus ingress boundary."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.wir_coverage_expansion_17_2 import (
    build_wir_coverage_expansion_17_2_sample,
)
from weilan.wir.coverage_expansion import (
    WIR_COVERAGE_EXPANSION_17_3_SOURCE_VERSION,
    WIR_COVERAGE_EXPANSION_17_3_VERSION,
    build_wir_corpus_ingress_boundary_definition,
    build_wir_corpus_ingress_boundary_diff,
    build_wir_corpus_ingress_boundary_guard,
    build_wir_corpus_ingress_boundary_view,
)


@dataclass(frozen=True)
class WirCoverageExpansion17_3Receipt:
    current_version: str
    source_version: str
    source_wir_coverage_expansion_17_2_ready: bool
    semantic_attractor_export_wir_boundary_defined: bool
    semantic_export_frame_slice_boundary_defined: bool
    source_semantic_export_boundary_object_id: str
    source_semantic_export_frame_slice_boundary_object_id: str
    corpus_ingress_wir_boundary_defined: bool
    corpus_payload_ref_only: bool
    corpus_enters_verified_frame_slice: bool
    corpus_ingress_wir_operator_id: str
    corpus_ingress_wir_event_id: str
    corpus_ingress_wir_guard_id: str
    corpus_ingress_wir_state_verified: bool
    corpus_ingress_dump_verifier_passed: bool
    corpus_ingress_state_object_count: int
    corpus_ingress_state_relation_count: int
    expected_corpus_ingress_object_count: int
    expected_corpus_ingress_relation_count: int
    vector_score_bounded_as_evidence: bool
    external_content_bypasses_frame_guard: bool
    external_content_treated_as_truth: bool
    corpus_text_materialized: bool
    corpus_loaded: bool
    vector_connected: bool
    retrieval_started: bool
    runtime_decision_created: bool
    output_intent_created: bool
    real_output_created: bool
    memory_write_performed: bool
    semantic_memory_mutated: bool
    runtime_execution_started: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_3_ready: bool
    close_mode: str


def build_wir_coverage_expansion_17_3_sample() -> Dict[str, object]:
    """Build the 17.3 corpus ingress WIR boundary from 17.2."""

    sample_17_2 = build_wir_coverage_expansion_17_2_sample()
    semantic_view = sample_17_2["wir_semantic_attractor_export_boundary_view"]
    semantic_diff = sample_17_2["wir_semantic_attractor_export_boundary_diff"]

    corpus_definition = build_wir_corpus_ingress_boundary_definition(
        semantic_view=semantic_view,
        semantic_diff=semantic_diff,
    )
    corpus_guard = build_wir_corpus_ingress_boundary_guard(
        definition=corpus_definition,
    )
    corpus_diff = build_wir_corpus_ingress_boundary_diff(
        definition=corpus_definition,
        guard=corpus_guard,
    )
    corpus_view = build_wir_corpus_ingress_boundary_view(
        semantic_view=semantic_view,
        definition=corpus_definition,
        guard=corpus_guard,
        diff=corpus_diff,
    )

    return {
        "wir_coverage_expansion_17_2_sample": sample_17_2,
        "wir_semantic_attractor_export_boundary_view": semantic_view,
        "wir_semantic_attractor_export_boundary_diff": semantic_diff,
        "wir_corpus_ingress_boundary_definition": corpus_definition,
        "wir_corpus_ingress_boundary_guard": corpus_guard,
        "wir_corpus_ingress_boundary_diff": corpus_diff,
        "wir_corpus_ingress_boundary_view": corpus_view,
    }


def generate_wir_coverage_expansion_17_3_receipt() -> Dict[str, object]:
    """Generate the WIR-COVERAGE-EXPANSION-17.3 receipt."""

    sample = build_wir_coverage_expansion_17_3_sample()
    corpus_definition = sample["wir_corpus_ingress_boundary_definition"]
    corpus_guard = sample["wir_corpus_ingress_boundary_guard"]
    corpus_diff = sample["wir_corpus_ingress_boundary_diff"]
    corpus_view = sample["wir_corpus_ingress_boundary_view"]

    ready = all((
        corpus_view.wir_coverage_expansion_17_3_view_ready,
        corpus_definition.definition_ready,
        corpus_guard.guard_passed,
        corpus_diff.diff_ready,
        corpus_view.source_wir_coverage_expansion_17_2_ready,
        corpus_view.semantic_attractor_export_wir_boundary_defined,
        corpus_view.semantic_export_frame_slice_boundary_defined,
        corpus_view.corpus_ingress_wir_boundary_defined,
        corpus_view.corpus_payload_ref_only,
        corpus_view.corpus_enters_verified_frame_slice,
        corpus_view.corpus_ingress_wir_state_verified,
        corpus_view.corpus_ingress_dump_verifier_passed,
        not corpus_view.vector_score_bounded_as_evidence,
        not corpus_view.external_content_bypasses_frame_guard,
        not corpus_view.external_content_treated_as_truth,
        not corpus_view.corpus_text_materialized,
        not corpus_view.corpus_loaded,
        not corpus_view.vector_connected,
        not corpus_view.retrieval_started,
        not corpus_view.runtime_decision_created,
        not corpus_view.output_intent_created,
        not corpus_view.real_output_created,
        not corpus_view.memory_write_performed,
        not corpus_view.semantic_memory_mutated,
        not corpus_view.runtime_execution_started,
        not corpus_view.self_modification_performed,
    ))

    return asdict(WirCoverageExpansion17_3Receipt(
        current_version=WIR_COVERAGE_EXPANSION_17_3_VERSION,
        source_version=WIR_COVERAGE_EXPANSION_17_3_SOURCE_VERSION,
        source_wir_coverage_expansion_17_2_ready=corpus_view.source_wir_coverage_expansion_17_2_ready,
        semantic_attractor_export_wir_boundary_defined=corpus_view.semantic_attractor_export_wir_boundary_defined,
        semantic_export_frame_slice_boundary_defined=corpus_view.semantic_export_frame_slice_boundary_defined,
        source_semantic_export_boundary_object_id=corpus_definition.source_semantic_export_boundary_object_id,
        source_semantic_export_frame_slice_boundary_object_id=corpus_definition.source_semantic_export_frame_slice_boundary_object_id,
        corpus_ingress_wir_boundary_defined=corpus_view.corpus_ingress_wir_boundary_defined,
        corpus_payload_ref_only=corpus_view.corpus_payload_ref_only,
        corpus_enters_verified_frame_slice=corpus_view.corpus_enters_verified_frame_slice,
        corpus_ingress_wir_operator_id=corpus_diff.wir_operator_id,
        corpus_ingress_wir_event_id=corpus_diff.wir_event_id,
        corpus_ingress_wir_guard_id=corpus_diff.wir_guard_id,
        corpus_ingress_wir_state_verified=corpus_view.corpus_ingress_wir_state_verified,
        corpus_ingress_dump_verifier_passed=corpus_view.corpus_ingress_dump_verifier_passed,
        corpus_ingress_state_object_count=corpus_diff.state_object_count,
        corpus_ingress_state_relation_count=corpus_diff.state_relation_count,
        expected_corpus_ingress_object_count=corpus_diff.expected_object_count,
        expected_corpus_ingress_relation_count=corpus_diff.expected_relation_count,
        vector_score_bounded_as_evidence=corpus_view.vector_score_bounded_as_evidence,
        external_content_bypasses_frame_guard=corpus_view.external_content_bypasses_frame_guard,
        external_content_treated_as_truth=corpus_view.external_content_treated_as_truth,
        corpus_text_materialized=corpus_view.corpus_text_materialized,
        corpus_loaded=corpus_view.corpus_loaded,
        vector_connected=corpus_view.vector_connected,
        retrieval_started=corpus_view.retrieval_started,
        runtime_decision_created=corpus_view.runtime_decision_created,
        output_intent_created=corpus_view.output_intent_created,
        real_output_created=corpus_view.real_output_created,
        memory_write_performed=corpus_view.memory_write_performed,
        semantic_memory_mutated=corpus_view.semantic_memory_mutated,
        runtime_execution_started=corpus_view.runtime_execution_started,
        self_modification_performed=corpus_view.self_modification_performed,
        wir_coverage_expansion_17_3_ready=ready,
        close_mode="corpus_ingress_boundary_definition_only",
    ))


def main() -> None:
    receipt = generate_wir_coverage_expansion_17_3_receipt()
    print("=" * 60)
    print("=== WIR COVERAGE EXPANSION 17.3 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["wir_coverage_expansion_17_3_ready"]:
        print("WIR-COVERAGE-EXPANSION-17.3 PASSED")
    else:
        print("WIR-COVERAGE-EXPANSION-17.3 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
