"""WeiLan runtime trace-to-memory write intent layer.

RUNTIME-MEMORY-TRACE-WRITE-9.0 turns the verified 8.0 next-decision influence
view into a guarded runtime trace write intent. Runtime owns the trace and the
intent; memory owns the append-only write object. 9.0 does not recall the trace,
return a derived bias to runtime, start runtime execution, or create output.
"""

from dataclasses import dataclass

from weilan.runtime.bias_next_decision_influence import RuntimeBiasNextDecisionInfluenceView

RUNTIME_MEMORY_TRACE_WRITE_9_0_VERSION = "RUNTIME-MEMORY-TRACE-WRITE-9.0"
RUNTIME_MEMORY_TRACE_WRITE_9_0_SOURCE_VERSION = "RUNTIME-BIAS-NEXT-DECISION-INFLUENCE-8.0"

RUNTIME_TRACE_KIND_NEXT_DECISION_INFLUENCE = "runtime_next_decision_candidate_influence_trace"
RUNTIME_MEMORY_WRITE_KIND_RUNTIME_TRACE = "runtime_trace"


@dataclass(frozen=True)
class RuntimeMemoryTraceForWrite:
    """Runtime-side trace that may be written to memory."""

    trace_id: str
    source_8_0_view_id: str
    source_guard_id: str
    source_baseline_candidate_id: str
    source_influenced_candidate_id: str
    trace_kind: str
    pressure_kind: str
    pressure_strength: float
    pressure_cap: float
    next_decision_candidate_changed: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    payload_ref_only: bool = True
    trace_ready: bool = True


@dataclass(frozen=True)
class RuntimeMemoryWriteIntent:
    """Runtime-side request to write a trace into controlled memory."""

    intent_id: str
    source_runtime_trace_id: str
    write_kind: str
    payload_ref_only: bool
    append_only_required: bool
    internal_memory_write_requested: bool
    persistent_external_store_write_requested: bool = False
    recall_requested: bool = False
    derived_bias_return_requested: bool = False
    runtime_execution_requested: bool = False
    output_create_requested: bool = False
    corpus_load_requested: bool = False
    vector_connect_requested: bool = False
    frontend_start_requested: bool = False
    intent_ready: bool = True


@dataclass(frozen=True)
class RuntimeMemoryTraceWriteGuard:
    """Guard runtime trace write intent before memory receives it."""

    guard_id: str
    source_runtime_trace_id: str
    source_intent_id: str
    runtime_trace_readable: bool
    write_intent_ready: bool
    payload_ref_only: bool
    append_only_required: bool
    internal_memory_write_allowed: bool
    persistent_external_store_write_allowed: bool = False
    recall_allowed: bool = False
    derived_bias_return_allowed: bool = False
    runtime_execution_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


def build_runtime_memory_trace_for_write(
    influence_view: RuntimeBiasNextDecisionInfluenceView,
    trace_id: str = "runtime_memory_trace_write_9_0:runtime_trace",
) -> RuntimeMemoryTraceForWrite:
    """Build a runtime trace from the guarded 8.0 influence view."""

    trace_ready = bool(
        influence_view.influence_view_ready
        and influence_view.next_decision_candidate_changed
        and influence_view.pressure_readable
        and influence_view.anti_monopoly_guard_checked
        and influence_view.influence_within_cap
        and not influence_view.runtime_decision_finalized
        and not influence_view.runtime_execution_started
        and not influence_view.memory_write_performed
        and not influence_view.output_created
        and not influence_view.corpus_loaded
        and not influence_view.vector_connected
        and not influence_view.frontend_started
    )
    return RuntimeMemoryTraceForWrite(
        trace_id=trace_id,
        source_8_0_view_id=influence_view.view_id,
        source_guard_id=influence_view.source_guard_id,
        source_baseline_candidate_id=influence_view.source_baseline_candidate_id,
        source_influenced_candidate_id=influence_view.source_influenced_candidate_id,
        trace_kind=RUNTIME_TRACE_KIND_NEXT_DECISION_INFLUENCE,
        pressure_kind=influence_view.pressure_kind,
        pressure_strength=influence_view.pressure_strength,
        pressure_cap=influence_view.pressure_cap,
        next_decision_candidate_changed=influence_view.next_decision_candidate_changed,
        runtime_decision_finalized=influence_view.runtime_decision_finalized,
        runtime_execution_started=influence_view.runtime_execution_started,
        memory_write_performed=False,
        output_created=influence_view.output_created,
        corpus_loaded=influence_view.corpus_loaded,
        vector_connected=influence_view.vector_connected,
        frontend_started=influence_view.frontend_started,
        payload_ref_only=True,
        trace_ready=trace_ready,
    )


