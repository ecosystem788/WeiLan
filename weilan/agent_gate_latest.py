"""Latest lightweight verification gate for WeiLan development.

This gate intentionally checks only the current semantic deposition memory chain
instead of replaying the full historical agent gate. Use it during day-to-day
19.x development. Keep `weilan.agent_gate` as the full historical gate for close
or major validation passes.
"""

import time
from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_deposition_memory_admission_19_0 import (
    generate_semantic_deposition_memory_admission_19_0_receipt,
)
from weilan.receipts.semantic_memory_candidate_record_19_1 import (
    generate_semantic_memory_candidate_record_19_1_receipt,
)
from weilan.receipts.semantic_candidate_store_index_19_2 import (
    generate_semantic_candidate_store_index_19_2_receipt,
)
from weilan.receipts.semantic_candidate_strengthening_19_3 import (
    generate_semantic_candidate_strengthening_19_3_receipt,
)


@dataclass(frozen=True)
class LatestAgentGateResult:
    gate_id: str
    semantic_deposition_memory_admission_19_0_ready: bool
    semantic_memory_candidate_record_19_1_ready: bool
    semantic_candidate_store_index_19_2_ready: bool
    semantic_candidate_strengthening_19_3_ready: bool
    latest_semantic_deposition_chain_ready: bool
    elapsed_seconds: float
    gate_passed: bool


