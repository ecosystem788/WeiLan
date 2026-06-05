"""WeiLan gated real output layer.

REAL-OUTPUT-GATE-14.close opens the first real output artifact from a verified
WIR-authorized OutputIntent. It does not start runtime execution, write memory,
start feedback control, or connect corpus/vector/frontend/scale machinery.
"""

from dataclasses import dataclass

from weilan.output.intent_gate import OutputIntent, OutputIntentGateView

REAL_OUTPUT_GATE_14_CLOSE_VERSION = "REAL-OUTPUT-GATE-14.close"
REAL_OUTPUT_GATE_14_CLOSE_SOURCE_VERSION = "RUNTIME-DECISION-OUTPUT-INTENT-GATE-13.close"
REAL_OUTPUT_SURFACE_KIND_CONTROLLED_ARTIFACT = "controlled_internal_real_output_artifact"


@dataclass(frozen=True)
class RealOutputSourceBundle:
    """Verified output intent evidence narrowed for real output creation."""

    bundle_id: str
    source_intent_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_shadow_trace_id: str
    source_feedback_candidate_id: str
    source_wir_authority_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    source_percept_frame_10_close_ready: bool
    source_output_readout_shadow_11_close_ready: bool
    source_output_readout_shadow_ready: bool
    source_feedback_shadow_12_close_ready: bool
    source_feedback_shadow_ready: bool
    source_runtime_decision_output_intent_gate_ready: bool
    output_intent_ready: bool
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
    source_bundle_ready: bool


@dataclass(frozen=True)
class RealOutputGuard:
    """Guard real output against bare runtime output and external scale entry."""

    guard_id: str
    source_bundle_id: str
    source_intent_id: str
    source_runtime_decision_output_intent_gate_ready: bool
    output_intent_ready: bool
    real_output_allowed: bool
    output_source_is_wir_authorized_intent: bool
    runtime_direct_output_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    feedback_controller_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    scale_reentry_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RealOutputArtifact:
    """First real output artifact created under a verified output intent."""

    output_id: str
    output_surface_kind: str
    source_bundle_id: str
    source_guard_id: str
    source_intent_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_shadow_trace_id: str
    source_feedback_candidate_id: str
    source_wir_authority_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    output_payload_ref: str
    output_payload_ref_only: bool
    real_output_created_under_gate: bool
    real_output_created: bool
    output_created: bool
    real_output_source_is_wir_authorized_intent: bool
    runtime_direct_output_without_intent: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    feedback_controller_started: bool
    feedback_captured: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    scale_reentry_started: bool
    artifact_ready: bool


@dataclass(frozen=True)
class RealOutputGateView:
    """View proving 14.x opens only a gated real output artifact."""

    view_id: str
    source_bundle_id: str
    source_guard_id: str
    source_output_id: str
    source_intent_id: str
    source_frame_id: str
    source_runtime_trace_id: str
    source_shadow_trace_id: str
    source_feedback_candidate_id: str
    source_wir_authority_id: str
    source_wir_operator_id: str
    source_wir_event_id: str
    source_wir_guard_id: str
    source_percept_frame_10_close_ready: bool
    source_output_readout_shadow_11_close_ready: bool
    source_output_readout_shadow_ready: bool
    source_feedback_shadow_12_close_ready: bool
    source_feedback_shadow_ready: bool
    source_runtime_decision_output_intent_gate_ready: bool
    output_intent_ready: bool
    frame_guard_trace_ready: bool
    real_output_source_is_wir_authorized_intent: bool
    real_output_created_under_gate: bool
    real_output_created: bool
    output_created: bool
    runtime_direct_output_without_intent: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    feedback_controller_started: bool
    feedback_captured: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    scale_reentry_started: bool
    real_output_gate_view_ready: bool = True


