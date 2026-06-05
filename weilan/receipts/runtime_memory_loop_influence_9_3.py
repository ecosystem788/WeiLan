"""Receipt for RUNTIME-MEMORY-LOOP-INFLUENCE-9.3."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.runtime_memory_derived_bias_handoff_9_2 import (
    build_runtime_memory_derived_bias_handoff_9_2_sample,
    generate_runtime_memory_derived_bias_handoff_9_2_receipt,
)
from weilan.runtime.memory_loop_influence import (
    RUNTIME_MEMORY_LOOP_INFLUENCE_9_3_SOURCE_VERSION,
    RUNTIME_MEMORY_LOOP_INFLUENCE_9_3_VERSION,
    build_runtime_memory_derived_bias_read,
    build_runtime_memory_loop_baseline_candidate,
    build_runtime_memory_loop_influence_guard,
    build_runtime_memory_loop_influence_view,
    build_runtime_memory_loop_influenced_candidate,
)


@dataclass(frozen=True)
class RuntimeMemoryLoopInfluence93Receipt:
    current_version: str
    source_version: str
    source_runtime_memory_derived_bias_handoff_9_2_ready: bool
    derived_bias_handoff_readable: bool
    derived_bias_read_by_runtime: bool
    derived_bias_source_is_recalled_trace: bool
    derived_bias_strength_within_cap: bool
    anti_monopoly_guard_checked: bool
    influence_within_cap: bool
    baseline_next_decision_candidate_ready: bool
    loop_influenced_next_decision_candidate_ready: bool
    baseline_candidate_score: float
    loop_influenced_candidate_score: float
    source_runtime_trace_id: str
    next_decision_candidate_influenced_by_recall: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed_again: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_memory_loop_influence_9_3_ready: bool
    close_mode: str


def build_runtime_memory_loop_influence_9_3_sample() -> Dict[str, object]:
    """Build the real 9.3 loop influence object bundle."""

    sample = build_runtime_memory_derived_bias_handoff_9_2_sample()
    derived_bias = sample["memory_runtime_trace_derived_bias"]
    handoff_item = sample["memory_runtime_trace_derived_bias_handoff_item"]
    handoff_envelope = sample["memory_runtime_trace_derived_bias_handoff_envelope"]

    derived_bias_read = build_runtime_memory_derived_bias_read(
        derived_bias=derived_bias,
        handoff_item=handoff_item,
        handoff_envelope=handoff_envelope,
    )
    influence_guard = build_runtime_memory_loop_influence_guard(
        read=derived_bias_read,
    )
    baseline_candidate = build_runtime_memory_loop_baseline_candidate(
        read=derived_bias_read,
    )
    loop_influenced_candidate = build_runtime_memory_loop_influenced_candidate(
        baseline_candidate=baseline_candidate,
        read=derived_bias_read,
        guard=influence_guard,
    )
    loop_influence_view = build_runtime_memory_loop_influence_view(
        read=derived_bias_read,
        guard=influence_guard,
        baseline_candidate=baseline_candidate,
        loop_influenced_candidate=loop_influenced_candidate,
    )

    sample.update({
        "runtime_memory_derived_bias_read": derived_bias_read,
        "runtime_memory_loop_influence_guard": influence_guard,
        "runtime_memory_loop_baseline_candidate": baseline_candidate,
        "runtime_memory_loop_influenced_candidate": loop_influenced_candidate,
        "runtime_memory_loop_influence_view": loop_influence_view,
    })
    return sample


def generate_runtime_memory_loop_influence_9_3_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-MEMORY-LOOP-INFLUENCE-9.3 receipt."""

    source_9_2 = generate_runtime_memory_derived_bias_handoff_9_2_receipt()
    sample = build_runtime_memory_loop_influence_9_3_sample()

    derived_bias_read = sample["runtime_memory_derived_bias_read"]
    influence_guard = sample["runtime_memory_loop_influence_guard"]
    baseline_candidate = sample["runtime_memory_loop_baseline_candidate"]
    loop_influenced_candidate = sample["runtime_memory_loop_influenced_candidate"]
    loop_influence_view = sample["runtime_memory_loop_influence_view"]

    source_runtime_memory_derived_bias_handoff_9_2_ready = bool(
        source_9_2["runtime_memory_derived_bias_handoff_9_2_ready"]
    )
    baseline_next_decision_candidate_ready = bool(baseline_candidate.candidate_ready)
    loop_influenced_next_decision_candidate_ready = bool(loop_influenced_candidate.candidate_ready)

    ready = all((
        source_runtime_memory_derived_bias_handoff_9_2_ready,
        derived_bias_read.read_ready,
        influence_guard.guard_passed,
        loop_influence_view.loop_influence_view_ready,
        loop_influence_view.derived_bias_handoff_readable,
        loop_influence_view.derived_bias_read_by_runtime,
        loop_influence_view.derived_bias_source_is_recalled_trace,
        loop_influence_view.derived_bias_strength_within_cap,
        loop_influence_view.anti_monopoly_guard_checked,
        loop_influence_view.influence_within_cap,
        baseline_next_decision_candidate_ready,
        loop_influenced_next_decision_candidate_ready,
        loop_influence_view.next_decision_candidate_influenced_by_recall,
        loop_influenced_candidate.final_score > baseline_candidate.final_score,
        not loop_influence_view.runtime_decision_finalized,
        not loop_influence_view.runtime_execution_started,
        not loop_influence_view.memory_write_performed_again,
        not loop_influence_view.output_created,
        not loop_influence_view.corpus_loaded,
        not loop_influence_view.vector_connected,
        not loop_influence_view.frontend_started,
    ))

    return asdict(RuntimeMemoryLoopInfluence93Receipt(
        current_version=RUNTIME_MEMORY_LOOP_INFLUENCE_9_3_VERSION,
        source_version=RUNTIME_MEMORY_LOOP_INFLUENCE_9_3_SOURCE_VERSION,
        source_runtime_memory_derived_bias_handoff_9_2_ready=source_runtime_memory_derived_bias_handoff_9_2_ready,
        derived_bias_handoff_readable=loop_influence_view.derived_bias_handoff_readable,
        derived_bias_read_by_runtime=loop_influence_view.derived_bias_read_by_runtime,
        derived_bias_source_is_recalled_trace=loop_influence_view.derived_bias_source_is_recalled_trace,
        derived_bias_strength_within_cap=loop_influence_view.derived_bias_strength_within_cap,
        anti_monopoly_guard_checked=loop_influence_view.anti_monopoly_guard_checked,
        influence_within_cap=loop_influence_view.influence_within_cap,
        baseline_next_decision_candidate_ready=baseline_next_decision_candidate_ready,
        loop_influenced_next_decision_candidate_ready=loop_influenced_next_decision_candidate_ready,
        baseline_candidate_score=baseline_candidate.final_score,
        loop_influenced_candidate_score=loop_influenced_candidate.final_score,
        source_runtime_trace_id=loop_influence_view.source_runtime_trace_id,
        next_decision_candidate_influenced_by_recall=loop_influence_view.next_decision_candidate_influenced_by_recall,
        runtime_decision_finalized=loop_influence_view.runtime_decision_finalized,
        runtime_execution_started=loop_influence_view.runtime_execution_started,
        memory_write_performed_again=loop_influence_view.memory_write_performed_again,
        output_created=loop_influence_view.output_created,
        corpus_loaded=loop_influence_view.corpus_loaded,
        vector_connected=loop_influence_view.vector_connected,
        frontend_started=loop_influence_view.frontend_started,
        runtime_memory_loop_influence_9_3_ready=ready,
        close_mode="same_trace_derived_bias_influences_candidate_without_execution",
    ))


def main() -> None:
    receipt = generate_runtime_memory_loop_influence_9_3_receipt()
    print("=" * 60)
    print("=== RUNTIME MEMORY LOOP INFLUENCE 9.3 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_memory_loop_influence_9_3_ready"]:
        print("RUNTIME-MEMORY-LOOP-INFLUENCE-9.3 PASSED")
    else:
        print("RUNTIME-MEMORY-LOOP-INFLUENCE-9.3 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