def _semantic_deposition_memory_admission_19_0_ready() -> bool:
    receipt = generate_semantic_deposition_memory_admission_19_0_receipt()
    return bool(
        receipt["semantic_deposition_memory_admission_19_0_ready"]
        and receipt["source_semantic_deposition_proposal_18_5_ready"]
        and receipt["source_proposal_ref_present"]
        and receipt["source_memory_candidate_boundary_defined"]
        and receipt["source_kernel_trace_ref_present"]
        and receipt["source_wir_ingress_ref_present"]
        and receipt["source_carrier_set_ref_present"]
        and receipt["source_q_conservation_ref_present"]
        and receipt["source_language_lineage_ref_present"]
        and receipt["semantic_memory_candidate_admission_created"]
        and receipt["admission_payload_ref_only"]
        and receipt["admission_append_only_required"]
        and receipt["admission_wir_projected"]
        and receipt["admission_wir_projection_verified"]
        and receipt["admission_wir_projection_state_object_count"]
            == receipt["admission_wir_projection_expected_object_count"]
        and receipt["admission_wir_projection_state_relation_count"]
            == receipt["admission_wir_projection_expected_relation_count"]
        and not receipt["memory_record_created"]
        and not receipt["memory_store_written"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["stable_semantic_memory_write_performed"]
        and not receipt["memory_write_performed"]
        and not receipt["recall_started"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["feedback_controller_started"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["self_modification_performed"]
    )


def _semantic_memory_candidate_record_19_1_ready() -> bool:
    receipt = generate_semantic_memory_candidate_record_19_1_receipt()
    return bool(
        receipt["semantic_memory_candidate_record_19_1_ready"]
        and receipt["source_semantic_deposition_memory_admission_19_0_ready"]
        and receipt["source_admission_ref_present"]
        and receipt["source_proposal_ref_present"]
        and receipt["source_kernel_trace_ref_present"]
        and receipt["source_wir_ingress_ref_present"]
        and receipt["source_carrier_set_ref_present"]
        and receipt["source_q_conservation_ref_present"]
        and receipt["source_language_lineage_ref_present"]
        and receipt["semantic_memory_candidate_record_created"]
        and receipt["candidate_record_payload_ref_only"]
        and receipt["candidate_record_append_only"]
        and receipt["candidate_record_single_record_only"]
        and receipt["candidate_record_evidence_count"] == 1
        and receipt["candidate_record_initial_strength"] == 1.0
        and receipt["candidate_record_wir_projected"]
        and receipt["candidate_record_wir_projection_verified"]
        and receipt["candidate_record_wir_projection_state_object_count"]
            == receipt["candidate_record_wir_projection_expected_object_count"]
        and receipt["candidate_record_wir_projection_state_relation_count"]
            == receipt["candidate_record_wir_projection_expected_relation_count"]
        and receipt["memory_record_created"]
        and not receipt["memory_store_written"]
        and not receipt["memory_index_created"]
        and not receipt["candidate_strengthening_started"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["stable_semantic_memory_write_performed"]
        and not receipt["recall_started"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["self_modification_performed"]
    )


def _semantic_candidate_store_index_19_2_ready() -> bool:
    receipt = generate_semantic_candidate_store_index_19_2_receipt()
    return bool(
        receipt["semantic_candidate_store_index_19_2_ready"]
        and receipt["source_semantic_memory_candidate_record_19_1_ready"]
        and receipt["source_candidate_records_created"]
        and receipt["candidate_record_count"] >= 3
        and receipt["candidate_record_min_count_met"]
        and receipt["candidate_record_ids_unique"]
        and receipt["candidate_records_payload_ref_only"]
        and receipt["candidate_records_append_only"]
        and receipt["semantic_candidate_store_created"]
        and receipt["store_entry_count"] == receipt["candidate_record_count"]
        and receipt["store_append_only"]
        and receipt["store_payload_ref_only"]
        and not receipt["store_external_persistent_write_performed"]
        and receipt["semantic_candidate_index_created"]
        and receipt["index_entry_count"] == receipt["store_entry_count"]
        and receipt["index_covers_all_store_entries"]
        and receipt["index_by_record_id_ready"]
        and receipt["index_by_proposal_id_ready"]
        and receipt["index_by_kernel_trace_ref_ready"]
        and receipt["index_by_language_lineage_ref_ready"]
        and receipt["index_by_evidence_signature_ready"]
        and receipt["same_evidence_signature_group_detected"]
        and receipt["store_index_wir_projected"]
        and receipt["store_index_wir_projection_verified"]
        and receipt["store_index_wir_projection_state_object_count"]
            == receipt["store_index_wir_projection_expected_object_count"]
        and receipt["store_index_wir_projection_state_relation_count"]
            == receipt["store_index_wir_projection_expected_relation_count"]
        and not receipt["candidate_strengthening_started"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["stable_semantic_memory_write_performed"]
        and not receipt["recall_started"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["self_modification_performed"]
    )


def _semantic_candidate_strengthening_19_3_ready() -> bool:
    receipt = generate_semantic_candidate_strengthening_19_3_receipt()
    return bool(
        receipt["semantic_candidate_strengthening_19_3_ready"]
        and receipt["source_semantic_candidate_store_index_19_2_ready"]
        and receipt["source_store_ready"]
        and receipt["source_index_ready"]
        and receipt["same_evidence_signature_group_detected"]
        and receipt["repeated_trace_group_detected"]
        and receipt["repeated_trace_count"] >= receipt["min_repeated_trace_required"]
        and receipt["repeated_trace_min_count_met"]
        and receipt["member_record_ids_present"]
        and receipt["member_store_entry_ids_present"]
        and receipt["member_index_entry_ids_present"]
        and receipt["target_evidence_signature_key_present"]
        and receipt["semantic_candidate_strengthening_record_created"]
        and receipt["strengthening_kind"] == "repeated_trace_pressure"
        and receipt["base_candidate_pressure"] == 1.0
        and receipt["strengthening_delta"] > 0.0
        and receipt["candidate_pressure_after_strengthening"] > receipt["base_candidate_pressure"]
        and receipt["candidate_pressure_increased"]
        and receipt["payload_ref_only"]
        and receipt["append_only"]
        and not receipt["original_records_mutated"]
        and not receipt["original_store_mutated"]
        and not receipt["original_index_mutated"]
        and not receipt["memory_store_rewritten"]
        and not receipt["memory_index_rebuilt"]
        and receipt["strengthening_wir_projected"]
        and receipt["strengthening_wir_projection_verified"]
        and receipt["strengthening_wir_projection_state_object_count"]
            == receipt["strengthening_wir_projection_expected_object_count"]
        and receipt["strengthening_wir_projection_state_relation_count"]
            == receipt["strengthening_wir_projection_expected_relation_count"]
        and not receipt["semantic_binding_created"]
        and not receipt["semantic_attractor_created"]
        and not receipt["stable_semantic_memory_write_performed"]
        and not receipt["recall_started"]
        and not receipt["runtime_execution_started"]
        and not receipt["output_created"]
        and not receipt["corpus_loaded"]
        and not receipt["vector_connected"]
        and not receipt["self_modification_performed"]
    )


def run_latest_agent_gate() -> LatestAgentGateResult:
    start = time.perf_counter()
    semantic_deposition_memory_admission_19_0_ready = _semantic_deposition_memory_admission_19_0_ready()
    semantic_memory_candidate_record_19_1_ready = _semantic_memory_candidate_record_19_1_ready()
    semantic_candidate_store_index_19_2_ready = _semantic_candidate_store_index_19_2_ready()
    semantic_candidate_strengthening_19_3_ready = _semantic_candidate_strengthening_19_3_ready()
    latest_semantic_deposition_chain_ready = all((
        semantic_deposition_memory_admission_19_0_ready,
        semantic_memory_candidate_record_19_1_ready,
        semantic_candidate_store_index_19_2_ready,
        semantic_candidate_strengthening_19_3_ready,
    ))
    elapsed_seconds = time.perf_counter() - start
    gate_passed = latest_semantic_deposition_chain_ready
    return LatestAgentGateResult(
        gate_id="weilan_agent_gate_latest:19.x:through_19.3",
        semantic_deposition_memory_admission_19_0_ready=semantic_deposition_memory_admission_19_0_ready,
        semantic_memory_candidate_record_19_1_ready=semantic_memory_candidate_record_19_1_ready,
        semantic_candidate_store_index_19_2_ready=semantic_candidate_store_index_19_2_ready,
        semantic_candidate_strengthening_19_3_ready=semantic_candidate_strengthening_19_3_ready,
        latest_semantic_deposition_chain_ready=latest_semantic_deposition_chain_ready,
        elapsed_seconds=elapsed_seconds,
        gate_passed=gate_passed,
    )


def generate_latest_agent_gate_receipt() -> Dict[str, object]:
    return asdict(run_latest_agent_gate())


def main() -> None:
    receipt = generate_latest_agent_gate_receipt()
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
