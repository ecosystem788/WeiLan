"""WeiLan WIR-authorized output intent gate.

RUNTIME-DECISION-OUTPUT-INTENT-GATE-13.close opens only a guarded
OutputIntent. The intent is sourced from the verified percept frame, output
shadow, feedback shadow, and WIR operator/guard/event authority. It does not
create real output, start runtime execution, write memory, or connect external
scale machinery.
"""

from dataclasses import dataclass

from weilan.feedback.shadow import (
    FeedbackReadinessPerturbationCandidate,
    FeedbackShadowView,
)
from weilan.output.readout_shadow import OutputReadoutShadowView
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import WirOperator
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState
from weilan.wir.verifier import WirVerifier

OUTPUT_INTENT_GATE_13_CLOSE_VERSION = "RUNTIME-DECISION-OUTPUT-INTENT-GATE-13.close"
OUTPUT_INTENT_GATE_13_CLOSE_SOURCE_VERSION = "FEEDBACK-SHADOW-12.close"
OUTPUT_INTENT_KIND_SHADOW_COMMIT = "shadow_readout_feedback_authorized_intent"


@dataclass(frozen=True)
class OutputIntentSourceBundle:
    """Verified 10/11/12 evidence narrowed for output intent creation."""

    bundle_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_shadow_view_id: str
    source_shadow_trace_id: str
    source_feedback_view_id: str
    source_feedback_candidate_id: str
    source_percept_frame_10_close_ready: bool
    source_output_readout_shadow_11_close_ready: bool
    source_output_readout_shadow_ready: bool
    source_feedback_shadow_12_close_ready: bool
    source_feedback_shadow_ready: bool
    intent_source_is_frame: bool
    intent_source_is_shadow_readout: bool
    intent_source_is_feedback_shadow: bool
    frame_shadow_feedback_ids_aligned: bool
    all_intent_sources_payload_ref_only: bool
    scattered_runtime_read_used: bool
    scattered_memory_read_used: bool
    scattered_semantic_read_used: bool
    scattered_output_read_used: bool
    source_bundle_ready: bool


@dataclass(frozen=True)
class WirOutputIntentAuthority:
    """WIR authority proving output intent is not a bare runtime decision."""

    authority_id: str
    source_bundle_id: str
    wir_operator_id: str
    wir_event_id: str
    wir_guard_id: str
    intent_object_id: str
    wir_state_structurally_valid: bool
    wir_reference_closure_valid: bool
    wir_guard_contracts_passed: bool
    intent_source_wir_guard_refs_present: bool
    intent_source_wir_event_refs_present: bool
    operator_authority_verified: bool
    runtime_direct_intent_without_wir: bool
    real_output_allowed: bool
    runtime_execution_allowed: bool
    memory_write_allowed: bool
    authority_ready: bool


@dataclass(frozen=True)
class OutputIntent:
    """Intent object created by WIR-authorized 13.x gate."""

    intent_id: str
    intent_kind: str
    source_bundle_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_shadow_trace_id: str
    source_feedback_candidate_id: str
    source_wir_authority_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    intent_payload_ref: str
    intent_payload_ref_only: bool
    output_intent_created_under_gate: bool
    output_intent_created: bool
    intent_source_is_frame: bool
    intent_source_is_shadow_readout: bool
    intent_source_is_feedback_shadow: bool
    intent_source_is_wir_operator: bool
    intent_source_wir_guard_refs_present: bool
    intent_source_wir_event_refs_present: bool
    operator_authority_verified: bool
    runtime_direct_intent_without_wir: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    feedback_controller_started: bool
    real_output_created: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    intent_ready: bool


