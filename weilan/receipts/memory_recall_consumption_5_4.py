"""Receipt for MEMORY-RECALL-CONSUMPTION-5.4."""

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
    MEMORY_RECALL_CONSUMPTION_5_4_SOURCE_VERSION,
    MEMORY_RECALL_CONSUMPTION_5_4_VERSION,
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
class MemoryRecallConsumption54Receipt:
    current_version: str
    source_version: str
    source_memory_recall_link_5_3_ready: bool
    source_recall_link_loaded: bool
    source_recall_candidate_loaded: bool
    source_runtime_decision_loaded: bool
    consumption_guard_created: bool
    consumption_guard_passed: bool
    recall_context_created: bool
    recall_bias_created: bool
    consumption_record_created: bool
    context_source_link_preserved: bool
    context_source_candidate_preserved: bool
    context_source_record_preserved: bool
    bias_source_context_preserved: bool
    record_source_context_preserved: bool
    record_source_bias_preserved: bool
    payload_ref_only: bool
    bias_strength: float
    bias_cap: float
    bias_strength_within_cap: bool
    decision_override_blocked: bool
    runtime_decision_not_modified: bool
    memory_write_not_performed: bool
    memory_consolidation_not_started: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    memory_recall_consumption_5_4_ready: bool
    close_mode: str


def _build_runtime_decision_chain_from_handoff(envelope: KernelVerifiedWirHandoffEnvelope):
    """Build the runtime decision chain for 5.4 input."""

    boundary = build_runtime_boundary(boundary_id="memory_recall_consumption_5_4:runtime_boundary")
    read_view = build_runtime_read_view_from_handoff(
        envelope,
        read_view_id="memory_recall_consumption_5_4:runtime_read_view",
    )
    context = build_runtime_control_context(
        boundary=boundary,
        read_view=read_view,
        context_id="memory_recall_consumption_5_4:runtime_context",
        context_mode="verified_handoff_read",
        blocked_reasons=(
            "decision_override_not_allowed_in_5_4",
            "memory_write_not_allowed_in_5_4",
            "output_not_allowed_in_5_4",
        ),
    )
    decision = build_runtime_decision_from_read_view(
        context=context,
        decision_id="memory_recall_consumption_5_4:runtime_decision",
    )
    return read_view, context, decision


