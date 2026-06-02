"""WeiLan runtime memory-bias read side channel.

RUNTIME-BIAS-READ-6.0 reads MemoryRuntimeBiasHandoffEnvelope as a
read-only side channel for runtime. It does not change RuntimeDecision and it
executes no side effects.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Tuple

from weilan.runtime.control import RuntimeReadView

if TYPE_CHECKING:
    from weilan.memory.handoff import MemoryRuntimeBiasHandoffEnvelope

RUNTIME_BIAS_READ_6_0_VERSION = "RUNTIME-BIAS-READ-6.0"
RUNTIME_BIAS_READ_6_0_SOURCE_VERSION = "MEMORY-5.close"


@dataclass(frozen=True)
class RuntimeBiasReadGuard:
    """Guard for reading memory bias into runtime as a side channel."""

    guard_id: str
    source_envelope_id: str
    handoff_ready: bool
    handoff_item_count: int
    next_runtime_read_allowed: bool
    next_runtime_decision_not_executed: bool
    all_items_payload_ref_only: bool
    bias_strength_within_cap: bool
    output_not_created: bool
    corpus_not_loaded: bool
    vector_not_connected: bool
    frontend_not_started: bool
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeMemoryBiasView:
    """Read-only runtime view of memory bias handoff items."""

    view_id: str
    source_envelope_id: str
    source_consumption_id: str
    source_memory_stage: str = "MEMORY-RUNTIME-BIAS-HANDOFF-5.5"
    bias_item_count: int = 0
    bias_item_refs: Tuple[str, ...] = field(default_factory=tuple)
    bias_kinds: Tuple[str, ...] = field(default_factory=tuple)
    bias_targets: Tuple[str, ...] = field(default_factory=tuple)
    bias_strengths: Tuple[float, ...] = field(default_factory=tuple)
    bias_caps: Tuple[float, ...] = field(default_factory=tuple)
    payload_ref_only: bool = False
    next_runtime_read_allowed: bool = False
    next_runtime_decision_not_executed: bool = False
    output_not_created: bool = False
    corpus_not_loaded: bool = False
    vector_not_connected: bool = False
    frontend_not_started: bool = False
    view_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasReadView:
    """Combined runtime read view with memory bias as a side channel."""

    read_view_id: str
    source_runtime_read_view_id: str
    runtime_read_view: RuntimeReadView
    memory_bias_view: RuntimeMemoryBiasView
    bias_side_channel_ready: bool
    decision_changed: bool = False
    side_effect_executed: bool = False


def build_runtime_bias_read_guard(
    envelope: MemoryRuntimeBiasHandoffEnvelope,
    guard_id: str = "runtime_bias_read_6_0:guard",
) -> RuntimeBiasReadGuard:
    """Validate a memory bias handoff envelope for read-only runtime use."""

    handoff_items = tuple(envelope.handoff_items)
    handoff_item_count = len(handoff_items)
    all_items_payload_ref_only = bool(
        handoff_item_count > 0
        and all(item.payload_ref_only for item in handoff_items)
    )
    bias_strength_within_cap = bool(
        handoff_item_count > 0
        and all(0.0 < item.bias_strength <= item.bias_cap for item in handoff_items)
    )
    next_runtime_decision_not_executed = not envelope.next_runtime_decision_executed
    output_not_created = not envelope.output_created
    corpus_not_loaded = not envelope.corpus_loaded
    vector_not_connected = not envelope.vector_connected
    frontend_not_started = not envelope.frontend_started

    guard_passed = all((
        bool(envelope.envelope_id),
        envelope.handoff_ready,
        envelope.handoff_item_count == handoff_item_count,
        handoff_item_count > 0,
        envelope.next_runtime_read_allowed,
        next_runtime_decision_not_executed,
        all_items_payload_ref_only,
        bias_strength_within_cap,
        output_not_created,
        corpus_not_loaded,
        vector_not_connected,
        frontend_not_started,
    ))

    return RuntimeBiasReadGuard(
        guard_id=guard_id,
        source_envelope_id=envelope.envelope_id,
        handoff_ready=envelope.handoff_ready,
        handoff_item_count=handoff_item_count,
        next_runtime_read_allowed=envelope.next_runtime_read_allowed,
        next_runtime_decision_not_executed=next_runtime_decision_not_executed,
        all_items_payload_ref_only=all_items_payload_ref_only,
        bias_strength_within_cap=bias_strength_within_cap,
        output_not_created=output_not_created,
        corpus_not_loaded=corpus_not_loaded,
        vector_not_connected=vector_not_connected,
        frontend_not_started=frontend_not_started,
        guard_passed=guard_passed,
    )


def build_runtime_memory_bias_view(
    envelope: MemoryRuntimeBiasHandoffEnvelope,
    guard: RuntimeBiasReadGuard,
    view_id: str = "runtime_bias_read_6_0:memory_bias_view",
) -> RuntimeMemoryBiasView:
    """Build a read-only runtime memory bias view from a guarded envelope."""

    handoff_items = tuple(envelope.handoff_items) if guard.guard_passed else tuple()
    bias_item_refs = tuple(item.item_id for item in handoff_items)
    bias_kinds = tuple(item.bias_kind for item in handoff_items)
    bias_targets = tuple(item.bias_target for item in handoff_items)
    bias_strengths = tuple(item.bias_strength for item in handoff_items)
    bias_caps = tuple(item.bias_cap for item in handoff_items)

    return RuntimeMemoryBiasView(
        view_id=view_id,
        source_envelope_id=envelope.envelope_id,
        source_consumption_id=envelope.source_consumption_id,
        source_memory_stage="MEMORY-RUNTIME-BIAS-HANDOFF-5.5",
        bias_item_count=len(handoff_items),
        bias_item_refs=bias_item_refs,
        bias_kinds=bias_kinds,
        bias_targets=bias_targets,
        bias_strengths=bias_strengths,
        bias_caps=bias_caps,
        payload_ref_only=guard.all_items_payload_ref_only,
        next_runtime_read_allowed=guard.next_runtime_read_allowed,
        next_runtime_decision_not_executed=guard.next_runtime_decision_not_executed,
        output_not_created=guard.output_not_created,
        corpus_not_loaded=guard.corpus_not_loaded,
        vector_not_connected=guard.vector_not_connected,
        frontend_not_started=guard.frontend_not_started,
        view_ready=guard.guard_passed,
    )


def build_runtime_bias_read_view(
    runtime_read_view: RuntimeReadView,
    memory_bias_view: RuntimeMemoryBiasView,
    read_view_id: str = "runtime_bias_read_6_0:read_view",
) -> RuntimeBiasReadView:
    """Attach memory bias view as a read-only side channel."""

    bias_side_channel_ready = bool(
        runtime_read_view.read_view_ready
        and memory_bias_view.view_ready
        and memory_bias_view.next_runtime_read_allowed
        and memory_bias_view.next_runtime_decision_not_executed
    )
    return RuntimeBiasReadView(
        read_view_id=read_view_id,
        source_runtime_read_view_id=runtime_read_view.read_view_id,
        runtime_read_view=runtime_read_view,
        memory_bias_view=memory_bias_view,
        bias_side_channel_ready=bias_side_channel_ready,
        decision_changed=False,
        side_effect_executed=False,
    )


__all__ = [
    "RUNTIME_BIAS_READ_6_0_SOURCE_VERSION",
    "RUNTIME_BIAS_READ_6_0_VERSION",
    "RuntimeBiasReadGuard",
    "RuntimeBiasReadView",
    "RuntimeMemoryBiasView",
    "build_runtime_bias_read_guard",
    "build_runtime_bias_read_view",
    "build_runtime_memory_bias_view",
]
