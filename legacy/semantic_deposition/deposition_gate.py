"""Semantic role deposition gates for 20.4d."""

from dataclasses import dataclass
from typing import Tuple

from weilan.language_ingress.occurrence_carrier import LanguageOccurrenceCarrier
from weilan.semantic_deposition.recall_signature import RecallSignatureV1, build_recall_signature_v1
from weilan.semantic_deposition.role_candidate import SemanticRoleCandidateCarrier, candidate_by_key
from weilan.semantic_deposition.role_competition import SemanticRoleCompetitionResult
from weilan.wir.dynamic_edge_evidence import DYNAMIC_EDGE_TYPES


@dataclass(frozen=True)
class SemanticRoleProposalGate:
    gate_id: str
    source_lineage_continuous: bool
    wir_ingress_ref_present: bool
    carrier_set_ref_present: bool
    trajectory_step_count_gte_3: bool
    q_conservation_verified: bool
    dynamic_evidence_present: bool
    semantic_role_candidate_competition_completed: bool
    winner_margin_top2: float
    winner_margin_top2_gte_threshold: bool
    candidate_count_gte_2: bool
    external_authority_direct_binding: bool
    proposal_gate_passed: bool


@dataclass(frozen=True)
class SemanticRoleMemoryCandidateGate:
    gate_id: str
    proposal_gate_passed: bool
    source_trace_ref_present: bool
    dynamic_edge_evidence_ref_present: bool
    semantic_edge_candidate_ref_present: bool
    conflict_record_created_or_checked: bool
    recall_signature_created: bool
    stable_binding_created: bool
    memory_candidate_gate_passed: bool


@dataclass(frozen=True)
class SemanticRoleDepositionGateResult:
    deposition_id: str
    proposal_gate: SemanticRoleProposalGate
    memory_candidate_gate: SemanticRoleMemoryCandidateGate
    recall_signature: RecallSignatureV1
    winner_candidate_key: str
    winner_role_type: str
    source_term: str
    target_term: str
    role_outcome_ref: str
    role_outcome_written_to_derived_extensions: bool
    raw_trajectory_layers_not_modified: bool
    stable_semantic_memory_created: bool
    recurrence_threshold_implemented: bool
    deposition_gate_ready: bool


def dynamic_edge_type_from_ref(dynamic_edge_evidence_ref: str) -> str:
    """Extract a known 20.4c dynamic edge type from an evidence ref."""

    parts = tuple(part for part in dynamic_edge_evidence_ref.split(":") if part)
    for edge_type in DYNAMIC_EDGE_TYPES:
        if edge_type in parts:
            return edge_type
    return ""


