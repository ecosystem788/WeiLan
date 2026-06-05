"""WeiLan closed-loop effect proof layer.

CLOSED-LOOP-EFFECT-15.close captures feedback from the verified 14.x real
output artifact and proves that it changes a next-round candidate path. It does
not start a feedback controller, finalize runtime decisions, execute runtime,
write memory, or connect corpus/vector/frontend/scale machinery.
"""

from dataclasses import dataclass

from weilan.output.real_output_gate import RealOutputArtifact, RealOutputGateView
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

CLOSED_LOOP_EFFECT_15_CLOSE_VERSION = "CLOSED-LOOP-EFFECT-15.close"
CLOSED_LOOP_EFFECT_15_CLOSE_SOURCE_VERSION = "REAL-OUTPUT-GATE-14.close"
CLOSED_LOOP_FEEDBACK_KIND_REAL_OUTPUT_CAPTURE = "real_output_feedback_capture"
CLOSED_LOOP_FEEDBACK_RETURN_TARGET_NEXT_FRAME = "next_verified_frame_boundary"
CLOSED_LOOP_CANDIDATE_KIND_BASELINE = "closed_loop_baseline_next_round_candidate"
CLOSED_LOOP_CANDIDATE_KIND_FEEDBACK_INFLUENCED = "feedback_return_influenced_next_round_candidate"


@dataclass(frozen=True)
class ClosedLoopSourceBundle:
    """Verified 14.x output evidence narrowed for feedback capture."""

    bundle_id: str
    source_output_id: str
    source_output_payload_ref: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_shadow_trace_id: str
    source_feedback_candidate_id: str
    source_intent_id: str
    source_wir_authority_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    source_real_output_gate_ready: bool
    source_percept_frame_10_close_ready: bool
    source_runtime_decision_output_intent_gate_ready: bool
    real_output_created_under_gate: bool
    real_output_created: bool
    output_created: bool
    real_output_source_is_wir_authorized_intent: bool
    output_payload_ref_only: bool
    source_artifact_ready: bool
    source_view_ready: bool
    feedback_capture_previously_closed: bool
    source_bundle_ready: bool


@dataclass(frozen=True)
class ClosedLoopFeedbackCapture:
    """Feedback captured from a verified real output artifact."""

    capture_id: str
    source_bundle_id: str
    source_output_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_intent_id: str
    source_wir_authority_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    feedback_kind: str
    feedback_payload_ref: str
    feedback_payload_ref_only: bool
    feedback_captured_from_real_output: bool
    feedback_return_source_is_wir_authorized_output: bool
    feedback_controller_started: bool
    feedback_overrides_competition: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    scale_reentry_started: bool
    capture_ready: bool


@dataclass(frozen=True)
class ClosedLoopFeedbackReturnGuard:
    """Guard feedback return before it can enter the next frame boundary."""

    guard_id: str
    source_capture_id: str
    source_output_id: str
    source_wir_guard_id: str
    feedback_capture_ready: bool
    feedback_return_source_is_wir_authorized_output: bool
    feedback_return_allowed: bool
    feedback_controller_allowed: bool = False
    competition_override_allowed: bool = False
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    scale_reentry_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class ClosedLoopNextFrameFeedbackEntry:
    """Next-frame boundary entry created from captured real-output feedback."""

    entry_id: str
    next_frame_id: str
    source_capture_id: str
    source_guard_id: str
    source_output_id: str
    previous_frame_id: str
    source_runtime_trace_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    feedback_payload_ref: str
    feedback_payload_ref_only: bool
    feedback_enters_next_frame: bool
    feedback_return_enters_verified_frame: bool
    feedback_as_frame_slice: bool
    feedback_overrides_competition: bool
    entry_ready: bool


@dataclass(frozen=True)
class ClosedLoopNextRoundCandidate:
    """Baseline or feedback-influenced next-round candidate."""

    candidate_id: str
    candidate_kind: str
    candidate_layer: str
    source_ref: str
    source_output_id: str
    source_frame_id: str
    base_score: float
    feedback_adjustment: float
    final_score: float
    feedback_adjustment_cap: float
    feedback_adjustment_within_cap: bool
    payload_ref_only: bool
    candidate_ready: bool


