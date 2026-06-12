"""Receipt for MEMORY-INDEX-5.2."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.verified_wir_handoff import KernelVerifiedWirHandoffEnvelope
from weilan.memory.commit import (
    MEMORY_INDEX_5_2_SOURCE_VERSION,
    MEMORY_INDEX_5_2_VERSION,
    build_memory_commit_guard,
    build_memory_commit_proposal,
    build_memory_commit_record,
    build_memory_index,
    build_memory_index_entry,
    build_memory_index_guard,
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
class MemoryIndex52Receipt:
    current_version: str
    source_version: str
    source_memory_store_5_1_ready: bool
    source_memory_store_loaded: bool
    source_store_entry_count: int
    memory_index_guard_created: bool
    memory_index_guard_passed: bool
    memory_index_entry_created: bool
    memory_index_created: bool
    memory_index_entry_count: int
    index_entry_source_store_entry_preserved: bool
    index_entry_source_record_preserved: bool
    index_entry_source_decision_preserved: bool
    index_entry_source_refs_preserved: bool
    index_by_entry_id_ready: bool
    index_by_record_id_ready: bool
    index_by_decision_type_ready: bool
    index_by_reason_code_ready: bool
    index_by_commit_kind_ready: bool
    memory_recall_not_started: bool
    memory_consolidation_not_started: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    memory_index_5_2_ready: bool
    close_mode: str


def _build_runtime_decision_chain_from_handoff(envelope: KernelVerifiedWirHandoffEnvelope):
    """Build the runtime decision chain for 5.2 input."""

    boundary = build_runtime_boundary(boundary_id="memory_index_5_2:runtime_boundary")
    read_view = build_runtime_read_view_from_handoff(
        envelope,
        read_view_id="memory_index_5_2:runtime_read_view",
    )
    context = build_runtime_control_context(
        boundary=boundary,
        read_view=read_view,
        context_id="memory_index_5_2:runtime_context",
        context_mode="verified_handoff_read",
        blocked_reasons=(
            "runtime_recall_not_allowed_in_memory_index_5_2",
            "vector_not_allowed_in_memory_index_5_2",
            "semantic_search_not_allowed_in_memory_index_5_2",
        ),
    )
    decision = build_runtime_decision_from_read_view(
        context=context,
        decision_id="memory_index_5_2:runtime_decision",
    )
    return read_view, context, decision


def generate_memory_index_5_2_receipt() -> Dict[str, object]:
    """Generate the MEMORY-INDEX-5.2 receipt."""

    from weilan.receipts.memory_store_5_1 import generate_memory_store_5_1_receipt

    source_5_1 = generate_memory_store_5_1_receipt()
    _, _, envelope = build_kernel_verified_wir_handoff_sample()
    read_view, context, decision = _build_runtime_decision_chain_from_handoff(envelope)

    proposal = build_memory_commit_proposal(
        decision=decision,
        proposal_id="memory_index_5_2:proposal",
    )
    commit_guard = build_memory_commit_guard(
        proposal=proposal,
        context=context,
        read_view=read_view,
        guard_id="memory_index_5_2:commit_guard",
    )
    record = build_memory_commit_record(
        proposal=proposal,
        guard=commit_guard,
        record_id="memory_index_5_2:record",
    )
    store_guard = build_memory_store_guard(
        record=record,
        guard_id="memory_index_5_2:store_guard",
    )
    store_entry = build_memory_store_entry(
        record=record,
        guard=store_guard,
        entry_id="memory_index_5_2:store_entry",
    )
    store = build_memory_store(
        entry=store_entry,
        store_id="memory_index_5_2:store",
    )
    index_guard = build_memory_index_guard(store=store)
    index_entry = build_memory_index_entry(
        store_entry=store_entry,
        guard=index_guard,
    )
    index = build_memory_index(index_entry=index_entry)

    source_memory_store_5_1_ready = bool(source_5_1.get("memory_store_5_1_ready"))
    source_memory_store_loaded = bool(
        source_memory_store_5_1_ready
        and store.store_ready
        and store.store_entry_count == source_5_1.get("store_entry_count")
    )

    memory_index_guard_created = bool(
        index_guard.guard_id
        and index_guard.source_store_id == store.store_id
    )
    memory_index_guard_passed = index_guard.guard_passed
    memory_index_entry_created = index_entry.entry_ready
    memory_index_created = index.index_ready

    index_entry_source_store_entry_preserved = bool(index_entry.source_store_entry_id == store_entry.entry_id)
    index_entry_source_record_preserved = bool(index_entry.source_record_id == store_entry.source_record_id)
    index_entry_source_decision_preserved = bool(
        index_entry.source_decision_id == store_entry.source_decision_id
        and index_entry.source_decision_type == store_entry.source_decision_type
        and index_entry.source_reason_code == store_entry.source_reason_code
    )
    index_entry_source_refs_preserved = bool(
        index_entry.guard_ref_keys == store_entry.source_guard_refs
        and index_entry.event_ref_keys == store_entry.source_event_refs
        and index_entry.operator_ref_keys == store_entry.source_operator_refs
    )

    index_by_entry_id_ready = bool(index.by_entry_id.get(index_entry.source_store_entry_id) == (index_entry.index_entry_id,))
    index_by_record_id_ready = bool(index.by_record_id.get(index_entry.source_record_id) == (index_entry.index_entry_id,))
    index_by_decision_type_ready = bool(index.by_decision_type.get(index_entry.source_decision_type) == (index_entry.index_entry_id,))
    index_by_reason_code_ready = bool(index.by_reason_code.get(index_entry.source_reason_code) == (index_entry.index_entry_id,))
    index_by_commit_kind_ready = bool(index.by_commit_kind.get(index_entry.commit_kind) == (index_entry.index_entry_id,))

    memory_recall_not_started = not index.recall_started
    memory_consolidation_not_started = not index.consolidation_started
    output_not_created = not index.output_created
    corpus_not_loaded = not index.corpus_loaded
    vector_not_connected = not index.vector_connected
    frontend_not_started = not index.frontend_started

    ready = all((
        source_memory_store_5_1_ready,
        source_memory_store_loaded,
        store.store_entry_count == 1,
        memory_index_guard_created,
        memory_index_guard_passed,
        memory_index_entry_created,
        memory_index_created,
        index.index_entry_count == 1,
        index_entry_source_store_entry_preserved,
        index_entry_source_record_preserved,
        index_entry_source_decision_preserved,
        index_entry_source_refs_preserved,
        index_by_entry_id_ready,
        index_by_record_id_ready,
        index_by_decision_type_ready,
        index_by_reason_code_ready,
        index_by_commit_kind_ready,
        memory_recall_not_started,
        memory_consolidation_not_started,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(MemoryIndex52Receipt(
        current_version=MEMORY_INDEX_5_2_VERSION,
        source_version=MEMORY_INDEX_5_2_SOURCE_VERSION,
        source_memory_store_5_1_ready=source_memory_store_5_1_ready,
        source_memory_store_loaded=source_memory_store_loaded,
        source_store_entry_count=store.store_entry_count,
        memory_index_guard_created=memory_index_guard_created,
        memory_index_guard_passed=memory_index_guard_passed,
        memory_index_entry_created=memory_index_entry_created,
        memory_index_created=memory_index_created,
        memory_index_entry_count=index.index_entry_count,
        index_entry_source_store_entry_preserved=index_entry_source_store_entry_preserved,
        index_entry_source_record_preserved=index_entry_source_record_preserved,
        index_entry_source_decision_preserved=index_entry_source_decision_preserved,
        index_entry_source_refs_preserved=index_entry_source_refs_preserved,
        index_by_entry_id_ready=index_by_entry_id_ready,
        index_by_record_id_ready=index_by_record_id_ready,
        index_by_decision_type_ready=index_by_decision_type_ready,
        index_by_reason_code_ready=index_by_reason_code_ready,
        index_by_commit_kind_ready=index_by_commit_kind_ready,
        memory_recall_not_started=memory_recall_not_started,
        memory_consolidation_not_started=memory_consolidation_not_started,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        memory_index_5_2_ready=ready,
        close_mode="memory_index_5_2_structural_index_only",
    ))


def main() -> None:
    receipt = generate_memory_index_5_2_receipt()
    print("=== MEMORY INDEX 5.2 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
