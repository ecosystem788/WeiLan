"""WeiLan runtime real handoff continuity layer.

RUNTIME-BIAS-HANDOFF-CONTINUITY-7.0 verifies that Runtime reads the real
Memory 5.5 handoff envelope lineage instead of the 6.x minimal receipt sample.
It keeps selector adoption disabled and starts no runtime execution.
"""

from dataclasses import dataclass

from weilan.memory.handoff import MemoryRuntimeBiasHandoffEnvelope
from weilan.runtime.bias_read import RuntimeBiasReadView
from weilan.runtime.bias_selector_preview import RuntimeBiasSelectorPreviewedDecision

RUNTIME_BIAS_HANDOFF_CONTINUITY_7_0_VERSION = "RUNTIME-BIAS-HANDOFF-CONTINUITY-7.0"
RUNTIME_BIAS_HANDOFF_CONTINUITY_7_0_SOURCE_VERSION = "RUNTIME-BIAS-6.close"


@dataclass(frozen=True)
class RuntimeBiasHandoffLineage:
    """Lineage projected from the real Memory 5.5 handoff envelope."""

    lineage_id: str
    source_envelope_id: str
    source_handoff_item_id: str
    source_context_id: str
    source_bias_id: str
    source_consumption_id: str
    source_runtime_decision_id: str
    bias_strength: float
    bias_cap: float
    payload_ref_only: bool
    lineage_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasHandoffContinuityGuard:
    """Guard for proving real handoff continuity without adoption."""

    guard_id: str
    source_envelope_id: str
    real_handoff_envelope_loaded: bool
    minimal_sample_used: bool
    lineage_ready: bool
    runtime_bias_read_ready: bool
    selector_preview_ready: bool
    selector_adopted_ranking: bool = False
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasHandoffContinuityView:
    """Runtime 7.0 view proving real Memory 5.5 handoff continuity."""

    view_id: str
    lineage: RuntimeBiasHandoffLineage
    source_bias_read_view_id: str
    source_previewed_decision_id: str
    envelope_id_preserved: bool
    handoff_item_id_preserved: bool
    source_context_id_preserved: bool
    source_bias_id_preserved: bool
    source_consumption_id_preserved: bool
    source_runtime_decision_id_preserved: bool
    bias_strength_preserved: bool
    bias_cap_preserved: bool
    payload_ref_only_preserved: bool
    selector_preview_ready: bool
    selector_adopted_ranking: bool = False
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    continuity_ready: bool = True


def build_runtime_bias_handoff_lineage(
    envelope: MemoryRuntimeBiasHandoffEnvelope,
    lineage_id: str = "runtime_bias_handoff_continuity_7_0:lineage",
) -> RuntimeBiasHandoffLineage:
    """Project source lineage from a real Memory 5.5 handoff envelope."""

    item = envelope.handoff_items[0] if envelope.handoff_items else None
    return RuntimeBiasHandoffLineage(
        lineage_id=lineage_id,
        source_envelope_id=envelope.envelope_id,
        source_handoff_item_id=item.item_id if item else "",
        source_context_id=item.source_context_id if item else "",
        source_bias_id=item.source_bias_id if item else "",
        source_consumption_id=item.source_consumption_id if item else envelope.source_consumption_id,
        source_runtime_decision_id=item.source_runtime_decision_id if item else "",
        bias_strength=item.bias_strength if item else 0.0,
        bias_cap=item.bias_cap if item else 0.0,
        payload_ref_only=item.payload_ref_only if item else False,
        lineage_ready=bool(
            envelope.handoff_ready
            and envelope.handoff_item_count == 1
            and item
            and item.item_ready
            and item.payload_ref_only
            and 0.0 < item.bias_strength <= item.bias_cap
        ),
    )


def build_runtime_bias_handoff_continuity_guard(
    envelope: MemoryRuntimeBiasHandoffEnvelope,
    lineage: RuntimeBiasHandoffLineage,
    bias_read_view: RuntimeBiasReadView,
    previewed_decision: RuntimeBiasSelectorPreviewedDecision,
    guard_id: str = "runtime_bias_handoff_continuity_7_0:guard",
) -> RuntimeBiasHandoffContinuityGuard:
    """Validate real handoff continuity while keeping selector preview-only."""

    real_handoff_envelope_loaded = bool(
        envelope.envelope_id.startswith("memory_runtime_bias_handoff_5_5:")
        and envelope.handoff_ready
        and envelope.handoff_item_count == 1
    )
    minimal_sample_used = bool(
        "minimal" in envelope.envelope_id
        or any("minimal" in item.item_id for item in envelope.handoff_items)
    )
    runtime_bias_read_ready = bool(
        bias_read_view.bias_side_channel_ready
        and not bias_read_view.decision_changed
        and not bias_read_view.side_effect_executed
    )
    selector_preview_ready = bool(previewed_decision.previewed_decision_ready)

    guard_passed = all((
        real_handoff_envelope_loaded,
        not minimal_sample_used,
        lineage.lineage_ready,
        runtime_bias_read_ready,
        selector_preview_ready,
        not previewed_decision.selector_adopted_ranking,
        not previewed_decision.decision_override_allowed,
        not previewed_decision.guard_override_allowed,
        not previewed_decision.runtime_execution_started,
    ))

    return RuntimeBiasHandoffContinuityGuard(
        guard_id=guard_id,
        source_envelope_id=envelope.envelope_id,
        real_handoff_envelope_loaded=real_handoff_envelope_loaded,
        minimal_sample_used=minimal_sample_used,
        lineage_ready=lineage.lineage_ready,
        runtime_bias_read_ready=runtime_bias_read_ready,
        selector_preview_ready=selector_preview_ready,
        selector_adopted_ranking=previewed_decision.selector_adopted_ranking,
        decision_override_allowed=previewed_decision.decision_override_allowed,
        guard_override_allowed=previewed_decision.guard_override_allowed,
        runtime_execution_started=previewed_decision.runtime_execution_started,
        guard_passed=guard_passed,
    )


