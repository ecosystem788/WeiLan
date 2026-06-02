"""WeiLan memory recall link gate.

MEMORY-RECALL-LINK-5.3 builds the first controlled link from runtime decision
keys to memory candidates through MemoryIndex:

RuntimeDecision + MemoryIndex
-> MemoryRecallQuery
-> MemoryRecallGuard
-> MemoryRecallCandidate
-> MemoryRecallLink

5.3 returns only a candidate link. It does not return the candidate to runtime,
modify runtime decisions, write memory, consolidate memory, create output, load
corpus, connect vector, start semantic search, or start frontend.
"""

from dataclasses import dataclass, field
from typing import Tuple

from weilan.memory.commit import MemoryIndex
from weilan.runtime.control import RuntimeDecision

MEMORY_RECALL_LINK_5_3_VERSION = "MEMORY-RECALL-LINK-5.3"
MEMORY_RECALL_LINK_5_3_SOURCE_VERSION = "MEMORY-INDEX-5.2"


@dataclass(frozen=True)
class MemoryRecallQuery:
    """Index-only recall query derived from a runtime decision."""

    query_id: str
    source_runtime_decision_id: str
    source_decision_type: str
    source_reason_code: str
    commit_kind: str = "runtime_trace"
    query_keys_present: bool = True
    query_ready: bool = True


@dataclass(frozen=True)
class MemoryRecallGuard:
    """Guard result for an index-only memory recall query."""

    guard_id: str
    source_query_id: str
    source_index_id: str
    runtime_decision_ready: bool
    index_ready: bool
    query_ready: bool
    query_keys_present: bool
    index_lookup_by_decision_type_used: bool
    index_lookup_by_reason_code_used: bool
    index_lookup_by_commit_kind_used: bool
    recall_is_index_only: bool = True
    vector_not_connected: bool = True
    semantic_search_not_started: bool = True
    memory_write_not_performed: bool = True
    runtime_decision_not_modified: bool = True
    guard_passed: bool = True


@dataclass(frozen=True)
class MemoryRecallCandidate:
    """Payload-ref-only memory candidate found through MemoryIndex."""

    candidate_id: str
    source_query_id: str
    source_index_id: str
    source_index_entry_id: str
    source_store_entry_id: str
    source_record_id: str
    source_decision_id: str
    match_key: str
    match_reason: str
    payload_ref_only: bool = True
    candidate_ready: bool = True


@dataclass(frozen=True)
class MemoryRecallLink:
    """Traceable link between runtime decision and memory candidate."""

    link_id: str
    source_runtime_decision_id: str
    source_recall_query_id: str
    source_candidate_id: str
    link_ready: bool = True
    candidate_returned_to_runtime: bool = False
    runtime_decision_modified: bool = False
    memory_write_performed: bool = False
    memory_consolidation_started: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False


def build_memory_recall_query(
    decision: RuntimeDecision,
    query_id: str = "memory_recall_link_5_3:query",
    commit_kind: str = "runtime_trace",
) -> MemoryRecallQuery:
    """Build an index-only recall query from a runtime decision."""

    query_keys_present = bool(decision.decision_type and decision.reason_code and commit_kind)
    query_ready = bool(decision.decision_ready and query_keys_present)
    return MemoryRecallQuery(
        query_id=query_id,
        source_runtime_decision_id=decision.decision_id,
        source_decision_type=decision.decision_type,
        source_reason_code=decision.reason_code,
        commit_kind=commit_kind,
        query_keys_present=query_keys_present,
        query_ready=query_ready,
    )


