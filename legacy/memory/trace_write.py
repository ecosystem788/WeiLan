"""WeiLan memory runtime-trace write layer.

MEMORY-RUNTIME-TRACE-WRITE-9.0 receives a guarded runtime trace write intent
and appends one trace entry into an internal append-only memory store. It does
not start recall, return a derived bias to runtime, write an external persistent
store, consolidate memory, or create output.
"""

from dataclasses import dataclass, field
from typing import Tuple

from weilan.runtime.memory_trace_write import (
    RUNTIME_MEMORY_WRITE_KIND_RUNTIME_TRACE,
    RuntimeMemoryTraceForWrite,
    RuntimeMemoryTraceWriteGuard,
    RuntimeMemoryWriteIntent,
)

MEMORY_RUNTIME_TRACE_WRITE_9_0_VERSION = "MEMORY-RUNTIME-TRACE-WRITE-9.0"
MEMORY_RUNTIME_TRACE_WRITE_9_0_SOURCE_VERSION = "RUNTIME-MEMORY-TRACE-WRITE-9.0"


@dataclass(frozen=True)
class MemoryRuntimeTraceCommitGuard:
    """Memory-side guard for accepting a runtime trace write intent."""

    guard_id: str
    source_runtime_trace_id: str
    source_write_intent_id: str
    source_runtime_guard_id: str
    runtime_trace_readable: bool
    write_intent_ready: bool
    runtime_guard_passed: bool
    payload_ref_only: bool
    append_only_required: bool
    internal_store_write_allowed: bool
    persistent_external_store_write_allowed: bool = False
    recall_allowed: bool = False
    derived_bias_return_allowed: bool = False
    runtime_execution_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class MemoryRuntimeTraceWriteRecord:
    """Append-only memory record sourced from a runtime trace."""

    record_id: str
    source_runtime_trace_id: str
    source_write_intent_id: str
    source_memory_guard_id: str
    source_8_0_view_id: str
    source_influenced_candidate_id: str
    trace_kind: str
    commit_kind: str
    pressure_kind: str
    pressure_strength: float
    pressure_cap: float
    append_only: bool = True
    payload_ref_only: bool = True
    record_ready: bool = True
    persistent_external_store_written: bool = False
    recall_performed: bool = False
    derived_bias_returned_to_runtime: bool = False
    runtime_execution_started: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False


@dataclass(frozen=True)
class MemoryRuntimeTraceStoreEntry:
    """Internal store entry derived from a runtime trace write record."""

    entry_id: str
    source_record_id: str
    source_runtime_trace_id: str
    source_write_intent_id: str
    source_8_0_view_id: str
    source_influenced_candidate_id: str
    trace_kind: str
    commit_kind: str
    pressure_kind: str
    pressure_strength: float
    pressure_cap: float
    append_only: bool = True
    payload_ref_only: bool = True
    entry_ready: bool = True


@dataclass(frozen=True)
class MemoryRuntimeTraceStore:
    """Internal append-only store containing one runtime trace entry."""

    store_id: str
    entries: Tuple[MemoryRuntimeTraceStoreEntry, ...] = field(default_factory=tuple)
    store_entry_count: int = 0
    append_only: bool = True
    payload_ref_only: bool = True
    internal_store_written: bool = True
    memory_write_performed: bool = True
    persistent_external_store_written: bool = False
    memory_overwrite_blocked: bool = True
    recall_performed: bool = False
    derived_bias_returned_to_runtime: bool = False
    next_decision_candidate_influenced_by_recall: bool = False
    runtime_execution_started: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    store_ready: bool = True


