"""WeiLan kernel: verified WIR handoff envelope.

KERNEL-VERIFIED-WIR-HANDOFF-1.7 packages a verified kernel observation WIR
projection into a compact handoff envelope for future runtime, memory, or WIR
consumers. It preserves references and verification summaries without copying
KernelState payload or starting runtime.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.kernel.observation_wir_projection import KernelObservationWirProjection
from weilan.kernel.observation_wir_verifier import KernelObservationWirVerification

CURRENT_VERSION = "KERNEL-VERIFIED-WIR-HANDOFF-1.7"
SOURCE_VERSION = "KERNEL-OBSERVATION-WIR-VERIFIER-1.6.close"


@dataclass(frozen=True)
class KernelVerifiedWirHandoffSummary:
    """Compact structural summary for a verified WIR projection."""

    projection_ref: str
    verification_ref: str
    object_count: int
    relation_count: int
    event_count: int
    guard_count: int
    collapse_trace_regroup_chain_verified: bool
    q_conservation_verified: bool
    operator_authority_verified: bool
    consumer_hint: str = "verified_kernel_wir_projection_for_future_runtime"


@dataclass(frozen=True)
class KernelVerifiedWirHandoffBoundary:
    """Boundary flags preserved by the handoff envelope."""

    payload_ref_only: bool
    kernel_state_not_copied: bool
    observation_not_mutated: bool
    runtime_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool


@dataclass(frozen=True)
class KernelVerifiedWirHandoffEnvelope:
    """Reference-only handoff envelope for a verified kernel WIR projection."""

    current_version: str
    source_version: str
    handoff_id: str
    projection_ref: str
    verification_ref: str
    object_refs: Tuple[str, ...]
    relation_refs: Tuple[str, ...]
    event_refs: Tuple[str, ...]
    guard_refs: Tuple[str, ...]
    summary: KernelVerifiedWirHandoffSummary
    boundary: KernelVerifiedWirHandoffBoundary
    verification_ready_preserved: bool
    verified_projection_ref_preserved: bool
    object_relation_event_guard_counts_preserved: bool
    handoff_mode: str = "verified_kernel_wir_handoff_envelope"


def build_kernel_verified_wir_handoff(
    projection: KernelObservationWirProjection,
    verification: KernelObservationWirVerification,
) -> KernelVerifiedWirHandoffEnvelope:
    """Build a compact handoff envelope from a verified kernel WIR projection."""

    handoff_id = f"kernel.verified_wir_handoff:{projection.observation_ref}"
    verification_ready_preserved = bool(verification.wir_projection_verified)
    verified_projection_ref_preserved = bool(
        projection.observation_ref
        and verification.projection_ref == projection.observation_ref
    )

    object_count = len(projection.object_refs)
    relation_count = len(projection.relation_refs)
    event_count = len(projection.event_refs)
    guard_count = len(projection.guard_refs)
    object_relation_event_guard_counts_preserved = bool(
        object_count == len(projection.wir_state.objects)
        and relation_count == len(projection.wir_state.relations)
        and event_count == len(projection.wir_state.events)
        and guard_count == len(projection.wir_state.guards)
    )

    summary = KernelVerifiedWirHandoffSummary(
        projection_ref=projection.observation_ref,
        verification_ref=verification.projection_ref,
        object_count=object_count,
        relation_count=relation_count,
        event_count=event_count,
        guard_count=guard_count,
        collapse_trace_regroup_chain_verified=verification.collapse_trace_regroup_chain_verified,
        q_conservation_verified=verification.q_conservation_verified,
        operator_authority_verified=verification.operator_authority_verified,
    )

    boundary = KernelVerifiedWirHandoffBoundary(
        payload_ref_only=verification.payload_ref_only_verified,
        kernel_state_not_copied=verification.kernel_state_not_copied_verified,
        observation_not_mutated=verification.observation_not_mutated_verified,
        runtime_not_started=verification.runtime_not_started,
        memory_not_written=verification.memory_not_written,
        output_not_created=verification.output_not_created,
        corpus_not_loaded=verification.corpus_not_loaded,
        vector_not_connected=verification.vector_not_connected,
        frontend_not_started=verification.frontend_not_started,
    )

    return KernelVerifiedWirHandoffEnvelope(
        current_version=CURRENT_VERSION,
        source_version=SOURCE_VERSION,
        handoff_id=handoff_id,
        projection_ref=projection.observation_ref,
        verification_ref=verification.projection_ref,
        object_refs=tuple(projection.object_refs),
        relation_refs=tuple(projection.relation_refs),
        event_refs=tuple(projection.event_refs),
        guard_refs=tuple(projection.guard_refs),
        summary=summary,
        boundary=boundary,
        verification_ready_preserved=verification_ready_preserved,
        verified_projection_ref_preserved=verified_projection_ref_preserved,
        object_relation_event_guard_counts_preserved=object_relation_event_guard_counts_preserved,
        handoff_mode="verified_kernel_wir_handoff_envelope",
    )


__all__ = [
    "CURRENT_VERSION",
    "SOURCE_VERSION",
    "KernelVerifiedWirHandoffBoundary",
    "KernelVerifiedWirHandoffEnvelope",
    "KernelVerifiedWirHandoffSummary",
    "build_kernel_verified_wir_handoff",
]