@dataclass(frozen=True)
class OutputIntentGateView:
    """View proving 13.x opened intent only under WIR authority."""

    view_id: str
    source_bundle_id: str
    source_authority_id: str
    source_intent_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_shadow_trace_id: str
    source_feedback_candidate_id: str
    source_percept_frame_10_close_ready: bool
    source_output_readout_shadow_11_close_ready: bool
    source_output_readout_shadow_ready: bool
    source_feedback_shadow_12_close_ready: bool
    source_feedback_shadow_ready: bool
    output_intent_created_under_gate: bool
    output_intent_created: bool
    intent_source_is_frame: bool
    intent_source_is_shadow_readout: bool
    intent_source_is_feedback_shadow: bool
    intent_source_is_wir_operator: bool
    intent_source_wir_guard_refs_present: bool
    intent_source_wir_event_refs_present: bool
    operator_authority_verified: bool
    intent_guard_trace_ready: bool
    runtime_direct_intent_without_wir: bool
    scattered_runtime_read_used: bool
    scattered_memory_read_used: bool
    scattered_semantic_read_used: bool
    scattered_output_read_used: bool
    feedback_changes_current_runtime_candidate: bool
    feedback_overrides_competition: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    feedback_controller_started: bool
    real_output_created: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    output_intent_gate_view_ready: bool = True


def build_output_intent_source_bundle(
    *,
    source_percept_frame_10_close_ready: bool,
    source_output_readout_shadow_11_close_ready: bool,
    source_output_readout_shadow_ready: bool,
    source_feedback_shadow_12_close_ready: bool,
    source_feedback_shadow_ready: bool,
    shadow_view: OutputReadoutShadowView,
    feedback_view: FeedbackShadowView,
    feedback_candidate: FeedbackReadinessPerturbationCandidate,
    bundle_id: str = "output_intent_13:source_bundle",
) -> OutputIntentSourceBundle:
    """Collect only verified frame/shadow/feedback evidence for 13.x intent."""

    intent_source_is_frame = bool(
        source_percept_frame_10_close_ready
        and shadow_view.output_readout_shadow_view_ready
        and shadow_view.readout_source_is_frame
        and shadow_view.frame_read_boundary_complete
        and shadow_view.all_required_slices_grounded
        and shadow_view.future_output_must_read_from_frame
        and bool(shadow_view.source_frame_id)
    )
    intent_source_is_shadow_readout = bool(
        source_output_readout_shadow_11_close_ready
        and source_output_readout_shadow_ready
        and shadow_view.output_shadow_readout_created
        and shadow_view.shadow_readout_started
        and shadow_view.shadow_trace_evidence_recorded
        and shadow_view.all_shadow_reads_payload_ref_only
    )
    intent_source_is_feedback_shadow = bool(
        source_feedback_shadow_12_close_ready
        and source_feedback_shadow_ready
        and feedback_view.feedback_shadow_view_ready
        and feedback_view.feedback_source_is_shadow_readout
        and feedback_view.feedback_source_is_frame
        and feedback_view.feedback_readiness_perturbation_candidate_created
        and feedback_candidate.candidate_ready
    )
    frame_shadow_feedback_ids_aligned = bool(
        shadow_view.source_frame_id
        and shadow_view.source_frame_id == feedback_view.source_frame_id
        and feedback_view.source_frame_id == feedback_candidate.source_frame_id
        and shadow_view.source_trace_id == feedback_candidate.source_shadow_trace_id
        and feedback_view.source_signal_id == feedback_candidate.source_signal_id
        and feedback_view.source_candidate_id == feedback_candidate.candidate_id
    )
    all_intent_sources_payload_ref_only = bool(
        shadow_view.all_shadow_reads_payload_ref_only
        and feedback_view.feedback_payload_ref_only
        and feedback_candidate.payload_ref_only
    )
    scattered_runtime_read_used = bool(shadow_view.scattered_runtime_read_used)
    scattered_memory_read_used = bool(shadow_view.scattered_memory_read_used)
    scattered_semantic_read_used = bool(shadow_view.scattered_semantic_read_used)
    scattered_output_read_used = bool(shadow_view.scattered_output_read_used)
    source_bundle_ready = bool(
        intent_source_is_frame
        and intent_source_is_shadow_readout
        and intent_source_is_feedback_shadow
        and frame_shadow_feedback_ids_aligned
        and all_intent_sources_payload_ref_only
        and not scattered_runtime_read_used
        and not scattered_memory_read_used
        and not scattered_semantic_read_used
        and not scattered_output_read_used
        and not feedback_view.feedback_changes_current_runtime_candidate
        and not feedback_view.feedback_overrides_competition
        and not feedback_view.next_frame_candidate_created
        and not feedback_view.feedback_controller_started
        and not feedback_view.runtime_decision_finalized
        and not feedback_view.runtime_execution_started
        and not feedback_view.memory_write_performed
        and not feedback_view.output_intent_created
        and not feedback_view.real_output_created
        and not feedback_view.output_created
        and not feedback_view.corpus_loaded
        and not feedback_view.vector_connected
        and not feedback_view.frontend_started
    )
    return OutputIntentSourceBundle(
        bundle_id=bundle_id,
        source_frame_id=shadow_view.source_frame_id,
        source_runtime_trace_id=shadow_view.source_runtime_trace_id,
        source_shadow_view_id=shadow_view.view_id,
        source_shadow_trace_id=shadow_view.source_trace_id,
        source_feedback_view_id=feedback_view.view_id,
        source_feedback_candidate_id=feedback_candidate.candidate_id,
        source_percept_frame_10_close_ready=source_percept_frame_10_close_ready,
        source_output_readout_shadow_11_close_ready=source_output_readout_shadow_11_close_ready,
        source_output_readout_shadow_ready=source_output_readout_shadow_ready,
        source_feedback_shadow_12_close_ready=source_feedback_shadow_12_close_ready,
        source_feedback_shadow_ready=source_feedback_shadow_ready,
        intent_source_is_frame=intent_source_is_frame,
        intent_source_is_shadow_readout=intent_source_is_shadow_readout,
        intent_source_is_feedback_shadow=intent_source_is_feedback_shadow,
        frame_shadow_feedback_ids_aligned=frame_shadow_feedback_ids_aligned,
        all_intent_sources_payload_ref_only=all_intent_sources_payload_ref_only,
        scattered_runtime_read_used=scattered_runtime_read_used,
        scattered_memory_read_used=scattered_memory_read_used,
        scattered_semantic_read_used=scattered_semantic_read_used,
        scattered_output_read_used=scattered_output_read_used,
        source_bundle_ready=source_bundle_ready,
    )