def build_memory_runtime_trace_commit_guard(
    trace: RuntimeMemoryTraceForWrite,
    intent: RuntimeMemoryWriteIntent,
    runtime_guard: RuntimeMemoryTraceWriteGuard,
    guard_id: str = "runtime_memory_trace_write_9_0:memory_commit_guard",
) -> MemoryRuntimeTraceCommitGuard:
    """Guard memory-side acceptance of a runtime trace write intent."""

    runtime_trace_readable = bool(
        trace.trace_ready
        and runtime_guard.runtime_trace_readable
        and trace.trace_id == intent.source_runtime_trace_id
    )
    write_intent_ready = bool(
        intent.intent_ready
        and runtime_guard.write_intent_ready
        and intent.write_kind == RUNTIME_MEMORY_WRITE_KIND_RUNTIME_TRACE
    )
    internal_store_write_allowed = bool(
        runtime_guard.internal_memory_write_allowed
        and intent.internal_memory_write_requested
    )
    guard_passed = bool(
        runtime_trace_readable
        and write_intent_ready
        and runtime_guard.guard_passed
        and trace.payload_ref_only
        and intent.payload_ref_only
        and intent.append_only_required
        and internal_store_write_allowed
        and not runtime_guard.persistent_external_store_write_allowed
        and not runtime_guard.recall_allowed
        and not runtime_guard.derived_bias_return_allowed
        and not runtime_guard.runtime_execution_allowed
        and not runtime_guard.output_create_allowed
        and not runtime_guard.corpus_load_allowed
        and not runtime_guard.vector_connect_allowed
        and not runtime_guard.frontend_start_allowed
    )
    return MemoryRuntimeTraceCommitGuard(
        guard_id=guard_id,
        source_runtime_trace_id=trace.trace_id,
        source_write_intent_id=intent.intent_id,
        source_runtime_guard_id=runtime_guard.guard_id,
        runtime_trace_readable=runtime_trace_readable,
        write_intent_ready=write_intent_ready,
        runtime_guard_passed=runtime_guard.guard_passed,
        payload_ref_only=bool(trace.payload_ref_only and intent.payload_ref_only),
        append_only_required=intent.append_only_required,
        internal_store_write_allowed=internal_store_write_allowed,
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


def build_memory_runtime_trace_write_record(
    trace: RuntimeMemoryTraceForWrite,
    intent: RuntimeMemoryWriteIntent,
    memory_guard: MemoryRuntimeTraceCommitGuard,
    record_id: str = "runtime_memory_trace_write_9_0:memory_record",
) -> MemoryRuntimeTraceWriteRecord:
    """Build an append-only memory record sourced from a runtime trace."""

    record_ready = bool(memory_guard.guard_passed)
    return MemoryRuntimeTraceWriteRecord(
        record_id=record_id,
        source_runtime_trace_id=trace.trace_id,
        source_write_intent_id=intent.intent_id,
        source_memory_guard_id=memory_guard.guard_id,
        source_8_0_view_id=trace.source_8_0_view_id,
        source_influenced_candidate_id=trace.source_influenced_candidate_id,
        trace_kind=trace.trace_kind,
        commit_kind=intent.write_kind,
        pressure_kind=trace.pressure_kind,
        pressure_strength=trace.pressure_strength,
        pressure_cap=trace.pressure_cap,
        append_only=memory_guard.append_only_required,
        payload_ref_only=memory_guard.payload_ref_only,
        record_ready=record_ready,
        persistent_external_store_written=False,
        recall_performed=False,
        derived_bias_returned_to_runtime=False,
        runtime_execution_started=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
    )


def build_memory_runtime_trace_store_entry(
    record: MemoryRuntimeTraceWriteRecord,
    entry_id: str = "runtime_memory_trace_write_9_0:memory_store_entry",
) -> MemoryRuntimeTraceStoreEntry:
    """Build the internal store entry from a runtime trace write record."""

    entry_ready = bool(record.record_ready and record.append_only and record.payload_ref_only)
    return MemoryRuntimeTraceStoreEntry(
        entry_id=entry_id,
        source_record_id=record.record_id,
        source_runtime_trace_id=record.source_runtime_trace_id,
        source_write_intent_id=record.source_write_intent_id,
        source_8_0_view_id=record.source_8_0_view_id,
        source_influenced_candidate_id=record.source_influenced_candidate_id,
        trace_kind=record.trace_kind,
        commit_kind=record.commit_kind,
        pressure_kind=record.pressure_kind,
        pressure_strength=record.pressure_strength,
        pressure_cap=record.pressure_cap,
        append_only=record.append_only,
        payload_ref_only=record.payload_ref_only,
        entry_ready=entry_ready,
    )


def build_memory_runtime_trace_store(
    entry: MemoryRuntimeTraceStoreEntry,
    store_id: str = "runtime_memory_trace_write_9_0:memory_store",
) -> MemoryRuntimeTraceStore:
    """Append one runtime trace entry into the internal memory store."""

    entries = (entry,) if entry.entry_ready else tuple()
    store_entry_count = len(entries)
    append_only = bool(store_entry_count == 1 and entry.append_only)
    payload_ref_only = bool(store_entry_count == 1 and entry.payload_ref_only)
    store_ready = bool(store_entry_count == 1 and append_only and payload_ref_only)
    return MemoryRuntimeTraceStore(
        store_id=store_id,
        entries=entries,
        store_entry_count=store_entry_count,
        append_only=append_only,
        payload_ref_only=payload_ref_only,
        internal_store_written=store_ready,
        memory_write_performed=store_ready,
        persistent_external_store_written=False,
        memory_overwrite_blocked=True,
        recall_performed=False,
        derived_bias_returned_to_runtime=False,
        next_decision_candidate_influenced_by_recall=False,
        runtime_execution_started=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
        store_ready=store_ready,
    )


__all__ = [
    "MEMORY_RUNTIME_TRACE_WRITE_9_0_SOURCE_VERSION",
    "MEMORY_RUNTIME_TRACE_WRITE_9_0_VERSION",
    "MemoryRuntimeTraceCommitGuard",
    "MemoryRuntimeTraceStore",
    "MemoryRuntimeTraceStoreEntry",
    "MemoryRuntimeTraceWriteRecord",
    "build_memory_runtime_trace_commit_guard",
    "build_memory_runtime_trace_store",
    "build_memory_runtime_trace_store_entry",
    "build_memory_runtime_trace_write_record",
]
