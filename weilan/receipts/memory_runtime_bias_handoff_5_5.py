"""Receipt for MEMORY-RUNTIME-BIAS-HANDOFF-5.5."""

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
from weilan.memory.handoff import (
    MEMORY_RUNTIME_BIAS_HANDOFF_5_5_SOURCE_VERSION,
    MEMORY_RUNTIME_BIAS_HANDOFF_5_5_VERSION,
    build_memory_runtime_bias_handoff_envelope,
    build_memory_runtime_bias_handoff_guard,
    build_memory_runtime_bias_handoff_item,
)
from weilan.memory.recall import (
    build_memory_recall_bias,
    build_memory_recall_candidate,
    build_memory_recall_consumption_guard,
    build_memory_recall_consumption_record,
    build_memory_recall_context,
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
class MemoryRuntimeBiasHandoff55Receipt:
    current_version: str
    source_version: str
    source_memory_recall_consumption_5_4_ready: bool
    source_recall_context_loaded: bool
    source_recall_bias_loaded: bool
    source_consumption_record_loaded: bool
    handoff_guard_created: bool
    handoff_guard_passed: bool
    handoff_item_created: bool
    handoff_envelope_created: bool
    item_source_context_preserved: bool
    item_source_bias_preserved: bool
    item_source_consumption_preserved: bool
    envelope_source_consumption_preserved: bool
    bias_strength_preserved: bool
    bias_cap_preserved: bool
    payload_ref_only: bool
    handoff_item_count: int
    next_runtime_read_allowed: bool
    next_runtime_decision_not_executed: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    memory_runtime_bias_handoff_5_5_ready: bool
    close_mode: str


def _build_runtime_decision_chain_from_handoff(envelope: KernelVerifiedWirHandoffEnvelope):
    boundary = build_runtime_boundary(boundary_id="memory_runtime_bias_handoff_5_5:runtime_boundary")
    read_view = build_runtime_read_view_from_handoff(
        envelope,
        read_view_id="memory_runtime_bias_handoff_5_5:runtime_read_view",
    )
    context = build_runtime_control_context(
        boundary=boundary,
        read_view=read_view,
        context_id="memory_runtime_bias_handoff_5_5:runtime_context",
        context_mode="verified_handoff_read",
        blocked_reasons=(
            "next_runtime_decision_not_executed_in_5_5",
            "memory_runtime_bias_handoff_only",
        ),
    )
    decision = build_runtime_decision_from_read_view(
        context=context,
        decision_id="memory_runtime_bias_handoff_5_5:runtime_decision",
    )
    return read_view, context, decision


def build_memory_runtime_bias_handoff_5_5_sample() -> Dict[str, object]:
    """Build the real MEMORY-RUNTIME-BIAS-HANDOFF-5.5 object bundle."""

    _, _, kernel_handoff_envelope = build_kernel_verified_wir_handoff_sample()
    read_view, runtime_context, decision = _build_runtime_decision_chain_from_handoff(kernel_handoff_envelope)

    proposal = build_memory_commit_proposal(
        decision=decision,
        proposal_id="memory_runtime_bias_handoff_5_5:proposal",
    )
    commit_guard = build_memory_commit_guard(
        proposal=proposal,
        context=runtime_context,
        read_view=read_view,
        guard_id="memory_runtime_bias_handoff_5_5:commit_guard",
    )
    record = build_memory_commit_record(
        proposal=proposal,
        guard=commit_guard,
        record_id="memory_runtime_bias_handoff_5_5:record",
    )
    store_guard = build_memory_store_guard(
        record=record,
        guard_id="memory_runtime_bias_handoff_5_5:store_guard",
    )
    store_entry = build_memory_store_entry(
        record=record,
        guard=store_guard,
        entry_id="memory_runtime_bias_handoff_5_5:store_entry",
    )
    store = build_memory_store(
        entry=store_entry,
        store_id="memory_runtime_bias_handoff_5_5:store",
    )
    index_guard = build_memory_index_guard(
        store=store,
        guard_id="memory_runtime_bias_handoff_5_5:index_guard",
    )
    index_entry = build_memory_index_entry(
        store_entry=store_entry,
        guard=index_guard,
        index_entry_id="memory_runtime_bias_handoff_5_5:index_entry",
    )
    index = build_memory_index(
        index_entry=index_entry,
        index_id="memory_runtime_bias_handoff_5_5:index",
    )
    query = build_memory_recall_query(
        decision=decision,
        query_id="memory_runtime_bias_handoff_5_5:query",
    )
    recall_guard = build_memory_recall_guard(
        query=query,
        index=index,
        decision=decision,
        guard_id="memory_runtime_bias_handoff_5_5:recall_guard",
    )
    candidate = build_memory_recall_candidate(
        query=query,
        guard=recall_guard,
        index=index,
        candidate_id="memory_runtime_bias_handoff_5_5:candidate",
    )
    link = build_memory_recall_link(
        query=query,
        candidate=candidate,
        link_id="memory_runtime_bias_handoff_5_5:link",
    )
    consumption_guard = build_memory_recall_consumption_guard(
        link=link,
        candidate=candidate,
        decision=decision,
        guard_id="memory_runtime_bias_handoff_5_5:consumption_guard",
    )
    recall_context = build_memory_recall_context(
        link=link,
        candidate=candidate,
        guard=consumption_guard,
        context_id="memory_runtime_bias_handoff_5_5:recall_context",
    )
    recall_bias = build_memory_recall_bias(
        context=recall_context,
        bias_id="memory_runtime_bias_handoff_5_5:recall_bias",
    )
    consumption_record = build_memory_recall_consumption_record(
        context=recall_context,
        bias=recall_bias,
        consumption_id="memory_runtime_bias_handoff_5_5:consumption_record",
    )
    handoff_guard = build_memory_runtime_bias_handoff_guard(
        context=recall_context,
        bias=recall_bias,
        record=consumption_record,
    )
    handoff_item = build_memory_runtime_bias_handoff_item(
        context=recall_context,
        bias=recall_bias,
        record=consumption_record,
        guard=handoff_guard,
    )
    handoff_envelope = build_memory_runtime_bias_handoff_envelope(item=handoff_item)

    return {
        "kernel_handoff_envelope": kernel_handoff_envelope,
        "runtime_read_view": read_view,
        "runtime_context": runtime_context,
        "runtime_decision": decision,
        "memory_commit_proposal": proposal,
        "memory_commit_guard": commit_guard,
        "memory_commit_record": record,
        "memory_store_guard": store_guard,
        "memory_store_entry": store_entry,
        "memory_store": store,
        "memory_index_guard": index_guard,
        "memory_index_entry": index_entry,
        "memory_index": index,
        "memory_recall_query": query,
        "memory_recall_guard": recall_guard,
        "memory_recall_candidate": candidate,
        "memory_recall_link": link,
        "memory_recall_consumption_guard": consumption_guard,
        "memory_recall_context": recall_context,
        "memory_recall_bias": recall_bias,
        "memory_recall_consumption_record": consumption_record,
        "handoff_guard": handoff_guard,
        "handoff_item": handoff_item,
        "handoff_envelope": handoff_envelope,
    }


def generate_memory_runtime_bias_handoff_5_5_receipt() -> Dict[str, object]:
    """Generate the MEMORY-RUNTIME-BIAS-HANDOFF-5.5 receipt."""

    from weilan.receipts.memory_recall_consumption_5_4 import generate_memory_recall_consumption_5_4_receipt

    source_5_4 = generate_memory_recall_consumption_5_4_receipt()
    sample = build_memory_runtime_bias_handoff_5_5_sample()
    recall_context = sample["memory_recall_context"]
    recall_bias = sample["memory_recall_bias"]
    consumption_record = sample["memory_recall_consumption_record"]
    handoff_guard = sample["handoff_guard"]
    handoff_item = sample["handoff_item"]
    handoff_envelope = sample["handoff_envelope"]

    source_memory_recall_consumption_5_4_ready = bool(source_5_4.get("memory_recall_consumption_5_4_ready"))
    source_recall_context_loaded = bool(recall_context.context_ready)
    source_recall_bias_loaded = bool(
        recall_bias.bias_ready
        and recall_bias.bias_strength == source_5_4.get("bias_strength")
        and recall_bias.bias_cap == source_5_4.get("bias_cap")
    )
    source_consumption_record_loaded = bool(consumption_record.consumption_ready)

    handoff_guard_created = bool(handoff_guard.guard_id)
    handoff_guard_passed = handoff_guard.guard_passed
    handoff_item_created = handoff_item.item_ready
    handoff_envelope_created = handoff_envelope.handoff_ready

    item_source_context_preserved = bool(handoff_item.source_context_id == recall_context.context_id)
    item_source_bias_preserved = bool(handoff_item.source_bias_id == recall_bias.bias_id)
    item_source_consumption_preserved = bool(handoff_item.source_consumption_id == consumption_record.consumption_id)
    envelope_source_consumption_preserved = bool(handoff_envelope.source_consumption_id == consumption_record.consumption_id)

    bias_strength_preserved = bool(handoff_item.bias_strength == recall_bias.bias_strength)
    bias_cap_preserved = bool(handoff_item.bias_cap == recall_bias.bias_cap)
    payload_ref_only = handoff_item.payload_ref_only
    next_runtime_read_allowed = handoff_envelope.next_runtime_read_allowed
    next_runtime_decision_not_executed = not handoff_envelope.next_runtime_decision_executed
    output_not_created = not handoff_envelope.output_created
    corpus_not_loaded = not handoff_envelope.corpus_loaded
    vector_not_connected = not handoff_envelope.vector_connected
    frontend_not_started = not handoff_envelope.frontend_started

    ready = all((
        source_memory_recall_consumption_5_4_ready,
        source_recall_context_loaded,
        source_recall_bias_loaded,
        source_consumption_record_loaded,
        handoff_guard_created,
        handoff_guard_passed,
        handoff_item_created,
        handoff_envelope_created,
        item_source_context_preserved,
        item_source_bias_preserved,
        item_source_consumption_preserved,
        envelope_source_consumption_preserved,
        bias_strength_preserved,
        bias_cap_preserved,
        payload_ref_only,
        handoff_envelope.handoff_item_count == 1,
        next_runtime_read_allowed,
        next_runtime_decision_not_executed,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(MemoryRuntimeBiasHandoff55Receipt(
        current_version=MEMORY_RUNTIME_BIAS_HANDOFF_5_5_VERSION,
        source_version=MEMORY_RUNTIME_BIAS_HANDOFF_5_5_SOURCE_VERSION,
        source_memory_recall_consumption_5_4_ready=source_memory_recall_consumption_5_4_ready,
        source_recall_context_loaded=source_recall_context_loaded,
        source_recall_bias_loaded=source_recall_bias_loaded,
        source_consumption_record_loaded=source_consumption_record_loaded,
        handoff_guard_created=handoff_guard_created,
        handoff_guard_passed=handoff_guard_passed,
        handoff_item_created=handoff_item_created,
        handoff_envelope_created=handoff_envelope_created,
        item_source_context_preserved=item_source_context_preserved,
        item_source_bias_preserved=item_source_bias_preserved,
        item_source_consumption_preserved=item_source_consumption_preserved,
        envelope_source_consumption_preserved=envelope_source_consumption_preserved,
        bias_strength_preserved=bias_strength_preserved,
        bias_cap_preserved=bias_cap_preserved,
        payload_ref_only=payload_ref_only,
        handoff_item_count=handoff_envelope.handoff_item_count,
        next_runtime_read_allowed=next_runtime_read_allowed,
        next_runtime_decision_not_executed=next_runtime_decision_not_executed,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        memory_runtime_bias_handoff_5_5_ready=ready,
        close_mode="memory_runtime_bias_handoff_5_5_next_runtime_read_envelope_only",
    ))


def main() -> None:
    receipt = generate_memory_runtime_bias_handoff_5_5_receipt()
    print("=== MEMORY RUNTIME BIAS HANDOFF 5.5 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
