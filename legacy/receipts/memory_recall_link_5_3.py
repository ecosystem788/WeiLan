"""Receipt for MEMORY-RECALL-LINK-5.3."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.kernel.verified_wir_handoff import KernelVerifiedWirHandoffEnvelope
from weilan.memory.commit import (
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
from weilan.memory.recall import (
    MEMORY_RECALL_LINK_5_3_SOURCE_VERSION,
    MEMORY_RECALL_LINK_5_3_VERSION,
    build_memory_recall_candidate,
    build_memory_recall_guard,
    build_memory_recall_link,
    build_memory_recall_query,
)
from weilan.receipts.kernel_verified_wir_handoff_1_7 import build_kernel_verified_wir_handoff_sample
from weilan.runtime.control import (
    build_runtime_boundary,
    build_runtime_control_context,
    build_runtime_decision_from_read_view,
    build_runtime_read_view_from_handoff,
)


@dataclass(frozen=True)
class MemoryRecallLink53Receipt:
    current_version: str
    source_version: str
    source_memory_index_5_2_ready: bool
    source_memory_index_loaded: bool
    source_runtime_decision_loaded: bool
    memory_recall_query_created: bool
    memory_recall_guard_created: bool
    memory_recall_guard_passed: bool
    memory_recall_candidate_created: bool
    memory_recall_link_created: bool
    query_source_decision_preserved: bool
    candidate_source_index_entry_preserved: bool
    candidate_source_store_entry_preserved: bool
    candidate_source_record_preserved: bool
    link_source_candidate_preserved: bool
    index_lookup_by_decision_type_used: bool
    index_lookup_by_reason_code_used: bool
    index_lookup_by_commit_kind_used: bool
    payload_ref_only: bool
    candidate_returned_to_runtime: bool
    runtime_decision_not_modified: bool
    memory_write_not_performed: bool
    memory_consolidation_not_started: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    memory_recall_link_5_3_ready: bool
    close_mode: str


def _build_runtime_decision_chain_from_handoff(envelope: KernelVerifiedWirHandoffEnvelope):
    """Build the runtime decision chain for 5.3 input."""

    boundary = build_runtime_boundary(boundary_id="memory_recall_link_5_3:runtime_boundary")
    read_view = build_runtime_read_view_from_handoff(
        envelope,
        read_view_id="memory_recall_link_5_3:runtime_read_view",
    )
    context = build_runtime_control_context(
        boundary=boundary,
        read_view=read_view,
        context_id="memory_recall_link_5_3:runtime_context",
        context_mode="verified_handoff_read",
        blocked_reasons=(
            "candidate_return_to_runtime_not_allowed_in_5_3",
            "runtime_decision_modification_not_allowed_in_5_3",
            "memory_write_not_allowed_in_recall_link_5_3",
        ),
    )
    decision = build_runtime_decision_from_read_view(
        context=context,
        decision_id="memory_recall_link_5_3:runtime_decision",
    )
    return read_view, context, decision


def generate_memory_recall_link_5_3_receipt() -> Dict[str, object]:
    """Generate the MEMORY-RECALL-LINK-5.3 receipt."""

    from weilan.receipts.memory_index_5_2 import generate_memory_index_5_2_receipt

    source_5_2 = generate_memory_index_5_2_receipt()
    _, _, envelope = build_kernel_verified_wir_handoff_sample()
    read_view, context, decision = _build_runtime_decision_chain_from_handoff(envelope)

    proposal = build_memory_commit_proposal(
        decision=decision,
        proposal_id="memory_recall_link_5_3:proposal",
    )
    commit_guard = build_memory_commit_guard(
        proposal=proposal,
        context=context,
        read_view=read_view,
        guard_id="memory_recall_link_5_3:commit_guard",
    )
    record = build_memory_commit_record(
        proposal=proposal,
        guard=commit_guard,
        record_id="memory_recall_link_5_3:record",
    )
    store_guard = build_memory_store_guard(
        record=record,
        guard_id="memory_recall_link_5_3:store_guard",
    )
    store_entry = build_memory_store_entry(
        record=record,
        guard=store_guard,
        entry_id="memory_recall_link_5_3:store_entry",
    )
    store = build_memory_store(
        entry=store_entry,
        store_id="memory_recall_link_5_3:store",
    )
    index_guard = build_memory_index_guard(
        store=store,
        guard_id="memory_recall_link_5_3:index_guard",
    )
    index_entry = build_memory_index_entry(
        store_entry=store_entry,
        guard=index_guard,
        index_entry_id="memory_recall_link_5_3:index_entry",
    )
    index = build_memory_index(
        index_entry=index_entry,
        index_id="memory_recall_link_5_3:index",
    )
    query = build_memory_recall_query(decision=decision)
    recall_guard = build_memory_recall_guard(
        query=query,
        index=index,
        decision=decision,
    )
    candidate = build_memory_recall_candidate(
        query=query,
        guard=recall_guard,
        index=index,
    )
    link = build_memory_recall_link(
        query=query,
        candidate=candidate,
    )

    source_memory_index_5_2_ready = bool(source_5_2.get("memory_index_5_2_ready"))
    source_memory_index_loaded = bool(
        source_memory_index_5_2_ready
        and index.index_ready
        and index.index_entry_count == source_5_2.get("memory_index_entry_count")
    )
    source_runtime_decision_loaded = bool(decision.decision_ready)

    memory_recall_query_created = query.query_ready
    memory_recall_guard_created = bool(recall_guard.guard_id and recall_guard.source_query_id == query.query_id)
    memory_recall_guard_passed = recall_guard.guard_passed
    memory_recall_candidate_created = candidate.candidate_ready
    memory_recall_link_created = link.link_ready

    query_source_decision_preserved = bool(query.source_runtime_decision_id == decision.decision_id)
    candidate_source_index_entry_preserved = bool(candidate.source_index_entry_id == index_entry.index_entry_id)
    candidate_source_store_entry_preserved = bool(candidate.source_store_entry_id == store_entry.entry_id)
    candidate_source_record_preserved = bool(candidate.source_record_id == record.record_id)
    link_source_candidate_preserved = bool(link.source_candidate_id == candidate.candidate_id)

    payload_ref_only = candidate.payload_ref_only
    candidate_returned_to_runtime = link.candidate_returned_to_runtime
    runtime_decision_not_modified = not link.runtime_decision_modified
    memory_write_not_performed = not link.memory_write_performed
    memory_consolidation_not_started = not link.memory_consolidation_started
    output_not_created = not link.output_created
    corpus_not_loaded = not link.corpus_loaded
    vector_not_connected = not link.vector_connected
    frontend_not_started = not link.frontend_started

    ready = all((
        source_memory_index_5_2_ready,
        source_memory_index_loaded,
        source_runtime_decision_loaded,
        memory_recall_query_created,
        memory_recall_guard_created,
        memory_recall_guard_passed,
        memory_recall_candidate_created,
        memory_recall_link_created,
        query_source_decision_preserved,
        candidate_source_index_entry_preserved,
        candidate_source_store_entry_preserved,
        candidate_source_record_preserved,
        link_source_candidate_preserved,
        recall_guard.index_lookup_by_decision_type_used,
        recall_guard.index_lookup_by_reason_code_used,
        recall_guard.index_lookup_by_commit_kind_used,
        payload_ref_only,
        not candidate_returned_to_runtime,
        runtime_decision_not_modified,
        memory_write_not_performed,
        memory_consolidation_not_started,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(MemoryRecallLink53Receipt(
        current_version=MEMORY_RECALL_LINK_5_3_VERSION,
        source_version=MEMORY_RECALL_LINK_5_3_SOURCE_VERSION,
        source_memory_index_5_2_ready=source_memory_index_5_2_ready,
        source_memory_index_loaded=source_memory_index_loaded,
        source_runtime_decision_loaded=source_runtime_decision_loaded,
        memory_recall_query_created=memory_recall_query_created,
        memory_recall_guard_created=memory_recall_guard_created,
        memory_recall_guard_passed=memory_recall_guard_passed,
        memory_recall_candidate_created=memory_recall_candidate_created,
        memory_recall_link_created=memory_recall_link_created,
        query_source_decision_preserved=query_source_decision_preserved,
        candidate_source_index_entry_preserved=candidate_source_index_entry_preserved,
        candidate_source_store_entry_preserved=candidate_source_store_entry_preserved,
        candidate_source_record_preserved=candidate_source_record_preserved,
        link_source_candidate_preserved=link_source_candidate_preserved,
        index_lookup_by_decision_type_used=recall_guard.index_lookup_by_decision_type_used,
        index_lookup_by_reason_code_used=recall_guard.index_lookup_by_reason_code_used,
        index_lookup_by_commit_kind_used=recall_guard.index_lookup_by_commit_kind_used,
        payload_ref_only=payload_ref_only,
        candidate_returned_to_runtime=candidate_returned_to_runtime,
        runtime_decision_not_modified=runtime_decision_not_modified,
        memory_write_not_performed=memory_write_not_performed,
        memory_consolidation_not_started=memory_consolidation_not_started,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        memory_recall_link_5_3_ready=ready,
        close_mode="memory_recall_link_5_3_index_candidate_link_only",
    ))


def main() -> None:
    receipt = generate_memory_recall_link_5_3_receipt()
    print("=== MEMORY RECALL LINK 5.3 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
