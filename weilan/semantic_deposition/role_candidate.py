"""Semantic role candidate carriers for 20.4d.

Rules may create candidates and initial evidence. They do not directly create
semantic edges; candidates must compete before any deposition gate can pass.
20.4-20.7 close-hardening makes bite samples explicit role-slot competitions.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.existence import ExistenceBudget

SEMANTIC_ROLE_CANDIDATE_COMPETITION_20_4D_VERSION = "SEMANTIC-ROLE-CANDIDATE-COMPETITION-DEPOSITION-GATE-20.4d"
SEMANTIC_ROLE_CANDIDATE_COMPETITION_20_4D_SOURCE_VERSION = "WIR-TRAJECTORY-PROJECTION-DYNAMIC-EDGE-EVIDENCE-20.4c"

COARSE_COMPETITION_NOTE = "20.4d trajectory_score and recurrence_score may be 0.0"
SEMANTIC_ROLE_CANDIDATE_CARRIER_TYPE = "semantic_role_candidate_carrier"
ROLE_TYPES = (
    "modifies",
    "asserts_property_of",
    "agent_of",
    "patient_of",
    "type_of",
    "unknown_or_defer",
)
ROLE_SLOTS = (
    "attribute_role",
    "agent_slot",
    "patient_slot",
    "type_slot",
    "unknown_or_defer",
)


@dataclass(frozen=True)
class RoleEvidenceScore:
    """Evidence terms for candidate initial q."""

    dynamic_score: float
    source_order_score: float
    trajectory_score: float = 0.0
    recurrence_score: float = 0.0
    formula_version: str = "20.4d.initial_q.v1"

    @property
    def weighted_score(self) -> float:
        return (
            self.dynamic_score * 0.45
            + self.source_order_score * 0.25
            + self.trajectory_score * 0.20
            + self.recurrence_score * 0.10
        )


@dataclass(frozen=True)
class SemanticRoleCandidateCarrier:
    """Candidate semantic role relation, before competition winner selection."""

    candidate_key: str
    role_type: str
    role_slot: str
    source_term: str
    target_term: str
    surface_form: str
    active_type_ref: str
    dynamic_edge_ref: str
    source_lineage_ref: str
    evidence_score: RoleEvidenceScore
    initial_q: float
    rules_generated_candidate: bool
    rule_directly_decided_semantic_edge: bool = False
    semantic_edge_created: bool = False
    stable_semantic_binding_created: bool = False
    stable_semantic_memory_created: bool = False
    embedding_used: bool = False


def _candidate(
    *,
    candidate_key: str,
    role_type: str,
    role_slot: str,
    source_term: str,
    target_term: str,
    surface_form: str,
    active_type_ref: str,
    dynamic_edge_ref: str,
    source_lineage_ref: str,
    dynamic_score: float,
    source_order_score: float,
) -> SemanticRoleCandidateCarrier:
    return SemanticRoleCandidateCarrier(
        candidate_key=candidate_key,
        role_type=role_type,
        role_slot=role_slot,
        source_term=source_term,
        target_term=target_term,
        surface_form=surface_form,
        active_type_ref=active_type_ref,
        dynamic_edge_ref=dynamic_edge_ref,
        source_lineage_ref=source_lineage_ref,
        evidence_score=RoleEvidenceScore(
            dynamic_score=dynamic_score,
            source_order_score=source_order_score,
            trajectory_score=0.0,
            recurrence_score=0.0,
        ),
        initial_q=0.0,
        rules_generated_candidate=True,
    )


def _unknown_candidate(
    *,
    sample_id: str,
    surface_form: str,
    dynamic_edge_ref: str,
    source_lineage_ref: str,
    role_slot: str,
) -> SemanticRoleCandidateCarrier:
    return _candidate(
        candidate_key=f"{sample_id}:candidate:unknown_or_defer",
        role_type="unknown_or_defer",
        role_slot=role_slot,
        source_term="unknown",
        target_term="unknown",
        surface_form=surface_form,
        active_type_ref="provisional_type:unknown_or_defer",
        dynamic_edge_ref=dynamic_edge_ref,
        source_lineage_ref=source_lineage_ref,
        dynamic_score=0.10,
        source_order_score=0.10,
    )


def build_role_candidates_for_sample(
    *,
    sample_id: str,
    tokens: Tuple[str, ...],
    dynamic_edge_ref: str,
    source_lineage_ref: str,
    relation_focus: str = "default",
) -> Tuple[SemanticRoleCandidateCarrier, ...]:
    """Build coarse sample candidates without deciding the winner directly."""

    joined = "".join(tokens)
    candidates = []
    if tokens == ("红", "苹果"):
        candidates.extend((
            _candidate(
                candidate_key=f"{sample_id}:candidate:modifies:red_apple",
                role_type="modifies",
                role_slot="attribute_role",
                source_term="红",
                target_term="苹果",
                surface_form=joined,
                active_type_ref="provisional_type:apple",
                dynamic_edge_ref=dynamic_edge_ref,
                source_lineage_ref=source_lineage_ref,
                dynamic_score=0.95,
                source_order_score=0.90,
            ),
            _candidate(
                candidate_key=f"{sample_id}:candidate:asserts_property:red_apple",
                role_type="asserts_property_of",
                role_slot="attribute_role",
                source_term="红",
                target_term="苹果",
                surface_form=joined,
                active_type_ref="provisional_type:apple",
                dynamic_edge_ref=dynamic_edge_ref,
                source_lineage_ref=source_lineage_ref,
                dynamic_score=0.35,
                source_order_score=0.30,
            ),
        ))
        candidates.append(
            _unknown_candidate(
                sample_id=sample_id,
                surface_form=joined,
                dynamic_edge_ref=dynamic_edge_ref,
                source_lineage_ref=source_lineage_ref,
                role_slot="attribute_role",
            )
        )
    elif tokens == ("苹果", "很", "红"):
        candidates.extend((
            _candidate(
                candidate_key=f"{sample_id}:candidate:asserts_property:apple_red",
                role_type="asserts_property_of",
                role_slot="attribute_role",
                source_term="红",
                target_term="苹果",
                surface_form=joined,
                active_type_ref="provisional_type:apple",
                dynamic_edge_ref=dynamic_edge_ref,
                source_lineage_ref=source_lineage_ref,
                dynamic_score=0.95,
                source_order_score=0.85,
            ),
            _candidate(
                candidate_key=f"{sample_id}:candidate:modifies:apple_red",
                role_type="modifies",
                role_slot="attribute_role",
                source_term="红",
                target_term="苹果",
                surface_form=joined,
                active_type_ref="provisional_type:apple",
                dynamic_edge_ref=dynamic_edge_ref,
                source_lineage_ref=source_lineage_ref,
                dynamic_score=0.30,
                source_order_score=0.25,
            ),
        ))
        candidates.append(
            _unknown_candidate(
                sample_id=sample_id,
                surface_form=joined,
                dynamic_edge_ref=dynamic_edge_ref,
                source_lineage_ref=source_lineage_ref,
                role_slot="attribute_role",
            )
        )
    elif len(tokens) == 3 and tokens[1] == "咬":
        agent = tokens[0]
        patient = tokens[2]
        if relation_focus == "agent":
            candidates.extend((
                _candidate(
                    candidate_key=f"{sample_id}:candidate:agent:{agent}",
                    role_type="agent_of",
                    role_slot="agent_slot",
                    source_term=agent,
                    target_term="咬",
                    surface_form=joined,
                    active_type_ref=f"provisional_type:{agent}",
                    dynamic_edge_ref=dynamic_edge_ref,
                    source_lineage_ref=source_lineage_ref,
                    dynamic_score=0.98,
                    source_order_score=0.95,
                ),
                _candidate(
                    candidate_key=f"{sample_id}:candidate:agent_wrong:{patient}",
                    role_type="agent_of",
                    role_slot="agent_slot",
                    source_term=patient,
                    target_term="咬",
                    surface_form=joined,
                    active_type_ref=f"provisional_type:{patient}",
                    dynamic_edge_ref=dynamic_edge_ref,
                    source_lineage_ref=source_lineage_ref,
                    dynamic_score=0.24,
                    source_order_score=0.18,
                ),
            ))
            candidates.append(
                _unknown_candidate(
                    sample_id=sample_id,
                    surface_form=joined,
                    dynamic_edge_ref=dynamic_edge_ref,
                    source_lineage_ref=source_lineage_ref,
                    role_slot="agent_slot",
                )
            )
        elif relation_focus == "patient":
            candidates.extend((
                _candidate(
                    candidate_key=f"{sample_id}:candidate:patient:{patient}",
                    role_type="patient_of",
                    role_slot="patient_slot",
                    source_term=patient,
                    target_term="咬",
                    surface_form=joined,
                    active_type_ref=f"provisional_type:{patient}",
                    dynamic_edge_ref=dynamic_edge_ref,
                    source_lineage_ref=source_lineage_ref,
                    dynamic_score=0.98,
                    source_order_score=0.95,
                ),
                _candidate(
                    candidate_key=f"{sample_id}:candidate:patient_wrong:{agent}",
                    role_type="patient_of",
                    role_slot="patient_slot",
                    source_term=agent,
                    target_term="咬",
                    surface_form=joined,
                    active_type_ref=f"provisional_type:{agent}",
                    dynamic_edge_ref=dynamic_edge_ref,
                    source_lineage_ref=source_lineage_ref,
                    dynamic_score=0.24,
                    source_order_score=0.18,
                ),
            ))
            candidates.append(
                _unknown_candidate(
                    sample_id=sample_id,
                    surface_form=joined,
                    dynamic_edge_ref=dynamic_edge_ref,
                    source_lineage_ref=source_lineage_ref,
                    role_slot="patient_slot",
                )
            )
        else:
            candidates.extend((
                _candidate(
                    candidate_key=f"{sample_id}:candidate:agent:{agent}",
                    role_type="agent_of",
                    role_slot="agent_slot",
                    source_term=agent,
                    target_term="咬",
                    surface_form=joined,
                    active_type_ref=f"provisional_type:{agent}",
                    dynamic_edge_ref=dynamic_edge_ref,
                    source_lineage_ref=source_lineage_ref,
                    dynamic_score=0.98,
                    source_order_score=0.95,
                ),
                _candidate(
                    candidate_key=f"{sample_id}:candidate:patient:{patient}",
                    role_type="patient_of",
                    role_slot="patient_slot",
                    source_term=patient,
                    target_term="咬",
                    surface_form=joined,
                    active_type_ref=f"provisional_type:{patient}",
                    dynamic_edge_ref=dynamic_edge_ref,
                    source_lineage_ref=source_lineage_ref,
                    dynamic_score=0.60,
                    source_order_score=0.55,
                ),
            ))
            candidates.append(
                _unknown_candidate(
                    sample_id=sample_id,
                    surface_form=joined,
                    dynamic_edge_ref=dynamic_edge_ref,
                    source_lineage_ref=source_lineage_ref,
                    role_slot="unknown_or_defer",
                )
            )
    else:
        candidates.append(
            _unknown_candidate(
                sample_id=sample_id,
                surface_form=joined,
                dynamic_edge_ref=dynamic_edge_ref,
                source_lineage_ref=source_lineage_ref,
                role_slot="unknown_or_defer",
            )
        )

    q_map = ExistenceBudget(total_q=1.0).normalize(
        {candidate.candidate_key: candidate.evidence_score.weighted_score for candidate in candidates}
    )
    return tuple(
        SemanticRoleCandidateCarrier(
            candidate_key=candidate.candidate_key,
            role_type=candidate.role_type,
            role_slot=candidate.role_slot,
            source_term=candidate.source_term,
            target_term=candidate.target_term,
            surface_form=candidate.surface_form,
            active_type_ref=candidate.active_type_ref,
            dynamic_edge_ref=candidate.dynamic_edge_ref,
            source_lineage_ref=candidate.source_lineage_ref,
            evidence_score=candidate.evidence_score,
            initial_q=q_map.get(candidate.candidate_key, 0.0),
            rules_generated_candidate=candidate.rules_generated_candidate,
            rule_directly_decided_semantic_edge=False,
            semantic_edge_created=False,
            stable_semantic_binding_created=False,
            stable_semantic_memory_created=False,
            embedding_used=False,
        )
        for candidate in candidates
    )


def role_candidate_to_kernel_carrier(candidate: SemanticRoleCandidateCarrier) -> Carrier:
    """Convert a role candidate into a kernel carrier for competition."""

    return Carrier(
        carrier_key=candidate.candidate_key,
        carrier_type=SEMANTIC_ROLE_CANDIDATE_CARRIER_TYPE,
        q=candidate.initial_q,
        signature=(
            candidate.role_type,
            candidate.role_slot,
            candidate.source_term,
            candidate.target_term,
            candidate.dynamic_edge_ref,
        ),
        source_ref=candidate.source_lineage_ref,
        relations=(candidate.active_type_ref,),
        active=True,
    )


def candidate_by_key(candidates: Tuple[SemanticRoleCandidateCarrier, ...]) -> Dict[str, SemanticRoleCandidateCarrier]:
    return {candidate.candidate_key: candidate for candidate in candidates}


__all__ = [
    "COARSE_COMPETITION_NOTE",
    "ROLE_SLOTS",
    "ROLE_TYPES",
    "SEMANTIC_ROLE_CANDIDATE_CARRIER_TYPE",
    "SEMANTIC_ROLE_CANDIDATE_COMPETITION_20_4D_SOURCE_VERSION",
    "SEMANTIC_ROLE_CANDIDATE_COMPETITION_20_4D_VERSION",
    "RoleEvidenceScore",
    "SemanticRoleCandidateCarrier",
    "build_role_candidates_for_sample",
    "candidate_by_key",
    "role_candidate_to_kernel_carrier",
]