def build_memory_recall_guard(
    query: MemoryRecallQuery,
    index: MemoryIndex,
    decision: RuntimeDecision,
    guard_id: str = "memory_recall_link_5_3:guard",
) -> MemoryRecallGuard:
    """Guard an index-only memory recall query."""

    index_lookup_by_decision_type_used = query.source_decision_type in index.by_decision_type
    index_lookup_by_reason_code_used = query.source_reason_code in index.by_reason_code
    index_lookup_by_commit_kind_used = query.commit_kind in index.by_commit_kind

    recall_is_index_only = True
    vector_not_connected = not index.vector_connected
    semantic_search_not_started = True
    memory_write_not_performed = True
    runtime_decision_not_modified = True

    guard_passed = all((
        decision.decision_ready,
        index.index_ready,
        query.query_ready,
        query.query_keys_present,
        index_lookup_by_decision_type_used,
        index_lookup_by_reason_code_used,
        index_lookup_by_commit_kind_used,
        recall_is_index_only,
        vector_not_connected,
        semantic_search_not_started,
        memory_write_not_performed,
        runtime_decision_not_modified,
    ))

    return MemoryRecallGuard(
        guard_id=guard_id,
        source_query_id=query.query_id,
        source_index_id=index.index_id,
        runtime_decision_ready=decision.decision_ready,
        index_ready=index.index_ready,
        query_ready=query.query_ready,
        query_keys_present=query.query_keys_present,
        index_lookup_by_decision_type_used=index_lookup_by_decision_type_used,
        index_lookup_by_reason_code_used=index_lookup_by_reason_code_used,
        index_lookup_by_commit_kind_used=index_lookup_by_commit_kind_used,
        recall_is_index_only=recall_is_index_only,
        vector_not_connected=vector_not_connected,
        semantic_search_not_started=semantic_search_not_started,
        memory_write_not_performed=memory_write_not_performed,
        runtime_decision_not_modified=runtime_decision_not_modified,
        guard_passed=guard_passed,
    )


def _first_index_entry_id_for_query(query: MemoryRecallQuery, index: MemoryIndex) -> str:
    """Return the first index entry id shared by query lookup keys."""

    decision_ids = set(index.by_decision_type.get(query.source_decision_type, tuple()))
    reason_ids = set(index.by_reason_code.get(query.source_reason_code, tuple()))
    kind_ids = set(index.by_commit_kind.get(query.commit_kind, tuple()))
    matched_ids = tuple(sorted(decision_ids & reason_ids & kind_ids))
    return matched_ids[0] if matched_ids else ""


def build_memory_recall_candidate(
    query: MemoryRecallQuery,
    guard: MemoryRecallGuard,
    index: MemoryIndex,
    candidate_id: str = "memory_recall_link_5_3:candidate",
) -> MemoryRecallCandidate:
    """Build a payload-ref-only recall candidate from MemoryIndex."""

    source_index_entry_id = _first_index_entry_id_for_query(query, index)
    source_entry = next(
        (entry for entry in index.entries if entry.index_entry_id == source_index_entry_id),
        None,
    )
    candidate_ready = bool(guard.guard_passed and source_entry is not None)
    return MemoryRecallCandidate(
        candidate_id=candidate_id,
        source_query_id=query.query_id,
        source_index_id=index.index_id,
        source_index_entry_id=source_index_entry_id,
        source_store_entry_id=source_entry.source_store_entry_id if source_entry else "",
        source_record_id=source_entry.source_record_id if source_entry else "",
        source_decision_id=source_entry.source_decision_id if source_entry else "",
        match_key="decision_type+reason_code+commit_kind" if candidate_ready else "none",
        match_reason="structural_index_match" if candidate_ready else "no_structural_index_match",
        payload_ref_only=True,
        candidate_ready=candidate_ready,
    )


def build_memory_recall_link(
    query: MemoryRecallQuery,
    candidate: MemoryRecallCandidate,
    link_id: str = "memory_recall_link_5_3:link",
) -> MemoryRecallLink:
    """Build a traceable recall link without returning candidate to runtime."""

    link_ready = bool(query.query_ready and candidate.candidate_ready)
    return MemoryRecallLink(
        link_id=link_id,
        source_runtime_decision_id=query.source_runtime_decision_id,
        source_recall_query_id=query.query_id,
        source_candidate_id=candidate.candidate_id,
        link_ready=link_ready,
        candidate_returned_to_runtime=False,
        runtime_decision_modified=False,
        memory_write_performed=False,
        memory_consolidation_started=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
    )


__all__ = [
    "MEMORY_RECALL_LINK_5_3_SOURCE_VERSION",
    "MEMORY_RECALL_LINK_5_3_VERSION",
    "MemoryRecallCandidate",
    "MemoryRecallGuard",
    "MemoryRecallLink",
    "MemoryRecallQuery",
    "build_memory_recall_candidate",
    "build_memory_recall_guard",
    "build_memory_recall_link",
    "build_memory_recall_query",
]
