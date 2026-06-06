"""Receipt for WIR-COVERAGE-EXPANSION 17.4 vector evidence boundary."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.wir_coverage_expansion_17_3 import (
    build_wir_coverage_expansion_17_3_sample,
)
from weilan.wir.coverage_expansion import (
    WIR_COVERAGE_EXPANSION_17_4_SOURCE_VERSION,
    WIR_COVERAGE_EXPANSION_17_4_VERSION,
    build_wir_vector_evidence_boundary_definition,
    build_wir_vector_evidence_boundary_diff,
    build_wir_vector_evidence_boundary_guard,
    build_wir_vector_evidence_boundary_view,
)


@dataclass(frozen=True)
class WirCoverageExpansion17_4Receipt:
    current_version: str
    source_version: str
    source_wir_coverage_expansion_17_3_ready: bool
    corpus_ingress_wir_boundary_defined: bool
    corpus_payload_ref_only: bool
    corpus_enters_verified_frame_slice: bool
    source_corpus_ingress_boundary_object_id: str
    source_corpus_frame_slice_boundary_object_id: str
    vector_evidence_wir_boundary_defined: bool
    vector_score_bounded_as_evidence: bool
    vector_score_ref_only: bool
    vector_score_enters_verified_frame_slice: bool
    vector_score_projects_to_bounded_pressure: bool
    vector_evidence_wir_operator_id: str
    vector_evidence_wir_event_id: str
    vector_evidence_wir_guard_id: str
    vector_evidence_wir_state_verified: bool
    vector_evidence_dump_verifier_passed: bool
    vector_evidence_state_object_count: int
    vector_evidence_state_relation_count: int
    expected_vector_evidence_object_count: int
    expected_vector_evidence_relation_count: int
    vector_score_treated_as_truth: bool
    vector_score_value_materialized: bool
    vector_connected: bool
    retrieval_started: bool
    corpus_loaded: bool
    external_content_bypasses_frame_guard: bool
    vector_score_creates_runtime_decision: bool
    vector_score_creates_output_intent: bool
    vector_score_creates_real_output: bool
    memory_write_performed: bool
    semantic_memory_mutated: bool
    runtime_execution_started: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_4_ready: bool
    close_mode: str


def build_wir_coverage_expansion_17_4_sample() -> Dict[str, object]:
    """Build the 17.4 vector evidence WIR boundary from 17.3."""

    sample_17_3 = build_wir_coverage_expansion_17_3_sample()
    corpus_view = sample_17_3["wir_corpus_ingress_boundary_view"]
    corpus_diff = sample_17_3["wir_corpus_ingress_boundary_diff"]

    vector_definition = build_wir_vector_evidence_boundary_definition(
        corpus_view=corpus_view,
        corpus_diff=corpus_diff,
    )
    vector_guard = build_wir_vector_evidence_boundary_guard(
        definition=vector_definition,
    )
    vector_diff = build_wir_vector_evidence_boundary_diff(
        definition=vector_definition,
        guard=vector_guard,
    )
    vector_view = build_wir_vector_evidence_boundary_view(
        corpus_view=corpus_view,
        definition=vector_definition,
        guard=vector_guard,
        diff=vector_diff,
    )

    return {
        "wir_coverage_expansion_17_3_sample": sample_17_3,
        "wir_corpus_ingress_boundary_view": corpus_view,
        "wir_corpus_ingress_boundary_diff": corpus_diff,
        "wir_vector_evidence_boundary_definition": vector_definition,
        "wir_vector_evidence_boundary_guard": vector_guard,
        "wir_vector_evidence_boundary_diff": vector_diff,
        "wir_vector_evidence_boundary_view": vector_view,
    }


def generate_wir_coverage_expansion_17_4_receipt() -> Dict[str, object]:
    """Generate the WIR-COVERAGE-EXPANSION-17.4 receipt."""

    sample = build_wir_coverage_expansion_17_4_sample()
    vector_definition = sample["wir_vector_evidence_boundary_definition"]
    vector_guard = sample["wir_vector_evidence_boundary_guard"]
    vector_diff = sample["wir_vector_evidence_boundary_diff"]
    vector_view = sample["wir_vector_evidence_boundary_view"]

    ready = all((
        vector_view.wir_coverage_expansion_17_4_view_ready,
        vector_definition.definition_ready,
        vector_guard.guard_passed,
        vector_diff.diff_ready,
        vector_view.source_wir_coverage_expansion_17_3_ready,
        vector_view.corpus_ingress_wir_boundary_defined,
        vector_view.corpus_payload_ref_only,
        vector_view.corpus_enters_verified_frame_slice,
        vector_view.vector_evidence_wir_boundary_defined,
        vector_view.vector_score_bounded_as_evidence,
        vector_view.vector_score_ref_only,
        vector_view.vector_score_enters_verified_frame_slice,
        vector_view.vector_score_projects_to_bounded_pressure,
        vector_view.vector_evidence_wir_state_verified,
        vector_view.vector_evidence_dump_verifier_passed,
        not vector_view.vector_score_treated_as_truth,
        not vector_view.vector_score_value_materialized,
        not vector_view.vector_connected,
        not vector_view.retrieval_started,
        not vector_view.corpus_loaded,
        not vector_view.external_content_bypasses_frame_guard,
        not vector_view.vector_score_creates_runtime_decision,
        not vector_view.vector_score_creates_output_intent,
        not vector_view.vector_score_creates_real_output,
        not vector_view.memory_write_performed,
        not vector_view.semantic_memory_mutated,
        not vector_view.runtime_execution_started,
        not vector_view.self_modification_performed,
    ))

    return asdict(WirCoverageExpansion17_4Receipt(
        current_version=WIR_COVERAGE_EXPANSION_17_4_VERSION,
        source_version=WIR_COVERAGE_EXPANSION_17_4_SOURCE_VERSION,
        source_wir_coverage_expansion_17_3_ready=vector_view.source_wir_coverage_expansion_17_3_ready,
        corpus_ingress_wir_boundary_defined=vector_view.corpus_ingress_wir_boundary_defined,
        corpus_payload_ref_only=vector_view.corpus_payload_ref_only,
        corpus_enters_verified_frame_slice=vector_view.corpus_enters_verified_frame_slice,
        source_corpus_ingress_boundary_object_id=vector_definition.source_corpus_ingress_boundary_object_id,
        source_corpus_frame_slice_boundary_object_id=vector_definition.source_corpus_frame_slice_boundary_object_id,
        vector_evidence_wir_boundary_defined=vector_view.vector_evidence_wir_boundary_defined,
        vector_score_bounded_as_evidence=vector_view.vector_score_bounded_as_evidence,
        vector_score_ref_only=vector_view.vector_score_ref_only,
        vector_score_enters_verified_frame_slice=vector_view.vector_score_enters_verified_frame_slice,
        vector_score_projects_to_bounded_pressure=vector_view.vector_score_projects_to_bounded_pressure,
        vector_evidence_wir_operator_id=vector_diff.wir_operator_id,
        vector_evidence_wir_event_id=vector_diff.wir_event_id,
        vector_evidence_wir_guard_id=vector_diff.wir_guard_id,
        vector_evidence_wir_state_verified=vector_view.vector_evidence_wir_state_verified,
        vector_evidence_dump_verifier_passed=vector_view.vector_evidence_dump_verifier_passed,
        vector_evidence_state_object_count=vector_diff.state_object_count,
        vector_evidence_state_relation_count=vector_diff.state_relation_count,
        expected_vector_evidence_object_count=vector_diff.expected_object_count,
        expected_vector_evidence_relation_count=vector_diff.expected_relation_count,
        vector_score_treated_as_truth=vector_view.vector_score_treated_as_truth,
        vector_score_value_materialized=vector_view.vector_score_value_materialized,
        vector_connected=vector_view.vector_connected,
        retrieval_started=vector_view.retrieval_started,
        corpus_loaded=vector_view.corpus_loaded,
        external_content_bypasses_frame_guard=vector_view.external_content_bypasses_frame_guard,
        vector_score_creates_runtime_decision=vector_view.vector_score_creates_runtime_decision,
        vector_score_creates_output_intent=vector_view.vector_score_creates_output_intent,
        vector_score_creates_real_output=vector_view.vector_score_creates_real_output,
        memory_write_performed=vector_view.memory_write_performed,
        semantic_memory_mutated=vector_view.semantic_memory_mutated,
        runtime_execution_started=vector_view.runtime_execution_started,
        self_modification_performed=vector_view.self_modification_performed,
        wir_coverage_expansion_17_4_ready=ready,
        close_mode="vector_evidence_boundary_definition_only",
    ))


def main() -> None:
    receipt = generate_wir_coverage_expansion_17_4_receipt()
    print("=" * 60)
    print("=== WIR COVERAGE EXPANSION 17.4 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["wir_coverage_expansion_17_4_ready"]:
        print("WIR-COVERAGE-EXPANSION-17.4 PASSED")
    else:
        print("WIR-COVERAGE-EXPANSION-17.4 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
