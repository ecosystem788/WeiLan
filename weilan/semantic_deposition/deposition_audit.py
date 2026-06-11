"""Semantic deposition audit for 20.7.

20.7 does not create new semantic authority. It audits that deposition-facing
artifacts still originate from WeiLan kernel traces and trajectory-derived role
structure after the 20.5/20.6 adapter validation branch.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

from weilan.receipts.semantic_role_candidate_competition_deposition_gate_20_4d import (
    build_semantic_role_candidate_competition_deposition_gate_20_4d_sample,
)
from weilan.semantic_deposition.small_corpus_validation import (
    SmallSemanticCorpusValidationView,
    build_small_semantic_corpus_validation_view,
)

VERSION = "SEMANTIC-DEPOSITION-AUDIT-20.7"
SOURCE_VERSION = "SMALL-SEMANTIC-CORPUS-VALIDATION-20.6"


@dataclass(frozen=True)
class DepositionAuditItem:
    audit_item_id: str
    deposition_ref: str
    occurrence_ref: str
    recall_signature_ref: str
    source_lineage_ref: str
    dynamic_edge_type: str
    kernel_competition_ref: str
    role_outcome_ref: str
    source_trace_continuous: bool
    kernel_trace_present: bool
    trajectory_derived_role_structure: bool
    recall_signature_lineage_traces_to_occurrence_carrier: bool
    external_embedding_used: bool
    rules_directly_decide_semantic_edge: bool
    stable_semantic_memory_created: bool
    decision_merge_started: bool
    audit_item_passed: bool


@dataclass(frozen=True)
class ExternalSignalAuditItem:
    audit_item_id: str
    candidate_ref: str
    query_item_ref: str
    target_item_ref: str
    embedding_signal_ref: str
    similarity_signal_ref: str
    topk_signal_ref: str
    kernel_trace_ref: str
    bounded_field_match_signal: float
    bounded_pressure_signal: float
    external_signal_only: bool
    converted_to_internal_candidate: bool
    converted_to_bounded_pressure: bool
    kernel_trace_required_for_binding: bool
    external_similarity_creates_binding: bool
    stable_semantic_memory_created: bool
    overmerge_blocked_for_related_distinct: bool
    audit_item_passed: bool


@dataclass(frozen=True)
class SemanticDepositionAuditReport:
    version: str
    source_version: str
    deposition_items: Tuple[DepositionAuditItem, ...]
    external_signal_items: Tuple[ExternalSignalAuditItem, ...]
    all_depositions_have_kernel_trace: bool
    source_trace_continuity_verified: bool
    external_embeddings_used_as_signals_only: bool
    semantic_pressure_generated_by_weilan_rules: bool
    overmerge_prevention_verified: bool
    deposition_origin_is_trajectory_derived_role_structure: bool
    recall_signature_lineage_traces_to_occurrence_carrier: bool
    external_library_bypasses_kernel: bool
    stable_semantic_memory_created: bool
    decision_merge_started: bool
    semantic_deposition_audit_20_7_ready: bool


def _build_deposition_audit_items() -> Tuple[DepositionAuditItem, ...]:
    sample = build_semantic_role_candidate_competition_deposition_gate_20_4d_sample()
    items = []
    for sample_id, sample_item in sample["samples"].items():
        occurrence = sample_item["occurrence_with_role_outcome"]
        competition = sample_item["competition"]
        gate = sample_item["gate"]
        candidates = sample_item["candidates"]
        winner = next(candidate for candidate in candidates if candidate.candidate_key == competition.winner_candidate_key)

        source_trace_continuous = all((
            gate.proposal_gate.source_lineage_continuous,
            bool(gate.recall_signature.source_lineage_ref),
            bool(winner.source_lineage_ref),
            gate.recall_signature.source_lineage_ref == winner.source_lineage_ref,
            occurrence.occurrence_id.startswith(f"{sample_id}:"),
        ))
        kernel_trace_present = all((
            competition.semantic_role_candidate_competition_completed,
            competition.q_conservation_verified,
            competition.winner_selected_by_competition,
            gate.proposal_gate.semantic_role_candidate_competition_completed,
            gate.proposal_gate.q_conservation_verified,
        ))
        trajectory_derived_role_structure = all((
            bool(gate.recall_signature.dynamic_edge_type),
            gate.proposal_gate.dynamic_evidence_present,
            gate.memory_candidate_gate.dynamic_edge_evidence_ref_present,
            not competition.rules_directly_decide_semantic_edge,
            not any(candidate.rule_directly_decided_semantic_edge for candidate in candidates),
        ))
        recall_signature_lineage_traces_to_occurrence_carrier = all((
            gate.recall_signature.source_lineage_ref == winner.source_lineage_ref,
            gate.recall_signature.winner_role_candidate_key == winner.candidate_key,
            gate.role_outcome_ref in occurrence.raw_trajectory_signature.derived_extensions,
        ))
        external_embedding_used = any(candidate.embedding_used for candidate in candidates)
        rules_directly_decide_semantic_edge = any(
            candidate.rule_directly_decided_semantic_edge for candidate in candidates
        )
        decision_merge_started = False
        audit_item_passed = all((
            source_trace_continuous,
            kernel_trace_present,
            trajectory_derived_role_structure,
            recall_signature_lineage_traces_to_occurrence_carrier,
            not external_embedding_used,
            not rules_directly_decide_semantic_edge,
            not gate.stable_semantic_memory_created,
            not decision_merge_started,
        ))

        items.append(DepositionAuditItem(
            audit_item_id=f"semantic_deposition_audit_20_7:deposition:{sample_id}",
            deposition_ref=gate.deposition_id,
            occurrence_ref=occurrence.occurrence_id,
            recall_signature_ref=gate.recall_signature.signature_id,
            source_lineage_ref=gate.recall_signature.source_lineage_ref,
            dynamic_edge_type=gate.recall_signature.dynamic_edge_type,
            kernel_competition_ref=competition.competition_id,
            role_outcome_ref=gate.role_outcome_ref,
            source_trace_continuous=source_trace_continuous,
            kernel_trace_present=kernel_trace_present,
            trajectory_derived_role_structure=trajectory_derived_role_structure,
            recall_signature_lineage_traces_to_occurrence_carrier=recall_signature_lineage_traces_to_occurrence_carrier,
            external_embedding_used=external_embedding_used,
            rules_directly_decide_semantic_edge=rules_directly_decide_semantic_edge,
            stable_semantic_memory_created=gate.stable_semantic_memory_created,
            decision_merge_started=decision_merge_started,
            audit_item_passed=audit_item_passed,
        ))
    return tuple(items)


def _trace_by_id(view: SmallSemanticCorpusValidationView) -> Dict[str, bool]:
    return {
        trace.trace_id: trace.competition_completed and trace.q_conservation_verified
        for trace in view.kernel_traces
    }


def _build_external_signal_audit_items(
    view: SmallSemanticCorpusValidationView,
) -> Tuple[ExternalSignalAuditItem, ...]:
    trace_ready = _trace_by_id(view)
    items = []
    for candidate in view.candidates:
        converted_to_internal_candidate = candidate.candidate_ready and bool(candidate.candidate_id)
        converted_to_bounded_pressure = all((
            candidate.bounded_field_match_signal <= 0.15,
            candidate.bounded_pressure_signal <= 0.10,
            candidate.bounded_pressure_signal >= 0.0,
        ))
        external_signal_only = all((
            bool(candidate.embedding_signal_ref),
            bool(candidate.similarity_signal_ref),
            bool(candidate.topk_signal_ref),
            not candidate.external_similarity_creates_binding,
            not candidate.semantic_binding_created,
            not candidate.stable_semantic_memory_created,
        ))
        kernel_trace_required_for_binding = all((
            candidate.kernel_trace_required_for_binding,
            bool(candidate.kernel_trace_ref),
            trace_ready.get(candidate.kernel_trace_ref, False),
            not candidate.binding_allowed_by_kernel_trace,
        ))
        overmerge_blocked_for_related_distinct = (
            candidate.candidate_kind != "related_but_distinct"
            or (
                not candidate.binding_allowed_by_kernel_trace
                and not candidate.external_similarity_creates_binding
                and not candidate.semantic_binding_created
            )
        )
        audit_item_passed = all((
            external_signal_only,
            converted_to_internal_candidate,
            converted_to_bounded_pressure,
            kernel_trace_required_for_binding,
            overmerge_blocked_for_related_distinct,
            not candidate.external_similarity_creates_binding,
            not candidate.stable_semantic_memory_created,
        ))
        items.append(ExternalSignalAuditItem(
            audit_item_id=f"semantic_deposition_audit_20_7:external_signal:{candidate.query_item_id}:{candidate.target_item_id}",
            candidate_ref=candidate.candidate_id,
            query_item_ref=candidate.query_item_id,
            target_item_ref=candidate.target_item_id,
            embedding_signal_ref=candidate.embedding_signal_ref,
            similarity_signal_ref=candidate.similarity_signal_ref,
            topk_signal_ref=candidate.topk_signal_ref,
            kernel_trace_ref=candidate.kernel_trace_ref,
            bounded_field_match_signal=candidate.bounded_field_match_signal,
            bounded_pressure_signal=candidate.bounded_pressure_signal,
            external_signal_only=external_signal_only,
            converted_to_internal_candidate=converted_to_internal_candidate,
            converted_to_bounded_pressure=converted_to_bounded_pressure,
            kernel_trace_required_for_binding=kernel_trace_required_for_binding,
            external_similarity_creates_binding=candidate.external_similarity_creates_binding,
            stable_semantic_memory_created=candidate.stable_semantic_memory_created,
            overmerge_blocked_for_related_distinct=overmerge_blocked_for_related_distinct,
            audit_item_passed=audit_item_passed,
        ))
    return tuple(items)


def build_semantic_deposition_audit_report() -> SemanticDepositionAuditReport:
    deposition_items = _build_deposition_audit_items()
    corpus_view = build_small_semantic_corpus_validation_view()
    external_signal_items = _build_external_signal_audit_items(corpus_view)

    all_depositions_have_kernel_trace = all(item.kernel_trace_present for item in deposition_items)
    source_trace_continuity_verified = all(item.source_trace_continuous for item in deposition_items)
    external_embeddings_used_as_signals_only = all((
        all(not item.external_embedding_used for item in deposition_items),
        all(item.external_signal_only for item in external_signal_items),
    ))
    semantic_pressure_generated_by_weilan_rules = all((
        corpus_view.similarity_signals_converted_to_pressure,
        all(item.converted_to_bounded_pressure for item in external_signal_items),
        all(item.kernel_trace_required_for_binding for item in external_signal_items),
    ))
    overmerge_prevention_verified = all((
        corpus_view.overmerge_controlled,
        all(item.overmerge_blocked_for_related_distinct for item in external_signal_items),
    ))
    deposition_origin_is_trajectory_derived_role_structure = all(
        item.trajectory_derived_role_structure for item in deposition_items
    )
    recall_signature_lineage_traces_to_occurrence_carrier = all(
        item.recall_signature_lineage_traces_to_occurrence_carrier for item in deposition_items
    )
    external_library_bypasses_kernel = any(
        not item.kernel_trace_required_for_binding for item in external_signal_items
    )
    stable_semantic_memory_created = any((
        any(item.stable_semantic_memory_created for item in deposition_items),
        any(item.stable_semantic_memory_created for item in external_signal_items),
        corpus_view.stable_semantic_memory_created,
    ))
    decision_merge_started = any(item.decision_merge_started for item in deposition_items)
    ready = all((
        bool(deposition_items),
        bool(external_signal_items),
        corpus_view.small_semantic_corpus_validation_20_6_ready,
        all(item.audit_item_passed for item in deposition_items),
        all(item.audit_item_passed for item in external_signal_items),
        all_depositions_have_kernel_trace,
        source_trace_continuity_verified,
        external_embeddings_used_as_signals_only,
        semantic_pressure_generated_by_weilan_rules,
        overmerge_prevention_verified,
        deposition_origin_is_trajectory_derived_role_structure,
        recall_signature_lineage_traces_to_occurrence_carrier,
        not external_library_bypasses_kernel,
        not stable_semantic_memory_created,
        not decision_merge_started,
    ))

    return SemanticDepositionAuditReport(
        version=VERSION,
        source_version=SOURCE_VERSION,
        deposition_items=deposition_items,
        external_signal_items=external_signal_items,
        all_depositions_have_kernel_trace=all_depositions_have_kernel_trace,
        source_trace_continuity_verified=source_trace_continuity_verified,
        external_embeddings_used_as_signals_only=external_embeddings_used_as_signals_only,
        semantic_pressure_generated_by_weilan_rules=semantic_pressure_generated_by_weilan_rules,
        overmerge_prevention_verified=overmerge_prevention_verified,
        deposition_origin_is_trajectory_derived_role_structure=deposition_origin_is_trajectory_derived_role_structure,
        recall_signature_lineage_traces_to_occurrence_carrier=recall_signature_lineage_traces_to_occurrence_carrier,
        external_library_bypasses_kernel=external_library_bypasses_kernel,
        stable_semantic_memory_created=stable_semantic_memory_created,
        decision_merge_started=decision_merge_started,
        semantic_deposition_audit_20_7_ready=ready,
    )


__all__ = [
    "SOURCE_VERSION",
    "VERSION",
    "DepositionAuditItem",
    "ExternalSignalAuditItem",
    "SemanticDepositionAuditReport",
    "build_semantic_deposition_audit_report",
]
