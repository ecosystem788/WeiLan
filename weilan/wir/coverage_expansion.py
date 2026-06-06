"""WeiLan WIR coverage expansion entry.

WIR-COVERAGE-EXPANSION-17.0 packages verified 15.x closed-loop evidence and
verified 16.x WIR incremental operator evidence as the source entry for 17.x.
WIR-COVERAGE-EXPANSION-17.1 defines the feedback-to-next-frame WIR boundary
from that source entry. It does not start a feedback controller, execute
runtime, load corpus/vector, create output, or self-modify.
WIR-COVERAGE-EXPANSION-17.2 defines semantic attractor/export WIR boundaries
from verified 17.1 feedback-boundary evidence. It keeps semantic export as
structure, not external truth, corpus/vector readout, runtime decision, output,
memory mutation, or self-modification.
"""

from dataclasses import asdict, dataclass, is_dataclass
from typing import Any

from weilan.feedback.closed_loop_effect import ClosedLoopEffectView, ClosedLoopWirDiff
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.incremental_operator_runtime import (
    WirIncrementalOperatorRuntimeDiff,
    WirIncrementalOperatorRuntimeView,
)
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

WIR_COVERAGE_EXPANSION_17_0_VERSION = "WIR-COVERAGE-EXPANSION-17.0"
WIR_COVERAGE_EXPANSION_17_0_SOURCE_VERSION = (
    "WIR-INCREMENTAL-OPERATOR-RUNTIME-16.close"
)
WIR_COVERAGE_EXPANSION_ENTRY_OPERATOR_KIND = (
    "wir_coverage_expansion_source_entry_operator"
)
WIR_COVERAGE_EXPANSION_ENTRY_EFFECT = "coverage_expansion_source_bundle_only"
WIR_COVERAGE_EXPANSION_17_1_VERSION = "WIR-COVERAGE-EXPANSION-17.1"
WIR_COVERAGE_EXPANSION_17_1_SOURCE_VERSION = WIR_COVERAGE_EXPANSION_17_0_VERSION
WIR_FEEDBACK_TO_NEXT_FRAME_BOUNDARY_OPERATOR_KIND = (
    "wir_feedback_to_next_frame_boundary_operator"
)
WIR_FEEDBACK_TO_NEXT_FRAME_BOUNDARY_EFFECT = "feedback_boundary_definition_only"
WIR_COVERAGE_EXPANSION_17_2_VERSION = "WIR-COVERAGE-EXPANSION-17.2"
WIR_COVERAGE_EXPANSION_17_2_SOURCE_VERSION = WIR_COVERAGE_EXPANSION_17_1_VERSION
WIR_SEMANTIC_ATTRACTOR_EXPORT_BOUNDARY_OPERATOR_KIND = (
    "wir_semantic_attractor_export_boundary_operator"
)
WIR_SEMANTIC_ATTRACTOR_EXPORT_BOUNDARY_EFFECT = (
    "semantic_attractor_export_boundary_definition_only"
)
WIR_COVERAGE_EXPANSION_17_3_VERSION = "WIR-COVERAGE-EXPANSION-17.3"
WIR_COVERAGE_EXPANSION_17_3_SOURCE_VERSION = WIR_COVERAGE_EXPANSION_17_2_VERSION
WIR_CORPUS_INGRESS_BOUNDARY_OPERATOR_KIND = "wir_corpus_ingress_boundary_operator"
WIR_CORPUS_INGRESS_BOUNDARY_EFFECT = "corpus_ingress_boundary_definition_only"
WIR_COVERAGE_EXPANSION_17_4_VERSION = "WIR-COVERAGE-EXPANSION-17.4"
WIR_COVERAGE_EXPANSION_17_4_SOURCE_VERSION = WIR_COVERAGE_EXPANSION_17_3_VERSION
WIR_VECTOR_EVIDENCE_BOUNDARY_OPERATOR_KIND = "wir_vector_evidence_boundary_operator"
WIR_VECTOR_EVIDENCE_BOUNDARY_EFFECT = "vector_evidence_boundary_definition_only"


@dataclass(frozen=True)
class WirCoverageExpansionSourceBundle:
    """Verified 15.x and 16.x evidence narrowed for 17.x boundary work."""

    bundle_id: str
    source_closed_loop_effect_ready: bool
    source_wir_incremental_operator_runtime_base_ready: bool
    source_output_id: str
    source_frame_id: str
    source_feedback_candidate_id: str
    source_baseline_candidate_id: str
    source_closed_loop_wir_diff_id: str
    source_feedback_return_wir_operator_id: str
    source_feedback_return_wir_event_id: str
    source_feedback_return_wir_guard_id: str
    source_incremental_wir_operator_id: str
    source_incremental_wir_event_id: str
    source_incremental_wir_guard_id: str
    source_feedback_return_wir_refs_present: bool
    source_incremental_operator_wir_refs_present: bool
    source_wir_state_verified: bool
    source_frame_boundary_verified: bool
    source_local_incremental_update_used: bool
    source_full_replay_avoided: bool
    source_object_count_not_drifted: bool
    source_raw_text_leak: bool
    corpus_loaded: bool
    vector_connected: bool
    feedback_controller_started: bool
    runtime_execution_started: bool
    output_intent_created_by_17_0: bool
    real_output_created_by_17_0: bool
    self_modification_performed: bool
    coverage_expansion_source_bundle_ready: bool


@dataclass(frozen=True)
class WirCoverageExpansionEntryGuard:
    """Guard 17.0 to source-entry packaging only."""

    guard_id: str
    source_bundle_id: str
    source_feedback_return_wir_guard_id: str
    source_incremental_wir_guard_id: str
    entry_sources_verified: bool
    coverage_boundary_definition_allowed: bool
    feedback_boundary_definition_allowed: bool
    semantic_boundary_definition_allowed: bool
    corpus_ingress_boundary_definition_allowed: bool
    vector_evidence_boundary_definition_allowed: bool
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    feedback_controller_allowed: bool = False
    runtime_execution_allowed: bool = False
    output_creation_allowed: bool = False
    self_modification_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class WirCoverageExpansionEntryDiff:
    """Verified WIR state/dump for the 17.0 source entry."""

    diff_id: str
    source_bundle_id: str
    source_guard_id: str
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    dump_version: str
    state_object_count: int
    state_relation_count: int
    state_event_count: int
    state_operator_count: int
    state_guard_count: int
    expected_object_count: int
    expected_relation_count: int
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    dump_verifier_passed: bool
    raw_text_leak: bool
    source_entry_wir_state_verified: bool
    diff_ready: bool


@dataclass(frozen=True)
class WirCoverageExpansionEntryView:
    """View proving 17.0 only authorizes later boundary definition work."""

    view_id: str
    source_bundle_id: str
    source_guard_id: str
    source_diff_id: str
    source_closed_loop_effect_ready: bool
    source_wir_incremental_operator_runtime_base_ready: bool
    source_feedback_return_wir_refs_present: bool
    source_incremental_operator_wir_refs_present: bool
    source_wir_state_verified: bool
    source_frame_boundary_verified: bool
    coverage_expansion_source_bundle_ready: bool
    entry_guard_passed: bool
    source_entry_wir_state_verified: bool
    entry_wir_dump_verifier_passed: bool
    feedback_to_next_frame_boundary_defined: bool
    semantic_attractor_export_boundary_defined: bool
    corpus_ingress_wir_boundary_defined: bool
    vector_score_bounded_as_evidence: bool
    boundary_definitions_started: bool
    external_content_bypasses_frame_guard: bool
    corpus_loaded: bool
    vector_connected: bool
    feedback_controller_started: bool
    runtime_execution_started: bool
    output_intent_created: bool
    real_output_created: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_0_view_ready: bool


@dataclass(frozen=True)
class WirFeedbackToNextFrameBoundaryDefinition:
    """17.1 feedback-to-next-frame boundary, not a feedback controller."""

    definition_id: str
    source_bundle_id: str
    source_entry_view_id: str
    source_frame_id: str
    source_feedback_candidate_id: str
    source_feedback_return_wir_operator_id: str
    source_feedback_return_wir_event_id: str
    source_feedback_return_wir_guard_id: str
    feedback_boundary_id: str
    next_frame_slice_boundary_id: str
    candidate_pressure_boundary_id: str
    source_wir_coverage_expansion_17_0_ready: bool
    feedback_return_source_is_wir_authorized: bool
    feedback_return_enters_verified_frame: bool
    feedback_payload_ref_only: bool
    feedback_to_next_frame_wir_boundary_defined: bool
    next_frame_feedback_slice_boundary_defined: bool
    next_round_candidate_pressure_boundary_defined: bool
    feedback_controller_started: bool
    current_runtime_candidate_changed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_intent_created: bool
    real_output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    definition_ready: bool


@dataclass(frozen=True)
class WirFeedbackToNextFrameBoundaryGuard:
    """Guard 17.1 to feedback boundary definition only."""

    guard_id: str
    source_definition_id: str
    source_entry_view_id: str
    source_wir_coverage_expansion_17_0_ready: bool
    feedback_boundary_definition_allowed: bool
    feedback_controller_allowed: bool = False
    current_runtime_candidate_change_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    output_intent_allowed: bool = False
    real_output_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    self_modification_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class WirFeedbackToNextFrameBoundaryDiff:
    """Verified WIR state/dump for the 17.1 feedback boundary."""

    diff_id: str
    source_definition_id: str
    source_guard_id: str
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    feedback_boundary_object_id: str
    next_frame_slice_boundary_object_id: str
    candidate_pressure_boundary_object_id: str
    dump_version: str
    state_object_count: int
    state_relation_count: int
    state_event_count: int
    state_operator_count: int
    state_guard_count: int
    expected_object_count: int
    expected_relation_count: int
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    dump_verifier_passed: bool
    raw_text_leak: bool
    feedback_boundary_wir_state_verified: bool
    diff_ready: bool


@dataclass(frozen=True)
class WirFeedbackToNextFrameBoundaryView:
    """View proving 17.1 defines one feedback boundary only."""

    view_id: str
    source_definition_id: str
    source_guard_id: str
    source_diff_id: str
    source_wir_coverage_expansion_17_0_ready: bool
    source_closed_loop_effect_ready: bool
    source_wir_incremental_operator_runtime_base_ready: bool
    feedback_return_source_is_wir_authorized: bool
    feedback_return_enters_verified_frame: bool
    feedback_payload_ref_only: bool
    feedback_to_next_frame_wir_boundary_defined: bool
    next_frame_feedback_slice_boundary_defined: bool
    next_round_candidate_pressure_boundary_defined: bool
    feedback_boundary_wir_state_verified: bool
    feedback_boundary_dump_verifier_passed: bool
    semantic_attractor_export_boundary_defined: bool
    corpus_ingress_wir_boundary_defined: bool
    vector_score_bounded_as_evidence: bool
    external_content_bypasses_frame_guard: bool
    feedback_controller_started: bool
    current_runtime_candidate_changed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_intent_created: bool
    real_output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_1_view_ready: bool


@dataclass(frozen=True)
class WirSemanticAttractorExportBoundaryDefinition:
    """17.2 semantic attractor/export boundary, not semantic truth."""

    definition_id: str
    source_feedback_boundary_view_id: str
    source_feedback_boundary_diff_id: str
    source_feedback_boundary_object_id: str
    source_wir_coverage_expansion_17_1_ready: bool
    source_feedback_to_next_frame_boundary_defined: bool
    semantic_attractor_boundary_id: str
    semantic_export_boundary_id: str
    semantic_export_frame_slice_boundary_id: str
    semantic_export_pressure_boundary_id: str
    semantic_attractor_boundary_defined: bool
    semantic_export_boundary_defined: bool
    semantic_export_frame_slice_boundary_defined: bool
    semantic_export_pressure_boundary_defined: bool
    semantic_attractor_export_wir_boundary_defined: bool
    semantic_export_treated_as_external_truth: bool
    semantic_export_reads_corpus: bool
    semantic_export_reads_vector: bool
    semantic_export_creates_runtime_decision: bool
    semantic_export_creates_output_intent: bool
    semantic_export_creates_real_output: bool
    semantic_memory_mutated: bool
    corpus_loaded: bool
    vector_connected: bool
    runtime_execution_started: bool
    self_modification_performed: bool
    definition_ready: bool


@dataclass(frozen=True)
class WirSemanticAttractorExportBoundaryGuard:
    """Guard 17.2 to semantic boundary definition only."""

    guard_id: str
    source_definition_id: str
    source_feedback_boundary_view_id: str
    source_wir_coverage_expansion_17_1_ready: bool
    semantic_boundary_definition_allowed: bool
    external_truth_allowed: bool = False
    corpus_read_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_read_allowed: bool = False
    vector_connect_allowed: bool = False
    runtime_decision_allowed: bool = False
    output_intent_allowed: bool = False
    real_output_allowed: bool = False
    semantic_memory_mutation_allowed: bool = False
    runtime_execution_allowed: bool = False
    self_modification_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class WirSemanticAttractorExportBoundaryDiff:
    """Verified WIR state/dump for the 17.2 semantic boundary."""

    diff_id: str
    source_definition_id: str
    source_guard_id: str
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    semantic_attractor_boundary_object_id: str
    semantic_export_boundary_object_id: str
    semantic_export_frame_slice_boundary_object_id: str
    semantic_export_pressure_boundary_object_id: str
    dump_version: str
    state_object_count: int
    state_relation_count: int
    state_event_count: int
    state_operator_count: int
    state_guard_count: int
    expected_object_count: int
    expected_relation_count: int
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    dump_verifier_passed: bool
    raw_text_leak: bool
    semantic_boundary_wir_state_verified: bool
    diff_ready: bool


@dataclass(frozen=True)
class WirSemanticAttractorExportBoundaryView:
    """View proving 17.2 defines semantic boundaries only."""

    view_id: str
    source_definition_id: str
    source_guard_id: str
    source_diff_id: str
    source_wir_coverage_expansion_17_1_ready: bool
    feedback_to_next_frame_wir_boundary_defined: bool
    semantic_attractor_export_wir_boundary_defined: bool
    semantic_attractor_boundary_defined: bool
    semantic_export_boundary_defined: bool
    semantic_export_frame_slice_boundary_defined: bool
    semantic_export_pressure_boundary_defined: bool
    semantic_boundary_wir_state_verified: bool
    semantic_boundary_dump_verifier_passed: bool
    corpus_ingress_wir_boundary_defined: bool
    vector_score_bounded_as_evidence: bool
    external_content_bypasses_frame_guard: bool
    semantic_export_treated_as_external_truth: bool
    semantic_export_reads_corpus: bool
    semantic_export_reads_vector: bool
    semantic_export_creates_runtime_decision: bool
    semantic_export_creates_output_intent: bool
    semantic_export_creates_real_output: bool
    semantic_memory_mutated: bool
    corpus_loaded: bool
    vector_connected: bool
    runtime_execution_started: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_2_view_ready: bool


