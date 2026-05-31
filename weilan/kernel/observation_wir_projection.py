"""WeiLan kernel: observation to WIR-compatible projection.

KERNEL-OBSERVATION-WIR-PROJECTION-1.5 projects KernelStepObservation into
WIR-compatible objects, relations, events, and guards. It does not rerun kernel
dynamics, copy full KernelState payload, write memory, or start runtime.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

from weilan.kernel.transition_observation import KernelStepObservation
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.relation import WirRelation
from weilan.wir.state import WirState

CURRENT_VERSION = "KERNEL-OBSERVATION-WIR-PROJECTION-1.5"
SOURCE_VERSION = "KERNEL-TRANSITION-OBSERVATION-1.4.close"


@dataclass(frozen=True)
class KernelObservationWirObject:
    """Typed wrapper for one projected WIR object."""

    wir_object: WirObject
    source_observation_ref: str
    payload_ref_only: bool = True


@dataclass(frozen=True)
class KernelObservationWirRelation:
    """Typed wrapper for one projected WIR relation."""

    wir_relation: WirRelation
    source_observation_ref: str
    payload_ref_only: bool = True


@dataclass(frozen=True)
class KernelObservationWirEvent:
    """Typed wrapper for one projected WIR event."""

    wir_event: WirEvent
    source_observation_ref: str
    payload_ref_only: bool = True


@dataclass(frozen=True)
class KernelObservationWirGuard:
    """Typed wrapper for one projected WIR guard."""

    wir_guard: WirGuard
    source_observation_ref: str
    payload_ref_only: bool = True


@dataclass(frozen=True)
class KernelObservationWirProjection:
    """Complete WIR-compatible projection of a KernelStepObservation."""

    current_version: str
    source_version: str
    observation_ref: str
    wir_state: WirState
    object_refs: Tuple[str, ...]
    relation_refs: Tuple[str, ...]
    event_refs: Tuple[str, ...]
    guard_refs: Tuple[str, ...]
    payload_ref_only: bool = True
    observation_not_mutated: bool = True
    kernel_state_not_copied: bool = True
    runtime_not_started: bool = True
    memory_not_written: bool = True
    output_not_created: bool = True
    corpus_not_loaded: bool = True
    vector_not_connected: bool = True
    frontend_not_started: bool = True
    projection_mode: str = "kernel_observation_to_wir_projection"


def _safe_ref(value: str) -> str:
    return str(value).replace(":", ".").replace("/", ".")


def _add_object(state: WirState, object_ref: str, wir_object: WirObject) -> None:
    state.objects[object_ref] = wir_object


def _add_relation(state: WirState, relation_ref: str, wir_relation: WirRelation) -> None:
    state.relations[relation_ref] = wir_relation


def _add_event(state: WirState, event_ref: str, wir_event: WirEvent) -> None:
    state.events[event_ref] = wir_event


def _add_guard(state: WirState, guard_ref: str, wir_guard: WirGuard) -> None:
    state.guards[guard_ref] = wir_guard


def project_kernel_observation_to_wir(
    observation: KernelStepObservation,
) -> KernelObservationWirProjection:
    """Project a KernelStepObservation into WIR-compatible structure."""

    state = WirState()
    step = observation.transition
    carrier_delta = observation.carrier_delta
    events = observation.events
    guards = observation.guards
    obs_ref = observation.step_id
    prefix = f"kernel.observation.{_safe_ref(observation.step_id)}"

    step_object_id = f"{prefix}.step"
    _add_object(
        state,
        step_object_id,
        WirObject(
            object_id=step_object_id,
            object_type="KernelStepObservation",
            identity=("kernel", "step_observation", observation.step_id),
            carrier_key="",
            q=carrier_delta.post_total_q,
            source=obs_ref,
            signature=(step.step_index, step.action, step.transition_mode),
        ),
    )

    delta_object_id = f"{prefix}.carrier_delta"
    _add_object(
        state,
        delta_object_id,
        WirObject(
            object_id=delta_object_id,
            object_type="KernelCarrierDeltaObservation",
            identity=("kernel", "carrier_delta", observation.step_id),
            carrier_key="",
            q=abs(carrier_delta.q_delta),
            source=obs_ref,
            signature=(
                carrier_delta.active_carrier_count_before,
                carrier_delta.active_carrier_count_after,
                carrier_delta.q_conserved,
            ),
        ),
    )

    pre_holder_object_id = ""
    if step.pre_holder_key:
        pre_holder_object_id = f"{prefix}.pre_holder.{_safe_ref(step.pre_holder_key)}"
        _add_object(
            state,
            pre_holder_object_id,
            WirObject(
                object_id=pre_holder_object_id,
                object_type="KernelPreHolderRef",
                identity=("kernel", "pre_holder", step.pre_holder_key, step.step_index),
                carrier_key=step.pre_holder_key,
                q=step.dominance_before,
                source=obs_ref,
                signature=("pre_holder", step.transition_mode),
            ),
        )

    post_holder_object_id = ""
    if step.post_holder_key:
        post_holder_object_id = f"{prefix}.post_holder.{_safe_ref(step.post_holder_key)}"
        _add_object(
            state,
            post_holder_object_id,
            WirObject(
                object_id=post_holder_object_id,
                object_type="KernelPostHolderRef",
                identity=("kernel", "post_holder", step.post_holder_key, step.step_index),
                carrier_key=step.post_holder_key,
                q=step.dominance_after,
                source=obs_ref,
                signature=("post_holder", step.action),
            ),
        )

    if pre_holder_object_id and post_holder_object_id:
        relation_id = f"{prefix}.holder_transition"
        _add_relation(
            state,
            relation_id,
            WirRelation(
                relation_id=relation_id,
                relation_type="holder_transition_observed",
                source_object_id=pre_holder_object_id,
                target_object_id=post_holder_object_id,
                strength=step.dominance_after,
                evidence=(step.transition_id, step.action),
            ),
        )

    step_delta_relation_id = f"{prefix}.step_has_carrier_delta"
    _add_relation(
        state,
        step_delta_relation_id,
        WirRelation(
            relation_id=step_delta_relation_id,
            relation_type="step_has_carrier_delta",
            source_object_id=step_object_id,
            target_object_id=delta_object_id,
            strength=carrier_delta.post_total_q,
            evidence=(carrier_delta.q_conserved, carrier_delta.carrier_count_delta),
        ),
    )

    transition_event_id = f"{prefix}.event.transition"
    _add_event(
        state,
        transition_event_id,
        WirEvent(
            event_id=transition_event_id,
            event_type=step.action,
            source_operator="kernel.run_step",
            input_refs=tuple(ref for ref in (pre_holder_object_id, delta_object_id) if ref),
            output_refs=tuple(ref for ref in (post_holder_object_id,) if ref),
            step_index=step.step_index,
        ),
    )

    if events.competition_committed:
        competition_event_id = f"{prefix}.event.competition_committed"
        _add_event(
            state,
            competition_event_id,
            WirEvent(
                event_id=competition_event_id,
                event_type="competition_committed_observed",
                source_operator="kernel.compete",
                input_refs=(step_object_id,),
                output_refs=tuple(ref for ref in (post_holder_object_id,) if ref),
                step_index=step.step_index,
            ),
        )

    collapse_object_id = ""
    if events.collapse_event_id:
        collapse_object_id = f"{prefix}.collapse.{_safe_ref(events.collapse_event_id)}"
        _add_object(
            state,
            collapse_object_id,
            WirObject(
                object_id=collapse_object_id,
                object_type="KernelCollapseEventRef",
                identity=("kernel", "collapse_event", events.collapse_event_id),
                carrier_key=step.pre_holder_key,
                q=carrier_delta.post_total_q,
                source=obs_ref,
                signature=(events.old_holder_identity_not_continued, events.trace_not_direct_holder),
            ),
        )
        _add_event(
            state,
            f"{prefix}.event.collapse_applied",
            WirEvent(
                event_id=f"{prefix}.event.collapse_applied",
                event_type="collapse_applied_observed",
                source_operator="kernel.collapse_regroup_path",
                input_refs=(pre_holder_object_id,) if pre_holder_object_id else (),
                output_refs=(collapse_object_id,),
                step_index=step.step_index,
            ),
        )

    trace_object_ids = []
    for trace_key in events.trace_keys:
        trace_object_id = f"{prefix}.trace.{_safe_ref(trace_key)}"
        trace_object_ids.append(trace_object_id)
        _add_object(
            state,
            trace_object_id,
            WirObject(
                object_id=trace_object_id,
                object_type="KernelTraceRef",
                identity=("kernel", "trace", trace_key),
                carrier_key="",
                q=0.0,
                source=obs_ref,
                signature=("weak_trace", events.trace_not_direct_holder),
            ),
        )
        if collapse_object_id:
            relation_id = f"{collapse_object_id}.emits.{trace_object_id}"
            _add_relation(
                state,
                relation_id,
                WirRelation(
                    relation_id=relation_id,
                    relation_type="collapse_emits_trace",
                    source_object_id=collapse_object_id,
                    target_object_id=trace_object_id,
                    strength=1.0,
                    evidence=(events.collapse_event_id, trace_key),
                ),
            )

    regroup_object_id = ""
    if events.regroup_event_id:
        regroup_object_id = f"{prefix}.regroup.{_safe_ref(events.regroup_event_id)}"
        _add_object(
            state,
            regroup_object_id,
            WirObject(
                object_id=regroup_object_id,
                object_type="KernelRegroupEventRef",
                identity=("kernel", "regroup_event", events.regroup_event_id),
                carrier_key="",
                q=carrier_delta.post_total_q,
                source=obs_ref,
                signature=(events.next_competition_required, events.regroup_candidate_keys),
            ),
        )
        _add_event(
            state,
            f"{prefix}.event.regroup_applied",
            WirEvent(
                event_id=f"{prefix}.event.regroup_applied",
                event_type="regroup_applied_observed",
                source_operator="kernel.collapse_regroup_path",
                input_refs=tuple(trace_object_ids),
                output_refs=(regroup_object_id,),
                step_index=step.step_index,
            ),
        )
        for trace_object_id in trace_object_ids:
            relation_id = f"{trace_object_id}.seeds.{regroup_object_id}"
            _add_relation(
                state,
                relation_id,
                WirRelation(
                    relation_id=relation_id,
                    relation_type="trace_seeds_regroup",
                    source_object_id=trace_object_id,
                    target_object_id=regroup_object_id,
                    strength=1.0,
                    evidence=(events.regroup_event_id,),
                ),
            )

    for candidate_key in events.regroup_candidate_keys:
        candidate_object_id = f"{prefix}.regroup_candidate.{_safe_ref(candidate_key)}"
        _add_object(
            state,
            candidate_object_id,
            WirObject(
                object_id=candidate_object_id,
                object_type="KernelRegroupCandidateRef",
                identity=("kernel", "regroup_candidate", candidate_key),
                carrier_key=candidate_key,
                q=0.0,
                source=obs_ref,
                signature=("source_lineage_only", "next_competition_candidate"),
            ),
        )
        if regroup_object_id:
            relation_id = f"{regroup_object_id}.creates.{candidate_object_id}"
            _add_relation(
                state,
                relation_id,
                WirRelation(
                    relation_id=relation_id,
                    relation_type="regroup_creates_candidate",
                    source_object_id=regroup_object_id,
                    target_object_id=candidate_object_id,
                    strength=1.0,
                    evidence=(candidate_key,),
                ),
            )

    if events.next_competition_required and regroup_object_id:
        next_object_id = f"{prefix}.next_competition"
        _add_object(
            state,
            next_object_id,
            WirObject(
                object_id=next_object_id,
                object_type="KernelNextCompetitionRef",
                identity=("kernel", "next_competition", observation.step_id),
                carrier_key=step.post_holder_key,
                q=step.dominance_after,
                source=obs_ref,
                signature=("opened", events.next_competition_required),
            ),
        )
        relation_id = f"{regroup_object_id}.opens.{next_object_id}"
        _add_relation(
            state,
            relation_id,
            WirRelation(
                relation_id=relation_id,
                relation_type="regroup_opens_next_competition",
                source_object_id=regroup_object_id,
                target_object_id=next_object_id,
                strength=step.dominance_after,
                evidence=(step.post_holder_key, step.entropy_after),
            ),
        )

    guard_specs = {
        "q_conserved": guards.q_conserved,
        "observation_read_only": observation.observation_is_read_only,
        "payload_ref_only": observation.observation_payload_ref_only,
        "old_holder_identity_not_continued": guards.old_holder_identity_not_continued,
        "trace_not_direct_holder": guards.trace_not_direct_holder,
        "operator_authority_used": guards.operator_authority_used,
        "runtime_not_started": guards.runtime_not_started,
        "memory_not_written": guards.memory_not_written,
        "output_not_created": guards.output_not_created,
        "corpus_not_loaded": guards.corpus_not_loaded,
        "vector_not_connected": guards.vector_not_connected,
        "frontend_not_started": guards.frontend_not_started,
    }
    for guard_name, passed in guard_specs.items():
        guard_id = f"{prefix}.guard.{guard_name}"
        _add_guard(
            state,
            guard_id,
            WirGuard(
                guard_id=guard_id,
                guard_type=f"kernel_observation_{guard_name}",
                expected=f"kernel observation projection preserves {guard_name}",
                passed=bool(passed),
            ),
        )

    return KernelObservationWirProjection(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        observation_ref=obs_ref,
        wir_state=state,
        object_refs=tuple(sorted(state.objects.keys())),
        relation_refs=tuple(sorted(state.relations.keys())),
        event_refs=tuple(sorted(state.events.keys())),
        guard_refs=tuple(sorted(state.guards.keys())),
        payload_ref_only=True,
        observation_not_mutated=True,
        kernel_state_not_copied=True,
        runtime_not_started=guards.runtime_not_started,
        memory_not_written=guards.memory_not_written,
        output_not_created=guards.output_not_created,
        corpus_not_loaded=guards.corpus_not_loaded,
        vector_not_connected=guards.vector_not_connected,
        frontend_not_started=guards.frontend_not_started,
        projection_mode="kernel_observation_to_wir_projection",
    )


__all__ = [
    "CURRENT_VERSION",
    "SOURCE_VERSION",
    "KernelObservationWirEvent",
    "KernelObservationWirGuard",
    "KernelObservationWirObject",
    "KernelObservationWirProjection",
    "KernelObservationWirRelation",
    "project_kernel_observation_to_wir",
]
