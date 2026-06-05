"""WeiLan runtime memory-loop candidate influence layer.

RUNTIME-MEMORY-LOOP-INFLUENCE-9.3 consumes the 9.2 derived bias handoff only as
a runtime-readable bias source and lets it influence a next-decision candidate.
It does not finalize RuntimeDecision, start runtime execution, write memory
again, or create output.
"""

from dataclasses import dataclass

from weilan.memory.trace_bias_handoff import (
    DERIVED_BIAS_KIND_SAME_TRACE_RECALL,
    DERIVED_BIAS_TARGET_NEXT_DECISION_CONTEXT,
    MemoryRuntimeTraceDerivedBias,
    MemoryRuntimeTraceDerivedBiasHandoffEnvelope,
    MemoryRuntimeTraceDerivedBiasHandoffItem,
)

RUNTIME_MEMORY_LOOP_INFLUENCE_9_3_VERSION = "RUNTIME-MEMORY-LOOP-INFLUENCE-9.3"
RUNTIME_MEMORY_LOOP_INFLUENCE_9_3_SOURCE_VERSION = "RUNTIME-MEMORY-DERIVED-BIAS-HANDOFF-9.2"

LOOP_NEXT_DECISION_CANDIDATE_KIND_BASELINE = "baseline_loop_next_decision_candidate"
LOOP_NEXT_DECISION_CANDIDATE_KIND_DERIVED_BIAS_INFLUENCED = "derived_bias_influenced_next_decision_candidate"


@dataclass(frozen=True)
class RuntimeMemoryDerivedBiasRead:
    """Runtime read over a 9.2 derived bias handoff envelope."""

    read_id: str
    source_envelope_id: str
    source_handoff_item_id: str
    source_bias_id: str
    source_runtime_trace_id: str
    bias_kind: str
    bias_target: str
    bias_strength: float
    bias_cap: float
    derived_bias_handoff_readable: bool
    derived_bias_read_by_runtime: bool
    derived_bias_source_is_recalled_trace: bool
    derived_bias_strength_within_cap: bool
    next_decision_candidate_influenced_by_recall_before_9_3: bool
    runtime_decision_finalized_before_9_3: bool
    runtime_execution_started_before_9_3: bool
    memory_write_performed_again_before_9_3: bool
    output_created_before_9_3: bool
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    read_ready: bool = True


@dataclass(frozen=True)
class RuntimeMemoryLoopInfluenceGuard:
    """Guard derived-bias loop influence before changing a candidate."""

    guard_id: str
    source_read_id: str
    source_envelope_id: str
    derived_bias_handoff_readable: bool
    derived_bias_read_by_runtime: bool
    derived_bias_source_is_recalled_trace: bool
    derived_bias_strength_within_cap: bool
    anti_monopoly_guard_checked: bool
    influence_within_cap: bool
    loop_influence_allowed: bool
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeMemoryLoopNextDecisionCandidate:
    """Next-decision candidate in the runtime-memory loop."""

    candidate_id: str
    candidate_kind: str
    candidate_type: str
    source_ref: str
    base_score: float
    bias_adjustment: float
    final_score: float
    source_runtime_trace_id: str
    payload_ref_only: bool = True
    candidate_ready: bool = True


@dataclass(frozen=True)
class RuntimeMemoryLoopInfluenceView:
    """View proving recalled derived bias influenced only a candidate."""

    view_id: str
    source_guard_id: str
    source_baseline_candidate_id: str
    source_loop_influenced_candidate_id: str
    source_runtime_trace_id: str
    derived_bias_handoff_readable: bool
    derived_bias_read_by_runtime: bool
    derived_bias_source_is_recalled_trace: bool
    derived_bias_strength_within_cap: bool
    anti_monopoly_guard_checked: bool
    influence_within_cap: bool
    baseline_candidate: RuntimeMemoryLoopNextDecisionCandidate
    loop_influenced_candidate: RuntimeMemoryLoopNextDecisionCandidate
    next_decision_candidate_influenced_by_recall: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed_again: bool
    output_created: bool
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    loop_influence_view_ready: bool = True


