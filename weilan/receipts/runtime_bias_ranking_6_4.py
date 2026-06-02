"""Receipt for RUNTIME-BIAS-RANKING-6.4."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_verified_wir_handoff_1_7 import build_kernel_verified_wir_handoff_sample
from weilan.receipts.runtime_bias_priority_6_3 import generate_runtime_bias_priority_6_3_receipt
from weilan.receipts.runtime_bias_read_6_0 import _build_minimal_memory_bias_handoff_sample
from weilan.runtime.bias_consume import (
    build_runtime_bias_consumption_context,
    build_runtime_bias_consumption_guard,
    build_runtime_bias_prior,
)
from weilan.runtime.bias_priority import (
    build_runtime_bias_prioritized_decision,
    build_runtime_bias_priority_guard,
    build_runtime_bias_priority_hint,
)
from weilan.runtime.bias_ranking import (
    RUNTIME_BIAS_RANKING_6_4_SOURCE_VERSION,
    RUNTIME_BIAS_RANKING_6_4_VERSION,
    build_runtime_bias_ranked_decision,
    build_runtime_bias_ranking_candidate,
    build_runtime_bias_ranking_guard,
    build_runtime_bias_ranking_view,
)
from weilan.runtime.bias_read import (
    build_runtime_bias_read_guard,
    build_runtime_bias_read_view,
    build_runtime_memory_bias_view,
)
from weilan.runtime.bias_trace import (
    build_runtime_bias_decision_trace,
    build_runtime_bias_trace_guard,
    build_runtime_bias_traced_decision,
)
from weilan.runtime.control import (
    build_runtime_boundary,
    build_runtime_control_context,
    build_runtime_decision_from_read_view,
    build_runtime_read_view_from_handoff,
)


@dataclass(frozen=True)
class RuntimeBiasRanking64Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_priority_6_3_ready: bool
    source_prioritized_decision_ready: bool
    priority_hint_ready: bool
    ranking_candidate_ready: bool
    ranking_view_ready: bool
    ranking_view_attached: bool
    top_candidate_selected: bool
    decision_type_preserved: bool
    reason_code_preserved: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    runtime_bias_ranking_6_4_ready: bool


def generate_runtime_bias_ranking_6_4_receipt() -> Dict[str, object]:
    source_6_3 = generate_runtime_bias_priority_6_3_receipt()
    source_runtime_bias_priority_6_3_ready = bool(source_6_3.get("runtime_bias_priority_6_3_ready"))

    _, _, kernel_handoff = build_kernel_verified_wir_handoff_sample()
    runtime_read_view = build_runtime_read_view_from_handoff(
        kernel_handoff,
        read_view_id="runtime_bias_ranking_6_4:runtime_read_view",
    )
    boundary = build_runtime_boundary(boundary_id="runtime_bias_ranking_6_4:boundary")
    runtime_context = build_runtime_control_context(
        boundary=boundary,
        read_view=runtime_read_view,
        context_id="runtime_bias_ranking_6_4:runtime_context",
        context_mode="verified_handoff_read",
        blocked_reasons=("runtime_execution_not_allowed", "bias_override_not_allowed"),
    )
    decision = build_runtime_decision_from_read_view(
        context=runtime_context,
        decision_id="runtime_bias_ranking_6_4:decision",
    )

    envelope = _build_minimal_memory_bias_handoff_sample()
    read_guard = build_runtime_bias_read_guard(envelope=envelope, guard_id="runtime_bias_ranking_6_4:read_guard")
    memory_bias_view = build_runtime_memory_bias_view(
        envelope=envelope,
        guard=read_guard,
        view_id="runtime_bias_ranking_6_4:memory_bias_view",
    )
    bias_read_view = build_runtime_bias_read_view(
        runtime_read_view=runtime_read_view,
        memory_bias_view=memory_bias_view,
        read_view_id="runtime_bias_ranking_6_4:bias_read_view",
    )
    consume_guard = build_runtime_bias_consumption_guard(
        runtime_context=runtime_context,
        bias_read_view=bias_read_view,
        guard_id="runtime_bias_ranking_6_4:consume_guard",
    )
    prior = build_runtime_bias_prior(
        memory_bias_view=memory_bias_view,
        guard=consume_guard,
        prior_id="runtime_bias_ranking_6_4:prior",
    )
    consume_context = build_runtime_bias_consumption_context(
        runtime_context=runtime_context,
        bias_read_view=bias_read_view,
        bias_prior=prior,
        context_id="runtime_bias_ranking_6_4:consume_context",
    )
    trace_guard = build_runtime_bias_trace_guard(
        decision=decision,
        bias_context=consume_context,
        guard_id="runtime_bias_ranking_6_4:trace_guard",
    )
    trace = build_runtime_bias_decision_trace(
        decision=decision,
        bias_prior=prior,
        guard=trace_guard,
        trace_id="runtime_bias_ranking_6_4:trace",
    )
    traced_decision = build_runtime_bias_traced_decision(
        decision=decision,
        bias_trace=trace,
        traced_decision_id="runtime_bias_ranking_6_4:traced_decision",
    )
    priority_guard = build_runtime_bias_priority_guard(
        traced_decision=traced_decision,
        guard_id="runtime_bias_ranking_6_4:priority_guard",
    )
    priority_hint = build_runtime_bias_priority_hint(
        traced_decision=traced_decision,
        guard=priority_guard,
        hint_id="runtime_bias_ranking_6_4:priority_hint",
    )
    prioritized_decision = build_runtime_bias_prioritized_decision(
        traced_decision=traced_decision,
        priority_hint=priority_hint,
        prioritized_decision_id="runtime_bias_ranking_6_4:prioritized_decision",
    )
    ranking_guard = build_runtime_bias_ranking_guard(
        prioritized_decision=prioritized_decision,
        guard_id="runtime_bias_ranking_6_4:ranking_guard",
    )
    candidate = build_runtime_bias_ranking_candidate(
        prioritized_decision=prioritized_decision,
        guard=ranking_guard,
        candidate_id="runtime_bias_ranking_6_4:candidate:0",
    )
    ranking_view = build_runtime_bias_ranking_view(
        prioritized_decision=prioritized_decision,
        candidate=candidate,
        ranking_view_id="runtime_bias_ranking_6_4:ranking_view",
    )
    ranked_decision = build_runtime_bias_ranked_decision(
        prioritized_decision=prioritized_decision,
        ranking_view=ranking_view,
        ranked_decision_id="runtime_bias_ranking_6_4:ranked_decision",
    )

    top_candidate_selected = bool(ranking_view.top_candidate_id)
    ready = all((
        source_runtime_bias_priority_6_3_ready,
        prioritized_decision.prioritized_decision_ready,
        priority_hint.hint_ready,
        candidate.candidate_ready,
        ranking_view.ranking_view_ready,
        ranked_decision.ranking_view_attached,
        top_candidate_selected,
        ranked_decision.decision_type_preserved,
        ranked_decision.reason_code_preserved,
        not ranked_decision.decision_override_allowed,
        not ranked_decision.guard_override_allowed,
        not ranked_decision.runtime_execution_started,
        ranked_decision.ranked_decision_ready,
    ))

    return asdict(RuntimeBiasRanking64Receipt(
        current_version=RUNTIME_BIAS_RANKING_6_4_VERSION,
        source_version=RUNTIME_BIAS_RANKING_6_4_SOURCE_VERSION,
        source_runtime_bias_priority_6_3_ready=source_runtime_bias_priority_6_3_ready,
        source_prioritized_decision_ready=prioritized_decision.prioritized_decision_ready,
        priority_hint_ready=priority_hint.hint_ready,
        ranking_candidate_ready=candidate.candidate_ready,
        ranking_view_ready=ranking_view.ranking_view_ready,
        ranking_view_attached=ranked_decision.ranking_view_attached,
        top_candidate_selected=top_candidate_selected,
        decision_type_preserved=ranked_decision.decision_type_preserved,
        reason_code_preserved=ranked_decision.reason_code_preserved,
        decision_override_allowed=ranked_decision.decision_override_allowed,
        guard_override_allowed=ranked_decision.guard_override_allowed,
        runtime_execution_started=ranked_decision.runtime_execution_started,
        runtime_bias_ranking_6_4_ready=ready,
    ))


def main() -> None:
    receipt = generate_runtime_bias_ranking_6_4_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS RANKING 6.4 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_ranking_6_4_ready"]:
        print("RUNTIME-BIAS-RANKING-6.4 PASSED")
    else:
        print("RUNTIME-BIAS-RANKING-6.4 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