@dataclass(frozen=True)
class ClosedLoopWirDiff:
    """Verified WIR diff for the feedback return and candidate change."""

    diff_id: str
    source_output_wir_operator_id: str
    source_output_wir_event_id: str
    source_output_wir_guard_id: str
    feedback_wir_operator_id: str
    feedback_wir_event_id: str
    feedback_wir_guard_id: str
    baseline_candidate_object_id: str
    feedback_candidate_object_id: str
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    source_wir_refs_preserved: bool
    feedback_wir_refs_created: bool
    next_round_wir_diff_created: bool
    diff_ready: bool


@dataclass(frozen=True)
class ClosedLoopEffectView:
    """View proving 15.x creates an effect, not a controller."""

    view_id: str
    source_bundle_id: str
    source_capture_id: str
    source_guard_id: str
    source_entry_id: str
    source_wir_diff_id: str
    source_output_id: str
    source_frame_id: str
    source_intent_id: str
    source_wir_authority_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    source_real_output_gate_ready: bool
    real_output_created_under_gate: bool
    real_output_created: bool
    output_created: bool
    feedback_captured_from_real_output: bool
    feedback_captured: bool
    feedback_enters_next_frame: bool
    feedback_return_source_is_wir_authorized_output: bool
    feedback_return_enters_verified_frame: bool
    baseline_candidate_id: str
    feedback_candidate_id: str
    next_round_candidate_layer_changed: bool
    next_round_differs_from_baseline: bool
    next_round_wir_diff_created: bool
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    feedback_overrides_competition: bool
    feedback_controller_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    scale_reentry_started: bool
    closed_loop_effect_view_ready: bool = True


def build_closed_loop_source_bundle(
    *,
    source_real_output_gate_ready: bool,
    artifact: RealOutputArtifact,
    real_output_view: RealOutputGateView,
    bundle_id: str = "closed_loop_15:source_bundle",
) -> ClosedLoopSourceBundle:
    """Collect verified 14.x real output evidence for feedback capture."""

    feedback_capture_previously_closed = bool(
        not artifact.feedback_captured
        and not real_output_view.feedback_captured
        and not artifact.feedback_controller_started
        and not real_output_view.feedback_controller_started
    )
    source_bundle_ready = bool(
        source_real_output_gate_ready
        and artifact.artifact_ready
        and real_output_view.real_output_gate_view_ready
        and artifact.output_id == real_output_view.source_output_id
        and artifact.source_intent_id == real_output_view.source_intent_id
        and artifact.source_frame_id == real_output_view.source_frame_id
        and artifact.source_wir_operator_id == real_output_view.source_wir_operator_id
        and artifact.source_wir_event_id == real_output_view.source_wir_event_id
        and artifact.source_wir_guard_id == real_output_view.source_wir_guard_id
        and real_output_view.source_percept_frame_10_close_ready
        and real_output_view.source_runtime_decision_output_intent_gate_ready
        and real_output_view.real_output_source_is_wir_authorized_intent
        and real_output_view.real_output_created_under_gate
        and real_output_view.real_output_created
        and real_output_view.output_created
        and artifact.output_payload_ref_only
        and artifact.output_payload_ref
        and feedback_capture_previously_closed
        and not real_output_view.runtime_direct_output_without_intent
        and not real_output_view.runtime_decision_finalized
        and not real_output_view.runtime_execution_started
        and not real_output_view.memory_write_performed
        and not real_output_view.corpus_loaded
        and not real_output_view.vector_connected
        and not real_output_view.frontend_started
        and not real_output_view.scale_reentry_started
    )
    return ClosedLoopSourceBundle(
        bundle_id=bundle_id,
        source_output_id=artifact.output_id,
        source_output_payload_ref=artifact.output_payload_ref if source_bundle_ready else "",
        source_frame_id=artifact.source_frame_id,
        source_runtime_trace_id=artifact.source_runtime_trace_id,
        source_shadow_trace_id=artifact.source_shadow_trace_id,
        source_feedback_candidate_id=artifact.source_feedback_candidate_id,
        source_intent_id=artifact.source_intent_id,
        source_wir_authority_id=artifact.source_wir_authority_id,
        source_wir_operator_id=artifact.source_wir_operator_id,
        source_wir_event_id=artifact.source_wir_event_id,
        source_wir_guard_id=artifact.source_wir_guard_id,
        source_real_output_gate_ready=source_real_output_gate_ready,
        source_percept_frame_10_close_ready=real_output_view.source_percept_frame_10_close_ready,
        source_runtime_decision_output_intent_gate_ready=real_output_view.source_runtime_decision_output_intent_gate_ready,
        real_output_created_under_gate=artifact.real_output_created_under_gate,
        real_output_created=artifact.real_output_created,
        output_created=artifact.output_created,
        real_output_source_is_wir_authorized_intent=artifact.real_output_source_is_wir_authorized_intent,
        output_payload_ref_only=artifact.output_payload_ref_only,
        source_artifact_ready=artifact.artifact_ready,
        source_view_ready=real_output_view.real_output_gate_view_ready,
        feedback_capture_previously_closed=feedback_capture_previously_closed,
        source_bundle_ready=source_bundle_ready,
    )