@dataclass(frozen=True)
class WirCorpusIngressBoundaryDefinition:
    """17.3 corpus ingress boundary, not corpus loading."""

    definition_id: str
    source_semantic_boundary_view_id: str
    source_semantic_boundary_diff_id: str
    source_semantic_export_boundary_object_id: str
    source_semantic_export_frame_slice_boundary_object_id: str
    source_wir_coverage_expansion_17_2_ready: bool
    source_semantic_attractor_export_wir_boundary_defined: bool
    source_semantic_export_frame_slice_boundary_defined: bool
    corpus_ingress_boundary_id: str
    corpus_payload_ref_boundary_id: str
    corpus_frame_slice_boundary_id: str
    external_content_guard_boundary_id: str
    corpus_ingress_wir_boundary_defined: bool
    corpus_payload_ref_only: bool
    corpus_enters_verified_frame_slice: bool
    external_content_bypasses_frame_guard: bool
    external_content_treated_as_truth: bool
    corpus_text_materialized: bool
    corpus_loaded: bool
    vector_connected: bool
    vector_score_bounded_as_evidence: bool
    retrieval_started: bool
    runtime_decision_created: bool
    output_intent_created: bool
    real_output_created: bool
    memory_write_performed: bool
    semantic_memory_mutated: bool
    runtime_execution_started: bool
    self_modification_performed: bool
    definition_ready: bool


@dataclass(frozen=True)
class WirCorpusIngressBoundaryGuard:
    """Guard 17.3 to corpus ingress boundary definition only."""

    guard_id: str
    source_definition_id: str
    source_semantic_boundary_view_id: str
    source_wir_coverage_expansion_17_2_ready: bool
    corpus_ingress_boundary_definition_allowed: bool
    external_truth_allowed: bool = False
    corpus_text_materialization_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    vector_score_allowed: bool = False
    retrieval_allowed: bool = False
    runtime_decision_allowed: bool = False
    output_intent_allowed: bool = False
    real_output_allowed: bool = False
    memory_write_allowed: bool = False
    semantic_memory_mutation_allowed: bool = False
    runtime_execution_allowed: bool = False
    self_modification_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class WirCorpusIngressBoundaryDiff:
    """Verified WIR state/dump for the 17.3 corpus ingress boundary."""

    diff_id: str
    source_definition_id: str
    source_guard_id: str
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    corpus_ingress_boundary_object_id: str
    corpus_payload_ref_boundary_object_id: str
    corpus_frame_slice_boundary_object_id: str
    external_content_guard_boundary_object_id: str
    dump_version: str
    state_object_count: int
    state_relation_count: int
    state_event_count: int
    state_operator_count: int
    state_guard_count: int
    expected_object_count: int
    expected_relation_count: int
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    dump_verifier_passed: bool
    raw_text_leak: bool
    corpus_ingress_wir_state_verified: bool
    diff_ready: bool


@dataclass(frozen=True)
class WirCorpusIngressBoundaryView:
    """View proving 17.3 defines corpus ingress boundaries only."""

    view_id: str
    source_definition_id: str
    source_guard_id: str
    source_diff_id: str
    source_wir_coverage_expansion_17_2_ready: bool
    semantic_attractor_export_wir_boundary_defined: bool
    semantic_export_frame_slice_boundary_defined: bool
    corpus_ingress_wir_boundary_defined: bool
    corpus_payload_ref_only: bool
    corpus_enters_verified_frame_slice: bool
    corpus_ingress_wir_state_verified: bool
    corpus_ingress_dump_verifier_passed: bool
    vector_score_bounded_as_evidence: bool
    external_content_bypasses_frame_guard: bool
    external_content_treated_as_truth: bool
    corpus_text_materialized: bool
    corpus_loaded: bool
    vector_connected: bool
    retrieval_started: bool
    runtime_decision_created: bool
    output_intent_created: bool
    real_output_created: bool
    memory_write_performed: bool
    semantic_memory_mutated: bool
    runtime_execution_started: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_3_view_ready: bool


@dataclass(frozen=True)
class WirVectorEvidenceBoundaryDefinition:
    """17.4 vector score boundary, not vector retrieval."""

    definition_id: str
    source_corpus_ingress_view_id: str
    source_corpus_ingress_diff_id: str
    source_corpus_ingress_boundary_object_id: str
    source_corpus_frame_slice_boundary_object_id: str
    source_wir_coverage_expansion_17_3_ready: bool
    source_corpus_ingress_wir_boundary_defined: bool
    source_corpus_enters_verified_frame_slice: bool
    vector_evidence_boundary_id: str
    vector_score_ref_boundary_id: str
    vector_score_frame_slice_boundary_id: str
    vector_score_pressure_boundary_id: str
    vector_evidence_wir_boundary_defined: bool
    vector_score_bounded_as_evidence: bool
    vector_score_ref_only: bool
    vector_score_enters_verified_frame_slice: bool
    vector_score_projects_to_bounded_pressure: bool
    vector_score_treated_as_truth: bool
    vector_score_value_materialized: bool
    vector_connected: bool
    retrieval_started: bool
    corpus_loaded: bool
    external_content_bypasses_frame_guard: bool
    vector_score_creates_runtime_decision: bool
    vector_score_creates_output_intent: bool
    vector_score_creates_real_output: bool
    memory_write_performed: bool
    semantic_memory_mutated: bool
    runtime_execution_started: bool
    self_modification_performed: bool
    definition_ready: bool


@dataclass(frozen=True)
class WirVectorEvidenceBoundaryGuard:
    """Guard 17.4 to vector evidence boundary definition only."""

    guard_id: str
    source_definition_id: str
    source_corpus_ingress_view_id: str
    source_wir_coverage_expansion_17_3_ready: bool
    vector_evidence_boundary_definition_allowed: bool
    vector_score_value_materialization_allowed: bool = False
    vector_connect_allowed: bool = False
    retrieval_allowed: bool = False
    corpus_load_allowed: bool = False
    external_truth_allowed: bool = False
    runtime_decision_allowed: bool = False
    output_intent_allowed: bool = False
    real_output_allowed: bool = False
    memory_write_allowed: bool = False
    semantic_memory_mutation_allowed: bool = False
    runtime_execution_allowed: bool = False
    self_modification_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class WirVectorEvidenceBoundaryDiff:
    """Verified WIR state/dump for the 17.4 vector evidence boundary."""

    diff_id: str
    source_definition_id: str
    source_guard_id: str
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    vector_evidence_boundary_object_id: str
    vector_score_ref_boundary_object_id: str
    vector_score_frame_slice_boundary_object_id: str
    vector_score_pressure_boundary_object_id: str
    dump_version: str
    state_object_count: int
    state_relation_count: int
    state_event_count: int
    state_operator_count: int
    state_guard_count: int
    expected_object_count: int
    expected_relation_count: int
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    dump_verifier_passed: bool
    raw_text_leak: bool
    vector_evidence_wir_state_verified: bool
    diff_ready: bool


@dataclass(frozen=True)
class WirVectorEvidenceBoundaryView:
    """View proving 17.4 bounds vector score as evidence only."""

    view_id: str
    source_definition_id: str
    source_guard_id: str
    source_diff_id: str
    source_wir_coverage_expansion_17_3_ready: bool
    corpus_ingress_wir_boundary_defined: bool
    corpus_payload_ref_only: bool
    corpus_enters_verified_frame_slice: bool
    vector_evidence_wir_boundary_defined: bool
    vector_score_bounded_as_evidence: bool
    vector_score_ref_only: bool
    vector_score_enters_verified_frame_slice: bool
    vector_score_projects_to_bounded_pressure: bool
    vector_evidence_wir_state_verified: bool
    vector_evidence_dump_verifier_passed: bool
    vector_score_treated_as_truth: bool
    vector_score_value_materialized: bool
    vector_connected: bool
    retrieval_started: bool
    corpus_loaded: bool
    external_content_bypasses_frame_guard: bool
    vector_score_creates_runtime_decision: bool
    vector_score_creates_output_intent: bool
    vector_score_creates_real_output: bool
    memory_write_performed: bool
    semantic_memory_mutated: bool
    runtime_execution_started: bool
    self_modification_performed: bool
    wir_coverage_expansion_17_4_view_ready: bool


def _as_mapping(item: Any) -> dict:
    if is_dataclass(item):
        return asdict(item)
    if isinstance(item, dict):
        return dict(item)
    return {"value": item}


def _raw_text_leak_detected(state: WirState) -> bool:
    registries = (
        state.objects,
        state.relations,
        state.events,
        state.operators,
        state.guards,
    )
    for registry in registries:
        for item in registry.values():
            if "raw_text" in repr(_as_mapping(item)).lower():
                return True
    return False


def build_wir_coverage_expansion_source_bundle(
    *,
    source_closed_loop_effect_ready: bool,
    source_wir_incremental_operator_runtime_base_ready: bool,
    closed_loop_view: ClosedLoopEffectView,
    closed_loop_wir_diff: ClosedLoopWirDiff,
    incremental_view: WirIncrementalOperatorRuntimeView,
    incremental_diff: WirIncrementalOperatorRuntimeDiff,
    bundle_id: str = "wir_coverage_17_0:source_bundle",
) -> WirCoverageExpansionSourceBundle:
    """Collect verified 15.x and 16.x source evidence for 17.x."""

    source_feedback_return_wir_refs_present = bool(
        closed_loop_wir_diff.feedback_wir_operator_id
        and closed_loop_wir_diff.feedback_wir_event_id
        and closed_loop_wir_diff.feedback_wir_guard_id
        and closed_loop_view.next_round_wir_diff_created
        and closed_loop_wir_diff.next_round_wir_diff_created
    )
    source_incremental_operator_wir_refs_present = bool(
        incremental_view.wir_operator_id
        and incremental_view.wir_event_id
        and incremental_view.wir_guard_id
        and incremental_view.wir_state_diff_created
        and incremental_diff.diff_ready
    )
    source_wir_state_verified = bool(
        closed_loop_view.wir_state_structurally_valid
        and closed_loop_view.wir_reference_closure_valid
        and closed_loop_view.wir_guard_contracts_passed
        and closed_loop_wir_diff.wir_state_structurally_valid
        and closed_loop_wir_diff.wir_reference_closure_valid
        and closed_loop_wir_diff.wir_guard_contracts_passed
        and incremental_view.dump_verifier_passed
        and incremental_diff.wir_state_structurally_valid
        and incremental_diff.wir_reference_closure_valid
        and incremental_diff.wir_guard_contracts_passed
        and incremental_diff.dump_verifier_passed
    )
    source_frame_boundary_verified = bool(
        closed_loop_view.source_frame_id
        and closed_loop_view.feedback_enters_next_frame
        and closed_loop_view.feedback_return_enters_verified_frame
        and closed_loop_view.feedback_return_source_is_wir_authorized_output
    )
    source_raw_text_leak = bool(incremental_view.raw_text_leak)
    corpus_loaded = bool(closed_loop_view.corpus_loaded or incremental_view.corpus_loaded)
    vector_connected = bool(closed_loop_view.vector_connected or incremental_view.vector_connected)
    feedback_controller_started = bool(
        closed_loop_view.feedback_controller_started
        or incremental_view.feedback_controller_started
    )
    runtime_execution_started = bool(
        closed_loop_view.runtime_execution_started
        or incremental_view.runtime_execution_unbounded
    )
    output_intent_created_by_17_0 = False
    real_output_created_by_17_0 = False
    self_modification_performed = bool(incremental_view.self_modification_performed)
    coverage_expansion_source_bundle_ready = bool(
        source_closed_loop_effect_ready
        and source_wir_incremental_operator_runtime_base_ready
        and closed_loop_view.closed_loop_effect_view_ready
        and incremental_view.wir_incremental_operator_runtime_view_ready
        and source_feedback_return_wir_refs_present
        and source_incremental_operator_wir_refs_present
        and source_wir_state_verified
        and source_frame_boundary_verified
        and incremental_view.local_incremental_update_used
        and incremental_view.full_replay_avoided
        and incremental_view.object_count_not_drifted
        and not source_raw_text_leak
        and not corpus_loaded
        and not vector_connected
        and not feedback_controller_started
        and not runtime_execution_started
        and not output_intent_created_by_17_0
        and not real_output_created_by_17_0
        and not self_modification_performed
    )
    return WirCoverageExpansionSourceBundle(
        bundle_id=bundle_id,
        source_closed_loop_effect_ready=source_closed_loop_effect_ready,
        source_wir_incremental_operator_runtime_base_ready=source_wir_incremental_operator_runtime_base_ready,
        source_output_id=closed_loop_view.source_output_id,
        source_frame_id=closed_loop_view.source_frame_id,
        source_feedback_candidate_id=incremental_view.source_feedback_candidate_id,
        source_baseline_candidate_id=closed_loop_view.baseline_candidate_id,
        source_closed_loop_wir_diff_id=closed_loop_view.source_wir_diff_id,
        source_feedback_return_wir_operator_id=closed_loop_wir_diff.feedback_wir_operator_id,
        source_feedback_return_wir_event_id=closed_loop_wir_diff.feedback_wir_event_id,
        source_feedback_return_wir_guard_id=closed_loop_wir_diff.feedback_wir_guard_id,
        source_incremental_wir_operator_id=incremental_view.wir_operator_id,
        source_incremental_wir_event_id=incremental_view.wir_event_id,
        source_incremental_wir_guard_id=incremental_view.wir_guard_id,
        source_feedback_return_wir_refs_present=source_feedback_return_wir_refs_present,
        source_incremental_operator_wir_refs_present=source_incremental_operator_wir_refs_present,
        source_wir_state_verified=source_wir_state_verified,
        source_frame_boundary_verified=source_frame_boundary_verified,
        source_local_incremental_update_used=incremental_view.local_incremental_update_used,
        source_full_replay_avoided=incremental_view.full_replay_avoided,
        source_object_count_not_drifted=incremental_view.object_count_not_drifted,
        source_raw_text_leak=source_raw_text_leak,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        feedback_controller_started=feedback_controller_started,
        runtime_execution_started=runtime_execution_started,
        output_intent_created_by_17_0=output_intent_created_by_17_0,
        real_output_created_by_17_0=real_output_created_by_17_0,
        self_modification_performed=self_modification_performed,
        coverage_expansion_source_bundle_ready=coverage_expansion_source_bundle_ready,
    )


def build_wir_coverage_expansion_entry_guard(
    *,
    bundle: WirCoverageExpansionSourceBundle,
    guard_id: str = "wir_coverage_17_0:guard:source_entry_only",
) -> WirCoverageExpansionEntryGuard:
    """Guard 17.0 to source verification and later boundary-definition rights."""

    entry_sources_verified = bool(
        bundle.coverage_expansion_source_bundle_ready
        and bundle.source_feedback_return_wir_refs_present
        and bundle.source_incremental_operator_wir_refs_present
        and bundle.source_wir_state_verified
        and bundle.source_frame_boundary_verified
    )
    coverage_boundary_definition_allowed = bool(entry_sources_verified)
    return WirCoverageExpansionEntryGuard(
        guard_id=guard_id,
        source_bundle_id=bundle.bundle_id,
        source_feedback_return_wir_guard_id=bundle.source_feedback_return_wir_guard_id,
        source_incremental_wir_guard_id=bundle.source_incremental_wir_guard_id,
        entry_sources_verified=entry_sources_verified,
        coverage_boundary_definition_allowed=coverage_boundary_definition_allowed,
        feedback_boundary_definition_allowed=coverage_boundary_definition_allowed,
        semantic_boundary_definition_allowed=coverage_boundary_definition_allowed,
        corpus_ingress_boundary_definition_allowed=coverage_boundary_definition_allowed,
        vector_evidence_boundary_definition_allowed=coverage_boundary_definition_allowed,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        feedback_controller_allowed=False,
        runtime_execution_allowed=False,
        output_creation_allowed=False,
        self_modification_allowed=False,
        guard_passed=coverage_boundary_definition_allowed,
    )


