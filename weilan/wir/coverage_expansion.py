"""WeiLan WIR coverage expansion entry.

WIR-COVERAGE-EXPANSION-17.0 packages verified 15.x closed-loop evidence and
verified 16.x WIR incremental operator evidence as the source entry for 17.x.
WIR-COVERAGE-EXPANSION-17.1 defines the feedback-to-next-frame WIR boundary
from that source entry. It does not start a feedback controller, execute
runtime, load corpus/vector, create output, or self-modify.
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


__all__ = [
    "WIR_COVERAGE_EXPANSION_17_0_SOURCE_VERSION",
    "WIR_COVERAGE_EXPANSION_17_0_VERSION",
    "WIR_COVERAGE_EXPANSION_17_1_SOURCE_VERSION",
    "WIR_COVERAGE_EXPANSION_17_1_VERSION",
    "WIR_COVERAGE_EXPANSION_ENTRY_EFFECT",
    "WIR_COVERAGE_EXPANSION_ENTRY_OPERATOR_KIND",
    "WIR_FEEDBACK_TO_NEXT_FRAME_BOUNDARY_EFFECT",
    "WIR_FEEDBACK_TO_NEXT_FRAME_BOUNDARY_OPERATOR_KIND",
    "WirCoverageExpansionEntryDiff",
    "WirCoverageExpansionEntryGuard",
    "WirCoverageExpansionEntryView",
    "WirCoverageExpansionSourceBundle",
    "WirFeedbackToNextFrameBoundaryDefinition",
    "WirFeedbackToNextFrameBoundaryDiff",
    "WirFeedbackToNextFrameBoundaryGuard",
    "WirFeedbackToNextFrameBoundaryView",
    "build_wir_feedback_to_next_frame_boundary_definition",
    "build_wir_feedback_to_next_frame_boundary_diff",
    "build_wir_feedback_to_next_frame_boundary_guard",
    "build_wir_feedback_to_next_frame_boundary_view",
    "build_wir_coverage_expansion_entry_diff",
    "build_wir_coverage_expansion_entry_guard",
    "build_wir_coverage_expansion_entry_view",
    "build_wir_coverage_expansion_source_bundle",
]
