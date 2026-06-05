"""WeiLan same-trace recall derived-bias handoff layer.

MEMORY-RUNTIME-TRACE-DERIVED-BIAS-HANDOFF-9.2 packages the 9.1 same-trace
recall candidate as a derived bias handoff for a later runtime read. It does
not consume the handoff, influence a next-decision candidate, finalize a runtime
decision, start runtime execution, write memory again, or create output.
"""

from dataclasses import dataclass, field
from typing import Tuple

from weilan.memory.trace_recall import MemoryRuntimeTraceRecallCandidate, MemoryRuntimeTraceRecallView

MEMORY_RUNTIME_TRACE_DERIVED_BIAS_HANDOFF_9_2_VERSION = "MEMORY-RUNTIME-TRACE-DERIVED-BIAS-HANDOFF-9.2"
MEMORY_RUNTIME_TRACE_DERIVED_BIAS_HANDOFF_9_2_SOURCE_VERSION = "MEMORY-RUNTIME-TRACE-RECALL-9.1"

DERIVED_BIAS_KIND_SAME_TRACE_RECALL = "same_trace_recall_bias"
DERIVED_BIAS_TARGET_NEXT_DECISION_CONTEXT = "runtime_next_decision_candidate_context"


@dataclass(frozen=True)
class MemoryRuntimeTraceDerivedBiasGuard:
    """Guard same-trace recall before derived bias handoff creation."""

    guard_id: str
    source_recall_view_id: str
    source_recall_candidate_id: str
    same_trace_recall_candidate_readable: bool
    recalled_trace_source_matches_written_trace: bool
    recall_performed: bool
    candidate_not_returned_in_9_1: bool
    derived_bias_not_created_in_9_1: bool
    runtime_handoff_not_created_in_9_1: bool
    bias_strength_within_cap: bool
    payload_ref_only: bool
    derived_bias_creation_allowed: bool
    runtime_bias_handoff_allowed: bool
    next_decision_candidate_influence_allowed: bool = False
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class MemoryRuntimeTraceDerivedBias:
    """Derived bias built from a recalled same-trace candidate."""

    bias_id: str
    source_recall_candidate_id: str
    source_runtime_trace_id: str
    source_record_id: str
    source_8_0_view_id: str
    source_influenced_candidate_id: str
    bias_kind: str
    bias_target: str
    bias_strength: float
    bias_cap: float
    payload_ref_only: bool = True
    decision_override_allowed: bool = False
    next_decision_candidate_influence_allowed: bool = False
    bias_ready: bool = True


@dataclass(frozen=True)
class MemoryRuntimeTraceDerivedBiasHandoffItem:
    """Payload-ref-only handoff item for same-trace derived bias."""

    item_id: str
    source_bias_id: str
    source_recall_candidate_id: str
    source_runtime_trace_id: str
    source_record_id: str
    bias_kind: str
    bias_target: str
    bias_strength: float
    bias_cap: float
    payload_ref_only: bool = True
    item_ready: bool = True


@dataclass(frozen=True)
class MemoryRuntimeTraceDerivedBiasHandoffEnvelope:
    """Envelope readable by a later runtime stage."""

    envelope_id: str
    source_handoff_item_id: str
    source_bias_id: str
    source_runtime_trace_id: str
    handoff_items: Tuple[MemoryRuntimeTraceDerivedBiasHandoffItem, ...] = field(default_factory=tuple)
    handoff_item_count: int = 0
    handoff_ready: bool = True
    derived_bias_returned_to_runtime: bool = True
    next_runtime_read_allowed: bool = True
    next_decision_candidate_influenced_by_recall: bool = False
    runtime_decision_finalized: bool = False
    runtime_execution_started: bool = False
    memory_write_performed_again: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False