def build_real_output_source_bundle(
    *,
    source_runtime_decision_output_intent_gate_ready: bool,
    intent: OutputIntent,
    intent_view: OutputIntentGateView,
    bundle_id: str = "real_output_14:source_bundle",
) -> RealOutputSourceBundle:
    """Collect only verified 13.x output intent evidence for real output."""

    output_intent_ready = bool(
        source_runtime_decision_output_intent_gate_ready
        and intent.intent_ready
        and intent_view.output_intent_gate_view_ready
        and intent.output_intent_created_under_gate
        and intent.output_intent_created
        and intent.source_bundle_id == intent_view.source_bundle_id
        and intent.intent_id == intent_view.source_intent_id
    )
    source_bundle_ready = bool(
        output_intent_ready
        and intent_view.source_percept_frame_10_close_ready
        and intent_view.source_output_readout_shadow_11_close_ready
        and intent_view.source_output_readout_shadow_ready
        and intent_view.source_feedback_shadow_12_close_ready
        and intent_view.source_feedback_shadow_ready
        and intent_view.intent_source_is_frame
        and intent_view.intent_source_is_shadow_readout
        and intent_view.intent_source_is_feedback_shadow
        and intent_view.intent_source_is_wir_operator
        and intent_view.intent_source_wir_guard_refs_present
        and intent_view.intent_source_wir_event_refs_present
        and intent_view.operator_authority_verified
        and intent_view.intent_guard_trace_ready
        and not intent_view.runtime_direct_intent_without_wir
        and not intent_view.runtime_decision_finalized
        and not intent_view.runtime_execution_started
        and not intent_view.memory_write_performed
        and not intent_view.feedback_controller_started
        and not intent_view.real_output_created
        and not intent_view.output_created
        and not intent_view.corpus_loaded
        and not intent_view.vector_connected
        and not intent_view.frontend_started
    )
    return RealOutputSourceBundle(
        bundle_id=bundle_id,
        source_intent_id=intent.intent_id,
        source_frame_id=intent.source_frame_id,
        source_runtime_trace_id=intent.source_runtime_trace_id,
        source_shadow_trace_id=intent.source_shadow_trace_id,
        source_feedback_candidate_id=intent.source_feedback_candidate_id,
        source_wir_authority_id=intent.source_wir_authority_id,
        source_wir_operator_id=intent.source_wir_operator_id,
        source_wir_event_id=intent.source_wir_event_id,
        source_wir_guard_id=intent.source_wir_guard_id,
        source_percept_frame_10_close_ready=intent_view.source_percept_frame_10_close_ready,
        source_output_readout_shadow_11_close_ready=intent_view.source_output_readout_shadow_11_close_ready,
        source_output_readout_shadow_ready=intent_view.source_output_readout_shadow_ready,
        source_feedback_shadow_12_close_ready=intent_view.source_feedback_shadow_12_close_ready,
        source_feedback_shadow_ready=intent_view.source_feedback_shadow_ready,
        source_runtime_decision_output_intent_gate_ready=source_runtime_decision_output_intent_gate_ready,
        output_intent_ready=output_intent_ready,
        output_intent_created_under_gate=intent.output_intent_created_under_gate,
        output_intent_created=intent.output_intent_created,
        intent_source_is_frame=intent.intent_source_is_frame,
        intent_source_is_shadow_readout=intent.intent_source_is_shadow_readout,
        intent_source_is_feedback_shadow=intent.intent_source_is_feedback_shadow,
        intent_source_is_wir_operator=intent.intent_source_is_wir_operator,
        intent_source_wir_guard_refs_present=intent.intent_source_wir_guard_refs_present,
        intent_source_wir_event_refs_present=intent.intent_source_wir_event_refs_present,
        operator_authority_verified=intent.operator_authority_verified,
        intent_guard_trace_ready=intent_view.intent_guard_trace_ready,
        source_bundle_ready=source_bundle_ready,
    )


