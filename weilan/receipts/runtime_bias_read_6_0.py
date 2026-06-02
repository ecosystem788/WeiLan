"""Receipt for RUNTIME-BIAS-READ-6.0."""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.memory.handoff import (
    MemoryRuntimeBiasHandoffEnvelope,
    MemoryRuntimeBiasHandoffItem,
)
from weilan.receipts.kernel_verified_wir_handoff_1_7 import (
    build_kernel_verified_wir_handoff_sample,
)
from weilan.receipts.memory_5_close import generate_memory_5_close_receipt
from weilan.runtime.bias_read import (
    RUNTIME_BIAS_READ_6_0_SOURCE_VERSION,
    RUNTIME_BIAS_READ_6_0_VERSION,
    RuntimeBiasReadGuard,
    RuntimeBiasReadView,
    RuntimeMemoryBiasView,
    build_runtime_bias_read_guard,
    build_runtime_bias_read_view,
    build_runtime_memory_bias_view,
)
from weilan.runtime.control import build_runtime_read_view_from_handoff


def _build_minimal_memory_bias_handoff_sample() -> MemoryRuntimeBiasHandoffEnvelope:
    """Build a minimal memory bias handoff envelope for receipt validation."""
    item = MemoryRuntimeBiasHandoffItem(
        item_id="runtime_bias_read_6_0:minimal_item",
        source_context_id="runtime_bias_read_6_0:minimal_context",
        source_bias_id="runtime_bias_read_6_0:minimal_bias",
        source_consumption_id="runtime_bias_read_6_0:minimal_consumption",
        source_runtime_decision_id="runtime_bias_read_6_0:minimal_decision",
        bias_kind="recall_light_bias",
        bias_target="next_competition_field",
        bias_strength=0.1,
        bias_cap=0.3,
        payload_ref_only=True,
    )
    envelope = MemoryRuntimeBiasHandoffEnvelope(
        envelope_id="runtime_bias_read_6_0:minimal_envelope",
        source_consumption_id="runtime_bias_read_6_0:minimal_consumption",
        handoff_items=(item,),
        handoff_ready=True,
        handoff_item_count=1,
        next_runtime_read_allowed=True,
        next_runtime_decision_executed=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
    )
    return envelope


@dataclass(frozen=True)
class RuntimeBiasRead60Receipt:
    current_version: str
    source_version: str
    source_memory_5_close_ready: bool
    memory_bias_handoff_loaded: bool
    runtime_read_view_loaded: bool
    runtime_bias_guard_passed: bool
    runtime_memory_bias_view_ready: bool
    runtime_read_view_bias_side_channel_ready: bool
    bias_item_count: int
    payload_ref_only: bool
    next_runtime_read_allowed: bool
    next_runtime_decision_not_executed: bool
    decision_changed: bool
    side_effect_executed: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_bias_read_6_0_ready: bool