def build_memory_runtime_trace_derived_bias_guard(
    recall_view: MemoryRuntimeTraceRecallView,
    recall_candidate: MemoryRuntimeTraceRecallCandidate,
    guard_id: str = "runtime_memory_derived_bias_handoff_9_2:guard",
) -> MemoryRuntimeTraceDerivedBiasGuard:
    """Guard same-trace recall before creating a derived bias."""

    same_trace_recall_candidate_readable = bool(
        recall_candidate.candidate_ready
        and recall_candidate.recalled_from_internal_store
        and recall_candidate.source_runtime_trace_id == recall_view.recalled_runtime_trace_id
    )
    recalled_trace_source_matches_written_trace = bool(
        recall_view.recalled_trace_source_matches_written_trace
        and recall_view.written_runtime_trace_id == recall_candidate.source_runtime_trace_id
        and recall_view.recalled_runtime_trace_id == recall_candidate.source_runtime_trace_id
    )
    candidate_not_returned_in_9_1 = not recall_view.candidate_returned_to_runtime
    derived_bias_not_created_in_9_1 = not recall_view.derived_bias_created
    runtime_handoff_not_created_in_9_1 = not recall_view.runtime_bias_handoff_created
    bias_strength_within_cap = bool(0.0 < recall_candidate.pressure_strength <= recall_candidate.pressure_cap)
    payload_ref_only = bool(recall_candidate.payload_ref_only)
    derived_bias_creation_allowed = bool(
        same_trace_recall_candidate_readable
        and recalled_trace_source_matches_written_trace
        and derived_bias_not_created_in_9_1
    )
    runtime_bias_handoff_allowed = bool(derived_bias_creation_allowed and runtime_handoff_not_created_in_9_1)
    guard_passed = bool(
        recall_view.recall_view_ready
        and recall_view.recall_performed
        and same_trace_recall_candidate_readable
        and recalled_trace_source_matches_written_trace
        and candidate_not_returned_in_9_1
        and derived_bias_not_created_in_9_1
        and runtime_handoff_not_created_in_9_1
        and bias_strength_within_cap
        and payload_ref_only
        and derived_bias_creation_allowed
        and runtime_bias_handoff_allowed
        and not recall_view.next_decision_candidate_influenced_by_recall
        and not recall_view.runtime_execution_started
        and not recall_view.output_created
        and not recall_view.persistent_external_store_read
        and not recall_view.corpus_loaded
        and not recall_view.vector_connected
        and not recall_view.frontend_started
    )
    return MemoryRuntimeTraceDerivedBiasGuard(
        guard_id=guard_id,
        source_recall_view_id=recall_view.view_id,
        source_recall_candidate_id=recall_candidate.candidate_id,
        same_trace_recall_candidate_readable=same_trace_recall_candidate_readable,
        recalled_trace_source_matches_written_trace=recalled_trace_source_matches_written_trace,
        recall_performed=recall_view.recall_performed,
        candidate_not_returned_in_9_1=candidate_not_returned_in_9_1,
        derived_bias_not_created_in_9_1=derived_bias_not_created_in_9_1,
        runtime_handoff_not_created_in_9_1=runtime_handoff_not_created_in_9_1,
        bias_strength_within_cap=bias_strength_within_cap,
        payload_ref_only=payload_ref_only,
        derived_bias_creation_allowed=derived_bias_creation_allowed,
        runtime_bias_handoff_allowed=runtime_bias_handoff_allowed,
        next_decision_candidate_influence_allowed=False,
        runtime_decision_finalize_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        output_create_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


def build_memory_runtime_trace_derived_bias(
    recall_candidate: MemoryRuntimeTraceRecallCandidate,
    guard: MemoryRuntimeTraceDerivedBiasGuard,
    bias_id: str = "runtime_memory_derived_bias_handoff_9_2:bias",
) -> MemoryRuntimeTraceDerivedBias:
    """Build a derived bias from a recalled same-trace candidate."""

    bias_ready = bool(
        guard.guard_passed
        and guard.derived_bias_creation_allowed
        and guard.bias_strength_within_cap
        and not guard.next_decision_candidate_influence_allowed
        and not guard.runtime_decision_finalize_allowed
        and not guard.runtime_execution_allowed
        and not guard.memory_write_allowed
        and not guard.output_create_allowed
    )
    return MemoryRuntimeTraceDerivedBias(
        bias_id=bias_id,
        source_recall_candidate_id=recall_candidate.candidate_id,
        source_runtime_trace_id=recall_candidate.source_runtime_trace_id,
        source_record_id=recall_candidate.source_record_id,
        source_8_0_view_id=recall_candidate.source_8_0_view_id,
        source_influenced_candidate_id=recall_candidate.source_influenced_candidate_id,
        bias_kind=DERIVED_BIAS_KIND_SAME_TRACE_RECALL,
        bias_target=DERIVED_BIAS_TARGET_NEXT_DECISION_CONTEXT,
        bias_strength=recall_candidate.pressure_strength if bias_ready else 0.0,
        bias_cap=recall_candidate.pressure_cap if bias_ready else 0.0,
        payload_ref_only=recall_candidate.payload_ref_only,
        decision_override_allowed=False,
        next_decision_candidate_influence_allowed=False,
        bias_ready=bias_ready,
    )


def build_memory_runtime_trace_derived_bias_handoff_item(
    bias: MemoryRuntimeTraceDerivedBias,
    guard: MemoryRuntimeTraceDerivedBiasGuard,
    item_id: str = "runtime_memory_derived_bias_handoff_9_2:item",
) -> MemoryRuntimeTraceDerivedBiasHandoffItem:
    """Build a handoff item from a same-trace derived bias."""

    item_ready = bool(
        guard.guard_passed
        and guard.runtime_bias_handoff_allowed
        and bias.bias_ready
        and bias.payload_ref_only
        and 0.0 < bias.bias_strength <= bias.bias_cap
    )
    return MemoryRuntimeTraceDerivedBiasHandoffItem(
        item_id=item_id,
        source_bias_id=bias.bias_id,
        source_recall_candidate_id=bias.source_recall_candidate_id,
        source_runtime_trace_id=bias.source_runtime_trace_id,
        source_record_id=bias.source_record_id,
        bias_kind=bias.bias_kind,
        bias_target=bias.bias_target,
        bias_strength=bias.bias_strength,
        bias_cap=bias.bias_cap,
        payload_ref_only=bias.payload_ref_only,
        item_ready=item_ready,
    )


def build_memory_runtime_trace_derived_bias_handoff_envelope(
    item: MemoryRuntimeTraceDerivedBiasHandoffItem,
    envelope_id: str = "runtime_memory_derived_bias_handoff_9_2:envelope",
) -> MemoryRuntimeTraceDerivedBiasHandoffEnvelope:
    """Build a runtime-readable handoff envelope without consuming it."""

    handoff_items = (item,) if item.item_ready else tuple()
    handoff_item_count = len(handoff_items)
    handoff_ready = bool(
        handoff_item_count == 1
        and item.payload_ref_only
        and 0.0 < item.bias_strength <= item.bias_cap
    )
    return MemoryRuntimeTraceDerivedBiasHandoffEnvelope(
        envelope_id=envelope_id,
        source_handoff_item_id=item.item_id if handoff_ready else "",
        source_bias_id=item.source_bias_id if handoff_ready else "",
        source_runtime_trace_id=item.source_runtime_trace_id if handoff_ready else "",
        handoff_items=handoff_items,
        handoff_item_count=handoff_item_count,
        handoff_ready=handoff_ready,
        derived_bias_returned_to_runtime=handoff_ready,
        next_runtime_read_allowed=handoff_ready,
        next_decision_candidate_influenced_by_recall=False,
        runtime_decision_finalized=False,
        runtime_execution_started=False,
        memory_write_performed_again=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
    )


__all__ = [
    "DERIVED_BIAS_KIND_SAME_TRACE_RECALL",
    "DERIVED_BIAS_TARGET_NEXT_DECISION_CONTEXT",
    "MEMORY_RUNTIME_TRACE_DERIVED_BIAS_HANDOFF_9_2_SOURCE_VERSION",
    "MEMORY_RUNTIME_TRACE_DERIVED_BIAS_HANDOFF_9_2_VERSION",
    "MemoryRuntimeTraceDerivedBias",
    "MemoryRuntimeTraceDerivedBiasGuard",
    "MemoryRuntimeTraceDerivedBiasHandoffEnvelope",
    "MemoryRuntimeTraceDerivedBiasHandoffItem",
    "build_memory_runtime_trace_derived_bias",
    "build_memory_runtime_trace_derived_bias_guard",
    "build_memory_runtime_trace_derived_bias_handoff_envelope",
    "build_memory_runtime_trace_derived_bias_handoff_item",
]
