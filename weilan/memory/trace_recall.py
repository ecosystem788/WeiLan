"""WeiLan memory same-trace recall layer.

MEMORY-RUNTIME-TRACE-RECALL-9.1 reads back the same runtime trace written by
9.0 using exact source_runtime_trace_id lookup. It does not return a derived
bias to runtime, create a runtime handoff, influence a next-decision candidate,
start runtime execution, or create output.
"""

from dataclasses import dataclass

from weilan.memory.trace_write import MemoryRuntimeTraceStore

MEMORY_RUNTIME_TRACE_RECALL_9_1_VERSION = "MEMORY-RUNTIME-TRACE-RECALL-9.1"
MEMORY_RUNTIME_TRACE_RECALL_9_1_SOURCE_VERSION = "MEMORY-RUNTIME-TRACE-WRITE-9.0"

TRACE_RECALL_QUERY_KIND_EXACT_RUNTIME_TRACE_ID = "exact_runtime_trace_id"


@dataclass(frozen=True)
class MemoryRuntimeTraceRecallQuery:
    """Exact trace-id recall query over the 9.0 internal store."""

    query_id: str
    source_store_id: str
    source_runtime_trace_id: str
    query_kind: str
    exact_trace_lookup_required: bool
    query_keys_present: bool
    persistent_external_store_read: bool = False
    semantic_search_started: bool = False
    vector_connected: bool = False
    query_ready: bool = True


@dataclass(frozen=True)
class MemoryRuntimeTraceRecallGuard:
    """Guard exact same-trace recall before creating a recall candidate."""

    guard_id: str
    source_query_id: str
    source_store_id: str
    written_memory_store_readable: bool
    recall_query_ready: bool
    same_trace_lookup_used: bool
    source_trace_present_in_store: bool
    store_append_only: bool
    store_payload_ref_only: bool
    persistent_external_store_read: bool = False
    semantic_search_started: bool = False
    vector_connected: bool = False
    derived_bias_return_allowed: bool = False
    runtime_handoff_allowed: bool = False
    next_decision_candidate_influence_allowed: bool = False
    runtime_execution_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class MemoryRuntimeTraceRecallCandidate:
    """Payload-ref-only candidate recalled by exact runtime trace id."""

    candidate_id: str
    source_query_id: str
    source_store_id: str
    source_store_entry_id: str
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
    payload_ref_only: bool = True
    recalled_from_internal_store: bool = True
    candidate_ready: bool = True


@dataclass(frozen=True)
class MemoryRuntimeTraceRecallView:
    """View proving same-trace recall without runtime return or bias creation."""

    view_id: str
    source_guard_id: str
    source_candidate_id: str
    source_store_id: str
    written_runtime_trace_id: str
    recalled_runtime_trace_id: str
    recalled_trace_source_matches_written_trace: bool
    recall_performed: bool
    candidate_returned_to_runtime: bool
    derived_bias_created: bool
    derived_bias_returned_to_runtime: bool
    runtime_bias_handoff_created: bool
    next_decision_candidate_influenced_by_recall: bool
    runtime_execution_started: bool
    output_created: bool
    persistent_external_store_read: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    recall_view_ready: bool = True


def build_memory_runtime_trace_recall_query(
    store: MemoryRuntimeTraceStore,
    source_runtime_trace_id: str,
    query_id: str = "runtime_memory_same_trace_recall_9_1:query",
) -> MemoryRuntimeTraceRecallQuery:
    """Build an exact trace-id recall query for the 9.0 store."""

    query_keys_present = bool(source_runtime_trace_id and store.store_id)
    query_ready = bool(
        store.store_ready
        and store.store_entry_count == 1
        and store.internal_store_written
        and store.memory_write_performed
        and query_keys_present
        and not store.persistent_external_store_written
        and not store.derived_bias_returned_to_runtime
        and not store.next_decision_candidate_influenced_by_recall
        and not store.runtime_execution_started
        and not store.output_created
    )
    return MemoryRuntimeTraceRecallQuery(
        query_id=query_id,
        source_store_id=store.store_id,
        source_runtime_trace_id=source_runtime_trace_id,
        query_kind=TRACE_RECALL_QUERY_KIND_EXACT_RUNTIME_TRACE_ID,
        exact_trace_lookup_required=True,
        query_keys_present=query_keys_present,
        persistent_external_store_read=False,
        semantic_search_started=False,
        vector_connected=False,
        query_ready=query_ready,
    )


