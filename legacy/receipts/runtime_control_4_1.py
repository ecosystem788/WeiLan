"""Receipt for RUNTIME-CONTROL-4.1."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_verified_wir_handoff_1_7 import build_kernel_verified_wir_handoff_sample
from weilan.runtime.control import (
    RUNTIME_CONTROL_4_1_SOURCE_VERSION,
    RUNTIME_CONTROL_4_1_VERSION,
    build_read_only_handoff_runtime_decision,
    build_runtime_boundary,
    build_runtime_control_context,
    build_runtime_read_view_from_handoff,
)


@dataclass(frozen=True)
class RuntimeControl41Receipt:
    current_version: str
    source_version: str
    source_runtime_control_4_0_ready: bool
    source_kernel_verified_wir_handoff_ready: bool
    handoff_envelope_loaded: bool
    runtime_read_view_created: bool
    handoff_ref_preserved: bool
    projection_ref_preserved: bool
    verification_ref_preserved: bool
    object_relation_event_guard_refs_counted: bool
    verified_wir_ready_read: bool
    kernel_authority_ready_read: bool
    q_conservation_read: bool
    collapse_trace_regroup_chain_read: bool
    payload_ref_only_preserved: bool
    kernel_state_not_copied_preserved: bool
    observation_not_mutated_preserved: bool
    runtime_context_created: bool
    read_only_decision_created: bool
    decision_not_executed: bool
    runtime_execution_not_started: bool
    memory_not_written: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    runtime_control_4_1_ready: bool
    close_mode: str


def generate_runtime_control_4_1_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-CONTROL-4.1 verified handoff read receipt."""

    from weilan.receipts.runtime_control_4_0 import generate_runtime_control_4_0_receipt

    source_runtime = generate_runtime_control_4_0_receipt()
    _, _, envelope = build_kernel_verified_wir_handoff_sample()

    boundary = build_runtime_boundary(boundary_id="runtime_control_4_1:boundary")
    read_view = build_runtime_read_view_from_handoff(envelope)
    context = build_runtime_control_context(
        boundary=boundary,
        read_view=read_view,
        context_id="runtime_control_4_1:context",
        context_mode="verified_handoff_read",
        blocked_reasons=(
            "runtime_execution_not_allowed_in_4_1",
            "memory_write_not_allowed_in_4_1",
            "output_create_not_allowed_in_4_1",
        ),
    )
    decision = build_read_only_handoff_runtime_decision(context=context)

    source_runtime_ready = bool(source_runtime.get("runtime_control_4_0_ready"))
    source_handoff_ready = bool(
        envelope.verification_ready_preserved
        and envelope.verified_projection_ref_preserved
        and envelope.object_relation_event_guard_counts_preserved
    )
    handoff_envelope_loaded = bool(envelope.handoff_id and envelope.handoff_mode == "verified_kernel_wir_handoff_envelope")
    runtime_read_view_created = bool(read_view.read_view_ready and read_view.handoff_read)
    handoff_ref_preserved = bool(read_view.source_handoff_ref == envelope.handoff_id)
    projection_ref_preserved = bool(read_view.source_projection_ref == envelope.projection_ref)
    verification_ref_preserved = bool(read_view.source_verification_ref == envelope.verification_ref)
    object_relation_event_guard_refs_counted = bool(
        read_view.object_ref_count == len(envelope.object_refs)
        and read_view.relation_ref_count == len(envelope.relation_refs)
        and read_view.event_ref_count == len(envelope.event_refs)
        and read_view.guard_ref_count == len(envelope.guard_refs)
        and min(
            read_view.object_ref_count,
            read_view.relation_ref_count,
            read_view.event_ref_count,
            read_view.guard_ref_count,
        ) > 0
    )
    verified_wir_ready_read = read_view.verified_wir_ready
    kernel_authority_ready_read = read_view.kernel_authority_ready
    q_conservation_read = read_view.q_conserved
    collapse_trace_regroup_chain_read = read_view.collapse_trace_regroup_chain_ready
    payload_ref_only_preserved = read_view.payload_ref_only
    kernel_state_not_copied_preserved = read_view.kernel_state_not_copied
    observation_not_mutated_preserved = read_view.observation_not_mutated
    runtime_context_created = bool(context.context_ready and context.context_mode == "verified_handoff_read")
    read_only_decision_created = bool(decision.decision_ready and decision.reason_code == "verified_handoff_read_only_no_execution")
    decision_not_executed = not decision.side_effect_allowed
    runtime_execution_not_started = not boundary.runtime_execution_allowed
    memory_not_written = not boundary.memory_write_allowed
    output_not_created = not boundary.output_create_allowed
    corpus_not_loaded = not boundary.corpus_load_allowed
    vector_not_connected = not boundary.vector_connect_allowed
    frontend_not_started = not boundary.frontend_start_allowed

    ready = all((
        source_runtime_ready,
        source_handoff_ready,
        handoff_envelope_loaded,
        runtime_read_view_created,
        handoff_ref_preserved,
        projection_ref_preserved,
        verification_ref_preserved,
        object_relation_event_guard_refs_counted,
        verified_wir_ready_read,
        kernel_authority_ready_read,
        q_conservation_read,
        collapse_trace_regroup_chain_read,
        payload_ref_only_preserved,
        kernel_state_not_copied_preserved,
        observation_not_mutated_preserved,
        runtime_context_created,
        read_only_decision_created,
        decision_not_executed,
        runtime_execution_not_started,
        memory_not_written,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(RuntimeControl41Receipt(
        current_version=RUNTIME_CONTROL_4_1_VERSION,
        source_version=RUNTIME_CONTROL_4_1_SOURCE_VERSION,
        source_runtime_control_4_0_ready=source_runtime_ready,
        source_kernel_verified_wir_handoff_ready=source_handoff_ready,
        handoff_envelope_loaded=handoff_envelope_loaded,
        runtime_read_view_created=runtime_read_view_created,
        handoff_ref_preserved=handoff_ref_preserved,
        projection_ref_preserved=projection_ref_preserved,
        verification_ref_preserved=verification_ref_preserved,
        object_relation_event_guard_refs_counted=object_relation_event_guard_refs_counted,
        verified_wir_ready_read=verified_wir_ready_read,
        kernel_authority_ready_read=kernel_authority_ready_read,
        q_conservation_read=q_conservation_read,
        collapse_trace_regroup_chain_read=collapse_trace_regroup_chain_read,
        payload_ref_only_preserved=payload_ref_only_preserved,
        kernel_state_not_copied_preserved=kernel_state_not_copied_preserved,
        observation_not_mutated_preserved=observation_not_mutated_preserved,
        runtime_context_created=runtime_context_created,
        read_only_decision_created=read_only_decision_created,
        decision_not_executed=decision_not_executed,
        runtime_execution_not_started=runtime_execution_not_started,
        memory_not_written=memory_not_written,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        runtime_control_4_1_ready=ready,
        close_mode="runtime_control_4_1_handoff_read_only",
    ))


def main() -> None:
    receipt = generate_runtime_control_4_1_receipt()
    print("=== RUNTIME CONTROL 4.1 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
