"""Receipt for RUNTIME-BIAS-ADOPTION-TRACE-7.2."""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.receipts.runtime_bias_selector_weak_adoption_7_1 import build_runtime_bias_selector_weak_adoption_7_1_sample
from weilan.runtime.bias_adoption_trace import (
    RUNTIME_BIAS_ADOPTION_TRACE_7_2_SOURCE_VERSION,
    RUNTIME_BIAS_ADOPTION_TRACE_7_2_VERSION,
    build_runtime_bias_adoption_trace,
    build_runtime_bias_adoption_trace_guard,
    build_runtime_bias_adoption_trace_view,
    build_runtime_bias_influence_delta,
)
from weilan.runtime.bias_selector_adoption import ADOPTION_SCOPE_SELECTOR_CANDIDATE_ORDER_ONLY


@dataclass(frozen=True)
class RuntimeBiasAdoptionTrace72Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_selector_weak_adoption_7_1_ready: bool
    adoption_trace_guard_passed: bool
    influence_delta_ready: bool
    adoption_trace_ready: bool
    adoption_trace_view_ready: bool
    source_lineage_preserved: bool
    baseline_candidate_traced: bool
    memory_bias_candidate_traced: bool
    adopted_ordering_traced: bool
    influence_delta: float
    memory_bias_promoted: bool
    adopted_ordering: Tuple[str, ...]
    adoption_strength: float
    adoption_cap: float
    adoption_strength_within_cap: bool
    decision_type_preserved: bool
    reason_code_preserved: bool
    runtime_decision_changed: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    anti_monopoly_trace_input_ready: bool
    anti_monopoly_judgment_allowed: bool
    runtime_bias_adoption_trace_7_2_ready: bool
    close_mode: str


def build_runtime_bias_adoption_trace_7_2_sample() -> Dict[str, object]:
    """Build the real 7.2 adoption trace object bundle."""

    sample = build_runtime_bias_selector_weak_adoption_7_1_sample()
    lineage = sample["lineage"]
    adoption_view = sample["runtime_bias_selector_adoption_view"]

    trace_guard = build_runtime_bias_adoption_trace_guard(adoption_view=adoption_view)
    influence_delta = build_runtime_bias_influence_delta(adoption_view=adoption_view)
    adoption_trace = build_runtime_bias_adoption_trace(
        adoption_view=adoption_view,
        influence_delta=influence_delta,
        guard=trace_guard,
        source_handoff_item_id=lineage.source_handoff_item_id,
        source_context_id=lineage.source_context_id,
        source_bias_id=lineage.source_bias_id,
        source_consumption_id=lineage.source_consumption_id,
        source_runtime_decision_id=lineage.source_runtime_decision_id,
    )
    trace_view = build_runtime_bias_adoption_trace_view(
        adoption_trace=adoption_trace,
        influence_delta=influence_delta,
        guard=trace_guard,
    )

    sample.update({
        "runtime_bias_adoption_trace_guard": trace_guard,
        "runtime_bias_influence_delta": influence_delta,
        "runtime_bias_adoption_trace": adoption_trace,
        "runtime_bias_adoption_trace_view": trace_view,
    })
    return sample


