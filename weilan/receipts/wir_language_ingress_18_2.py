"""Receipt for WIR-LANGUAGE-INGRESS-18.2."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.language_ingress.wir_ingress import (
    WIR_LANGUAGE_INGRESS_18_2_SOURCE_VERSION,
    WIR_LANGUAGE_INGRESS_18_2_VERSION,
    build_wir_language_ingress_definition,
    build_wir_language_ingress_diff,
    build_wir_language_ingress_guard,
    build_wir_language_ingress_view,
)
from weilan.receipts.language_ingress_18_1 import (
    build_language_ingress_18_1_sample,
    generate_language_ingress_18_1_receipt,
)


@dataclass(frozen=True)
class WirLanguageIngress182Receipt:
    current_version: str
    source_version: str
    source_language_observation_bundle_18_1_ready: bool
    source_bundle_id: str
    wir_language_ingress_ready: bool
    language_observation_wir_object_created: bool
    token_span_evidence_wir_object_created: bool
    offset_lineage_wir_relation_created: bool
    language_ingress_wir_event_created: bool
    language_ingress_guard_refs_present: bool
    wir_language_ingress_state_structurally_valid: bool
    wir_language_ingress_dump_verifier_passed: bool
    language_ingress_wir_operator_id: str
    language_ingress_wir_event_id: str
    language_ingress_wir_guard_id: str
    state_object_count: int
    expected_object_count: int
    state_relation_count: int
    expected_relation_count: int
    optional_embedding_vector_slot_wir_object_created: bool
    optional_retrieval_candidate_slot_wir_object_created: bool
    optional_parser_slot_wir_object_created: bool
    optional_logprob_uncertainty_slot_wir_object_created: bool
    optional_embedding_vector_evidence_ref_wir_object_created: bool
    optional_retrieval_candidate_ref_wir_object_created: bool
    optional_parser_evidence_ref_wir_object_created: bool
    optional_logprob_uncertainty_ref_wir_object_created: bool
    raw_text_materialized: bool
    token_text_materialized: bool
    embedding_vector_materialized: bool
    parser_label_materialized: bool
    retrieval_result_materialized: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    carrier_object_created: bool
    semantic_object_created: bool
    language_derived_carriers_created: bool
    kernel_run_started: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    close_mode: str


def build_wir_language_ingress_18_2_sample() -> Dict[str, object]:
    """Build the 18.2 WIR language ingress sample from 18.1."""

    source_18_1_receipt = generate_language_ingress_18_1_receipt()
    source_18_1_sample = build_language_ingress_18_1_sample()
    bundle = source_18_1_sample["language_observation_bundle"]
    definition = build_wir_language_ingress_definition(
        bundle=bundle,
        source_language_observation_bundle_18_1_ready=bool(
            source_18_1_receipt["language_observation_bundle_ready"]
        ),
    )
    guard = build_wir_language_ingress_guard(definition=definition)
    diff = build_wir_language_ingress_diff(definition=definition, guard=guard)
    view = build_wir_language_ingress_view(
        definition=definition,
        guard=guard,
        diff=diff,
    )
    return {
        "source_language_ingress_18_1_receipt": source_18_1_receipt,
        "source_language_ingress_18_1_sample": source_18_1_sample,
        "wir_language_ingress_definition": definition,
        "wir_language_ingress_guard": guard,
        "wir_language_ingress_diff": diff,
        "wir_language_ingress_view": view,
    }


def generate_wir_language_ingress_18_2_receipt() -> Dict[str, object]:
    """Generate the WIR-LANGUAGE-INGRESS-18.2 receipt."""

    sample = build_wir_language_ingress_18_2_sample()
    source_receipt = sample["source_language_ingress_18_1_receipt"]
    definition = sample["wir_language_ingress_definition"]
    diff = sample["wir_language_ingress_diff"]
    view = sample["wir_language_ingress_view"]

    source_language_observation_bundle_18_1_ready = bool(
        source_receipt["language_observation_bundle_ready"]
    )
    ready = all((
        source_language_observation_bundle_18_1_ready,
        view.wir_language_ingress_18_2_view_ready,
        view.wir_language_ingress_ready,
        view.language_observation_wir_object_created,
        view.token_span_evidence_wir_object_created,
        view.offset_lineage_wir_relation_created,
        view.language_ingress_wir_event_created,
        view.language_ingress_guard_refs_present,
        view.wir_language_ingress_state_structurally_valid,
        view.wir_language_ingress_dump_verifier_passed,
        diff.state_object_count == diff.expected_object_count,
        diff.state_relation_count == diff.expected_relation_count,
        view.optional_embedding_vector_slot_wir_object_created,
        view.optional_retrieval_candidate_slot_wir_object_created,
        view.optional_parser_slot_wir_object_created,
        view.optional_logprob_uncertainty_slot_wir_object_created,
        not view.optional_embedding_vector_evidence_ref_wir_object_created,
        not view.optional_retrieval_candidate_ref_wir_object_created,
        not view.optional_parser_evidence_ref_wir_object_created,
        not view.optional_logprob_uncertainty_ref_wir_object_created,
        not diff.raw_text_materialized,
        not diff.token_text_materialized,
        not diff.embedding_vector_materialized,
        not diff.parser_label_materialized,
        not diff.retrieval_result_materialized,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.carrier_object_created,
        not view.semantic_object_created,
        not view.language_derived_carriers_created,
        not view.kernel_run_started,
        not view.memory_write_performed,
        not view.runtime_execution_started,
        not view.output_created,
    ))

    return asdict(WirLanguageIngress182Receipt(
        current_version=WIR_LANGUAGE_INGRESS_18_2_VERSION,
        source_version=WIR_LANGUAGE_INGRESS_18_2_SOURCE_VERSION,
        source_language_observation_bundle_18_1_ready=source_language_observation_bundle_18_1_ready,
        source_bundle_id=definition.source_bundle_id,
        wir_language_ingress_ready=ready,
        language_observation_wir_object_created=view.language_observation_wir_object_created,
        token_span_evidence_wir_object_created=view.token_span_evidence_wir_object_created,
        offset_lineage_wir_relation_created=view.offset_lineage_wir_relation_created,
        language_ingress_wir_event_created=view.language_ingress_wir_event_created,
        language_ingress_guard_refs_present=view.language_ingress_guard_refs_present,
        wir_language_ingress_state_structurally_valid=view.wir_language_ingress_state_structurally_valid,
        wir_language_ingress_dump_verifier_passed=view.wir_language_ingress_dump_verifier_passed,
        language_ingress_wir_operator_id=diff.wir_operator_id,
        language_ingress_wir_event_id=diff.wir_event_id,
        language_ingress_wir_guard_id=diff.wir_guard_id,
        state_object_count=diff.state_object_count,
        expected_object_count=diff.expected_object_count,
        state_relation_count=diff.state_relation_count,
        expected_relation_count=diff.expected_relation_count,
        optional_embedding_vector_slot_wir_object_created=view.optional_embedding_vector_slot_wir_object_created,
        optional_retrieval_candidate_slot_wir_object_created=view.optional_retrieval_candidate_slot_wir_object_created,
        optional_parser_slot_wir_object_created=view.optional_parser_slot_wir_object_created,
        optional_logprob_uncertainty_slot_wir_object_created=view.optional_logprob_uncertainty_slot_wir_object_created,
        optional_embedding_vector_evidence_ref_wir_object_created=view.optional_embedding_vector_evidence_ref_wir_object_created,
        optional_retrieval_candidate_ref_wir_object_created=view.optional_retrieval_candidate_ref_wir_object_created,
        optional_parser_evidence_ref_wir_object_created=view.optional_parser_evidence_ref_wir_object_created,
        optional_logprob_uncertainty_ref_wir_object_created=view.optional_logprob_uncertainty_ref_wir_object_created,
        raw_text_materialized=diff.raw_text_materialized,
        token_text_materialized=diff.token_text_materialized,
        embedding_vector_materialized=diff.embedding_vector_materialized,
        parser_label_materialized=diff.parser_label_materialized,
        retrieval_result_materialized=diff.retrieval_result_materialized,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        carrier_object_created=view.carrier_object_created,
        semantic_object_created=view.semantic_object_created,
        language_derived_carriers_created=view.language_derived_carriers_created,
        kernel_run_started=view.kernel_run_started,
        memory_write_performed=view.memory_write_performed,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        close_mode="wir_language_ingress_18_2_observation_admission_only_no_carrier_or_semantic",
    ))


def main() -> None:
    receipt = generate_wir_language_ingress_18_2_receipt()
    print("=" * 60)
    print("=== WIR LANGUAGE INGRESS 18.2 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["wir_language_ingress_ready"]:
        print("WIR-LANGUAGE-INGRESS-18.2 PASSED")
    else:
        print("WIR-LANGUAGE-INGRESS-18.2 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
