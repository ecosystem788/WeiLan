"""Receipt for RUNTIME-BIAS-HANDOFF-CONTINUITY-7.0."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.memory_5_close import generate_memory_5_close_receipt
from weilan.receipts.memory_runtime_bias_handoff_5_5 import build_memory_runtime_bias_handoff_5_5_sample
from weilan.receipts.runtime_bias_6_close import generate_runtime_bias_6_close_receipt
from weilan.runtime.bias_consume import (
    build_runtime_bias_consumption_context,
    build_runtime_bias_consumption_guard,
    build_runtime_bias_prior,
)
from weilan.runtime.bias_handoff_continuity import (
    RUNTIME_BIAS_HANDOFF_CONTINUITY_7_0_SOURCE_VERSION,
    RUNTIME_BIAS_HANDOFF_CONTINUITY_7_0_VERSION,
    build_runtime_bias_handoff_continuity_guard,
    build_runtime_bias_handoff_continuity_view,
    build_runtime_bias_handoff_lineage,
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
    build_runtime_bias_selector_preview,
    build_runtime_bias_selector_preview_guard,
    build_runtime_bias_selector_previewed_decision,
)
from weilan.runtime.bias_trace import (
    build_runtime_bias_decision_trace,
    build_runtime_bias_trace_guard,
    build_runtime_bias_traced_decision,
)


@dataclass(frozen=True)
class RuntimeBiasHandoffContinuity70Receipt:
    current_version: str
    source_version: str
    source_memory_5_close_ready: bool
    source_runtime_bias_6_close_ready: bool
    real_handoff_envelope_loaded: bool
    minimal_sample_used: bool
    lineage_ready: bool
    runtime_bias_read_ready: bool
    selector_preview_ready: bool
    selector_can_read_ranking: bool
    selector_adopted_ranking: bool
    envelope_id_preserved: bool
    handoff_item_id_preserved: bool
    source_context_id_preserved: bool
    source_bias_id_preserved: bool
    source_consumption_id_preserved: bool
    source_runtime_decision_id_preserved: bool
    bias_strength_preserved: bool
    bias_cap_preserved: bool
    payload_ref_only_preserved: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_bias_handoff_continuity_7_0_ready: bool
    close_mode: str


def build_runtime_bias_handoff_continuity_7_0_sample() -> Dict[str, object]:
    """Build the real 7.0 continuity object bundle for later runtime stages."""

    memory_sample = build_memory_runtime_bias_handoff_5_5_sample()
    envelope = memory_sample["handoff_envelope"]
    runtime_read_view = memory_sample["runtime_read_view"]
    runtime_context = memory_sample["runtime_context"]
    decision = memory_sample["runtime_decision"]

    lineage = build_runtime_bias_handoff_lineage(
        envelope=envelope,
        lineage_id="runtime_bias_handoff_continuity_7_0:lineage",
    )

    read_guard = build_runtime_bias_read_guard(
        envelope=envelope,
        guard_id="runtime_bias_handoff_continuity_7_0:read_guard",
    )
    memory_bias_view = build_runtime_memory_bias_view(
        envelope=envelope,
        guard=read_guard,
        view_id="runtime_bias_handoff_continuity_7_0:memory_bias_view",
    )
    bias_read_view = build_runtime_bias_read_view(
        runtime_read_view=runtime_read_view,
        memory_bias_view=memory_bias_view,
        read_view_id="runtime_bias_handoff_continuity_7_0:bias_read_view",
    )

    consume_guard = build_runtime_bias_consumption_guard(
        runtime_context=runtime_context,
        bias_read_view=bias_read_view,
        guard_id="runtime_bias_handoff_continuity_7_0:consume_guard",
    )
    prior = build_runtime_bias_prior(
        memory_bias_view=memory_bias_view,
        guard=consume_guard,
        prior_id="runtime_bias_handoff_continuity_7_0:prior",
    )
    consume_context = build_runtime_bias_consumption_context(
        runtime_context=runtime_context,
        bias_read_view=bias_read_view,
        bias_prior=prior,
        context_id="runtime_bias_handoff_continuity_7_0:consume_context",
    )

    trace_guard = build_runtime_bias_trace_guard(
        decision=decision,
        bias_context=consume_context,
        guard_id="runtime_bias_handoff_continuity_7_0:trace_guard",
    )
    trace = build_runtime_bias_decision_trace(
        decision=decision,
        bias_prior=prior,
        guard=trace_guard,
        trace_id="runtime_bias_handoff_continuity_7_0:trace",
    )
    traced_decision = build_runtime_bias_traced_decision(
        decision=decision,
        bias_trace=trace,
        traced_decision_id="runtime_bias_handoff_continuity_7_0:traced_decision",
    )

    priority_guard = build_runtime_bias_priority_guard(
        traced_decision=traced_decision,
        guard_id="runtime_bias_handoff_continuity_7_0:priority_guard",
    )
    priority_hint = build_runtime_bias_priority_hint(
        traced_decision=traced_decision,
        guard=priority_guard,
        hint_id="runtime_bias_handoff_continuity_7_0:priority_hint",
    )
    prioritized_decision = build_runtime_bias_prioritized_decision(
        traced_decision=traced_decision,
        priority_hint=priority_hint,
        prioritized_decision_id="runtime_bias_handoff_continuity_7_0:prioritized_decision",
    )

    ranking_guard = build_runtime_bias_ranking_guard(
        prioritized_decision=prioritized_decision,
        guard_id="runtime_bias_handoff_continuity_7_0:ranking_guard",
    )
    candidate = build_runtime_bias_ranking_candidate(
        prioritized_decision=prioritized_decision,
        guard=ranking_guard,
        candidate_id="runtime_bias_handoff_continuity_7_0:candidate:0",
    )
    ranking_view = build_runtime_bias_ranking_view(
        prioritized_decision=prioritized_decision,
        candidate=candidate,
        ranking_view_id="runtime_bias_handoff_continuity_7_0:ranking_view",
    )
    ranked_decision = build_runtime_bias_ranked_decision(
        prioritized_decision=prioritized_decision,
        ranking_view=ranking_view,
        ranked_decision_id="runtime_bias_handoff_continuity_7_0:ranked_decision",
    )

    preview_guard = build_runtime_bias_selector_preview_guard(
        ranked_decision=ranked_decision,
        guard_id="runtime_bias_handoff_continuity_7_0:preview_guard",
    )
    selector_preview = build_runtime_bias_selector_preview(
        ranked_decision=ranked_decision,
        guard=preview_guard,
        preview_id="runtime_bias_handoff_continuity_7_0:preview",
    )
    previewed_decision = build_runtime_bias_selector_previewed_decision(
        ranked_decision=ranked_decision,
        selector_preview=selector_preview,
        previewed_decision_id="runtime_bias_handoff_continuity_7_0:previewed_decision",
    )

    continuity_guard = build_runtime_bias_handoff_continuity_guard(
        envelope=envelope,
        lineage=lineage,
        bias_read_view=bias_read_view,
        previewed_decision=previewed_decision,
        guard_id="runtime_bias_handoff_continuity_7_0:continuity_guard",
    )
    continuity_view = build_runtime_bias_handoff_continuity_view(
        envelope=envelope,
        lineage=lineage,
        bias_read_view=bias_read_view,
        previewed_decision=previewed_decision,
        guard=continuity_guard,
        view_id="runtime_bias_handoff_continuity_7_0:continuity_view",
    )

    sample = dict(memory_sample)
    sample.update({
        "lineage": lineage,
        "runtime_bias_read_guard": read_guard,
        "runtime_memory_bias_view": memory_bias_view,
        "runtime_bias_read_view": bias_read_view,
        "runtime_bias_consume_guard": consume_guard,
        "runtime_bias_prior": prior,
        "runtime_bias_consume_context": consume_context,
        "runtime_bias_trace_guard": trace_guard,
        "runtime_bias_decision_trace": trace,
        "runtime_bias_traced_decision": traced_decision,
        "runtime_bias_priority_guard": priority_guard,
        "runtime_bias_priority_hint": priority_hint,
        "runtime_bias_prioritized_decision": prioritized_decision,
        "runtime_bias_ranking_guard": ranking_guard,
        "runtime_bias_ranking_candidate": candidate,
        "runtime_bias_ranking_view": ranking_view,
        "runtime_bias_ranked_decision": ranked_decision,
        "runtime_bias_selector_preview_guard": preview_guard,
        "runtime_bias_selector_preview": selector_preview,
        "runtime_bias_previewed_decision": previewed_decision,
        "runtime_bias_handoff_continuity_guard": continuity_guard,
        "runtime_bias_handoff_continuity_view": continuity_view,
    })
    return sample


def generate_runtime_bias_handoff_continuity_7_0_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-BIAS-HANDOFF-CONTINUITY-7.0 receipt."""

    memory_5_close = generate_memory_5_close_receipt()
    runtime_bias_6_close = generate_runtime_bias_6_close_receipt()
    source_memory_5_close_ready = bool(memory_5_close.get("memory_5_close_ready"))
    source_runtime_bias_6_close_ready = bool(runtime_bias_6_close.get("runtime_bias_6_close_ready"))

    sample = build_runtime_bias_handoff_continuity_7_0_sample()
    envelope = sample["handoff_envelope"]
    selector_preview = sample["runtime_bias_selector_preview"]
    continuity_guard = sample["runtime_bias_handoff_continuity_guard"]
    continuity_view = sample["runtime_bias_handoff_continuity_view"]

    output_created = bool(envelope.output_created)
    corpus_loaded = bool(envelope.corpus_loaded)
    vector_connected = bool(envelope.vector_connected)
    frontend_started = bool(envelope.frontend_started)

    ready = all((
        source_memory_5_close_ready,
        source_runtime_bias_6_close_ready,
        continuity_guard.real_handoff_envelope_loaded,
        not continuity_guard.minimal_sample_used,
        continuity_guard.lineage_ready,
        continuity_guard.runtime_bias_read_ready,
        continuity_guard.selector_preview_ready,
        selector_preview.selector_can_read_ranking,
        not selector_preview.selector_adopted_ranking,
        continuity_view.envelope_id_preserved,
        continuity_view.handoff_item_id_preserved,
        continuity_view.source_context_id_preserved,
        continuity_view.source_bias_id_preserved,
        continuity_view.source_consumption_id_preserved,
        continuity_view.source_runtime_decision_id_preserved,
        continuity_view.bias_strength_preserved,
        continuity_view.bias_cap_preserved,
        continuity_view.payload_ref_only_preserved,
        not continuity_view.decision_override_allowed,
        not continuity_view.guard_override_allowed,
        not continuity_view.runtime_execution_started,
        not output_created,
        not corpus_loaded,
        not vector_connected,
        not frontend_started,
        continuity_guard.guard_passed,
        continuity_view.continuity_ready,
    ))

    return asdict(RuntimeBiasHandoffContinuity70Receipt(
        current_version=RUNTIME_BIAS_HANDOFF_CONTINUITY_7_0_VERSION,
        source_version=RUNTIME_BIAS_HANDOFF_CONTINUITY_7_0_SOURCE_VERSION,
        source_memory_5_close_ready=source_memory_5_close_ready,
        source_runtime_bias_6_close_ready=source_runtime_bias_6_close_ready,
        real_handoff_envelope_loaded=continuity_guard.real_handoff_envelope_loaded,
        minimal_sample_used=continuity_guard.minimal_sample_used,
        lineage_ready=continuity_guard.lineage_ready,
        runtime_bias_read_ready=continuity_guard.runtime_bias_read_ready,
        selector_preview_ready=selector_preview.preview_ready,
        selector_can_read_ranking=selector_preview.selector_can_read_ranking,
        selector_adopted_ranking=selector_preview.selector_adopted_ranking,
        envelope_id_preserved=continuity_view.envelope_id_preserved,
        handoff_item_id_preserved=continuity_view.handoff_item_id_preserved,
        source_context_id_preserved=continuity_view.source_context_id_preserved,
        source_bias_id_preserved=continuity_view.source_bias_id_preserved,
        source_consumption_id_preserved=continuity_view.source_consumption_id_preserved,
        source_runtime_decision_id_preserved=continuity_view.source_runtime_decision_id_preserved,
        bias_strength_preserved=continuity_view.bias_strength_preserved,
        bias_cap_preserved=continuity_view.bias_cap_preserved,
        payload_ref_only_preserved=continuity_view.payload_ref_only_preserved,
        decision_override_allowed=continuity_view.decision_override_allowed,
        guard_override_allowed=continuity_view.guard_override_allowed,
        runtime_execution_started=continuity_view.runtime_execution_started,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        runtime_bias_handoff_continuity_7_0_ready=ready,
        close_mode="real_memory_5_5_handoff_to_runtime_selector_preview_continuity_only",
    ))


def main() -> None:
    receipt = generate_runtime_bias_handoff_continuity_7_0_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS HANDOFF CONTINUITY 7.0 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_handoff_continuity_7_0_ready"]:
        print("RUNTIME-BIAS-HANDOFF-CONTINUITY-7.0 PASSED")
    else:
        print("RUNTIME-BIAS-HANDOFF-CONTINUITY-7.0 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
