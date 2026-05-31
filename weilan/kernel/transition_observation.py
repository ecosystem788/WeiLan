"""WeiLan kernel: read-only transition observation.

KERNEL-TRANSITION-OBSERVATION-1.4 turns a KernelStepResult into a compact,
machine-readable observation. It records transition evidence without copying the
full state payload and without participating in kernel dynamics.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.kernel.state import KernelStepResult


@dataclass(frozen=True)
class KernelCarrierDeltaObservation:
    """Small q/count delta readout for a committed step."""

    pre_total_q: float
    post_total_q: float
    q_conserved: bool
    active_carrier_count_before: int
    active_carrier_count_after: int
    carrier_count_delta: int
    q_delta: float


@dataclass(frozen=True)
class KernelEventObservation:
    """Event readout without full event payload duplication."""

    competition_committed: bool
    collapse_applied: bool
    regroup_applied: bool
    collapse_event_id: str = ""
    trace_keys: Tuple[str, ...] = ()
    regroup_event_id: str = ""
    regroup_candidate_keys: Tuple[str, ...] = ()
    old_holder_identity_not_continued: bool = True
    trace_not_direct_holder: bool = True
    next_competition_required: bool = True


@dataclass(frozen=True)
class KernelGuardObservation:
    """Guard readout for one observed step."""

    q_conserved: bool
    void_boundary_valid: bool
    old_holder_identity_not_continued: bool
    trace_not_direct_holder: bool
    operator_authority_used: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool


@dataclass(frozen=True)
class KernelTransitionObservation:
    """Compact transition identity and field-shape readout."""

    step_id: str
    step_index: int
    transition_id: str
    transition_mode: str
    action: str
    pre_holder_key: str
    post_holder_key: str
    dominance_before: float
    dominance_after: float
    entropy_before: float
    entropy_after: float


@dataclass(frozen=True)
class KernelStepObservation:
    """Read-only observation of a KernelStepResult."""

    step_id: str
    transition: KernelTransitionObservation
    carrier_delta: KernelCarrierDeltaObservation
    events: KernelEventObservation
    guards: KernelGuardObservation
    observation_is_read_only: bool = True
    observation_payload_ref_only: bool = True
    observation_mode: str = "kernel_step_transition_observation"


def _active_carrier_count(carriers: dict) -> int:
    return sum(1 for carrier in carriers.values() if getattr(carrier, "active", False))


def _active_total_q(carriers: dict) -> float:
    return sum(float(getattr(carrier, "q", 0.0)) for carrier in carriers.values() if getattr(carrier, "active", False))


def observe_kernel_step_transition(result: KernelStepResult) -> KernelStepObservation:
    """Create a compact read-only observation from a KernelStepResult."""

    transition_event = result.transition_event
    pre_state = result.pre_state
    post_state = result.post_state
    pre_field = result.competition_field
    post_field = post_state.last_competition_field

    pre_total_q = _active_total_q(pre_state.carriers)
    post_total_q = _active_total_q(post_state.carriers)
    q_conserved = bool(result.guard_summary.q_conserved and abs(pre_total_q - post_total_q) <= 1e-9)

    trace_keys: Tuple[str, ...] = ()
    collapse_event_id = ""
    if result.collapse_event:
        collapse_event_id = result.collapse_event.event_id
        trace_keys = tuple(result.collapse_event.released_trace_keys)

    regroup_event_id = ""
    regroup_candidate_keys: Tuple[str, ...] = ()
    next_competition_required = transition_event.competition_committed
    if result.regroup_event:
        regroup_event_id = result.regroup_event.event_id
        regroup_candidate_keys = tuple(result.regroup_event.regroup_candidate_keys)
        next_competition_required = bool(result.regroup_event.next_competition_required)

    carrier_delta = KernelCarrierDeltaObservation(
        pre_total_q=pre_total_q,
        post_total_q=post_total_q,
        q_conserved=q_conserved,
        active_carrier_count_before=_active_carrier_count(pre_state.carriers),
        active_carrier_count_after=_active_carrier_count(post_state.carriers),
        carrier_count_delta=_active_carrier_count(post_state.carriers) - _active_carrier_count(pre_state.carriers),
        q_delta=post_total_q - pre_total_q,
    )
    events = KernelEventObservation(
        competition_committed=transition_event.competition_committed,
        collapse_applied=transition_event.collapse_applied,
        regroup_applied=transition_event.regroup_applied,
        collapse_event_id=collapse_event_id,
        trace_keys=trace_keys,
        regroup_event_id=regroup_event_id,
        regroup_candidate_keys=regroup_candidate_keys,
        old_holder_identity_not_continued=result.guard_summary.old_holder_identity_not_continued,
        trace_not_direct_holder=result.guard_summary.trace_not_direct_holder,
        next_competition_required=next_competition_required,
    )
    guards = KernelGuardObservation(
        q_conserved=q_conserved,
        void_boundary_valid=result.guard_summary.void_boundary_valid,
        old_holder_identity_not_continued=result.guard_summary.old_holder_identity_not_continued,
        trace_not_direct_holder=result.guard_summary.trace_not_direct_holder,
        operator_authority_used=result.operator_authority_used,
        runtime_not_started=result.runtime_not_started,
        memory_not_written=result.memory_not_written,
        output_not_created=result.output_not_created,
        corpus_not_loaded=result.corpus_not_loaded,
        vector_not_connected=result.vector_not_connected,
        frontend_not_started=result.frontend_not_started,
    )
    transition = KernelTransitionObservation(
        step_id=result.step_id,
        step_index=transition_event.step_index,
        transition_id=transition_event.transition_id,
        transition_mode=transition_event.transition_mode,
        action=transition_event.action,
        pre_holder_key=transition_event.pre_holder_key,
        post_holder_key=transition_event.post_holder_key,
        dominance_before=pre_field.dominance_score if pre_field else 0.0,
        dominance_after=post_field.dominance_score if post_field else 0.0,
        entropy_before=pre_field.entropy_score if pre_field else 0.0,
        entropy_after=post_field.entropy_score if post_field else 0.0,
    )
    return KernelStepObservation(
        step_id=result.step_id,
        transition=transition,
        carrier_delta=carrier_delta,
        events=events,
        guards=guards,
        observation_is_read_only=True,
        observation_payload_ref_only=True,
        observation_mode="kernel_step_transition_observation",
    )


__all__ = [
    "KernelCarrierDeltaObservation",
    "KernelEventObservation",
    "KernelGuardObservation",
    "KernelStepObservation",
    "KernelTransitionObservation",
    "observe_kernel_step_transition",
]
