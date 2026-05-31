"""WeiLan kernel: observation WIR projection verifier.

KERNEL-OBSERVATION-WIR-VERIFIER-1.6 verifies that a KernelObservationWirProjection
is structurally closed and safe to hand off. It does not create new projection
logic, start runtime, write memory, or execute WIR.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.kernel.observation_wir_projection import KernelObservationWirProjection

CURRENT_VERSION = "KERNEL-OBSERVATION-WIR-VERIFIER-1.6"
SOURCE_VERSION = "KERNEL-OBSERVATION-WIR-PROJECTION-1.5.close"


@dataclass(frozen=True)
class KernelObservationWirVerification:
    """Verification result for a kernel observation WIR projection."""

    current_version: str
    source_version: str
    projection_ref: str
    projection_input_loaded: bool
    wir_projection_verified: bool
    object_refs_closed: bool
    relation_refs_closed: bool
    event_refs_closed: bool
    guard_refs_closed: bool
    no_dangling_refs: bool
    required_object_types_present: bool
    required_relation_types_present: bool
    required_event_types_present: bool
    required_guard_types_present: bool
    collapse_trace_regroup_chain_verified: bool
    q_conservation_verified: bool
    operator_authority_verified: bool
    payload_ref_only_verified: bool
    kernel_state_not_copied_verified: bool
    observation_not_mutated_verified: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    dangling_relation_refs: Tuple[str, ...] = ()
    dangling_event_refs: Tuple[str, ...] = ()


def _relation_ref_errors(projection: KernelObservationWirProjection) -> Tuple[str, ...]:
    object_refs = set(projection.wir_state.objects.keys())
    errors = []
    for relation_id, relation in projection.wir_state.relations.items():
        if relation.source_object_id not in object_refs:
            errors.append(f"{relation_id}:source:{relation.source_object_id}")
        if relation.target_object_id not in object_refs:
            errors.append(f"{relation_id}:target:{relation.target_object_id}")
    return tuple(errors)


def _event_ref_errors(projection: KernelObservationWirProjection) -> Tuple[str, ...]:
    object_refs = set(projection.wir_state.objects.keys())
    errors = []
    for event_id, event in projection.wir_state.events.items():
        for ref in event.input_refs:
            if ref not in object_refs:
                errors.append(f"{event_id}:input:{ref}")
        for ref in event.output_refs:
            if ref not in object_refs:
                errors.append(f"{event_id}:output:{ref}")
    return tuple(errors)


def verify_kernel_observation_wir_projection(
    projection: KernelObservationWirProjection,
) -> KernelObservationWirVerification:
    """Verify structural consistency of a kernel observation WIR projection."""

    state = projection.wir_state
    object_types = {item.object_type for item in state.objects.values()}
    relation_types = {item.relation_type for item in state.relations.values()}
    event_types = {item.event_type for item in state.events.values()}
    guard_types = {item.guard_type for item in state.guards.values()}

    projection_input_loaded = bool(projection and projection.observation_ref)
    object_refs_closed = set(projection.object_refs) == set(state.objects.keys()) and bool(state.objects)
    relation_refs_closed = set(projection.relation_refs) == set(state.relations.keys()) and bool(state.relations)
    event_refs_closed = set(projection.event_refs) == set(state.events.keys()) and bool(state.events)
    guard_refs_closed = set(projection.guard_refs) == set(state.guards.keys()) and bool(state.guards)

    dangling_relation_refs = _relation_ref_errors(projection)
    dangling_event_refs = _event_ref_errors(projection)
    no_dangling_refs = not dangling_relation_refs and not dangling_event_refs

    required_object_types_present = {
        "KernelStepObservation",
        "KernelCarrierDeltaObservation",
        "KernelPreHolderRef",
        "KernelPostHolderRef",
        "KernelCollapseEventRef",
        "KernelTraceRef",
        "KernelRegroupEventRef",
        "KernelRegroupCandidateRef",
        "KernelNextCompetitionRef",
    }.issubset(object_types)

    required_relation_types_present = {
        "holder_transition_observed",
        "step_has_carrier_delta",
        "collapse_emits_trace",
        "trace_seeds_regroup",
        "regroup_creates_candidate",
        "regroup_opens_next_competition",
    }.issubset(relation_types)

    required_event_types_present = {
        "competition_committed_observed",
        "collapse_applied_observed",
        "regroup_applied_observed",
    }.issubset(event_types)

    required_guard_types_present = {
        "kernel_observation_q_conserved",
        "kernel_observation_observation_read_only",
        "kernel_observation_payload_ref_only",
        "kernel_observation_old_holder_identity_not_continued",
        "kernel_observation_trace_not_direct_holder",
        "kernel_observation_operator_authority_used",
        "kernel_observation_runtime_not_started",
        "kernel_observation_memory_not_written",
    }.issubset(guard_types)

    collapse_trace_regroup_chain_verified = bool(
        "collapse_emits_trace" in relation_types
        and "trace_seeds_regroup" in relation_types
        and "regroup_opens_next_competition" in relation_types
        and "KernelCollapseEventRef" in object_types
        and "KernelTraceRef" in object_types
        and "KernelRegroupEventRef" in object_types
    )

    def _guard_passed(guard_type: str) -> bool:
        return any(guard.guard_type == guard_type and guard.passed for guard in state.guards.values())

    q_conservation_verified = _guard_passed("kernel_observation_q_conserved")
    operator_authority_verified = _guard_passed("kernel_observation_operator_authority_used")
    payload_ref_only_verified = bool(
        projection.payload_ref_only
        and _guard_passed("kernel_observation_payload_ref_only")
    )
    kernel_state_not_copied_verified = bool(
        projection.kernel_state_not_copied
        and not hasattr(projection, "pre_state")
        and not hasattr(projection, "post_state")
        and not hasattr(projection, "authority_readout")
    )
    observation_not_mutated_verified = bool(
        projection.observation_not_mutated
        and _guard_passed("kernel_observation_observation_read_only")
    )

    runtime_not_started = bool(projection.runtime_not_started and _guard_passed("kernel_observation_runtime_not_started"))
    memory_not_written = bool(projection.memory_not_written and _guard_passed("kernel_observation_memory_not_written"))
    output_not_created = bool(projection.output_not_created and _guard_passed("kernel_observation_output_not_created"))
    corpus_not_loaded = bool(projection.corpus_not_loaded and _guard_passed("kernel_observation_corpus_not_loaded"))
    vector_not_connected = bool(projection.vector_not_connected and _guard_passed("kernel_observation_vector_not_connected"))
    frontend_not_started = bool(projection.frontend_not_started and _guard_passed("kernel_observation_frontend_not_started"))

    wir_projection_verified = all((
        projection_input_loaded,
        object_refs_closed,
        relation_refs_closed,
        event_refs_closed,
        guard_refs_closed,
        no_dangling_refs,
        required_object_types_present,
        required_relation_types_present,
        required_event_types_present,
        required_guard_types_present,
        collapse_trace_regroup_chain_verified,
        q_conservation_verified,
        operator_authority_verified,
        payload_ref_only_verified,
        kernel_state_not_copied_verified,
        observation_not_mutated_verified,
        runtime_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return KernelObservationWirVerification(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        projection_ref=projection.observation_ref,
        projection_input_loaded=projection_input_loaded,
        wir_projection_verified=wir_projection_verified,
        object_refs_closed=object_refs_closed,
        relation_refs_closed=relation_refs_closed,
        event_refs_closed=event_refs_closed,
        guard_refs_closed=guard_refs_closed,
        no_dangling_refs=no_dangling_refs,
        required_object_types_present=required_object_types_present,
        required_relation_types_present=required_relation_types_present,
        required_event_types_present=required_event_types_present,
        required_guard_types_present=required_guard_types_present,
        collapse_trace_regroup_chain_verified=collapse_trace_regroup_chain_verified,
        q_conservation_verified=q_conservation_verified,
        operator_authority_verified=operator_authority_verified,
        payload_ref_only_verified=payload_ref_only_verified,
        kernel_state_not_copied_verified=kernel_state_not_copied_verified,
        observation_not_mutated_verified=observation_not_mutated_verified,
        runtime_not_started=runtime_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        dangling_relation_refs=dangling_relation_refs,
        dangling_event_refs=dangling_event_refs,
    )


__all__ = [
    "CURRENT_VERSION",
    "SOURCE_VERSION",
    "KernelObservationWirVerification",
    "verify_kernel_observation_wir_projection",
]
