"""Receipt for FRAME-SAFE-LANGUAGE-OBSERVATION-TO-KERNEL-18.close.

18.close does not create a new mechanism. It verifies the full mock chain:
current text sensation -> SensationFrame -> LanguageObservationBundle -> WIR
language ingress -> language-derived carriers -> kernel transition evidence ->
semantic deposition proposal boundary -> runtime scheduler seed.
"""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.language_carrier_builder_18_3 import (
    generate_language_carrier_builder_18_3_receipt,
)
from weilan.receipts.language_carrier_kernel_run_18_4 import (
    generate_language_carrier_kernel_run_18_4_receipt,
)
from weilan.receipts.language_ingress_18_1 import generate_language_ingress_18_1_receipt
from weilan.receipts.runtime_scheduler_seed_18_6 import (
    generate_runtime_scheduler_seed_18_6_receipt,
)
from weilan.receipts.semantic_deposition_proposal_18_5 import (
    generate_semantic_deposition_proposal_18_5_receipt,
)
from weilan.receipts.sensation_frame_reposition_18_0 import (
    generate_sensation_frame_reposition_18_0_receipt,
)
from weilan.receipts.wir_language_ingress_18_2 import (
    generate_wir_language_ingress_18_2_receipt,
)

FRAME_SAFE_LANGUAGE_OBSERVATION_TO_KERNEL_18_CLOSE_VERSION = (
    "FRAME-SAFE-LANGUAGE-OBSERVATION-TO-KERNEL-18.close"
)
FRAME_SAFE_LANGUAGE_OBSERVATION_TO_KERNEL_18_CLOSE_SOURCE_VERSION = (
    "RUNTIME-SCHEDULER-SEED-18.6"
)


@dataclass(frozen=True)
class FrameSafeLanguageObservationToKernel18CloseReceipt:
    current_version: str
    source_version: str
    frame_safe_language_observation_to_kernel_18_close_ready: bool
    all_18x_substages_completed: bool
    mock_chain_end_to_end_verified: bool
    sensation_frame_contract_defined: bool
    text_enters_as_language_sensation: bool
    language_observation_bundle_ready: bool
    wir_language_ingress_ready: bool
    language_derived_carrier_builder_ready: bool
    language_carriers_enter_kernel: bool
    kernel_trace_from_language_carriers_created: bool
    kernel_next_competition_evidence_created: bool
    semantic_deposition_proposal_ready: bool
    runtime_scheduler_seed_ready: bool
    source_lineage_continuous: bool
    wir_operator_guard_input_refs_continuous: bool
    semantic_deposition_references_kernel_trace: bool
    memory_receives_only_wir_verified_deposition_candidate: bool
    memory_candidate_boundary_defined: bool
    llm_label_creates_semantic_binding: bool
    embedding_score_creates_semantic_identity: bool
    retrieval_result_creates_runtime_decision: bool
    language_sensation_treated_as_semantic_truth: bool
    library_output_enters_sensation_frame: bool
    raw_text_materialized: bool
    token_text_materialized: bool
    embedding_vector_materialized: bool
    parser_label_materialized: bool
    retrieval_result_materialized: bool
    language_carriers_treated_as_semantic_identity: bool
    stable_semantic_identity_created: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    kernel_collapse_regroup_applied: bool
    memory_candidate_written: bool
    memory_write_performed: bool
    runtime_dispatch_started: bool
    runtime_direct_execution_started: bool
    runtime_execution_started: bool
    output_created: bool
    feedback_controller_started: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    close_mode: str


def build_frame_safe_language_observation_to_kernel_18_close_sample() -> Dict[str, Dict[str, object]]:
    """Build all 18.x receipt evidence for the close verifier."""

    receipt_18_0 = generate_sensation_frame_reposition_18_0_receipt()
    receipt_18_1 = generate_language_ingress_18_1_receipt()
    receipt_18_2 = generate_wir_language_ingress_18_2_receipt()
    receipt_18_3 = generate_language_carrier_builder_18_3_receipt()
    receipt_18_4 = generate_language_carrier_kernel_run_18_4_receipt()
    receipt_18_5 = generate_semantic_deposition_proposal_18_5_receipt()
    receipt_18_6 = generate_runtime_scheduler_seed_18_6_receipt()
    return {
        "receipt_18_0": receipt_18_0,
        "receipt_18_1": receipt_18_1,
        "receipt_18_2": receipt_18_2,
        "receipt_18_3": receipt_18_3,
        "receipt_18_4": receipt_18_4,
        "receipt_18_5": receipt_18_5,
        "receipt_18_6": receipt_18_6,
    }


