"""WeiLan memory commit, store, and index gates.

MEMORY-COMMIT-GATE-5.0 opens the first controlled memory-side effect:

RuntimeDecision -> MemoryCommitProposal -> MemoryCommitGuard -> MemoryCommitRecord

MEMORY-STORE-5.1 appends that commit record into an internal append-only memory
store:

MemoryCommitRecord -> MemoryStoreGuard -> MemoryStoreEntry -> MemoryStore

MEMORY-INDEX-5.2 builds the first structural index over the memory store:

MemoryStore -> MemoryIndexGuard -> MemoryIndexEntry -> MemoryIndex

5.2 makes memory locatable. It does not start runtime recall, consolidate memory,
create output, load corpus, connect vector, or start frontend.
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple

from weilan.runtime.control import RuntimeControlContext, RuntimeDecision, RuntimeReadView

MEMORY_COMMIT_GATE_5_0_VERSION = "MEMORY-COMMIT-GATE-5.0"
MEMORY_COMMIT_GATE_5_0_SOURCE_VERSION = "RUNTIME-CONTROL-4.close"
MEMORY_STORE_5_1_VERSION = "MEMORY-STORE-5.1"
MEMORY_STORE_5_1_SOURCE_VERSION = "MEMORY-COMMIT-GATE-5.0"
MEMORY_INDEX_5_2_VERSION = "MEMORY-INDEX-5.2"
MEMORY_INDEX_5_2_SOURCE_VERSION = "MEMORY-STORE-5.1"

MEMORY_COMMIT_SOURCE_DECISION_TYPES: Tuple[str, ...] = (
    "continue_competition",
    "prepare_collapse_regroup",
    "yield_control",
    "request_perturbation",
)


@dataclass(frozen=True)
class MemoryCommitProposal:
    """A proposed memory commit derived from a runtime decision."""

    proposal_id: str
    source_decision_id: str
    source_context_id: str
    source_decision_type: str
    source_reason_code: str
    source_guard_refs: Tuple[str, ...] = field(default_factory=tuple)
    source_event_refs: Tuple[str, ...] = field(default_factory=tuple)
    source_operator_refs: Tuple[str, ...] = field(default_factory=tuple)
    commit_kind: str = "runtime_trace"
    source_decision_side_effect_blocked: bool = True
    verified_wir_required: bool = True
    kernel_authority_required: bool = True
    q_conservation_required: bool = True
    payload_ref_only_required: bool = True
    append_only_required: bool = True
    proposal_ready: bool = True


@dataclass(frozen=True)
class MemoryCommitGuard:
    """Guard result for a memory commit proposal."""

    guard_id: str
    source_proposal_id: str
    source_runtime_context_id: str
    source_decision_type_allowed: bool
    source_refs_present: bool
    verified_wir_preserved: bool
    kernel_authority_preserved: bool
    q_conservation_preserved: bool
    payload_ref_only_preserved: bool
    kernel_state_not_copied_preserved: bool
    observation_not_mutated_preserved: bool
    append_only_required: bool
    overwrite_blocked: bool = True
    persistent_store_write_allowed: bool = False
    memory_recall_allowed: bool = False
    memory_consolidation_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class MemoryCommitRecord:
    """Append-only memory commit record.

    5.0 creates this record as the first controlled memory artifact. It is not
    written into a persistent memory store yet.
    """

    record_id: str
    source_proposal_id: str
    source_decision_id: str
    source_context_id: str
    source_decision_type: str
    source_reason_code: str
    commit_kind: str
    source_guard_refs: Tuple[str, ...] = field(default_factory=tuple)
    source_event_refs: Tuple[str, ...] = field(default_factory=tuple)
    source_operator_refs: Tuple[str, ...] = field(default_factory=tuple)
    append_only: bool = True
    payload_ref_only: bool = True
    persistent_store_written: bool = False
    memory_overwritten: bool = False
    memory_recall_started: bool = False
    memory_consolidation_started: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    record_ready: bool = True


@dataclass(frozen=True)
class MemoryStoreGuard:
    """Guard result for appending a commit record into MemoryStore."""

    guard_id: str
    source_record_id: str
    record_ready: bool
    record_append_only: bool
    record_payload_ref_only: bool
    source_refs_present: bool
    overwrite_blocked: bool = True
    internal_store_write_allowed: bool = True
    persistent_external_store_write_allowed: bool = False
    memory_recall_allowed: bool = False
    memory_consolidation_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class MemoryStoreEntry:
    """Store entry derived from a MemoryCommitRecord."""

    entry_id: str
    source_record_id: str
    source_proposal_id: str
    source_decision_id: str
    source_context_id: str
    source_decision_type: str
    source_reason_code: str
    commit_kind: str
    source_guard_refs: Tuple[str, ...] = field(default_factory=tuple)
    source_event_refs: Tuple[str, ...] = field(default_factory=tuple)
    source_operator_refs: Tuple[str, ...] = field(default_factory=tuple)
    append_only: bool = True
    payload_ref_only: bool = True
    entry_ready: bool = True


@dataclass(frozen=True)
class MemoryStore:
    """Internal append-only memory store.

    5.1 creates this store object and appends one entry. It is not an external
    persistent database and it does not start recall or consolidation.
    """

    store_id: str
    entries: Tuple[MemoryStoreEntry, ...] = field(default_factory=tuple)
    store_entry_count: int = 0
    append_only: bool = True
    payload_ref_only: bool = True
    internal_store_written: bool = True
    persistent_external_store_written: bool = False
    memory_overwrite_blocked: bool = True
    memory_recall_started: bool = False
    memory_consolidation_started: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    store_ready: bool = True


@dataclass(frozen=True)
class MemoryIndexGuard:
    """Guard result for building a structural index over MemoryStore."""

    guard_id: str
    source_store_id: str
    store_ready: bool
    store_entry_count: int
    store_append_only: bool
    store_payload_ref_only: bool
    entry_source_refs_present: bool
    recall_blocked: bool = True
    consolidation_blocked: bool = True
    output_blocked: bool = True
    corpus_blocked: bool = True
    vector_blocked: bool = True
    frontend_blocked: bool = True
    guard_passed: bool = True


@dataclass(frozen=True)
class MemoryIndexEntry:
    """Structural index entry derived from a MemoryStoreEntry."""

    index_entry_id: str
    source_store_entry_id: str
    source_record_id: str
    source_decision_id: str
    source_context_id: str
    source_decision_type: str
    source_reason_code: str
    commit_kind: str
    guard_ref_keys: Tuple[str, ...] = field(default_factory=tuple)
    event_ref_keys: Tuple[str, ...] = field(default_factory=tuple)
    operator_ref_keys: Tuple[str, ...] = field(default_factory=tuple)
    entry_ready: bool = True


@dataclass(frozen=True)
class MemoryIndex:
    """Structural index for locating memory entries.

    5.2 creates lookup maps only. Runtime recall is not started here.
    """

    index_id: str
    entries: Tuple[MemoryIndexEntry, ...] = field(default_factory=tuple)
    index_entry_count: int = 0
    by_entry_id: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_record_id: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_decision_type: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_reason_code: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    by_commit_kind: Dict[str, Tuple[str, ...]] = field(default_factory=dict)
    recall_started: bool = False
    consolidation_started: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    index_ready: bool = True


def build_memory_commit_proposal(
    decision: RuntimeDecision,
    proposal_id: str = "memory_commit_gate_5_0:proposal",
) -> MemoryCommitProposal:
    """Build a memory commit proposal from a runtime decision."""

    source_refs_present = bool(
        decision.source_guard_refs
        and decision.source_event_refs
        and decision.source_operator_refs
    )
    source_decision_type_allowed = decision.decision_type in MEMORY_COMMIT_SOURCE_DECISION_TYPES
    proposal_ready = bool(
        decision.decision_ready
        and source_refs_present
        and source_decision_type_allowed
        and not decision.side_effect_allowed
    )
    return MemoryCommitProposal(
        proposal_id=proposal_id,
        source_decision_id=decision.decision_id,
        source_context_id=decision.source_context_id,
        source_decision_type=decision.decision_type,
        source_reason_code=decision.reason_code,
        source_guard_refs=tuple(decision.source_guard_refs),
        source_event_refs=tuple(decision.source_event_refs),
        source_operator_refs=tuple(decision.source_operator_refs),
        source_decision_side_effect_blocked=not decision.side_effect_allowed,
        proposal_ready=proposal_ready,
    )


def build_memory_commit_guard(
    proposal: MemoryCommitProposal,
    context: RuntimeControlContext,
    read_view: RuntimeReadView,
    guard_id: str = "memory_commit_gate_5_0:guard",
) -> MemoryCommitGuard:
    """Guard a memory commit proposal against runtime and handoff boundaries."""

    source_decision_type_allowed = proposal.source_decision_type in MEMORY_COMMIT_SOURCE_DECISION_TYPES
    source_refs_present = bool(
        proposal.source_guard_refs
        and proposal.source_event_refs
        and proposal.source_operator_refs
    )
    verified_wir_preserved = bool(read_view.verified_wir_ready)
    kernel_authority_preserved = bool(
        read_view.kernel_authority_ready
        and context.boundary.kernel_authority_required
    )
    q_conservation_preserved = bool(read_view.q_conserved)
    payload_ref_only_preserved = bool(read_view.payload_ref_only)
    kernel_state_not_copied_preserved = bool(read_view.kernel_state_not_copied)
    observation_not_mutated_preserved = bool(read_view.observation_not_mutated)
    append_only_required = proposal.append_only_required

    persistent_store_write_allowed = False
    memory_recall_allowed = False
    memory_consolidation_allowed = False
    output_create_allowed = False
    corpus_load_allowed = False
    vector_connect_allowed = False
    frontend_start_allowed = False

    guard_passed = all((
        proposal.proposal_ready,
        context.context_ready,
        source_decision_type_allowed,
        source_refs_present,
        verified_wir_preserved,
        kernel_authority_preserved,
        q_conservation_preserved,
        payload_ref_only_preserved,
        kernel_state_not_copied_preserved,
        observation_not_mutated_preserved,
        append_only_required,
        not persistent_store_write_allowed,
        not memory_recall_allowed,
        not memory_consolidation_allowed,
        not output_create_allowed,
        not corpus_load_allowed,
        not vector_connect_allowed,
        not frontend_start_allowed,
    ))

    return MemoryCommitGuard(
        guard_id=guard_id,
        source_proposal_id=proposal.proposal_id,
        source_runtime_context_id=context.context_id,
        source_decision_type_allowed=source_decision_type_allowed,
        source_refs_present=source_refs_present,
        verified_wir_preserved=verified_wir_preserved,
        kernel_authority_preserved=kernel_authority_preserved,
        q_conservation_preserved=q_conservation_preserved,
        payload_ref_only_preserved=payload_ref_only_preserved,
        kernel_state_not_copied_preserved=kernel_state_not_copied_preserved,
        observation_not_mutated_preserved=observation_not_mutated_preserved,
        append_only_required=append_only_required,
        overwrite_blocked=True,
        persistent_store_write_allowed=persistent_store_write_allowed,
        memory_recall_allowed=memory_recall_allowed,
        memory_consolidation_allowed=memory_consolidation_allowed,
        output_create_allowed=output_create_allowed,
        corpus_load_allowed=corpus_load_allowed,
        vector_connect_allowed=vector_connect_allowed,
        frontend_start_allowed=frontend_start_allowed,
        guard_passed=guard_passed,
    )


def build_memory_commit_record(
    proposal: MemoryCommitProposal,
    guard: MemoryCommitGuard,
    record_id: str = "memory_commit_gate_5_0:record",
) -> MemoryCommitRecord:
    """Create an append-only memory commit record after guard passes."""

    record_ready = bool(guard.guard_passed)
    return MemoryCommitRecord(
        record_id=record_id,
        source_proposal_id=proposal.proposal_id,
        source_decision_id=proposal.source_decision_id,
        source_context_id=proposal.source_context_id,
        source_decision_type=proposal.source_decision_type,
        source_reason_code=proposal.source_reason_code,
        commit_kind=proposal.commit_kind,
        source_guard_refs=tuple(proposal.source_guard_refs),
        source_event_refs=tuple(proposal.source_event_refs),
        source_operator_refs=tuple(proposal.source_operator_refs),
        append_only=guard.append_only_required,
        payload_ref_only=guard.payload_ref_only_preserved,
        persistent_store_written=guard.persistent_store_write_allowed,
        memory_overwritten=not guard.overwrite_blocked,
        memory_recall_started=guard.memory_recall_allowed,
        memory_consolidation_started=guard.memory_consolidation_allowed,
        output_created=guard.output_create_allowed,
        corpus_loaded=guard.corpus_load_allowed,
        vector_connected=guard.vector_connect_allowed,
        frontend_started=guard.frontend_start_allowed,
        record_ready=record_ready,
    )


def build_memory_store_guard(
    record: MemoryCommitRecord,
    guard_id: str = "memory_store_5_1:guard",
) -> MemoryStoreGuard:
    """Guard a MemoryCommitRecord before appending it into MemoryStore."""

    source_refs_present = bool(
        record.source_guard_refs
        and record.source_event_refs
        and record.source_operator_refs
    )
    internal_store_write_allowed = True
    persistent_external_store_write_allowed = False
    memory_recall_allowed = False
    memory_consolidation_allowed = False
    output_create_allowed = False
    corpus_load_allowed = False
    vector_connect_allowed = False
    frontend_start_allowed = False

    guard_passed = all((
        record.record_ready,
        record.append_only,
        record.payload_ref_only,
        source_refs_present,
        not record.memory_overwritten,
        not record.memory_recall_started,
        not record.memory_consolidation_started,
        not record.output_created,
        not record.corpus_loaded,
        not record.vector_connected,
        not record.frontend_started,
        internal_store_write_allowed,
        not persistent_external_store_write_allowed,
        not memory_recall_allowed,
        not memory_consolidation_allowed,
        not output_create_allowed,
        not corpus_load_allowed,
        not vector_connect_allowed,
        not frontend_start_allowed,
    ))

    return MemoryStoreGuard(
        guard_id=guard_id,
        source_record_id=record.record_id,
        record_ready=record.record_ready,
        record_append_only=record.append_only,
        record_payload_ref_only=record.payload_ref_only,
        source_refs_present=source_refs_present,
        overwrite_blocked=True,
        internal_store_write_allowed=internal_store_write_allowed,
        persistent_external_store_write_allowed=persistent_external_store_write_allowed,
        memory_recall_allowed=memory_recall_allowed,
        memory_consolidation_allowed=memory_consolidation_allowed,
        output_create_allowed=output_create_allowed,
        corpus_load_allowed=corpus_load_allowed,
        vector_connect_allowed=vector_connect_allowed,
        frontend_start_allowed=frontend_start_allowed,
        guard_passed=guard_passed,
    )


def build_memory_store_entry(
    record: MemoryCommitRecord,
    guard: MemoryStoreGuard,
    entry_id: str = "memory_store_5_1:entry",
) -> MemoryStoreEntry:
    """Create a MemoryStoreEntry from a guarded MemoryCommitRecord."""

    entry_ready = bool(guard.guard_passed)
    return MemoryStoreEntry(
        entry_id=entry_id,
        source_record_id=record.record_id,
        source_proposal_id=record.source_proposal_id,
        source_decision_id=record.source_decision_id,
        source_context_id=record.source_context_id,
        source_decision_type=record.source_decision_type,
        source_reason_code=record.source_reason_code,
        commit_kind=record.commit_kind,
        source_guard_refs=tuple(record.source_guard_refs),
        source_event_refs=tuple(record.source_event_refs),
        source_operator_refs=tuple(record.source_operator_refs),
        append_only=record.append_only,
        payload_ref_only=record.payload_ref_only,
        entry_ready=entry_ready,
    )


def build_memory_store(
    entry: MemoryStoreEntry,
    store_id: str = "memory_store_5_1:store",
) -> MemoryStore:
    """Build an internal append-only MemoryStore with one entry."""

    entries = (entry,) if entry.entry_ready else tuple()
    store_entry_count = len(entries)
    append_only = bool(entry.append_only and store_entry_count == 1)
    payload_ref_only = bool(entry.payload_ref_only and store_entry_count == 1)
    store_ready = bool(
        store_entry_count == 1
        and append_only
        and payload_ref_only
    )
    return MemoryStore(
        store_id=store_id,
        entries=entries,
        store_entry_count=store_entry_count,
        append_only=append_only,
        payload_ref_only=payload_ref_only,
        internal_store_written=store_ready,
        persistent_external_store_written=False,
        memory_overwrite_blocked=True,
        memory_recall_started=False,
        memory_consolidation_started=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
        store_ready=store_ready,
    )


def build_memory_index_guard(
    store: MemoryStore,
    guard_id: str = "memory_index_5_2:guard",
) -> MemoryIndexGuard:
    """Guard a MemoryStore before building a structural index."""

    entry_source_refs_present = all(
        bool(entry.source_guard_refs and entry.source_event_refs and entry.source_operator_refs)
        for entry in store.entries
    )
    recall_blocked = not store.memory_recall_started
    consolidation_blocked = not store.memory_consolidation_started
    output_blocked = not store.output_created
    corpus_blocked = not store.corpus_loaded
    vector_blocked = not store.vector_connected
    frontend_blocked = not store.frontend_started
    guard_passed = all((
        store.store_ready,
        store.store_entry_count >= 1,
        store.append_only,
        store.payload_ref_only,
        entry_source_refs_present,
        recall_blocked,
        consolidation_blocked,
        output_blocked,
        corpus_blocked,
        vector_blocked,
        frontend_blocked,
    ))
    return MemoryIndexGuard(
        guard_id=guard_id,
        source_store_id=store.store_id,
        store_ready=store.store_ready,
        store_entry_count=store.store_entry_count,
        store_append_only=store.append_only,
        store_payload_ref_only=store.payload_ref_only,
        entry_source_refs_present=entry_source_refs_present,
        recall_blocked=recall_blocked,
        consolidation_blocked=consolidation_blocked,
        output_blocked=output_blocked,
        corpus_blocked=corpus_blocked,
        vector_blocked=vector_blocked,
        frontend_blocked=frontend_blocked,
        guard_passed=guard_passed,
    )


def build_memory_index_entry(
    store_entry: MemoryStoreEntry,
    guard: MemoryIndexGuard,
    index_entry_id: str = "memory_index_5_2:entry",
) -> MemoryIndexEntry:
    """Build a structural index entry from a MemoryStoreEntry."""

    entry_ready = bool(guard.guard_passed and store_entry.entry_ready)
    return MemoryIndexEntry(
        index_entry_id=index_entry_id,
        source_store_entry_id=store_entry.entry_id,
        source_record_id=store_entry.source_record_id,
        source_decision_id=store_entry.source_decision_id,
        source_context_id=store_entry.source_context_id,
        source_decision_type=store_entry.source_decision_type,
        source_reason_code=store_entry.source_reason_code,
        commit_kind=store_entry.commit_kind,
        guard_ref_keys=tuple(store_entry.source_guard_refs),
        event_ref_keys=tuple(store_entry.source_event_refs),
        operator_ref_keys=tuple(store_entry.source_operator_refs),
        entry_ready=entry_ready,
    )


def build_memory_index(
    index_entry: MemoryIndexEntry,
    index_id: str = "memory_index_5_2:index",
) -> MemoryIndex:
    """Build a structural index with one index entry."""

    entries = (index_entry,) if index_entry.entry_ready else tuple()
    index_entry_count = len(entries)
    by_entry_id = {index_entry.source_store_entry_id: (index_entry.index_entry_id,)} if entries else {}
    by_record_id = {index_entry.source_record_id: (index_entry.index_entry_id,)} if entries else {}
    by_decision_type = {index_entry.source_decision_type: (index_entry.index_entry_id,)} if entries else {}
    by_reason_code = {index_entry.source_reason_code: (index_entry.index_entry_id,)} if entries else {}
    by_commit_kind = {index_entry.commit_kind: (index_entry.index_entry_id,)} if entries else {}
    index_ready = all((
        index_entry_count == 1,
        bool(by_entry_id),
        bool(by_record_id),
        bool(by_decision_type),
        bool(by_reason_code),
        bool(by_commit_kind),
    ))
    return MemoryIndex(
        index_id=index_id,
        entries=entries,
        index_entry_count=index_entry_count,
        by_entry_id=by_entry_id,
        by_record_id=by_record_id,
        by_decision_type=by_decision_type,
        by_reason_code=by_reason_code,
        by_commit_kind=by_commit_kind,
        recall_started=False,
        consolidation_started=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
        index_ready=index_ready,
    )


__all__ = [
    "MEMORY_COMMIT_GATE_5_0_SOURCE_VERSION",
    "MEMORY_COMMIT_GATE_5_0_VERSION",
    "MEMORY_COMMIT_SOURCE_DECISION_TYPES",
    "MEMORY_INDEX_5_2_SOURCE_VERSION",
    "MEMORY_INDEX_5_2_VERSION",
    "MEMORY_STORE_5_1_SOURCE_VERSION",
    "MEMORY_STORE_5_1_VERSION",
    "MemoryCommitGuard",
    "MemoryCommitProposal",
    "MemoryCommitRecord",
    "MemoryIndex",
    "MemoryIndexEntry",
    "MemoryIndexGuard",
    "MemoryStore",
    "MemoryStoreEntry",
    "MemoryStoreGuard",
    "build_memory_commit_guard",
    "build_memory_commit_proposal",
    "build_memory_commit_record",
    "build_memory_index",
    "build_memory_index_entry",
    "build_memory_index_guard",
    "build_memory_store",
    "build_memory_store_entry",
    "build_memory_store_guard",
]
