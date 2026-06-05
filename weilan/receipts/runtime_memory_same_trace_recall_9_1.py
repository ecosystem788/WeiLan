"""Receipt for RUNTIME-MEMORY-SAME-TRACE-RECALL-9.1."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.memory.trace_recall import (
    MEMORY_RUNTIME_TRACE_RECALL_9_1_VERSION,
    build_memory_runtime_trace_recall_candidate,
    build_memory_runtime_trace_recall_guard,
    build_memory_runtime_trace_recall_query,
    build_memory_runtime_trace_recall_view,
)
from weilan.receipts.runtime_memory_trace_write_9_0 import (
    build_runtime_memory_trace_write_9_0_sample,
    generate_runtime_memory_trace_write_9_0_receipt,
)

RUNTIME_MEMORY_SAME_TRACE_RECALL_9_1_VERSION = "RUNTIME-MEMORY-SAME-TRACE-RECALL-9.1"
RUNTIME_MEMORY_SAME_TRACE_RECALL_9_1_SOURCE_VERSION = "RUNTIME-MEMORY-TRACE-WRITE-9.0"


@dataclass(frozen=True)
class RuntimeMemorySameTraceRecall91Receipt:
    current_version: str
    source_version: str
    memory_source_version: str
    source_runtime_memory_trace_write_9_0_ready: bool
    written_memory_store_readable: bool
    source_runtime_trace_id: str
    recall_query_created: bool
    recall_guard_checked: bool
    recall_guard_passed: bool
    same_trace_lookup_used: bool
    recalled_trace_candidate_created: bool
    recalled_trace_source_matches_written_trace: bool
    recalled_trace_source_record_id: str
    recall_performed: bool
    candidate_returned_to_runtime: bool
    derived_bias_created: bool
    derived_bias_returned_to_runtime: bool
    runtime_bias_handoff_created: bool
    next_decision_candidate_influenced_by_recall: bool
    runtime_execution_started: bool
    output_created: bool
    persistent_external_store_read: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_memory_same_trace_recall_9_1_ready: bool
    close_mode: str


def build_runtime_memory_same_trace_recall_9_1_sample() -> Dict[str, object]:
    """Build the real 9.1 same-trace recall object bundle."""

    sample = build_runtime_memory_trace_write_9_0_sample()
    runtime_trace = sample["runtime_memory_trace_for_write"]
    memory_store = sample["memory_runtime_trace_store"]

    recall_query = build_memory_runtime_trace_recall_query(
        store=memory_store,
        source_runtime_trace_id=runtime_trace.trace_id,
    )
    recall_guard = build_memory_runtime_trace_recall_guard(
        query=recall_query,
        store=memory_store,
    )
    recall_candidate = build_memory_runtime_trace_recall_candidate(
        query=recall_query,
        store=memory_store,
        guard=recall_guard,
    )
    recall_view = build_memory_runtime_trace_recall_view(
        query=recall_query,
        store=memory_store,
        guard=recall_guard,
        candidate=recall_candidate,
    )

    sample.update({
        "memory_runtime_trace_recall_query": recall_query,
        "memory_runtime_trace_recall_guard": recall_guard,
        "memory_runtime_trace_recall_candidate": recall_candidate,
        "memory_runtime_trace_recall_view": recall_view,
    })
    return sample


def generate_runtime_memory_same_trace_recall_9_1_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-MEMORY-SAME-TRACE-RECALL-9.1 receipt."""

    source_9_0 = generate_runtime_memory_trace_write_9_0_receipt()
    sample = build_runtime_memory_same_trace_recall_9_1_sample()

    runtime_trace = sample["runtime_memory_trace_for_write"]
    memory_store = sample["memory_runtime_trace_store"]
    recall_query = sample["memory_runtime_trace_recall_query"]
    recall_guard = sample["memory_runtime_trace_recall_guard"]
    recall_candidate = sample["memory_runtime_trace_recall_candidate"]
    recall_view = sample["memory_runtime_trace_recall_view"]

    source_runtime_memory_trace_write_9_0_ready = bool(source_9_0["runtime_memory_trace_write_9_0_ready"])
    written_memory_store_readable = bool(
        memory_store.store_ready
        and memory_store.internal_store_written
        and memory_store.memory_write_performed
        and memory_store.store_entry_count == 1
        and memory_store.entries
        and memory_store.entries[0].source_runtime_trace_id == runtime_trace.trace_id
    )
    recall_query_created = bool(recall_query.query_ready)
    recall_guard_checked = bool(
        recall_guard.guard_id
        and recall_guard.source_query_id == recall_query.query_id
        and recall_guard.source_store_id == memory_store.store_id
    )
    recalled_trace_candidate_created = bool(recall_candidate.candidate_ready)
    recalled_trace_source_matches_written_trace = bool(
        recall_view.recalled_trace_source_matches_written_trace
        and recall_candidate.source_runtime_trace_id == runtime_trace.trace_id
        and recall_view.written_runtime_trace_id == runtime_trace.trace_id
        and recall_view.recalled_runtime_trace_id == runtime_trace.trace_id
    )

    ready = all((
        source_runtime_memory_trace_write_9_0_ready,
        written_memory_store_readable,
        recall_query_created,
        recall_guard_checked,
        recall_guard.guard_passed,
        recall_guard.same_trace_lookup_used,
        recalled_trace_candidate_created,
        recalled_trace_source_matches_written_trace,
        recall_view.recall_performed,
        recall_view.recall_view_ready,
        not recall_view.candidate_returned_to_runtime,
        not recall_view.derived_bias_created,
        not recall_view.derived_bias_returned_to_runtime,
        not recall_view.runtime_bias_handoff_created,
        not recall_view.next_decision_candidate_influenced_by_recall,
        not recall_view.runtime_execution_started,
        not recall_view.output_created,
        not recall_view.persistent_external_store_read,
        not recall_view.corpus_loaded,
        not recall_view.vector_connected,
        not recall_view.frontend_started,
    ))

    return asdict(RuntimeMemorySameTraceRecall91Receipt(
        current_version=RUNTIME_MEMORY_SAME_TRACE_RECALL_9_1_VERSION,
        source_version=RUNTIME_MEMORY_SAME_TRACE_RECALL_9_1_SOURCE_VERSION,
        memory_source_version=MEMORY_RUNTIME_TRACE_RECALL_9_1_VERSION,
        source_runtime_memory_trace_write_9_0_ready=source_runtime_memory_trace_write_9_0_ready,
        written_memory_store_readable=written_memory_store_readable,
        source_runtime_trace_id=runtime_trace.trace_id,
        recall_query_created=recall_query_created,
        recall_guard_checked=recall_guard_checked,
        recall_guard_passed=recall_guard.guard_passed,
        same_trace_lookup_used=recall_guard.same_trace_lookup_used,
        recalled_trace_candidate_created=recalled_trace_candidate_created,
        recalled_trace_source_matches_written_trace=recalled_trace_source_matches_written_trace,
        recalled_trace_source_record_id=recall_candidate.source_record_id,
        recall_performed=recall_view.recall_performed,
        candidate_returned_to_runtime=recall_view.candidate_returned_to_runtime,
        derived_bias_created=recall_view.derived_bias_created,
        derived_bias_returned_to_runtime=recall_view.derived_bias_returned_to_runtime,
        runtime_bias_handoff_created=recall_view.runtime_bias_handoff_created,
        next_decision_candidate_influenced_by_recall=recall_view.next_decision_candidate_influenced_by_recall,
        runtime_execution_started=recall_view.runtime_execution_started,
        output_created=recall_view.output_created,
        persistent_external_store_read=recall_view.persistent_external_store_read,
        corpus_loaded=recall_view.corpus_loaded,
        vector_connected=recall_view.vector_connected,
        frontend_started=recall_view.frontend_started,
        runtime_memory_same_trace_recall_9_1_ready=ready,
        close_mode="same_runtime_trace_recalled_no_bias_return_no_runtime_influence",
    ))


def main() -> None:
    receipt = generate_runtime_memory_same_trace_recall_9_1_receipt()
    print("=" * 60)
    print("=== RUNTIME MEMORY SAME TRACE RECALL 9.1 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_memory_same_trace_recall_9_1_ready"]:
        print("RUNTIME-MEMORY-SAME-TRACE-RECALL-9.1 PASSED")
    else:
        print("RUNTIME-MEMORY-SAME-TRACE-RECALL-9.1 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
