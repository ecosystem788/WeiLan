"""Receipt for LANGUAGE-OBSERVATION-BUNDLE-18.1."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.language_ingress.bundle import (
    LANGUAGE_OBSERVATION_BUNDLE_18_1_SOURCE_VERSION,
    LANGUAGE_OBSERVATION_BUNDLE_18_1_VERSION,
    build_language_observation_bundle,
    build_language_observation_bundle_guard,
    build_language_observation_bundle_view,
    build_language_observation_source,
    build_mock_tokenizer_span_offset_evidence_ref,
)
from weilan.receipts.sensation_frame_reposition_18_0 import (
    build_sensation_frame_reposition_18_0_sample,
    generate_sensation_frame_reposition_18_0_receipt,
)


@dataclass(frozen=True)
class LanguageIngress181Receipt:
    current_version: str
    source_version: str
    source_sensation_frame_reposition_18_0_ready: bool
    source_sensation_frame_id: str
    source_sensation_quantum_id: str
    source_payload_ref: str
    source_working_frame_language_slice_id: str
    language_observation_bundle_ready: bool
    source_is_sensation_frame: bool
    source_working_frame_language_slice_ready: bool
    tokenizer_span_offset_evidence_ref_created: bool
    offset_lineage_ref_created: bool
    token_count: int
    span_count: int
    optional_embedding_vector_evidence_slot_defined: bool
    optional_embedding_vector_evidence_ref_created: bool
    optional_retrieval_candidate_slot_defined: bool
    optional_retrieval_candidate_ref_created: bool
    optional_parser_evidence_slot_defined: bool
    optional_parser_evidence_ref_created: bool
    optional_logprob_uncertainty_slot_defined: bool
    optional_logprob_uncertainty_ref_created: bool
    payload_ref_only_design_preserved: bool
    library_output_enters_sensation_frame: bool
    raw_text_materialized: bool
    token_text_materialized: bool
    embedding_vector_materialized: bool
    parser_label_materialized: bool
    retrieval_result_materialized: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    wir_language_ingress_created: bool
    language_derived_carriers_created: bool
    kernel_run_started: bool
    close_mode: str


def build_language_ingress_18_1_sample() -> Dict[str, object]:
    """Build the 18.1 observation bundle from the 18.0 sample."""

    source_18_0_receipt = generate_sensation_frame_reposition_18_0_receipt()
    source_18_0_sample = build_sensation_frame_reposition_18_0_sample()
    sensation_frame = source_18_0_sample["sensation_frame"]
    sensation_quantum = source_18_0_sample["sensation_quantum"]
    projected_language_slice = source_18_0_sample["projected_working_frame_language_slice"]

    source = build_language_observation_source(
        source_sensation_frame_id=sensation_frame.frame_id,
        source_sensation_quantum_id=sensation_quantum.quantum_id,
        source_payload_ref=sensation_frame.source_payload_ref,
        source_working_frame_language_slice_id=projected_language_slice.slice_id,
        source_working_frame_language_slice_kind=projected_language_slice.slice_kind,
        source_working_frame_language_slice_ready=projected_language_slice.slice_ready,
        source_sensation_frame_reposition_18_0_ready=bool(
            source_18_0_receipt["sensation_frame_reposition_18_0_ready"]
        ),
    )
    tokenizer_evidence = build_mock_tokenizer_span_offset_evidence_ref(source=source)
    bundle = build_language_observation_bundle(
        source=source,
        tokenizer_span_offset_evidence_ref=tokenizer_evidence,
    )
    library_output_enters_sensation_frame = bool(
        source_18_0_receipt["library_output_enters_sensation_frame"]
    )
    guard = build_language_observation_bundle_guard(
        bundle=bundle,
        library_output_enters_sensation_frame=library_output_enters_sensation_frame,
    )
    view = build_language_observation_bundle_view(
        bundle=bundle,
        guard=guard,
        library_output_enters_sensation_frame=library_output_enters_sensation_frame,
    )
    return {
        "source_sensation_frame_reposition_18_0_receipt": source_18_0_receipt,
        "source_sensation_frame_reposition_18_0_sample": source_18_0_sample,
        "language_observation_source": source,
        "tokenizer_span_offset_evidence_ref": tokenizer_evidence,
        "language_observation_bundle": bundle,
        "language_observation_bundle_guard": guard,
        "language_observation_bundle_view": view,
    }


def generate_language_ingress_18_1_receipt() -> Dict[str, object]:
    """Generate the LANGUAGE-OBSERVATION-BUNDLE-18.1 receipt."""

    sample = build_language_ingress_18_1_sample()

    source_receipt = sample["source_sensation_frame_reposition_18_0_receipt"]
    source = sample["language_observation_source"]
    evidence = sample["tokenizer_span_offset_evidence_ref"]
    view = sample["language_observation_bundle_view"]

    source_sensation_frame_reposition_18_0_ready = bool(
        source_receipt["sensation_frame_reposition_18_0_ready"]
    )
    offset_lineage_ref_created = bool(evidence.offset_lineage_ref)
    ready = all((
        source_sensation_frame_reposition_18_0_ready,
        view.language_observation_bundle_18_1_view_ready,
        view.language_observation_bundle_ready,
        view.source_is_sensation_frame,
        view.source_working_frame_language_slice_ready,
        view.tokenizer_span_offset_evidence_ref_created,
        offset_lineage_ref_created,
        evidence.token_count > 0,
        evidence.span_count > 0,
        view.optional_embedding_vector_evidence_slot_defined,
        not view.optional_embedding_vector_evidence_ref_created,
        view.optional_retrieval_candidate_slot_defined,
        not view.optional_retrieval_candidate_ref_created,
        view.optional_parser_evidence_slot_defined,
        not view.optional_parser_evidence_ref_created,
        view.optional_logprob_uncertainty_slot_defined,
        not view.optional_logprob_uncertainty_ref_created,
        view.payload_ref_only_design_preserved,
        not view.library_output_enters_sensation_frame,
        not view.raw_text_materialized,
        not view.token_text_materialized,
        not view.embedding_vector_materialized,
        not view.parser_label_materialized,
        not view.retrieval_result_materialized,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.memory_write_performed,
        not view.runtime_execution_started,
        not view.output_created,
        not view.wir_language_ingress_created,
        not view.language_derived_carriers_created,
        not view.kernel_run_started,
    ))

    return asdict(LanguageIngress181Receipt(
        current_version=LANGUAGE_OBSERVATION_BUNDLE_18_1_VERSION,
        source_version=LANGUAGE_OBSERVATION_BUNDLE_18_1_SOURCE_VERSION,
        source_sensation_frame_reposition_18_0_ready=source_sensation_frame_reposition_18_0_ready,
        source_sensation_frame_id=source.source_sensation_frame_id,
        source_sensation_quantum_id=source.source_sensation_quantum_id,
        source_payload_ref=source.source_payload_ref,
        source_working_frame_language_slice_id=source.source_working_frame_language_slice_id,
        language_observation_bundle_ready=ready,
        source_is_sensation_frame=view.source_is_sensation_frame,
        source_working_frame_language_slice_ready=view.source_working_frame_language_slice_ready,
        tokenizer_span_offset_evidence_ref_created=view.tokenizer_span_offset_evidence_ref_created,
        offset_lineage_ref_created=offset_lineage_ref_created,
        token_count=evidence.token_count,
        span_count=evidence.span_count,
        optional_embedding_vector_evidence_slot_defined=view.optional_embedding_vector_evidence_slot_defined,
        optional_embedding_vector_evidence_ref_created=view.optional_embedding_vector_evidence_ref_created,
        optional_retrieval_candidate_slot_defined=view.optional_retrieval_candidate_slot_defined,
        optional_retrieval_candidate_ref_created=view.optional_retrieval_candidate_ref_created,
        optional_parser_evidence_slot_defined=view.optional_parser_evidence_slot_defined,
        optional_parser_evidence_ref_created=view.optional_parser_evidence_ref_created,
        optional_logprob_uncertainty_slot_defined=view.optional_logprob_uncertainty_slot_defined,
        optional_logprob_uncertainty_ref_created=view.optional_logprob_uncertainty_ref_created,
        payload_ref_only_design_preserved=view.payload_ref_only_design_preserved,
        library_output_enters_sensation_frame=view.library_output_enters_sensation_frame,
        raw_text_materialized=view.raw_text_materialized,
        token_text_materialized=view.token_text_materialized,
        embedding_vector_materialized=view.embedding_vector_materialized,
        parser_label_materialized=view.parser_label_materialized,
        retrieval_result_materialized=view.retrieval_result_materialized,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        memory_write_performed=view.memory_write_performed,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        wir_language_ingress_created=view.wir_language_ingress_created,
        language_derived_carriers_created=view.language_derived_carriers_created,
        kernel_run_started=view.kernel_run_started,
        close_mode="language_observation_bundle_18_1_observation_only_no_wir_ingress",
    ))


def main() -> None:
    receipt = generate_language_ingress_18_1_receipt()
    print("=" * 60)
    print("=== LANGUAGE OBSERVATION BUNDLE 18.1 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["language_observation_bundle_ready"]:
        print("LANGUAGE-OBSERVATION-BUNDLE-18.1 PASSED")
    else:
        print("LANGUAGE-OBSERVATION-BUNDLE-18.1 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