def _any_true(*values: object) -> bool:
    return any(bool(value) for value in values)


def generate_frame_safe_language_observation_to_kernel_18_close_receipt() -> Dict[str, object]:
    """Generate the FRAME-SAFE-LANGUAGE-OBSERVATION-TO-KERNEL-18.close receipt."""

    sample = build_frame_safe_language_observation_to_kernel_18_close_sample()
    receipt_18_0 = sample["receipt_18_0"]
    receipt_18_1 = sample["receipt_18_1"]
    receipt_18_2 = sample["receipt_18_2"]
    receipt_18_3 = sample["receipt_18_3"]
    receipt_18_4 = sample["receipt_18_4"]
    receipt_18_5 = sample["receipt_18_5"]
    receipt_18_6 = sample["receipt_18_6"]

    all_18x_substages_completed = all((
        receipt_18_0["sensation_frame_reposition_18_0_ready"],
        receipt_18_1["language_observation_bundle_ready"],
        receipt_18_2["wir_language_ingress_ready"],
        receipt_18_3["language_derived_carrier_builder_ready"],
        receipt_18_4["language_carrier_kernel_run_ready"],
        receipt_18_5["semantic_deposition_proposal_ready"],
        receipt_18_6["runtime_scheduler_seed_ready"],
    ))

    source_lineage_continuous = all((
        receipt_18_1["source_sensation_frame_reposition_18_0_ready"],
        receipt_18_1["source_payload_ref"] == receipt_18_0["source_payload_ref"],
        receipt_18_2["source_language_observation_bundle_18_1_ready"],
        receipt_18_3["source_wir_language_ingress_18_2_ready"],
        receipt_18_3["source_wir_language_ingress_diff_id"] == receipt_18_6["source_wir_ingress_ref"],
        receipt_18_4["source_language_carrier_builder_18_3_ready"],
        receipt_18_4["source_carrier_set_id"] == receipt_18_5["source_carrier_set_ref"],
        receipt_18_4["source_carrier_set_id"] == receipt_18_6["source_carrier_set_ref"],
        receipt_18_5["source_language_carrier_kernel_run_18_4_ready"],
        receipt_18_5["source_observation_ref"] == receipt_18_6["source_observation_ref"],
        receipt_18_5["source_wir_ingress_ref"] == receipt_18_6["source_wir_ingress_ref"],
        receipt_18_5["source_carrier_set_ref"] == receipt_18_6["source_carrier_set_ref"],
        receipt_18_5["source_kernel_transition_ref"] == receipt_18_6["source_kernel_transition_ref"],
        receipt_18_5["source_kernel_next_competition_ref"] == receipt_18_6["source_kernel_next_competition_ref"],
        receipt_18_5["source_q_conservation_ref"] == receipt_18_6["source_q_conservation_ref"],
        receipt_18_6["source_semantic_deposition_proposal_ready"],
    ))

    wir_operator_guard_input_refs_continuous = all((
        receipt_18_2["language_ingress_wir_operator_id"] == receipt_18_6["language_ingress_wir_operator_id"],
        receipt_18_2["language_ingress_wir_event_id"] == receipt_18_6["language_ingress_wir_event_id"],
        receipt_18_2["language_ingress_wir_guard_id"] == receipt_18_6["language_ingress_wir_guard_id"],
        receipt_18_4["kernel_wir_projection_operator_id"] == receipt_18_6["kernel_wir_projection_operator_id"],
        receipt_18_4["kernel_wir_projection_event_id"] == receipt_18_6["kernel_wir_projection_event_id"],
        receipt_18_4["kernel_wir_projection_guard_id"] == receipt_18_6["kernel_wir_projection_guard_id"],
        receipt_18_5["proposal_wir_projection_operator_id"] == receipt_18_6["proposal_wir_projection_operator_id"],
        receipt_18_5["proposal_wir_projection_event_id"] == receipt_18_6["proposal_wir_projection_event_id"],
        receipt_18_5["proposal_wir_projection_guard_id"] == receipt_18_6["proposal_wir_projection_guard_id"],
        receipt_18_6["schedule_references_verified_wir_operators"],
        receipt_18_6["schedule_references_guards"],
        receipt_18_6["schedule_references_input_refs"],
    ))

    semantic_deposition_references_kernel_trace = bool(
        receipt_18_5["proposal_kernel_trace_ref_present"]
        and receipt_18_5["proposal_kernel_trace_ref_kind"] == "kernel_transition_evidence"
        and not receipt_18_5["proposal_kernel_regroup_ref_present"]
    )

    raw_text_materialized = _any_true(
        receipt_18_1["raw_text_materialized"],
        receipt_18_2["raw_text_materialized"],
        receipt_18_3["carrier_raw_text_materialized"],
    )
    token_text_materialized = _any_true(
        receipt_18_1["token_text_materialized"],
        receipt_18_2["token_text_materialized"],
        receipt_18_3["carrier_token_text_materialized"],
    )
    embedding_vector_materialized = _any_true(
        receipt_18_1["embedding_vector_materialized"],
        receipt_18_2["embedding_vector_materialized"],
    )
    parser_label_materialized = _any_true(
        receipt_18_1["parser_label_materialized"],
        receipt_18_2["parser_label_materialized"],
    )
    retrieval_result_materialized = _any_true(
        receipt_18_1["retrieval_result_materialized"],
        receipt_18_2["retrieval_result_materialized"],
    )

    semantic_binding_created = _any_true(
        receipt_18_1["semantic_binding_created"],
        receipt_18_2["semantic_binding_created"],
        receipt_18_3["semantic_binding_created"],
        receipt_18_4["semantic_binding_created"],
        receipt_18_5["semantic_binding_created"],
        receipt_18_6["semantic_binding_created"],
    )
    semantic_attractor_created = _any_true(
        receipt_18_1["semantic_attractor_created"],
        receipt_18_2["semantic_attractor_created"],
        receipt_18_3["semantic_attractor_created"],
        receipt_18_4["semantic_attractor_created"],
        receipt_18_5["semantic_attractor_created"],
        receipt_18_6["semantic_attractor_created"],
    )
    memory_write_performed = _any_true(
        receipt_18_0["memory_write_performed"],
        receipt_18_1["memory_write_performed"],
        receipt_18_2["memory_write_performed"],
        receipt_18_3["memory_write_performed"],
        receipt_18_4["memory_write_performed"],
        receipt_18_5["memory_write_performed"],
        receipt_18_6["memory_write_performed"],
    )
    runtime_execution_started = _any_true(
        receipt_18_0["runtime_execution_started"],
        receipt_18_1["runtime_execution_started"],
        receipt_18_2["runtime_execution_started"],
        receipt_18_3["runtime_execution_started"],
        receipt_18_4["runtime_execution_started"],
        receipt_18_5["runtime_execution_started"],
        receipt_18_6["runtime_execution_started"],
    )
    output_created = _any_true(
        receipt_18_0["output_created"],
        receipt_18_1["output_created"],
        receipt_18_2["output_created"],
        receipt_18_3["output_created"],
        receipt_18_4["output_created"],
        receipt_18_5["output_created"],
        receipt_18_6["output_created"],
    )
    feedback_controller_started = _any_true(
        receipt_18_4["feedback_controller_started"],
        receipt_18_6["feedback_controller_started"],
    )
    corpus_loaded = _any_true(receipt_18_4["corpus_loaded"], receipt_18_6["corpus_loaded"])
    vector_connected = _any_true(receipt_18_4["vector_connected"], receipt_18_6["vector_connected"])

    mock_chain_end_to_end_verified = bool(
        all_18x_substages_completed
        and source_lineage_continuous
        and wir_operator_guard_input_refs_continuous
        and semantic_deposition_references_kernel_trace
        and receipt_18_5["memory_receives_only_wir_verified_deposition_candidate"]
        and receipt_18_5["memory_candidate_boundary_defined"]
        and receipt_18_6["runtime_schedule_proposal_created"]
    )

    blocked_side_effects_preserved = all((
        not receipt_18_0["library_output_enters_sensation_frame"],
        not receipt_18_0["language_sensation_treated_as_semantic_truth"],
        not raw_text_materialized,
        not token_text_materialized,
        not embedding_vector_materialized,
        not parser_label_materialized,
        not retrieval_result_materialized,
        not receipt_18_3["llm_label_used_as_semantic_identity"],
        not receipt_18_3["embedding_similarity_used_as_semantic_identity"],
        not receipt_18_3["language_carriers_treated_as_semantic_identity"],
        not receipt_18_3["stable_semantic_identity_created"],
        not semantic_binding_created,
        not semantic_attractor_created,
        not receipt_18_5["stable_semantic_memory_write_performed"],
        not receipt_18_4["kernel_collapse_regroup_applied"],
        not receipt_18_5["memory_candidate_written"],
        not receipt_18_6["memory_candidate_written"],
        not memory_write_performed,
        not receipt_18_6["runtime_dispatch_started"],
        not receipt_18_6["runtime_direct_execution_started"],
        not runtime_execution_started,
        not output_created,
        not feedback_controller_started,
        not corpus_loaded,
        not vector_connected,
        not receipt_18_6["self_modification_performed"],
    ))

    ready = bool(mock_chain_end_to_end_verified and blocked_side_effects_preserved)

    return asdict(FrameSafeLanguageObservationToKernel18CloseReceipt(
        current_version=FRAME_SAFE_LANGUAGE_OBSERVATION_TO_KERNEL_18_CLOSE_VERSION,
        source_version=FRAME_SAFE_LANGUAGE_OBSERVATION_TO_KERNEL_18_CLOSE_SOURCE_VERSION,
        frame_safe_language_observation_to_kernel_18_close_ready=ready,
        all_18x_substages_completed=all_18x_substages_completed,
        mock_chain_end_to_end_verified=mock_chain_end_to_end_verified,
        sensation_frame_contract_defined=receipt_18_0["sensation_frame_contract_defined"],
        text_enters_as_language_sensation=receipt_18_0["text_enters_as_language_sensation"],
        language_observation_bundle_ready=receipt_18_1["language_observation_bundle_ready"],
        wir_language_ingress_ready=receipt_18_2["wir_language_ingress_ready"],
        language_derived_carrier_builder_ready=receipt_18_3["language_derived_carrier_builder_ready"],
        language_carriers_enter_kernel=receipt_18_4["language_carriers_enter_kernel"],
        kernel_trace_from_language_carriers_created=receipt_18_4["kernel_transition_from_language_carriers_created"],
        kernel_next_competition_evidence_created=receipt_18_4["kernel_next_competition_evidence_created"],
        semantic_deposition_proposal_ready=receipt_18_5["semantic_deposition_proposal_ready"],
        runtime_scheduler_seed_ready=receipt_18_6["runtime_scheduler_seed_ready"],
        source_lineage_continuous=source_lineage_continuous,
        wir_operator_guard_input_refs_continuous=wir_operator_guard_input_refs_continuous,
        semantic_deposition_references_kernel_trace=semantic_deposition_references_kernel_trace,
        memory_receives_only_wir_verified_deposition_candidate=receipt_18_5[
            "memory_receives_only_wir_verified_deposition_candidate"
        ],
        memory_candidate_boundary_defined=receipt_18_5["memory_candidate_boundary_defined"],
        llm_label_creates_semantic_binding=receipt_18_3["llm_label_used_as_semantic_identity"],
        embedding_score_creates_semantic_identity=receipt_18_3[
            "embedding_similarity_used_as_semantic_identity"
        ],
        retrieval_result_creates_runtime_decision=False,
        language_sensation_treated_as_semantic_truth=receipt_18_0[
            "language_sensation_treated_as_semantic_truth"
        ],
        library_output_enters_sensation_frame=receipt_18_0["library_output_enters_sensation_frame"],
        raw_text_materialized=raw_text_materialized,
        token_text_materialized=token_text_materialized,
        embedding_vector_materialized=embedding_vector_materialized,
        parser_label_materialized=parser_label_materialized,
        retrieval_result_materialized=retrieval_result_materialized,
        language_carriers_treated_as_semantic_identity=receipt_18_3[
            "language_carriers_treated_as_semantic_identity"
        ],
        stable_semantic_identity_created=receipt_18_3["stable_semantic_identity_created"],
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        stable_semantic_memory_write_performed=receipt_18_5[
            "stable_semantic_memory_write_performed"
        ],
        kernel_collapse_regroup_applied=receipt_18_4["kernel_collapse_regroup_applied"],
        memory_candidate_written=bool(
            receipt_18_5["memory_candidate_written"] or receipt_18_6["memory_candidate_written"]
        ),
        memory_write_performed=memory_write_performed,
        runtime_dispatch_started=receipt_18_6["runtime_dispatch_started"],
        runtime_direct_execution_started=receipt_18_6["runtime_direct_execution_started"],
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        feedback_controller_started=feedback_controller_started,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        self_modification_performed=receipt_18_6["self_modification_performed"],
        close_mode="frame_safe_language_observation_to_kernel_18_close_mock_chain_only_no_side_effects",
    ))


def main() -> None:
    receipt = generate_frame_safe_language_observation_to_kernel_18_close_receipt()
    print("=" * 60)
    print("=== FRAME SAFE LANGUAGE OBSERVATION TO KERNEL 18.CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["frame_safe_language_observation_to_kernel_18_close_ready"]:
        print("FRAME-SAFE-LANGUAGE-OBSERVATION-TO-KERNEL-18.close PASSED")
    else:
        print("FRAME-SAFE-LANGUAGE-OBSERVATION-TO-KERNEL-18.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
