"""Receipt for RUNTIME-MEMORY-TRACE-WRITE-9.0."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.memory.trace_write import (
    MEMORY_RUNTIME_TRACE_WRITE_9_0_VERSION,
    build_memory_runtime_trace_commit_guard,
    build_memory_runtime_trace_store,
    build_memory_runtime_trace_store_entry,
    build_memory_runtime_trace_write_record,
)
from weilan.receipts.runtime_bias_next_decision_influence_8_0 import (
    build_runtime_bias_next_decision_influence_8_0_sample,
    generate_runtime_bias_next_decision_influence_8_0_receipt,
)
from weilan.runtime.memory_trace_write import (
    RUNTIME_MEMORY_TRACE_WRITE_9_0_SOURCE_VERSION,
    RUNTIME_MEMORY_TRACE_WRITE_9_0_VERSION,
    build_runtime_memory_trace_for_write,
    build_runtime_memory_trace_write_guard,
    build_runtime_memory_write_intent,
)


@dataclass(frozen=True)
class RuntimeMemoryTraceWrite90Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_8_0_ready: bool
    runtime_trace_readable: bool
    source_runtime_trace_id: str
    source_8_0_view_id: str
    memory_write_candidate_created: bool
    memory_commit_guard_checked: bool
    memory_commit_guard_passed: bool
    memory_write_record_created: bool
    memory_store_entry_created: bool
    memory_store_created: bool
    memory_write_performed: bool
    internal_memory_store_written: bool
    persistent_external_store_written: bool
    written_memory_item_source_is_runtime_trace: bool
    written_memory_item_source_trace_kind: str
    recall_performed: bool
    derived_bias_returned_to_runtime: bool
    next_decision_candidate_influenced_by_recall: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_memory_trace_write_9_0_ready: bool
    close_mode: str


def build_runtime_memory_trace_write_9_0_sample() -> Dict[str, object]:
    """Build the real 9.0 runtime trace write object bundle."""

    sample = build_runtime_bias_next_decision_influence_8_0_sample()
    influence_view = sample["runtime_bias_next_decision_influence_view"]

    runtime_trace = build_runtime_memory_trace_for_write(
        influence_view=influence_view,
    )
    write_intent = build_runtime_memory_write_intent(
        trace=runtime_trace,
    )
    runtime_guard = build_runtime_memory_trace_write_guard(
        trace=runtime_trace,
        intent=write_intent,
    )
    memory_guard = build_memory_runtime_trace_commit_guard(
        trace=runtime_trace,
        intent=write_intent,
        runtime_guard=runtime_guard,
    )
    memory_record = build_memory_runtime_trace_write_record(
        trace=runtime_trace,
        intent=write_intent,
        memory_guard=memory_guard,
    )
    memory_store_entry = build_memory_runtime_trace_store_entry(
        record=memory_record,
    )
    memory_store = build_memory_runtime_trace_store(
        entry=memory_store_entry,
    )

    sample.update({
        "runtime_memory_trace_for_write": runtime_trace,
        "runtime_memory_write_intent": write_intent,
        "runtime_memory_trace_write_guard": runtime_guard,
        "memory_runtime_trace_commit_guard": memory_guard,
        "memory_runtime_trace_write_record": memory_record,
        "memory_runtime_trace_store_entry": memory_store_entry,
        "memory_runtime_trace_store": memory_store,
    })
    return sample


def generate_runtime_memory_trace_write_9_0_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-MEMORY-TRACE-WRITE-9.0 receipt."""

    source_8_0 = generate_runtime_bias_next_decision_influence_8_0_receipt()
    sample = build_runtime_memory_trace_write_9_0_sample()

    runtime_trace = sample["runtime_memory_trace_for_write"]
    write_intent = sample["runtime_memory_write_intent"]
    runtime_guard = sample["runtime_memory_trace_write_guard"]
    memory_guard = sample["memory_runtime_trace_commit_guard"]
    memory_record = sample["memory_runtime_trace_write_record"]
    memory_store_entry = sample["memory_runtime_trace_store_entry"]
    memory_store = sample["memory_runtime_trace_store"]

    source_runtime_bias_8_0_ready = bool(source_8_0["runtime_bias_next_decision_influence_8_0_ready"])
    memory_write_candidate_created = bool(write_intent.intent_ready)
    memory_commit_guard_checked = bool(
        memory_guard.guard_id
        and memory_guard.source_runtime_trace_id == runtime_trace.trace_id
        and memory_guard.source_write_intent_id == write_intent.intent_id
    )
    memory_write_record_created = bool(memory_record.record_ready)
    memory_store_entry_created = bool(memory_store_entry.entry_ready)
    memory_store_created = bool(memory_store.store_ready)
    memory_write_performed = bool(memory_store.memory_write_performed and memory_store.internal_store_written)
    written_memory_item_source_is_runtime_trace = bool(
        memory_store.entries
        and memory_store.entries[0].source_runtime_trace_id == runtime_trace.trace_id
        and memory_record.source_runtime_trace_id == runtime_trace.trace_id
        and memory_store.entries[0].source_record_id == memory_record.record_id
    )

    recall_performed = memory_store.recall_performed
    derived_bias_returned_to_runtime = memory_store.derived_bias_returned_to_runtime
    next_decision_candidate_influenced_by_recall = memory_store.next_decision_candidate_influenced_by_recall
    runtime_execution_started = memory_store.runtime_execution_started
    output_created = memory_store.output_created
    corpus_loaded = memory_store.corpus_loaded
    vector_connected = memory_store.vector_connected
    frontend_started = memory_store.frontend_started

    ready = all((
        source_runtime_bias_8_0_ready,
        runtime_trace.trace_ready,
        runtime_guard.guard_passed,
        memory_write_candidate_created,
        memory_commit_guard_checked,
        memory_guard.guard_passed,
        memory_write_record_created,
        memory_store_entry_created,
        memory_store_created,
        memory_write_performed,
        written_memory_item_source_is_runtime_trace,
        memory_store.append_only,
        memory_store.payload_ref_only,
        not memory_store.persistent_external_store_written,
        not recall_performed,
        not derived_bias_returned_to_runtime,
        not next_decision_candidate_influenced_by_recall,
        not runtime_execution_started,
        not output_created,
        not corpus_loaded,
        not vector_connected,
        not frontend_started,
    ))

    return asdict(RuntimeMemoryTraceWrite90Receipt(
        current_version=RUNTIME_MEMORY_TRACE_WRITE_9_0_VERSION,
        source_version=RUNTIME_MEMORY_TRACE_WRITE_9_0_SOURCE_VERSION,
        source_runtime_bias_8_0_ready=source_runtime_bias_8_0_ready,
        runtime_trace_readable=runtime_trace.trace_ready,
        source_runtime_trace_id=runtime_trace.trace_id,
        source_8_0_view_id=runtime_trace.source_8_0_view_id,
        memory_write_candidate_created=memory_write_candidate_created,
        memory_commit_guard_checked=memory_commit_guard_checked,
        memory_commit_guard_passed=memory_guard.guard_passed,
        memory_write_record_created=memory_write_record_created,
        memory_store_entry_created=memory_store_entry_created,
        memory_store_created=memory_store_created,
        memory_write_performed=memory_write_performed,
        internal_memory_store_written=memory_store.internal_store_written,
        persistent_external_store_written=memory_store.persistent_external_store_written,
        written_memory_item_source_is_runtime_trace=written_memory_item_source_is_runtime_trace,
        written_memory_item_source_trace_kind=memory_store.entries[0].trace_kind if memory_store.entries else "",
        recall_performed=recall_performed,
        derived_bias_returned_to_runtime=derived_bias_returned_to_runtime,
        next_decision_candidate_influenced_by_recall=next_decision_candidate_influenced_by_recall,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        runtime_memory_trace_write_9_0_ready=ready,
        close_mode="runtime_trace_written_to_internal_memory_no_recall_no_bias_return",
    ))


def main() -> None:
    receipt = generate_runtime_memory_trace_write_9_0_receipt()
    print("=" * 60)
    print("=== RUNTIME MEMORY TRACE WRITE 9.0 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_memory_trace_write_9_0_ready"]:
        print("RUNTIME-MEMORY-TRACE-WRITE-9.0 PASSED")
    else:
        print("RUNTIME-MEMORY-TRACE-WRITE-9.0 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