def build_runtime_memory_derived_bias_read(
    derived_bias: MemoryRuntimeTraceDerivedBias,
    handoff_item: MemoryRuntimeTraceDerivedBiasHandoffItem,
    handoff_envelope: MemoryRuntimeTraceDerivedBiasHandoffEnvelope,
    read_id: str = "runtime_memory_loop_influence_9_3:derived_bias_read",
) -> RuntimeMemoryDerivedBiasRead:
    """Read the 9.2 derived bias handoff without consuming it as a decision."""

    derived_bias_source_is_recalled_trace = bool(
        derived_bias.bias_ready
        and handoff_item.item_ready
        and derived_bias.bias_id == handoff_item.source_bias_id
        and derived_bias.source_runtime_trace_id == handoff_item.source_runtime_trace_id
        and derived_bias.source_record_id == handoff_item.source_record_id
        and handoff_envelope.source_runtime_trace_id == handoff_item.source_runtime_trace_id
    )
    derived_bias_strength_within_cap = bool(0.0 < handoff_item.bias_strength <= handoff_item.bias_cap)
    derived_bias_handoff_readable = bool(
        handoff_envelope.handoff_ready
        and handoff_envelope.derived_bias_returned_to_runtime
        and handoff_envelope.next_runtime_read_allowed
        and handoff_envelope.handoff_item_count == 1
        and handoff_item.payload_ref_only
        and handoff_item.bias_kind == DERIVED_BIAS_KIND_SAME_TRACE_RECALL
        and handoff_item.bias_target == DERIVED_BIAS_TARGET_NEXT_DECISION_CONTEXT
        and derived_bias_source_is_recalled_trace
        and derived_bias_strength_within_cap
        and not handoff_envelope.next_decision_candidate_influenced_by_recall
        and not handoff_envelope.runtime_decision_finalized
        and not handoff_envelope.runtime_execution_started
        and not handoff_envelope.memory_write_performed_again
        and not handoff_envelope.output_created
    )
    return RuntimeMemoryDerivedBiasRead(
        read_id=read_id,
        source_envelope_id=handoff_envelope.envelope_id,
        source_handoff_item_id=handoff_item.item_id,
        source_bias_id=derived_bias.bias_id,
        source_runtime_trace_id=handoff_item.source_runtime_trace_id,
        bias_kind=handoff_item.bias_kind,
        bias_target=handoff_item.bias_target,
        bias_strength=handoff_item.bias_strength,
        bias_cap=handoff_item.bias_cap,
        derived_bias_handoff_readable=derived_bias_handoff_readable,
        derived_bias_read_by_runtime=derived_bias_handoff_readable,
        derived_bias_source_is_recalled_trace=derived_bias_source_is_recalled_trace,
        derived_bias_strength_within_cap=derived_bias_strength_within_cap,
        next_decision_candidate_influenced_by_recall_before_9_3=handoff_envelope.next_decision_candidate_influenced_by_recall,
        runtime_decision_finalized_before_9_3=handoff_envelope.runtime_decision_finalized,
        runtime_execution_started_before_9_3=handoff_envelope.runtime_execution_started,
        memory_write_performed_again_before_9_3=handoff_envelope.memory_write_performed_again,
        output_created_before_9_3=handoff_envelope.output_created,
        corpus_loaded=handoff_envelope.corpus_loaded,
        vector_connected=handoff_envelope.vector_connected,
        frontend_started=handoff_envelope.frontend_started,
        read_ready=derived_bias_handoff_readable,
    )


