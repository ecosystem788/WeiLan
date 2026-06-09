"""Receipt for SEMANTIC-DEPOSITION-PROPOSAL-18.5."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.language_carrier_kernel_run_18_4 import (
    build_language_carrier_kernel_run_18_4_sample,
    generate_language_carrier_kernel_run_18_4_receipt,
)
from weilan.semantic_deposition.proposal import (
    SEMANTIC_DEPOSITION_PROPOSAL_18_5_SOURCE_VERSION,
    SEMANTIC_DEPOSITION_PROPOSAL_18_5_VERSION,
    build_semantic_deposition_proposal,
    build_semantic_deposition_proposal_guard,
    build_semantic_deposition_proposal_view,
    project_semantic_deposition_proposal_to_wir,
)


@dataclass(frozen=True)
class SemanticDepositionProposal185Receipt:
    current_version: str
    source_version: str
    source_language_carrier_kernel_run_18_4_ready: bool
    source_observation_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_kernel_transition_ref: str
    source_kernel_next_competition_ref: str
    source_q_conservation_ref: str
    semantic_deposition_proposal_ready: bool
    proposal_source_observation_ref_present: bool
    proposal_source_wir_ingress_ref_present: bool
    proposal_source_carrier_set_ref_present: bool
    proposal_kernel_trace_ref_present: bool
    proposal_kernel_trace_ref_kind: str
    proposal_kernel_regroup_ref_present: bool
    proposal_kernel_next_competition_ref_present: bool
    proposal_q_conservation_ref_present: bool
    proposal_wir_state_verified: bool
    proposal_wir_dump_verifier_passed: bool
    proposal_wir_projection_operator_id: str
    proposal_wir_projection_event_id: str
    proposal_wir_projection_guard_id: str
    proposal_wir_projection_state_object_count: int
    proposal_wir_projection_expected_object_count: int
    proposal_wir_projection_state_relation_count: int
    proposal_wir_projection_expected_relation_count: int
    semantic_deposition_requires_kernel_trace: bool
    semantic_binding_without_kernel_trace_blocked: bool
    single_trace_creates_stable_attractor: bool
    memory_receives_only_wir_verified_deposition_candidate: bool
    memory_candidate_boundary_defined: bool
    memory_candidate_written: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    close_mode: str


def _source_observation_ref(source_18_4_sample: Dict[str, object]) -> str:
    source_18_3_sample = source_18_4_sample["source_language_carrier_builder_18_3_sample"]
    source_18_2_sample = source_18_3_sample["source_wir_language_ingress_18_2_sample"]
    ingress_diff = source_18_2_sample["wir_language_ingress_diff"]
    return ingress_diff.language_observation_wir_object_id


def build_semantic_deposition_proposal_18_5_sample() -> Dict[str, object]:
    """Build 18.5 semantic deposition proposal sample from 18.4."""

    source_18_4_receipt = generate_language_carrier_kernel_run_18_4_receipt()
    source_18_4_sample = build_language_carrier_kernel_run_18_4_sample()
    evidence = source_18_4_sample["language_carrier_kernel_run_evidence"]
    source_projection = source_18_4_sample["language_carrier_kernel_wir_projection"]
    proposal = build_semantic_deposition_proposal(
        evidence=evidence,
        projection=source_projection,
        source_observation_ref=_source_observation_ref(source_18_4_sample),
    )
    projection = project_semantic_deposition_proposal_to_wir(proposal=proposal)
    guard = build_semantic_deposition_proposal_guard(
        proposal=proposal,
        projection=projection,
        source_language_carrier_kernel_run_18_4_ready=bool(
            source_18_4_receipt["language_carrier_kernel_run_ready"]
        ),
    )
    view = build_semantic_deposition_proposal_view(
        proposal=proposal,
        projection=projection,
        guard=guard,
    )
    return {
        "source_language_carrier_kernel_run_18_4_receipt": source_18_4_receipt,
        "source_language_carrier_kernel_run_18_4_sample": source_18_4_sample,
        "semantic_deposition_proposal": proposal,
        "semantic_deposition_proposal_wir_projection": projection,
        "semantic_deposition_proposal_guard": guard,
        "semantic_deposition_proposal_view": view,
    }


def generate_semantic_deposition_proposal_18_5_receipt() -> Dict[str, object]:
    """Generate the SEMANTIC-DEPOSITION-PROPOSAL-18.5 receipt."""

    sample = build_semantic_deposition_proposal_18_5_sample()
    source_receipt = sample["source_language_carrier_kernel_run_18_4_receipt"]
    proposal = sample["semantic_deposition_proposal"]
    projection = sample["semantic_deposition_proposal_wir_projection"]
    view = sample["semantic_deposition_proposal_view"]

    source_language_carrier_kernel_run_18_4_ready = bool(
        source_receipt["language_carrier_kernel_run_ready"]
    )
    ready = all((
        source_language_carrier_kernel_run_18_4_ready,
        view.semantic_deposition_proposal_18_5_view_ready,
        view.semantic_deposition_proposal_ready,
        view.proposal_source_observation_ref_present,
        view.proposal_source_wir_ingress_ref_present,
        view.proposal_source_carrier_set_ref_present,
        view.proposal_kernel_trace_ref_present,
        view.proposal_kernel_trace_ref_kind == "kernel_transition_evidence",
        not view.proposal_kernel_regroup_ref_present,
        view.proposal_kernel_next_competition_ref_present,
        view.proposal_q_conservation_ref_present,
        view.proposal_wir_state_verified,
        view.proposal_wir_dump_verifier_passed,
        projection.state_object_count == projection.expected_object_count,
        projection.state_relation_count == projection.expected_relation_count,
        view.semantic_deposition_requires_kernel_trace,
        view.semantic_binding_without_kernel_trace_blocked,
        not view.single_trace_creates_stable_attractor,
        view.memory_receives_only_wir_verified_deposition_candidate,
        view.memory_candidate_boundary_defined,
        not view.memory_candidate_written,
        not view.semantic_binding_created,
        not view.semantic_attractor_created,
        not view.stable_semantic_memory_write_performed,
        not view.memory_write_performed,
        not view.runtime_execution_started,
        not view.output_created,
    ))

    return asdict(SemanticDepositionProposal185Receipt(
        current_version=SEMANTIC_DEPOSITION_PROPOSAL_18_5_VERSION,
        source_version=SEMANTIC_DEPOSITION_PROPOSAL_18_5_SOURCE_VERSION,
        source_language_carrier_kernel_run_18_4_ready=source_language_carrier_kernel_run_18_4_ready,
        source_observation_ref=proposal.source_observation_ref,
        source_wir_ingress_ref=proposal.source_wir_ingress_ref,
        source_carrier_set_ref=proposal.source_carrier_set_ref,
        source_kernel_transition_ref=proposal.source_kernel_transition_ref,
        source_kernel_next_competition_ref=proposal.source_kernel_next_competition_ref,
        source_q_conservation_ref=proposal.source_q_conservation_ref,
        semantic_deposition_proposal_ready=ready,
        proposal_source_observation_ref_present=view.proposal_source_observation_ref_present,
        proposal_source_wir_ingress_ref_present=view.proposal_source_wir_ingress_ref_present,
        proposal_source_carrier_set_ref_present=view.proposal_source_carrier_set_ref_present,
        proposal_kernel_trace_ref_present=view.proposal_kernel_trace_ref_present,
        proposal_kernel_trace_ref_kind=view.proposal_kernel_trace_ref_kind,
        proposal_kernel_regroup_ref_present=view.proposal_kernel_regroup_ref_present,
        proposal_kernel_next_competition_ref_present=view.proposal_kernel_next_competition_ref_present,
        proposal_q_conservation_ref_present=view.proposal_q_conservation_ref_present,
        proposal_wir_state_verified=view.proposal_wir_state_verified,
        proposal_wir_dump_verifier_passed=view.proposal_wir_dump_verifier_passed,
        proposal_wir_projection_operator_id=projection.wir_operator_id,
        proposal_wir_projection_event_id=projection.wir_event_id,
        proposal_wir_projection_guard_id=projection.wir_guard_id,
        proposal_wir_projection_state_object_count=projection.state_object_count,
        proposal_wir_projection_expected_object_count=projection.expected_object_count,
        proposal_wir_projection_state_relation_count=projection.state_relation_count,
        proposal_wir_projection_expected_relation_count=projection.expected_relation_count,
        semantic_deposition_requires_kernel_trace=view.semantic_deposition_requires_kernel_trace,
        semantic_binding_without_kernel_trace_blocked=view.semantic_binding_without_kernel_trace_blocked,
        single_trace_creates_stable_attractor=view.single_trace_creates_stable_attractor,
        memory_receives_only_wir_verified_deposition_candidate=view.memory_receives_only_wir_verified_deposition_candidate,
        memory_candidate_boundary_defined=view.memory_candidate_boundary_defined,
        memory_candidate_written=view.memory_candidate_written,
        semantic_binding_created=view.semantic_binding_created,
        semantic_attractor_created=view.semantic_attractor_created,
        stable_semantic_memory_write_performed=view.stable_semantic_memory_write_performed,
        memory_write_performed=view.memory_write_performed,
        runtime_execution_started=view.runtime_execution_started,
        output_created=view.output_created,
        close_mode="semantic_deposition_proposal_18_5_wir_verified_candidate_boundary_only_no_memory_write",
    ))


def main() -> None:
    receipt = generate_semantic_deposition_proposal_18_5_receipt()
    print("=" * 60)
    print("=== SEMANTIC DEPOSITION PROPOSAL 18.5 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["semantic_deposition_proposal_ready"]:
        print("SEMANTIC-DEPOSITION-PROPOSAL-18.5 PASSED")
    else:
        print("SEMANTIC-DEPOSITION-PROPOSAL-18.5 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()