def build_closed_loop_feedback_capture(
    *,
    bundle: ClosedLoopSourceBundle,
    capture_id: str = "closed_loop_15:feedback_capture",
    feedback_payload_ref: str = "closed_loop_15:payload_ref:feedback_from_real_output",
) -> ClosedLoopFeedbackCapture:
    """Capture feedback from the verified real output artifact."""

    feedback_payload_ref_only = bool(feedback_payload_ref and bundle.output_payload_ref_only)
    feedback_captured_from_real_output = bool(
        bundle.source_bundle_ready
        and bundle.real_output_created_under_gate
        and bundle.real_output_created
        and bundle.output_created
        and feedback_payload_ref_only
    )
    feedback_return_source_is_wir_authorized_output = bool(
        feedback_captured_from_real_output
        and bundle.real_output_source_is_wir_authorized_intent
        and bundle.source_wir_authority_id
        and bundle.source_wir_operator_id
        and bundle.source_wir_event_id
        and bundle.source_wir_guard_id
    )
    feedback_controller_started = False
    feedback_overrides_competition = False
    runtime_decision_finalized = False
    runtime_execution_started = False
    memory_write_performed = False
    corpus_loaded = False
    vector_connected = False
    frontend_started = False
    scale_reentry_started = False
    capture_ready = bool(
        feedback_captured_from_real_output
        and feedback_return_source_is_wir_authorized_output
        and not feedback_controller_started
        and not feedback_overrides_competition
        and not runtime_decision_finalized
        and not runtime_execution_started
        and not memory_write_performed
        and not corpus_loaded
        and not vector_connected
        and not frontend_started
        and not scale_reentry_started
    )
    return ClosedLoopFeedbackCapture(
        capture_id=capture_id,
        source_bundle_id=bundle.bundle_id,
        source_output_id=bundle.source_output_id,
        source_frame_id=bundle.source_frame_id,
        source_runtime_trace_id=bundle.source_runtime_trace_id,
        source_intent_id=bundle.source_intent_id,
        source_wir_authority_id=bundle.source_wir_authority_id,
        source_wir_operator_id=bundle.source_wir_operator_id,
        source_wir_event_id=bundle.source_wir_event_id,
        source_wir_guard_id=bundle.source_wir_guard_id,
        feedback_kind=CLOSED_LOOP_FEEDBACK_KIND_REAL_OUTPUT_CAPTURE if capture_ready else "",
        feedback_payload_ref=feedback_payload_ref if capture_ready else "",
        feedback_payload_ref_only=feedback_payload_ref_only,
        feedback_captured_from_real_output=feedback_captured_from_real_output,
        feedback_return_source_is_wir_authorized_output=feedback_return_source_is_wir_authorized_output,
        feedback_controller_started=feedback_controller_started,
        feedback_overrides_competition=feedback_overrides_competition,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        memory_write_performed=memory_write_performed,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        scale_reentry_started=scale_reentry_started,
        capture_ready=capture_ready,
    )


