"""Receipt for RUNTIME-BIAS-TRACE-6.2."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_verified_wir_handoff_1_7 import build_kernel_verified_wir_handoff_sample
from weilan.receipts.runtime_bias_consume_6_1 import generate_runtime_bias_consume_6_1_receipt
from weilan.receipts.runtime_bias_read_6_0 import _build_minimal_memory_bias_handoff_sample
from weilan.runtime.bias_consume import (
    build_runtime_bias_consumption_context,
    build_runtime_bias_consumption_guard,
    build_runtime_bias_prior,
)
from weilan.runtime.bias_read import (
    build_runtime_bias_read_guard,
    build_runtime_bias_read_view,
    build_runtime_memory_bias_view,
)
from weilan.runtime.bias_trace import (
    RUNTIME_BIAS_TRACE_6_2_SOURCE_VERSION,
    RUNTIME_BIAS_TRACE_6_2_VERSION,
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
class RuntimeBiasTrace62Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_consume_6_1_ready: bool
    source_runtime_decision_ready: bool
    source_bias_prior_ready: bool
    bias_decision_trace_ready: bool
    traced_decision_ready: bool
    decision_type_preserved: bool
    reason_code_preserved: bool
    decision_override_allowed: bool
    decision_identity_preserved: bool
    runtime_execution_started: bool
    runtime_bias_trace_6_2_ready: bool


def generate_runtime_bias_trace_6_2_receipt() -> Dict[str, object]:
    source_6_1 = generate_runtime_bias_consume_6_1_receipt()
    source_runtime_bias_consume_6_1_ready = bool(source_6_1.get("runtime_bias_consume_6_1_ready"))

    _, _, kernel_handoff = build_kernel_verified_wir_handoff_sample()
    runtime_read_view = build_runtime_read_view_from_handoff(
        kernel_handoff,
        read_view_id="runtime_bias_trace_6_2:runtime_read_view",
    )
    boundary = build_runtime_boundary(boundary_id="runtime_bias_trace_6_2:boundary")
    runtime_context = build_runtime_control_context(
        boundary=boundary,
        read_view=runtime_read_view,
        context_id="runtime_bias_trace_6_2:runtime_context",
        context_mode="verified_handoff_read",
        blocked_reasons=("runtime_execution_not_allowed", "bias_override_not_allowed"),
    )
    decision = build_runtime_decision_from_read_view(
        context=runtime_context,
        decision_id="runtime_bias_trace_6_2:decision",
    )

    envelope = _build_minimal_memory_bias_handoff_sample()
    read_guard = build_runtime_bias_read_guard(envelope=envelope, guard_id="runtime_bias_trace_6_2:read_guard")
    memory_bias_view = build_runtime_memory_bias_view(
        envelope=envelope,
        guard=read_guard,
        view_id="runtime_bias_trace_6_2:memory_bias_view",
    )
    bias_read_view = build_runtime_bias_read_view(
        runtime_read_view=runtime_read_view,
        memory_bias_view=memory_bias_view,
        read_view_id="runtime_bias_trace_6_2:bias_read_view",
    )
    consume_guard = build_runtime_bias_consumption_guard(
        runtime_context=runtime_context,
        bias_read_view=bias_read_view,
        guard_id="runtime_bias_trace_6_2:consume_guard",
    )
    prior = build_runtime_bias_prior(
        memory_bias_view=memory_bias_view,
        guard=consume_guard,
        prior_id="runtime_bias_trace_6_2:prior",
    )
    consume_context = build_runtime_bias_consumption_context(
        runtime_context=runtime_context,
        bias_read_view=bias_read_view,
        bias_prior=prior,
        context_id="runtime_bias_trace_6_2:consume_context",
    )

    trace_guard = build_runtime_bias_trace_guard(
        decision=decision,
        bias_context=consume_context,
        guard_id="runtime_bias_trace_6_2:trace_guard",
    )
    trace = build_runtime_bias_decision_trace(
        decision=decision,
        bias_prior=prior,
        guard=trace_guard,
        trace_id="runtime_bias_trace_6_2:trace",
    )
    traced_decision = build_runtime_bias_traced_decision(
        decision=decision,
        bias_trace=trace,
        traced_decision_id="runtime_bias_trace_6_2:traced_decision",
    )

    ready = all((
        source_runtime_bias_consume_6_1_ready,
        decision.decision_ready,
        prior.prior_ready,
        trace.trace_ready,
        traced_decision.traced_decision_ready,
        traced_decision.decision_type_preserved,
        traced_decision.reason_code_preserved,
        not traced_decision.decision_override_allowed,
        traced_decision.decision_identity_preserved,
        not traced_decision.runtime_execution_started,
    ))

    return asdict(RuntimeBiasTrace62Receipt(
        current_version=RUNTIME_BIAS_TRACE_6_2_VERSION,
        source_version=RUNTIME_BIAS_TRACE_6_2_SOURCE_VERSION,
        source_runtime_bias_consume_6_1_ready=source_runtime_bias_consume_6_1_ready,
        source_runtime_decision_ready=decision.decision_ready,
        source_bias_prior_ready=prior.prior_ready,
        bias_decision_trace_ready=trace.trace_ready,
        traced_decision_ready=traced_decision.traced_decision_ready,
        decision_type_preserved=traced_decision.decision_type_preserved,
        reason_code_preserved=traced_decision.reason_code_preserved,
        decision_override_allowed=traced_decision.decision_override_allowed,
        decision_identity_preserved=traced_decision.decision_identity_preserved,
        runtime_execution_started=traced_decision.runtime_execution_started,
        runtime_bias_trace_6_2_ready=ready,
    ))


def main() -> None:
    receipt = generate_runtime_bias_trace_6_2_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS TRACE 6.2 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_trace_6_2_ready"]:
        print("RUNTIME-BIAS-TRACE-6.2 PASSED")
    else:
        print("RUNTIME-BIAS-TRACE-6.2 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
