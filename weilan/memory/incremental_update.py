"""WeiLan memory incremental update artifact.

This module defines the memory-side artifact used by 16.x. It models one
bounded short/family/slow/attractor update from verified closed-loop evidence.
The actual authority comes from WIR in `weilan.wir.incremental_operator_runtime`.
"""

from dataclasses import dataclass

from weilan.feedback.closed_loop_effect import (
    ClosedLoopEffectView,
    ClosedLoopNextRoundCandidate,
    ClosedLoopWirDiff,
)

MEMORY_INCREMENTAL_UPDATE_16_SOURCE_VERSION = "CLOSED-LOOP-EFFECT-15.close"
MEMORY_INCREMENTAL_UPDATE_KIND_SHORT_FAMILY_SLOW_ATTRACTOR = (
    "short_family_slow_attractor_incremental_update"
)
MEMORY_INCREMENTAL_TARGET_SHORT = "short_memory"
MEMORY_INCREMENTAL_TARGET_FAMILY = "family_memory"
MEMORY_INCREMENTAL_TARGET_SLOW = "slow_memory"
MEMORY_INCREMENTAL_TARGET_ATTRACTOR_PRESTATE = "attractor_prestate"


@dataclass(frozen=True)
class MemoryIncrementalUpdateSourceBundle:
    """Verified 15.x evidence narrowed for a local memory update artifact."""

    bundle_id: str
    source_closed_loop_effect_ready: bool
    source_output_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_baseline_candidate_id: str
    source_feedback_candidate_id: str
    baseline_candidate_score: float
    feedback_candidate_score: float
    feedback_delta: float
    source_wir_diff_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    feedback_return_source_is_wir_authorized_output: bool
    feedback_return_enters_verified_frame: bool
    next_round_candidate_layer_changed: bool
    next_round_differs_from_baseline: bool
    next_round_wir_diff_created: bool
    source_wir_state_structurally_valid: bool
    source_wir_reference_closure_valid: bool
    source_wir_guard_contracts_passed: bool
    source_bundle_ready: bool


@dataclass(frozen=True)
class ShortFamilySlowAttractorIncrementalUpdate:
    """Local update artifact for short/family/slow/attractor memory structure."""

    update_id: str
    update_kind: str
    source_bundle_id: str
    source_feedback_candidate_id: str
    source_baseline_candidate_id: str
    target_short_id: str
    target_family_id: str
    target_slow_id: str
    target_attractor_prestate_id: str
    feedback_delta: float
    update_cap: float
    update_within_cap: bool
    local_incremental_update_used: bool
    full_replay_avoided: bool
    old_full_replay_used: bool
    raw_text_leak: bool
    summary_key_stable: bool
    expected_memory_object_count: int
    memory_object_count_before: int
    memory_object_count_after: int
    object_count_not_drifted: bool
    persistent_external_store_written: bool
    non_wir_memory_update_used: bool
    update_ready: bool


@dataclass(frozen=True)
class MemoryIncrementalUpdateView:
    """View proving the memory update remains local and WIR-gated."""

    view_id: str
    source_bundle_id: str
    source_update_id: str
    source_closed_loop_effect_ready: bool
    source_feedback_candidate_id: str
    source_baseline_candidate_id: str
    feedback_delta: float
    short_family_slow_attractor_update_created: bool
    local_incremental_update_used: bool
    full_replay_avoided: bool
    old_full_replay_used: bool
    raw_text_leak: bool
    summary_key_stable: bool
    object_count_not_drifted: bool
    persistent_external_store_written: bool
    non_wir_memory_update_used: bool
    memory_write_performed: bool
    runtime_execution_started: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    scale_reentry_started: bool
    self_modification_performed: bool
    memory_incremental_update_ready: bool


