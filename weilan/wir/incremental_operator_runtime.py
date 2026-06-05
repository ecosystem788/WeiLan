"""WeiLan WIR incremental operator runtime base.

WIR-INCREMENTAL-OPERATOR-RUNTIME-16.close lets WIR drive one bounded local
incremental update over the short/family/slow/attractor path. It does not make
WIR the full runtime owner, execute runtime, connect corpus/vector/frontend, or
perform self-modification.
"""

from dataclasses import asdict, is_dataclass, dataclass
from typing import Any

from weilan.memory.incremental_update import (
    MemoryIncrementalUpdateSourceBundle,
    MemoryIncrementalUpdateView,
    ShortFamilySlowAttractorIncrementalUpdate,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

WIR_INCREMENTAL_OPERATOR_RUNTIME_16_CLOSE_VERSION = (
    "WIR-INCREMENTAL-OPERATOR-RUNTIME-16.close"
)
WIR_INCREMENTAL_OPERATOR_RUNTIME_16_CLOSE_SOURCE_VERSION = (
    "CLOSED-LOOP-EFFECT-15.close"
)
WIR_INCREMENTAL_OPERATOR_KIND_SHORT_FAMILY_SLOW_ATTRACTOR = (
    "wir_short_family_slow_attractor_incremental_operator"
)
WIR_INCREMENTAL_OPERATOR_EFFECT_LOCAL_UPDATE_ONLY = "local_incremental_update_only"


@dataclass(frozen=True)
class WirIncrementalOperatorRuntimeSourceBundle:
    """Verified memory update evidence narrowed for WIR operator runtime."""

    bundle_id: str
    source_closed_loop_effect_ready: bool
    source_memory_update_bundle_id: str
    source_memory_update_id: str
    source_feedback_candidate_id: str
    source_baseline_candidate_id: str
    source_closed_loop_wir_diff_id: str
    source_closed_loop_wir_operator_id: str
    source_closed_loop_wir_event_id: str
    source_closed_loop_wir_guard_id: str
    memory_incremental_update_ready: bool
    short_family_slow_attractor_update_created: bool
    local_incremental_update_used: bool
    full_replay_avoided: bool
    object_count_not_drifted: bool
    raw_text_leak: bool
    non_wir_memory_update_used: bool
    wir_operator_reads_verified_state: bool
    source_bundle_ready: bool


@dataclass(frozen=True)
class WirIncrementalOperatorRuntimeGuard:
    """Guard the 16.x WIR operator to one local incremental update path."""

    guard_id: str
    source_bundle_id: str
    source_memory_update_id: str
    wir_operator_reads_verified_state: bool
    local_incremental_update_allowed: bool
    full_runtime_execution_allowed: bool = False
    feedback_controller_allowed: bool = False
    memory_non_wir_update_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    scale_reentry_allowed: bool = False
    self_modification_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class WirIncrementalOperatorRuntimeDiff:
    """Verified WIR state/dump diff for the 16.x local update."""

    diff_id: str
    source_bundle_id: str
    source_guard_id: str
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    updated_attractor_object_id: str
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
    object_count_not_drifted: bool
    raw_text_leak: bool
    wir_state_diff_created: bool
    diff_ready: bool


@dataclass(frozen=True)
class WirIncrementalOperatorRuntimeView:
    """View proving WIR owns one bounded local update, not full runtime."""

    view_id: str
    source_bundle_id: str
    source_guard_id: str
    source_diff_id: str
    source_closed_loop_effect_ready: bool
    source_memory_update_id: str
    source_feedback_candidate_id: str
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    wir_operator_reads_verified_state: bool
    wir_state_diff_created: bool
    local_incremental_update_used: bool
    full_replay_avoided: bool
    dump_verifier_passed: bool
    object_count_not_drifted: bool
    raw_text_leak: bool
    runtime_execution_unbounded: bool
    feedback_controller_started: bool
    memory_non_wir_update_used: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    scale_reentry_started: bool
    self_modification_performed: bool
    wir_incremental_operator_runtime_view_ready: bool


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


def build_wir_incremental_operator_runtime_source_bundle(
    *,
    memory_bundle: MemoryIncrementalUpdateSourceBundle,
    memory_update: ShortFamilySlowAttractorIncrementalUpdate,
    memory_view: MemoryIncrementalUpdateView,
    bundle_id: str = "wir_incremental_16:source_bundle",
) -> WirIncrementalOperatorRuntimeSourceBundle:
    """Collect verified memory-update evidence for WIR operator runtime."""

    wir_operator_reads_verified_state = bool(
        memory_bundle.source_bundle_ready
        and memory_view.memory_incremental_update_ready
        and memory_update.update_ready
        and memory_bundle.source_closed_loop_effect_ready
        and memory_bundle.next_round_wir_diff_created
        and memory_bundle.source_wir_state_structurally_valid
        and memory_bundle.source_wir_reference_closure_valid
        and memory_bundle.source_wir_guard_contracts_passed
        and memory_bundle.source_wir_operator_id
        and memory_bundle.source_wir_event_id
        and memory_bundle.source_wir_guard_id
    )
    source_bundle_ready = bool(
        wir_operator_reads_verified_state
        and memory_view.short_family_slow_attractor_update_created
        and memory_view.local_incremental_update_used
        and memory_view.full_replay_avoided
        and memory_view.object_count_not_drifted
        and not memory_view.old_full_replay_used
        and not memory_view.raw_text_leak
        and not memory_view.non_wir_memory_update_used
        and not memory_view.runtime_execution_started
        and not memory_view.corpus_loaded
        and not memory_view.vector_connected
        and not memory_view.frontend_started
        and not memory_view.scale_reentry_started
        and not memory_view.self_modification_performed
    )
    return WirIncrementalOperatorRuntimeSourceBundle(
        bundle_id=bundle_id,
        source_closed_loop_effect_ready=memory_bundle.source_closed_loop_effect_ready,
        source_memory_update_bundle_id=memory_bundle.bundle_id,
        source_memory_update_id=memory_update.update_id,
        source_feedback_candidate_id=memory_bundle.source_feedback_candidate_id,
        source_baseline_candidate_id=memory_bundle.source_baseline_candidate_id,
        source_closed_loop_wir_diff_id=memory_bundle.source_wir_diff_id,
        source_closed_loop_wir_operator_id=memory_bundle.source_wir_operator_id,
        source_closed_loop_wir_event_id=memory_bundle.source_wir_event_id,
        source_closed_loop_wir_guard_id=memory_bundle.source_wir_guard_id,
        memory_incremental_update_ready=memory_view.memory_incremental_update_ready,
        short_family_slow_attractor_update_created=memory_view.short_family_slow_attractor_update_created,
        local_incremental_update_used=memory_view.local_incremental_update_used,
        full_replay_avoided=memory_view.full_replay_avoided,
        object_count_not_drifted=memory_view.object_count_not_drifted,
        raw_text_leak=memory_view.raw_text_leak,
        non_wir_memory_update_used=memory_view.non_wir_memory_update_used,
        wir_operator_reads_verified_state=wir_operator_reads_verified_state,
        source_bundle_ready=source_bundle_ready,
    )


def build_wir_incremental_operator_runtime_guard(
    *,
    bundle: WirIncrementalOperatorRuntimeSourceBundle,
    guard_id: str = "wir_incremental_16:guard:local_update_only",
) -> WirIncrementalOperatorRuntimeGuard:
    """Guard WIR runtime to one local incremental operator path."""

    local_incremental_update_allowed = bool(
        bundle.source_bundle_ready
        and bundle.wir_operator_reads_verified_state
        and bundle.local_incremental_update_used
        and bundle.full_replay_avoided
        and bundle.object_count_not_drifted
        and not bundle.raw_text_leak
        and not bundle.non_wir_memory_update_used
    )
    return WirIncrementalOperatorRuntimeGuard(
        guard_id=guard_id,
        source_bundle_id=bundle.bundle_id,
        source_memory_update_id=bundle.source_memory_update_id,
        wir_operator_reads_verified_state=bundle.wir_operator_reads_verified_state,
        local_incremental_update_allowed=local_incremental_update_allowed,
        full_runtime_execution_allowed=False,
        feedback_controller_allowed=False,
        memory_non_wir_update_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        scale_reentry_allowed=False,
        self_modification_allowed=False,
        guard_passed=local_incremental_update_allowed,
    )


def _build_wir_incremental_operator_state(
    *,
    bundle: WirIncrementalOperatorRuntimeSourceBundle,
    guard: WirIncrementalOperatorRuntimeGuard,
    update: ShortFamilySlowAttractorIncrementalUpdate,
    operator_id: str,
    event_id: str,
    wir_guard_id: str,
    updated_attractor_object_id: str,
) -> WirState:
    closed_loop_object_id = "wir_incremental_16:object:closed_loop_effect"
    feedback_candidate_object_id = "wir_incremental_16:object:feedback_candidate"
    short_object_id = "wir_incremental_16:object:short_memory"
    family_object_id = "wir_incremental_16:object:family_memory"
    slow_object_id = "wir_incremental_16:object:slow_memory"
    update_object_id = "wir_incremental_16:object:local_incremental_update"
    state = WirState(
        objects={
            closed_loop_object_id: WirObject(
                object_id=closed_loop_object_id,
                object_type="VerifiedClosedLoopEffect",
                identity=(bundle.source_closed_loop_wir_diff_id,),
                source=bundle.bundle_id,
                signature=(bundle.source_closed_loop_wir_operator_id, bundle.source_closed_loop_wir_event_id),
            ),
            feedback_candidate_object_id: WirObject(
                object_id=feedback_candidate_object_id,
                object_type="FeedbackInfluencedNextRoundCandidate",
                identity=(bundle.source_feedback_candidate_id,),
                source=bundle.source_closed_loop_wir_diff_id,
                signature=(bundle.source_feedback_candidate_id,),
            ),
            short_object_id: WirObject(
                object_id=short_object_id,
                object_type="ShortMemory",
                identity=(update.target_short_id,),
                source=update.update_id,
                signature=(update.target_short_id,),
            ),
            family_object_id: WirObject(
                object_id=family_object_id,
                object_type="FamilyMemory",
                identity=(update.target_family_id,),
                source=update.update_id,
                signature=(update.target_family_id,),
            ),
            slow_object_id: WirObject(
                object_id=slow_object_id,
                object_type="SlowMemory",
                identity=(update.target_slow_id,),
                source=update.update_id,
                signature=(update.target_slow_id,),
            ),
            updated_attractor_object_id: WirObject(
                object_id=updated_attractor_object_id,
                object_type="AttractorPrestate",
                identity=(update.target_attractor_prestate_id,),
                source=update.update_id,
                signature=(update.target_attractor_prestate_id, update.feedback_delta),
            ),
            update_object_id: WirObject(
                object_id=update_object_id,
                object_type="ShortFamilySlowAttractorIncrementalUpdate",
                identity=(update.update_id,),
                source=bundle.bundle_id,
                signature=(update.source_feedback_candidate_id, update.feedback_delta),
            ),
        },
        relations={
            "wir_incremental_16:relation:closed_loop_to_update": WirRelation(
                relation_id="wir_incremental_16:relation:closed_loop_to_update",
                relation_type="closed_loop_effect_sources_incremental_update",
                source_object_id=closed_loop_object_id,
                target_object_id=update_object_id,
                strength=1.0,
                evidence=(bundle.source_closed_loop_wir_diff_id, update.update_id),
            ),
            "wir_incremental_16:relation:feedback_candidate_to_update": WirRelation(
                relation_id="wir_incremental_16:relation:feedback_candidate_to_update",
                relation_type="feedback_candidate_drives_local_update",
                source_object_id=feedback_candidate_object_id,
                target_object_id=update_object_id,
                strength=update.feedback_delta,
                evidence=(bundle.source_feedback_candidate_id, update.update_id),
            ),
            "wir_incremental_16:relation:short_to_family": WirRelation(
                relation_id="wir_incremental_16:relation:short_to_family",
                relation_type="short_updates_family",
                source_object_id=short_object_id,
                target_object_id=family_object_id,
                strength=1.0,
                evidence=(update.target_short_id, update.target_family_id),
            ),
            "wir_incremental_16:relation:family_to_slow": WirRelation(
                relation_id="wir_incremental_16:relation:family_to_slow",
                relation_type="family_updates_slow",
                source_object_id=family_object_id,
                target_object_id=slow_object_id,
                strength=1.0,
                evidence=(update.target_family_id, update.target_slow_id),
            ),
            "wir_incremental_16:relation:slow_to_attractor": WirRelation(
                relation_id="wir_incremental_16:relation:slow_to_attractor",
                relation_type="slow_updates_attractor_prestate",
                source_object_id=slow_object_id,
                target_object_id=updated_attractor_object_id,
                strength=1.0,
                evidence=(update.target_slow_id, update.target_attractor_prestate_id),
            ),
            "wir_incremental_16:relation:update_to_attractor": WirRelation(
                relation_id="wir_incremental_16:relation:update_to_attractor",
                relation_type="incremental_update_applies_to_attractor_prestate",
                source_object_id=update_object_id,
                target_object_id=updated_attractor_object_id,
                strength=update.feedback_delta,
                evidence=(update.update_id, update.target_attractor_prestate_id),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="wir_incremental_update_applied",
                source_operator=operator_id,
                input_refs=(
                    closed_loop_object_id,
                    feedback_candidate_object_id,
                    short_object_id,
                    family_object_id,
                    slow_object_id,
                ),
                output_refs=(update_object_id, updated_attractor_object_id),
                step_index=16,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type=WIR_INCREMENTAL_OPERATOR_KIND_SHORT_FAMILY_SLOW_ATTRACTOR,
                input_object_types=(
                    "VerifiedClosedLoopEffect",
                    "FeedbackInfluencedNextRoundCandidate",
                    "ShortMemory",
                    "FamilyMemory",
                    "SlowMemory",
                ),
                output_object_types=(
                    "ShortFamilySlowAttractorIncrementalUpdate",
                    "AttractorPrestate",
                ),
                guard_refs=(wir_guard_id,),
                effect_type=WIR_INCREMENTAL_OPERATOR_EFFECT_LOCAL_UPDATE_ONLY,
            ),
        },
        guards={
            wir_guard_id: WirGuard(
                guard_id=wir_guard_id,
                guard_type="wir_incremental_local_update_only",
                expected="verified closed-loop candidate drives bounded local update only",
                passed=guard.guard_passed,
            ),
        },
    )
    return state


def build_wir_incremental_operator_runtime_diff(
    *,
    bundle: WirIncrementalOperatorRuntimeSourceBundle,
    guard: WirIncrementalOperatorRuntimeGuard,
    update: ShortFamilySlowAttractorIncrementalUpdate,
    diff_id: str = "wir_incremental_16:diff",
    operator_id: str = "wir_incremental_16:operator:short_family_slow_attractor_update",
    event_id: str = "wir_incremental_16:event:incremental_update_applied",
    wir_guard_id: str = "wir_incremental_16:guard:bounded_local_update",
    updated_attractor_object_id: str = "wir_incremental_16:object:updated_attractor_prestate",
    dump_version: str = WIR_INCREMENTAL_OPERATOR_RUNTIME_16_CLOSE_VERSION,
) -> WirIncrementalOperatorRuntimeDiff:
    """Build and verify the 16.x WIR state/dump diff."""

    state = _build_wir_incremental_operator_state(
        bundle=bundle,
        guard=guard,
        update=update,
        operator_id=operator_id,
        event_id=event_id,
        wir_guard_id=wir_guard_id,
        updated_attractor_object_id=updated_attractor_object_id,
    )
    verifier = WirVerifier()
    state_result = verifier.verify_minimal_state(state)
    dump = wir_state_to_dump(state, dump_version=dump_version)
    dump_result = verifier.verify_minimal_dump(dump)
    expected_object_count = 7
    expected_relation_count = 6
    raw_text_leak = _raw_text_leak_detected(state) or update.raw_text_leak
    object_count_not_drifted = bool(
        update.object_count_not_drifted
        and state_result["object_count"] == expected_object_count
        and state_result["relation_count"] == expected_relation_count
        and dump_result["dump_object_count"] == expected_object_count
        and dump_result["dump_relation_count"] == expected_relation_count
    )
    dump_verifier_passed = bool(
        dump_result["wir_dump_structurally_valid"]
        and dump_result["dump_reference_closure_valid"]
        and dump_result["dump_guard_contracts_passed"]
    )
    wir_state_diff_created = bool(
        bundle.source_bundle_ready
        and guard.guard_passed
        and update.update_ready
        and state_result["wir_state_structurally_valid"]
        and state_result["reference_closure_valid"]
        and state_result["guard_contracts_passed"]
        and dump_verifier_passed
        and object_count_not_drifted
        and not raw_text_leak
    )
    return WirIncrementalOperatorRuntimeDiff(
        diff_id=diff_id,
        source_bundle_id=bundle.bundle_id,
        source_guard_id=guard.guard_id,
        wir_operator_id=operator_id if wir_state_diff_created else "",
        wir_event_id=event_id if wir_state_diff_created else "",
        wir_guard_id=wir_guard_id if wir_state_diff_created else "",
        updated_attractor_object_id=updated_attractor_object_id if wir_state_diff_created else "",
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
        object_count_not_drifted=object_count_not_drifted,
        raw_text_leak=raw_text_leak,
        wir_state_diff_created=wir_state_diff_created,
        diff_ready=wir_state_diff_created,
    )


def build_wir_incremental_operator_runtime_view(
    *,
    bundle: WirIncrementalOperatorRuntimeSourceBundle,
    guard: WirIncrementalOperatorRuntimeGuard,
    diff: WirIncrementalOperatorRuntimeDiff,
    view_id: str = "wir_incremental_16:view",
) -> WirIncrementalOperatorRuntimeView:
    """Build 16.x view proving WIR owns one bounded local update."""

    runtime_execution_unbounded = False
    feedback_controller_started = False
    corpus_loaded = False
    vector_connected = False
    frontend_started = False
    scale_reentry_started = False
    self_modification_performed = False
    wir_incremental_operator_runtime_view_ready = bool(
        bundle.source_bundle_ready
        and guard.guard_passed
        and diff.diff_ready
        and bundle.source_closed_loop_effect_ready
        and bundle.wir_operator_reads_verified_state
        and diff.wir_state_diff_created
        and bundle.local_incremental_update_used
        and bundle.full_replay_avoided
        and diff.dump_verifier_passed
        and diff.object_count_not_drifted
        and not diff.raw_text_leak
        and not runtime_execution_unbounded
        and not feedback_controller_started
        and not bundle.non_wir_memory_update_used
        and not corpus_loaded
        and not vector_connected
        and not frontend_started
        and not scale_reentry_started
        and not self_modification_performed
    )
    return WirIncrementalOperatorRuntimeView(
        view_id=view_id,
        source_bundle_id=bundle.bundle_id,
        source_guard_id=guard.guard_id,
        source_diff_id=diff.diff_id,
        source_closed_loop_effect_ready=bundle.source_closed_loop_effect_ready,
        source_memory_update_id=bundle.source_memory_update_id,
        source_feedback_candidate_id=bundle.source_feedback_candidate_id,
        wir_operator_id=diff.wir_operator_id,
        wir_event_id=diff.wir_event_id,
        wir_guard_id=diff.wir_guard_id,
        wir_operator_reads_verified_state=bundle.wir_operator_reads_verified_state,
        wir_state_diff_created=diff.wir_state_diff_created,
        local_incremental_update_used=bundle.local_incremental_update_used,
        full_replay_avoided=bundle.full_replay_avoided,
        dump_verifier_passed=diff.dump_verifier_passed,
        object_count_not_drifted=diff.object_count_not_drifted,
        raw_text_leak=diff.raw_text_leak,
        runtime_execution_unbounded=runtime_execution_unbounded,
        feedback_controller_started=feedback_controller_started,
        memory_non_wir_update_used=bundle.non_wir_memory_update_used,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        scale_reentry_started=scale_reentry_started,
        self_modification_performed=self_modification_performed,
        wir_incremental_operator_runtime_view_ready=wir_incremental_operator_runtime_view_ready,
    )


__all__ = [
    "WIR_INCREMENTAL_OPERATOR_EFFECT_LOCAL_UPDATE_ONLY",
    "WIR_INCREMENTAL_OPERATOR_KIND_SHORT_FAMILY_SLOW_ATTRACTOR",
    "WIR_INCREMENTAL_OPERATOR_RUNTIME_16_CLOSE_SOURCE_VERSION",
    "WIR_INCREMENTAL_OPERATOR_RUNTIME_16_CLOSE_VERSION",
    "WirIncrementalOperatorRuntimeDiff",
    "WirIncrementalOperatorRuntimeGuard",
    "WirIncrementalOperatorRuntimeSourceBundle",
    "WirIncrementalOperatorRuntimeView",
    "build_wir_incremental_operator_runtime_diff",
    "build_wir_incremental_operator_runtime_guard",
    "build_wir_incremental_operator_runtime_source_bundle",
    "build_wir_incremental_operator_runtime_view",
]
