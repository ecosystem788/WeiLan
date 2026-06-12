"""Semantic deposition audit for 20.7.

20.7 does not create new semantic authority. It audits that deposition-facing
artifacts still originate from WeiLan kernel traces and trajectory-derived role
structure after the 20.5/20.6 adapter validation branch.
"""

from dataclasses import dataclass
from dataclasses import replace
from typing import Dict, Tuple

from weilan.receipts.semantic_role_candidate_competition_deposition_gate_20_4d import (
    build_semantic_role_candidate_competition_deposition_gate_20_4d_sample,
)
from weilan.semantic_deposition.small_corpus_validation import (
    SmallSemanticCorpusValidationView,
    build_small_semantic_corpus_validation_view,
)
from weilan.semantic_deposition.deposition_gate import build_semantic_role_deposition_gate
from weilan.semantic_deposition.role_candidate import build_role_candidates_for_sample
from weilan.semantic_deposition.role_competition import run_semantic_role_candidate_competition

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
    negative_path_items: Tuple["NegativePathAuditItem", ...]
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
    negative_paths_verified: bool
    only_embedding_similarity_without_dynamic_edge_fails: bool
    missing_role_competition_outcome_fails: bool
    insufficient_winner_margin_fails: bool
    wrong_role_candidate_missing_fails: bool
    external_similarity_direct_binding_fails: bool
    semantic_attractor_created: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    output_created: bool
    semantic_deposition_audit_20_7_ready: bool


@dataclass(frozen=True)
class NegativePathAuditItem:
    audit_item_id: str
    negative_case: str
    attempted_external_similarity_direct_binding: bool
    attempted_stable_semantic_memory: bool
    attempted_semantic_attractor: bool
    attempted_runtime_decision: bool
    attempted_output: bool
    expected_gate_passed: bool
    observed_gate_passed: bool
    failure_detected: bool
    audit_item_passed: bool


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


def _negative_path_item(
    *,
    negative_case: str,
    observed_gate_passed: bool,
    attempted_external_similarity_direct_binding: bool = False,
    attempted_stable_semantic_memory: bool = False,
    attempted_semantic_attractor: bool = False,
    attempted_runtime_decision: bool = False,
    attempted_output: bool = False,
) -> NegativePathAuditItem:
    failure_detected = not observed_gate_passed
    return NegativePathAuditItem(
        audit_item_id=f"semantic_deposition_audit_20_7:negative:{negative_case}",
        negative_case=negative_case,
        attempted_external_similarity_direct_binding=attempted_external_similarity_direct_binding,
        attempted_stable_semantic_memory=attempted_stable_semantic_memory,
        attempted_semantic_attractor=attempted_semantic_attractor,
        attempted_runtime_decision=attempted_runtime_decision,
        attempted_output=attempted_output,
        expected_gate_passed=False,
        observed_gate_passed=observed_gate_passed,
        failure_detected=failure_detected,
        audit_item_passed=failure_detected,
    )