def build_runtime_memory_write_intent(
    trace: RuntimeMemoryTraceForWrite,
    intent_id: str = "runtime_memory_trace_write_9_0:write_intent",
) -> RuntimeMemoryWriteIntent:
    """Build the runtime-owned intent to write a trace into controlled memory."""

    intent_ready = bool(
        trace.trace_ready
        and trace.payload_ref_only
        and not trace.runtime_decision_finalized
        and not trace.runtime_execution_started
        and not trace.memory_write_performed
        and not trace.output_created
    )
    return RuntimeMemoryWriteIntent(
        intent_id=intent_id,
        source_runtime_trace_id=trace.trace_id,
        write_kind=RUNTIME_MEMORY_WRITE_KIND_RUNTIME_TRACE,
        payload_ref_only=trace.payload_ref_only,
        append_only_required=True,
        internal_memory_write_requested=intent_ready,
        persistent_external_store_write_requested=False,
        recall_requested=False,
        derived_bias_return_requested=False,
        runtime_execution_requested=False,
        output_create_requested=False,
        corpus_load_requested=False,
        vector_connect_requested=False,
        frontend_start_requested=False,
        intent_ready=intent_ready,
    )


def build_runtime_memory_trace_write_guard(
    trace: RuntimeMemoryTraceForWrite,
    intent: RuntimeMemoryWriteIntent,
    guard_id: str = "runtime_memory_trace_write_9_0:runtime_guard",
) -> RuntimeMemoryTraceWriteGuard:
    """Guard runtime trace write intent before memory commit objects are built."""

    runtime_trace_readable = bool(trace.trace_ready and trace.trace_id == intent.source_runtime_trace_id)
    write_intent_ready = bool(intent.intent_ready and intent.write_kind == RUNTIME_MEMORY_WRITE_KIND_RUNTIME_TRACE)
    internal_memory_write_allowed = bool(
        runtime_trace_readable
        and write_intent_ready
        and intent.internal_memory_write_requested
    )
    guard_passed = bool(
        runtime_trace_readable
        and write_intent_ready
        and trace.payload_ref_only
        and intent.payload_ref_only
        and intent.append_only_required
        and internal_memory_write_allowed
        and not intent.persistent_external_store_write_requested
        and not intent.recall_requested
        and not intent.derived_bias_return_requested
        and not intent.runtime_execution_requested
        and not intent.output_create_requested
        and not intent.corpus_load_requested
        and not intent.vector_connect_requested
        and not intent.frontend_start_requested
    )
    return RuntimeMemoryTraceWriteGuard(
        guard_id=guard_id,
        source_runtime_trace_id=trace.trace_id,
        source_intent_id=intent.intent_id,
        runtime_trace_readable=runtime_trace_readable,
        write_intent_ready=write_intent_ready,
        payload_ref_only=bool(trace.payload_ref_only and intent.payload_ref_only),
        append_only_required=intent.append_only_required,
        internal_memory_write_allowed=internal_memory_write_allowed,
        persistent_external_store_write_allowed=False,
        recall_allowed=False,
        derived_bias_return_allowed=False,
        runtime_execution_allowed=False,
        output_create_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


__all__ = [
    "RUNTIME_MEMORY_TRACE_WRITE_9_0_SOURCE_VERSION",
    "RUNTIME_MEMORY_TRACE_WRITE_9_0_VERSION",
    "RUNTIME_MEMORY_WRITE_KIND_RUNTIME_TRACE",
    "RUNTIME_TRACE_KIND_NEXT_DECISION_INFLUENCE",
    "RuntimeMemoryTraceForWrite",
    "RuntimeMemoryTraceWriteGuard",
    "RuntimeMemoryWriteIntent",
    "build_runtime_memory_trace_for_write",
    "build_runtime_memory_trace_write_guard",
    "build_runtime_memory_write_intent",
]
