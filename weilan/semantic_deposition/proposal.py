"""Semantic deposition proposal for 18.5.

18.5 creates a kernel-mediated semantic deposition candidate proposal from the
18.4 language-carrier kernel evidence. It deliberately stops before stable
semantic identity, semantic memory, runtime execution, or output.
"""

from dataclasses import dataclass

from weilan.language_ingress.kernel_run import (
    LANGUAGE_CARRIER_KERNEL_RUN_18_4_VERSION,
    LanguageCarrierKernelRunEvidence,
    LanguageCarrierKernelWirProjection,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

SEMANTIC_DEPOSITION_PROPOSAL_18_5_VERSION = "SEMANTIC-DEPOSITION-PROPOSAL-18.5"
SEMANTIC_DEPOSITION_PROPOSAL_18_5_SOURCE_VERSION = LANGUAGE_CARRIER_KERNEL_RUN_18_4_VERSION
SEMANTIC_DEPOSITION_PROPOSAL_OPERATOR_KIND = "semantic_deposition_proposal_operator"
SEMANTIC_DEPOSITION_PROPOSAL_EFFECT = "kernel_mediated_language_deposition_candidate"


@dataclass(frozen=True)
class SemanticDepositionProposal:
    """A payload-ref-only proposal, not stable semantic memory."""

    proposal_id: str
    proposal_kind: str
    source_language_kernel_evidence_id: str
    source_observation_ref: str
    source_wir_ingress_ref: str
    source_carrier_set_ref: str
    source_kernel_transition_ref: str
    source_kernel_next_competition_ref: str
    source_q_conservation_ref: str
    kernel_trace_ref_kind: str
    payload_ref_only: bool
    kernel_trace_ref_present: bool
    kernel_regroup_ref_present: bool
    kernel_next_competition_ref_present: bool
    q_conservation_ref_present: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    output_created: bool
    proposal_ready: bool


@dataclass(frozen=True)
class SemanticDepositionProposalWirProjection:
    """Minimal WIR projection of the 18.5 proposal boundary."""

    projection_id: str
    source_proposal_id: str
    wir_state: WirState
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    dump_version: str
    state_object_count: int
    state_relation_count: int
    expected_object_count: int
    expected_relation_count: int
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    dump_verifier_passed: bool
    proposal_wir_state_verified: bool
    projection_ready: bool


@dataclass(frozen=True)
class SemanticDepositionProposalGuard:
    """Guard 18.5 against semantic binding and memory write side effects."""

    guard_id: str
    source_proposal_id: str
    source_language_carrier_kernel_run_18_4_ready: bool
    proposal_kernel_trace_ref_present: bool
    proposal_kernel_trace_ref_kind: str
    proposal_kernel_regroup_ref_present: bool
    proposal_kernel_next_competition_ref_present: bool
    proposal_q_conservation_ref_present: bool
    proposal_wir_state_verified: bool
    proposal_wir_dump_verifier_passed: bool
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
    guard_passed: bool


@dataclass(frozen=True)
class SemanticDepositionProposalView:
    """View proving 18.5 completed only the proposal slice."""

    view_id: str
    source_proposal_id: str
    source_guard_id: str
    source_projection_id: str
    source_language_carrier_kernel_run_18_4_ready: bool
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
    semantic_deposition_proposal_18_5_view_ready: bool


def build_semantic_deposition_proposal(
    *,
    evidence: LanguageCarrierKernelRunEvidence,
    projection: LanguageCarrierKernelWirProjection,
    source_observation_ref: str,
    proposal_id: str = "semantic_deposition_proposal_18_5:proposal",
) -> SemanticDepositionProposal:
    """Build a semantic deposition candidate proposal from 18.4 evidence."""

    result = evidence.kernel_step_result
    source_kernel_transition_ref = result.transition_event.transition_id
    source_kernel_next_competition_ref = projection.wir_event_id
    source_q_conservation_ref = projection.wir_guard_id
    kernel_trace_ref_kind = "kernel_transition_evidence"
    payload_ref_only = True
    kernel_trace_ref_present = bool(source_kernel_transition_ref)
    kernel_regroup_ref_present = False
    kernel_next_competition_ref_present = bool(
        evidence.kernel_next_competition_evidence_created
        and source_kernel_next_competition_ref
    )
    q_conservation_ref_present = bool(evidence.kernel_q_conserved and source_q_conservation_ref)
    semantic_binding_created = False
    semantic_attractor_created = False
    stable_semantic_memory_write_performed = False
    memory_write_performed = False
    runtime_execution_started = False
    output_created = False
    proposal_ready = bool(
        evidence.kernel_run_ready
        and projection.projection_ready
        and source_observation_ref
        and evidence.source_wir_language_ingress_diff_id
        and evidence.source_carrier_set_id
        and payload_ref_only
        and kernel_trace_ref_present
        and kernel_trace_ref_kind == "kernel_transition_evidence"
        and not kernel_regroup_ref_present
        and kernel_next_competition_ref_present
        and q_conservation_ref_present
        and not semantic_binding_created
        and not semantic_attractor_created
        and not stable_semantic_memory_write_performed
        and not memory_write_performed
        and not runtime_execution_started
        and not output_created
    )
    return SemanticDepositionProposal(
        proposal_id=proposal_id,
        proposal_kind=SEMANTIC_DEPOSITION_PROPOSAL_EFFECT,
        source_language_kernel_evidence_id=evidence.evidence_id,
        source_observation_ref=source_observation_ref,
        source_wir_ingress_ref=evidence.source_wir_language_ingress_diff_id,
        source_carrier_set_ref=evidence.source_carrier_set_id,
        source_kernel_transition_ref=source_kernel_transition_ref,
        source_kernel_next_competition_ref=source_kernel_next_competition_ref,
        source_q_conservation_ref=source_q_conservation_ref,
        kernel_trace_ref_kind=kernel_trace_ref_kind,
        payload_ref_only=payload_ref_only,
        kernel_trace_ref_present=kernel_trace_ref_present,
        kernel_regroup_ref_present=kernel_regroup_ref_present,
        kernel_next_competition_ref_present=kernel_next_competition_ref_present,
        q_conservation_ref_present=q_conservation_ref_present,
        semantic_binding_created=semantic_binding_created,
        semantic_attractor_created=semantic_attractor_created,
        stable_semantic_memory_write_performed=stable_semantic_memory_write_performed,
        memory_write_performed=memory_write_performed,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        proposal_ready=proposal_ready,
    )


def project_semantic_deposition_proposal_to_wir(
    *,
    proposal: SemanticDepositionProposal,
    projection_id: str = "semantic_deposition_proposal_18_5:wir_projection",
    operator_id: str = "semantic_deposition_proposal_18_5:operator:proposal",
    event_id: str = "semantic_deposition_proposal_18_5:event:proposal_created",
    wir_guard_id: str = "semantic_deposition_proposal_18_5:guard:kernel_evidence_required",
) -> SemanticDepositionProposalWirProjection:
    """Project the semantic deposition proposal to a closed WIR state."""

    proposal_object_id = "semantic_deposition_proposal_18_5:object:proposal"
    kernel_evidence_object_id = "semantic_deposition_proposal_18_5:object:kernel_evidence_ref"
    lineage_object_id = "semantic_deposition_proposal_18_5:object:language_observation_lineage_ref"
    memory_boundary_object_id = "semantic_deposition_proposal_18_5:object:memory_candidate_boundary"
    state = WirState(
        objects={
            proposal_object_id: WirObject(
                object_id=proposal_object_id,
                object_type="SemanticDepositionProposal",
                identity=(proposal.proposal_id,),
                source=proposal.source_language_kernel_evidence_id,
                signature=(proposal.proposal_kind, "payload_ref_only"),
            ),
            kernel_evidence_object_id: WirObject(
                object_id=kernel_evidence_object_id,
                object_type="KernelEvidenceRef",
                identity=(proposal.source_kernel_transition_ref,),
                source=proposal.source_language_kernel_evidence_id,
                signature=(
                    proposal.kernel_trace_ref_kind,
                    proposal.source_kernel_next_competition_ref,
                    proposal.source_q_conservation_ref,
                ),
            ),
            lineage_object_id: WirObject(
                object_id=lineage_object_id,
                object_type="LanguageObservationLineageRef",
                identity=(proposal.source_observation_ref, proposal.source_wir_ingress_ref),
                source=proposal.source_carrier_set_ref,
                signature=("language_observation_lineage_ref_only",),
            ),
            memory_boundary_object_id: WirObject(
                object_id=memory_boundary_object_id,
                object_type="MemoryCandidateBoundary",
                identity=(proposal.proposal_id, "unwritten"),
                source=proposal.proposal_id,
                signature=("boundary_defined_no_memory_record",),
            ),
        },
        relations={
            "semantic_deposition_proposal_18_5:relation:proposal_requires_kernel_evidence": WirRelation(
                relation_id="semantic_deposition_proposal_18_5:relation:proposal_requires_kernel_evidence",
                relation_type="proposal_requires_kernel_evidence",
                source_object_id=proposal_object_id,
                target_object_id=kernel_evidence_object_id,
                strength=1.0,
                evidence=(proposal.source_kernel_transition_ref,),
            ),
            "semantic_deposition_proposal_18_5:relation:proposal_preserves_language_lineage": WirRelation(
                relation_id="semantic_deposition_proposal_18_5:relation:proposal_preserves_language_lineage",
                relation_type="proposal_preserves_language_lineage",
                source_object_id=proposal_object_id,
                target_object_id=lineage_object_id,
                strength=1.0,
                evidence=(proposal.source_observation_ref, proposal.source_wir_ingress_ref),
            ),
            "semantic_deposition_proposal_18_5:relation:proposal_targets_memory_candidate_boundary": WirRelation(
                relation_id="semantic_deposition_proposal_18_5:relation:proposal_targets_memory_candidate_boundary",
                relation_type="proposal_targets_memory_candidate_boundary",
                source_object_id=proposal_object_id,
                target_object_id=memory_boundary_object_id,
                strength=1.0,
                evidence=("memory_candidate_boundary_defined",),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="semantic_deposition_proposal_created",
                source_operator=operator_id,
                input_refs=(kernel_evidence_object_id, lineage_object_id),
                output_refs=(proposal_object_id, memory_boundary_object_id),
                step_index=18,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=SEMANTIC_DEPOSITION_PROPOSAL_OPERATOR_KIND,
                input_object_types=("KernelEvidenceRef", "LanguageObservationLineageRef"),
                output_object_types=("SemanticDepositionProposal", "MemoryCandidateBoundary"),
                guard_refs=(wir_guard_id,),
                effect_type=SEMANTIC_DEPOSITION_PROPOSAL_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="semantic_deposition_requires_kernel_evidence",
                expected="create a WIR-verified proposal boundary without semantic binding, stable attractor, memory write, runtime execution, or output",
                passed=proposal.proposal_ready,
            ),
        },
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=SEMANTIC_DEPOSITION_PROPOSAL_18_5_VERSION)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 4
    expected_relation_count = 3
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    proposal_wir_state_verified = bool(
        proposal.proposal_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )
    return SemanticDepositionProposalWirProjection(
        projection_id=projection_id,
        source_proposal_id=proposal.proposal_id,
        wir_state=state,
        wir_operator_id=operator_id if proposal_wir_state_verified else "",
        wir_event_id=event_id if proposal_wir_state_verified else "",
        wir_guard_id=wir_guard_id if proposal_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        proposal_wir_state_verified=proposal_wir_state_verified,
        projection_ready=proposal_wir_state_verified,
    )


def build_semantic_deposition_proposal_guard(
    *,
    proposal: SemanticDepositionProposal,
    projection: SemanticDepositionProposalWirProjection,
    source_language_carrier_kernel_run_18_4_ready: bool,
    guard_id: str = "semantic_deposition_proposal_18_5:guard",
) -> SemanticDepositionProposalGuard:
    """Guard the proposal as a WIR-verified memory candidate boundary only."""

    semantic_deposition_requires_kernel_trace = True
    semantic_binding_without_kernel_trace_blocked = True
    single_trace_creates_stable_attractor = False
    memory_receives_only_wir_verified_deposition_candidate = True
    memory_candidate_boundary_defined = bool(projection.projection_ready and projection.wir_event_id)
    memory_candidate_written = False
    guard_passed = bool(
        source_language_carrier_kernel_run_18_4_ready
        and proposal.proposal_ready
        and proposal.kernel_trace_ref_present
        and proposal.kernel_trace_ref_kind == "kernel_transition_evidence"
        and not proposal.kernel_regroup_ref_present
        and proposal.kernel_next_competition_ref_present
        and proposal.q_conservation_ref_present
        and projection.proposal_wir_state_verified
        and projection.dump_verifier_passed
        and semantic_deposition_requires_kernel_trace
        and semantic_binding_without_kernel_trace_blocked
        and not single_trace_creates_stable_attractor
        and memory_receives_only_wir_verified_deposition_candidate
        and memory_candidate_boundary_defined
        and not memory_candidate_written
        and not proposal.semantic_binding_created
        and not proposal.semantic_attractor_created
        and not proposal.stable_semantic_memory_write_performed
        and not proposal.memory_write_performed
        and not proposal.runtime_execution_started
        and not proposal.output_created
    )
    return SemanticDepositionProposalGuard(
        guard_id=guard_id,
        source_proposal_id=proposal.proposal_id,
        source_language_carrier_kernel_run_18_4_ready=source_language_carrier_kernel_run_18_4_ready,
        proposal_kernel_trace_ref_present=proposal.kernel_trace_ref_present,
        proposal_kernel_trace_ref_kind=proposal.kernel_trace_ref_kind,
        proposal_kernel_regroup_ref_present=proposal.kernel_regroup_ref_present,
        proposal_kernel_next_competition_ref_present=proposal.kernel_next_competition_ref_present,
        proposal_q_conservation_ref_present=proposal.q_conservation_ref_present,
        proposal_wir_state_verified=projection.proposal_wir_state_verified,
        proposal_wir_dump_verifier_passed=projection.dump_verifier_passed,
        semantic_deposition_requires_kernel_trace=semantic_deposition_requires_kernel_trace,
        semantic_binding_without_kernel_trace_blocked=semantic_binding_without_kernel_trace_blocked,
        single_trace_creates_stable_attractor=single_trace_creates_stable_attractor,
        memory_receives_only_wir_verified_deposition_candidate=memory_receives_only_wir_verified_deposition_candidate,
        memory_candidate_boundary_defined=memory_candidate_boundary_defined,
        memory_candidate_written=memory_candidate_written,
        semantic_binding_created=proposal.semantic_binding_created,
        semantic_attractor_created=proposal.semantic_attractor_created,
        stable_semantic_memory_write_performed=proposal.stable_semantic_memory_write_performed,
        memory_write_performed=proposal.memory_write_performed,
        runtime_execution_started=proposal.runtime_execution_started,
        output_created=proposal.output_created,
        guard_passed=guard_passed,
    )


def build_semantic_deposition_proposal_view(
    *,
    proposal: SemanticDepositionProposal,
    projection: SemanticDepositionProposalWirProjection,
    guard: SemanticDepositionProposalGuard,
    view_id: str = "semantic_deposition_proposal_18_5:view",
) -> SemanticDepositionProposalView:
    """Build 18.5 view evidence."""

    ready = bool(
        guard.guard_passed
        and proposal.proposal_ready
        and projection.projection_ready
        and guard.source_proposal_id == proposal.proposal_id
        and projection.source_proposal_id == proposal.proposal_id
    )
    return SemanticDepositionProposalView(
        view_id=view_id,
        source_proposal_id=proposal.proposal_id,
        source_guard_id=guard.guard_id,
        source_projection_id=projection.projection_id,
        source_language_carrier_kernel_run_18_4_ready=guard.source_language_carrier_kernel_run_18_4_ready,
        semantic_deposition_proposal_ready=ready,
        proposal_source_observation_ref_present=bool(proposal.source_observation_ref),
        proposal_source_wir_ingress_ref_present=bool(proposal.source_wir_ingress_ref),
        proposal_source_carrier_set_ref_present=bool(proposal.source_carrier_set_ref),
        proposal_kernel_trace_ref_present=guard.proposal_kernel_trace_ref_present,
        proposal_kernel_trace_ref_kind=guard.proposal_kernel_trace_ref_kind,
        proposal_kernel_regroup_ref_present=guard.proposal_kernel_regroup_ref_present,
        proposal_kernel_next_competition_ref_present=guard.proposal_kernel_next_competition_ref_present,
        proposal_q_conservation_ref_present=guard.proposal_q_conservation_ref_present,
        proposal_wir_state_verified=guard.proposal_wir_state_verified,
        proposal_wir_dump_verifier_passed=guard.proposal_wir_dump_verifier_passed,
        semantic_deposition_requires_kernel_trace=guard.semantic_deposition_requires_kernel_trace,
        semantic_binding_without_kernel_trace_blocked=guard.semantic_binding_without_kernel_trace_blocked,
        single_trace_creates_stable_attractor=guard.single_trace_creates_stable_attractor,
        memory_receives_only_wir_verified_deposition_candidate=guard.memory_receives_only_wir_verified_deposition_candidate,
        memory_candidate_boundary_defined=guard.memory_candidate_boundary_defined,
        memory_candidate_written=guard.memory_candidate_written,
        semantic_binding_created=guard.semantic_binding_created,
        semantic_attractor_created=guard.semantic_attractor_created,
        stable_semantic_memory_write_performed=guard.stable_semantic_memory_write_performed,
        memory_write_performed=guard.memory_write_performed,
        runtime_execution_started=guard.runtime_execution_started,
        output_created=guard.output_created,
        semantic_deposition_proposal_18_5_view_ready=ready,
    )


__all__ = [
    "SEMANTIC_DEPOSITION_PROPOSAL_18_5_SOURCE_VERSION",
    "SEMANTIC_DEPOSITION_PROPOSAL_18_5_VERSION",
    "SEMANTIC_DEPOSITION_PROPOSAL_EFFECT",
    "SEMANTIC_DEPOSITION_PROPOSAL_OPERATOR_KIND",
    "SemanticDepositionProposal",
    "SemanticDepositionProposalGuard",
    "SemanticDepositionProposalView",
    "SemanticDepositionProposalWirProjection",
    "build_semantic_deposition_proposal",
    "build_semantic_deposition_proposal_guard",
    "build_semantic_deposition_proposal_view",
    "project_semantic_deposition_proposal_to_wir",
]