def _build_wir_output_intent_state(
    *,
    bundle: OutputIntentSourceBundle,
    operator_id: str,
    event_id: str,
    guard_id: str,
    intent_object_id: str,
) -> WirState:
    frame_object_id = "output_intent_13:object:frame_source"
    shadow_object_id = "output_intent_13:object:shadow_source"
    feedback_object_id = "output_intent_13:object:feedback_source"
    state = WirState(
        objects={
            frame_object_id: WirObject(
                object_id=frame_object_id,
                object_type="VerifiedPerceptFrame",
                identity=(bundle.source_frame_id,),
                source=bundle.bundle_id,
                signature=(bundle.source_frame_id,),
            ),
            shadow_object_id: WirObject(
                object_id=shadow_object_id,
                object_type="OutputReadoutShadow",
                identity=(bundle.source_shadow_trace_id,),
                source=bundle.bundle_id,
                signature=(bundle.source_shadow_view_id, bundle.source_shadow_trace_id),
            ),
            feedback_object_id: WirObject(
                object_id=feedback_object_id,
                object_type="FeedbackShadow",
                identity=(bundle.source_feedback_candidate_id,),
                source=bundle.bundle_id,
                signature=(bundle.source_feedback_view_id, bundle.source_feedback_candidate_id),
            ),
            intent_object_id: WirObject(
                object_id=intent_object_id,
                object_type="OutputIntent",
                identity=(bundle.source_frame_id, bundle.source_feedback_candidate_id),
                source=bundle.bundle_id,
                signature=(bundle.source_shadow_trace_id, bundle.source_feedback_candidate_id),
            ),
        },
        relations={
            "output_intent_13:relation:frame_to_intent": WirRelation(
                relation_id="output_intent_13:relation:frame_to_intent",
                relation_type="source_frame_authorizes_intent",
                source_object_id=frame_object_id,
                target_object_id=intent_object_id,
                strength=1.0,
                evidence=(bundle.source_frame_id,),
            ),
            "output_intent_13:relation:shadow_to_intent": WirRelation(
                relation_id="output_intent_13:relation:shadow_to_intent",
                relation_type="shadow_readout_authorizes_intent",
                source_object_id=shadow_object_id,
                target_object_id=intent_object_id,
                strength=1.0,
                evidence=(bundle.source_shadow_trace_id,),
            ),
            "output_intent_13:relation:feedback_to_intent": WirRelation(
                relation_id="output_intent_13:relation:feedback_to_intent",
                relation_type="feedback_shadow_authorizes_intent",
                source_object_id=feedback_object_id,
                target_object_id=intent_object_id,
                strength=1.0,
                evidence=(bundle.source_feedback_candidate_id,),
            ),
        },
        events={
            event_id: WirEvent(
                event_id=event_id,
                event_type="output_intent_created_under_gate",
                source_operator=operator_id,
                input_refs=(frame_object_id, shadow_object_id, feedback_object_id),
                output_refs=(intent_object_id,),
                step_index=13,
            ),
        },
        operators={
            operator_id: WirOperator(
                operator_id=operator_id,
                operator_type="create_output_intent",
                input_object_types=(
                    "VerifiedPerceptFrame",
                    "OutputReadoutShadow",
                    "FeedbackShadow",
                ),
                output_object_types=("OutputIntent",),
                guard_refs=(guard_id,),
                effect_type="intent_creation_only",
            ),
        },
        guards={
            guard_id: WirGuard(
                guard_id=guard_id,
                guard_type="output_intent_intent_only",
                expected=(
                    "verified frame, output shadow, feedback shadow, and no real output"
                ),
                passed=bundle.source_bundle_ready,
            ),
        },
    )
    return state


