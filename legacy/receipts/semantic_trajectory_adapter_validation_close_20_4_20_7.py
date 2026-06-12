"""Close-hardening receipt for semantic trajectory/adapter validation 20.4-20.7."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.mature_llm_library_adapter_boundary_20_5 import (
    generate_mature_llm_library_adapter_boundary_20_5_receipt,
)
from weilan.receipts.multi_step_language_carrier_kernel_run_20_4b import (
    generate_multi_step_language_carrier_kernel_run_20_4b_receipt,
)
from weilan.receipts.occurrence_type_identity_chain_20_4a import (
    generate_occurrence_type_identity_chain_20_4a_receipt,
)
from weilan.receipts.semantic_deposition_audit_20_7 import (
    generate_semantic_deposition_audit_20_7_receipt,
)
from weilan.receipts.semantic_role_candidate_competition_deposition_gate_20_4d import (
    generate_semantic_role_candidate_competition_deposition_gate_20_4d_receipt,
)
from weilan.receipts.small_semantic_corpus_validation_20_6 import (
    generate_small_semantic_corpus_validation_20_6_receipt,
)
from weilan.receipts.wir_trajectory_projection_dynamic_edge_evidence_20_4c import (
    generate_wir_trajectory_projection_dynamic_edge_evidence_20_4c_receipt,
)

VERSION = "SEMANTIC-TRAJECTORY-ADAPTER-VALIDATION-CLOSE-20.4-20.7"


@dataclass(frozen=True)
class SemanticTrajectoryAdapterValidationClose20_4_20_7Receipt:
    version: str
    source_20_4a_ready: bool
    source_20_4b_ready: bool
    source_20_4c_ready: bool
    source_20_4d_ready: bool
    source_20_5_ready: bool
    source_20_6_ready: bool
    source_20_7_ready: bool

    stable_support_trajectory_hardened: bool
    holder_switch_trajectory_hardened: bool
    role_slot_competition_hardened: bool
    small_corpus_perturbations_hardened: bool
    negative_path_audit_hardened: bool

    embedding_used: bool
    real_provider_loaded: bool
    stable_memory_created: bool
    semantic_attractor_created: bool
    runtime_execution_started: bool
    output_created: bool
    decision_merge_started: bool
    receipt_ready: bool


def generate_semantic_trajectory_adapter_validation_close_20_4_20_7_receipt() -> Dict[str, object]:
    receipt_20_4a = generate_occurrence_type_identity_chain_20_4a_receipt()
    receipt_20_4b = generate_multi_step_language_carrier_kernel_run_20_4b_receipt()
    receipt_20_4c = generate_wir_trajectory_projection_dynamic_edge_evidence_20_4c_receipt()
    receipt_20_4d = generate_semantic_role_candidate_competition_deposition_gate_20_4d_receipt()
    receipt_20_5 = generate_mature_llm_library_adapter_boundary_20_5_receipt()
    receipt_20_6 = generate_small_semantic_corpus_validation_20_6_receipt()
    receipt_20_7 = generate_semantic_deposition_audit_20_7_receipt()

    source_20_4a_ready = bool(receipt_20_4a["receipt_ready"])
    source_20_4b_ready = bool(receipt_20_4b["receipt_ready"])
    source_20_4c_ready = bool(receipt_20_4c["receipt_ready"])
    source_20_4d_ready = bool(receipt_20_4d["receipt_ready"])
    source_20_5_ready = bool(receipt_20_5["receipt_ready"])
    source_20_6_ready = bool(receipt_20_6["receipt_ready"])
    source_20_7_ready = bool(receipt_20_7["receipt_ready"])

    stable_support_trajectory_hardened = all((
        receipt_20_4b["stable_support_trajectory_ready"],
        receipt_20_4b["stable_support_support_pressure_changed"],
        receipt_20_4b["support_snapshots_recorded"],
        receipt_20_4b["pressure_snapshots_recorded"],
    ))
    holder_switch_trajectory_hardened = all((
        receipt_20_4b["holder_switch_trajectory_ready"],
        receipt_20_4b["holder_switch_holder_history_has_transition"],
        receipt_20_4b["at_least_one_sample_holder_history_switched"],
    ))
    role_slot_competition_hardened = all((
        receipt_20_4d["agent_slot_correct_agent_winner"],
        receipt_20_4d["agent_slot_wrong_agent_candidate_exists_and_loses"],
        receipt_20_4d["agent_slot_unknown_or_defer_exists_and_loses"],
        receipt_20_4d["patient_slot_correct_patient_winner"],
        receipt_20_4d["patient_slot_wrong_patient_candidate_exists_and_loses"],
        receipt_20_4d["patient_slot_unknown_or_defer_exists_and_loses"],
        receipt_20_4d["winner_margin_top2_used_as_gate"],
    ))
    small_corpus_perturbations_hardened = all((
        receipt_20_6["role_reversal_perturbations_present"],
        receipt_20_6["passive_direction_perturbations_present"],
        receipt_20_6["negation_contrast_present"],
        receipt_20_6["type_split_perturbations_present"],
        receipt_20_6["overmerge_controlled"],
    ))
    negative_path_audit_hardened = all((
        receipt_20_7["negative_paths_verified"],
        receipt_20_7["only_embedding_similarity_without_dynamic_edge_fails"],
        receipt_20_7["missing_role_competition_outcome_fails"],
        receipt_20_7["insufficient_winner_margin_fails"],
        receipt_20_7["wrong_role_candidate_missing_fails"],
        receipt_20_7["external_similarity_direct_binding_fails"],
    ))

    embedding_used = bool(receipt_20_4b["embedding_used"] or receipt_20_4d["embedding_used"])
    real_provider_loaded = bool(receipt_20_5["real_provider_loaded"])
    stable_memory_created = bool(
        receipt_20_4b["stable_semantic_memory_created"]
        or not receipt_20_4d["stable_semantic_memory_not_created"]
        or receipt_20_6["stable_semantic_memory_created"]
        or receipt_20_7["stable_semantic_memory_created"]
    )
    semantic_attractor_created = bool(receipt_20_7["semantic_attractor_created"])
    runtime_execution_started = bool(
        receipt_20_6["runtime_execution_started"]
        or receipt_20_7["runtime_execution_started"]
    )
    output_created = bool(receipt_20_6["output_created"] or receipt_20_7["output_created"])
    decision_merge_started = bool(receipt_20_7["decision_merge_started"])
    ready = all((
        source_20_4a_ready,
        source_20_4b_ready,
        source_20_4c_ready,
        source_20_4d_ready,
        source_20_5_ready,
        source_20_6_ready,
        source_20_7_ready,
        stable_support_trajectory_hardened,
        holder_switch_trajectory_hardened,
        role_slot_competition_hardened,
        small_corpus_perturbations_hardened,
        negative_path_audit_hardened,
        not embedding_used,
        not real_provider_loaded,
        not stable_memory_created,
        not semantic_attractor_created,
        not runtime_execution_started,
        not output_created,
        not decision_merge_started,
    ))
    return asdict(SemanticTrajectoryAdapterValidationClose20_4_20_7Receipt(
        version=VERSION,
        source_20_4a_ready=source_20_4a_ready,
        source_20_4b_ready=source_20_4b_ready,
        source_20_4c_ready=source_20_4c_ready,
        source_20_4d_ready=source_20_4d_ready,
        source_20_5_ready=source_20_5_ready,
        source_20_6_ready=source_20_6_ready,
        source_20_7_ready=source_20_7_ready,
        stable_support_trajectory_hardened=stable_support_trajectory_hardened,
        holder_switch_trajectory_hardened=holder_switch_trajectory_hardened,
        role_slot_competition_hardened=role_slot_competition_hardened,
        small_corpus_perturbations_hardened=small_corpus_perturbations_hardened,
        negative_path_audit_hardened=negative_path_audit_hardened,
        embedding_used=embedding_used,
        real_provider_loaded=real_provider_loaded,
        stable_memory_created=stable_memory_created,
        semantic_attractor_created=semantic_attractor_created,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        decision_merge_started=decision_merge_started,
        receipt_ready=ready,
    ))


def main() -> None:
    receipt = generate_semantic_trajectory_adapter_validation_close_20_4_20_7_receipt()
    print("=" * 80)
    print("SEMANTIC TRAJECTORY ADAPTER VALIDATION CLOSE 20.4-20.7 RECEIPT")
    print("=" * 80)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 80)
    if not receipt["receipt_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