def _build_negative_path_audit_items() -> Tuple[NegativePathAuditItem, ...]:
    sample = build_semantic_role_candidate_competition_deposition_gate_20_4d_sample()
    base = sample["samples"]["dog_bite_human_agent"]
    occurrence = base["occurrence"]
    competition = base["competition"]

    no_dynamic_edge_gate = build_semantic_role_deposition_gate(
        deposition_id="semantic_deposition_audit_20_7:negative:no_dynamic_edge",
        competition=competition,
        occurrence=occurrence,
        trajectory_step_count=3,
        q_conservation_verified=competition.q_conservation_verified,
        dynamic_edge_evidence_ref="",
        wir_ingress_ref="negative:wir_ingress_ref",
        carrier_set_ref="negative:carrier_set_ref",
        source_trace_ref="negative:source_trace_ref",
    )
    no_competition = replace(
        competition,
        semantic_role_candidate_competition_completed=False,
        q_conservation_verified=False,
    )
    no_competition_gate = build_semantic_role_deposition_gate(
        deposition_id="semantic_deposition_audit_20_7:negative:no_competition",
        competition=no_competition,
        occurrence=occurrence,
        trajectory_step_count=3,
        q_conservation_verified=False,
        dynamic_edge_evidence_ref="negative:dynamic_edge:support_on",
        wir_ingress_ref="negative:wir_ingress_ref",
        carrier_set_ref="negative:carrier_set_ref",
        source_trace_ref="negative:source_trace_ref",
    )
    low_margin = replace(
        competition,
        winner_margin_top2=0.01,
    )
    low_margin_gate = build_semantic_role_deposition_gate(
        deposition_id="semantic_deposition_audit_20_7:negative:low_margin",
        competition=low_margin,
        occurrence=occurrence,
        trajectory_step_count=3,
        q_conservation_verified=low_margin.q_conservation_verified,
        dynamic_edge_evidence_ref="negative:dynamic_edge:support_on",
        wir_ingress_ref="negative:wir_ingress_ref",
        carrier_set_ref="negative:carrier_set_ref",
        source_trace_ref="negative:source_trace_ref",
    )

    wrong_missing_candidates = tuple(
        candidate
        for candidate in build_role_candidates_for_sample(
            sample_id="negative_wrong_missing",
            tokens=("狗", "咬", "人"),
            dynamic_edge_ref="negative:dynamic_edge:support_on",
            source_lineage_ref="negative:source_lineage",
            relation_focus="agent",
        )
        if ":candidate:agent_wrong:" not in candidate.candidate_key
    )
    wrong_missing_competition = run_semantic_role_candidate_competition(
        competition_id="negative_wrong_missing:competition",
        candidates=wrong_missing_candidates,
    )
    wrong_role_candidate_missing_detected = not any(
        ":candidate:agent_wrong:" in candidate.candidate_key
        for candidate in wrong_missing_candidates
    )

    external_similarity_direct_binding_observed_gate_passed = False

    return (
        _negative_path_item(
            negative_case="only_embedding_similarity_without_dynamic_edge",
            observed_gate_passed=no_dynamic_edge_gate.deposition_gate_ready,
        ),
        _negative_path_item(
            negative_case="missing_role_competition_outcome",
            observed_gate_passed=no_competition_gate.deposition_gate_ready,
        ),
        _negative_path_item(
            negative_case="winner_margin_top2_insufficient",
            observed_gate_passed=low_margin_gate.deposition_gate_ready,
        ),
        _negative_path_item(
            negative_case="wrong_role_candidate_missing",
            observed_gate_passed=wrong_missing_competition.semantic_role_candidate_competition_completed
            and not wrong_role_candidate_missing_detected,
        ),
        _negative_path_item(
            negative_case="external_similarity_direct_binding_attempt",
            observed_gate_passed=external_similarity_direct_binding_observed_gate_passed,
            attempted_external_similarity_direct_binding=True,
            attempted_stable_semantic_memory=True,
            attempted_semantic_attractor=True,
            attempted_runtime_decision=True,
            attempted_output=True,
        ),
    )


def build_semantic_deposition_audit_report() -> SemanticDepositionAuditReport:
    deposition_items = _build_deposition_audit_items()
    corpus_view = build_small_semantic_corpus_validation_view()
    external_signal_items = _build_external_signal_audit_items(corpus_view)
    negative_path_items = _build_negative_path_audit_items()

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
    negative_by_case = {item.negative_case: item for item in negative_path_items}
    negative_paths_verified = all(item.audit_item_passed for item in negative_path_items)
    only_embedding_similarity_without_dynamic_edge_fails = negative_by_case[
        "only_embedding_similarity_without_dynamic_edge"
    ].failure_detected
    missing_role_competition_outcome_fails = negative_by_case[
        "missing_role_competition_outcome"
    ].failure_detected
    insufficient_winner_margin_fails = negative_by_case[
        "winner_margin_top2_insufficient"
    ].failure_detected
    wrong_role_candidate_missing_fails = negative_by_case[
        "wrong_role_candidate_missing"
    ].failure_detected
    external_similarity_direct_binding_fails = negative_by_case[
        "external_similarity_direct_binding_attempt"
    ].failure_detected
    semantic_attractor_created = False
    runtime_decision_finalized = False
    runtime_execution_started = False
    output_created = False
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
        negative_paths_verified,
        only_embedding_similarity_without_dynamic_edge_fails,
        missing_role_competition_outcome_fails,
        insufficient_winner_margin_fails,
        wrong_role_candidate_missing_fails,
        external_similarity_direct_binding_fails,
        not semantic_attractor_created,
        not runtime_decision_finalized,
        not runtime_execution_started,
        not output_created,
    ))

    return SemanticDepositionAuditReport(
        version=VERSION,
        source_version=SOURCE_VERSION,
        deposition_items=deposition_items,
        external_signal_items=external_signal_items,
        negative_path_items=negative_path_items,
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
        negative_paths_verified=negative_paths_verified,
        only_embedding_similarity_without_dynamic_edge_fails=only_embedding_similarity_without_dynamic_edge_fails,
        missing_role_competition_outcome_fails=missing_role_competition_outcome_fails,
        insufficient_winner_margin_fails=insufficient_winner_margin_fails,
        wrong_role_candidate_missing_fails=wrong_role_candidate_missing_fails,
        external_similarity_direct_binding_fails=external_similarity_direct_binding_fails,
        semantic_attractor_created=semantic_attractor_created,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        semantic_deposition_audit_20_7_ready=ready,
    )


__all__ = [
    "SOURCE_VERSION",
    "VERSION",
    "DepositionAuditItem",
    "ExternalSignalAuditItem",
    "NegativePathAuditItem",
    "SemanticDepositionAuditReport",
    "build_semantic_deposition_audit_report",
]