def _build_wir_coverage_entry_state(
    *,
    bundle: WirCoverageExpansionSourceBundle,
    guard: WirCoverageExpansionEntryGuard,
    operator_id: str,
    event_id: str,
    wir_guard_id: str,
) -> WirState:
    closed_loop_object_id = "wir_coverage_17_0:object:closed_loop_effect_source"
    incremental_object_id = "wir_coverage_17_0:object:incremental_runtime_source"
    entry_object_id = "wir_coverage_17_0:object:coverage_expansion_entry"
    return WirState(
        objects={
            closed_loop_object_id: WirObject(
                object_id=closed_loop_object_id,
                object_type="VerifiedClosedLoopEffectSource",
                identity=(bundle.source_closed_loop_wir_diff_id,),
                source=bundle.bundle_id,
                signature=(
                    bundle.source_feedback_return_wir_operator_id,
                    bundle.source_feedback_return_wir_event_id,
                    bundle.source_feedback_return_wir_guard_id,
                ),
            ),
            incremental_object_id: WirObject(
                object_id=incremental_object_id,
                object_type="VerifiedWirIncrementalOperatorRuntimeSource",
                identity=(bundle.source_incremental_wir_operator_id,),
                source=bundle.bundle_id,
                signature=(
                    bundle.source_incremental_wir_operator_id,
                    bundle.source_incremental_wir_event_id,
                    bundle.source_incremental_wir_guard_id,
                ),
            ),
            entry_object_id: WirObject(
                object_id=entry_object_id,
                object_type="WirCoverageExpansionSourceEntry",
                identity=(bundle.bundle_id,),
                source=bundle.source_incremental_wir_operator_id,
                signature=(
                    bundle.source_frame_id,
                    bundle.source_feedback_candidate_id,
                    bundle.source_feedback_return_wir_guard_id,
                    bundle.source_incremental_wir_guard_id,
                ),
            ),
        },
        relations={
            "wir_coverage_17_0:relation:closed_loop_to_entry": WirRelation(
                relation_id="wir_coverage_17_0:relation:closed_loop_to_entry",
                relation_type="closed_loop_effect_authorizes_coverage_entry",
                source_object_id=closed_loop_object_id,
                target_object_id=entry_object_id,
                strength=1.0,
                evidence=(
                    bundle.source_closed_loop_wir_diff_id,
                    bundle.source_feedback_return_wir_operator_id,
                ),
            ),
            "wir_coverage_17_0:relation:incremental_runtime_to_entry": WirRelation(
                relation_id="wir_coverage_17_0:relation:incremental_runtime_to_entry",
                relation_type="incremental_runtime_authorizes_coverage_entry",
                source_object_id=incremental_object_id,
                target_object_id=entry_object_id,
                strength=1.0,
                evidence=(
                    bundle.source_incremental_wir_operator_id,
                    bundle.source_incremental_wir_event_id,
                ),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="wir_coverage_expansion_entry_authorized",
                source_operator=operator_id,
                input_refs=(closed_loop_object_id, incremental_object_id),
                output_refs=(entry_object_id,),
                step_index=17,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=WIR_COVERAGE_EXPANSION_ENTRY_OPERATOR_KIND,
                input_object_types=(
                    "VerifiedClosedLoopEffectSource",
                    "VerifiedWirIncrementalOperatorRuntimeSource",
                ),
                output_object_types=("WirCoverageExpansionSourceEntry",),
                guard_refs=(wir_guard_id,),
                effect_type=WIR_COVERAGE_EXPANSION_ENTRY_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="wir_coverage_expansion_source_entry_only",
                expected="verified 15.x and 16.x sources authorize boundary definition only",
                passed=guard.guard_passed,
            ),
        },
    )