def build_real_output_guard(
    *,
    bundle: RealOutputSourceBundle,
    guard_id: str = "real_output_14:guard:intent_only",
) -> RealOutputGuard:
    """Allow real output only from the verified WIR-authorized intent."""

    output_source_is_wir_authorized_intent = bool(
        bundle.source_bundle_ready
        and bundle.output_intent_ready
        and bundle.intent_source_is_wir_operator
        and bundle.intent_source_wir_guard_refs_present
        and bundle.intent_source_wir_event_refs_present
        and bundle.operator_authority_verified
        and bundle.intent_guard_trace_ready
    )
    real_output_allowed = bool(output_source_is_wir_authorized_intent)
    guard_passed = bool(real_output_allowed)
    return RealOutputGuard(
        guard_id=guard_id,
        source_bundle_id=bundle.bundle_id,
        source_intent_id=bundle.source_intent_id,
        source_runtime_decision_output_intent_gate_ready=bundle.source_runtime_decision_output_intent_gate_ready,
        output_intent_ready=bundle.output_intent_ready,
        real_output_allowed=real_output_allowed,
        output_source_is_wir_authorized_intent=output_source_is_wir_authorized_intent,
        runtime_direct_output_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        feedback_controller_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        scale_reentry_allowed=False,
        guard_passed=guard_passed,
    )


def build_real_output_artifact(
    *,
    bundle: RealOutputSourceBundle,
    guard: RealOutputGuard,
    output_id: str = "real_output_14:artifact",
    output_payload_ref: str = "real_output_14:payload_ref:from_wir_authorized_intent",
) -> RealOutputArtifact:
    """Create the first gated real output artifact without opening execution."""

    output_payload_ref_only = bool(output_payload_ref)
    real_output_created_under_gate = bool(
        bundle.source_bundle_ready
        and guard.guard_passed
        and guard.real_output_allowed
        and guard.output_source_is_wir_authorized_intent
        and output_payload_ref_only
    )
    real_output_created = real_output_created_under_gate
    output_created = real_output_created_under_gate
    runtime_direct_output_without_intent = False
    runtime_decision_finalized = False
    runtime_execution_started = False
    memory_write_performed = False
    feedback_controller_started = False
    feedback_captured = False
    corpus_loaded = False
    vector_connected = False
    frontend_started = False
    scale_reentry_started = False
    artifact_ready = bool(
        real_output_created_under_gate
        and real_output_created
        and output_created
        and guard.output_source_is_wir_authorized_intent
        and not runtime_direct_output_without_intent
        and not runtime_decision_finalized
        and not runtime_execution_started
        and not memory_write_performed
        and not feedback_controller_started
        and not feedback_captured
        and not corpus_loaded
        and not vector_connected
        and not frontend_started
        and not scale_reentry_started
    )
    return RealOutputArtifact(
        output_id=output_id,
        output_surface_kind=REAL_OUTPUT_SURFACE_KIND_CONTROLLED_ARTIFACT if artifact_ready else "",
        source_bundle_id=bundle.bundle_id,
        source_guard_id=guard.guard_id,
        source_intent_id=bundle.source_intent_id,
        source_frame_id=bundle.source_frame_id,
        source_runtime_trace_id=bundle.source_runtime_trace_id,
        source_shadow_trace_id=bundle.source_shadow_trace_id,
        source_feedback_candidate_id=bundle.source_feedback_candidate_id,
        source_wir_authority_id=bundle.source_wir_authority_id,
        source_wir_operator_id=bundle.source_wir_operator_id,
        source_wir_event_id=bundle.source_wir_event_id,
        source_wir_guard_id=bundle.source_wir_guard_id,
        output_payload_ref=output_payload_ref if artifact_ready else "",
        output_payload_ref_only=output_payload_ref_only,
        real_output_created_under_gate=real_output_created_under_gate,
        real_output_created=real_output_created,
        output_created=output_created,
        real_output_source_is_wir_authorized_intent=guard.output_source_is_wir_authorized_intent,
        runtime_direct_output_without_intent=runtime_direct_output_without_intent,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        memory_write_performed=memory_write_performed,
        feedback_controller_started=feedback_controller_started,
        feedback_captured=feedback_captured,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        scale_reentry_started=scale_reentry_started,
        artifact_ready=artifact_ready,
    )