def build_closed_loop_feedback_return_guard(
    *,
    capture: ClosedLoopFeedbackCapture,
    guard_id: str = "closed_loop_15:guard:feedback_return",
) -> ClosedLoopFeedbackReturnGuard:
    """Guard captured feedback before next-frame entry."""

    feedback_return_allowed = bool(
        capture.capture_ready
        and capture.feedback_captured_from_real_output
        and capture.feedback_return_source_is_wir_authorized_output
        and capture.feedback_payload_ref_only
        and not capture.feedback_controller_started
        and not capture.feedback_overrides_competition
        and not capture.runtime_decision_finalized
        and not capture.runtime_execution_started
        and not capture.memory_write_performed
        and not capture.corpus_loaded
        and not capture.vector_connected
        and not capture.frontend_started
        and not capture.scale_reentry_started
    )
    return ClosedLoopFeedbackReturnGuard(
        guard_id=guard_id,
        source_capture_id=capture.capture_id,
        source_output_id=capture.source_output_id,
        source_wir_guard_id=capture.source_wir_guard_id,
        feedback_capture_ready=capture.capture_ready,
        feedback_return_source_is_wir_authorized_output=capture.feedback_return_source_is_wir_authorized_output,
        feedback_return_allowed=feedback_return_allowed,
        feedback_controller_allowed=False,
        competition_override_allowed=False,
        runtime_decision_finalize_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        scale_reentry_allowed=False,
        guard_passed=feedback_return_allowed,
    )


def build_closed_loop_next_frame_feedback_entry(
    *,
    capture: ClosedLoopFeedbackCapture,
    guard: ClosedLoopFeedbackReturnGuard,
    entry_id: str = "closed_loop_15:next_frame_feedback_entry",
    next_frame_id: str = "closed_loop_15:next_frame",
) -> ClosedLoopNextFrameFeedbackEntry:
    """Carry captured feedback into the next verified frame boundary."""

    feedback_as_frame_slice = bool(capture.feedback_payload_ref_only)
    feedback_enters_next_frame = bool(
        guard.guard_passed
        and guard.feedback_return_allowed
        and capture.capture_ready
        and feedback_as_frame_slice
        and next_frame_id
    )
    feedback_return_enters_verified_frame = bool(
        feedback_enters_next_frame
        and capture.source_frame_id
        and capture.source_runtime_trace_id
    )
    feedback_overrides_competition = False
    entry_ready = bool(
        feedback_return_enters_verified_frame
        and capture.feedback_return_source_is_wir_authorized_output
        and not feedback_overrides_competition
    )
    return ClosedLoopNextFrameFeedbackEntry(
        entry_id=entry_id,
        next_frame_id=next_frame_id if entry_ready else "",
        source_capture_id=capture.capture_id,
        source_guard_id=guard.guard_id,
        source_output_id=capture.source_output_id,
        previous_frame_id=capture.source_frame_id,
        source_runtime_trace_id=capture.source_runtime_trace_id,
        source_wir_operator_id=capture.source_wir_operator_id,
        source_wir_event_id=capture.source_wir_event_id,
        source_wir_guard_id=capture.source_wir_guard_id,
        feedback_payload_ref=capture.feedback_payload_ref if entry_ready else "",
        feedback_payload_ref_only=capture.feedback_payload_ref_only,
        feedback_enters_next_frame=feedback_enters_next_frame,
        feedback_return_enters_verified_frame=feedback_return_enters_verified_frame,
        feedback_as_frame_slice=feedback_as_frame_slice,
        feedback_overrides_competition=feedback_overrides_competition,
        entry_ready=entry_ready,
    )


def build_closed_loop_baseline_candidate(
    *,
    bundle: ClosedLoopSourceBundle,
    candidate_id: str = "closed_loop_15:candidate:baseline",
) -> ClosedLoopNextRoundCandidate:
    """Build the no-feedback baseline next-round candidate."""

    candidate_ready = bool(bundle.source_bundle_ready)
    return ClosedLoopNextRoundCandidate(
        candidate_id=candidate_id,
        candidate_kind=CLOSED_LOOP_CANDIDATE_KIND_BASELINE,
        candidate_layer="next_round_candidate_layer",
        source_ref=bundle.bundle_id,
        source_output_id=bundle.source_output_id,
        source_frame_id=bundle.source_frame_id,
        base_score=1.0,
        feedback_adjustment=0.0,
        final_score=1.0,
        feedback_adjustment_cap=0.1,
        feedback_adjustment_within_cap=True,
        payload_ref_only=True,
        candidate_ready=candidate_ready,
    )


