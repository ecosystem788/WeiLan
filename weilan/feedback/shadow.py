"""WeiLan feedback shadow layer.

FEEDBACK-SHADOW-12.close reads the verified output readout shadow and creates a
guarded next-round readiness perturbation candidate. It does not start feedback
control, change the current runtime candidate, override competition, write
memory, create output intent, create real output, or start runtime execution.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.output.readout_shadow import OutputReadoutShadowView

FEEDBACK_SHADOW_12_CLOSE_VERSION = "FEEDBACK-SHADOW-12.close"
FEEDBACK_SHADOW_12_CLOSE_SOURCE_VERSION = "OUTPUT-READOUT-SHADOW-11.close"
FEEDBACK_SHADOW_SIGNAL_KIND_INTERNAL_READINESS = "internal_shadow_readiness_feedback"
FEEDBACK_PERTURBATION_KIND_NEXT_ROUND_READINESS = "next_round_readiness_perturbation"
FEEDBACK_TARGET_NEXT_FRAME_CANDIDATE_LAYER = "next_frame_candidate_layer"


@dataclass(frozen=True)
class FeedbackShadowSignal:
    """Feedback signal sourced from verified output shadow evidence."""

    signal_id: str
    source_shadow_view_id: str
    source_shadow_trace_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    signal_kind: str
    source_output_readout_shadow_11_close_ready: bool
    source_output_readout_shadow_ready: bool
    feedback_source_is_shadow_readout: bool
    feedback_source_is_frame: bool
    feedback_as_frame_slice: bool
    feedback_payload_ref: str
    feedback_payload_ref_only: bool
    shadow_trace_evidence_recorded: bool
    feedback_signal_ready: bool


@dataclass(frozen=True)
class FeedbackShadowGuard:
    """Guard feedback shadow before any next-round perturbation is exposed."""

    guard_id: str
    source_signal_id: str
    source_output_readout_shadow_11_close_ready: bool
    source_output_readout_shadow_ready: bool
    feedback_source_is_shadow_readout: bool
    feedback_source_is_frame: bool
    feedback_as_frame_slice: bool
    feedback_payload_ref_only: bool
    shadow_trace_evidence_recorded: bool
    next_round_perturbation_allowed: bool
    current_runtime_candidate_change_allowed: bool = False
    competition_override_allowed: bool = False
    feedback_controller_allowed: bool = False
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    output_intent_allowed: bool = False
    real_output_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class FeedbackReadinessPerturbationCandidate:
    """Next-round readiness perturbation candidate created by feedback shadow."""

    candidate_id: str
    source_signal_id: str
    source_guard_id: str
    source_shadow_trace_id: str
    source_frame_id: str
    target_layer: str
    perturbation_kind: str
    perturbation_strength: float
    perturbation_cap: float
    perturbation_within_cap: bool
    payload_ref: str
    payload_ref_only: bool
    feedback_readiness_perturbation_candidate_created: bool
    feedback_targets_next_frame_candidate_layer: bool
    feedback_changes_current_runtime_candidate: bool
    feedback_overrides_competition: bool
    next_frame_candidate_created: bool
    candidate_ready: bool


@dataclass(frozen=True)
class FeedbackShadowView:
    """View proving feedback shadow remains a next-round candidate only."""

    view_id: str
    source_signal_id: str
    source_guard_id: str
    source_candidate_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_output_readout_shadow_11_close_ready: bool
    source_output_readout_shadow_ready: bool
    feedback_source_is_shadow_readout: bool
    feedback_source_is_frame: bool
    feedback_as_frame_slice: bool
    feedback_payload_ref_only: bool
    shadow_trace_evidence_recorded: bool
    feedback_readiness_perturbation_candidate_created: bool
    feedback_targets_next_frame_candidate_layer: bool
    feedback_changes_current_runtime_candidate: bool
    feedback_overrides_competition: bool
    next_frame_candidate_created: bool
    output_readout_started: bool
    shadow_readout_started: bool
    feedback_controller_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_intent_created: bool
    real_output_created: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    feedback_shadow_view_ready: bool = True


def build_feedback_shadow_signal(
    *,
    source_output_readout_shadow_11_close_ready: bool,
    source_output_readout_shadow_ready: bool,
    shadow_view: OutputReadoutShadowView,
    signal_id: str = "feedback_shadow_12:signal",
    feedback_payload_ref: str = "feedback_shadow:internal_readiness_from_output_shadow",
) -> FeedbackShadowSignal:
    """Build internal feedback shadow from verified output shadow evidence."""

    feedback_source_is_shadow_readout = bool(
        source_output_readout_shadow_11_close_ready
        and source_output_readout_shadow_ready
        and shadow_view.output_readout_shadow_view_ready
        and shadow_view.output_shadow_readout_created
        and shadow_view.shadow_readout_started
        and shadow_view.shadow_trace_evidence_recorded
    )
    feedback_source_is_frame = bool(
        feedback_source_is_shadow_readout
        and shadow_view.readout_source_is_frame
        and shadow_view.source_frame_id
        and shadow_view.frame_read_boundary_complete
        and shadow_view.all_required_slices_grounded
    )
    feedback_as_frame_slice = bool(
        feedback_source_is_frame
        and shadow_view.future_output_must_read_from_frame
        and shadow_view.all_shadow_reads_payload_ref_only
    )
    feedback_payload_ref_only = bool(feedback_as_frame_slice and feedback_payload_ref)
    feedback_signal_ready = bool(
        feedback_source_is_shadow_readout
        and feedback_source_is_frame
        and feedback_as_frame_slice
        and feedback_payload_ref_only
        and not shadow_view.feedback_controller_started
        and not shadow_view.runtime_execution_started
        and not shadow_view.memory_write_performed
        and not shadow_view.output_intent_created
        and not shadow_view.real_output_created
        and not shadow_view.output_created
        and not shadow_view.corpus_loaded
        and not shadow_view.vector_connected
        and not shadow_view.frontend_started
    )
    return FeedbackShadowSignal(
        signal_id=signal_id,
        source_shadow_view_id=shadow_view.view_id,
        source_shadow_trace_id=shadow_view.source_trace_id,
        source_frame_id=shadow_view.source_frame_id,
        source_runtime_trace_id=shadow_view.source_runtime_trace_id,
        signal_kind=FEEDBACK_SHADOW_SIGNAL_KIND_INTERNAL_READINESS,
        source_output_readout_shadow_11_close_ready=source_output_readout_shadow_11_close_ready,
        source_output_readout_shadow_ready=source_output_readout_shadow_ready,
        feedback_source_is_shadow_readout=feedback_source_is_shadow_readout,
        feedback_source_is_frame=feedback_source_is_frame,
        feedback_as_frame_slice=feedback_as_frame_slice,
        feedback_payload_ref=feedback_payload_ref if feedback_signal_ready else "",
        feedback_payload_ref_only=feedback_payload_ref_only,
        shadow_trace_evidence_recorded=shadow_view.shadow_trace_evidence_recorded,
        feedback_signal_ready=feedback_signal_ready,
    )


def build_feedback_shadow_guard(
    *,
    signal: FeedbackShadowSignal,
    shadow_view: OutputReadoutShadowView,
    guard_id: str = "feedback_shadow_12:guard",
) -> FeedbackShadowGuard:
    """Guard feedback shadow as a next-round perturbation source only."""

    next_round_perturbation_allowed = bool(
        signal.feedback_signal_ready
        and signal.feedback_source_is_shadow_readout
        and signal.feedback_source_is_frame
        and signal.feedback_as_frame_slice
        and signal.feedback_payload_ref_only
        and shadow_view.output_readout_shadow_view_ready
        and not shadow_view.feedback_controller_started
        and not shadow_view.runtime_execution_started
        and not shadow_view.memory_write_performed
        and not shadow_view.output_intent_created
        and not shadow_view.real_output_created
        and not shadow_view.output_created
    )
    guard_passed = bool(
        next_round_perturbation_allowed
        and signal.source_output_readout_shadow_11_close_ready
        and signal.source_output_readout_shadow_ready
        and signal.shadow_trace_evidence_recorded
        and not shadow_view.corpus_loaded
        and not shadow_view.vector_connected
        and not shadow_view.frontend_started
    )
    return FeedbackShadowGuard(
        guard_id=guard_id,
        source_signal_id=signal.signal_id,
        source_output_readout_shadow_11_close_ready=signal.source_output_readout_shadow_11_close_ready,
        source_output_readout_shadow_ready=signal.source_output_readout_shadow_ready,
        feedback_source_is_shadow_readout=signal.feedback_source_is_shadow_readout,
        feedback_source_is_frame=signal.feedback_source_is_frame,
        feedback_as_frame_slice=signal.feedback_as_frame_slice,
        feedback_payload_ref_only=signal.feedback_payload_ref_only,
        shadow_trace_evidence_recorded=signal.shadow_trace_evidence_recorded,
        next_round_perturbation_allowed=next_round_perturbation_allowed,
        current_runtime_candidate_change_allowed=False,
        competition_override_allowed=False,
        feedback_controller_allowed=False,
        runtime_decision_finalize_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        output_intent_allowed=False,
        real_output_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


def build_feedback_readiness_perturbation_candidate(
    *,
    signal: FeedbackShadowSignal,
    guard: FeedbackShadowGuard,
    candidate_id: str = "feedback_shadow_12:perturbation_candidate",
    perturbation_strength: float = 0.05,
    perturbation_cap: float = 0.1,
) -> FeedbackReadinessPerturbationCandidate:
    """Build the guarded next-round readiness perturbation candidate."""

    perturbation_within_cap = bool(0.0 < perturbation_strength <= perturbation_cap)
    feedback_targets_next_frame_candidate_layer = bool(
        guard.next_round_perturbation_allowed
        and FEEDBACK_TARGET_NEXT_FRAME_CANDIDATE_LAYER
    )
    feedback_changes_current_runtime_candidate = False
    feedback_overrides_competition = False
    next_frame_candidate_created = False
    candidate_ready = bool(
        guard.guard_passed
        and signal.feedback_signal_ready
        and signal.feedback_payload_ref
        and perturbation_within_cap
        and feedback_targets_next_frame_candidate_layer
        and not feedback_changes_current_runtime_candidate
        and not feedback_overrides_competition
        and not next_frame_candidate_created
    )
    return FeedbackReadinessPerturbationCandidate(
        candidate_id=candidate_id,
        source_signal_id=signal.signal_id,
        source_guard_id=guard.guard_id,
        source_shadow_trace_id=signal.source_shadow_trace_id,
        source_frame_id=signal.source_frame_id,
        target_layer=FEEDBACK_TARGET_NEXT_FRAME_CANDIDATE_LAYER,
        perturbation_kind=FEEDBACK_PERTURBATION_KIND_NEXT_ROUND_READINESS,
        perturbation_strength=perturbation_strength if candidate_ready else 0.0,
        perturbation_cap=perturbation_cap if candidate_ready else 0.0,
        perturbation_within_cap=perturbation_within_cap,
        payload_ref=signal.feedback_payload_ref if candidate_ready else "",
        payload_ref_only=signal.feedback_payload_ref_only,
        feedback_readiness_perturbation_candidate_created=candidate_ready,
        feedback_targets_next_frame_candidate_layer=feedback_targets_next_frame_candidate_layer,
        feedback_changes_current_runtime_candidate=feedback_changes_current_runtime_candidate,
        feedback_overrides_competition=feedback_overrides_competition,
        next_frame_candidate_created=next_frame_candidate_created,
        candidate_ready=candidate_ready,
    )


def build_feedback_shadow_view(
    *,
    signal: FeedbackShadowSignal,
    guard: FeedbackShadowGuard,
    candidate: FeedbackReadinessPerturbationCandidate,
    shadow_view: OutputReadoutShadowView,
    view_id: str = "feedback_shadow_12:view",
) -> FeedbackShadowView:
    """Build the 12.x view proving feedback remains shadow-only."""

    feedback_controller_started = False
    runtime_decision_finalized = False
    runtime_execution_started = False
    memory_write_performed = False
    output_intent_created = False
    real_output_created = False
    output_created = False
    corpus_loaded = False
    vector_connected = False
    frontend_started = False
    feedback_shadow_view_ready = bool(
        signal.feedback_signal_ready
        and guard.guard_passed
        and candidate.candidate_ready
        and guard.source_signal_id == signal.signal_id
        and candidate.source_signal_id == signal.signal_id
        and candidate.source_guard_id == guard.guard_id
        and signal.source_shadow_view_id == shadow_view.view_id
        and signal.feedback_source_is_shadow_readout
        and signal.feedback_source_is_frame
        and signal.feedback_as_frame_slice
        and signal.feedback_payload_ref_only
        and candidate.feedback_readiness_perturbation_candidate_created
        and candidate.feedback_targets_next_frame_candidate_layer
        and not candidate.feedback_changes_current_runtime_candidate
        and not candidate.feedback_overrides_competition
        and not candidate.next_frame_candidate_created
        and not feedback_controller_started
        and not runtime_decision_finalized
        and not runtime_execution_started
        and not memory_write_performed
        and not output_intent_created
        and not real_output_created
        and not output_created
        and not corpus_loaded
        and not vector_connected
        and not frontend_started
    )
    return FeedbackShadowView(
        view_id=view_id,
        source_signal_id=signal.signal_id,
        source_guard_id=guard.guard_id,
        source_candidate_id=candidate.candidate_id,
        source_frame_id=signal.source_frame_id,
        source_runtime_trace_id=signal.source_runtime_trace_id,
        source_output_readout_shadow_11_close_ready=signal.source_output_readout_shadow_11_close_ready,
        source_output_readout_shadow_ready=signal.source_output_readout_shadow_ready,
        feedback_source_is_shadow_readout=signal.feedback_source_is_shadow_readout,
        feedback_source_is_frame=signal.feedback_source_is_frame,
        feedback_as_frame_slice=signal.feedback_as_frame_slice,
        feedback_payload_ref_only=signal.feedback_payload_ref_only,
        shadow_trace_evidence_recorded=signal.shadow_trace_evidence_recorded,
        feedback_readiness_perturbation_candidate_created=candidate.feedback_readiness_perturbation_candidate_created,
        feedback_targets_next_frame_candidate_layer=candidate.feedback_targets_next_frame_candidate_layer,
        feedback_changes_current_runtime_candidate=candidate.feedback_changes_current_runtime_candidate,
        feedback_overrides_competition=candidate.feedback_overrides_competition,
        next_frame_candidate_created=candidate.next_frame_candidate_created,
        output_readout_started=shadow_view.output_readout_started,
        shadow_readout_started=shadow_view.shadow_readout_started,
        feedback_controller_started=feedback_controller_started,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        memory_write_performed=memory_write_performed,
        output_intent_created=output_intent_created,
        real_output_created=real_output_created,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        feedback_shadow_view_ready=feedback_shadow_view_ready,
    )


__all__ = [
    "FEEDBACK_PERTURBATION_KIND_NEXT_ROUND_READINESS",
    "FEEDBACK_SHADOW_12_CLOSE_SOURCE_VERSION",
    "FEEDBACK_SHADOW_12_CLOSE_VERSION",
    "FEEDBACK_SHADOW_SIGNAL_KIND_INTERNAL_READINESS",
    "FEEDBACK_TARGET_NEXT_FRAME_CANDIDATE_LAYER",
    "FeedbackReadinessPerturbationCandidate",
    "FeedbackShadowGuard",
    "FeedbackShadowSignal",
    "FeedbackShadowView",
    "build_feedback_readiness_perturbation_candidate",
    "build_feedback_shadow_guard",
    "build_feedback_shadow_signal",
    "build_feedback_shadow_view",
]