def build_wir_output_intent_authority(
    *,
    bundle: OutputIntentSourceBundle,
    authority_id: str = "output_intent_13:wir_authority",
    operator_id: str = "output_intent_13:operator:create_intent",
    event_id: str = "output_intent_13:event:intent_created",
    guard_id: str = "output_intent_13:guard:intent_only",
    intent_object_id: str = "output_intent_13:object:intent",
) -> WirOutputIntentAuthority:
    """Build and verify the WIR authority required before intent creation."""

    state = _build_wir_output_intent_state(
        bundle=bundle,
        operator_id=operator_id,
        event_id=event_id,
        guard_id=guard_id,
        intent_object_id=intent_object_id,
    )
    verifier_result = WirVerifier().verify_minimal_state(state)
    operator = state.operators[operator_id]
    event = state.events[event_id]
    intent_source_wir_guard_refs_present = bool(guard_id in operator.guard_refs)
    intent_source_wir_event_refs_present = bool(
        event.source_operator == operator_id
        and intent_object_id in event.output_refs
        and all(ref in state.objects for ref in event.input_refs)
    )
    operator_authority_verified = bool(
        verifier_result["wir_state_structurally_valid"]
        and verifier_result["reference_closure_valid"]
        and verifier_result["guard_contracts_passed"]
        and intent_source_wir_guard_refs_present
        and intent_source_wir_event_refs_present
    )
    runtime_direct_intent_without_wir = False
    real_output_allowed = False
    runtime_execution_allowed = False
    memory_write_allowed = False
    authority_ready = bool(
        bundle.source_bundle_ready
        and operator_authority_verified
        and not runtime_direct_intent_without_wir
        and not real_output_allowed
        and not runtime_execution_allowed
        and not memory_write_allowed
    )
    return WirOutputIntentAuthority(
        authority_id=authority_id,
        source_bundle_id=bundle.bundle_id,
        wir_operator_id=operator_id,
        wir_event_id=event_id,
        wir_guard_id=guard_id,
        intent_object_id=intent_object_id,
        wir_state_structurally_valid=bool(verifier_result["wir_state_structurally_valid"]),
        wir_reference_closure_valid=bool(verifier_result["reference_closure_valid"]),
        wir_guard_contracts_passed=bool(verifier_result["guard_contracts_passed"]),
        intent_source_wir_guard_refs_present=intent_source_wir_guard_refs_present,
        intent_source_wir_event_refs_present=intent_source_wir_event_refs_present,
        operator_authority_verified=operator_authority_verified,
        runtime_direct_intent_without_wir=runtime_direct_intent_without_wir,
        real_output_allowed=real_output_allowed,
        runtime_execution_allowed=runtime_execution_allowed,
        memory_write_allowed=memory_write_allowed,
        authority_ready=authority_ready,
    )


