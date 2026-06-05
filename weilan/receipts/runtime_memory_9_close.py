"""Close receipt for RUNTIME-MEMORY 9.x minimal loop."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.runtime_memory_loop_influence_9_3 import (
    build_runtime_memory_loop_influence_9_3_sample,
)
from weilan.runtime.memory_loop_influence import RUNTIME_MEMORY_LOOP_INFLUENCE_9_3_VERSION

RUNTIME_MEMORY_9_CLOSE_VERSION = "RUNTIME-MEMORY-9.close"
RUNTIME_MEMORY_9_CLOSE_SOURCE_VERSION = RUNTIME_MEMORY_LOOP_INFLUENCE_9_3_VERSION


@dataclass(frozen=True)
class RuntimeMemory9CloseReceipt:
    current_version: str
    source_version: str
    source_runtime_memory_loop_influence_9_3_ready: bool
    runtime_memory_trace_write_9_0_ready: bool
    runtime_memory_same_trace_recall_9_1_ready: bool
    runtime_memory_derived_bias_handoff_9_2_ready: bool
    runtime_memory_loop_influence_9_3_ready: bool
    runtime_trace_written_to_memory: bool
    internal_memory_store_written: bool
    written_memory_item_source_is_runtime_trace: bool
    recall_reads_same_trace: bool
    recall_performed: bool
    recalled_trace_source_matches_written_trace: bool
    derived_bias_created: bool
    derived_bias_returns_to_runtime: bool
    derived_bias_source_is_recalled_trace: bool
    next_runtime_read_allowed: bool
    derived_bias_read_by_runtime: bool
    anti_monopoly_guard_checked: bool
    influence_within_cap: bool
    loop_candidate_influenced_by_recall: bool
    next_decision_candidate_influenced_by_recall: bool
    baseline_candidate_score: float
    loop_influenced_candidate_score: float
    candidate_score_changed: bool
    source_runtime_trace_id: str
    same_source_trace_preserved_across_loop: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed_again: bool
    persistent_external_store_written: bool
    persistent_external_store_read: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    receipt_sample_chain_used_as_loop: bool
    runtime_memory_minimal_loop_ready: bool
    runtime_memory_9_close_ready: bool
    close_mode: str


def generate_runtime_memory_9_close_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-MEMORY-9.close receipt from one 9.3 object chain."""

    sample = build_runtime_memory_loop_influence_9_3_sample()

    runtime_trace = sample["runtime_memory_trace_for_write"]
    write_intent = sample["runtime_memory_write_intent"]
    runtime_write_guard = sample["runtime_memory_trace_write_guard"]
    memory_commit_guard = sample["memory_runtime_trace_commit_guard"]
    memory_record = sample["memory_runtime_trace_write_record"]
    memory_store_entry = sample["memory_runtime_trace_store_entry"]
    memory_store = sample["memory_runtime_trace_store"]

    recall_query = sample["memory_runtime_trace_recall_query"]
    recall_guard = sample["memory_runtime_trace_recall_guard"]
    recall_candidate = sample["memory_runtime_trace_recall_candidate"]
    recall_view = sample["memory_runtime_trace_recall_view"]

    derived_bias_guard = sample["memory_runtime_trace_derived_bias_guard"]
    derived_bias = sample["memory_runtime_trace_derived_bias"]
    handoff_item = sample["memory_runtime_trace_derived_bias_handoff_item"]
    handoff_envelope = sample["memory_runtime_trace_derived_bias_handoff_envelope"]

    derived_bias_read = sample["runtime_memory_derived_bias_read"]
    influence_guard = sample["runtime_memory_loop_influence_guard"]
    baseline_candidate = sample["runtime_memory_loop_baseline_candidate"]
    loop_influenced_candidate = sample["runtime_memory_loop_influenced_candidate"]
    loop_influence_view = sample["runtime_memory_loop_influence_view"]

    runtime_trace_written_to_memory = bool(
        runtime_trace.trace_ready
        and write_intent.intent_ready
        and runtime_write_guard.guard_passed
        and memory_commit_guard.guard_passed
        and memory_record.record_ready
        and memory_store_entry.entry_ready
        and memory_store.store_ready
        and memory_store.store_entry_count == 1
        and memory_store.internal_store_written
        and memory_store.memory_write_performed
        and memory_store.entries
        and memory_store.entries[0].source_runtime_trace_id == runtime_trace.trace_id
    )
    internal_memory_store_written = bool(
        memory_store.internal_store_written
        and memory_store.append_only
        and memory_store.payload_ref_only
    )
    written_memory_item_source_is_runtime_trace = bool(
        runtime_trace_written_to_memory
        and memory_record.source_runtime_trace_id == runtime_trace.trace_id
        and memory_store_entry.source_runtime_trace_id == runtime_trace.trace_id
        and memory_store.entries[0].source_record_id == memory_record.record_id
    )
    runtime_memory_trace_write_9_0_ready = all((
        runtime_trace_written_to_memory,
        internal_memory_store_written,
        written_memory_item_source_is_runtime_trace,
        not memory_store.persistent_external_store_written,
        not memory_store.recall_performed,
        not memory_store.derived_bias_returned_to_runtime,
        not memory_store.next_decision_candidate_influenced_by_recall,
        not memory_store.runtime_execution_started,
        not memory_store.output_created,
        not memory_store.corpus_loaded,
        not memory_store.vector_connected,
        not memory_store.frontend_started,
    ))

    recall_reads_same_trace = bool(
        recall_query.query_ready
        and recall_guard.guard_passed
        and recall_guard.same_trace_lookup_used
        and recall_guard.source_trace_present_in_store
        and recall_candidate.candidate_ready
        and recall_candidate.source_runtime_trace_id == runtime_trace.trace_id
        and recall_view.written_runtime_trace_id == runtime_trace.trace_id
        and recall_view.recalled_runtime_trace_id == runtime_trace.trace_id
    )
    recall_performed = bool(recall_view.recall_performed)
    recalled_trace_source_matches_written_trace = bool(
        recall_view.recalled_trace_source_matches_written_trace
        and recall_candidate.source_record_id == memory_store_entry.source_record_id
    )
    runtime_memory_same_trace_recall_9_1_ready = all((
        runtime_memory_trace_write_9_0_ready,
        recall_reads_same_trace,
        recall_performed,
        recalled_trace_source_matches_written_trace,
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

    derived_bias_created = bool(derived_bias.bias_ready)
    derived_bias_source_is_recalled_trace = bool(
        derived_bias.source_recall_candidate_id == recall_candidate.candidate_id
        and derived_bias.source_runtime_trace_id == recall_candidate.source_runtime_trace_id
        and handoff_item.source_runtime_trace_id == derived_bias.source_runtime_trace_id
        and handoff_envelope.source_runtime_trace_id == derived_bias.source_runtime_trace_id
    )
    derived_bias_returns_to_runtime = bool(
        handoff_item.item_ready
        and handoff_envelope.handoff_ready
        and handoff_envelope.handoff_item_count == 1
        and handoff_envelope.derived_bias_returned_to_runtime
    )
    next_runtime_read_allowed = bool(handoff_envelope.next_runtime_read_allowed)
    runtime_memory_derived_bias_handoff_9_2_ready = all((
        runtime_memory_same_trace_recall_9_1_ready,
        derived_bias_guard.guard_passed,
        derived_bias_guard.same_trace_recall_candidate_readable,
        derived_bias_guard.recalled_trace_source_matches_written_trace,
        derived_bias_created,
        derived_bias_source_is_recalled_trace,
        0.0 < derived_bias.bias_strength <= derived_bias.bias_cap,
        derived_bias_returns_to_runtime,
        next_runtime_read_allowed,
        not handoff_envelope.next_decision_candidate_influenced_by_recall,
        not handoff_envelope.runtime_decision_finalized,
        not handoff_envelope.runtime_execution_started,
        not handoff_envelope.memory_write_performed_again,
        not handoff_envelope.output_created,
        not handoff_envelope.corpus_loaded,
        not handoff_envelope.vector_connected,
        not handoff_envelope.frontend_started,
    ))

    derived_bias_read_by_runtime = bool(
        derived_bias_read.read_ready
        and derived_bias_read.derived_bias_read_by_runtime
        and derived_bias_read.source_runtime_trace_id == runtime_trace.trace_id
    )
    anti_monopoly_guard_checked = bool(influence_guard.anti_monopoly_guard_checked)
    influence_within_cap = bool(influence_guard.influence_within_cap)
    loop_candidate_influenced_by_recall = bool(
        loop_influence_view.next_decision_candidate_influenced_by_recall
    )
    candidate_score_changed = bool(
        baseline_candidate.final_score != loop_influenced_candidate.final_score
        and loop_influenced_candidate.final_score > baseline_candidate.final_score
    )
    runtime_memory_loop_influence_9_3_ready = all((
        runtime_memory_derived_bias_handoff_9_2_ready,
        derived_bias_read_by_runtime,
        loop_influence_view.loop_influence_view_ready,
        loop_influence_view.derived_bias_handoff_readable,
        loop_influence_view.derived_bias_source_is_recalled_trace,
        loop_influence_view.derived_bias_strength_within_cap,
        anti_monopoly_guard_checked,
        influence_within_cap,
        baseline_candidate.candidate_ready,
        loop_influenced_candidate.candidate_ready,
        loop_candidate_influenced_by_recall,
        candidate_score_changed,
        not loop_influence_view.runtime_decision_finalized,
        not loop_influence_view.runtime_execution_started,
        not loop_influence_view.memory_write_performed_again,
        not loop_influence_view.output_created,
        not loop_influence_view.corpus_loaded,
        not loop_influence_view.vector_connected,
        not loop_influence_view.frontend_started,
    ))

    same_source_trace_preserved_across_loop = bool(
        runtime_trace.trace_id
        == memory_store_entry.source_runtime_trace_id
        == recall_candidate.source_runtime_trace_id
        == derived_bias.source_runtime_trace_id
        == handoff_envelope.source_runtime_trace_id
        == derived_bias_read.source_runtime_trace_id
        == loop_influence_view.source_runtime_trace_id
    )
    runtime_decision_finalized = bool(
        handoff_envelope.runtime_decision_finalized
        or loop_influence_view.runtime_decision_finalized
    )
    runtime_execution_started = bool(
        memory_store.runtime_execution_started
        or recall_view.runtime_execution_started
        or handoff_envelope.runtime_execution_started
        or loop_influence_view.runtime_execution_started
    )
    memory_write_performed_again = bool(
        handoff_envelope.memory_write_performed_again
        or loop_influence_view.memory_write_performed_again
    )
    persistent_external_store_written = bool(
        memory_record.persistent_external_store_written
        or memory_store.persistent_external_store_written
    )
    persistent_external_store_read = bool(
        recall_query.persistent_external_store_read
        or recall_view.persistent_external_store_read
    )
    output_created = bool(
        memory_record.output_created
        or memory_store.output_created
        or recall_view.output_created
        or handoff_envelope.output_created
        or loop_influence_view.output_created
    )
    corpus_loaded = bool(
        memory_store.corpus_loaded
        or recall_view.corpus_loaded
        or handoff_envelope.corpus_loaded
        or loop_influence_view.corpus_loaded
    )
    vector_connected = bool(
        memory_store.vector_connected
        or recall_view.vector_connected
        or handoff_envelope.vector_connected
        or loop_influence_view.vector_connected
    )
    frontend_started = bool(
        memory_store.frontend_started
        or recall_view.frontend_started
        or handoff_envelope.frontend_started
        or loop_influence_view.frontend_started
    )

    receipt_sample_chain_used_as_loop = False
    runtime_memory_minimal_loop_ready = all((
        runtime_memory_trace_write_9_0_ready,
        runtime_memory_same_trace_recall_9_1_ready,
        runtime_memory_derived_bias_handoff_9_2_ready,
        runtime_memory_loop_influence_9_3_ready,
        runtime_trace_written_to_memory,
        recall_reads_same_trace,
        derived_bias_returns_to_runtime,
        derived_bias_read_by_runtime,
        loop_candidate_influenced_by_recall,
        candidate_score_changed,
        same_source_trace_preserved_across_loop,
        not receipt_sample_chain_used_as_loop,
        not runtime_decision_finalized,
        not runtime_execution_started,
        not memory_write_performed_again,
        not persistent_external_store_written,
        not persistent_external_store_read,
        not output_created,
        not corpus_loaded,
        not vector_connected,
        not frontend_started,
    ))

    ready = bool(runtime_memory_minimal_loop_ready)

    return asdict(RuntimeMemory9CloseReceipt(
        current_version=RUNTIME_MEMORY_9_CLOSE_VERSION,
        source_version=RUNTIME_MEMORY_9_CLOSE_SOURCE_VERSION,
        source_runtime_memory_loop_influence_9_3_ready=runtime_memory_loop_influence_9_3_ready,
        runtime_memory_trace_write_9_0_ready=runtime_memory_trace_write_9_0_ready,
        runtime_memory_same_trace_recall_9_1_ready=runtime_memory_same_trace_recall_9_1_ready,
        runtime_memory_derived_bias_handoff_9_2_ready=runtime_memory_derived_bias_handoff_9_2_ready,
        runtime_memory_loop_influence_9_3_ready=runtime_memory_loop_influence_9_3_ready,
        runtime_trace_written_to_memory=runtime_trace_written_to_memory,
        internal_memory_store_written=internal_memory_store_written,
        written_memory_item_source_is_runtime_trace=written_memory_item_source_is_runtime_trace,
        recall_reads_same_trace=recall_reads_same_trace,
        recall_performed=recall_performed,
        recalled_trace_source_matches_written_trace=recalled_trace_source_matches_written_trace,
        derived_bias_created=derived_bias_created,
        derived_bias_returns_to_runtime=derived_bias_returns_to_runtime,
        derived_bias_source_is_recalled_trace=derived_bias_source_is_recalled_trace,
        next_runtime_read_allowed=next_runtime_read_allowed,
        derived_bias_read_by_runtime=derived_bias_read_by_runtime,
        anti_monopoly_guard_checked=anti_monopoly_guard_checked,
        influence_within_cap=influence_within_cap,
        loop_candidate_influenced_by_recall=loop_candidate_influenced_by_recall,
        next_decision_candidate_influenced_by_recall=loop_candidate_influenced_by_recall,
        baseline_candidate_score=baseline_candidate.final_score,
        loop_influenced_candidate_score=loop_influenced_candidate.final_score,
        candidate_score_changed=candidate_score_changed,
        source_runtime_trace_id=runtime_trace.trace_id,
        same_source_trace_preserved_across_loop=same_source_trace_preserved_across_loop,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        memory_write_performed_again=memory_write_performed_again,
        persistent_external_store_written=persistent_external_store_written,
        persistent_external_store_read=persistent_external_store_read,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        receipt_sample_chain_used_as_loop=receipt_sample_chain_used_as_loop,
        runtime_memory_minimal_loop_ready=runtime_memory_minimal_loop_ready,
        runtime_memory_9_close_ready=ready,
        close_mode="runtime_memory_9_close_write_recall_bias_handoff_candidate_influence",
    ))


def main() -> None:
    receipt = generate_runtime_memory_9_close_receipt()
    print("=" * 60)
    print("=== RUNTIME MEMORY 9 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_memory_9_close_ready"]:
        print("RUNTIME-MEMORY-9.close PASSED")
    else:
        print("RUNTIME-MEMORY-9.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
