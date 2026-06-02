"""Close receipt for Runtime 6 memory-bias handoff chain."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.runtime_bias_consume_6_1 import generate_runtime_bias_consume_6_1_receipt
from weilan.receipts.runtime_bias_priority_6_3 import generate_runtime_bias_priority_6_3_receipt
from weilan.receipts.runtime_bias_ranking_6_4 import generate_runtime_bias_ranking_6_4_receipt
from weilan.receipts.runtime_bias_read_6_0 import generate_runtime_bias_read_6_0_receipt
from weilan.receipts.runtime_bias_selector_preview_6_5 import generate_runtime_bias_selector_preview_6_5_receipt
from weilan.receipts.runtime_bias_trace_6_2 import generate_runtime_bias_trace_6_2_receipt

RUNTIME_BIAS_6_CLOSE_VERSION = "RUNTIME-BIAS-6.close"
RUNTIME_BIAS_6_CLOSE_SOURCE_VERSION = "RUNTIME-BIAS-SELECTOR-PREVIEW-6.5"


@dataclass(frozen=True)
class RuntimeBias6CloseReceipt:
    current_version: str
    source_version: str
    runtime_bias_read_6_0_ready: bool
    runtime_bias_consume_6_1_ready: bool
    runtime_bias_trace_6_2_ready: bool
    runtime_bias_priority_6_3_ready: bool
    runtime_bias_ranking_6_4_ready: bool
    runtime_bias_selector_preview_6_5_ready: bool
    bias_observed: bool
    bias_consumed_as_prior: bool
    bias_decision_trace_ready: bool
    priority_hint_attached: bool
    ranking_view_attached: bool
    selector_can_read_ranking: bool
    selector_adopted_ranking: bool
    decision_type_preserved: bool
    reason_code_preserved: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    runtime_bias_6_close_ready: bool


def generate_runtime_bias_6_close_receipt() -> Dict[str, object]:
    read_6_0 = generate_runtime_bias_read_6_0_receipt()
    consume_6_1 = generate_runtime_bias_consume_6_1_receipt()
    trace_6_2 = generate_runtime_bias_trace_6_2_receipt()
    priority_6_3 = generate_runtime_bias_priority_6_3_receipt()
    ranking_6_4 = generate_runtime_bias_ranking_6_4_receipt()
    selector_preview_6_5 = generate_runtime_bias_selector_preview_6_5_receipt()

    runtime_bias_read_6_0_ready = bool(read_6_0.get("runtime_bias_read_6_0_ready"))
    runtime_bias_consume_6_1_ready = bool(consume_6_1.get("runtime_bias_consume_6_1_ready"))
    runtime_bias_trace_6_2_ready = bool(trace_6_2.get("runtime_bias_trace_6_2_ready"))
    runtime_bias_priority_6_3_ready = bool(priority_6_3.get("runtime_bias_priority_6_3_ready"))
    runtime_bias_ranking_6_4_ready = bool(ranking_6_4.get("runtime_bias_ranking_6_4_ready"))
    runtime_bias_selector_preview_6_5_ready = bool(
        selector_preview_6_5.get("runtime_bias_selector_preview_6_5_ready")
    )

    bias_observed = bool(consume_6_1.get("bias_observed"))
    bias_consumed_as_prior = bool(consume_6_1.get("bias_consumed_as_prior"))
    bias_decision_trace_ready = bool(trace_6_2.get("bias_decision_trace_ready"))
    priority_hint_attached = bool(priority_6_3.get("priority_hint_attached"))
    ranking_view_attached = bool(ranking_6_4.get("ranking_view_attached"))
    selector_can_read_ranking = bool(selector_preview_6_5.get("selector_can_read_ranking"))
    selector_adopted_ranking = bool(selector_preview_6_5.get("selector_adopted_ranking"))
    decision_type_preserved = bool(selector_preview_6_5.get("decision_type_preserved"))
    reason_code_preserved = bool(selector_preview_6_5.get("reason_code_preserved"))
    decision_override_allowed = bool(selector_preview_6_5.get("decision_override_allowed"))
    guard_override_allowed = bool(selector_preview_6_5.get("guard_override_allowed"))
    runtime_execution_started = bool(selector_preview_6_5.get("runtime_execution_started"))

    ready = all((
        runtime_bias_read_6_0_ready,
        runtime_bias_consume_6_1_ready,
        runtime_bias_trace_6_2_ready,
        runtime_bias_priority_6_3_ready,
        runtime_bias_ranking_6_4_ready,
        runtime_bias_selector_preview_6_5_ready,
        bias_observed,
        bias_consumed_as_prior,
        bias_decision_trace_ready,
        priority_hint_attached,
        ranking_view_attached,
        selector_can_read_ranking,
        not selector_adopted_ranking,
        decision_type_preserved,
        reason_code_preserved,
        not decision_override_allowed,
        not guard_override_allowed,
        not runtime_execution_started,
    ))

    return asdict(RuntimeBias6CloseReceipt(
        current_version=RUNTIME_BIAS_6_CLOSE_VERSION,
        source_version=RUNTIME_BIAS_6_CLOSE_SOURCE_VERSION,
        runtime_bias_read_6_0_ready=runtime_bias_read_6_0_ready,
        runtime_bias_consume_6_1_ready=runtime_bias_consume_6_1_ready,
        runtime_bias_trace_6_2_ready=runtime_bias_trace_6_2_ready,
        runtime_bias_priority_6_3_ready=runtime_bias_priority_6_3_ready,
        runtime_bias_ranking_6_4_ready=runtime_bias_ranking_6_4_ready,
        runtime_bias_selector_preview_6_5_ready=runtime_bias_selector_preview_6_5_ready,
        bias_observed=bias_observed,
        bias_consumed_as_prior=bias_consumed_as_prior,
        bias_decision_trace_ready=bias_decision_trace_ready,
        priority_hint_attached=priority_hint_attached,
        ranking_view_attached=ranking_view_attached,
        selector_can_read_ranking=selector_can_read_ranking,
        selector_adopted_ranking=selector_adopted_ranking,
        decision_type_preserved=decision_type_preserved,
        reason_code_preserved=reason_code_preserved,
        decision_override_allowed=decision_override_allowed,
        guard_override_allowed=guard_override_allowed,
        runtime_execution_started=runtime_execution_started,
        runtime_bias_6_close_ready=ready,
    ))


def main() -> None:
    receipt = generate_runtime_bias_6_close_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS 6 CLOSE RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_6_close_ready"]:
        print("RUNTIME-BIAS-6.close PASSED")
    else:
        print("RUNTIME-BIAS-6.close FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