def build_output_intent(
    *,
    bundle: OutputIntentSourceBundle,
    authority: WirOutputIntentAuthority,
    intent_id: str = "output_intent_13:intent",
    intent_payload_ref: str = "output_intent_13:payload_ref:shadow_readout_commit",
) -> OutputIntent:
    """Create the gated output intent without opening real output."""

    intent_source_is_wir_operator = bool(
        authority.authority_ready
        and authority.operator_authority_verified
        and bool(authority.wir_operator_id)
    )
    intent_payload_ref_only = bool(intent_payload_ref and bundle.all_intent_sources_payload_ref_only)
    output_intent_created_under_gate = bool(
        bundle.source_bundle_ready
        and authority.authority_ready
        and intent_source_is_wir_operator
        and intent_payload_ref_only
    )
    output_intent_created = output_intent_created_under_gate
    runtime_decision_finalized = False
    runtime_execution_started = False
    memory_write_performed = False
    feedback_controller_started = False
    real_output_created = False
    output_created = False
    corpus_loaded = False
    vector_connected = False
    frontend_started = False
    intent_ready = bool(
        output_intent_created_under_gate
        and output_intent_created
        and bundle.intent_source_is_frame
        and bundle.intent_source_is_shadow_readout
        and bundle.intent_source_is_feedback_shadow
        and intent_source_is_wir_operator
        and authority.intent_source_wir_guard_refs_present
        and authority.intent_source_wir_event_refs_present
        and authority.operator_authority_verified
        and not authority.runtime_direct_intent_without_wir
        and not runtime_decision_finalized
        and not runtime_execution_started
        and not memory_write_performed
        and not feedback_controller_started
        and not real_output_created
        and not output_created
        and not corpus_loaded
        and not vector_connected
        and not frontend_started
    )
    return OutputIntent(
        intent_id=intent_id,
        intent_kind=OUTPUT_INTENT_KIND_SHADOW_COMMIT if intent_ready else "",
        source_bundle_id=bundle.bundle_id,
        source_frame_id=bundle.source_frame_id,
        source_runtime_trace_id=bundle.source_runtime_trace_id,
        source_shadow_trace_id=bundle.source_shadow_trace_id,
        source_feedback_candidate_id=bundle.source_feedback_candidate_id,
        source_wir_authority_id=authority.authority_id,
        source_wir_operator_id=authority.wir_operator_id if intent_ready else "",
        source_wir_event_id=authority.wir_event_id if intent_ready else "",
        source_wir_guard_id=authority.wir_guard_id if intent_ready else "",
        intent_payload_ref=intent_payload_ref if intent_ready else "",
        intent_payload_ref_only=intent_payload_ref_only,
        output_intent_created_under_gate=output_intent_created_under_gate,
        output_intent_created=output_intent_created,
        intent_source_is_frame=bundle.intent_source_is_frame,
        intent_source_is_shadow_readout=bundle.intent_source_is_shadow_readout,
        intent_source_is_feedback_shadow=bundle.intent_source_is_feedback_shadow,
        intent_source_is_wir_operator=intent_source_is_wir_operator,
        intent_source_wir_guard_refs_present=authority.intent_source_wir_guard_refs_present,
        intent_source_wir_event_refs_present=authority.intent_source_wir_event_refs_present,
        operator_authority_verified=authority.operator_authority_verified,
        runtime_direct_intent_without_wir=authority.runtime_direct_intent_without_wir,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        memory_write_performed=memory_write_performed,
        feedback_controller_started=feedback_controller_started,
        real_output_created=real_output_created,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        intent_ready=intent_ready,
    )


