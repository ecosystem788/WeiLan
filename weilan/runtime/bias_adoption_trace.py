"""WeiLan runtime bias adoption trace layer.

RUNTIME-BIAS-ADOPTION-TRACE-7.2 records the influence of selector weak
adoption. It creates audit-ready trace objects only; it does not add selector
authority, judge monopoly, start runtime execution, or write memory.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.runtime.bias_selector_adoption import RuntimeBiasSelectorAdoptionView

RUNTIME_BIAS_ADOPTION_TRACE_7_2_VERSION = "RUNTIME-BIAS-ADOPTION-TRACE-7.2"
RUNTIME_BIAS_ADOPTION_TRACE_7_2_SOURCE_VERSION = "RUNTIME-BIAS-SELECTOR-WEAK-ADOPTION-7.1"


@dataclass(frozen=True)
class RuntimeBiasAdoptionTraceGuard:
    """Guard trace creation without expanding runtime authority."""

    guard_id: str
    source_adoption_view_id: str
    source_adoption_ready: bool
    source_scope_valid: bool
    source_decision_preserved: bool
    source_boundaries_preserved: bool
    trace_write_allowed: bool = True
    anti_monopoly_judgment_allowed: bool = False
    runtime_execution_started: bool = False
    memory_write_allowed: bool = False
    output_create_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasInfluenceDelta:
    """Measured candidate-ordering influence from weak adoption."""

    delta_id: str
    baseline_candidate_id: str
    memory_bias_candidate_id: str
    baseline_base_rank: float
    baseline_final_rank: float
    memory_bias_base_rank: float
    memory_bias_shift: float
    memory_bias_final_rank: float
    influence_delta: float
    memory_bias_promoted: bool
    delta_ready: bool


@dataclass(frozen=True)
class RuntimeBiasAdoptionTrace:
    """Trace of a weak selector adoption event."""

    trace_id: str
    source_adoption_id: str
    source_decision_id: str
    source_handoff_item_id: str
    source_context_id: str
    source_bias_id: str
    source_consumption_id: str
    source_runtime_decision_id: str
    source_guard_id: str
    baseline_candidate_id: str
    memory_bias_candidate_id: str
    adopted_candidate_id: str
    adopted_ordering: Tuple[str, ...]
    adoption_strength: float
    adoption_cap: float
    adoption_strength_within_cap: bool
    influence_delta: float
    memory_bias_promoted: bool
    decision_type_preserved: bool
    reason_code_preserved: bool
    runtime_decision_changed: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    trace_ready: bool


@dataclass(frozen=True)
class RuntimeBiasAdoptionTraceView:
    """Audit view for later anti-monopoly input."""

    view_id: str
    source_trace_id: str
    source_lineage_preserved: bool
    baseline_candidate_traced: bool
    memory_bias_candidate_traced: bool
    adopted_ordering_traced: bool
    influence_delta_ready: bool
    adoption_trace_ready: bool
    anti_monopoly_trace_input_ready: bool
    decision_type_preserved: bool
    reason_code_preserved: bool
    runtime_decision_changed: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    trace_view_ready: bool = True


def build_runtime_bias_adoption_trace_guard(
    adoption_view: RuntimeBiasSelectorAdoptionView,
    guard_id: str = "runtime_bias_adoption_trace_7_2:guard",
) -> RuntimeBiasAdoptionTraceGuard:
    """Build a guard for trace-only adoption influence recording."""

    source_adoption_ready = bool(adoption_view.adoption_view_ready)
    source_scope_valid = bool(adoption_view.adoption_scope == "selector_candidate_order_only")
    source_decision_preserved = bool(
        adoption_view.decision_type_preserved
        and adoption_view.reason_code_preserved
        and not adoption_view.runtime_decision_changed
    )
    source_boundaries_preserved = bool(
        not adoption_view.decision_override_allowed
        and not adoption_view.guard_override_allowed
        and not adoption_view.runtime_execution_started
        and not adoption_view.memory_write_performed
        and not adoption_view.output_created
        and not adoption_view.corpus_loaded
        and not adoption_view.vector_connected
        and not adoption_view.frontend_started
    )
    guard_passed = bool(
        source_adoption_ready
        and source_scope_valid
        and source_decision_preserved
        and source_boundaries_preserved
    )
    return RuntimeBiasAdoptionTraceGuard(
        guard_id=guard_id,
        source_adoption_view_id=adoption_view.view_id,
        source_adoption_ready=source_adoption_ready,
        source_scope_valid=source_scope_valid,
        source_decision_preserved=source_decision_preserved,
        source_boundaries_preserved=source_boundaries_preserved,
        trace_write_allowed=True,
        anti_monopoly_judgment_allowed=False,
        runtime_execution_started=False,
        memory_write_allowed=False,
        output_create_allowed=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_influence_delta(
    adoption_view: RuntimeBiasSelectorAdoptionView,
    delta_id: str = "runtime_bias_adoption_trace_7_2:delta",
) -> RuntimeBiasInfluenceDelta:
    """Measure ordering influence from baseline and memory-bias candidates."""

    baseline = adoption_view.candidate_set.baseline_candidate
    memory_bias = adoption_view.candidate_set.memory_bias_candidate
    influence_delta = memory_bias.final_rank - baseline.final_rank
    memory_bias_promoted = bool(
        influence_delta > 0.0
        and adoption_view.adopted_ordering
        and adoption_view.adopted_ordering[0] == memory_bias.candidate_id
    )
    delta_ready = bool(
        baseline.candidate_ready
        and memory_bias.candidate_ready
        and influence_delta > 0.0
        and memory_bias_promoted
    )
    return RuntimeBiasInfluenceDelta(
        delta_id=delta_id,
        baseline_candidate_id=baseline.candidate_id,
        memory_bias_candidate_id=memory_bias.candidate_id,
        baseline_base_rank=baseline.base_rank,
        baseline_final_rank=baseline.final_rank,
        memory_bias_base_rank=memory_bias.base_rank,
        memory_bias_shift=memory_bias.bias_shift,
        memory_bias_final_rank=memory_bias.final_rank,
        influence_delta=influence_delta,
        memory_bias_promoted=memory_bias_promoted,
        delta_ready=delta_ready,
    )


def build_runtime_bias_adoption_trace(
    adoption_view: RuntimeBiasSelectorAdoptionView,
    influence_delta: RuntimeBiasInfluenceDelta,
    guard: RuntimeBiasAdoptionTraceGuard,
    source_handoff_item_id: str,
    source_context_id: str,
    source_bias_id: str,
    source_consumption_id: str,
    source_runtime_decision_id: str,
    trace_id: str = "runtime_bias_adoption_trace_7_2:trace",
) -> RuntimeBiasAdoptionTrace:
    """Build a trace for the 7.1 weak adoption event."""

    weak_adoption = adoption_view.weak_adoption
    adoption_strength_within_cap = bool(
        0.0 < weak_adoption.adoption_strength <= weak_adoption.adoption_cap
    )
    trace_ready = bool(
        guard.guard_passed
        and influence_delta.delta_ready
        and weak_adoption.selector_adopted_ranking
        and adoption_strength_within_cap
        and adoption_view.decision_type_preserved
        and adoption_view.reason_code_preserved
        and not adoption_view.runtime_decision_changed
        and not adoption_view.decision_override_allowed
        and not adoption_view.guard_override_allowed
        and not adoption_view.runtime_execution_started
        and not adoption_view.memory_write_performed
        and not adoption_view.output_created
    )
    return RuntimeBiasAdoptionTrace(
        trace_id=trace_id,
        source_adoption_id=weak_adoption.adoption_id,
        source_decision_id=adoption_view.source_decision_id,
        source_handoff_item_id=source_handoff_item_id,
        source_context_id=source_context_id,
        source_bias_id=source_bias_id,
        source_consumption_id=source_consumption_id,
        source_runtime_decision_id=source_runtime_decision_id,
        source_guard_id=guard.guard_id,
        baseline_candidate_id=influence_delta.baseline_candidate_id,
        memory_bias_candidate_id=influence_delta.memory_bias_candidate_id,
        adopted_candidate_id=weak_adoption.adopted_candidate_id,
        adopted_ordering=tuple(adoption_view.adopted_ordering),
        adoption_strength=weak_adoption.adoption_strength,
        adoption_cap=weak_adoption.adoption_cap,
        adoption_strength_within_cap=adoption_strength_within_cap,
        influence_delta=influence_delta.influence_delta,
        memory_bias_promoted=influence_delta.memory_bias_promoted,
        decision_type_preserved=adoption_view.decision_type_preserved,
        reason_code_preserved=adoption_view.reason_code_preserved,
        runtime_decision_changed=adoption_view.runtime_decision_changed,
        decision_override_allowed=adoption_view.decision_override_allowed,
        guard_override_allowed=adoption_view.guard_override_allowed,
        runtime_execution_started=adoption_view.runtime_execution_started,
        memory_write_performed=adoption_view.memory_write_performed,
        output_created=adoption_view.output_created,
        trace_ready=trace_ready,
    )


def build_runtime_bias_adoption_trace_view(
    adoption_trace: RuntimeBiasAdoptionTrace,
    influence_delta: RuntimeBiasInfluenceDelta,
    guard: RuntimeBiasAdoptionTraceGuard,
    view_id: str = "runtime_bias_adoption_trace_7_2:view",
) -> RuntimeBiasAdoptionTraceView:
    """Build the trace view consumed by later anti-monopoly stages."""

    source_lineage_preserved = bool(
        adoption_trace.source_handoff_item_id
        and adoption_trace.source_context_id
        and adoption_trace.source_bias_id
        and adoption_trace.source_consumption_id
        and adoption_trace.source_runtime_decision_id
    )
    baseline_candidate_traced = bool(adoption_trace.baseline_candidate_id == influence_delta.baseline_candidate_id)
    memory_bias_candidate_traced = bool(adoption_trace.memory_bias_candidate_id == influence_delta.memory_bias_candidate_id)
    adopted_ordering_traced = bool(
        adoption_trace.adopted_ordering
        and adoption_trace.adopted_candidate_id in adoption_trace.adopted_ordering
    )
    influence_delta_ready = bool(influence_delta.delta_ready and adoption_trace.influence_delta > 0.0)
    adoption_trace_ready = bool(adoption_trace.trace_ready)
    anti_monopoly_trace_input_ready = bool(
        source_lineage_preserved
        and baseline_candidate_traced
        and memory_bias_candidate_traced
        and adopted_ordering_traced
        and influence_delta_ready
        and adoption_trace_ready
    )
    trace_view_ready = bool(
        guard.guard_passed
        and anti_monopoly_trace_input_ready
        and adoption_trace.decision_type_preserved
        and adoption_trace.reason_code_preserved
        and not adoption_trace.runtime_decision_changed
        and not adoption_trace.decision_override_allowed
        and not adoption_trace.guard_override_allowed
        and not adoption_trace.runtime_execution_started
        and not adoption_trace.memory_write_performed
        and not adoption_trace.output_created
    )
    return RuntimeBiasAdoptionTraceView(
        view_id=view_id,
        source_trace_id=adoption_trace.trace_id,
        source_lineage_preserved=source_lineage_preserved,
        baseline_candidate_traced=baseline_candidate_traced,
        memory_bias_candidate_traced=memory_bias_candidate_traced,
        adopted_ordering_traced=adopted_ordering_traced,
        influence_delta_ready=influence_delta_ready,
        adoption_trace_ready=adoption_trace_ready,
        anti_monopoly_trace_input_ready=anti_monopoly_trace_input_ready,
        decision_type_preserved=adoption_trace.decision_type_preserved,
        reason_code_preserved=adoption_trace.reason_code_preserved,
        runtime_decision_changed=adoption_trace.runtime_decision_changed,
        decision_override_allowed=adoption_trace.decision_override_allowed,
        guard_override_allowed=adoption_trace.guard_override_allowed,
        runtime_execution_started=adoption_trace.runtime_execution_started,
        memory_write_performed=adoption_trace.memory_write_performed,
        output_created=adoption_trace.output_created,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
        trace_view_ready=trace_view_ready,
    )


__all__ = [
    "RUNTIME_BIAS_ADOPTION_TRACE_7_2_SOURCE_VERSION",
    "RUNTIME_BIAS_ADOPTION_TRACE_7_2_VERSION",
    "RuntimeBiasAdoptionTrace",
    "RuntimeBiasAdoptionTraceGuard",
    "RuntimeBiasAdoptionTraceView",
    "RuntimeBiasInfluenceDelta",
    "build_runtime_bias_adoption_trace",
    "build_runtime_bias_adoption_trace_guard",
    "build_runtime_bias_adoption_trace_view",
    "build_runtime_bias_influence_delta",
]