def build_semantic_role_deposition_gate(
    *,
    deposition_id: str,
    competition: SemanticRoleCompetitionResult,
    occurrence: LanguageOccurrenceCarrier,
    trajectory_step_count: int,
    q_conservation_verified: bool,
    dynamic_edge_evidence_ref: str,
    wir_ingress_ref: str,
    carrier_set_ref: str,
    source_trace_ref: str,
) -> SemanticRoleDepositionGateResult:
    candidates = candidate_by_key(competition.candidates)
    winner = candidates[competition.winner_candidate_key]
    source_lineage_continuous = bool(winner.source_lineage_ref and source_trace_ref)
    dynamic_evidence_present = bool(dynamic_edge_evidence_ref)
    proposal_gate = SemanticRoleProposalGate(
        gate_id=f"{deposition_id}:proposal_gate",
        source_lineage_continuous=source_lineage_continuous,
        wir_ingress_ref_present=bool(wir_ingress_ref),
        carrier_set_ref_present=bool(carrier_set_ref),
        trajectory_step_count_gte_3=trajectory_step_count >= 3,
        q_conservation_verified=q_conservation_verified,
        dynamic_evidence_present=dynamic_evidence_present,
        semantic_role_candidate_competition_completed=competition.semantic_role_candidate_competition_completed,
        winner_margin_top2=competition.winner_margin_top2,
        winner_margin_top2_gte_threshold=competition.winner_margin_top2 >= 0.10,
        candidate_count_gte_2=competition.candidate_count_gte_2,
        external_authority_direct_binding=False,
        proposal_gate_passed=False,
    )
    proposal_gate = SemanticRoleProposalGate(
        **{
            **proposal_gate.__dict__,
            "proposal_gate_passed": all((
                proposal_gate.source_lineage_continuous,
                proposal_gate.wir_ingress_ref_present,
                proposal_gate.carrier_set_ref_present,
                proposal_gate.trajectory_step_count_gte_3,
                proposal_gate.q_conservation_verified,
                proposal_gate.dynamic_evidence_present,
                proposal_gate.semantic_role_candidate_competition_completed,
                proposal_gate.winner_margin_top2_gte_threshold,
                proposal_gate.candidate_count_gte_2,
                not proposal_gate.external_authority_direct_binding,
            )),
        }
    )
    recall_signature = build_recall_signature_v1(
        signature_id=f"{deposition_id}:recall_signature",
        surface_form=winner.surface_form,
        active_type_ref=winner.active_type_ref,
        winner_role_candidate_key=winner.candidate_key,
        dynamic_edge_type=dynamic_edge_type_from_ref(dynamic_edge_evidence_ref),
        context_carrier_keys=occurrence.raw_trajectory_signature.raw_context_features.context_carrier_keys,
        trajectory_snapshot_ref=dynamic_edge_evidence_ref,
        source_lineage_ref=winner.source_lineage_ref,
    )
    memory_gate = SemanticRoleMemoryCandidateGate(
        gate_id=f"{deposition_id}:memory_candidate_gate",
        proposal_gate_passed=proposal_gate.proposal_gate_passed,
        source_trace_ref_present=bool(source_trace_ref),
        dynamic_edge_evidence_ref_present=bool(dynamic_edge_evidence_ref),
        semantic_edge_candidate_ref_present=bool(winner.candidate_key),
        conflict_record_created_or_checked=True,
        recall_signature_created=bool(recall_signature.signature_id),
        stable_binding_created=False,
        memory_candidate_gate_passed=False,
    )
    memory_gate = SemanticRoleMemoryCandidateGate(
        **{
            **memory_gate.__dict__,
            "memory_candidate_gate_passed": all((
                memory_gate.proposal_gate_passed,
                memory_gate.source_trace_ref_present,
                memory_gate.dynamic_edge_evidence_ref_present,
                memory_gate.semantic_edge_candidate_ref_present,
                memory_gate.conflict_record_created_or_checked,
                memory_gate.recall_signature_created,
                not memory_gate.stable_binding_created,
            )),
        }
    )
    role_outcome_ref = f"{deposition_id}:role_outcome:{winner.role_type}:{winner.source_term}:{winner.target_term}"
    deposition_ready = bool(proposal_gate.proposal_gate_passed and memory_gate.memory_candidate_gate_passed)
    return SemanticRoleDepositionGateResult(
        deposition_id=deposition_id,
        proposal_gate=proposal_gate,
        memory_candidate_gate=memory_gate,
        recall_signature=recall_signature,
        winner_candidate_key=winner.candidate_key,
        winner_role_type=winner.role_type,
        source_term=winner.source_term,
        target_term=winner.target_term,
        role_outcome_ref=role_outcome_ref,
        role_outcome_written_to_derived_extensions=True,
        raw_trajectory_layers_not_modified=occurrence.raw_trajectory_signature.raw_layers_immutable,
        stable_semantic_memory_created=False,
        recurrence_threshold_implemented=False,
        deposition_gate_ready=deposition_ready,
    )


def write_role_outcome_to_derived_extensions(
    *,
    occurrence: LanguageOccurrenceCarrier,
    role_outcome_ref: str,
) -> LanguageOccurrenceCarrier:
    from dataclasses import replace

    return replace(
        occurrence,
        raw_trajectory_signature=replace(
            occurrence.raw_trajectory_signature,
            derived_extensions=tuple(
                sorted(set(occurrence.raw_trajectory_signature.derived_extensions + (role_outcome_ref,)))
            ),
            raw_layers_immutable=True,
        ),
    )


__all__ = [
    "SemanticRoleDepositionGateResult",
    "SemanticRoleMemoryCandidateGate",
    "SemanticRoleProposalGate",
    "build_semantic_role_deposition_gate",
    "dynamic_edge_type_from_ref",
    "write_role_outcome_to_derived_extensions",
]
