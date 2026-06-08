"""Receipt for LANGUAGE-CARRIER-BUILDER-18.3."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.language_ingress.carrier_builder import (
    LANGUAGE_CARRIER_BUILDER_18_3_SOURCE_VERSION,
    LANGUAGE_CARRIER_BUILDER_18_3_VERSION,
    build_language_carrier_builder_guard,
    build_language_carrier_builder_view,
    build_language_derived_carrier_set,
)
from weilan.receipts.wir_language_ingress_18_2 import (
    build_wir_language_ingress_18_2_sample,
    generate_wir_language_ingress_18_2_receipt,
)


@dataclass(frozen=True)
class LanguageCarrierBuilder183Receipt:
    current_version: str
    source_version: str
    source_wir_language_ingress_18_2_ready: bool
    source_wir_language_ingress_diff_id: str
    language_derived_carrier_builder_ready: bool
    language_derived_carrier_set_created: bool
    carrier_count: int
    carrier_count_gt_zero: bool
    carrier_source_refs_present: bool
    carrier_q_normalized: bool
    carrier_q_conserved: bool
    carrier_payload_ref_only: bool
    carrier_void_guard_passed: bool
    q_initialization_mode: str
    optional_embedding_slot_preserved: bool
    embedding_evidence_ref_consumed: bool
    carrier_raw_text_materialized: bool
    carrier_token_text_materialized: bool
    llm_label_used_as_semantic_identity: bool
    embedding_similarity_used_as_semantic_identity: bool
    language_carriers_treated_as_semantic_identity: bool
    stable_semantic_identity_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    semantic_deposition_proposal_created: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    kernel_run_started: bool
    kernel_trace_from_language_carriers_created: bool
    close_mode: str


def build_language_carrier_builder_18_3_sample() -> Dict[str, object]:
    """Build the 18.3 carrier builder sample from 18.2."""

    source_18_2_receipt = generate_wir_language_ingress_18_2_receipt()
    source_18_2_sample = build_wir_language_ingress_18_2_sample()
    ingress_diff = source_18_2_sample["wir_language_ingress_diff"]
    ingress_view = source_18_2_sample["wir_language_ingress_view"]
    carrier_set = build_language_derived_carrier_set(
        ingress_view=ingress_view,
        ingress_diff=ingress_diff,
    )
    guard = build_language_carrier_builder_guard(
        carrier_set=carrier_set,
        source_wir_language_ingress_18_2_ready=bool(
            source_18_2_receipt["wir_language_ingress_ready"]
        ),
    )
    view = build_language_carrier_builder_view(
        carrier_set=carrier_set,
        guard=guard,
    )
    return {
        "source_wir_language_ingress_18_2_receipt": source_18_2_receipt,
        "source_wir_language_ingress_18_2_sample": source_18_2_sample,
        "language_derived_carrier_set": carrier_set,
        "language_carrier_builder_guard": guard,
        "language_carrier_builder_view": view,
    }


def generate_language_carrier_builder_18_3_receipt() -> Dict[str, object]:
    """Generate the LANGUAGE-CARRIER-BUILDER-18.3 receipt."""

    sample = build_language_carrier_builder_18_3_sample()
    source_receipt = sample["source_wir_language_ingress_18_2_receipt"]
    carrier_set = sample["language_derived_carrier_set"]
    view = sample["language_carrier_builder_view"]

    source_wir_language_ingress_18_2_ready = bool(
        source_receipt["wir_language_ingress_ready"]
    )
    ready = all((
        source_wir_language_ingress_18_2_ready,
        view.language_carrier_builder_18_3_view_ready,
        view.language_derived_carrier_builder_ready,
        view.language_derived_carrier_set_created,
        view.carrier_count_gt_zero,
        view.carrier_source_refs_present,
        view.carrier_q_normalized,
        view.carrier_q_conserved,
        view.carrier_payload_ref_only,
        view.carrier_void_guard_passed,
        view.optional_embedding_slot_preserved,
        not view.embedding_evidence_ref_consumed,
        not view.carrier_raw_text_materialized,
        not view.carrier_token_text_materialized,
        not view.llm_label_used_as_semantic_identity,
        not view.embedding_similarity_used_as_semantic_identity,
        not view.language_carriers_treated_as_semantic_identity,
        not view.stable_semantic_identity_created,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.semantic_deposition_proposal_created,
        not view.memory_write_performed,
        not view.runtime_execution_started,
        not view.output_created,
        not view.kernel_run_started,
        not view.kernel_trace_from_language_carriers_created,
    ))

    return asdict(LanguageCarrierBuilder183Receipt(
        current_version=LANGUAGE_CARRIER_BUILDER_18_3_VERSION,
        source_version=LANGUAGE_CARRIER_BUILDER_18_3_SOURCE_VERSION,
        source_wir_language_ingress_18_2_ready=source_wir_language_ingress_18_2_ready,
        source_wir_language_ingress_diff_id=carrier_set.source_wir_language_ingress_diff_id,
        language_derived_carrier_builder_ready=ready,
        language_derived_carrier_set_created=view.language_derived_carrier_set_created,
        carrier_count=view.carrier_count,
        carrier_count_gt_zero=view.carrier_count_gt_zero,
        carrier_source_refs_present=view.carrier_source_refs_present,
        carrier_q_normalized=view.carrier_q_normalized,
        carrier_q_conserved=view.carrier_q_conserved,
        carrier_payload_ref_only=view.carrier_payload_ref_only,
        carrier_void_guard_passed=view.carrier_void_guard_passed,
        q_initialization_mode=carrier_set.q_initialization_mode,
        optional_embedding_slot_preserved=view.optional_embedding_slot_preserved,
        embedding_evidence_ref_consumed=view.embedding_evidence_ref_consumed,
        carrier_raw_text_materialized=view.carrier_raw_text_materialized,
        carrier_token_text_materialized=view.carrier_token_text_materialized,
        llm_label_used_as_semantic_identity=view.llm_label_used_as_semantic_identity,
        embedding_similarity_used_as_semantic_identity=view.embedding_similarity_used_as_semantic_identity,
        language_carriers_treated_as_semantic_identity=view.language_carriers_treated_as_semantic_identity,
        stable_semantic_identity_created=view.stable_semantic_identity_created,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        semantic_deposition_proposal_created=view.semantic_deposition_proposal_created,
        memory_write_performed=view.memory_write_performed,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        kernel_run_started=view.kernel_run_started,
        kernel_trace_from_language_carriers_created=view.kernel_trace_from_language_carriers_created,
        close_mode="language_carrier_builder_18_3_carrier_set_only_no_kernel_run",
    ))


def main() -> None:
    receipt = generate_language_carrier_builder_18_3_receipt()
    print("=" * 60)
    print("=== LANGUAGE CARRIER BUILDER 18.3 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["language_derived_carrier_builder_ready"]:
        print("LANGUAGE-CARRIER-BUILDER-18.3 PASSED")
    else:
        print("LANGUAGE-CARRIER-BUILDER-18.3 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