def build_output_intent_gate_view(
    *,
    bundle: OutputIntentSourceBundle,
    authority: WirOutputIntentAuthority,
    intent: OutputIntent,
    feedback_view: FeedbackShadowView,
    view_id: str = "output_intent_13:view",
) -> OutputIntentGateView:
    """Build the 13.x view proving output intent remains side-effect-free."""

    intent_guard_trace_ready = bool(
        intent.intent_ready
        and authority.authority_ready
        and intent.source_wir_operator_id == authority.wir_operator_id
        and intent.source_wir_event_id == authority.wir_event_id
        and intent.source_wir_guard_id == authority.wir_guard_id
    )
    output_intent_gate_view_ready = bool(
        bundle.source_bundle_ready
        and authority.authority_ready
        and intent.intent_ready
        and intent_guard_trace_ready
        and intent.output_intent_created_under_gate
        and intent.output_intent_created
        and intent.intent_source_is_frame
        and intent.intent_source_is_shadow_readout
        and intent.intent_source_is_feedback_shadow
        and intent.intent_source_is_wir_operator
        and intent.intent_source_wir_guard_refs_present
        and intent.intent_source_wir_event_refs_present
        and intent.operator_authority_verified
        and not intent.runtime_direct_intent_without_wir
        and not bundle.scattered_runtime_read_used
        and not bundle.scattered_memory_read_used
        and not bundle.scattered_semantic_read_used
        and not bundle.scattered_output_read_used
        and not feedback_view.feedback_changes_current_runtime_candidate
        and not feedback_view.feedback_overrides_competition
        and not intent.runtime_decision_finalized
        and not intent.runtime_execution_started
        and not intent.memory_write_performed
        and not intent.feedback_controller_started
        and not intent.real_output_created
        and not intent.output_created
        and not intent.corpus_loaded
        and not intent.vector_connected
        and not intent.frontend_started
    )
    return OutputIntentGateView(
        view_id=view_id,
        source_bundle_id=bundle.bundle_id,
        source_authority_id=authority.authority_id,
        source_intent_id=intent.intent_id,
        source_frame_id=bundle.source_frame_id,
        source_runtime_trace_id=bundle.source_runtime_trace_id,
        source_shadow_trace_id=bundle.source_shadow_trace_id,
        source_feedback_candidate_id=bundle.source_feedback_candidate_id,
        source_percept_frame_10_close_ready=bundle.source_percept_frame_10_close_ready,
        source_output_readout_shadow_11_close_ready=bundle.source_output_readout_shadow_11_close_ready,
        source_output_readout_shadow_ready=bundle.source_output_readout_shadow_ready,
        source_feedback_shadow_12_close_ready=bundle.source_feedback_shadow_12_close_ready,
        source_feedback_shadow_ready=bundle.source_feedback_shadow_ready,
        output_intent_created_under_gate=intent.output_intent_created_under_gate,
        output_intent_created=intent.output_intent_created,
        intent_source_is_frame=intent.intent_source_is_frame,
        intent_source_is_shadow_readout=intent.intent_source_is_shadow_readout,
        intent_source_is_feedback_shadow=intent.intent_source_is_feedback_shadow,
        intent_source_is_wir_operator=intent.intent_source_is_wir_operator,
        intent_source_wir_guard_refs_present=intent.intent_source_wir_guard_refs_present,
        intent_source_wir_event_refs_present=intent.intent_source_wir_event_refs_present,
        operator_authority_verified=intent.operator_authority_verified,
        intent_guard_trace_ready=intent_guard_trace_ready,
        runtime_direct_intent_without_wir=intent.runtime_direct_intent_without_wir,
        scattered_runtime_read_used=bundle.scattered_runtime_read_used,
        scattered_memory_read_used=bundle.scattered_memory_read_used,
        scattered_semantic_read_used=bundle.scattered_semantic_read_used,
        scattered_output_read_used=bundle.scattered_output_read_used,
        feedback_changes_current_runtime_candidate=feedback_view.feedback_changes_current_runtime_candidate,
        feedback_overrides_competition=feedback_view.feedback_overrides_competition,
        runtime_decision_finalized=intent.runtime_decision_finalized,
        runtime_execution_started=intent.runtime_execution_started,
        memory_write_performed=intent.memory_write_performed,
        feedback_controller_started=intent.feedback_controller_started,
        real_output_created=intent.real_output_created,
        output_created=intent.output_created,
        corpus_loaded=intent.corpus_loaded,
        vector_connected=intent.vector_connected,
        frontend_started=intent.frontend_started,
        output_intent_gate_view_ready=output_intent_gate_view_ready,
    )


__all__ = [
    "OUTPUT_INTENT_GATE_13_CLOSE_SOURCE_VERSION",
    "OUTPUT_INTENT_GATE_13_CLOSE_VERSION",
    "OUTPUT_INTENT_KIND_SHADOW_COMMIT",
    "OutputIntent",
    "OutputIntentGateView",
    "OutputIntentSourceBundle",
    "WirOutputIntentAuthority",
    "build_output_intent",
    "build_output_intent_gate_view",
    "build_output_intent_source_bundle",
    "build_wir_output_intent_authority",
]