def build_memory_runtime_trace_recall_guard(
    query: MemoryRuntimeTraceRecallQuery,
    store: MemoryRuntimeTraceStore,
    guard_id: str = "runtime_memory_same_trace_recall_9_1:guard",
) -> MemoryRuntimeTraceRecallGuard:
    """Guard same-trace recall using exact source_runtime_trace_id lookup."""

    written_memory_store_readable = bool(
        store.store_ready
        and store.internal_store_written
        and store.memory_write_performed
        and store.store_entry_count == 1
        and store.append_only
        and store.payload_ref_only
    )
    same_trace_lookup_used = bool(
        query.query_kind == TRACE_RECALL_QUERY_KIND_EXACT_RUNTIME_TRACE_ID
        and query.exact_trace_lookup_required
        and query.source_runtime_trace_id
    )
    matching_entries = tuple(
        entry
        for entry in store.entries
        if entry.source_runtime_trace_id == query.source_runtime_trace_id
    )
    source_trace_present_in_store = bool(len(matching_entries) == 1)
    guard_passed = bool(
        written_memory_store_readable
        and query.query_ready
        and query.source_store_id == store.store_id
        and same_trace_lookup_used
        and source_trace_present_in_store
        and store.append_only
        and store.payload_ref_only
        and not query.persistent_external_store_read
        and not query.semantic_search_started
        and not query.vector_connected
        and not store.derived_bias_returned_to_runtime
        and not store.next_decision_candidate_influenced_by_recall
        and not store.runtime_execution_started
        and not store.output_created
        and not store.corpus_loaded
        and not store.vector_connected
        and not store.frontend_started
    )
    return MemoryRuntimeTraceRecallGuard(
        guard_id=guard_id,
        source_query_id=query.query_id,
        source_store_id=store.store_id,
        written_memory_store_readable=written_memory_store_readable,
        recall_query_ready=query.query_ready,
        same_trace_lookup_used=same_trace_lookup_used,
        source_trace_present_in_store=source_trace_present_in_store,
        store_append_only=store.append_only,
        store_payload_ref_only=store.payload_ref_only,
        persistent_external_store_read=False,
        semantic_search_started=False,
        vector_connected=False,
        derived_bias_return_allowed=False,
        runtime_handoff_allowed=False,
        next_decision_candidate_influence_allowed=False,
        runtime_execution_allowed=False,
        output_create_allowed=False,
        corpus_load_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


def build_memory_runtime_trace_recall_candidate(
    query: MemoryRuntimeTraceRecallQuery,
    store: MemoryRuntimeTraceStore,
    guard: MemoryRuntimeTraceRecallGuard,
    candidate_id: str = "runtime_memory_same_trace_recall_9_1:candidate",
) -> MemoryRuntimeTraceRecallCandidate:
    """Build a recall candidate from the exact matching trace store entry."""

    source_entry = next(
        (
            entry
            for entry in store.entries
            if entry.source_runtime_trace_id == query.source_runtime_trace_id
        ),
        None,
    )
    candidate_ready = bool(guard.guard_passed and source_entry is not None)
    return MemoryRuntimeTraceRecallCandidate(
        candidate_id=candidate_id,
        source_query_id=query.query_id,
        source_store_id=store.store_id,
        source_store_entry_id=source_entry.entry_id if source_entry else "",
        source_record_id=source_entry.source_record_id if source_entry else "",
        source_runtime_trace_id=source_entry.source_runtime_trace_id if source_entry else "",
        source_write_intent_id=source_entry.source_write_intent_id if source_entry else "",
        source_8_0_view_id=source_entry.source_8_0_view_id if source_entry else "",
        source_influenced_candidate_id=source_entry.source_influenced_candidate_id if source_entry else "",
        trace_kind=source_entry.trace_kind if source_entry else "",
        commit_kind=source_entry.commit_kind if source_entry else "",
        pressure_kind=source_entry.pressure_kind if source_entry else "",
        pressure_strength=source_entry.pressure_strength if source_entry else 0.0,
        pressure_cap=source_entry.pressure_cap if source_entry else 0.0,
        payload_ref_only=source_entry.payload_ref_only if source_entry else False,
        recalled_from_internal_store=candidate_ready,
        candidate_ready=candidate_ready,
    )


def build_memory_runtime_trace_recall_view(
    query: MemoryRuntimeTraceRecallQuery,
    store: MemoryRuntimeTraceStore,
    guard: MemoryRuntimeTraceRecallGuard,
    candidate: MemoryRuntimeTraceRecallCandidate,
    view_id: str = "runtime_memory_same_trace_recall_9_1:view",
) -> MemoryRuntimeTraceRecallView:
    """Build same-trace recall evidence without runtime return."""

    recalled_trace_source_matches_written_trace = bool(
        candidate.candidate_ready
        and candidate.source_runtime_trace_id == query.source_runtime_trace_id
        and any(
            entry.source_runtime_trace_id == candidate.source_runtime_trace_id
            and entry.source_record_id == candidate.source_record_id
            for entry in store.entries
        )
    )
    recall_performed = bool(
        guard.guard_passed
        and candidate.candidate_ready
        and recalled_trace_source_matches_written_trace
    )
    recall_view_ready = bool(
        recall_performed
        and not guard.persistent_external_store_read
        and not guard.derived_bias_return_allowed
        and not guard.runtime_handoff_allowed
        and not guard.next_decision_candidate_influence_allowed
        and not guard.runtime_execution_allowed
        and not guard.output_create_allowed
        and not guard.corpus_load_allowed
        and not guard.vector_connected
        and not guard.frontend_start_allowed
        and not store.derived_bias_returned_to_runtime
        and not store.next_decision_candidate_influenced_by_recall
        and not store.runtime_execution_started
        and not store.output_created
    )
    return MemoryRuntimeTraceRecallView(
        view_id=view_id,
        source_guard_id=guard.guard_id,
        source_candidate_id=candidate.candidate_id,
        source_store_id=store.store_id,
        written_runtime_trace_id=query.source_runtime_trace_id,
        recalled_runtime_trace_id=candidate.source_runtime_trace_id,
        recalled_trace_source_matches_written_trace=recalled_trace_source_matches_written_trace,
        recall_performed=recall_performed,
        candidate_returned_to_runtime=False,
        derived_bias_created=False,
        derived_bias_returned_to_runtime=False,
        runtime_bias_handoff_created=False,
        next_decision_candidate_influenced_by_recall=False,
        runtime_execution_started=False,
        output_created=False,
        persistent_external_store_read=False,
        corpus_loaded=store.corpus_loaded,
        vector_connected=store.vector_connected,
        frontend_started=store.frontend_started,
        recall_view_ready=recall_view_ready,
    )


__all__ = [
    "MEMORY_RUNTIME_TRACE_RECALL_9_1_SOURCE_VERSION",
    "MEMORY_RUNTIME_TRACE_RECALL_9_1_VERSION",
    "TRACE_RECALL_QUERY_KIND_EXACT_RUNTIME_TRACE_ID",
    "MemoryRuntimeTraceRecallCandidate",
    "MemoryRuntimeTraceRecallGuard",
    "MemoryRuntimeTraceRecallQuery",
    "MemoryRuntimeTraceRecallView",
    "build_memory_runtime_trace_recall_candidate",
    "build_memory_runtime_trace_recall_guard",
    "build_memory_runtime_trace_recall_query",
    "build_memory_runtime_trace_recall_view",
]
