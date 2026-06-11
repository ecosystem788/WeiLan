"""Receipt for OCCURRENCE-TYPE-IDENTITY-CHAIN-20.4a."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.language_ingress.occurrence_carrier import (
    OCCURRENCE_TYPE_IDENTITY_CHAIN_20_4A_SOURCE_VERSION,
    OCCURRENCE_TYPE_IDENTITY_CHAIN_20_4A_VERSION,
)
from weilan.language_ingress.type_carrier import build_20_4a_sample_chain


@dataclass(frozen=True)
class OccurrenceTypeIdentityChain20_4aReceipt:
    version: str
    source_version: str
    source_semantic_pressure_decision_merge_close_20_ready: bool

    occurrence_type_identity_chain_20_4a_ready: bool
    language_occurrence_carrier_created: bool
    provisional_type_carrier_created: bool
    instance_of_wir_relation_created: bool
    raw_trajectory_signature_recorded: bool
    symbolic_field_match_implemented: bool
    split_candidate_detection_implemented: bool
    split_candidate_triggered_on_test_corpus: bool
    split_closed_forward_cutoff_implemented: bool
    child_type_seed_created_after_split: bool
    bimodal_thresholds_marked_calibration_param: bool
    embedding_not_used: bool
    retrospective_relabeling_not_performed: bool
    stable_semantic_memory_not_created: bool

    occurrence_count: int
    instance_of_relation_count: int
    child_type_count: int
    parent_type_split_closed: bool
    inner_match: float
    cross_match: float
    split_delta: float
    forward_cutoff_assignment_blocked: bool
    new_occurrence_assigned_to_child_type: bool

    semantic_role_competition_created: bool
    multi_step_kernel_run_started: bool
    receipt_ready: bool


def build_occurrence_type_identity_chain_20_4a_sample() -> Dict[str, object]:
    """Build the 20.4a occurrence/type identity sample chain."""

    chain = build_20_4a_sample_chain(
        source_semantic_pressure_decision_merge_close_20_ready=True,
    )
    return {"occurrence_type_identity_chain": chain}


def generate_occurrence_type_identity_chain_20_4a_receipt() -> Dict[str, object]:
    """Generate the OCCURRENCE-TYPE-IDENTITY-CHAIN-20.4a receipt."""

    sample = build_occurrence_type_identity_chain_20_4a_sample()
    chain = sample["occurrence_type_identity_chain"]
    decision = chain.split_decision
    semantic_role_competition_created = any(
        occurrence.semantic_role_competition_created
        for occurrence in chain.occurrence_carriers
    ) or chain.parent_type.semantic_role_competition_created
    multi_step_kernel_run_started = any(
        occurrence.multi_step_kernel_run_started
        for occurrence in chain.occurrence_carriers
    )
    stable_semantic_memory_created = any(
        occurrence.stable_semantic_memory_created
        for occurrence in chain.occurrence_carriers
    ) or chain.parent_type.stable_semantic_memory_created
    embedding_used = any(
        occurrence.embedding_used
        for occurrence in chain.occurrence_carriers
    ) or decision.embedding_used
    retrospective_relabeling_performed = (
        chain.parent_type.retrospective_relabeling_performed
        or decision.retrospective_relabeling_performed
    )

    receipt_ready = all((
        chain.occurrence_type_identity_chain_ready,
        chain.source_semantic_pressure_decision_merge_close_20_ready,
        chain.language_occurrence_carrier_created,
        chain.provisional_type_carrier_created,
        chain.instance_of_wir_relation_created,
        chain.raw_trajectory_signature_recorded,
        chain.symbolic_field_match_implemented,
        chain.split_candidate_detection_implemented,
        decision.split_candidate,
        chain.split_closed_forward_cutoff_implemented,
        chain.child_type_seed_created_after_split,
        decision.thresholds_marked_calibration_param,
        not embedding_used,
        not retrospective_relabeling_performed,
        not stable_semantic_memory_created,
        not semantic_role_competition_created,
        not multi_step_kernel_run_started,
    ))

    return asdict(OccurrenceTypeIdentityChain20_4aReceipt(
        version=OCCURRENCE_TYPE_IDENTITY_CHAIN_20_4A_VERSION,
        source_version=OCCURRENCE_TYPE_IDENTITY_CHAIN_20_4A_SOURCE_VERSION,
        source_semantic_pressure_decision_merge_close_20_ready=chain.source_semantic_pressure_decision_merge_close_20_ready,
        occurrence_type_identity_chain_20_4a_ready=chain.occurrence_type_identity_chain_ready,
        language_occurrence_carrier_created=chain.language_occurrence_carrier_created,
        provisional_type_carrier_created=chain.provisional_type_carrier_created,
        instance_of_wir_relation_created=chain.instance_of_wir_relation_created,
        raw_trajectory_signature_recorded=chain.raw_trajectory_signature_recorded,
        symbolic_field_match_implemented=chain.symbolic_field_match_implemented,
        split_candidate_detection_implemented=chain.split_candidate_detection_implemented,
        split_candidate_triggered_on_test_corpus=decision.split_candidate,
        split_closed_forward_cutoff_implemented=chain.split_closed_forward_cutoff_implemented,
        child_type_seed_created_after_split=chain.child_type_seed_created_after_split,
        bimodal_thresholds_marked_calibration_param=decision.thresholds_marked_calibration_param,
        embedding_not_used=not embedding_used,
        retrospective_relabeling_not_performed=not retrospective_relabeling_performed,
        stable_semantic_memory_not_created=not stable_semantic_memory_created,
        occurrence_count=len(chain.occurrence_carriers),
        instance_of_relation_count=len(chain.instance_of_relations),
        child_type_count=len(chain.child_types),
        parent_type_split_closed=chain.parent_type.split_closed,
        inner_match=decision.inner_match,
        cross_match=decision.cross_match,
        split_delta=decision.split_delta,
        forward_cutoff_assignment_blocked=chain.forward_cutoff_assignment_blocked,
        new_occurrence_assigned_to_child_type=chain.new_occurrence_assigned_to_child_type,
        semantic_role_competition_created=semantic_role_competition_created,
        multi_step_kernel_run_started=multi_step_kernel_run_started,
        receipt_ready=receipt_ready,
    ))


def main() -> None:
    receipt = generate_occurrence_type_identity_chain_20_4a_receipt()
    print("=" * 80)
    print("OCCURRENCE TYPE IDENTITY CHAIN 20.4a RECEIPT")
    print("=" * 80)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 80)
    if not receipt["receipt_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