def generate_runtime_bias_read_6_0_receipt() -> Dict[str, object]:
    """Generate RUNTIME-BIAS-READ-6.0 receipt."""
    # Source readiness
    memory_5_close = generate_memory_5_close_receipt()
    source_memory_5_close_ready = bool(memory_5_close.get("memory_5_close_ready"))

    # Build minimal memory bias handoff
    envelope = _build_minimal_memory_bias_handoff_sample()
    memory_bias_handoff_loaded = bool(envelope.envelope_id and envelope.handoff_ready)

    # Build runtime read view from kernel handoff
    _, _, kernel_handoff = build_kernel_verified_wir_handoff_sample()
    runtime_read_view = build_runtime_read_view_from_handoff(
        kernel_handoff,
        read_view_id="runtime_bias_read_6_0:runtime_read_view",
    )
    runtime_read_view_loaded = bool(runtime_read_view.read_view_ready)

    # Build runtime bias read guard
    guard = build_runtime_bias_read_guard(
        envelope,
        guard_id="runtime_bias_read_6_0:guard",
    )
    runtime_bias_guard_passed = guard.guard_passed

    # Build runtime memory bias view
    memory_bias_view = build_runtime_memory_bias_view(
        envelope,
        guard,
        view_id="runtime_bias_read_6_0:memory_bias_view",
    )
    runtime_memory_bias_view_ready = memory_bias_view.view_ready

    # Build combined runtime bias read view
    bias_read_view = build_runtime_bias_read_view(
        runtime_read_view,
        memory_bias_view,
        read_view_id="runtime_bias_read_6_0:bias_read_view",
    )
    runtime_read_view_bias_side_channel_ready = bias_read_view.bias_side_channel_ready

    # Extract key fields
    bias_item_count = memory_bias_view.bias_item_count
    payload_ref_only = memory_bias_view.payload_ref_only
    next_runtime_read_allowed = memory_bias_view.next_runtime_read_allowed
    next_runtime_decision_not_executed = memory_bias_view.next_runtime_decision_not_executed

    # Boundary checks
    decision_changed = bias_read_view.decision_changed
    side_effect_executed = bias_read_view.side_effect_executed
    output_created = envelope.output_created
    corpus_loaded = envelope.corpus_loaded
    vector_connected = envelope.vector_connected
    frontend_started = envelope.frontend_started

    # Ready logic
    ready = all((
        source_memory_5_close_ready,
        memory_bias_handoff_loaded,
        runtime_read_view_loaded,
        runtime_bias_guard_passed,
        runtime_memory_bias_view_ready,
        runtime_read_view_bias_side_channel_ready,
        bias_item_count > 0,
        payload_ref_only,
        next_runtime_read_allowed,
        next_runtime_decision_not_executed,
        not decision_changed,
        not side_effect_executed,
        not output_created,
        not corpus_loaded,
        not vector_connected,
        not frontend_started,
    ))

    receipt = RuntimeBiasRead60Receipt(
        current_version=RUNTIME_BIAS_READ_6_0_VERSION,
        source_version=RUNTIME_BIAS_READ_6_0_SOURCE_VERSION,
        source_memory_5_close_ready=source_memory_5_close_ready,
        memory_bias_handoff_loaded=memory_bias_handoff_loaded,
        runtime_read_view_loaded=runtime_read_view_loaded,
        runtime_bias_guard_passed=runtime_bias_guard_passed,
        runtime_memory_bias_view_ready=runtime_memory_bias_view_ready,
        runtime_read_view_bias_side_channel_ready=runtime_read_view_bias_side_channel_ready,
        bias_item_count=bias_item_count,
        payload_ref_only=payload_ref_only,
        next_runtime_read_allowed=next_runtime_read_allowed,
        next_runtime_decision_not_executed=next_runtime_decision_not_executed,
        decision_changed=decision_changed,
        side_effect_executed=side_effect_executed,
        output_created=output_created,
        corpus_loaded=corpus_loaded,
        vector_connected=vector_connected,
        frontend_started=frontend_started,
        runtime_bias_read_6_0_ready=ready,
    )

    return asdict(receipt)


def main():
    """Run RUNTIME-BIAS-READ-6.0 receipt."""
    receipt = generate_runtime_bias_read_6_0_receipt()

    print("=" * 60)
    print("=== RUNTIME BIAS READ 6.0 RECEIPT ===")
    print("=" * 60)

    for key, value in receipt.items():
        print(f"{key}: {value}")

    print("=" * 60)

    if receipt["runtime_bias_read_6_0_ready"]:
        print("✓ RUNTIME-BIAS-READ-6.0 PASSED")
        print("  Memory bias side channel is readable by runtime.")
        print("  No decision changes or side effects executed.")
    else:
        print("✗ RUNTIME-BIAS-READ-6.0 FAILED")

    print("=" * 60)


if __name__ == "__main__":
    main()