def generate_memory_recall_consumption_5_4_receipt() -> Dict[str, object]:
    """Generate the MEMORY-RECALL-CONSUMPTION-5.4 receipt."""

    from weilan.receipts.memory_recall_link_5_3 import generate_memory_recall_link_5_3_receipt

    source_5_3 = generate_memory_recall_link_5_3_receipt()
    _, _, envelope = build_kernel_verified_wir_handoff_sample()
    read_view, runtime_context, decision = _build_runtime_decision_chain_from_handoff(envelope)

    proposal = build_memory_commit_proposal(
        decision=decision,
        proposal_id="memory_recall_consumption_5_4:proposal",
    )
    commit_guard = build_memory_commit_guard(
        proposal=proposal,
        context=runtime_context,
        read_view=read_view,
        guard_id="memory_recall_consumption_5_4:commit_guard",
    )
    record = build_memory_commit_record(
        proposal=proposal,
        guard=commit_guard,
        record_id="memory_recall_consumption_5_4:record",
    )
    store_guard = build_memory_store_guard(
        record=record,
        guard_id="memory_recall_consumption_5_4:store_guard",
    )
    store_entry = build_memory_store_entry(
        record=record,
        guard=store_guard,
        entry_id="memory_recall_consumption_5_4:store_entry",
    )
    store = build_memory_store(
        entry=store_entry,
        store_id="memory_recall_consumption_5_4:store",
    )
    index_guard = build_memory_index_guard(
        store=store,
        guard_id="memory_recall_consumption_5_4:index_guard",
    )
    index_entry = build_memory_index_entry(
        store_entry=store_entry,
        guard=index_guard,
        index_entry_id="memory_recall_consumption_5_4:index_entry",
    )
    index = build_memory_index(
        index_entry=index_entry,
        index_id="memory_recall_consumption_5_4:index",
    )
    query = build_memory_recall_query(
        decision=decision,
        query_id="memory_recall_consumption_5_4:query",
    )
    recall_guard = build_memory_recall_guard(
        query=query,
        index=index,
        decision=decision,
        guard_id="memory_recall_consumption_5_4:recall_guard",
    )
    candidate = build_memory_recall_candidate(
        query=query,
        guard=recall_guard,
        index=index,
        candidate_id="memory_recall_consumption_5_4:candidate",
    )
    link = build_memory_recall_link(
        query=query,
        candidate=candidate,
        link_id="memory_recall_consumption_5_4:link",
    )
    consumption_guard = build_memory_recall_consumption_guard(
        link=link,
        candidate=candidate,
        decision=decision,
    )
    recall_context = build_memory_recall_context(
        link=link,
        candidate=candidate,
        guard=consumption_guard,
    )
    recall_bias = build_memory_recall_bias(context=recall_context)
    consumption_record = build_memory_recall_consumption_record(
        context=recall_context,
        bias=recall_bias,
    )

    source_memory_recall_link_5_3_ready = bool(source_5_3.get("memory_recall_link_5_3_ready"))
    source_recall_link_loaded = bool(
        source_memory_recall_link_5_3_ready
        and link.link_ready
        and link.candidate_returned_to_runtime == source_5_3.get("candidate_returned_to_runtime")
    )
    source_recall_candidate_loaded = bool(
        candidate.candidate_ready
        and candidate.payload_ref_only == source_5_3.get("payload_ref_only")
    )
    source_runtime_decision_loaded = bool(decision.decision_ready)

    consumption_guard_created = bool(consumption_guard.guard_id and consumption_guard.source_link_id == link.link_id)
    consumption_guard_passed = consumption_guard.guard_passed
    recall_context_created = recall_context.context_ready
    recall_bias_created = recall_bias.bias_ready
    consumption_record_created = consumption_record.consumption_ready

    context_source_link_preserved = bool(recall_context.source_recall_link_id == link.link_id)
    context_source_candidate_preserved = bool(recall_context.source_candidate_id == candidate.candidate_id)
    context_source_record_preserved = bool(recall_context.source_record_id == candidate.source_record_id)
    bias_source_context_preserved = bool(recall_bias.source_context_id == recall_context.context_id)
    record_source_context_preserved = bool(consumption_record.source_context_id == recall_context.context_id)
    record_source_bias_preserved = bool(consumption_record.source_bias_id == recall_bias.bias_id)

    payload_ref_only = recall_context.payload_ref_only
    bias_strength_within_cap = bool(0.0 < recall_bias.bias_strength <= recall_bias.bias_cap)
    decision_override_blocked = not recall_bias.decision_override_allowed
    runtime_decision_not_modified = not consumption_record.runtime_decision_modified
    memory_write_not_performed = not consumption_record.memory_write_performed
    memory_consolidation_not_started = not consumption_record.memory_consolidation_started
    output_not_created = not consumption_record.output_created
    corpus_not_loaded = not consumption_record.corpus_loaded
    vector_not_connected = not consumption_record.vector_connected
    frontend_not_started = not consumption_record.frontend_started

    ready = all((
        source_memory_recall_link_5_3_ready,
        source_recall_link_loaded,
        source_recall_candidate_loaded,
        source_runtime_decision_loaded,
        consumption_guard_created,
        consumption_guard_passed,
        recall_context_created,
        recall_bias_created,
        consumption_record_created,
        context_source_link_preserved,
        context_source_candidate_preserved,
        context_source_record_preserved,
        bias_source_context_preserved,
        record_source_context_preserved,
        record_source_bias_preserved,
        payload_ref_only,
        bias_strength_within_cap,
        decision_override_blocked,
        runtime_decision_not_modified,
        memory_write_not_performed,
        memory_consolidation_not_started,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return asdict(MemoryRecallConsumption54Receipt(
        current_version=MEMORY_RECALL_CONSUMPTION_5_4_VERSION,
        source_version=MEMORY_RECALL_CONSUMPTION_5_4_SOURCE_VERSION,
        source_memory_recall_link_5_3_ready=source_memory_recall_link_5_3_ready,
        source_recall_link_loaded=source_recall_link_loaded,
        source_recall_candidate_loaded=source_recall_candidate_loaded,
        source_runtime_decision_loaded=source_runtime_decision_loaded,
        consumption_guard_created=consumption_guard_created,
        consumption_guard_passed=consumption_guard_passed,
        recall_context_created=recall_context_created,
        recall_bias_created=recall_bias_created,
        consumption_record_created=consumption_record_created,
        context_source_link_preserved=context_source_link_preserved,
        context_source_candidate_preserved=context_source_candidate_preserved,
        context_source_record_preserved=context_source_record_preserved,
        bias_source_context_preserved=bias_source_context_preserved,
        record_source_context_preserved=record_source_context_preserved,
        record_source_bias_preserved=record_source_bias_preserved,
        payload_ref_only=payload_ref_only,
        bias_strength=recall_bias.bias_strength,
        bias_cap=recall_bias.bias_cap,
        bias_strength_within_cap=bias_strength_within_cap,
        decision_override_blocked=decision_override_blocked,
        runtime_decision_not_modified=runtime_decision_not_modified,
        memory_write_not_performed=memory_write_not_performed,
        memory_consolidation_not_started=memory_consolidation_not_started,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        memory_recall_consumption_5_4_ready=ready,
        close_mode="memory_recall_consumption_5_4_context_light_bias_only",
    ))


def main() -> None:
    receipt = generate_memory_recall_consumption_5_4_receipt()
    print("=== MEMORY RECALL CONSUMPTION 5.4 RECEIPT ===")
    for key, value in receipt.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