def build_real_output_gate_view(
    *,
    bundle: RealOutputSourceBundle,
    guard: RealOutputGuard,
    artifact: RealOutputArtifact,
    view_id: str = "real_output_14:view",
) -> RealOutputGateView:
    """Build the 14.x view proving real output is intent-gated only."""

    frame_guard_trace_ready = bool(
        bundle.source_bundle_ready
        and guard.guard_passed
        and artifact.artifact_ready
        and artifact.source_intent_id == bundle.source_intent_id
        and artifact.source_wir_operator_id == bundle.source_wir_operator_id
        and artifact.source_wir_event_id == bundle.source_wir_event_id
        and artifact.source_wir_guard_id == bundle.source_wir_guard_id
        and artifact.source_guard_id == guard.guard_id
    )
    real_output_gate_view_ready = bool(
        frame_guard_trace_ready
        and artifact.real_output_source_is_wir_authorized_intent
        and artifact.real_output_created_under_gate
        and artifact.real_output_created
        and artifact.output_created
        and not artifact.runtime_direct_output_without_intent
        and not artifact.runtime_decision_finalized
        and not artifact.runtime_execution_started
        and not artifact.memory_write_performed
        and not artifact.feedback_controller_started
        and not artifact.feedback_captured
        and not artifact.corpus_loaded
        and not artifact.vector_connected
        and not artifact.frontend_started
        and not artifact.scale_reentry_started
    )
    return RealOutputGateView(
        view_id=view_id,
        source_bundle_id=bundle.bundle_id,
        source_guard_id=guard.guard_id,
        source_output_id=artifact.output_id,
        source_intent_id=bundle.source_intent_id,
        source_frame_id=bundle.source_frame_id,
        source_runtime_trace_id=bundle.source_runtime_trace_id,
        source_shadow_trace_id=bundle.source_shadow_trace_id,
        source_feedback_candidate_id=bundle.source_feedback_candidate_id,
        source_wir_authority_id=bundle.source_wir_authority_id,
        source_wir_operator_id=bundle.source_wir_operator_id,
        source_wir_event_id=bundle.source_wir_event_id,
        source_wir_guard_id=bundle.source_wir_guard_id,
        source_percept_frame_10_close_ready=bundle.source_percept_frame_10_close_ready,
        source_output_readout_shadow_11_close_ready=bundle.source_output_readout_shadow_11_close_ready,
        source_output_readout_shadow_ready=bundle.source_output_readout_shadow_ready,
        source_feedback_shadow_12_close_ready=bundle.source_feedback_shadow_12_close_ready,
        source_feedback_shadow_ready=bundle.source_feedback_shadow_ready,
        source_runtime_decision_output_intent_gate_ready=bundle.source_runtime_decision_output_intent_gate_ready,
        output_intent_ready=bundle.output_intent_ready,
        frame_guard_trace_ready=frame_guard_trace_ready,
        real_output_source_is_wir_authorized_intent=artifact.real_output_source_is_wir_authorized_intent,
        real_output_created_under_gate=artifact.real_output_created_under_gate,
        real_output_created=artifact.real_output_created,
        output_created=artifact.output_created,
        runtime_direct_output_without_intent=artifact.runtime_direct_output_without_intent,
        runtime_decision_finalized=artifact.runtime_decision_finalized,
        runtime_execution_started=artifact.runtime_execution_started,
        memory_write_performed=artifact.memory_write_performed,
        feedback_controller_started=artifact.feedback_controller_started,
        feedback_captured=artifact.feedback_captured,
        corpus_loaded=artifact.corpus_loaded,
        vector_connected=artifact.vector_connected,
        frontend_started=artifact.frontend_started,
        scale_reentry_started=artifact.scale_reentry_started,
        real_output_gate_view_ready=real_output_gate_view_ready,
    )


__all__ = [
    "REAL_OUTPUT_GATE_14_CLOSE_SOURCE_VERSION",
    "REAL_OUTPUT_GATE_14_CLOSE_VERSION",
    "REAL_OUTPUT_SURFACE_KIND_CONTROLLED_ARTIFACT",
    "RealOutputArtifact",
    "RealOutputGateView",
    "RealOutputGuard",
    "RealOutputSourceBundle",
    "build_real_output_artifact",
    "build_real_output_gate_view",
    "build_real_output_guard",
    "build_real_output_source_bundle",
]