def build_runtime_memory_loop_influence_guard(
    read: RuntimeMemoryDerivedBiasRead,
    guard_id: str = "runtime_memory_loop_influence_9_3:guard",
) -> RuntimeMemoryLoopInfluenceGuard:
    """Guard recalled derived bias before candidate-only influence."""

    influence_within_cap = bool(0.0 < read.bias_strength <= read.bias_cap)
    anti_monopoly_guard_checked = bool(
        read.read_ready
        and read.derived_bias_handoff_readable
        and read.derived_bias_read_by_runtime
        and read.derived_bias_source_is_recalled_trace
        and read.derived_bias_strength_within_cap
        and not read.next_decision_candidate_influenced_by_recall_before_9_3
        and not read.runtime_decision_finalized_before_9_3
        and not read.runtime_execution_started_before_9_3
        and not read.memory_write_performed_again_before_9_3
        and not read.output_created_before_9_3
    )
    loop_influence_allowed = bool(
        anti_monopoly_guard_checked
        and influence_within_cap
        and not read.corpus_loaded
        and not read.vector_connected
        and not read.frontend_started
    )
    guard_passed = bool(
        loop_influence_allowed
        and not read.runtime_decision_finalized_before_9_3
        and not read.runtime_execution_started_before_9_3
        and not read.memory_write_performed_again_before_9_3
        and not read.output_created_before_9_3
    )
    return RuntimeMemoryLoopInfluenceGuard(
        guard_id=guard_id,
        source_read_id=read.read_id,
        source_envelope_id=read.source_envelope_id,
        derived_bias_handoff_readable=read.derived_bias_handoff_readable,
        derived_bias_read_by_runtime=read.derived_bias_read_by_runtime,
        derived_bias_source_is_recalled_trace=read.derived_bias_source_is_recalled_trace,
        derived_bias_strength_within_cap=read.derived_bias_strength_within_cap,
        anti_monopoly_guard_checked=anti_monopoly_guard_checked,
        influence_within_cap=influence_within_cap,
        loop_influence_allowed=loop_influence_allowed,
        runtime_decision_finalize_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        output_create_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


def build_runtime_memory_loop_baseline_candidate(
    read: RuntimeMemoryDerivedBiasRead,
    candidate_id: str = "runtime_memory_loop_influence_9_3:candidate:baseline",
) -> RuntimeMemoryLoopNextDecisionCandidate:
    """Build the pre-loop-influence next-decision candidate."""

    candidate_ready = bool(read.read_ready and read.derived_bias_handoff_readable)
    return RuntimeMemoryLoopNextDecisionCandidate(
        candidate_id=candidate_id,
        candidate_kind=LOOP_NEXT_DECISION_CANDIDATE_KIND_BASELINE,
        candidate_type="continue_competition_candidate",
        source_ref=read.read_id,
        base_score=1.0,
        bias_adjustment=0.0,
        final_score=1.0,
        source_runtime_trace_id=read.source_runtime_trace_id,
        payload_ref_only=True,
        candidate_ready=candidate_ready,
    )


def build_runtime_memory_loop_influenced_candidate(
    baseline_candidate: RuntimeMemoryLoopNextDecisionCandidate,
    read: RuntimeMemoryDerivedBiasRead,
    guard: RuntimeMemoryLoopInfluenceGuard,
    candidate_id: str = "runtime_memory_loop_influence_9_3:candidate:derived_bias",
) -> RuntimeMemoryLoopNextDecisionCandidate:
    """Apply recalled derived bias to a candidate without finalizing a decision."""

    candidate_ready = bool(
        baseline_candidate.candidate_ready
        and guard.guard_passed
        and guard.loop_influence_allowed
        and guard.influence_within_cap
        and baseline_candidate.source_runtime_trace_id == read.source_runtime_trace_id
        and not guard.runtime_decision_finalize_allowed
        and not guard.runtime_execution_allowed
        and not guard.memory_write_allowed
        and not guard.output_create_allowed
    )
    bias_adjustment = read.bias_strength if candidate_ready else 0.0
    return RuntimeMemoryLoopNextDecisionCandidate(
        candidate_id=candidate_id,
        candidate_kind=LOOP_NEXT_DECISION_CANDIDATE_KIND_DERIVED_BIAS_INFLUENCED,
        candidate_type=baseline_candidate.candidate_type,
        source_ref=guard.guard_id,
        base_score=baseline_candidate.base_score,
        bias_adjustment=bias_adjustment,
        final_score=baseline_candidate.base_score + bias_adjustment,
        source_runtime_trace_id=read.source_runtime_trace_id,
        payload_ref_only=baseline_candidate.payload_ref_only,
        candidate_ready=candidate_ready,
    )


def build_runtime_memory_loop_influence_view(
    read: RuntimeMemoryDerivedBiasRead,
    guard: RuntimeMemoryLoopInfluenceGuard,
    baseline_candidate: RuntimeMemoryLoopNextDecisionCandidate,
    loop_influenced_candidate: RuntimeMemoryLoopNextDecisionCandidate,
    view_id: str = "runtime_memory_loop_influence_9_3:view",
) -> RuntimeMemoryLoopInfluenceView:
    """Build 9.3 loop influence evidence."""

    next_decision_candidate_influenced_by_recall = bool(
        baseline_candidate.candidate_ready
        and loop_influenced_candidate.candidate_ready
        and baseline_candidate.candidate_id != loop_influenced_candidate.candidate_id
        and baseline_candidate.final_score != loop_influenced_candidate.final_score
        and loop_influenced_candidate.bias_adjustment > 0.0
    )
    loop_influence_view_ready = bool(
        guard.guard_passed
        and read.read_ready
        and guard.derived_bias_handoff_readable
        and guard.derived_bias_read_by_runtime
        and guard.derived_bias_source_is_recalled_trace
        and guard.derived_bias_strength_within_cap
        and guard.anti_monopoly_guard_checked
        and guard.influence_within_cap
        and next_decision_candidate_influenced_by_recall
        and not guard.runtime_decision_finalize_allowed
        and not guard.runtime_execution_allowed
        and not guard.memory_write_allowed
        and not guard.output_create_allowed
        and not read.corpus_loaded
        and not read.vector_connected
        and not read.frontend_started
    )
    return RuntimeMemoryLoopInfluenceView(
        view_id=view_id,
        source_guard_id=guard.guard_id,
        source_baseline_candidate_id=baseline_candidate.candidate_id,
        source_loop_influenced_candidate_id=loop_influenced_candidate.candidate_id,
        source_runtime_trace_id=read.source_runtime_trace_id,
        derived_bias_handoff_readable=guard.derived_bias_handoff_readable,
        derived_bias_read_by_runtime=guard.derived_bias_read_by_runtime,
        derived_bias_source_is_recalled_trace=guard.derived_bias_source_is_recalled_trace,
        derived_bias_strength_within_cap=guard.derived_bias_strength_within_cap,
        anti_monopoly_guard_checked=guard.anti_monopoly_guard_checked,
        influence_within_cap=guard.influence_within_cap,
        baseline_candidate=baseline_candidate,
        loop_influenced_candidate=loop_influenced_candidate,
        next_decision_candidate_influenced_by_recall=next_decision_candidate_influenced_by_recall,
        runtime_decision_finalized=False,
        runtime_execution_started=False,
        memory_write_performed_again=False,
        output_created=False,
        corpus_loaded=read.corpus_loaded,
        vector_connected=read.vector_connected,
        frontend_started=read.frontend_started,
        loop_influence_view_ready=loop_influence_view_ready,
    )


__all__ = [
    "LOOP_NEXT_DECISION_CANDIDATE_KIND_BASELINE",
    "LOOP_NEXT_DECISION_CANDIDATE_KIND_DERIVED_BIAS_INFLUENCED",
    "RUNTIME_MEMORY_LOOP_INFLUENCE_9_3_SOURCE_VERSION",
    "RUNTIME_MEMORY_LOOP_INFLUENCE_9_3_VERSION",
    "RuntimeMemoryDerivedBiasRead",
    "RuntimeMemoryLoopInfluenceGuard",
    "RuntimeMemoryLoopInfluenceView",
    "RuntimeMemoryLoopNextDecisionCandidate",
    "build_runtime_memory_derived_bias_read",
    "build_runtime_memory_loop_baseline_candidate",
    "build_runtime_memory_loop_influence_guard",
    "build_runtime_memory_loop_influence_view",
    "build_runtime_memory_loop_influenced_candidate",
]