def build_runtime_bias_handoff_continuity_view(
    envelope: MemoryRuntimeBiasHandoffEnvelope,
    lineage: RuntimeBiasHandoffLineage,
    bias_read_view: RuntimeBiasReadView,
    previewed_decision: RuntimeBiasSelectorPreviewedDecision,
    guard: RuntimeBiasHandoffContinuityGuard,
    view_id: str = "runtime_bias_handoff_continuity_7_0:view",
) -> RuntimeBiasHandoffContinuityView:
    """Build a continuity view over the real handoff and selector preview."""

    item = envelope.handoff_items[0] if envelope.handoff_items else None
    memory_bias_view = bias_read_view.memory_bias_view
    selector_preview = previewed_decision.selector_preview

    envelope_id_preserved = bool(memory_bias_view.source_envelope_id == envelope.envelope_id == lineage.source_envelope_id)
    handoff_item_id_preserved = bool(item and item.item_id in memory_bias_view.bias_item_refs and item.item_id == lineage.source_handoff_item_id)
    source_context_id_preserved = bool(item and item.source_context_id == lineage.source_context_id)
    source_bias_id_preserved = bool(item and item.source_bias_id == lineage.source_bias_id)
    source_consumption_id_preserved = bool(
        item
        and item.source_consumption_id == lineage.source_consumption_id
        and memory_bias_view.source_consumption_id == envelope.source_consumption_id
    )
    source_runtime_decision_id_preserved = bool(item and item.source_runtime_decision_id == lineage.source_runtime_decision_id)
    bias_strength_preserved = bool(
        item
        and lineage.bias_strength in memory_bias_view.bias_strengths
        and item.bias_strength == lineage.bias_strength
    )
    bias_cap_preserved = bool(
        item
        and lineage.bias_cap in memory_bias_view.bias_caps
        and item.bias_cap == lineage.bias_cap
    )
    payload_ref_only_preserved = bool(item and item.payload_ref_only and lineage.payload_ref_only and memory_bias_view.payload_ref_only)

    continuity_ready = all((
        guard.guard_passed,
        envelope_id_preserved,
        handoff_item_id_preserved,
        source_context_id_preserved,
        source_bias_id_preserved,
        source_consumption_id_preserved,
        source_runtime_decision_id_preserved,
        bias_strength_preserved,
        bias_cap_preserved,
        payload_ref_only_preserved,
        selector_preview.preview_ready,
        selector_preview.selector_can_read_ranking,
        not selector_preview.selector_adopted_ranking,
        not previewed_decision.decision_override_allowed,
        not previewed_decision.guard_override_allowed,
        not previewed_decision.runtime_execution_started,
    ))

    return RuntimeBiasHandoffContinuityView(
        view_id=view_id,
        lineage=lineage,
        source_bias_read_view_id=bias_read_view.read_view_id,
        source_previewed_decision_id=previewed_decision.previewed_decision_id,
        envelope_id_preserved=envelope_id_preserved,
        handoff_item_id_preserved=handoff_item_id_preserved,
        source_context_id_preserved=source_context_id_preserved,
        source_bias_id_preserved=source_bias_id_preserved,
        source_consumption_id_preserved=source_consumption_id_preserved,
        source_runtime_decision_id_preserved=source_runtime_decision_id_preserved,
        bias_strength_preserved=bias_strength_preserved,
        bias_cap_preserved=bias_cap_preserved,
        payload_ref_only_preserved=payload_ref_only_preserved,
        selector_preview_ready=selector_preview.preview_ready,
        selector_adopted_ranking=selector_preview.selector_adopted_ranking,
        decision_override_allowed=previewed_decision.decision_override_allowed,
        guard_override_allowed=previewed_decision.guard_override_allowed,
        runtime_execution_started=previewed_decision.runtime_execution_started,
        continuity_ready=continuity_ready,
    )


__all__ = [
    "RUNTIME_BIAS_HANDOFF_CONTINUITY_7_0_SOURCE_VERSION",
    "RUNTIME_BIAS_HANDOFF_CONTINUITY_7_0_VERSION",
    "RuntimeBiasHandoffContinuityGuard",
    "RuntimeBiasHandoffContinuityView",
    "RuntimeBiasHandoffLineage",
    "build_runtime_bias_handoff_continuity_guard",
    "build_runtime_bias_handoff_continuity_view",
    "build_runtime_bias_handoff_lineage",
]
