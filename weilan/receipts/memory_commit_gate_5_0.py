"""Receipt for MEMORY-COMMIT-GATE-5.0."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.verified_wir_handoff import KernelVerifiedWirHandoffEnvelope
from weilan.memory.commit import (
    MEMORY_COMMIT_GATE_5_0_SOURCE_VERSION,
    MEMORY_COMMIT_GATE_5_0_VERSION,
    build_memory_commit_guard,
    build_memory_commit_proposal,
    build_memory_commit_record,
)
from weilan.receipts.kernel_verified_wir_handoff_1_7 import build_kernel_verified_wir_handoff_sample
from weilan.runtime.control import (
    build_runtime_boundary,
    build_runtime_control_context,
    build_runtime_decision_from_read_view,
    build_runtime_read_view_from_handoff,
)


@dataclass(frozen=True)
class MemoryCommitGate50Receipt:
    current_version: str
    source_version: str
    source_runtime_control_4_close_ready: bool
    source_runtime_decision_loaded: bool
    source_decision_type: str
    source_reason_code: str
    source_decision_side_effect_blocked: bool
    memory_commit_proposal_created: bool
    memory_commit_guard_created: bool
    memory_commit_guard_passed: bool
    memory_commit_record_created: bool
    proposal_source_decision_preserved: bool
    record_source_proposal_preserved: bool
    record_source_refs_preserved: bool
    record_append_only: bool
    record_payload_ref_only: bool
    persistent_memory_store_not_written: bool
    memory_overwrite_blocked: bool
    memory_recall_not_started: bool
    memory_consolidation_not_started: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    verified_wir_preserved: bool
    kernel_authority_preserved: bool
    q_conservation_preserved: bool
    payload_boundary_preserved: bool
    memory_commit_gate_5_0_ready: bool
    close_mode: str


def _build_runtime_decision_chain_from_handoff(envelope: KernelVerifiedWirHandoffEnvelope):
    """Build the 4.2 read-view/context/decision chain for 5.0 input."""

    boundary = build_runtime_boundary(boundary_id="memory_commit_gate_5_0:runtime_boundary")
    read_view = build_runtime_read_view_from_handoff(
        envelope,
        read_view_id="memory_commit_gate_5_0:runtime_read_view",
    )
    context = build_runtime_control_context(
        boundary=boundary,
        read_view=read_view,
        context_id="memory_commit_gate_5_0:runtime_context",
        context_mode="verified_handoff_read",
        blocked_reasons=(
            "runtime_execution_not_allowed_in_memory_commit_gate_5_0",
            "persistent_memory_store_write_not_allowed_in_5_0",
            "output_create_not_allowed_in_memory_commit_gate_5_0",
        ),
    )
    decision = build_runtime_decision_from_read_view(
        context=context,
        decision_id="memory_commit_gate_5_0:runtime_decision",
    )
    return read_view, context, decision


def generate_memory_commit_gate_5_0_receipt() -> Dict[str, object]:
    """Generate the MEMORY-COMMIT-GATE-5.0 receipt."""

    from weilan.receipts.runtime_control_4_close import generate_runtime_control_4_close_receipt

    source_runtime = generate_runtime_control_4_close_receipt()
    _, _, envelope = build_kernel_verified_wir_handoff_sample()
    read_view, context, decision = _build_runtime_decision_chain_from_handoff(envelope)

    proposal = build_memory_commit_proposal(decision=decision)
    guard = build_memory_commit_guard(
        proposal=proposal,
        context=context,
        read_view=read_view,
    )
    record = build_memory_commit_record(
        proposal=proposal,
        guard=guard,
    )

    source_runtime_ready = bool(source_runtime.get("runtime_control_4_close_ready"))
    source_runtime_decision_loaded = bool(
        source_runtime_ready
        and decision.decision_ready
        and decision.decision_type == source_runtime.get("selected_decision_type")
        and decision.reason_code == source_runtime.get("selected_reason_code")
    )
    source_decision_side_effect_blocked = not decision.side_effect_allowed

    memory_commit_proposal_created = proposal.proposal_ready
    memory_commit_guard_created = bool(guard.guard_id and guard.source_proposal_id == proposal.proposal_id)
    memory_commit_guard_passed = guard.guard_passed
    memory_commit_record_created = record.record_ready

    proposal_source_decision_preserved = bool(
        proposal.source_decision_id == decision.decision_id
        and proposal.source_context_id == decision.source_context_id
        and proposal.source_decision_type == decision.decision_type
        and proposal.source_reason_code == decision.reason_code
    )
    record_source_proposal_preserved = bool(
        record.source_proposal_id == proposal.proposal_id
        and record.source_decision_id == proposal.source_decision_id
        and record.source_context_id == proposal.source_context_id
    )
    record_source_refs_preserved = bool(
        record.source_guard_refs == proposal.source_guard_refs
        and record.source_event_refs == proposal.source_event_refs
        and record.source_operator_refs == proposal.source_operator_refs
    )
    record_append_only = record.append_only
    record_payload_ref_only = record.payload_ref_only

    persistent_memory_store_not_written = not record.persistent_store_written
    memory_overwrite_blocked = not record.memory_overwritten
    memory_recall_not_started = not record.memory_recall_started
    memory_consolidation_not_started = not record.memory_consolidation_started
    output_not_created = not record.output_created
    corpus_not_loaded = not record.corpus_loaded
    vector_not_connected = not record.vector_connected
    frontend_not_started = not record.frontend_started

    verified_wir_preserved = guard.verified_wir_preserved
    kernel_authority_preserved = guard.kernel_authority_preserved
    q_conservation_preserved = guard.q_conservation_preserved
    payload_boundary_preserved = bool(
        guard.payload_ref_only_preserved
        and guard.kernel_state_not_copied_preserved
        and guard.observation_not_mutated_preserved
    )

    ready = all((
        source_runtime_ready,
        source_runtime_decision_loaded,
        source_decision_side_effect_blocked,
        memory_commit_proposal_created,
        memory_commit_guard_created,
        memory_commit_guard_passed,
        memory_commit_record_created,
        proposal_source_decision_preserved,
        record_source_proposal_preserved,
        record_source_refs_preserved,
        record_append_only,
        record_payload_ref_only,
        persistent_memory_store_not_written,
        memory_overwrite_blocked,
        memory_recall_not_started,
        memory_consolidation_not_started,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
        verified_wir_preserved,
        kernel_authority_preserved,
        q_conservation_preserved,
        payload_boundary_preserved,
    ))

    return asdict(MemoryCommitGate50Receipt(
        current_version=MEMORY_COMMIT_GATE_5_0_VERSION,
        source_version=MEMORY_COMMIT_GATE_5_0_SOURCE_VERSION,
        source_runtime_control_4_close_ready=source_runtime_ready,
        source_runtime_decision_loaded=source_runtime_decision_loaded,
        source_decision_type=decision.decision_type,
        source_reason_code=decision.reason_code,
        source_decision_side_effect_blocked=source_decision_side_effect_blocked,
        memory_commit_proposal_created=memory_commit_proposal_created,
        memory_commit_guard_created=memory_commit_guard_created,
        memory_commit_guard_passed=memory_commit_guard_passed,
        memory_commit_record_created=memory_commit_record_created,
        proposal_source_decision_preserved=proposal_source_decision_preserved,
        record_source_proposal_preserved=record_source_proposal_preserved,
        record_source_refs_preserved=record_source_refs_preserved,
        record_append_only=record_append_only,
        record_payload_ref_only=record_payload_ref_only,
        persistent_memory_store_not_written=persistent_memory_store_not_written,
        memory_overwrite_blocked=memory_overwrite_blocked,
        memory_recall_not_started=memory_recall_not_started,
        memory_consolidation_not_started=memory_consolidation_not_started,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        verified_wir_preserved=verified_wir_preserved,
        kernel_authority_preserved=kernel_authority_preserved,
        q_conservation_preserved=q_conservation_preserved,
        payload_boundary_preserved=payload_boundary_preserved,
        memory_commit_gate_5_0_ready=ready,
        close_mode="memory_commit_gate_5_0_commit_record_only",
    ))


def main() -> None:
    receipt = generate_memory_commit_gate_5_0_receipt()
    print("=== MEMORY COMMIT GATE 5.0 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