def generate_runtime_bias_adoption_trace_7_2_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-BIAS-ADOPTION-TRACE-7.2 receipt."""

    sample = build_runtime_bias_adoption_trace_7_2_sample()
    adoption_view = sample["runtime_bias_selector_adoption_view"]
    weak_adoption = sample["runtime_bias_selector_weak_adoption"]
    trace_guard = sample["runtime_bias_adoption_trace_guard"]
    influence_delta = sample["runtime_bias_influence_delta"]
    adoption_trace = sample["runtime_bias_adoption_trace"]
    trace_view = sample["runtime_bias_adoption_trace_view"]

    source_ready = bool(
        adoption_view.adoption_view_ready
        and weak_adoption.selector_adopted_ranking
        and weak_adoption.adoption_scope == ADOPTION_SCOPE_SELECTOR_CANDIDATE_ORDER_ONLY
        and not adoption_view.runtime_decision_changed
        and not adoption_view.decision_override_allowed
        and not adoption_view.guard_override_allowed
        and not adoption_view.runtime_execution_started
    )

    ready = all((
        source_ready,
        trace_guard.guard_passed,
        influence_delta.delta_ready,
        adoption_trace.trace_ready,
        trace_view.trace_view_ready,
        trace_view.source_lineage_preserved,
        trace_view.baseline_candidate_traced,
        trace_view.memory_bias_candidate_traced,
        trace_view.adopted_ordering_traced,
        adoption_trace.memory_bias_promoted,
        adoption_trace.adoption_strength_within_cap,
        adoption_trace.decision_type_preserved,
        adoption_trace.reason_code_preserved,
        not adoption_trace.runtime_decision_changed,
        not adoption_trace.decision_override_allowed,
        not adoption_trace.guard_override_allowed,
        not adoption_trace.runtime_execution_started,
        not adoption_trace.memory_write_performed,
        not adoption_trace.output_created,
        not trace_view.corpus_loaded,
        not trace_view.vector_connected,
        not trace_view.frontend_started,
        trace_view.anti_monopoly_trace_input_ready,
        not trace_guard.anti_monopoly_judgment_allowed,
    ))

    return asdict(RuntimeBiasAdoptionTrace72Receipt(
        current_version=RUNTIME_BIAS_ADOPTION_TRACE_7_2_VERSION,
        source_version=RUNTIME_BIAS_ADOPTION_TRACE_7_2_SOURCE_VERSION,
        source_runtime_bias_selector_weak_adoption_7_1_ready=source_ready,
        adoption_trace_guard_passed=trace_guard.guard_passed,
        influence_delta_ready=influence_delta.delta_ready,
        adoption_trace_ready=adoption_trace.trace_ready,
        adoption_trace_view_ready=trace_view.trace_view_ready,
        source_lineage_preserved=trace_view.source_lineage_preserved,
        baseline_candidate_traced=trace_view.baseline_candidate_traced,
        memory_bias_candidate_traced=trace_view.memory_bias_candidate_traced,
        adopted_ordering_traced=trace_view.adopted_ordering_traced,
        influence_delta=influence_delta.influence_delta,
        memory_bias_promoted=influence_delta.memory_bias_promoted,
        adopted_ordering=adoption_trace.adopted_ordering,
        adoption_strength=adoption_trace.adoption_strength,
        adoption_cap=adoption_trace.adoption_cap,
        adoption_strength_within_cap=adoption_trace.adoption_strength_within_cap,
        decision_type_preserved=adoption_trace.decision_type_preserved,
        reason_code_preserved=adoption_trace.reason_code_preserved,
        runtime_decision_changed=adoption_trace.runtime_decision_changed,
        decision_override_allowed=adoption_trace.decision_override_allowed,
        guard_override_allowed=adoption_trace.guard_override_allowed,
        runtime_execution_started=adoption_trace.runtime_execution_started,
        memory_write_performed=adoption_trace.memory_write_performed,
        output_created=adoption_trace.output_created,
        corpus_loaded=trace_view.corpus_loaded,
        vector_connected=trace_view.vector_connected,
        frontend_started=trace_view.frontend_started,
        anti_monopoly_trace_input_ready=trace_view.anti_monopoly_trace_input_ready,
        anti_monopoly_judgment_allowed=trace_guard.anti_monopoly_judgment_allowed,
        runtime_bias_adoption_trace_7_2_ready=ready,
        close_mode="selector_weak_adoption_influence_trace_only_no_anti_monopoly_judgment",
    ))


def main() -> None:
    receipt = generate_runtime_bias_adoption_trace_7_2_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS ADOPTION TRACE 7.2 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_adoption_trace_7_2_ready"]:
        print("RUNTIME-BIAS-ADOPTION-TRACE-7.2 PASSED")
    else:
        print("RUNTIME-BIAS-ADOPTION-TRACE-7.2 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