def build_closed_loop_feedback_influenced_candidate(
    *,
    baseline_candidate: ClosedLoopNextRoundCandidate,
    entry: ClosedLoopNextFrameFeedbackEntry,
    candidate_id: str = "closed_loop_15:candidate:feedback_influenced",
    feedback_adjustment: float = 0.05,
    feedback_adjustment_cap: float = 0.1,
) -> ClosedLoopNextRoundCandidate:
    """Apply feedback return to the next-round candidate layer only."""

    feedback_adjustment_within_cap = bool(0.0 < feedback_adjustment <= feedback_adjustment_cap)
    candidate_ready = bool(
        baseline_candidate.candidate_ready
        and entry.entry_ready
        and entry.feedback_enters_next_frame
        and entry.feedback_return_enters_verified_frame
        and feedback_adjustment_within_cap
        and not entry.feedback_overrides_competition
    )
    applied_adjustment = feedback_adjustment if candidate_ready else 0.0
    return ClosedLoopNextRoundCandidate(
        candidate_id=candidate_id,
        candidate_kind=CLOSED_LOOP_CANDIDATE_KIND_FEEDBACK_INFLUENCED,
        candidate_layer=baseline_candidate.candidate_layer,
        source_ref=entry.entry_id,
        source_output_id=entry.source_output_id,
        source_frame_id=entry.next_frame_id,
        base_score=baseline_candidate.base_score,
        feedback_adjustment=applied_adjustment,
        final_score=baseline_candidate.base_score + applied_adjustment,
        feedback_adjustment_cap=feedback_adjustment_cap if candidate_ready else 0.0,
        feedback_adjustment_within_cap=feedback_adjustment_within_cap,
        payload_ref_only=baseline_candidate.payload_ref_only,
        candidate_ready=candidate_ready,
    )


def _build_closed_loop_wir_state(
    *,
    bundle: ClosedLoopSourceBundle,
    capture: ClosedLoopFeedbackCapture,
    entry: ClosedLoopNextFrameFeedbackEntry,
    baseline_candidate: ClosedLoopNextRoundCandidate,
    feedback_candidate: ClosedLoopNextRoundCandidate,
    operator_id: str,
    event_id: str,
    guard_id: str,
    baseline_candidate_object_id: str,
    feedback_candidate_object_id: str,
    guard_passed: bool,
) -> WirState:
    output_object_id = "closed_loop_15:object:source_output"
    capture_object_id = "closed_loop_15:object:feedback_capture"
    entry_object_id = "closed_loop_15:object:next_frame_entry"
    state = WirState(
        objects={
            output_object_id: WirObject(
                object_id=output_object_id,
                object_type="VerifiedRealOutputArtifact",
                identity=(bundle.source_output_id,),
                source=bundle.bundle_id,
                signature=(bundle.source_intent_id, bundle.source_wir_event_id),
            ),
            capture_object_id: WirObject(
                object_id=capture_object_id,
                object_type="RealOutputFeedbackCapture",
                identity=(capture.capture_id,),
                source=capture.source_output_id,
                signature=(capture.source_output_id, capture.feedback_payload_ref),
            ),
            entry_object_id: WirObject(
                object_id=entry_object_id,
                object_type="NextFrameFeedbackEntry",
                identity=(entry.entry_id,),
                source=capture.capture_id,
                signature=(entry.previous_frame_id, entry.next_frame_id),
            ),
            baseline_candidate_object_id: WirObject(
                object_id=baseline_candidate_object_id,
                object_type="BaselineNextRoundCandidate",
                identity=(baseline_candidate.candidate_id,),
                source=bundle.bundle_id,
                signature=(baseline_candidate.source_output_id, baseline_candidate.final_score),
            ),
            feedback_candidate_object_id: WirObject(
                object_id=feedback_candidate_object_id,
                object_type="FeedbackInfluencedNextRoundCandidate",
                identity=(feedback_candidate.candidate_id,),
                source=entry.entry_id,
                signature=(feedback_candidate.source_output_id, feedback_candidate.final_score),
            ),
        },
        relations={
            "closed_loop_15:relation:output_to_feedback_capture": WirRelation(
                relation_id="closed_loop_15:relation:output_to_feedback_capture",
                relation_type="real_output_generates_feedback_capture",
                source_object_id=output_object_id,
                target_object_id=capture_object_id,
                strength=1.0,
                evidence=(bundle.source_output_id, capture.capture_id),
            ),
            "closed_loop_15:relation:capture_to_next_frame_entry": WirRelation(
                relation_id="closed_loop_15:relation:capture_to_next_frame_entry",
                relation_type="feedback_capture_enters_next_frame",
                source_object_id=capture_object_id,
                target_object_id=entry_object_id,
                strength=1.0,
                evidence=(capture.capture_id, entry.entry_id),
            ),
            "closed_loop_15:relation:entry_to_candidate": WirRelation(
                relation_id="closed_loop_15:relation:entry_to_candidate",
                relation_type="next_frame_feedback_changes_candidate",
                source_object_id=entry_object_id,
                target_object_id=feedback_candidate_object_id,
                strength=feedback_candidate.feedback_adjustment,
                evidence=(entry.entry_id, feedback_candidate.candidate_id),
            ),
            "closed_loop_15:relation:baseline_to_feedback_candidate": WirRelation(
                relation_id="closed_loop_15:relation:baseline_to_feedback_candidate",
                relation_type="candidate_diff_from_baseline",
                source_object_id=baseline_candidate_object_id,
                target_object_id=feedback_candidate_object_id,
                strength=feedback_candidate.final_score - baseline_candidate.final_score,
                evidence=(baseline_candidate.candidate_id, feedback_candidate.candidate_id),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="closed_loop_effect_created",
                source_operator=operator_id,
                input_refs=(output_object_id, capture_object_id, entry_object_id, baseline_candidate_object_id),
                output_refs=(feedback_candidate_object_id,),
                step_index=15,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type="apply_real_output_feedback_to_next_round_candidate",
                input_object_types=(
                    "VerifiedRealOutputArtifact",
                    "RealOutputFeedbackCapture",
                    "NextFrameFeedbackEntry",
                    "BaselineNextRoundCandidate",
                ),
                output_object_types=("FeedbackInfluencedNextRoundCandidate",),
                guard_refs=(guard_id,),
                effect_type="candidate_layer_diff_only",
            ),
        },
        guards={
            guard_id: WirGuard(
                guard_id=guard_id,
                guard_type="closed_loop_effect_candidate_only",
                expected="verified real output feedback changes next candidate without controller",
                passed=guard_passed,
            ),
        },
    )
    return state