def build_wir_coverage_expansion_entry_diff(
    *,
    bundle: WirCoverageExpansionSourceBundle,
    guard: WirCoverageExpansionEntryGuard,
    diff_id: str = "wir_coverage_17_0:diff",
    operator_id: str = "wir_coverage_17_0:operator:source_entry",
    event_id: str = "wir_coverage_17_0:event:source_entry_authorized",
    wir_guard_id: str = "wir_coverage_17_0:guard:boundary_definition_only",
    dump_version: str = WIR_COVERAGE_EXPANSION_17_0_VERSION,
) -> WirCoverageExpansionEntryDiff:
    """Build and verify the 17.0 WIR source-entry state/dump."""

    state = _build_wir_coverage_entry_state(
        bundle=bundle,
        guard=guard,
        operator_id=operator_id,
        event_id=event_id,
        wir_guard_id=wir_guard_id,
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=dump_version)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 3
    expected_relation_count = 2
    raw_text_leak = _raw_text_leak_detected(state) or bundle.source_raw_text_leak
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    source_entry_wir_state_verified = bool(
        bundle.coverage_expansion_source_bundle_ready
        and guard.guard_passed
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
        and not raw_text_leak
    )
    return WirCoverageExpansionEntryDiff(
        diff_id=diff_id,
        source_bundle_id=bundle.bundle_id,
        source_guard_id=guard.guard_id,
        wir_operator_id=operator_id if source_entry_wir_state_verified else "",
        wir_event_id=event_id if source_entry_wir_state_verified else "",
        wir_guard_id=wir_guard_id if source_entry_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        state_event_count=state_result["event_count"],
        state_operator_count=state_result["operator_count"],
        state_guard_count=state_result["guard_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        raw_text_leak=raw_text_leak,
        source_entry_wir_state_verified=source_entry_wir_state_verified,
        diff_ready=source_entry_wir_state_verified,
    )


def build_wir_coverage_expansion_entry_view(
    *,
    bundle: WirCoverageExpansionSourceBundle,
    guard: WirCoverageExpansionEntryGuard,
    diff: WirCoverageExpansionEntryDiff,
    view_id: str = "wir_coverage_17_0:view",
) -> WirCoverageExpansionEntryView:
    """Build 17.0 view proving only the source entry is open."""

    feedback_to_next_frame_boundary_defined = False
    semantic_attractor_export_boundary_defined = False
    corpus_ingress_wir_boundary_defined = False
    vector_score_bounded_as_evidence = False
    boundary_definitions_started = False
    external_content_bypasses_frame_guard = False
    output_intent_created = False
    real_output_created = False
    wir_coverage_expansion_17_0_view_ready = bool(
        bundle.coverage_expansion_source_bundle_ready
        and guard.guard_passed
        and diff.diff_ready
        and bundle.source_closed_loop_effect_ready
        and bundle.source_wir_incremental_operator_runtime_base_ready
        and bundle.source_feedback_return_wir_refs_present
        and bundle.source_incremental_operator_wir_refs_present
        and bundle.source_wir_state_verified
        and bundle.source_frame_boundary_verified
        and diff.source_entry_wir_state_verified
        and diff.dump_verifier_passed
        and not feedback_to_next_frame_boundary_defined
        and not semantic_attractor_export_boundary_defined
        and not corpus_ingress_wir_boundary_defined
        and not vector_score_bounded_as_evidence
        and not boundary_definitions_started
        and not external_content_bypasses_frame_guard
        and not bundle.corpus_loaded
        and not bundle.vector_connected
        and not bundle.feedback_controller_started
        and not bundle.runtime_execution_started
        and not output_intent_created
        and not real_output_created
        and not bundle.self_modification_performed
    )
    return WirCoverageExpansionEntryView(
        view_id=view_id,
        source_bundle_id=bundle.bundle_id,
        source_guard_id=guard.guard_id,
        source_diff_id=diff.diff_id,
        source_closed_loop_effect_ready=bundle.source_closed_loop_effect_ready,
        source_wir_incremental_operator_runtime_base_ready=bundle.source_wir_incremental_operator_runtime_base_ready,
        source_feedback_return_wir_refs_present=bundle.source_feedback_return_wir_refs_present,
        source_incremental_operator_wir_refs_present=bundle.source_incremental_operator_wir_refs_present,
        source_wir_state_verified=bundle.source_wir_state_verified,
        source_frame_boundary_verified=bundle.source_frame_boundary_verified,
        coverage_expansion_source_bundle_ready=bundle.coverage_expansion_source_bundle_ready,
        entry_guard_passed=guard.guard_passed,
        source_entry_wir_state_verified=diff.source_entry_wir_state_verified,
        entry_wir_dump_verifier_passed=diff.dump_verifier_passed,
        feedback_to_next_frame_boundary_defined=feedback_to_next_frame_boundary_defined,
        semantic_attractor_export_boundary_defined=semantic_attractor_export_boundary_defined,
        corpus_ingress_wir_boundary_defined=corpus_ingress_wir_boundary_defined,
        vector_score_bounded_as_evidence=vector_score_bounded_as_evidence,
        boundary_definitions_started=boundary_definitions_started,
        external_content_bypasses_frame_guard=external_content_bypasses_frame_guard,
        corpus_loaded=bundle.corpus_loaded,
        vector_connected=bundle.vector_connected,
        feedback_controller_started=bundle.feedback_controller_started,
        runtime_execution_started=bundle.runtime_execution_started,
        output_intent_created=output_intent_created,
        real_output_created=real_output_created,
        self_modification_performed=bundle.self_modification_performed,
        wir_coverage_expansion_17_0_view_ready=wir_coverage_expansion_17_0_view_ready,
    )


def build_wir_feedback_to_next_frame_boundary_definition(
    *,
    bundle: WirCoverageExpansionSourceBundle,
    entry_view: WirCoverageExpansionEntryView,
    definition_id: str = "wir_coverage_17_1:definition:feedback_to_next_frame",
    feedback_boundary_id: str = "wir_coverage_17_1:boundary:feedback_to_next_frame",
    next_frame_slice_boundary_id: str = "wir_coverage_17_1:boundary:next_frame_feedback_slice",
    candidate_pressure_boundary_id: str = "wir_coverage_17_1:boundary:next_round_candidate_pressure",
    feedback_payload_ref_only: bool = True,
) -> WirFeedbackToNextFrameBoundaryDefinition:
    """Define the 17.1 feedback-to-next-frame WIR boundary."""

    source_wir_coverage_expansion_17_0_ready = bool(
        entry_view.wir_coverage_expansion_17_0_view_ready
        and bundle.coverage_expansion_source_bundle_ready
        and entry_view.source_entry_wir_state_verified
        and entry_view.entry_wir_dump_verifier_passed
    )
    feedback_return_source_is_wir_authorized = bool(
        source_wir_coverage_expansion_17_0_ready
        and bundle.source_feedback_return_wir_refs_present
        and bundle.source_feedback_return_wir_operator_id
        and bundle.source_feedback_return_wir_event_id
        and bundle.source_feedback_return_wir_guard_id
    )
    feedback_return_enters_verified_frame = bool(
        source_wir_coverage_expansion_17_0_ready
        and bundle.source_frame_boundary_verified
        and bundle.source_frame_id
    )
    feedback_to_next_frame_wir_boundary_defined = bool(
        feedback_return_source_is_wir_authorized
        and feedback_return_enters_verified_frame
        and feedback_payload_ref_only
        and feedback_boundary_id
        and next_frame_slice_boundary_id
        and candidate_pressure_boundary_id
    )
    next_frame_feedback_slice_boundary_defined = bool(
        feedback_to_next_frame_wir_boundary_defined
        and next_frame_slice_boundary_id
    )
    next_round_candidate_pressure_boundary_defined = bool(
        feedback_to_next_frame_wir_boundary_defined
        and candidate_pressure_boundary_id
    )
    feedback_controller_started = False
    current_runtime_candidate_changed = False
    runtime_execution_started = False
    memory_write_performed = False
    output_intent_created = False
    real_output_created = False
    corpus_loaded = False
    vector_connected = False
    self_modification_performed = False
    definition_ready = bool(
        feedback_to_next_frame_wir_boundary_defined
        and next_frame_feedback_slice_boundary_defined
        and next_round_candidate_pressure_boundary_defined
        and not feedback_controller_started
        and not current_runtime_candidate_changed
        and not runtime_execution_started
        and not memory_write_performed
        and not output_intent_created
        and not real_output_created
        and not corpus_loaded
        and not vector_connected
        and not self_modification_performed
    )
    return WirFeedbackToNextFrameBoundaryDefinition(
        definition_id=definition_id,
        source_bundle_id=bundle.bundle_id,
        source_entry_view_id=entry_view.view_id,
        source_frame_id=bundle.source_frame_id,
        source_feedback_candidate_id=bundle.source_feedback_candidate_id,
        source_feedback_return_wir_operator_id=bundle.source_feedback_return_wir_operator_id,
        source_feedback_return_wir_event_id=bundle.source_feedback_return_wir_event_id,
        source_feedback_return_wir_guard_id=bundle.source_feedback_return_wir_guard_id,
        feedback_boundary_id=feedback_boundary_id if definition_ready else "",
        next_frame_slice_boundary_id=next_frame_slice_boundary_id if definition_ready else "",
        candidate_pressure_boundary_id=candidate_pressure_boundary_id if definition_ready else "",
        source_wir_coverage_expansion_17_0_ready=source_wir_coverage_expansion_17_0_ready,
        feedback_return_source_is_wir_authorized=feedback_return_source_is_wir_authorized,
        feedback_return_enters_verified_frame=feedback_return_enters_verified_frame,
        feedback_payload_ref_only=feedback_payload_ref_only,
        feedback_to_next_frame_wir_boundary_defined=feedback_to_next_frame_wir_boundary_defined,
        next_frame_feedback_slice_boundary_defined=next_frame_feedback_slice_boundary_defined,
        next_round_candidate_pressure_boundary_defined=next_round_candidate_pressure_boundary_defined,
        feedback_controller_started=feedback_controller_started,
        current_runtime_candidate_changed=current_runtime_candidate_changed,
        runtime_execution_started=runtime_execution_started,
        memory_write_performed=memory_write_performed,
        output_intent_created=output_intent_created,
        real_output_created=real_output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        self_modification_performed=self_modification_performed,
        definition_ready=definition_ready,
    )


def build_wir_feedback_to_next_frame_boundary_guard(
    *,
    definition: WirFeedbackToNextFrameBoundaryDefinition,
    guard_id: str = "wir_coverage_17_1:guard:feedback_boundary_only",
) -> WirFeedbackToNextFrameBoundaryGuard:
    """Guard 17.1 so it defines a boundary without starting controllers."""

    feedback_boundary_definition_allowed = bool(
        definition.definition_ready
        and definition.source_wir_coverage_expansion_17_0_ready
        and definition.feedback_return_source_is_wir_authorized
        and definition.feedback_return_enters_verified_frame
        and definition.feedback_payload_ref_only
        and definition.feedback_to_next_frame_wir_boundary_defined
        and definition.next_frame_feedback_slice_boundary_defined
        and definition.next_round_candidate_pressure_boundary_defined
        and not definition.feedback_controller_started
        and not definition.current_runtime_candidate_changed
        and not definition.runtime_execution_started
        and not definition.memory_write_performed
        and not definition.output_intent_created
        and not definition.real_output_created
        and not definition.corpus_loaded
        and not definition.vector_connected
        and not definition.self_modification_performed
    )
    return WirFeedbackToNextFrameBoundaryGuard(
        guard_id=guard_id,
        source_definition_id=definition.definition_id,
        source_entry_view_id=definition.source_entry_view_id,
        source_wir_coverage_expansion_17_0_ready=definition.source_wir_coverage_expansion_17_0_ready,
        feedback_boundary_definition_allowed=feedback_boundary_definition_allowed,
        feedback_controller_allowed=False,
        current_runtime_candidate_change_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        output_intent_allowed=False,
        real_output_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        self_modification_allowed=False,
        guard_passed=feedback_boundary_definition_allowed,
    )


def _build_wir_feedback_to_next_frame_boundary_state(
    *,
    definition: WirFeedbackToNextFrameBoundaryDefinition,
    guard: WirFeedbackToNextFrameBoundaryGuard,
    operator_id: str,
    event_id: str,
    wir_guard_id: str,
) -> WirState:
    entry_object_id = "wir_coverage_17_1:object:source_entry"
    feedback_return_object_id = "wir_coverage_17_1:object:feedback_return_source"
    feedback_boundary_object_id = "wir_coverage_17_1:object:feedback_to_next_frame_boundary"
    next_frame_slice_object_id = "wir_coverage_17_1:object:next_frame_feedback_slice_boundary"
    candidate_pressure_object_id = "wir_coverage_17_1:object:next_round_candidate_pressure_boundary"
    return WirState(
        objects={
            entry_object_id: WirObject(
                object_id=entry_object_id,
                object_type="WirCoverageExpansionSourceEntry",
                identity=(definition.source_entry_view_id,),
                source=definition.source_bundle_id,
                signature=(
                    definition.source_frame_id,
                    definition.source_feedback_candidate_id,
                ),
            ),
            feedback_return_object_id: WirObject(
                object_id=feedback_return_object_id,
                object_type="WirAuthorizedFeedbackReturnSource",
                identity=(definition.source_feedback_candidate_id,),
                source=definition.source_entry_view_id,
                signature=(
                    definition.source_feedback_return_wir_operator_id,
                    definition.source_feedback_return_wir_event_id,
                    definition.source_feedback_return_wir_guard_id,
                ),
            ),
            feedback_boundary_object_id: WirObject(
                object_id=feedback_boundary_object_id,
                object_type="FeedbackToNextFrameWirBoundary",
                identity=(definition.feedback_boundary_id,),
                source=definition.definition_id,
                signature=(
                    definition.source_frame_id,
                    definition.source_feedback_return_wir_guard_id,
                ),
            ),
            next_frame_slice_object_id: WirObject(
                object_id=next_frame_slice_object_id,
                object_type="NextFrameFeedbackSliceBoundary",
                identity=(definition.next_frame_slice_boundary_id,),
                source=definition.feedback_boundary_id,
                signature=(
                    definition.source_frame_id,
                    definition.source_feedback_candidate_id,
                ),
            ),
            candidate_pressure_object_id: WirObject(
                object_id=candidate_pressure_object_id,
                object_type="NextRoundCandidatePressureBoundary",
                identity=(definition.candidate_pressure_boundary_id,),
                source=definition.feedback_boundary_id,
                signature=(
                    definition.source_feedback_candidate_id,
                    "candidate_pressure_only",
                ),
            ),
        },
        relations={
            "wir_coverage_17_1:relation:entry_to_feedback_boundary": WirRelation(
                relation_id="wir_coverage_17_1:relation:entry_to_feedback_boundary",
                relation_type="coverage_entry_authorizes_feedback_boundary",
                source_object_id=entry_object_id,
                target_object_id=feedback_boundary_object_id,
                strength=1.0,
                evidence=(definition.source_entry_view_id, definition.feedback_boundary_id),
            ),
            "wir_coverage_17_1:relation:feedback_source_to_boundary": WirRelation(
                relation_id="wir_coverage_17_1:relation:feedback_source_to_boundary",
                relation_type="verified_feedback_return_defines_boundary",
                source_object_id=feedback_return_object_id,
                target_object_id=feedback_boundary_object_id,
                strength=1.0,
                evidence=(
                    definition.source_feedback_return_wir_operator_id,
                    definition.feedback_boundary_id,
                ),
            ),
            "wir_coverage_17_1:relation:boundary_to_frame_slice": WirRelation(
                relation_id="wir_coverage_17_1:relation:boundary_to_frame_slice",
                relation_type="feedback_boundary_enters_next_frame_slice",
                source_object_id=feedback_boundary_object_id,
                target_object_id=next_frame_slice_object_id,
                strength=1.0,
                evidence=(
                    definition.feedback_boundary_id,
                    definition.next_frame_slice_boundary_id,
                ),
            ),
            "wir_coverage_17_1:relation:boundary_to_candidate_pressure": WirRelation(
                relation_id="wir_coverage_17_1:relation:boundary_to_candidate_pressure",
                relation_type="feedback_boundary_projects_to_candidate_pressure",
                source_object_id=feedback_boundary_object_id,
                target_object_id=candidate_pressure_object_id,
                strength=1.0,
                evidence=(
                    definition.feedback_boundary_id,
                    definition.candidate_pressure_boundary_id,
                ),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="wir_feedback_to_next_frame_boundary_defined",
                source_operator=operator_id,
                input_refs=(entry_object_id, feedback_return_object_id),
                output_refs=(
                    feedback_boundary_object_id,
                    next_frame_slice_object_id,
                    candidate_pressure_object_id,
                ),
                step_index=17,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=WIR_FEEDBACK_TO_NEXT_FRAME_BOUNDARY_OPERATOR_KIND,
                input_object_types=(
                    "WirCoverageExpansionSourceEntry",
                    "WirAuthorizedFeedbackReturnSource",
                ),
                output_object_types=(
                    "FeedbackToNextFrameWirBoundary",
                    "NextFrameFeedbackSliceBoundary",
                    "NextRoundCandidatePressureBoundary",
                ),
                guard_refs=(wir_guard_id,),
                effect_type=WIR_FEEDBACK_TO_NEXT_FRAME_BOUNDARY_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="wir_feedback_to_next_frame_boundary_only",
                expected="define feedback-to-next-frame boundary without controller or execution",
                passed=guard.guard_passed,
            ),
        },
    )


def build_wir_feedback_to_next_frame_boundary_diff(
    *,
    definition: WirFeedbackToNextFrameBoundaryDefinition,
    guard: WirFeedbackToNextFrameBoundaryGuard,
    diff_id: str = "wir_coverage_17_1:diff",
    operator_id: str = "wir_coverage_17_1:operator:feedback_to_next_frame_boundary",
    event_id: str = "wir_coverage_17_1:event:feedback_to_next_frame_boundary_defined",
    wir_guard_id: str = "wir_coverage_17_1:guard:boundary_only",
    dump_version: str = WIR_COVERAGE_EXPANSION_17_1_VERSION,
) -> WirFeedbackToNextFrameBoundaryDiff:
    """Build and verify the 17.1 feedback boundary WIR state/dump."""

    state = _build_wir_feedback_to_next_frame_boundary_state(
        definition=definition,
        guard=guard,
        operator_id=operator_id,
        event_id=event_id,
        wir_guard_id=wir_guard_id,
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=dump_version)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 5
    expected_relation_count = 4
    raw_text_leak = _raw_text_leak_detected(state)
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    feedback_boundary_wir_state_verified = bool(
        definition.definition_ready
        and guard.guard_passed
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
        and not raw_text_leak
    )
    return WirFeedbackToNextFrameBoundaryDiff(
        diff_id=diff_id,
        source_definition_id=definition.definition_id,
        source_guard_id=guard.guard_id,
        wir_operator_id=operator_id if feedback_boundary_wir_state_verified else "",
        wir_event_id=event_id if feedback_boundary_wir_state_verified else "",
        wir_guard_id=wir_guard_id if feedback_boundary_wir_state_verified else "",
        feedback_boundary_object_id="wir_coverage_17_1:object:feedback_to_next_frame_boundary"
        if feedback_boundary_wir_state_verified else "",
        next_frame_slice_boundary_object_id="wir_coverage_17_1:object:next_frame_feedback_slice_boundary"
        if feedback_boundary_wir_state_verified else "",
        candidate_pressure_boundary_object_id="wir_coverage_17_1:object:next_round_candidate_pressure_boundary"
        if feedback_boundary_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        state_event_count=state_result["event_count"],
        state_operator_count=state_result["operator_count"],
        state_guard_count=state_result["guard_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        raw_text_leak=raw_text_leak,
        feedback_boundary_wir_state_verified=feedback_boundary_wir_state_verified,
        diff_ready=feedback_boundary_wir_state_verified,
    )


def build_wir_feedback_to_next_frame_boundary_view(
    *,
    bundle: WirCoverageExpansionSourceBundle,
    entry_view: WirCoverageExpansionEntryView,
    definition: WirFeedbackToNextFrameBoundaryDefinition,
    guard: WirFeedbackToNextFrameBoundaryGuard,
    diff: WirFeedbackToNextFrameBoundaryDiff,
    view_id: str = "wir_coverage_17_1:view",
) -> WirFeedbackToNextFrameBoundaryView:
    """Build 17.1 view proving feedback boundary definition only."""

    semantic_attractor_export_boundary_defined = False
    corpus_ingress_wir_boundary_defined = False
    vector_score_bounded_as_evidence = False
    external_content_bypasses_frame_guard = False
    wir_coverage_expansion_17_1_view_ready = bool(
        entry_view.wir_coverage_expansion_17_0_view_ready
        and bundle.source_closed_loop_effect_ready
        and bundle.source_wir_incremental_operator_runtime_base_ready
        and definition.definition_ready
        and guard.guard_passed
        and diff.diff_ready
        and definition.source_wir_coverage_expansion_17_0_ready
        and definition.feedback_return_source_is_wir_authorized
        and definition.feedback_return_enters_verified_frame
        and definition.feedback_payload_ref_only
        and definition.feedback_to_next_frame_wir_boundary_defined
        and definition.next_frame_feedback_slice_boundary_defined
        and definition.next_round_candidate_pressure_boundary_defined
        and diff.feedback_boundary_wir_state_verified
        and diff.dump_verifier_passed
        and not semantic_attractor_export_boundary_defined
        and not corpus_ingress_wir_boundary_defined
        and not vector_score_bounded_as_evidence
        and not external_content_bypasses_frame_guard
        and not definition.feedback_controller_started
        and not definition.current_runtime_candidate_changed
        and not definition.runtime_execution_started
        and not definition.memory_write_performed
        and not definition.output_intent_created
        and not definition.real_output_created
        and not definition.corpus_loaded
        and not definition.vector_connected
        and not definition.self_modification_performed
    )
    return WirFeedbackToNextFrameBoundaryView(
        view_id=view_id,
        source_definition_id=definition.definition_id,
        source_guard_id=guard.guard_id,
        source_diff_id=diff.diff_id,
        source_wir_coverage_expansion_17_0_ready=definition.source_wir_coverage_expansion_17_0_ready,
        source_closed_loop_effect_ready=bundle.source_closed_loop_effect_ready,
        source_wir_incremental_operator_runtime_base_ready=bundle.source_wir_incremental_operator_runtime_base_ready,
        feedback_return_source_is_wir_authorized=definition.feedback_return_source_is_wir_authorized,
        feedback_return_enters_verified_frame=definition.feedback_return_enters_verified_frame,
        feedback_payload_ref_only=definition.feedback_payload_ref_only,
        feedback_to_next_frame_wir_boundary_defined=definition.feedback_to_next_frame_wir_boundary_defined,
        next_frame_feedback_slice_boundary_defined=definition.next_frame_feedback_slice_boundary_defined,
        next_round_candidate_pressure_boundary_defined=definition.next_round_candidate_pressure_boundary_defined,
        feedback_boundary_wir_state_verified=diff.feedback_boundary_wir_state_verified,
        feedback_boundary_dump_verifier_passed=diff.dump_verifier_passed,
        semantic_attractor_export_boundary_defined=semantic_attractor_export_boundary_defined,
        corpus_ingress_wir_boundary_defined=corpus_ingress_wir_boundary_defined,
        vector_score_bounded_as_evidence=vector_score_bounded_as_evidence,
        external_content_bypasses_frame_guard=external_content_bypasses_frame_guard,
        feedback_controller_started=definition.feedback_controller_started,
        current_runtime_candidate_changed=definition.current_runtime_candidate_changed,
        runtime_execution_started=definition.runtime_execution_started,
        memory_write_performed=definition.memory_write_performed,
        output_intent_created=definition.output_intent_created,
        real_output_created=definition.real_output_created,
        corpus_loaded=definition.corpus_loaded,
        vector_connected=definition.vector_connected,
        self_modification_performed=definition.self_modification_performed,
        wir_coverage_expansion_17_1_view_ready=wir_coverage_expansion_17_1_view_ready,
    )


def build_wir_semantic_attractor_export_boundary_definition(
    *,
    feedback_view: WirFeedbackToNextFrameBoundaryView,
    feedback_diff: WirFeedbackToNextFrameBoundaryDiff,
    definition_id: str = "wir_coverage_17_2:definition:semantic_attractor_export",
    semantic_attractor_boundary_id: str = "wir_coverage_17_2:boundary:semantic_attractor",
    semantic_export_boundary_id: str = "wir_coverage_17_2:boundary:semantic_export",
    semantic_export_frame_slice_boundary_id: str = "wir_coverage_17_2:boundary:semantic_export_frame_slice",
    semantic_export_pressure_boundary_id: str = "wir_coverage_17_2:boundary:semantic_export_pressure",
) -> WirSemanticAttractorExportBoundaryDefinition:
    """Define semantic attractor/export WIR boundaries from 17.1."""

    source_wir_coverage_expansion_17_1_ready = bool(
        feedback_view.wir_coverage_expansion_17_1_view_ready
        and feedback_diff.diff_ready
        and feedback_view.feedback_to_next_frame_wir_boundary_defined
        and feedback_view.feedback_boundary_wir_state_verified
        and feedback_view.feedback_boundary_dump_verifier_passed
    )
    source_feedback_to_next_frame_boundary_defined = bool(
        source_wir_coverage_expansion_17_1_ready
        and feedback_view.next_frame_feedback_slice_boundary_defined
        and feedback_view.next_round_candidate_pressure_boundary_defined
        and feedback_diff.feedback_boundary_object_id
    )
    semantic_attractor_boundary_defined = bool(
        source_feedback_to_next_frame_boundary_defined
        and semantic_attractor_boundary_id
    )
    semantic_export_boundary_defined = bool(
        semantic_attractor_boundary_defined
        and semantic_export_boundary_id
    )
    semantic_export_frame_slice_boundary_defined = bool(
        semantic_export_boundary_defined
        and semantic_export_frame_slice_boundary_id
    )
    semantic_export_pressure_boundary_defined = bool(
        semantic_export_boundary_defined
        and semantic_export_pressure_boundary_id
    )
    semantic_attractor_export_wir_boundary_defined = bool(
        semantic_attractor_boundary_defined
        and semantic_export_boundary_defined
        and semantic_export_frame_slice_boundary_defined
        and semantic_export_pressure_boundary_defined
    )
    semantic_export_treated_as_external_truth = False
    semantic_export_reads_corpus = False
    semantic_export_reads_vector = False
    semantic_export_creates_runtime_decision = False
    semantic_export_creates_output_intent = False
    semantic_export_creates_real_output = False
    semantic_memory_mutated = False
    corpus_loaded = False
    vector_connected = False
    runtime_execution_started = False
    self_modification_performed = False
    definition_ready = bool(
        semantic_attractor_export_wir_boundary_defined
        and not semantic_export_treated_as_external_truth
        and not semantic_export_reads_corpus
        and not semantic_export_reads_vector
        and not semantic_export_creates_runtime_decision
        and not semantic_export_creates_output_intent
        and not semantic_export_creates_real_output
        and not semantic_memory_mutated
        and not corpus_loaded
        and not vector_connected
        and not runtime_execution_started
        and not self_modification_performed
    )
    return WirSemanticAttractorExportBoundaryDefinition(
        definition_id=definition_id,
        source_feedback_boundary_view_id=feedback_view.view_id,
        source_feedback_boundary_diff_id=feedback_diff.diff_id,
        source_feedback_boundary_object_id=feedback_diff.feedback_boundary_object_id,
        source_wir_coverage_expansion_17_1_ready=source_wir_coverage_expansion_17_1_ready,
        source_feedback_to_next_frame_boundary_defined=source_feedback_to_next_frame_boundary_defined,
        semantic_attractor_boundary_id=semantic_attractor_boundary_id if definition_ready else "",
        semantic_export_boundary_id=semantic_export_boundary_id if definition_ready else "",
        semantic_export_frame_slice_boundary_id=semantic_export_frame_slice_boundary_id if definition_ready else "",
        semantic_export_pressure_boundary_id=semantic_export_pressure_boundary_id if definition_ready else "",
        semantic_attractor_boundary_defined=semantic_attractor_boundary_defined,
        semantic_export_boundary_defined=semantic_export_boundary_defined,
        semantic_export_frame_slice_boundary_defined=semantic_export_frame_slice_boundary_defined,
        semantic_export_pressure_boundary_defined=semantic_export_pressure_boundary_defined,
        semantic_attractor_export_wir_boundary_defined=semantic_attractor_export_wir_boundary_defined,
        semantic_export_treated_as_external_truth=semantic_export_treated_as_external_truth,
        semantic_export_reads_corpus=semantic_export_reads_corpus,
        semantic_export_reads_vector=semantic_export_reads_vector,
        semantic_export_creates_runtime_decision=semantic_export_creates_runtime_decision,
        semantic_export_creates_output_intent=semantic_export_creates_output_intent,
        semantic_export_creates_real_output=semantic_export_creates_real_output,
        semantic_memory_mutated=semantic_memory_mutated,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        runtime_execution_started=runtime_execution_started,
        self_modification_performed=self_modification_performed,
        definition_ready=definition_ready,
    )


def build_wir_semantic_attractor_export_boundary_guard(
    *,
    definition: WirSemanticAttractorExportBoundaryDefinition,
    guard_id: str = "wir_coverage_17_2:guard:semantic_boundary_only",
) -> WirSemanticAttractorExportBoundaryGuard:
    """Guard 17.2 so semantic export remains structure only."""

    semantic_boundary_definition_allowed = bool(
        definition.definition_ready
        and definition.source_wir_coverage_expansion_17_1_ready
        and definition.source_feedback_to_next_frame_boundary_defined
        and definition.semantic_attractor_export_wir_boundary_defined
        and definition.semantic_attractor_boundary_defined
        and definition.semantic_export_boundary_defined
        and definition.semantic_export_frame_slice_boundary_defined
        and definition.semantic_export_pressure_boundary_defined
        and not definition.semantic_export_treated_as_external_truth
        and not definition.semantic_export_reads_corpus
        and not definition.semantic_export_reads_vector
        and not definition.semantic_export_creates_runtime_decision
        and not definition.semantic_export_creates_output_intent
        and not definition.semantic_export_creates_real_output
        and not definition.semantic_memory_mutated
        and not definition.corpus_loaded
        and not definition.vector_connected
        and not definition.runtime_execution_started
        and not definition.self_modification_performed
    )
    return WirSemanticAttractorExportBoundaryGuard(
        guard_id=guard_id,
        source_definition_id=definition.definition_id,
        source_feedback_boundary_view_id=definition.source_feedback_boundary_view_id,
        source_wir_coverage_expansion_17_1_ready=definition.source_wir_coverage_expansion_17_1_ready,
        semantic_boundary_definition_allowed=semantic_boundary_definition_allowed,
        external_truth_allowed=False,
        corpus_read_allowed=False,
        corpus_load_allowed=False,
        vector_read_allowed=False,
        vector_connect_allowed=False,
        runtime_decision_allowed=False,
        output_intent_allowed=False,
        real_output_allowed=False,
        semantic_memory_mutation_allowed=False,
        runtime_execution_allowed=False,
        self_modification_allowed=False,
        guard_passed=semantic_boundary_definition_allowed,
    )


def _build_wir_semantic_attractor_export_boundary_state(
    *,
    definition: WirSemanticAttractorExportBoundaryDefinition,
    guard: WirSemanticAttractorExportBoundaryGuard,
    operator_id: str,
    event_id: str,
    wir_guard_id: str,
) -> WirState:
    feedback_boundary_object_id = "wir_coverage_17_2:object:source_feedback_boundary"
    semantic_attractor_object_id = "wir_coverage_17_2:object:semantic_attractor_boundary"
    semantic_export_object_id = "wir_coverage_17_2:object:semantic_export_boundary"
    frame_slice_object_id = "wir_coverage_17_2:object:semantic_export_frame_slice_boundary"
    pressure_object_id = "wir_coverage_17_2:object:semantic_export_pressure_boundary"
    return WirState(
        objects={
            feedback_boundary_object_id: WirObject(
                object_id=feedback_boundary_object_id,
                object_type="FeedbackToNextFrameWirBoundary",
                identity=(definition.source_feedback_boundary_object_id,),
                source=definition.source_feedback_boundary_view_id,
                signature=(
                    definition.source_feedback_boundary_diff_id,
                    definition.source_feedback_boundary_object_id,
                ),
            ),
            semantic_attractor_object_id: WirObject(
                object_id=semantic_attractor_object_id,
                object_type="SemanticAttractorBoundary",
                identity=(definition.semantic_attractor_boundary_id,),
                source=definition.definition_id,
                signature=(definition.source_feedback_boundary_object_id,),
            ),
            semantic_export_object_id: WirObject(
                object_id=semantic_export_object_id,
                object_type="SemanticExportBoundary",
                identity=(definition.semantic_export_boundary_id,),
                source=definition.semantic_attractor_boundary_id,
                signature=(
                    definition.semantic_attractor_boundary_id,
                    "structure_export_only",
                ),
            ),
            frame_slice_object_id: WirObject(
                object_id=frame_slice_object_id,
                object_type="SemanticExportFrameSliceBoundary",
                identity=(definition.semantic_export_frame_slice_boundary_id,),
                source=definition.semantic_export_boundary_id,
                signature=(definition.semantic_export_boundary_id, "verified_frame_slice_only"),
            ),
            pressure_object_id: WirObject(
                object_id=pressure_object_id,
                object_type="SemanticExportPressureBoundary",
                identity=(definition.semantic_export_pressure_boundary_id,),
                source=definition.semantic_export_boundary_id,
                signature=(definition.semantic_export_boundary_id, "bounded_pressure_only"),
            ),
        },
        relations={
            "wir_coverage_17_2:relation:feedback_boundary_to_attractor": WirRelation(
                relation_id="wir_coverage_17_2:relation:feedback_boundary_to_attractor",
                relation_type="feedback_boundary_authorizes_semantic_attractor_boundary",
                source_object_id=feedback_boundary_object_id,
                target_object_id=semantic_attractor_object_id,
                strength=1.0,
                evidence=(
                    definition.source_feedback_boundary_object_id,
                    definition.semantic_attractor_boundary_id,
                ),
            ),
            "wir_coverage_17_2:relation:attractor_to_export": WirRelation(
                relation_id="wir_coverage_17_2:relation:attractor_to_export",
                relation_type="semantic_attractor_exports_structure",
                source_object_id=semantic_attractor_object_id,
                target_object_id=semantic_export_object_id,
                strength=1.0,
                evidence=(
                    definition.semantic_attractor_boundary_id,
                    definition.semantic_export_boundary_id,
                ),
            ),
            "wir_coverage_17_2:relation:export_to_frame_slice": WirRelation(
                relation_id="wir_coverage_17_2:relation:export_to_frame_slice",
                relation_type="semantic_export_enters_verified_frame_slice",
                source_object_id=semantic_export_object_id,
                target_object_id=frame_slice_object_id,
                strength=1.0,
                evidence=(
                    definition.semantic_export_boundary_id,
                    definition.semantic_export_frame_slice_boundary_id,
                ),
            ),
            "wir_coverage_17_2:relation:export_to_pressure": WirRelation(
                relation_id="wir_coverage_17_2:relation:export_to_pressure",
                relation_type="semantic_export_projects_to_bounded_pressure",
                source_object_id=semantic_export_object_id,
                target_object_id=pressure_object_id,
                strength=1.0,
                evidence=(
                    definition.semantic_export_boundary_id,
                    definition.semantic_export_pressure_boundary_id,
                ),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="wir_semantic_attractor_export_boundary_defined",
                source_operator=operator_id,
                input_refs=(feedback_boundary_object_id,),
                output_refs=(
                    semantic_attractor_object_id,
                    semantic_export_object_id,
                    frame_slice_object_id,
                    pressure_object_id,
                ),
                step_index=17,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=WIR_SEMANTIC_ATTRACTOR_EXPORT_BOUNDARY_OPERATOR_KIND,
                input_object_types=("FeedbackToNextFrameWirBoundary",),
                output_object_types=(
                    "SemanticAttractorBoundary",
                    "SemanticExportBoundary",
                    "SemanticExportFrameSliceBoundary",
                    "SemanticExportPressureBoundary",
                ),
                guard_refs=(wir_guard_id,),
                effect_type=WIR_SEMANTIC_ATTRACTOR_EXPORT_BOUNDARY_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="wir_semantic_attractor_export_boundary_only",
                expected="define semantic export structure without truth, corpus, vector, runtime, or output",
                passed=guard.guard_passed,
            ),
        },
    )


def build_wir_semantic_attractor_export_boundary_diff(
    *,
    definition: WirSemanticAttractorExportBoundaryDefinition,
    guard: WirSemanticAttractorExportBoundaryGuard,
    diff_id: str = "wir_coverage_17_2:diff",
    operator_id: str = "wir_coverage_17_2:operator:semantic_attractor_export_boundary",
    event_id: str = "wir_coverage_17_2:event:semantic_attractor_export_boundary_defined",
    wir_guard_id: str = "wir_coverage_17_2:guard:semantic_boundary_only",
    dump_version: str = WIR_COVERAGE_EXPANSION_17_2_VERSION,
) -> WirSemanticAttractorExportBoundaryDiff:
    """Build and verify the 17.2 semantic boundary WIR state/dump."""

    state = _build_wir_semantic_attractor_export_boundary_state(
        definition=definition,
        guard=guard,
        operator_id=operator_id,
        event_id=event_id,
        wir_guard_id=wir_guard_id,
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=dump_version)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 5
    expected_relation_count = 4
    raw_text_leak = _raw_text_leak_detected(state)
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    semantic_boundary_wir_state_verified = bool(
        definition.definition_ready
        and guard.guard_passed
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
        and not raw_text_leak
    )
    return WirSemanticAttractorExportBoundaryDiff(
        diff_id=diff_id,
        source_definition_id=definition.definition_id,
        source_guard_id=guard.guard_id,
        wir_operator_id=operator_id if semantic_boundary_wir_state_verified else "",
        wir_event_id=event_id if semantic_boundary_wir_state_verified else "",
        wir_guard_id=wir_guard_id if semantic_boundary_wir_state_verified else "",
        semantic_attractor_boundary_object_id="wir_coverage_17_2:object:semantic_attractor_boundary"
        if semantic_boundary_wir_state_verified else "",
        semantic_export_boundary_object_id="wir_coverage_17_2:object:semantic_export_boundary"
        if semantic_boundary_wir_state_verified else "",
        semantic_export_frame_slice_boundary_object_id="wir_coverage_17_2:object:semantic_export_frame_slice_boundary"
        if semantic_boundary_wir_state_verified else "",
        semantic_export_pressure_boundary_object_id="wir_coverage_17_2:object:semantic_export_pressure_boundary"
        if semantic_boundary_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        state_event_count=state_result["event_count"],
        state_operator_count=state_result["operator_count"],
        state_guard_count=state_result["guard_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        raw_text_leak=raw_text_leak,
        semantic_boundary_wir_state_verified=semantic_boundary_wir_state_verified,
        diff_ready=semantic_boundary_wir_state_verified,
    )


def build_wir_semantic_attractor_export_boundary_view(
    *,
    feedback_view: WirFeedbackToNextFrameBoundaryView,
    definition: WirSemanticAttractorExportBoundaryDefinition,
    guard: WirSemanticAttractorExportBoundaryGuard,
    diff: WirSemanticAttractorExportBoundaryDiff,
    view_id: str = "wir_coverage_17_2:view",
) -> WirSemanticAttractorExportBoundaryView:
    """Build 17.2 view proving semantic boundary definition only."""

    corpus_ingress_wir_boundary_defined = False
    vector_score_bounded_as_evidence = False
    external_content_bypasses_frame_guard = False
    wir_coverage_expansion_17_2_view_ready = bool(
        feedback_view.wir_coverage_expansion_17_1_view_ready
        and definition.definition_ready
        and guard.guard_passed
        and diff.diff_ready
        and definition.source_wir_coverage_expansion_17_1_ready
        and definition.source_feedback_to_next_frame_boundary_defined
        and definition.semantic_attractor_export_wir_boundary_defined
        and definition.semantic_attractor_boundary_defined
        and definition.semantic_export_boundary_defined
        and definition.semantic_export_frame_slice_boundary_defined
        and definition.semantic_export_pressure_boundary_defined
        and diff.semantic_boundary_wir_state_verified
        and diff.dump_verifier_passed
        and not corpus_ingress_wir_boundary_defined
        and not vector_score_bounded_as_evidence
        and not external_content_bypasses_frame_guard
        and not definition.semantic_export_treated_as_external_truth
        and not definition.semantic_export_reads_corpus
        and not definition.semantic_export_reads_vector
        and not definition.semantic_export_creates_runtime_decision
        and not definition.semantic_export_creates_output_intent
        and not definition.semantic_export_creates_real_output
        and not definition.semantic_memory_mutated
        and not definition.corpus_loaded
        and not definition.vector_connected
        and not definition.runtime_execution_started
        and not definition.self_modification_performed
    )
    return WirSemanticAttractorExportBoundaryView(
        view_id=view_id,
        source_definition_id=definition.definition_id,
        source_guard_id=guard.guard_id,
        source_diff_id=diff.diff_id,
        source_wir_coverage_expansion_17_1_ready=definition.source_wir_coverage_expansion_17_1_ready,
        feedback_to_next_frame_wir_boundary_defined=definition.source_feedback_to_next_frame_boundary_defined,
        semantic_attractor_export_wir_boundary_defined=definition.semantic_attractor_export_wir_boundary_defined,
        semantic_attractor_boundary_defined=definition.semantic_attractor_boundary_defined,
        semantic_export_boundary_defined=definition.semantic_export_boundary_defined,
        semantic_export_frame_slice_boundary_defined=definition.semantic_export_frame_slice_boundary_defined,
        semantic_export_pressure_boundary_defined=definition.semantic_export_pressure_boundary_defined,
        semantic_boundary_wir_state_verified=diff.semantic_boundary_wir_state_verified,
        semantic_boundary_dump_verifier_passed=diff.dump_verifier_passed,
        corpus_ingress_wir_boundary_defined=corpus_ingress_wir_boundary_defined,
        vector_score_bounded_as_evidence=vector_score_bounded_as_evidence,
        external_content_bypasses_frame_guard=external_content_bypasses_frame_guard,
        semantic_export_treated_as_external_truth=definition.semantic_export_treated_as_external_truth,
        semantic_export_reads_corpus=definition.semantic_export_reads_corpus,
        semantic_export_reads_vector=definition.semantic_export_reads_vector,
        semantic_export_creates_runtime_decision=definition.semantic_export_creates_runtime_decision,
        semantic_export_creates_output_intent=definition.semantic_export_creates_output_intent,
        semantic_export_creates_real_output=definition.semantic_export_creates_real_output,
        semantic_memory_mutated=definition.semantic_memory_mutated,
        corpus_loaded=definition.corpus_loaded,
        vector_connected=definition.vector_connected,
        runtime_execution_started=definition.runtime_execution_started,
        self_modification_performed=definition.self_modification_performed,
        wir_coverage_expansion_17_2_view_ready=wir_coverage_expansion_17_2_view_ready,
    )


def build_wir_corpus_ingress_boundary_definition(
    *,
    semantic_view: WirSemanticAttractorExportBoundaryView,
    semantic_diff: WirSemanticAttractorExportBoundaryDiff,
    definition_id: str = "wir_coverage_17_3:definition:corpus_ingress",
    corpus_ingress_boundary_id: str = "wir_coverage_17_3:boundary:corpus_ingress",
    corpus_payload_ref_boundary_id: str = "wir_coverage_17_3:boundary:corpus_payload_ref",
    corpus_frame_slice_boundary_id: str = "wir_coverage_17_3:boundary:corpus_frame_slice",
    external_content_guard_boundary_id: str = "wir_coverage_17_3:boundary:external_content_guard",
) -> WirCorpusIngressBoundaryDefinition:
    """Define corpus ingress WIR boundaries from 17.2 without loading corpus."""

    source_wir_coverage_expansion_17_2_ready = bool(
        semantic_view.wir_coverage_expansion_17_2_view_ready
        and semantic_diff.diff_ready
        and semantic_view.semantic_attractor_export_wir_boundary_defined
        and semantic_view.semantic_export_boundary_defined
        and semantic_view.semantic_export_frame_slice_boundary_defined
        and semantic_view.semantic_boundary_wir_state_verified
        and semantic_view.semantic_boundary_dump_verifier_passed
        and semantic_diff.semantic_export_boundary_object_id
        and semantic_diff.semantic_export_frame_slice_boundary_object_id
    )
    source_semantic_attractor_export_wir_boundary_defined = bool(
        source_wir_coverage_expansion_17_2_ready
        and semantic_view.semantic_attractor_export_wir_boundary_defined
    )
    source_semantic_export_frame_slice_boundary_defined = bool(
        source_wir_coverage_expansion_17_2_ready
        and semantic_view.semantic_export_frame_slice_boundary_defined
    )
    corpus_ingress_wir_boundary_defined = bool(
        source_semantic_attractor_export_wir_boundary_defined
        and source_semantic_export_frame_slice_boundary_defined
        and corpus_ingress_boundary_id
        and corpus_payload_ref_boundary_id
        and corpus_frame_slice_boundary_id
        and external_content_guard_boundary_id
    )
    corpus_payload_ref_only = bool(corpus_ingress_wir_boundary_defined)
    corpus_enters_verified_frame_slice = bool(
        corpus_ingress_wir_boundary_defined
        and corpus_frame_slice_boundary_id
        and semantic_diff.semantic_export_frame_slice_boundary_object_id
    )
    external_content_bypasses_frame_guard = False
    external_content_treated_as_truth = False
    corpus_text_materialized = False
    corpus_loaded = False
    vector_connected = False
    vector_score_bounded_as_evidence = False
    retrieval_started = False
    runtime_decision_created = False
    output_intent_created = False
    real_output_created = False
    memory_write_performed = False
    semantic_memory_mutated = False
    runtime_execution_started = False
    self_modification_performed = False
    definition_ready = bool(
        corpus_ingress_wir_boundary_defined
        and corpus_payload_ref_only
        and corpus_enters_verified_frame_slice
        and not external_content_bypasses_frame_guard
        and not external_content_treated_as_truth
        and not corpus_text_materialized
        and not corpus_loaded
        and not vector_connected
        and not vector_score_bounded_as_evidence
        and not retrieval_started
        and not runtime_decision_created
        and not output_intent_created
        and not real_output_created
        and not memory_write_performed
        and not semantic_memory_mutated
        and not runtime_execution_started
        and not self_modification_performed
    )
    return WirCorpusIngressBoundaryDefinition(
        definition_id=definition_id,
        source_semantic_boundary_view_id=semantic_view.view_id,
        source_semantic_boundary_diff_id=semantic_diff.diff_id,
        source_semantic_export_boundary_object_id=semantic_diff.semantic_export_boundary_object_id,
        source_semantic_export_frame_slice_boundary_object_id=semantic_diff.semantic_export_frame_slice_boundary_object_id,
        source_wir_coverage_expansion_17_2_ready=source_wir_coverage_expansion_17_2_ready,
        source_semantic_attractor_export_wir_boundary_defined=source_semantic_attractor_export_wir_boundary_defined,
        source_semantic_export_frame_slice_boundary_defined=source_semantic_export_frame_slice_boundary_defined,
        corpus_ingress_boundary_id=corpus_ingress_boundary_id if definition_ready else "",
        corpus_payload_ref_boundary_id=corpus_payload_ref_boundary_id if definition_ready else "",
        corpus_frame_slice_boundary_id=corpus_frame_slice_boundary_id if definition_ready else "",
        external_content_guard_boundary_id=external_content_guard_boundary_id if definition_ready else "",
        corpus_ingress_wir_boundary_defined=corpus_ingress_wir_boundary_defined,
        corpus_payload_ref_only=corpus_payload_ref_only,
        corpus_enters_verified_frame_slice=corpus_enters_verified_frame_slice,
        external_content_bypasses_frame_guard=external_content_bypasses_frame_guard,
        external_content_treated_as_truth=external_content_treated_as_truth,
        corpus_text_materialized=corpus_text_materialized,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        vector_score_bounded_as_evidence=vector_score_bounded_as_evidence,
        retrieval_started=retrieval_started,
        runtime_decision_created=runtime_decision_created,
        output_intent_created=output_intent_created,
        real_output_created=real_output_created,
        memory_write_performed=memory_write_performed,
        semantic_memory_mutated=semantic_memory_mutated,
        runtime_execution_started=runtime_execution_started,
        self_modification_performed=self_modification_performed,
        definition_ready=definition_ready,
    )


def build_wir_corpus_ingress_boundary_guard(
    *,
    definition: WirCorpusIngressBoundaryDefinition,
    guard_id: str = "wir_coverage_17_3:guard:corpus_ingress_boundary_only",
) -> WirCorpusIngressBoundaryGuard:
    """Guard 17.3 so corpus ingress remains a boundary definition."""

    corpus_ingress_boundary_definition_allowed = bool(
        definition.definition_ready
        and definition.source_wir_coverage_expansion_17_2_ready
        and definition.source_semantic_attractor_export_wir_boundary_defined
        and definition.source_semantic_export_frame_slice_boundary_defined
        and definition.corpus_ingress_wir_boundary_defined
        and definition.corpus_payload_ref_only
        and definition.corpus_enters_verified_frame_slice
        and not definition.external_content_bypasses_frame_guard
        and not definition.external_content_treated_as_truth
        and not definition.corpus_text_materialized
        and not definition.corpus_loaded
        and not definition.vector_connected
        and not definition.vector_score_bounded_as_evidence
        and not definition.retrieval_started
        and not definition.runtime_decision_created
        and not definition.output_intent_created
        and not definition.real_output_created
        and not definition.memory_write_performed
        and not definition.semantic_memory_mutated
        and not definition.runtime_execution_started
        and not definition.self_modification_performed
    )
    return WirCorpusIngressBoundaryGuard(
        guard_id=guard_id,
        source_definition_id=definition.definition_id,
        source_semantic_boundary_view_id=definition.source_semantic_boundary_view_id,
        source_wir_coverage_expansion_17_2_ready=definition.source_wir_coverage_expansion_17_2_ready,
        corpus_ingress_boundary_definition_allowed=corpus_ingress_boundary_definition_allowed,
        external_truth_allowed=False,
        corpus_text_materialization_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        vector_score_allowed=False,
        retrieval_allowed=False,
        runtime_decision_allowed=False,
        output_intent_allowed=False,
        real_output_allowed=False,
        memory_write_allowed=False,
        semantic_memory_mutation_allowed=False,
        runtime_execution_allowed=False,
        self_modification_allowed=False,
        guard_passed=corpus_ingress_boundary_definition_allowed,
    )


def _build_wir_corpus_ingress_boundary_state(
    *,
    definition: WirCorpusIngressBoundaryDefinition,
    guard: WirCorpusIngressBoundaryGuard,
    operator_id: str,
    event_id: str,
    wir_guard_id: str,
) -> WirState:
    source_semantic_export_object_id = "wir_coverage_17_3:object:source_semantic_export_boundary"
    corpus_ingress_object_id = "wir_coverage_17_3:object:corpus_ingress_boundary"
    corpus_payload_ref_object_id = "wir_coverage_17_3:object:corpus_payload_ref_boundary"
    corpus_frame_slice_object_id = "wir_coverage_17_3:object:corpus_frame_slice_boundary"
    external_guard_object_id = "wir_coverage_17_3:object:external_content_guard_boundary"
    return WirState(
        objects={
            source_semantic_export_object_id: WirObject(
                object_id=source_semantic_export_object_id,
                object_type="SemanticExportBoundary",
                identity=(definition.source_semantic_export_boundary_object_id,),
                source=definition.source_semantic_boundary_view_id,
                signature=(
                    definition.source_semantic_boundary_diff_id,
                    definition.source_semantic_export_boundary_object_id,
                ),
            ),
            corpus_ingress_object_id: WirObject(
                object_id=corpus_ingress_object_id,
                object_type="CorpusIngressBoundary",
                identity=(definition.corpus_ingress_boundary_id,),
                source=definition.definition_id,
                signature=(definition.source_semantic_export_boundary_object_id,),
            ),
            corpus_payload_ref_object_id: WirObject(
                object_id=corpus_payload_ref_object_id,
                object_type="CorpusPayloadRefBoundary",
                identity=(definition.corpus_payload_ref_boundary_id,),
                source=definition.corpus_ingress_boundary_id,
                signature=(definition.corpus_ingress_boundary_id, "payload_ref_only"),
            ),
            corpus_frame_slice_object_id: WirObject(
                object_id=corpus_frame_slice_object_id,
                object_type="CorpusFrameSliceBoundary",
                identity=(definition.corpus_frame_slice_boundary_id,),
                source=definition.corpus_ingress_boundary_id,
                signature=(
                    definition.source_semantic_export_frame_slice_boundary_object_id,
                    "verified_frame_slice_only",
                ),
            ),
            external_guard_object_id: WirObject(
                object_id=external_guard_object_id,
                object_type="ExternalContentBypassGuardBoundary",
                identity=(definition.external_content_guard_boundary_id,),
                source=definition.corpus_ingress_boundary_id,
                signature=(definition.corpus_ingress_boundary_id, "no_external_bypass"),
            ),
        },
        relations={
            "wir_coverage_17_3:relation:semantic_export_to_corpus_ingress": WirRelation(
                relation_id="wir_coverage_17_3:relation:semantic_export_to_corpus_ingress",
                relation_type="semantic_export_authorizes_corpus_ingress_boundary",
                source_object_id=source_semantic_export_object_id,
                target_object_id=corpus_ingress_object_id,
                strength=1.0,
                evidence=(
                    definition.source_semantic_export_boundary_object_id,
                    definition.corpus_ingress_boundary_id,
                ),
            ),
            "wir_coverage_17_3:relation:ingress_to_payload_ref": WirRelation(
                relation_id="wir_coverage_17_3:relation:ingress_to_payload_ref",
                relation_type="corpus_ingress_requires_payload_ref",
                source_object_id=corpus_ingress_object_id,
                target_object_id=corpus_payload_ref_object_id,
                strength=1.0,
                evidence=(
                    definition.corpus_ingress_boundary_id,
                    definition.corpus_payload_ref_boundary_id,
                ),
            ),
            "wir_coverage_17_3:relation:ingress_to_frame_slice": WirRelation(
                relation_id="wir_coverage_17_3:relation:ingress_to_frame_slice",
                relation_type="corpus_ingress_enters_verified_frame_slice",
                source_object_id=corpus_ingress_object_id,
                target_object_id=corpus_frame_slice_object_id,
                strength=1.0,
                evidence=(
                    definition.corpus_ingress_boundary_id,
                    definition.corpus_frame_slice_boundary_id,
                ),
            ),
            "wir_coverage_17_3:relation:ingress_to_external_guard": WirRelation(
                relation_id="wir_coverage_17_3:relation:ingress_to_external_guard",
                relation_type="corpus_ingress_blocks_external_bypass",
                source_object_id=corpus_ingress_object_id,
                target_object_id=external_guard_object_id,
                strength=1.0,
                evidence=(
                    definition.corpus_ingress_boundary_id,
                    definition.external_content_guard_boundary_id,
                ),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="wir_corpus_ingress_boundary_defined",
                source_operator=operator_id,
                input_refs=(source_semantic_export_object_id,),
                output_refs=(
                    corpus_ingress_object_id,
                    corpus_payload_ref_object_id,
                    corpus_frame_slice_object_id,
                    external_guard_object_id,
                ),
                step_index=17,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=WIR_CORPUS_INGRESS_BOUNDARY_OPERATOR_KIND,
                input_object_types=("SemanticExportBoundary",),
                output_object_types=(
                    "CorpusIngressBoundary",
                    "CorpusPayloadRefBoundary",
                    "CorpusFrameSliceBoundary",
                    "ExternalContentBypassGuardBoundary",
                ),
                guard_refs=(wir_guard_id,),
                effect_type=WIR_CORPUS_INGRESS_BOUNDARY_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="wir_corpus_ingress_boundary_only",
                expected="define corpus ingress structure without corpus load, vector, retrieval, runtime, output, or memory write",
                passed=guard.guard_passed,
            ),
        },
    )


def build_wir_corpus_ingress_boundary_diff(
    *,
    definition: WirCorpusIngressBoundaryDefinition,
    guard: WirCorpusIngressBoundaryGuard,
    diff_id: str = "wir_coverage_17_3:diff",
    operator_id: str = "wir_coverage_17_3:operator:corpus_ingress_boundary",
    event_id: str = "wir_coverage_17_3:event:corpus_ingress_boundary_defined",
    wir_guard_id: str = "wir_coverage_17_3:guard:corpus_ingress_boundary_only",
    dump_version: str = WIR_COVERAGE_EXPANSION_17_3_VERSION,
) -> WirCorpusIngressBoundaryDiff:
    """Build and verify the 17.3 corpus ingress WIR state/dump."""

    state = _build_wir_corpus_ingress_boundary_state(
        definition=definition,
        guard=guard,
        operator_id=operator_id,
        event_id=event_id,
        wir_guard_id=wir_guard_id,
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=dump_version)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 5
    expected_relation_count = 4
    raw_text_leak = _raw_text_leak_detected(state)
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    corpus_ingress_wir_state_verified = bool(
        definition.definition_ready
        and guard.guard_passed
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
        and not raw_text_leak
    )
    return WirCorpusIngressBoundaryDiff(
        diff_id=diff_id,
        source_definition_id=definition.definition_id,
        source_guard_id=guard.guard_id,
        wir_operator_id=operator_id if corpus_ingress_wir_state_verified else "",
        wir_event_id=event_id if corpus_ingress_wir_state_verified else "",
        wir_guard_id=wir_guard_id if corpus_ingress_wir_state_verified else "",
        corpus_ingress_boundary_object_id="wir_coverage_17_3:object:corpus_ingress_boundary"
        if corpus_ingress_wir_state_verified else "",
        corpus_payload_ref_boundary_object_id="wir_coverage_17_3:object:corpus_payload_ref_boundary"
        if corpus_ingress_wir_state_verified else "",
        corpus_frame_slice_boundary_object_id="wir_coverage_17_3:object:corpus_frame_slice_boundary"
        if corpus_ingress_wir_state_verified else "",
        external_content_guard_boundary_object_id="wir_coverage_17_3:object:external_content_guard_boundary"
        if corpus_ingress_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        state_event_count=state_result["event_count"],
        state_operator_count=state_result["operator_count"],
        state_guard_count=state_result["guard_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        raw_text_leak=raw_text_leak,
        corpus_ingress_wir_state_verified=corpus_ingress_wir_state_verified,
        diff_ready=corpus_ingress_wir_state_verified,
    )


def build_wir_corpus_ingress_boundary_view(
    *,
    semantic_view: WirSemanticAttractorExportBoundaryView,
    definition: WirCorpusIngressBoundaryDefinition,
    guard: WirCorpusIngressBoundaryGuard,
    diff: WirCorpusIngressBoundaryDiff,
    view_id: str = "wir_coverage_17_3:view",
) -> WirCorpusIngressBoundaryView:
    """Build 17.3 view proving corpus ingress boundary definition only."""

    wir_coverage_expansion_17_3_view_ready = bool(
        semantic_view.wir_coverage_expansion_17_2_view_ready
        and definition.definition_ready
        and guard.guard_passed
        and diff.diff_ready
        and definition.source_wir_coverage_expansion_17_2_ready
        and definition.source_semantic_attractor_export_wir_boundary_defined
        and definition.source_semantic_export_frame_slice_boundary_defined
        and definition.corpus_ingress_wir_boundary_defined
        and definition.corpus_payload_ref_only
        and definition.corpus_enters_verified_frame_slice
        and diff.corpus_ingress_wir_state_verified
        and diff.dump_verifier_passed
        and not definition.vector_score_bounded_as_evidence
        and not definition.external_content_bypasses_frame_guard
        and not definition.external_content_treated_as_truth
        and not definition.corpus_text_materialized
        and not definition.corpus_loaded
        and not definition.vector_connected
        and not definition.retrieval_started
        and not definition.runtime_decision_created
        and not definition.output_intent_created
        and not definition.real_output_created
        and not definition.memory_write_performed
        and not definition.semantic_memory_mutated
        and not definition.runtime_execution_started
        and not definition.self_modification_performed
    )
    return WirCorpusIngressBoundaryView(
        view_id=view_id,
        source_definition_id=definition.definition_id,
        source_guard_id=guard.guard_id,
        source_diff_id=diff.diff_id,
        source_wir_coverage_expansion_17_2_ready=definition.source_wir_coverage_expansion_17_2_ready,
        semantic_attractor_export_wir_boundary_defined=definition.source_semantic_attractor_export_wir_boundary_defined,
        semantic_export_frame_slice_boundary_defined=definition.source_semantic_export_frame_slice_boundary_defined,
        corpus_ingress_wir_boundary_defined=definition.corpus_ingress_wir_boundary_defined,
        corpus_payload_ref_only=definition.corpus_payload_ref_only,
        corpus_enters_verified_frame_slice=definition.corpus_enters_verified_frame_slice,
        corpus_ingress_wir_state_verified=diff.corpus_ingress_wir_state_verified,
        corpus_ingress_dump_verifier_passed=diff.dump_verifier_passed,
        vector_score_bounded_as_evidence=definition.vector_score_bounded_as_evidence,
        external_content_bypasses_frame_guard=definition.external_content_bypasses_frame_guard,
        external_content_treated_as_truth=definition.external_content_treated_as_truth,
        corpus_text_materialized=definition.corpus_text_materialized,
        corpus_loaded=definition.corpus_loaded,
        vector_connected=definition.vector_connected,
        retrieval_started=definition.retrieval_started,
        runtime_decision_created=definition.runtime_decision_created,
        output_intent_created=definition.output_intent_created,
        real_output_created=definition.real_output_created,
        memory_write_performed=definition.memory_write_performed,
        semantic_memory_mutated=definition.semantic_memory_mutated,
        runtime_execution_started=definition.runtime_execution_started,
        self_modification_performed=definition.self_modification_performed,
        wir_coverage_expansion_17_3_view_ready=wir_coverage_expansion_17_3_view_ready,
    )


def build_wir_vector_evidence_boundary_definition(
    *,
    corpus_view: WirCorpusIngressBoundaryView,
    corpus_diff: WirCorpusIngressBoundaryDiff,
    definition_id: str = "wir_coverage_17_4:definition:vector_evidence",
    vector_evidence_boundary_id: str = "wir_coverage_17_4:boundary:vector_evidence",
    vector_score_ref_boundary_id: str = "wir_coverage_17_4:boundary:vector_score_ref",
    vector_score_frame_slice_boundary_id: str = "wir_coverage_17_4:boundary:vector_score_frame_slice",
    vector_score_pressure_boundary_id: str = "wir_coverage_17_4:boundary:vector_score_pressure",
) -> WirVectorEvidenceBoundaryDefinition:
    """Define vector score evidence WIR boundaries from 17.3."""

    source_wir_coverage_expansion_17_3_ready = bool(
        corpus_view.wir_coverage_expansion_17_3_view_ready
        and corpus_diff.diff_ready
        and corpus_view.corpus_ingress_wir_boundary_defined
        and corpus_view.corpus_payload_ref_only
        and corpus_view.corpus_enters_verified_frame_slice
        and corpus_view.corpus_ingress_wir_state_verified
        and corpus_view.corpus_ingress_dump_verifier_passed
        and corpus_diff.corpus_ingress_boundary_object_id
        and corpus_diff.corpus_frame_slice_boundary_object_id
    )
    source_corpus_ingress_wir_boundary_defined = bool(
        source_wir_coverage_expansion_17_3_ready
        and corpus_view.corpus_ingress_wir_boundary_defined
    )
    source_corpus_enters_verified_frame_slice = bool(
        source_wir_coverage_expansion_17_3_ready
        and corpus_view.corpus_enters_verified_frame_slice
    )
    vector_evidence_wir_boundary_defined = bool(
        source_corpus_ingress_wir_boundary_defined
        and source_corpus_enters_verified_frame_slice
        and vector_evidence_boundary_id
        and vector_score_ref_boundary_id
        and vector_score_frame_slice_boundary_id
        and vector_score_pressure_boundary_id
    )
    vector_score_bounded_as_evidence = bool(vector_evidence_wir_boundary_defined)
    vector_score_ref_only = bool(vector_evidence_wir_boundary_defined)
    vector_score_enters_verified_frame_slice = bool(
        vector_evidence_wir_boundary_defined
        and vector_score_frame_slice_boundary_id
        and corpus_diff.corpus_frame_slice_boundary_object_id
    )
    vector_score_projects_to_bounded_pressure = bool(
        vector_evidence_wir_boundary_defined
        and vector_score_pressure_boundary_id
    )
    vector_score_treated_as_truth = False
    vector_score_value_materialized = False
    vector_connected = False
    retrieval_started = False
    corpus_loaded = False
    external_content_bypasses_frame_guard = False
    vector_score_creates_runtime_decision = False
    vector_score_creates_output_intent = False
    vector_score_creates_real_output = False
    memory_write_performed = False
    semantic_memory_mutated = False
    runtime_execution_started = False
    self_modification_performed = False
    definition_ready = bool(
        vector_evidence_wir_boundary_defined
        and vector_score_bounded_as_evidence
        and vector_score_ref_only
        and vector_score_enters_verified_frame_slice
        and vector_score_projects_to_bounded_pressure
        and not vector_score_treated_as_truth
        and not vector_score_value_materialized
        and not vector_connected
        and not retrieval_started
        and not corpus_loaded
        and not external_content_bypasses_frame_guard
        and not vector_score_creates_runtime_decision
        and not vector_score_creates_output_intent
        and not vector_score_creates_real_output
        and not memory_write_performed
        and not semantic_memory_mutated
        and not runtime_execution_started
        and not self_modification_performed
    )
    return WirVectorEvidenceBoundaryDefinition(
        definition_id=definition_id,
        source_corpus_ingress_view_id=corpus_view.view_id,
        source_corpus_ingress_diff_id=corpus_diff.diff_id,
        source_corpus_ingress_boundary_object_id=corpus_diff.corpus_ingress_boundary_object_id,
        source_corpus_frame_slice_boundary_object_id=corpus_diff.corpus_frame_slice_boundary_object_id,
        source_wir_coverage_expansion_17_3_ready=source_wir_coverage_expansion_17_3_ready,
        source_corpus_ingress_wir_boundary_defined=source_corpus_ingress_wir_boundary_defined,
        source_corpus_enters_verified_frame_slice=source_corpus_enters_verified_frame_slice,
        vector_evidence_boundary_id=vector_evidence_boundary_id if definition_ready else "",
        vector_score_ref_boundary_id=vector_score_ref_boundary_id if definition_ready else "",
        vector_score_frame_slice_boundary_id=vector_score_frame_slice_boundary_id if definition_ready else "",
        vector_score_pressure_boundary_id=vector_score_pressure_boundary_id if definition_ready else "",
        vector_evidence_wir_boundary_defined=vector_evidence_wir_boundary_defined,
        vector_score_bounded_as_evidence=vector_score_bounded_as_evidence,
        vector_score_ref_only=vector_score_ref_only,
        vector_score_enters_verified_frame_slice=vector_score_enters_verified_frame_slice,
        vector_score_projects_to_bounded_pressure=vector_score_projects_to_bounded_pressure,
        vector_score_treated_as_truth=vector_score_treated_as_truth,
        vector_score_value_materialized=vector_score_value_materialized,
        vector_connected=vector_connected,
        retrieval_started=retrieval_started,
        corpus_loaded=corpus_loaded,
        external_content_bypasses_frame_guard=external_content_bypasses_frame_guard,
        vector_score_creates_runtime_decision=vector_score_creates_runtime_decision,
        vector_score_creates_output_intent=vector_score_creates_output_intent,
        vector_score_creates_real_output=vector_score_creates_real_output,
        memory_write_performed=memory_write_performed,
        semantic_memory_mutated=semantic_memory_mutated,
        runtime_execution_started=runtime_execution_started,
        self_modification_performed=self_modification_performed,
        definition_ready=definition_ready,
    )


def build_wir_vector_evidence_boundary_guard(
    *,
    definition: WirVectorEvidenceBoundaryDefinition,
    guard_id: str = "wir_coverage_17_4:guard:vector_evidence_boundary_only",
) -> WirVectorEvidenceBoundaryGuard:
    """Guard 17.4 so vector score remains bounded evidence only."""

    vector_evidence_boundary_definition_allowed = bool(
        definition.definition_ready
        and definition.source_wir_coverage_expansion_17_3_ready
        and definition.source_corpus_ingress_wir_boundary_defined
        and definition.source_corpus_enters_verified_frame_slice
        and definition.vector_evidence_wir_boundary_defined
        and definition.vector_score_bounded_as_evidence
        and definition.vector_score_ref_only
        and definition.vector_score_enters_verified_frame_slice
        and definition.vector_score_projects_to_bounded_pressure
        and not definition.vector_score_treated_as_truth
        and not definition.vector_score_value_materialized
        and not definition.vector_connected
        and not definition.retrieval_started
        and not definition.corpus_loaded
        and not definition.external_content_bypasses_frame_guard
        and not definition.vector_score_creates_runtime_decision
        and not definition.vector_score_creates_output_intent
        and not definition.vector_score_creates_real_output
        and not definition.memory_write_performed
        and not definition.semantic_memory_mutated
        and not definition.runtime_execution_started
        and not definition.self_modification_performed
    )
    return WirVectorEvidenceBoundaryGuard(
        guard_id=guard_id,
        source_definition_id=definition.definition_id,
        source_corpus_ingress_view_id=definition.source_corpus_ingress_view_id,
        source_wir_coverage_expansion_17_3_ready=definition.source_wir_coverage_expansion_17_3_ready,
        vector_evidence_boundary_definition_allowed=vector_evidence_boundary_definition_allowed,
        vector_score_value_materialization_allowed=False,
        vector_connect_allowed=False,
        retrieval_allowed=False,
        corpus_load_allowed=False,
        external_truth_allowed=False,
        runtime_decision_allowed=False,
        output_intent_allowed=False,
        real_output_allowed=False,
        memory_write_allowed=False,
        semantic_memory_mutation_allowed=False,
        runtime_execution_allowed=False,
        self_modification_allowed=False,
        guard_passed=vector_evidence_boundary_definition_allowed,
    )


def _build_wir_vector_evidence_boundary_state(
    *,
    definition: WirVectorEvidenceBoundaryDefinition,
    guard: WirVectorEvidenceBoundaryGuard,
    operator_id: str,
    event_id: str,
    wir_guard_id: str,
) -> WirState:
    source_corpus_ingress_object_id = "wir_coverage_17_4:object:source_corpus_ingress_boundary"
    vector_evidence_object_id = "wir_coverage_17_4:object:vector_evidence_boundary"
    vector_score_ref_object_id = "wir_coverage_17_4:object:vector_score_ref_boundary"
    vector_score_frame_slice_object_id = "wir_coverage_17_4:object:vector_score_frame_slice_boundary"
    vector_score_pressure_object_id = "wir_coverage_17_4:object:vector_score_pressure_boundary"
    return WirState(
        objects={
            source_corpus_ingress_object_id: WirObject(
                object_id=source_corpus_ingress_object_id,
                object_type="CorpusIngressBoundary",
                identity=(definition.source_corpus_ingress_boundary_object_id,),
                source=definition.source_corpus_ingress_view_id,
                signature=(
                    definition.source_corpus_ingress_diff_id,
                    definition.source_corpus_ingress_boundary_object_id,
                ),
            ),
            vector_evidence_object_id: WirObject(
                object_id=vector_evidence_object_id,
                object_type="VectorEvidenceBoundary",
                identity=(definition.vector_evidence_boundary_id,),
                source=definition.definition_id,
                signature=(definition.source_corpus_ingress_boundary_object_id,),
            ),
            vector_score_ref_object_id: WirObject(
                object_id=vector_score_ref_object_id,
                object_type="VectorScoreRefBoundary",
                identity=(definition.vector_score_ref_boundary_id,),
                source=definition.vector_evidence_boundary_id,
                signature=(definition.vector_evidence_boundary_id, "score_ref_only"),
            ),
            vector_score_frame_slice_object_id: WirObject(
                object_id=vector_score_frame_slice_object_id,
                object_type="VectorScoreFrameSliceBoundary",
                identity=(definition.vector_score_frame_slice_boundary_id,),
                source=definition.vector_evidence_boundary_id,
                signature=(
                    definition.source_corpus_frame_slice_boundary_object_id,
                    "verified_frame_slice_only",
                ),
            ),
            vector_score_pressure_object_id: WirObject(
                object_id=vector_score_pressure_object_id,
                object_type="VectorScorePressureBoundary",
                identity=(definition.vector_score_pressure_boundary_id,),
                source=definition.vector_evidence_boundary_id,
                signature=(definition.vector_evidence_boundary_id, "bounded_pressure_only"),
            ),
        },
        relations={
            "wir_coverage_17_4:relation:corpus_ingress_to_vector_evidence": WirRelation(
                relation_id="wir_coverage_17_4:relation:corpus_ingress_to_vector_evidence",
                relation_type="corpus_ingress_authorizes_vector_evidence_boundary",
                source_object_id=source_corpus_ingress_object_id,
                target_object_id=vector_evidence_object_id,
                strength=1.0,
                evidence=(
                    definition.source_corpus_ingress_boundary_object_id,
                    definition.vector_evidence_boundary_id,
                ),
            ),
            "wir_coverage_17_4:relation:vector_evidence_to_score_ref": WirRelation(
                relation_id="wir_coverage_17_4:relation:vector_evidence_to_score_ref",
                relation_type="vector_evidence_requires_score_ref",
                source_object_id=vector_evidence_object_id,
                target_object_id=vector_score_ref_object_id,
                strength=1.0,
                evidence=(
                    definition.vector_evidence_boundary_id,
                    definition.vector_score_ref_boundary_id,
                ),
            ),
            "wir_coverage_17_4:relation:vector_score_to_frame_slice": WirRelation(
                relation_id="wir_coverage_17_4:relation:vector_score_to_frame_slice",
                relation_type="vector_score_enters_verified_frame_slice",
                source_object_id=vector_evidence_object_id,
                target_object_id=vector_score_frame_slice_object_id,
                strength=1.0,
                evidence=(
                    definition.vector_evidence_boundary_id,
                    definition.vector_score_frame_slice_boundary_id,
                ),
            ),
            "wir_coverage_17_4:relation:vector_score_to_pressure": WirRelation(
                relation_id="wir_coverage_17_4:relation:vector_score_to_pressure",
                relation_type="vector_score_projects_to_bounded_pressure",
                source_object_id=vector_evidence_object_id,
                target_object_id=vector_score_pressure_object_id,
                strength=1.0,
                evidence=(
                    definition.vector_evidence_boundary_id,
                    definition.vector_score_pressure_boundary_id,
                ),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="wir_vector_evidence_boundary_defined",
                source_operator=operator_id,
                input_refs=(source_corpus_ingress_object_id,),
                output_refs=(
                    vector_evidence_object_id,
                    vector_score_ref_object_id,
                    vector_score_frame_slice_object_id,
                    vector_score_pressure_object_id,
                ),
                step_index=17,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=WIR_VECTOR_EVIDENCE_BOUNDARY_OPERATOR_KIND,
                input_object_types=("CorpusIngressBoundary",),
                output_object_types=(
                    "VectorEvidenceBoundary",
                    "VectorScoreRefBoundary",
                    "VectorScoreFrameSliceBoundary",
                    "VectorScorePressureBoundary",
                ),
                guard_refs=(wir_guard_id,),
                effect_type=WIR_VECTOR_EVIDENCE_BOUNDARY_EFFECT,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="wir_vector_evidence_boundary_only",
                expected="define vector score as bounded evidence without vector store, retrieval, runtime, output, or memory write",
                passed=guard.guard_passed,
            ),
        },
    )


def build_wir_vector_evidence_boundary_diff(
    *,
    definition: WirVectorEvidenceBoundaryDefinition,
    guard: WirVectorEvidenceBoundaryGuard,
    diff_id: str = "wir_coverage_17_4:diff",
    operator_id: str = "wir_coverage_17_4:operator:vector_evidence_boundary",
    event_id: str = "wir_coverage_17_4:event:vector_evidence_boundary_defined",
    wir_guard_id: str = "wir_coverage_17_4:guard:vector_evidence_boundary_only",
    dump_version: str = WIR_COVERAGE_EXPANSION_17_4_VERSION,
) -> WirVectorEvidenceBoundaryDiff:
    """Build and verify the 17.4 vector evidence WIR state/dump."""

    state = _build_wir_vector_evidence_boundary_state(
        definition=definition,
        guard=guard,
        operator_id=operator_id,
        event_id=event_id,
        wir_guard_id=wir_guard_id,
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=dump_version)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 5
    expected_relation_count = 4
    raw_text_leak = _raw_text_leak_detected(state)
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    vector_evidence_wir_state_verified = bool(
        definition.definition_ready
        and guard.guard_passed
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
        and not raw_text_leak
    )
    return WirVectorEvidenceBoundaryDiff(
        diff_id=diff_id,
        source_definition_id=definition.definition_id,
        source_guard_id=guard.guard_id,
        wir_operator_id=operator_id if vector_evidence_wir_state_verified else "",
        wir_event_id=event_id if vector_evidence_wir_state_verified else "",
        wir_guard_id=wir_guard_id if vector_evidence_wir_state_verified else "",
        vector_evidence_boundary_object_id="wir_coverage_17_4:object:vector_evidence_boundary"
        if vector_evidence_wir_state_verified else "",
        vector_score_ref_boundary_object_id="wir_coverage_17_4:object:vector_score_ref_boundary"
        if vector_evidence_wir_state_verified else "",
        vector_score_frame_slice_boundary_object_id="wir_coverage_17_4:object:vector_score_frame_slice_boundary"
        if vector_evidence_wir_state_verified else "",
        vector_score_pressure_boundary_object_id="wir_coverage_17_4:object:vector_score_pressure_boundary"
        if vector_evidence_wir_state_verified else "",
        dump_version=dump.dump_version,
        state_object_count=state_result["object_count"],
        state_relation_count=state_result["relation_count"],
        state_event_count=state_result["event_count"],
        state_operator_count=state_result["operator_count"],
        state_guard_count=state_result["guard_count"],
        expected_object_count=expected_object_count,
        expected_relation_count=expected_relation_count,
        wir_state_structurally_valid=bool(state_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(state_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(state_result["guard_contracts_passed"]),
        dump_verifier_passed=dump_verifier_passed,
        raw_text_leak=raw_text_leak,
        vector_evidence_wir_state_verified=vector_evidence_wir_state_verified,
        diff_ready=vector_evidence_wir_state_verified,
    )


def build_wir_vector_evidence_boundary_view(
    *,
    corpus_view: WirCorpusIngressBoundaryView,
    definition: WirVectorEvidenceBoundaryDefinition,
    guard: WirVectorEvidenceBoundaryGuard,
    diff: WirVectorEvidenceBoundaryDiff,
    view_id: str = "wir_coverage_17_4:view",
) -> WirVectorEvidenceBoundaryView:
    """Build 17.4 view proving vector score is bounded evidence only."""

    wir_coverage_expansion_17_4_view_ready = bool(
        corpus_view.wir_coverage_expansion_17_3_view_ready
        and definition.definition_ready
        and guard.guard_passed
        and diff.diff_ready
        and definition.source_wir_coverage_expansion_17_3_ready
        and definition.source_corpus_ingress_wir_boundary_defined
        and definition.source_corpus_enters_verified_frame_slice
        and definition.vector_evidence_wir_boundary_defined
        and definition.vector_score_bounded_as_evidence
        and definition.vector_score_ref_only
        and definition.vector_score_enters_verified_frame_slice
        and definition.vector_score_projects_to_bounded_pressure
        and diff.vector_evidence_wir_state_verified
        and diff.dump_verifier_passed
        and not definition.vector_score_treated_as_truth
        and not definition.vector_score_value_materialized
        and not definition.vector_connected
        and not definition.retrieval_started
        and not definition.corpus_loaded
        and not definition.external_content_bypasses_frame_guard
        and not definition.vector_score_creates_runtime_decision
        and not definition.vector_score_creates_output_intent
        and not definition.vector_score_creates_real_output
        and not definition.memory_write_performed
        and not definition.semantic_memory_mutated
        and not definition.runtime_execution_started
        and not definition.self_modification_performed
    )
    return WirVectorEvidenceBoundaryView(
        view_id=view_id,
        source_definition_id=definition.definition_id,
        source_guard_id=guard.guard_id,
        source_diff_id=diff.diff_id,
        source_wir_coverage_expansion_17_3_ready=definition.source_wir_coverage_expansion_17_3_ready,
        corpus_ingress_wir_boundary_defined=definition.source_corpus_ingress_wir_boundary_defined,
        corpus_payload_ref_only=corpus_view.corpus_payload_ref_only,
        corpus_enters_verified_frame_slice=definition.source_corpus_enters_verified_frame_slice,
        vector_evidence_wir_boundary_defined=definition.vector_evidence_wir_boundary_defined,
        vector_score_bounded_as_evidence=definition.vector_score_bounded_as_evidence,
        vector_score_ref_only=definition.vector_score_ref_only,
        vector_score_enters_verified_frame_slice=definition.vector_score_enters_verified_frame_slice,
        vector_score_projects_to_bounded_pressure=definition.vector_score_projects_to_bounded_pressure,
        vector_evidence_wir_state_verified=diff.vector_evidence_wir_state_verified,
        vector_evidence_dump_verifier_passed=diff.dump_verifier_passed,
        vector_score_treated_as_truth=definition.vector_score_treated_as_truth,
        vector_score_value_materialized=definition.vector_score_value_materialized,
        vector_connected=definition.vector_connected,
        retrieval_started=definition.retrieval_started,
        corpus_loaded=definition.corpus_loaded,
        external_content_bypasses_frame_guard=definition.external_content_bypasses_frame_guard,
        vector_score_creates_runtime_decision=definition.vector_score_creates_runtime_decision,
        vector_score_creates_output_intent=definition.vector_score_creates_output_intent,
        vector_score_creates_real_output=definition.vector_score_creates_real_output,
        memory_write_performed=definition.memory_write_performed,
        semantic_memory_mutated=definition.semantic_memory_mutated,
        runtime_execution_started=definition.runtime_execution_started,
        self_modification_performed=definition.self_modification_performed,
        wir_coverage_expansion_17_4_view_ready=wir_coverage_expansion_17_4_view_ready,
    )


__all__ = [
    "WIR_COVERAGE_EXPANSION_17_0_SOURCE_VERSION",
    "WIR_COVERAGE_EXPANSION_17_0_VERSION",
    "WIR_COVERAGE_EXPANSION_17_1_SOURCE_VERSION",
    "WIR_COVERAGE_EXPANSION_17_1_VERSION",
    "WIR_COVERAGE_EXPANSION_17_2_SOURCE_VERSION",
    "WIR_COVERAGE_EXPANSION_17_2_VERSION",
    "WIR_COVERAGE_EXPANSION_17_3_SOURCE_VERSION",
    "WIR_COVERAGE_EXPANSION_17_3_VERSION",
    "WIR_COVERAGE_EXPANSION_17_4_SOURCE_VERSION",
    "WIR_COVERAGE_EXPANSION_17_4_VERSION",
    "WIR_COVERAGE_EXPANSION_ENTRY_EFFECT",
    "WIR_COVERAGE_EXPANSION_ENTRY_OPERATOR_KIND",
    "WIR_CORPUS_INGRESS_BOUNDARY_EFFECT",
    "WIR_CORPUS_INGRESS_BOUNDARY_OPERATOR_KIND",
    "WIR_FEEDBACK_TO_NEXT_FRAME_BOUNDARY_EFFECT",
    "WIR_FEEDBACK_TO_NEXT_FRAME_BOUNDARY_OPERATOR_KIND",
    "WIR_SEMANTIC_ATTRACTOR_EXPORT_BOUNDARY_EFFECT",
    "WIR_SEMANTIC_ATTRACTOR_EXPORT_BOUNDARY_OPERATOR_KIND",
    "WIR_VECTOR_EVIDENCE_BOUNDARY_EFFECT",
    "WIR_VECTOR_EVIDENCE_BOUNDARY_OPERATOR_KIND",
    "WirCoverageExpansionEntryDiff",
    "WirCoverageExpansionEntryGuard",
    "WirCoverageExpansionEntryView",
    "WirCoverageExpansionSourceBundle",
    "WirCorpusIngressBoundaryDefinition",
    "WirCorpusIngressBoundaryDiff",
    "WirCorpusIngressBoundaryGuard",
    "WirCorpusIngressBoundaryView",
    "WirFeedbackToNextFrameBoundaryDefinition",
    "WirFeedbackToNextFrameBoundaryDiff",
    "WirFeedbackToNextFrameBoundaryGuard",
    "WirFeedbackToNextFrameBoundaryView",
    "WirSemanticAttractorExportBoundaryDefinition",
    "WirSemanticAttractorExportBoundaryDiff",
    "WirSemanticAttractorExportBoundaryGuard",
    "WirSemanticAttractorExportBoundaryView",
    "WirVectorEvidenceBoundaryDefinition",
    "WirVectorEvidenceBoundaryDiff",
    "WirVectorEvidenceBoundaryGuard",
    "WirVectorEvidenceBoundaryView",
    "build_wir_corpus_ingress_boundary_definition",
    "build_wir_corpus_ingress_boundary_diff",
    "build_wir_corpus_ingress_boundary_guard",
    "build_wir_corpus_ingress_boundary_view",
    "build_wir_feedback_to_next_frame_boundary_definition",
    "build_wir_feedback_to_next_frame_boundary_diff",
    "build_wir_feedback_to_next_frame_boundary_guard",
    "build_wir_feedback_to_next_frame_boundary_view",
    "build_wir_semantic_attractor_export_boundary_definition",
    "build_wir_semantic_attractor_export_boundary_diff",
    "build_wir_semantic_attractor_export_boundary_guard",
    "build_wir_semantic_attractor_export_boundary_view",
    "build_wir_vector_evidence_boundary_definition",
    "build_wir_vector_evidence_boundary_diff",
    "build_wir_vector_evidence_boundary_guard",
    "build_wir_vector_evidence_boundary_view",
    "build_wir_coverage_expansion_entry_diff",
    "build_wir_coverage_expansion_entry_guard",
    "build_wir_coverage_expansion_entry_view",
    "build_wir_coverage_expansion_source_bundle",
]
