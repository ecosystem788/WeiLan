"""WeiLan memory commit gate.

MEMORY-COMMIT-GATE-5.0 opens the first controlled memory-side effect:

RuntimeDecision -> MemoryCommitProposal -> MemoryCommitGuard -> MemoryCommitRecord

5.0 creates an append-only commit record. It does not write a persistent memory
store, start recall, consolidate memory, create output, load corpus, connect
vector, or start frontend.
"""

from dataclasses import dataclass, field
from typing import Tuple

from weilan.runtime.control import RuntimeControlContext, RuntimeDecision, RuntimeReadView

MEMORY_COMMIT_GATE_5_0_VERSION = "MEMORY-COMMIT-GATE-5.0"
MEMORY_COMMIT_GATE_5_0_SOURCE_VERSION = "RUNTIME-CONTROL-4.close"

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


__all__ = [
    "MEMORY_COMMIT_GATE_5_0_SOURCE_VERSION",
    "MEMORY_COMMIT_GATE_5_0_VERSION",
    "MEMORY_COMMIT_SOURCE_DECISION_TYPES",
    "MemoryCommitGuard",
    "MemoryCommitProposal",
    "MemoryCommitRecord",
    "build_memory_commit_guard",
    "build_memory_commit_proposal",
    "build_memory_commit_record",
]
