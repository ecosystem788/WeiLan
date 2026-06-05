"""Receipt for RUNTIME-MEMORY-DERIVED-BIAS-HANDOFF-9.2."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.memory.trace_bias_handoff import (
    MEMORY_RUNTIME_TRACE_DERIVED_BIAS_HANDOFF_9_2_VERSION,
    build_memory_runtime_trace_derived_bias,
    build_memory_runtime_trace_derived_bias_guard,
    build_memory_runtime_trace_derived_bias_handoff_envelope,
    build_memory_runtime_trace_derived_bias_handoff_item,
)
from weilan.receipts.runtime_memory_same_trace_recall_9_1 import (
    build_runtime_memory_same_trace_recall_9_1_sample,
    generate_runtime_memory_same_trace_recall_9_1_receipt,
)

RUNTIME_MEMORY_DERIVED_BIAS_HANDOFF_9_2_VERSION = "RUNTIME-MEMORY-DERIVED-BIAS-HANDOFF-9.2"
RUNTIME_MEMORY_DERIVED_BIAS_HANDOFF_9_2_SOURCE_VERSION = "RUNTIME-MEMORY-SAME-TRACE-RECALL-9.1"


@dataclass(frozen=True)
class RuntimeMemoryDerivedBiasHandoff92Receipt:
    current_version: str
    source_version: str
    memory_source_version: str
    source_runtime_memory_same_trace_recall_9_1_ready: bool
    same_trace_recall_candidate_readable: bool
    recalled_trace_source_matches_written_trace: bool
    derived_bias_created: bool
    derived_bias_source_is_recalled_trace: bool
    derived_bias_kind: str
    derived_bias_target: str
    derived_bias_strength: float
    derived_bias_cap: float
    derived_bias_strength_within_cap: bool
    runtime_bias_handoff_created: bool
    handoff_item_count: int
    derived_bias_returned_to_runtime: bool
    next_runtime_read_allowed: bool
    next_decision_candidate_influenced_by_recall: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed_again: bool
    output_created: bool
    persistent_external_store_read: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_memory_derived_bias_handoff_9_2_ready: bool
    close_mode: str


def build_runtime_memory_derived_bias_handoff_9_2_sample() -> Dict[str, object]:
    """Build the real 9.2 derived bias handoff object bundle."""

    sample = build_runtime_memory_same_trace_recall_9_1_sample()
    recall_candidate = sample["memory_runtime_trace_recall_candidate"]
    recall_view = sample["memory_runtime_trace_recall_view"]

    derived_bias_guard = build_memory_runtime_trace_derived_bias_guard(
        recall_view=recall_view,
        recall_candidate=recall_candidate,
    )
    derived_bias = build_memory_runtime_trace_derived_bias(
        recall_candidate=recall_candidate,
        guard=derived_bias_guard,
    )
    handoff_item = build_memory_runtime_trace_derived_bias_handoff_item(
        bias=derived_bias,
        guard=derived_bias_guard,
    )
    handoff_envelope = build_memory_runtime_trace_derived_bias_handoff_envelope(
        item=handoff_item,
    )

    sample.update({
        "memory_runtime_trace_derived_bias_guard": derived_bias_guard,
        "memory_runtime_trace_derived_bias": derived_bias,
        "memory_runtime_trace_derived_bias_handoff_item": handoff_item,
        "memory_runtime_trace_derived_bias_handoff_envelope": handoff_envelope,
    })
    return sample


def generate_runtime_memory_derived_bias_handoff_9_2_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-MEMORY-DERIVED-BIAS-HANDOFF-9.2 receipt."""

    source_9_1 = generate_runtime_memory_same_trace_recall_9_1_receipt()
    sample = build_runtime_memory_derived_bias_handoff_9_2_sample()

    recall_candidate = sample["memory_runtime_trace_recall_candidate"]
    recall_view = sample["memory_runtime_trace_recall_view"]
    derived_bias_guard = sample["memory_runtime_trace_derived_bias_guard"]
    derived_bias = sample["memory_runtime_trace_derived_bias"]
    handoff_item = sample["memory_runtime_trace_derived_bias_handoff_item"]
    handoff_envelope = sample["memory_runtime_trace_derived_bias_handoff_envelope"]

    source_runtime_memory_same_trace_recall_9_1_ready = bool(
        source_9_1["runtime_memory_same_trace_recall_9_1_ready"]
    )
    derived_bias_created = bool(derived_bias.bias_ready)
    derived_bias_source_is_recalled_trace = bool(
        derived_bias.source_recall_candidate_id == recall_candidate.candidate_id
        and derived_bias.source_runtime_trace_id == recall_candidate.source_runtime_trace_id
        and derived_bias.source_record_id == recall_candidate.source_record_id
    )
    derived_bias_strength_within_cap = bool(0.0 < derived_bias.bias_strength <= derived_bias.bias_cap)
    runtime_bias_handoff_created = bool(handoff_item.item_ready and handoff_envelope.handoff_ready)

    ready = all((
        source_runtime_memory_same_trace_recall_9_1_ready,
        derived_bias_guard.guard_passed,
        derived_bias_guard.same_trace_recall_candidate_readable,
        derived_bias_guard.recalled_trace_source_matches_written_trace,
        derived_bias_created,
        derived_bias_source_is_recalled_trace,
        derived_bias_strength_within_cap,
        runtime_bias_handoff_created,
        handoff_envelope.handoff_item_count == 1,
        handoff_envelope.derived_bias_returned_to_runtime,
        handoff_envelope.next_runtime_read_allowed,
        not handoff_envelope.next_decision_candidate_influenced_by_recall,
        not handoff_envelope.runtime_decision_finalized,
        not handoff_envelope.runtime_execution_started,
        not handoff_envelope.memory_write_performed_again,
        not handoff_envelope.output_created,
        not recall_view.persistent_external_store_read,
        not handoff_envelope.corpus_loaded,
        not handoff_envelope.vector_connected,
        not handoff_envelope.frontend_started,
    ))

    return asdict(RuntimeMemoryDerivedBiasHandoff92Receipt(
        current_version=RUNTIME_MEMORY_DERIVED_BIAS_HANDOFF_9_2_VERSION,
        source_version=RUNTIME_MEMORY_DERIVED_BIAS_HANDOFF_9_2_SOURCE_VERSION,
        memory_source_version=MEMORY_RUNTIME_TRACE_DERIVED_BIAS_HANDOFF_9_2_VERSION,
        source_runtime_memory_same_trace_recall_9_1_ready=source_runtime_memory_same_trace_recall_9_1_ready,
        same_trace_recall_candidate_readable=derived_bias_guard.same_trace_recall_candidate_readable,
        recalled_trace_source_matches_written_trace=derived_bias_guard.recalled_trace_source_matches_written_trace,
        derived_bias_created=derived_bias_created,
        derived_bias_source_is_recalled_trace=derived_bias_source_is_recalled_trace,
        derived_bias_kind=derived_bias.bias_kind,
        derived_bias_target=derived_bias.bias_target,
        derived_bias_strength=derived_bias.bias_strength,
        derived_bias_cap=derived_bias.bias_cap,
        derived_bias_strength_within_cap=derived_bias_strength_within_cap,
        runtime_bias_handoff_created=runtime_bias_handoff_created,
        handoff_item_count=handoff_envelope.handoff_item_count,
        derived_bias_returned_to_runtime=handoff_envelope.derived_bias_returned_to_runtime,
        next_runtime_read_allowed=handoff_envelope.next_runtime_read_allowed,
        next_decision_candidate_influenced_by_recall=handoff_envelope.next_decision_candidate_influenced_by_recall,
        runtime_decision_finalized=handoff_envelope.runtime_decision_finalized,
        runtime_execution_started=handoff_envelope.runtime_execution_started,
        memory_write_performed_again=handoff_envelope.memory_write_performed_again,
        output_created=handoff_envelope.output_created,
        persistent_external_store_read=recall_view.persistent_external_store_read,
        corpus_loaded=handoff_envelope.corpus_loaded,
        vector_connected=handoff_envelope.vector_connected,
        frontend_started=handoff_envelope.frontend_started,
        runtime_memory_derived_bias_handoff_9_2_ready=ready,
        close_mode="same_trace_recall_packaged_as_bias_handoff_no_candidate_influence",
    ))


def main() -> None:
    receipt = generate_runtime_memory_derived_bias_handoff_9_2_receipt()
    print("=" * 60)
    print("=== RUNTIME MEMORY DERIVED BIAS HANDOFF 9.2 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_memory_derived_bias_handoff_9_2_ready"]:
        print("RUNTIME-MEMORY-DERIVED-BIAS-HANDOFF-9.2 PASSED")
    else:
        print("RUNTIME-MEMORY-DERIVED-BIAS-HANDOFF-9.2 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
