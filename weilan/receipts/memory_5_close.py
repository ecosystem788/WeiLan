"""Close receipt for MEMORY round 5."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.memory_runtime_bias_handoff_5_5 import (
    build_memory_runtime_bias_handoff_5_5_sample,
)

MEMORY_5_CLOSE_VERSION = "MEMORY-5.close"
MEMORY_5_CLOSE_SOURCE_VERSION = "MEMORY-RUNTIME-BIAS-HANDOFF-5.5"


@dataclass(frozen=True)
class Memory5CloseReceipt:
    current_version: str
    source_version: str
    memory_commit_gate_5_0_ready: bool
    memory_store_5_1_ready: bool
    memory_index_5_2_ready: bool
    memory_recall_link_5_3_ready: bool
    memory_recall_consumption_5_4_ready: bool
    memory_runtime_bias_handoff_5_5_ready: bool
    commit_store_index_layer_ready: bool
    recall_layer_ready: bool
    handoff_layer_ready: bool
    memory_first_segment_closed: bool
    runtime_bias_handoff_ready: bool
    next_runtime_read_allowed: bool
    next_runtime_decision_not_executed: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    memory_5_close_ready: bool
    close_mode: str


def generate_memory_5_close_receipt() -> Dict[str, object]:
    """Generate the MEMORY-5.close receipt from one machine sample chain.

    The old close receipt recursively called 5.0, 5.1, 5.2, 5.3, 5.4 and
    5.5 receipts. Each lower receipt rebuilt its own source chain, making close
    verification unusably slow. This close gate reads the actual objects from a
    single 5.5 sample chain instead.
    """

    sample = build_memory_runtime_bias_handoff_5_5_sample()
    proposal = sample["memory_commit_proposal"]
    commit_guard = sample["memory_commit_guard"]
    record = sample["memory_commit_record"]
    store_guard = sample["memory_store_guard"]
    store_entry = sample["memory_store_entry"]
    store = sample["memory_store"]
    index_guard = sample["memory_index_guard"]
    index_entry = sample["memory_index_entry"]
    index = sample["memory_index"]
    recall_query = sample["memory_recall_query"]
    recall_guard = sample["memory_recall_guard"]
    recall_candidate = sample["memory_recall_candidate"]
    recall_link = sample["memory_recall_link"]
    consumption_guard = sample["memory_recall_consumption_guard"]
    recall_context = sample["memory_recall_context"]
    recall_bias = sample["memory_recall_bias"]
    consumption_record = sample["memory_recall_consumption_record"]
    handoff_guard = sample["handoff_guard"]
    handoff_item = sample["handoff_item"]
    handoff_envelope = sample["handoff_envelope"]

    memory_commit_gate_5_0_ready = all((
        proposal.proposal_ready,
        commit_guard.guard_passed,
        record.record_ready,
        record.append_only,
        record.payload_ref_only,
        not record.persistent_store_written,
        not record.memory_overwritten,
        not record.memory_recall_started,
        not record.memory_consolidation_started,
        not record.output_created,
        not record.corpus_loaded,
        not record.vector_connected,
        not record.frontend_started,
    ))
    memory_store_5_1_ready = all((
        memory_commit_gate_5_0_ready,
        store_guard.guard_passed,
        store_entry.entry_ready,
        store.store_ready,
        store.store_entry_count == 1,
        store.append_only,
        store.payload_ref_only,
        store.internal_store_written,
        not store.persistent_external_store_written,
        store.memory_overwrite_blocked,
        not store.memory_recall_started,
        not store.memory_consolidation_started,
        not store.output_created,
        not store.corpus_loaded,
        not store.vector_connected,
        not store.frontend_started,
    ))
    memory_index_5_2_ready = all((
        memory_store_5_1_ready,
        index_guard.guard_passed,
        index_entry.entry_ready,
        index.index_ready,
        index.index_entry_count == 1,
        bool(index.by_entry_id),
        bool(index.by_record_id),
        bool(index.by_decision_type),
        bool(index.by_reason_code),
        bool(index.by_commit_kind),
        not index.recall_started,
        not index.consolidation_started,
        not index.output_created,
        not index.corpus_loaded,
        not index.vector_connected,
        not index.frontend_started,
    ))
    memory_recall_link_5_3_ready = all((
        memory_index_5_2_ready,
        recall_query.query_ready,
        recall_guard.guard_passed,
        recall_candidate.candidate_ready,
        recall_candidate.payload_ref_only,
        recall_link.link_ready,
        not recall_link.candidate_returned_to_runtime,
        not recall_link.runtime_decision_modified,
        not recall_link.memory_write_performed,
        not recall_link.memory_consolidation_started,
        not recall_link.output_created,
        not recall_link.corpus_loaded,
        not recall_link.vector_connected,
        not recall_link.frontend_started,
    ))
    memory_recall_consumption_5_4_ready = all((
        memory_recall_link_5_3_ready,
        consumption_guard.guard_passed,
        recall_context.context_ready,
        recall_context.payload_ref_only,
        recall_bias.bias_ready,
        0.0 < recall_bias.bias_strength <= recall_bias.bias_cap,
        not recall_bias.decision_override_allowed,
        consumption_record.consumption_ready,
        not consumption_record.runtime_decision_modified,
        not consumption_record.memory_write_performed,
        not consumption_record.memory_consolidation_started,
        not consumption_record.output_created,
        not consumption_record.corpus_loaded,
        not consumption_record.vector_connected,
        not consumption_record.frontend_started,
    ))
    memory_runtime_bias_handoff_5_5_ready = all((
        memory_recall_consumption_5_4_ready,
        handoff_guard.guard_passed,
        handoff_item.item_ready,
        handoff_item.payload_ref_only,
        handoff_item.bias_strength == recall_bias.bias_strength,
        handoff_item.bias_cap == recall_bias.bias_cap,
        handoff_envelope.handoff_ready,
        handoff_envelope.handoff_item_count == 1,
        handoff_envelope.next_runtime_read_allowed,
        not handoff_envelope.next_runtime_decision_executed,
        not handoff_envelope.output_created,
        not handoff_envelope.corpus_loaded,
        not handoff_envelope.vector_connected,
        not handoff_envelope.frontend_started,
    ))

    commit_store_index_layer_ready = all((
        memory_commit_gate_5_0_ready,
        memory_store_5_1_ready,
        memory_index_5_2_ready,
    ))
    recall_layer_ready = all((
        memory_recall_link_5_3_ready,
        memory_recall_consumption_5_4_ready,
    ))
    handoff_layer_ready = memory_runtime_bias_handoff_5_5_ready

    runtime_bias_handoff_ready = bool(
        memory_runtime_bias_handoff_5_5_ready
        and handoff_envelope.handoff_item_count == 1
        and handoff_item.payload_ref_only
        and handoff_item.bias_strength == recall_bias.bias_strength
        and handoff_item.bias_cap == recall_bias.bias_cap
    )
    next_runtime_read_allowed = bool(handoff_envelope.next_runtime_read_allowed)
    next_runtime_decision_not_executed = not handoff_envelope.next_runtime_decision_executed
    output_not_created = not handoff_envelope.output_created
    corpus_not_loaded = not handoff_envelope.corpus_loaded
    vector_not_connected = not handoff_envelope.vector_connected
    frontend_not_started = not handoff_envelope.frontend_started

    memory_first_segment_closed = all((
        commit_store_index_layer_ready,
        recall_layer_ready,
        handoff_layer_ready,
        runtime_bias_handoff_ready,
        next_runtime_read_allowed,
        next_runtime_decision_not_executed,
    ))

    ready = all((
        memory_first_segment_closed,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(Memory5CloseReceipt(
        current_version=MEMORY_5_CLOSE_VERSION,
        source_version=MEMORY_5_CLOSE_SOURCE_VERSION,
        memory_commit_gate_5_0_ready=memory_commit_gate_5_0_ready,
        memory_store_5_1_ready=memory_store_5_1_ready,
        memory_index_5_2_ready=memory_index_5_2_ready,
        memory_recall_link_5_3_ready=memory_recall_link_5_3_ready,
        memory_recall_consumption_5_4_ready=memory_recall_consumption_5_4_ready,
        memory_runtime_bias_handoff_5_5_ready=memory_runtime_bias_handoff_5_5_ready,
        commit_store_index_layer_ready=commit_store_index_layer_ready,
        recall_layer_ready=recall_layer_ready,
        handoff_layer_ready=handoff_layer_ready,
        memory_first_segment_closed=memory_first_segment_closed,
        runtime_bias_handoff_ready=runtime_bias_handoff_ready,
        next_runtime_read_allowed=next_runtime_read_allowed,
        next_runtime_decision_not_executed=next_runtime_decision_not_executed,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        memory_5_close_ready=ready,
        close_mode="memory_5_close_commit_store_index_recall_consumption_handoff",
    ))


def main() -> None:
    receipt = generate_memory_5_close_receipt()
    print("=== MEMORY 5 CLOSE RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
