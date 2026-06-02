"""Receipt for RUNTIME-BIAS-SELECTOR-PREVIEW-6.5."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.kernel_verified_wir_handoff_1_7 import build_kernel_verified_wir_handoff_sample
from weilan.receipts.runtime_bias_ranking_6_4 import generate_runtime_bias_ranking_6_4_receipt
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
from weilan.runtime.bias_selector_preview import (
    RUNTIME_BIAS_SELECTOR_PREVIEW_6_5_SOURCE_VERSION,
    RUNTIME_BIAS_SELECTOR_PREVIEW_6_5_VERSION,
    build_runtime_bias_selector_preview,
    build_runtime_bias_selector_preview_guard,
    build_runtime_bias_selector_previewed_decision,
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
class RuntimeBiasSelectorPreview65Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_ranking_6_4_ready: bool
    source_ranked_decision_ready: bool
    ranking_view_ready: bool
    selector_preview_ready: bool
    selector_can_read_ranking: bool
    selector_adopted_ranking: bool
    selector_preview_attached: bool
    decision_type_preserved: bool
    reason_code_preserved: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    runtime_bias_selector_preview_6_5_ready: bool


def generate_runtime_bias_selector_preview_6_5_receipt() -> Dict[str, object]:
    source_6_4 = generate_runtime_bias_ranking_6_4_receipt()
    source_runtime_bias_ranking_6_4_ready = bool(source_6_4.get("runtime_bias_ranking_6_4_ready"))

    _, _, kernel_handoff = build_kernel_verified_wir_handoff_sample()
    runtime_read_view = build_runtime_read_view_from_handoff(
        kernel_handoff,
        read_view_id="runtime_bias_selector_preview_6_5:runtime_read_view",
    )
    boundary = build_runtime_boundary(boundary_id="runtime_bias_selector_preview_6_5:boundary")
    runtime_context = build_runtime_control_context(
        boundary=boundary,
        read_view=runtime_read_view,
        context_id="runtime_bias_selector_preview_6_5:runtime_context",
        context_mode="verified_handoff_read",
        blocked_reasons=("runtime_execution_not_allowed", "selector_preview_only"),
    )
    decision = build_runtime_decision_from_read_view(
        context=runtime_context,
        decision_id="runtime_bias_selector_preview_6_5:decision",
    )

    envelope = _build_minimal_memory_bias_handoff_sample()
    read_guard = build_runtime_bias_read_guard(envelope=envelope, guard_id="runtime_bias_selector_preview_6_5:read_guard")
    memory_bias_view = build_runtime_memory_bias_view(
        envelope=envelope,
        guard=read_guard,
        view_id="runtime_bias_selector_preview_6_5:memory_bias_view",
    )
    bias_read_view = build_runtime_bias_read_view(
        runtime_read_view=runtime_read_view,
        memory_bias_view=memory_bias_view,
        read_view_id="runtime_bias_selector_preview_6_5:bias_read_view",
    )
    consume_guard = build_runtime_bias_consumption_guard(
        runtime_context=runtime_context,
        bias_read_view=bias_read_view,
        guard_id="runtime_bias_selector_preview_6_5:consume_guard",
    )
    prior = build_runtime_bias_prior(
        memory_bias_view=memory_bias_view,
        guard=consume_guard,
        prior_id="runtime_bias_selector_preview_6_5:prior",
    )
    consume_context = build_runtime_bias_consumption_context(
        runtime_context=runtime_context,
        bias_read_view=bias_read_view,
        bias_prior=prior,
        context_id="runtime_bias_selector_preview_6_5:consume_context",
    )
    trace_guard = build_runtime_bias_trace_guard(
        decision=decision,
        bias_context=consume_context,
        guard_id="runtime_bias_selector_preview_6_5:trace_guard",
    )
    trace = build_runtime_bias_decision_trace(
        decision=decision,
        bias_prior=prior,
        guard=trace_guard,
        trace_id="runtime_bias_selector_preview_6_5:trace",
    )
    traced_decision = build_runtime_bias_traced_decision(
        decision=decision,
        bias_trace=trace,
        traced_decision_id="runtime_bias_selector_preview_6_5:traced_decision",
    )
    priority_guard = build_runtime_bias_priority_guard(
        traced_decision=traced_decision,
        guard_id="runtime_bias_selector_preview_6_5:priority_guard",
    )
    priority_hint = build_runtime_bias_priority_hint(
        traced_decision=traced_decision,
        guard=priority_guard,
        hint_id="runtime_bias_selector_preview_6_5:priority_hint",
    )
    prioritized_decision = build_runtime_bias_prioritized_decision(
        traced_decision=traced_decision,
        priority_hint=priority_hint,
        prioritized_decision_id="runtime_bias_selector_preview_6_5:prioritized_decision",
    )
    ranking_guard = build_runtime_bias_ranking_guard(
        prioritized_decision=prioritized_decision,
        guard_id="runtime_bias_selector_preview_6_5:ranking_guard",
    )
    candidate = build_runtime_bias_ranking_candidate(
        prioritized_decision=prioritized_decision,
        guard=ranking_guard,
        candidate_id="runtime_bias_selector_preview_6_5:candidate:0",
    )
    ranking_view = build_runtime_bias_ranking_view(
        prioritized_decision=prioritized_decision,
        candidate=candidate,
        ranking_view_id="runtime_bias_selector_preview_6_5:ranking_view",
    )
    ranked_decision = build_runtime_bias_ranked_decision(
        prioritized_decision=prioritized_decision,
        ranking_view=ranking_view,
        ranked_decision_id="runtime_bias_selector_preview_6_5:ranked_decision",
    )
    preview_guard = build_runtime_bias_selector_preview_guard(
        ranked_decision=ranked_decision,
        guard_id="runtime_bias_selector_preview_6_5:preview_guard",
    )
    selector_preview = build_runtime_bias_selector_preview(
        ranked_decision=ranked_decision,
        guard=preview_guard,
        preview_id="runtime_bias_selector_preview_6_5:preview",
    )
    previewed_decision = build_runtime_bias_selector_previewed_decision(
        ranked_decision=ranked_decision,
        selector_preview=selector_preview,
        previewed_decision_id="runtime_bias_selector_preview_6_5:previewed_decision",
    )

    ready = all((
        source_runtime_bias_ranking_6_4_ready,
        ranked_decision.ranked_decision_ready,
        ranking_view.ranking_view_ready,
        selector_preview.preview_ready,
        selector_preview.selector_can_read_ranking,
        not selector_preview.selector_adopted_ranking,
        previewed_decision.selector_preview_attached,
        previewed_decision.decision_type_preserved,
        previewed_decision.reason_code_preserved,
        not previewed_decision.decision_override_allowed,
        not previewed_decision.guard_override_allowed,
        not previewed_decision.runtime_execution_started,
        previewed_decision.previewed_decision_ready,
    ))

    return asdict(RuntimeBiasSelectorPreview65Receipt(
        current_version=RUNTIME_BIAS_SELECTOR_PREVIEW_6_5_VERSION,
        source_version=RUNTIME_BIAS_SELECTOR_PREVIEW_6_5_SOURCE_VERSION,
        source_runtime_bias_ranking_6_4_ready=source_runtime_bias_ranking_6_4_ready,
        source_ranked_decision_ready=ranked_decision.ranked_decision_ready,
        ranking_view_ready=ranking_view.ranking_view_ready,
        selector_preview_ready=selector_preview.preview_ready,
        selector_can_read_ranking=selector_preview.selector_can_read_ranking,
        selector_adopted_ranking=selector_preview.selector_adopted_ranking,
        selector_preview_attached=previewed_decision.selector_preview_attached,
        decision_type_preserved=previewed_decision.decision_type_preserved,
        reason_code_preserved=previewed_decision.reason_code_preserved,
        decision_override_allowed=previewed_decision.decision_override_allowed,
        guard_override_allowed=previewed_decision.guard_override_allowed,
        runtime_execution_started=previewed_decision.runtime_execution_started,
        runtime_bias_selector_preview_6_5_ready=ready,
    ))


def main() -> None:
    receipt = generate_runtime_bias_selector_preview_6_5_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS SELECTOR PREVIEW 6.5 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_selector_preview_6_5_ready"]:
        print("RUNTIME-BIAS-SELECTOR-PREVIEW-6.5 PASSED")
    else:
        print("RUNTIME-BIAS-SELECTOR-PREVIEW-6.5 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
