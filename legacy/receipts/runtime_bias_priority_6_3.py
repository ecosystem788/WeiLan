"""Receipt for RUNTIME-BIAS-PRIORITY-6.3."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_verified_wir_handoff_1_7 import build_kernel_verified_wir_handoff_sample
from weilan.receipts.runtime_bias_read_6_0 import _build_minimal_memory_bias_handoff_sample
from weilan.receipts.runtime_bias_trace_6_2 import generate_runtime_bias_trace_6_2_receipt
from weilan.runtime.bias_consume import (
    build_runtime_bias_consumption_context,
    build_runtime_bias_consumption_guard,
    build_runtime_bias_prior,
)
from weilan.runtime.bias_priority import (
    RUNTIME_BIAS_PRIORITY_6_3_SOURCE_VERSION,
    RUNTIME_BIAS_PRIORITY_6_3_VERSION,
    build_runtime_bias_prioritized_decision,
    build_runtime_bias_priority_guard,
    build_runtime_bias_priority_hint,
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
class RuntimeBiasPriority63Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_trace_6_2_ready: bool
    source_traced_decision_ready: bool
    source_bias_trace_ready: bool
    priority_hint_ready: bool
    priority_hint_attached: bool
    decision_type_preserved: bool
    reason_code_preserved: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    runtime_bias_priority_6_3_ready: bool


def generate_runtime_bias_priority_6_3_receipt() -> Dict[str, object]:
    source_6_2 = generate_runtime_bias_trace_6_2_receipt()
    source_runtime_bias_trace_6_2_ready = bool(source_6_2.get("runtime_bias_trace_6_2_ready"))

    _, _, kernel_handoff = build_kernel_verified_wir_handoff_sample()
    runtime_read_view = build_runtime_read_view_from_handoff(
        kernel_handoff,
        read_view_id="runtime_bias_priority_6_3:runtime_read_view",
    )
    boundary = build_runtime_boundary(boundary_id="runtime_bias_priority_6_3:boundary")
    runtime_context = build_runtime_control_context(
        boundary=boundary,
        read_view=runtime_read_view,
        context_id="runtime_bias_priority_6_3:runtime_context",
        context_mode="verified_handoff_read",
        blocked_reasons=("runtime_execution_not_allowed", "bias_override_not_allowed"),
    )
    decision = build_runtime_decision_from_read_view(
        context=runtime_context,
        decision_id="runtime_bias_priority_6_3:decision",
    )

    envelope = _build_minimal_memory_bias_handoff_sample()
    read_guard = build_runtime_bias_read_guard(envelope=envelope, guard_id="runtime_bias_priority_6_3:read_guard")
    memory_bias_view = build_runtime_memory_bias_view(
        envelope=envelope,
        guard=read_guard,
        view_id="runtime_bias_priority_6_3:memory_bias_view",
    )
    bias_read_view = build_runtime_bias_read_view(
        runtime_read_view=runtime_read_view,
        memory_bias_view=memory_bias_view,
        read_view_id="runtime_bias_priority_6_3:bias_read_view",
    )
    consume_guard = build_runtime_bias_consumption_guard(
        runtime_context=runtime_context,
        bias_read_view=bias_read_view,
        guard_id="runtime_bias_priority_6_3:consume_guard",
    )
    prior = build_runtime_bias_prior(
        memory_bias_view=memory_bias_view,
        guard=consume_guard,
        prior_id="runtime_bias_priority_6_3:prior",
    )
    consume_context = build_runtime_bias_consumption_context(
        runtime_context=runtime_context,
        bias_read_view=bias_read_view,
        bias_prior=prior,
        context_id="runtime_bias_priority_6_3:consume_context",
    )
    trace_guard = build_runtime_bias_trace_guard(
        decision=decision,
        bias_context=consume_context,
        guard_id="runtime_bias_priority_6_3:trace_guard",
    )
    trace = build_runtime_bias_decision_trace(
        decision=decision,
        bias_prior=prior,
        guard=trace_guard,
        trace_id="runtime_bias_priority_6_3:trace",
    )
    traced_decision = build_runtime_bias_traced_decision(
        decision=decision,
        bias_trace=trace,
        traced_decision_id="runtime_bias_priority_6_3:traced_decision",
    )
    priority_guard = build_runtime_bias_priority_guard(
        traced_decision=traced_decision,
        guard_id="runtime_bias_priority_6_3:priority_guard",
    )
    priority_hint = build_runtime_bias_priority_hint(
        traced_decision=traced_decision,
        guard=priority_guard,
        hint_id="runtime_bias_priority_6_3:priority_hint",
    )
    prioritized_decision = build_runtime_bias_prioritized_decision(
        traced_decision=traced_decision,
        priority_hint=priority_hint,
        prioritized_decision_id="runtime_bias_priority_6_3:prioritized_decision",
    )

    ready = all((
        source_runtime_bias_trace_6_2_ready,
        traced_decision.traced_decision_ready,
        trace.trace_ready,
        priority_hint.hint_ready,
        prioritized_decision.priority_hint_attached,
        prioritized_decision.decision_type_preserved,
        prioritized_decision.reason_code_preserved,
        not prioritized_decision.decision_override_allowed,
        not prioritized_decision.guard_override_allowed,
        not prioritized_decision.runtime_execution_started,
        prioritized_decision.prioritized_decision_ready,
    ))

    return asdict(RuntimeBiasPriority63Receipt(
        current_version=RUNTIME_BIAS_PRIORITY_6_3_VERSION,
        source_version=RUNTIME_BIAS_PRIORITY_6_3_SOURCE_VERSION,
        source_runtime_bias_trace_6_2_ready=source_runtime_bias_trace_6_2_ready,
        source_traced_decision_ready=traced_decision.traced_decision_ready,
        source_bias_trace_ready=trace.trace_ready,
        priority_hint_ready=priority_hint.hint_ready,
        priority_hint_attached=prioritized_decision.priority_hint_attached,
        decision_type_preserved=prioritized_decision.decision_type_preserved,
        reason_code_preserved=prioritized_decision.reason_code_preserved,
        decision_override_allowed=prioritized_decision.decision_override_allowed,
        guard_override_allowed=prioritized_decision.guard_override_allowed,
        runtime_execution_started=prioritized_decision.runtime_execution_started,
        runtime_bias_priority_6_3_ready=ready,
    ))


def main() -> None:
    receipt = generate_runtime_bias_priority_6_3_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS PRIORITY 6.3 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_priority_6_3_ready"]:
        print("RUNTIME-BIAS-PRIORITY-6.3 PASSED")
    else:
        print("RUNTIME-BIAS-PRIORITY-6.3 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
