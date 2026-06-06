"""Receipt for WIR-COVERAGE-EXPANSION 17.2 semantic boundary."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.wir_coverage_expansion_17_1 import (
    build_wir_coverage_expansion_17_1_sample,
)
from weilan.wir.coverage_expansion import (
    WIR_COVERAGE_EXPANSION_17_2_SOURCE_VERSION,
    WIR_COVERAGE_EXPANSION_17_2_VERSION,
    build_wir_semantic_attractor_export_boundary_definition,
    build_wir_semantic_attractor_export_boundary_diff,
    build_wir_semantic_attractor_export_boundary_guard,
    build_wir_semantic_attractor_export_boundary_view,
)


@dataclass(frozen=True)
class WirCoverageExpansion17_2Receipt:
    current_version: str
    source_version: str
    source_wir_coverage_expansion_17_1_ready: bool
    feedback_to_next_frame_wir_boundary_defined: bool
    source_feedback_boundary_object_id: str
    semantic_attractor_export_wir_boundary_defined: bool
    semantic_attractor_boundary_defined: bool
    semantic_export_boundary_defined: bool
    semantic_export_frame_slice_boundary_defined: bool
    semantic_export_pressure_boundary_defined: bool
    semantic_boundary_wir_operator_id: str
    semantic_boundary_wir_event_id: str
    semantic_boundary_wir_guard_id: str
    semantic_boundary_wir_state_verified: bool
    semantic_boundary_dump_verifier_passed: bool
    semantic_boundary_state_object_count: int
    semantic_boundary_state_relation_count: int
    expected_semantic_boundary_object_count: int
    expected_semantic_boundary_relation_count: int
    corpus_ingress_wir_boundary_defined: bool
    vector_score_bounded_as_evidence: bool
    external_content_bypasses_frame_guard: bool
    semantic_export_treated_as_external_truth: bool
    semantic_export_reads_corpus: bool
    semantic_export_reads_vector: bool
    semantic_export_creates_runtime_decision: bool
    semantic_export_creates_output_intent: bool
    semantic_export_creates_real_output: bool
    semantic_memory_mutated: bool
    corpus_loaded: bool
    vector_connected: bool
    runtime_execution_started: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_2_ready: bool
    close_mode: str


def build_wir_coverage_expansion_17_2_sample() -> Dict[str, object]:
    """Build the 17.2 semantic attractor/export WIR boundary from 17.1."""

    sample_17_1 = build_wir_coverage_expansion_17_1_sample()
    feedback_view = sample_17_1["wir_feedback_to_next_frame_boundary_view"]
    feedback_diff = sample_17_1["wir_feedback_to_next_frame_boundary_diff"]

    semantic_definition = build_wir_semantic_attractor_export_boundary_definition(
        feedback_view=feedback_view,
        feedback_diff=feedback_diff,
    )
    semantic_guard = build_wir_semantic_attractor_export_boundary_guard(
        definition=semantic_definition,
    )
    semantic_diff = build_wir_semantic_attractor_export_boundary_diff(
        definition=semantic_definition,
        guard=semantic_guard,
    )
    semantic_view = build_wir_semantic_attractor_export_boundary_view(
        feedback_view=feedback_view,
        definition=semantic_definition,
        guard=semantic_guard,
        diff=semantic_diff,
    )

    return {
        "wir_coverage_expansion_17_1_sample": sample_17_1,
        "wir_feedback_to_next_frame_boundary_view": feedback_view,
        "wir_feedback_to_next_frame_boundary_diff": feedback_diff,
        "wir_semantic_attractor_export_boundary_definition": semantic_definition,
        "wir_semantic_attractor_export_boundary_guard": semantic_guard,
        "wir_semantic_attractor_export_boundary_diff": semantic_diff,
        "wir_semantic_attractor_export_boundary_view": semantic_view,
    }


def generate_wir_coverage_expansion_17_2_receipt() -> Dict[str, object]:
    """Generate the WIR-COVERAGE-EXPANSION-17.2 receipt."""

    sample = build_wir_coverage_expansion_17_2_sample()
    semantic_definition = sample["wir_semantic_attractor_export_boundary_definition"]
    semantic_guard = sample["wir_semantic_attractor_export_boundary_guard"]
    semantic_diff = sample["wir_semantic_attractor_export_boundary_diff"]
    semantic_view = sample["wir_semantic_attractor_export_boundary_view"]

    ready = all((
        semantic_view.wir_coverage_expansion_17_2_view_ready,
        semantic_definition.definition_ready,
        semantic_guard.guard_passed,
        semantic_diff.diff_ready,
        semantic_view.source_wir_coverage_expansion_17_1_ready,
        semantic_view.feedback_to_next_frame_wir_boundary_defined,
        semantic_view.semantic_attractor_export_wir_boundary_defined,
        semantic_view.semantic_attractor_boundary_defined,
        semantic_view.semantic_export_boundary_defined,
        semantic_view.semantic_export_frame_slice_boundary_defined,
        semantic_view.semantic_export_pressure_boundary_defined,
        semantic_view.semantic_boundary_wir_state_verified,
        semantic_view.semantic_boundary_dump_verifier_passed,
        not semantic_view.corpus_ingress_wir_boundary_defined,
        not semantic_view.vector_score_bounded_as_evidence,
        not semantic_view.external_content_bypasses_frame_guard,
        not semantic_view.semantic_export_treated_as_external_truth,
        not semantic_view.semantic_export_reads_corpus,
        not semantic_view.semantic_export_reads_vector,
        not semantic_view.semantic_export_creates_runtime_decision,
        not semantic_view.semantic_export_creates_output_intent,
        not semantic_view.semantic_export_creates_real_output,
        not semantic_view.semantic_memory_mutated,
        not semantic_view.corpus_loaded,
        not semantic_view.vector_connected,
        not semantic_view.runtime_execution_started,
        not semantic_view.self_modification_performed,
    ))

    return asdict(WirCoverageExpansion17_2Receipt(
        current_version=WIR_COVERAGE_EXPANSION_17_2_VERSION,
        source_version=WIR_COVERAGE_EXPANSION_17_2_SOURCE_VERSION,
        source_wir_coverage_expansion_17_1_ready=semantic_view.source_wir_coverage_expansion_17_1_ready,
        feedback_to_next_frame_wir_boundary_defined=semantic_view.feedback_to_next_frame_wir_boundary_defined,
        source_feedback_boundary_object_id=semantic_definition.source_feedback_boundary_object_id,
        semantic_attractor_export_wir_boundary_defined=semantic_view.semantic_attractor_export_wir_boundary_defined,
        semantic_attractor_boundary_defined=semantic_view.semantic_attractor_boundary_defined,
        semantic_export_boundary_defined=semantic_view.semantic_export_boundary_defined,
        semantic_export_frame_slice_boundary_defined=semantic_view.semantic_export_frame_slice_boundary_defined,
        semantic_export_pressure_boundary_defined=semantic_view.semantic_export_pressure_boundary_defined,
        semantic_boundary_wir_operator_id=semantic_diff.wir_operator_id,
        semantic_boundary_wir_event_id=semantic_diff.wir_event_id,
        semantic_boundary_wir_guard_id=semantic_diff.wir_guard_id,
        semantic_boundary_wir_state_verified=semantic_view.semantic_boundary_wir_state_verified,
        semantic_boundary_dump_verifier_passed=semantic_view.semantic_boundary_dump_verifier_passed,
        semantic_boundary_state_object_count=semantic_diff.state_object_count,
        semantic_boundary_state_relation_count=semantic_diff.state_relation_count,
        expected_semantic_boundary_object_count=semantic_diff.expected_object_count,
        expected_semantic_boundary_relation_count=semantic_diff.expected_relation_count,
        corpus_ingress_wir_boundary_defined=semantic_view.corpus_ingress_wir_boundary_defined,
        vector_score_bounded_as_evidence=semantic_view.vector_score_bounded_as_evidence,
        external_content_bypasses_frame_guard=semantic_view.external_content_bypasses_frame_guard,
        semantic_export_treated_as_external_truth=semantic_view.semantic_export_treated_as_external_truth,
        semantic_export_reads_corpus=semantic_view.semantic_export_reads_corpus,
        semantic_export_reads_vector=semantic_view.semantic_export_reads_vector,
        semantic_export_creates_runtime_decision=semantic_view.semantic_export_creates_runtime_decision,
        semantic_export_creates_output_intent=semantic_view.semantic_export_creates_output_intent,
        semantic_export_creates_real_output=semantic_view.semantic_export_creates_real_output,
        semantic_memory_mutated=semantic_view.semantic_memory_mutated,
        corpus_loaded=semantic_view.corpus_loaded,
        vector_connected=semantic_view.vector_connected,
        runtime_execution_started=semantic_view.runtime_execution_started,
        self_modification_performed=semantic_view.self_modification_performed,
        wir_coverage_expansion_17_2_ready=ready,
        close_mode="semantic_attractor_export_boundary_definition_only",
    ))


def main() -> None:
    receipt = generate_wir_coverage_expansion_17_2_receipt()
    print("=" * 60)
    print("=== WIR COVERAGE EXPANSION 17.2 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["wir_coverage_expansion_17_2_ready"]:
        print("WIR-COVERAGE-EXPANSION-17.2 PASSED")
    else:
        print("WIR-COVERAGE-EXPANSION-17.2 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