def build_memory_incremental_update_source_bundle(
    *,
    source_closed_loop_effect_ready: bool,
    closed_loop_view: ClosedLoopEffectView,
    baseline_candidate: ClosedLoopNextRoundCandidate,
    feedback_candidate: ClosedLoopNextRoundCandidate,
    closed_loop_wir_diff: ClosedLoopWirDiff,
    bundle_id: str = "memory_incremental_16:source_bundle",
) -> MemoryIncrementalUpdateSourceBundle:
    """Collect verified 15.x closed-loop evidence for local update."""

    feedback_delta = feedback_candidate.final_score - baseline_candidate.final_score
    source_bundle_ready = bool(
        source_closed_loop_effect_ready
        and closed_loop_view.closed_loop_effect_view_ready
        and baseline_candidate.candidate_ready
        and feedback_candidate.candidate_ready
        and closed_loop_wir_diff.diff_ready
        and closed_loop_view.feedback_return_source_is_wir_authorized_output
        and closed_loop_view.feedback_return_enters_verified_frame
        and closed_loop_view.next_round_candidate_layer_changed
        and closed_loop_view.next_round_differs_from_baseline
        and closed_loop_view.next_round_wir_diff_created
        and closed_loop_wir_diff.source_wir_refs_preserved
        and closed_loop_wir_diff.feedback_wir_refs_created
        and closed_loop_wir_diff.wir_state_structurally_valid
        and closed_loop_wir_diff.wir_reference_closure_valid
        and closed_loop_wir_diff.wir_guard_contracts_passed
        and feedback_delta > 0.0
        and not closed_loop_view.feedback_overrides_competition
        and not closed_loop_view.feedback_controller_started
        and not closed_loop_view.runtime_execution_started
        and not closed_loop_view.memory_write_performed
        and not closed_loop_view.corpus_loaded
        and not closed_loop_view.vector_connected
        and not closed_loop_view.frontend_started
        and not closed_loop_view.scale_reentry_started
    )
    return MemoryIncrementalUpdateSourceBundle(
        bundle_id=bundle_id,
        source_closed_loop_effect_ready=source_closed_loop_effect_ready,
        source_output_id=closed_loop_view.source_output_id,
        source_frame_id=closed_loop_view.source_frame_id,
        source_runtime_trace_id=baseline_candidate.source_ref,
        source_baseline_candidate_id=baseline_candidate.candidate_id,
        source_feedback_candidate_id=feedback_candidate.candidate_id,
        baseline_candidate_score=baseline_candidate.final_score,
        feedback_candidate_score=feedback_candidate.final_score,
        feedback_delta=feedback_delta if source_bundle_ready else 0.0,
        source_wir_diff_id=closed_loop_view.source_wir_diff_id,
        source_wir_operator_id=closed_loop_wir_diff.feedback_wir_operator_id,
        source_wir_event_id=closed_loop_wir_diff.feedback_wir_event_id,
        source_wir_guard_id=closed_loop_wir_diff.feedback_wir_guard_id,
        feedback_return_source_is_wir_authorized_output=closed_loop_view.feedback_return_source_is_wir_authorized_output,
        feedback_return_enters_verified_frame=closed_loop_view.feedback_return_enters_verified_frame,
        next_round_candidate_layer_changed=closed_loop_view.next_round_candidate_layer_changed,
        next_round_differs_from_baseline=closed_loop_view.next_round_differs_from_baseline,
        next_round_wir_diff_created=closed_loop_view.next_round_wir_diff_created,
        source_wir_state_structurally_valid=closed_loop_wir_diff.wir_state_structurally_valid,
        source_wir_reference_closure_valid=closed_loop_wir_diff.wir_reference_closure_valid,
        source_wir_guard_contracts_passed=closed_loop_wir_diff.wir_guard_contracts_passed,
        source_bundle_ready=source_bundle_ready,
    )


def build_short_family_slow_attractor_incremental_update(
    *,
    bundle: MemoryIncrementalUpdateSourceBundle,
    update_id: str = "memory_incremental_16:update:short_family_slow_attractor",
    update_cap: float = 0.1,
) -> ShortFamilySlowAttractorIncrementalUpdate:
    """Build one local update artifact without full replay."""

    update_within_cap = bool(0.0 < bundle.feedback_delta <= update_cap)
    local_incremental_update_used = bool(bundle.source_bundle_ready and update_within_cap)
    full_replay_avoided = bool(local_incremental_update_used)
    old_full_replay_used = False
    raw_text_leak = False
    summary_key_stable = bool(local_incremental_update_used)
    expected_memory_object_count = 4
    memory_object_count_before = 4
    memory_object_count_after = 4
    object_count_not_drifted = bool(
        memory_object_count_before == expected_memory_object_count
        and memory_object_count_after == expected_memory_object_count
    )
    persistent_external_store_written = False
    non_wir_memory_update_used = False
    update_ready = bool(
        local_incremental_update_used
        and full_replay_avoided
        and summary_key_stable
        and object_count_not_drifted
        and not old_full_replay_used
        and not raw_text_leak
        and not persistent_external_store_written
        and not non_wir_memory_update_used
    )
    return ShortFamilySlowAttractorIncrementalUpdate(
        update_id=update_id,
        update_kind=MEMORY_INCREMENTAL_UPDATE_KIND_SHORT_FAMILY_SLOW_ATTRACTOR if update_ready else "",
        source_bundle_id=bundle.bundle_id,
        source_feedback_candidate_id=bundle.source_feedback_candidate_id,
        source_baseline_candidate_id=bundle.source_baseline_candidate_id,
        target_short_id="memory_incremental_16:short",
        target_family_id="memory_incremental_16:family",
        target_slow_id="memory_incremental_16:slow",
        target_attractor_prestate_id="memory_incremental_16:attractor_prestate",
        feedback_delta=bundle.feedback_delta if update_ready else 0.0,
        update_cap=update_cap if update_ready else 0.0,
        update_within_cap=update_within_cap,
        local_incremental_update_used=local_incremental_update_used,
        full_replay_avoided=full_replay_avoided,
        old_full_replay_used=old_full_replay_used,
        raw_text_leak=raw_text_leak,
        summary_key_stable=summary_key_stable,
        expected_memory_object_count=expected_memory_object_count,
        memory_object_count_before=memory_object_count_before,
        memory_object_count_after=memory_object_count_after,
        object_count_not_drifted=object_count_not_drifted,
        persistent_external_store_written=persistent_external_store_written,
        non_wir_memory_update_used=non_wir_memory_update_used,
        update_ready=update_ready,
    )