def build_closed_loop_wir_diff(
    *,
    bundle: ClosedLoopSourceBundle,
    capture: ClosedLoopFeedbackCapture,
    entry: ClosedLoopNextFrameFeedbackEntry,
    baseline_candidate: ClosedLoopNextRoundCandidate,
    feedback_candidate: ClosedLoopNextRoundCandidate,
    diff_id: str = "closed_loop_15:wir_diff",
    operator_id: str = "closed_loop_15:operator:feedback_return_candidate_diff",
    event_id: str = "closed_loop_15:event:closed_loop_effect_created",
    guard_id: str = "closed_loop_15:guard:closed_loop_effect_candidate_only",
    baseline_candidate_object_id: str = "closed_loop_15:object:baseline_candidate",
    feedback_candidate_object_id: str = "closed_loop_15:object:feedback_candidate",
) -> ClosedLoopWirDiff:
    """Build and verify the WIR diff for the 15.x closed-loop effect."""

    next_round_candidate_layer_changed = bool(
        baseline_candidate.candidate_ready
        and feedback_candidate.candidate_ready
        and baseline_candidate.candidate_id != feedback_candidate.candidate_id
        and baseline_candidate.final_score != feedback_candidate.final_score
        and feedback_candidate.feedback_adjustment > 0.0
    )
    next_round_differs_from_baseline = bool(
        next_round_candidate_layer_changed
        and feedback_candidate.final_score > baseline_candidate.final_score
        and feedback_candidate.source_ref == entry.entry_id
    )
    source_wir_refs_preserved = bool(
        bundle.source_wir_operator_id
        and bundle.source_wir_event_id
        and bundle.source_wir_guard_id
        and capture.source_wir_operator_id == bundle.source_wir_operator_id
        and entry.source_wir_event_id == bundle.source_wir_event_id
        and entry.source_wir_guard_id == bundle.source_wir_guard_id
    )
    guard_passed = bool(
        source_wir_refs_preserved
        and entry.entry_ready
        and capture.capture_ready
        and next_round_differs_from_baseline
        and not capture.feedback_controller_started
        and not capture.feedback_overrides_competition
        and not capture.runtime_execution_started
        and not capture.memory_write_performed
        and not capture.corpus_loaded
        and not capture.vector_connected
        and not capture.frontend_started
        and not capture.scale_reentry_started
    )
    state = _build_closed_loop_wir_state(
        bundle=bundle,
        capture=capture,
        entry=entry,
        baseline_candidate=baseline_candidate,
        feedback_candidate=feedback_candidate,
        operator_id=operator_id,
        event_id=event_id,
        guard_id=guard_id,
        baseline_candidate_object_id=baseline_candidate_object_id,
        feedback_candidate_object_id=feedback_candidate_object_id,
        guard_passed=guard_passed,
    )
    verifier_result = WirVerifier().verify_minimal_state(state)
    event = state.events[event_id]
    feedback_wir_refs_created = bool(
        operator_id in state.operators
        and event_id in state.events
        and guard_id in state.guards
        and event.source_operator == operator_id
        and feedback_candidate_object_id in event.output_refs
        and guard_id in state.operators[operator_id].guard_refs
    )
    next_round_wir_diff_created = bool(
        verifier_result["wir_state_structurally_valid"]
        and verifier_result["reference_closure_valid"]
        and verifier_result["guard_contracts_passed"]
        and source_wir_refs_preserved
        and feedback_wir_refs_created
        and next_round_differs_from_baseline
    )
    return ClosedLoopWirDiff(
        diff_id=diff_id,
        source_output_wir_operator_id=bundle.source_wir_operator_id,
        source_output_wir_event_id=bundle.source_wir_event_id,
        source_output_wir_guard_id=bundle.source_wir_guard_id,
        feedback_wir_operator_id=operator_id if feedback_wir_refs_created else "",
        feedback_wir_event_id=event_id if feedback_wir_refs_created else "",
        feedback_wir_guard_id=guard_id if feedback_wir_refs_created else "",
        baseline_candidate_object_id=baseline_candidate_object_id,
        feedback_candidate_object_id=feedback_candidate_object_id,
        wir_state_structurally_valid=bool(verifier_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(verifier_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(verifier_result["guard_contracts_passed"]),
        source_wir_refs_preserved=source_wir_refs_preserved,
        feedback_wir_refs_created=feedback_wir_refs_created,
        next_round_wir_diff_created=next_round_wir_diff_created,
        diff_ready=next_round_wir_diff_created,
    )


def build_closed_loop_effect_view(
    *,
    bundle: ClosedLoopSourceBundle,
    capture: ClosedLoopFeedbackCapture,
    guard: ClosedLoopFeedbackReturnGuard,
    entry: ClosedLoopNextFrameFeedbackEntry,
    baseline_candidate: ClosedLoopNextRoundCandidate,
    feedback_candidate: ClosedLoopNextRoundCandidate,
    wir_diff: ClosedLoopWirDiff,
    view_id: str = "closed_loop_15:view",
) -> ClosedLoopEffectView:
    """Build the 15.x view proving a closed-loop effect occurred."""

    next_round_candidate_layer_changed = bool(
        baseline_candidate.candidate_ready
        and feedback_candidate.candidate_ready
        and baseline_candidate.candidate_id != feedback_candidate.candidate_id
        and baseline_candidate.final_score != feedback_candidate.final_score
    )
    next_round_differs_from_baseline = bool(
        next_round_candidate_layer_changed
        and feedback_candidate.feedback_adjustment > 0.0
        and feedback_candidate.feedback_adjustment_within_cap
        and feedback_candidate.source_ref == entry.entry_id
    )
    feedback_captured = bool(capture.feedback_captured_from_real_output)
    feedback_overrides_competition = bool(
        capture.feedback_overrides_competition
        or entry.feedback_overrides_competition
        or guard.competition_override_allowed
    )
    feedback_controller_started = False
    runtime_decision_finalized = False
    runtime_execution_started = False
    memory_write_performed = False
    corpus_loaded = False
    vector_connected = False
    frontend_started = False
    scale_reentry_started = False
    closed_loop_effect_view_ready = bool(
        bundle.source_bundle_ready
        and capture.capture_ready
        and guard.guard_passed
        and entry.entry_ready
        and baseline_candidate.candidate_ready
        and feedback_candidate.candidate_ready
        and wir_diff.diff_ready
        and bundle.source_real_output_gate_ready
        and bundle.real_output_created_under_gate
        and bundle.real_output_created
        and bundle.output_created
        and capture.feedback_captured_from_real_output
        and feedback_captured
        and entry.feedback_enters_next_frame
        and capture.feedback_return_source_is_wir_authorized_output
        and entry.feedback_return_enters_verified_frame
        and next_round_candidate_layer_changed
        and next_round_differs_from_baseline
        and wir_diff.next_round_wir_diff_created
        and wir_diff.wir_state_structurally_valid
        and wir_diff.wir_reference_closure_valid
        and wir_diff.wir_guard_contracts_passed
        and not feedback_overrides_competition
        and not feedback_controller_started
        and not runtime_decision_finalized
        and not runtime_execution_started
        and not memory_write_performed
        and not corpus_loaded
        and not vector_connected
        and not frontend_started
        and not scale_reentry_started
    )
    return ClosedLoopEffectView(
        view_id=view_id,
        source_bundle_id=bundle.bundle_id,
        source_capture_id=capture.capture_id,
        source_guard_id=guard.guard_id,
        source_entry_id=entry.entry_id,
        source_wir_diff_id=wir_diff.diff_id,
        source_output_id=bundle.source_output_id,
        source_frame_id=bundle.source_frame_id,
        source_intent_id=bundle.source_intent_id,
        source_wir_authority_id=bundle.source_wir_authority_id,
        source_wir_operator_id=bundle.source_wir_operator_id,
        source_wir_event_id=bundle.source_wir_event_id,
        source_wir_guard_id=bundle.source_wir_guard_id,
        source_real_output_gate_ready=bundle.source_real_output_gate_ready,
        real_output_created_under_gate=bundle.real_output_created_under_gate,
        real_output_created=bundle.real_output_created,
        output_created=bundle.output_created,
        feedback_captured_from_real_output=capture.feedback_captured_from_real_output,
        feedback_captured=feedback_captured,
        feedback_enters_next_frame=entry.feedback_enters_next_frame,
        feedback_return_source_is_wir_authorized_output=capture.feedback_return_source_is_wir_authorized_output,
        feedback_return_enters_verified_frame=entry.feedback_return_enters_verified_frame,
        baseline_candidate_id=baseline_candidate.candidate_id,
        feedback_candidate_id=feedback_candidate.candidate_id,
        next_round_candidate_layer_changed=next_round_candidate_layer_changed,
        next_round_differs_from_baseline=next_round_differs_from_baseline,
        next_round_wir_diff_created=wir_diff.next_round_wir_diff_created,
        wir_state_structurally_valid=wir_diff.wir_state_structurally_valid,
        wir_reference_closure_valid=wir_diff.wir_reference_closure_valid,
        wir_guard_contracts_passed=wir_diff.wir_guard_contracts_passed,
        feedback_overrides_competition=feedback_overrides_competition,
        feedback_controller_started=feedback_controller_started,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        memory_write_performed=memory_write_performed,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        scale_reentry_started=scale_reentry_started,
        closed_loop_effect_view_ready=closed_loop_effect_view_ready,
    )


__all__ = [
    "CLOSED_LOOP_CANDIDATE_KIND_BASELINE",
    "CLOSED_LOOP_CANDIDATE_KIND_FEEDBACK_INFLUENCED",
    "CLOSED_LOOP_EFFECT_15_CLOSE_SOURCE_VERSION",
    "CLOSED_LOOP_EFFECT_15_CLOSE_VERSION",
    "CLOSED_LOOP_FEEDBACK_KIND_REAL_OUTPUT_CAPTURE",
    "CLOSED_LOOP_FEEDBACK_RETURN_TARGET_NEXT_FRAME",
    "ClosedLoopEffectView",
    "ClosedLoopFeedbackCapture",
    "ClosedLoopFeedbackReturnGuard",
    "ClosedLoopNextFrameFeedbackEntry",
    "ClosedLoopNextRoundCandidate",
    "ClosedLoopSourceBundle",
    "ClosedLoopWirDiff",
    "build_closed_loop_baseline_candidate",
    "build_closed_loop_effect_view",
    "build_closed_loop_feedback_capture",
    "build_closed_loop_feedback_influenced_candidate",
    "build_closed_loop_feedback_return_guard",
    "build_closed_loop_next_frame_feedback_entry",
    "build_closed_loop_source_bundle",
    "build_closed_loop_wir_diff",
]
