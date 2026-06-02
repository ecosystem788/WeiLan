"""WeiLan memory-to-runtime handoff gates.

MEMORY-RUNTIME-BIAS-HANDOFF-5.5 packages the recall consumption context and
light bias into a handoff envelope for the next runtime read.
"""

from dataclasses import dataclass, field
from typing import Tuple

from weilan.memory.recall import (
    MemoryRecallBias,
    MemoryRecallConsumptionRecord,
    MemoryRecallContext,
)

MEMORY_RUNTIME_BIAS_HANDOFF_5_5_VERSION = "MEMORY-RUNTIME-BIAS-HANDOFF-5.5"
MEMORY_RUNTIME_BIAS_HANDOFF_5_5_SOURCE_VERSION = "MEMORY-RECALL-CONSUMPTION-5.4"


@dataclass(frozen=True)
class MemoryRuntimeBiasHandoffGuard:
    """Guard result for packaging recall bias into a runtime handoff."""

    guard_id: str
    source_context_id: str
    source_bias_id: str
    source_consumption_id: str
    context_ready: bool
    bias_ready: bool
    consumption_ready: bool
    bias_strength_within_cap: bool
    payload_ref_only: bool
    guard_passed: bool = True


@dataclass(frozen=True)
class MemoryRuntimeBiasHandoffItem:
    """Payload-ref-only bias handoff item."""

    item_id: str
    source_context_id: str
    source_bias_id: str
    source_consumption_id: str
    source_runtime_decision_id: str
    bias_kind: str
    bias_target: str
    bias_strength: float
    bias_cap: float
    payload_ref_only: bool = True
    item_ready: bool = True


@dataclass(frozen=True)
class MemoryRuntimeBiasHandoffEnvelope:
    """Envelope readable by a later runtime stage."""

    envelope_id: str
    source_consumption_id: str
    handoff_items: Tuple[MemoryRuntimeBiasHandoffItem, ...] = field(default_factory=tuple)
    handoff_item_count: int = 0
    handoff_ready: bool = True
    next_runtime_read_allowed: bool = True
    next_runtime_decision_executed: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False


def build_memory_runtime_bias_handoff_guard(
    context: MemoryRecallContext,
    bias: MemoryRecallBias,
    record: MemoryRecallConsumptionRecord,
    guard_id: str = "memory_runtime_bias_handoff_5_5:guard",
) -> MemoryRuntimeBiasHandoffGuard:
    """Guard recall context / bias / consumption record before handoff."""

    bias_strength_within_cap = bool(0.0 < bias.bias_strength <= bias.bias_cap)
    payload_ref_only = bool(context.payload_ref_only)
    guard_passed = all((
        context.context_ready,
        bias.bias_ready,
        record.consumption_ready,
        bias.source_context_id == context.context_id,
        record.source_context_id == context.context_id,
        record.source_bias_id == bias.bias_id,
        bias_strength_within_cap,
        payload_ref_only,
    ))
    return MemoryRuntimeBiasHandoffGuard(
        guard_id=guard_id,
        source_context_id=context.context_id,
        source_bias_id=bias.bias_id,
        source_consumption_id=record.consumption_id,
        context_ready=context.context_ready,
        bias_ready=bias.bias_ready,
        consumption_ready=record.consumption_ready,
        bias_strength_within_cap=bias_strength_within_cap,
        payload_ref_only=payload_ref_only,
        guard_passed=guard_passed,
    )


def build_memory_runtime_bias_handoff_item(
    context: MemoryRecallContext,
    bias: MemoryRecallBias,
    record: MemoryRecallConsumptionRecord,
    guard: MemoryRuntimeBiasHandoffGuard,
    item_id: str = "memory_runtime_bias_handoff_5_5:item",
) -> MemoryRuntimeBiasHandoffItem:
    """Build a payload-ref-only handoff item from recall bias."""

    item_ready = bool(guard.guard_passed)
    return MemoryRuntimeBiasHandoffItem(
        item_id=item_id,
        source_context_id=context.context_id,
        source_bias_id=bias.bias_id,
        source_consumption_id=record.consumption_id,
        source_runtime_decision_id=context.source_runtime_decision_id,
        bias_kind=bias.bias_kind,
        bias_target=bias.bias_target,
        bias_strength=bias.bias_strength,
        bias_cap=bias.bias_cap,
        payload_ref_only=context.payload_ref_only,
        item_ready=item_ready,
    )


def build_memory_runtime_bias_handoff_envelope(
    item: MemoryRuntimeBiasHandoffItem,
    envelope_id: str = "memory_runtime_bias_handoff_5_5:envelope",
) -> MemoryRuntimeBiasHandoffEnvelope:
    """Build a handoff envelope for a later runtime read."""

    handoff_items = (item,) if item.item_ready else tuple()
    handoff_item_count = len(handoff_items)
    handoff_ready = bool(
        handoff_item_count == 1
        and item.payload_ref_only
        and item.bias_strength <= item.bias_cap
    )
    return MemoryRuntimeBiasHandoffEnvelope(
        envelope_id=envelope_id,
        source_consumption_id=item.source_consumption_id,
        handoff_items=handoff_items,
        handoff_item_count=handoff_item_count,
        handoff_ready=handoff_ready,
        next_runtime_read_allowed=handoff_ready,
        next_runtime_decision_executed=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
    )


__all__ = [
    "MEMORY_RUNTIME_BIAS_HANDOFF_5_5_SOURCE_VERSION",
    "MEMORY_RUNTIME_BIAS_HANDOFF_5_5_VERSION",
    "MemoryRuntimeBiasHandoffEnvelope",
    "MemoryRuntimeBiasHandoffGuard",
    "MemoryRuntimeBiasHandoffItem",
    "build_memory_runtime_bias_handoff_envelope",
    "build_memory_runtime_bias_handoff_guard",
    "build_memory_runtime_bias_handoff_item",
]