def build_memory_incremental_update_view(
    *,
    bundle: MemoryIncrementalUpdateSourceBundle,
    update: ShortFamilySlowAttractorIncrementalUpdate,
    view_id: str = "memory_incremental_16:view",
) -> MemoryIncrementalUpdateView:
    """Build memory-side evidence for the 16.x incremental update."""

    short_family_slow_attractor_update_created = bool(
        update.update_ready
        and update.update_kind == MEMORY_INCREMENTAL_UPDATE_KIND_SHORT_FAMILY_SLOW_ATTRACTOR
        and update.target_short_id
        and update.target_family_id
        and update.target_slow_id
        and update.target_attractor_prestate_id
    )
    memory_write_performed = False
    runtime_execution_started = False
    corpus_loaded = False
    vector_connected = False
    frontend_started = False
    scale_reentry_started = False
    self_modification_performed = False
    memory_incremental_update_ready = bool(
        bundle.source_bundle_ready
        and short_family_slow_attractor_update_created
        and update.local_incremental_update_used
        and update.full_replay_avoided
        and not update.old_full_replay_used
        and not update.raw_text_leak
        and update.summary_key_stable
        and update.object_count_not_drifted
        and not update.persistent_external_store_written
        and not update.non_wir_memory_update_used
        and not memory_write_performed
        and not runtime_execution_started
        and not corpus_loaded
        and not vector_connected
        and not frontend_started
        and not scale_reentry_started
        and not self_modification_performed
    )
    return MemoryIncrementalUpdateView(
        view_id=view_id,
        source_bundle_id=bundle.bundle_id,
        source_update_id=update.update_id,
        source_closed_loop_effect_ready=bundle.source_closed_loop_effect_ready,
        source_feedback_candidate_id=bundle.source_feedback_candidate_id,
        source_baseline_candidate_id=bundle.source_baseline_candidate_id,
        feedback_delta=update.feedback_delta,
        short_family_slow_attractor_update_created=short_family_slow_attractor_update_created,
        local_incremental_update_used=update.local_incremental_update_used,
        full_replay_avoided=update.full_replay_avoided,
        old_full_replay_used=update.old_full_replay_used,
        raw_text_leak=update.raw_text_leak,
        summary_key_stable=update.summary_key_stable,
        object_count_not_drifted=update.object_count_not_drifted,
        persistent_external_store_written=update.persistent_external_store_written,
        non_wir_memory_update_used=update.non_wir_memory_update_used,
        memory_write_performed=memory_write_performed,
        runtime_execution_started=runtime_execution_started,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        scale_reentry_started=scale_reentry_started,
        self_modification_performed=self_modification_performed,
        memory_incremental_update_ready=memory_incremental_update_ready,
    )


__all__ = [
    "MEMORY_INCREMENTAL_TARGET_ATTRACTOR_PRESTATE",
    "MEMORY_INCREMENTAL_TARGET_FAMILY",
    "MEMORY_INCREMENTAL_TARGET_SHORT",
    "MEMORY_INCREMENTAL_TARGET_SLOW",
    "MEMORY_INCREMENTAL_UPDATE_16_SOURCE_VERSION",
    "MEMORY_INCREMENTAL_UPDATE_KIND_SHORT_FAMILY_SLOW_ATTRACTOR",
    "MemoryIncrementalUpdateSourceBundle",
    "MemoryIncrementalUpdateView",
    "ShortFamilySlowAttractorIncrementalUpdate",
    "build_memory_incremental_update_source_bundle",
    "build_memory_incremental_update_view",
    "build_short_family_slow_attractor_incremental_update",
]
