"""Receipt for MEMORY-STORE-5.1."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.verified_wir_handoff import KernelVerifiedWirHandoffEnvelope
from weilan.memory.commit import (
    MEMORY_STORE_5_1_SOURCE_VERSION,
    MEMORY_STORE_5_1_VERSION,
    build_memory_commit_guard,
    build_memory_commit_proposal,
    build_memory_commit_record,
    build_memory_store,
    build_memory_store_entry,
    build_memory_store_guard,
)
from weilan.receipts.kernel_verified_wir_handoff_1_7 import build_kernel_verified_wir_handoff_sample
from weilan.runtime.control import (
    build_runtime_boundary,
    build_runtime_control_context,
    build_runtime_decision_from_read_view,
    build_runtime_read_view_from_handoff,
)


@dataclass(frozen=True)
class MemoryStore51Receipt:
    current_version: str
    source_version: str
    source_memory_commit_gate_5_0_ready: bool
    source_memory_commit_record_loaded: bool
    memory_store_guard_created: bool
    memory_store_guard_passed: bool
    memory_store_entry_created: bool
    memory_store_created: bool
    memory_store_entry_appended: bool
    entry_source_record_preserved: bool
    entry_source_decision_preserved: bool
    entry_source_refs_preserved: bool
    store_entry_count: int
    store_append_only: bool
    store_payload_ref_only: bool
    internal_memory_store_written: bool
    persistent_external_store_not_written: bool
    memory_overwrite_blocked: bool
    memory_recall_not_started: bool
    memory_consolidation_not_started: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    memory_store_5_1_ready: bool
    close_mode: str


def _build_runtime_decision_chain_from_handoff(envelope: KernelVerifiedWirHandoffEnvelope):
    """Build the runtime decision chain for 5.1 input."""

    boundary = build_runtime_boundary(boundary_id="memory_store_5_1:runtime_boundary")
    read_view = build_runtime_read_view_from_handoff(
        envelope,
        read_view_id="memory_store_5_1:runtime_read_view",
    )
    context = build_runtime_control_context(
        boundary=boundary,
        read_view=read_view,
        context_id="memory_store_5_1:runtime_context",
        context_mode="verified_handoff_read",
        blocked_reasons=(
            "runtime_execution_not_allowed_in_memory_store_5_1",
            "external_persistent_store_write_not_allowed_in_5_1",
            "recall_not_allowed_in_memory_store_5_1",
        ),
    )
    decision = build_runtime_decision_from_read_view(
        context=context,
        decision_id="memory_store_5_1:runtime_decision",
    )
    return read_view, context, decision


def generate_memory_store_5_1_receipt() -> Dict[str, object]:
    """Generate the MEMORY-STORE-5.1 receipt."""

    from weilan.receipts.memory_commit_gate_5_0 import generate_memory_commit_gate_5_0_receipt

    source_5_0 = generate_memory_commit_gate_5_0_receipt()
    _, _, envelope = build_kernel_verified_wir_handoff_sample()
    read_view, context, decision = _build_runtime_decision_chain_from_handoff(envelope)

    proposal = build_memory_commit_proposal(
        decision=decision,
        proposal_id="memory_store_5_1:proposal",
    )
    commit_guard = build_memory_commit_guard(
        proposal=proposal,
        context=context,
        read_view=read_view,
        guard_id="memory_store_5_1:commit_guard",
    )
    record = build_memory_commit_record(
        proposal=proposal,
        guard=commit_guard,
        record_id="memory_store_5_1:record",
    )
    store_guard = build_memory_store_guard(record=record)
    entry = build_memory_store_entry(record=record, guard=store_guard)
    store = build_memory_store(entry=entry)

    source_memory_commit_gate_5_0_ready = bool(source_5_0.get("memory_commit_gate_5_0_ready"))
    source_memory_commit_record_loaded = bool(
        source_memory_commit_gate_5_0_ready
        and record.record_ready
        and record.source_decision_type == source_5_0.get("source_decision_type")
        and record.source_reason_code == source_5_0.get("source_reason_code")
    )

    memory_store_guard_created = bool(
        store_guard.guard_id
        and store_guard.source_record_id == record.record_id
    )
    memory_store_guard_passed = store_guard.guard_passed
    memory_store_entry_created = entry.entry_ready
    memory_store_created = store.store_ready
    memory_store_entry_appended = bool(store.store_entry_count == 1 and store.entries and store.entries[0] == entry)

    entry_source_record_preserved = bool(entry.source_record_id == record.record_id)
    entry_source_decision_preserved = bool(
        entry.source_decision_id == record.source_decision_id
        and entry.source_context_id == record.source_context_id
        and entry.source_decision_type == record.source_decision_type
        and entry.source_reason_code == record.source_reason_code
    )
    entry_source_refs_preserved = bool(
        entry.source_guard_refs == record.source_guard_refs
        and entry.source_event_refs == record.source_event_refs
        and entry.source_operator_refs == record.source_operator_refs
    )

    internal_memory_store_written = store.internal_store_written
    persistent_external_store_not_written = not store.persistent_external_store_written
    memory_overwrite_blocked = store.memory_overwrite_blocked
    memory_recall_not_started = not store.memory_recall_started
    memory_consolidation_not_started = not store.memory_consolidation_started
    output_not_created = not store.output_created
    corpus_not_loaded = not store.corpus_loaded
    vector_not_connected = not store.vector_connected
    frontend_not_started = not store.frontend_started

    ready = all((
        source_memory_commit_gate_5_0_ready,
        source_memory_commit_record_loaded,
        memory_store_guard_created,
        memory_store_guard_passed,
        memory_store_entry_created,
        memory_store_created,
        memory_store_entry_appended,
        entry_source_record_preserved,
        entry_source_decision_preserved,
        entry_source_refs_preserved,
        store.store_entry_count == 1,
        store.append_only,
        store.payload_ref_only,
        internal_memory_store_written,
        persistent_external_store_not_written,
        memory_overwrite_blocked,
        memory_recall_not_started,
        memory_consolidation_not_started,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(MemoryStore51Receipt(
        current_version=MEMORY_STORE_5_1_VERSION,
        source_version=MEMORY_STORE_5_1_SOURCE_VERSION,
        source_memory_commit_gate_5_0_ready=source_memory_commit_gate_5_0_ready,
        source_memory_commit_record_loaded=source_memory_commit_record_loaded,
        memory_store_guard_created=memory_store_guard_created,
        memory_store_guard_passed=memory_store_guard_passed,
        memory_store_entry_created=memory_store_entry_created,
        memory_store_created=memory_store_created,
        memory_store_entry_appended=memory_store_entry_appended,
        entry_source_record_preserved=entry_source_record_preserved,
        entry_source_decision_preserved=entry_source_decision_preserved,
        entry_source_refs_preserved=entry_source_refs_preserved,
        store_entry_count=store.store_entry_count,
        store_append_only=store.append_only,
        store_payload_ref_only=store.payload_ref_only,
        internal_memory_store_written=internal_memory_store_written,
        persistent_external_store_not_written=persistent_external_store_not_written,
        memory_overwrite_blocked=memory_overwrite_blocked,
        memory_recall_not_started=memory_recall_not_started,
        memory_consolidation_not_started=memory_consolidation_not_started,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        memory_store_5_1_ready=ready,
        close_mode="memory_store_5_1_internal_append_only_store",
    ))


def main() -> None:
    receipt = generate_memory_store_5_1_receipt()
    print("=== MEMORY STORE 5.1 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
