"""WeiLan runtime selector weak adoption layer.

RUNTIME-BIAS-SELECTOR-WEAK-ADOPTION-7.1 lets selector-side logic weakly
adopt a real Memory 5.5 bias ranking for candidate ordering only. It does not
change RuntimeDecision, override guards, start runtime execution, or write memory.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.runtime.bias_handoff_continuity import RuntimeBiasHandoffContinuityView
from weilan.runtime.bias_selector_preview import RuntimeBiasSelectorPreviewedDecision
from weilan.runtime.control import RuntimeDecision

RUNTIME_BIAS_SELECTOR_WEAK_ADOPTION_7_1_VERSION = "RUNTIME-BIAS-SELECTOR-WEAK-ADOPTION-7.1"
RUNTIME_BIAS_SELECTOR_WEAK_ADOPTION_7_1_SOURCE_VERSION = "RUNTIME-BIAS-HANDOFF-CONTINUITY-7.0"

ADOPTION_SCOPE_SELECTOR_CANDIDATE_ORDER_ONLY = "selector_candidate_order_only"


@dataclass(frozen=True)
class RuntimeBiasSelectorCandidate:
    """Candidate visible to selector weak adoption."""

    candidate_id: str
    candidate_kind: str
    source_ref: str
    base_rank: float
    bias_shift: float
    final_rank: float
    selected_for_ordering: bool
    payload_ref_only: bool = True
    candidate_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasSelectorCandidateSet:
    """Minimal candidate set for weak memory-bias adoption."""

    candidate_set_id: str
    baseline_candidate: RuntimeBiasSelectorCandidate
    memory_bias_candidate: RuntimeBiasSelectorCandidate
    candidate_count: int
    candidate_set_ready: bool


@dataclass(frozen=True)
class RuntimeBiasSelectorAdoptionGuard:
    """Guard for selector weak adoption without decision authority."""

    guard_id: str
    source_continuity_view_id: str
    source_previewed_decision_id: str
    real_handoff_continuity_ready: bool
    selector_preview_ready: bool
    selector_can_read_ranking: bool
    adoption_strength_within_cap: bool
    adoption_cap: float
    adoption_scope: str = ADOPTION_SCOPE_SELECTOR_CANDIDATE_ORDER_ONLY
    selector_adoption_allowed: bool = True
    runtime_decision_change_allowed: bool = False
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    memory_write_allowed: bool = False
    output_create_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasSelectorWeakAdoption:
    """Selector weakly adopts memory bias for candidate ordering only."""

    adoption_id: str
    adoption_scope: str
    source_guard_id: str
    source_candidate_set_id: str
    adopted_candidate_id: str
    adoption_strength: float
    adoption_cap: float
    selector_adopted_ranking: bool
    runtime_decision_changed: bool = False
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    adoption_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasSelectorAdoptionView:
    """View after selector weak adoption."""

    view_id: str
    source_decision_id: str
    source_decision_type: str
    source_reason_code: str
    candidate_set: RuntimeBiasSelectorCandidateSet
    weak_adoption: RuntimeBiasSelectorWeakAdoption
    adopted_ordering: Tuple[str, ...]
    decision_type_preserved: bool
    reason_code_preserved: bool
    runtime_decision_changed: bool
    selector_adopted_ranking: bool
    adoption_scope: str
    adoption_strength_within_cap: bool
    memory_bias_participated_in_ordering: bool
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    memory_write_performed: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    adoption_view_ready: bool = True


def build_runtime_bias_selector_candidate_set(
    decision: RuntimeDecision,
    continuity_view: RuntimeBiasHandoffContinuityView,
    candidate_set_id: str = "runtime_bias_selector_weak_adoption_7_1:candidate_set",
) -> RuntimeBiasSelectorCandidateSet:
    """Build the minimal baseline + memory-bias candidate set."""

    lineage = continuity_view.lineage
    baseline_candidate = RuntimeBiasSelectorCandidate(
        candidate_id="runtime_bias_selector_weak_adoption_7_1:candidate:baseline",
        candidate_kind="baseline_runtime_decision_candidate",
        source_ref=decision.decision_id,
        base_rank=1.0,
        bias_shift=0.0,
        final_rank=1.0,
        selected_for_ordering=True,
        payload_ref_only=True,
        candidate_ready=decision.decision_ready,
    )
    memory_bias_candidate = RuntimeBiasSelectorCandidate(
        candidate_id="runtime_bias_selector_weak_adoption_7_1:candidate:memory_bias",
        candidate_kind="memory_bias_ranking_candidate",
        source_ref=lineage.source_handoff_item_id,
        base_rank=1.0,
        bias_shift=lineage.bias_strength,
        final_rank=1.0 + lineage.bias_strength,
        selected_for_ordering=True,
        payload_ref_only=lineage.payload_ref_only,
        candidate_ready=bool(continuity_view.continuity_ready and lineage.lineage_ready),
    )
    candidate_set_ready = bool(
        baseline_candidate.candidate_ready
        and memory_bias_candidate.candidate_ready
        and baseline_candidate.payload_ref_only
        and memory_bias_candidate.payload_ref_only
    )
    return RuntimeBiasSelectorCandidateSet(
        candidate_set_id=candidate_set_id,
        baseline_candidate=baseline_candidate,
        memory_bias_candidate=memory_bias_candidate,
        candidate_count=2,
        candidate_set_ready=candidate_set_ready,
    )


def build_runtime_bias_selector_adoption_guard(
    continuity_view: RuntimeBiasHandoffContinuityView,
    previewed_decision: RuntimeBiasSelectorPreviewedDecision,
    candidate_set: RuntimeBiasSelectorCandidateSet,
    guard_id: str = "runtime_bias_selector_weak_adoption_7_1:guard",
) -> RuntimeBiasSelectorAdoptionGuard:
    """Guard weak adoption to selector ordering only."""

    lineage = continuity_view.lineage
    adoption_strength_within_cap = bool(
        0.0 < candidate_set.memory_bias_candidate.bias_shift <= lineage.bias_cap
    )
    real_handoff_continuity_ready = bool(
        continuity_view.continuity_ready
        and continuity_view.payload_ref_only_preserved
        and continuity_view.source_runtime_decision_id_preserved
    )
    selector_preview_ready = bool(previewed_decision.previewed_decision_ready)
    selector_can_read_ranking = bool(previewed_decision.selector_preview.selector_can_read_ranking)

    guard_passed = all((
        real_handoff_continuity_ready,
        selector_preview_ready,
        selector_can_read_ranking,
        candidate_set.candidate_set_ready,
        candidate_set.candidate_count == 2,
        adoption_strength_within_cap,
        not previewed_decision.decision_override_allowed,
        not previewed_decision.guard_override_allowed,
        not previewed_decision.runtime_execution_started,
    ))

    return RuntimeBiasSelectorAdoptionGuard(
        guard_id=guard_id,
        source_continuity_view_id=continuity_view.view_id,
        source_previewed_decision_id=previewed_decision.previewed_decision_id,
        real_handoff_continuity_ready=real_handoff_continuity_ready,
        selector_preview_ready=selector_preview_ready,
        selector_can_read_ranking=selector_can_read_ranking,
        adoption_strength_within_cap=adoption_strength_within_cap,
        adoption_cap=lineage.bias_cap,
        selector_adoption_allowed=True,
        runtime_decision_change_allowed=False,
        decision_override_allowed=False,
        guard_override_allowed=False,
        runtime_execution_started=False,
        memory_write_allowed=False,
        output_create_allowed=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_selector_weak_adoption(
    candidate_set: RuntimeBiasSelectorCandidateSet,
    guard: RuntimeBiasSelectorAdoptionGuard,
    adoption_id: str = "runtime_bias_selector_weak_adoption_7_1:adoption",
) -> RuntimeBiasSelectorWeakAdoption:
    """Adopt memory bias for selector candidate ordering only."""

    memory_candidate = candidate_set.memory_bias_candidate
    adoption_ready = bool(
        guard.guard_passed
        and guard.selector_adoption_allowed
        and guard.adoption_scope == ADOPTION_SCOPE_SELECTOR_CANDIDATE_ORDER_ONLY
        and candidate_set.candidate_set_ready
        and memory_candidate.final_rank >= candidate_set.baseline_candidate.final_rank
        and 0.0 < memory_candidate.bias_shift <= guard.adoption_cap
    )
    return RuntimeBiasSelectorWeakAdoption(
        adoption_id=adoption_id,
        adoption_scope=ADOPTION_SCOPE_SELECTOR_CANDIDATE_ORDER_ONLY,
        source_guard_id=guard.guard_id,
        source_candidate_set_id=candidate_set.candidate_set_id,
        adopted_candidate_id=memory_candidate.candidate_id if adoption_ready else "",
        adoption_strength=memory_candidate.bias_shift if adoption_ready else 0.0,
        adoption_cap=guard.adoption_cap if adoption_ready else 0.0,
        selector_adopted_ranking=adoption_ready,
        runtime_decision_changed=False,
        decision_override_allowed=False,
        guard_override_allowed=False,
        runtime_execution_started=False,
        adoption_ready=adoption_ready,
    )


def build_runtime_bias_selector_adoption_view(
    decision: RuntimeDecision,
    candidate_set: RuntimeBiasSelectorCandidateSet,
    adoption: RuntimeBiasSelectorWeakAdoption,
    view_id: str = "runtime_bias_selector_weak_adoption_7_1:view",
) -> RuntimeBiasSelectorAdoptionView:
    """Build selector adoption view while preserving RuntimeDecision."""

    ordered_candidates = tuple(
        candidate.candidate_id
        for candidate in sorted(
            (candidate_set.baseline_candidate, candidate_set.memory_bias_candidate),
            key=lambda item: item.final_rank,
            reverse=True,
        )
    )
    memory_bias_participated_in_ordering = bool(candidate_set.memory_bias_candidate.candidate_id in ordered_candidates)
    adoption_strength_within_cap = bool(
        0.0 < adoption.adoption_strength <= adoption.adoption_cap
        if adoption.adoption_cap > 0.0
        else False
    )
    decision_type_preserved = bool(decision.decision_type == "continue_competition")
    reason_code_preserved = bool(decision.reason_code == "next_competition_ready_after_verified_collapse_regroup")

    adoption_view_ready = all((
        candidate_set.candidate_set_ready,
        adoption.adoption_ready,
        adoption.selector_adopted_ranking,
        adoption.adoption_scope == ADOPTION_SCOPE_SELECTOR_CANDIDATE_ORDER_ONLY,
        memory_bias_participated_in_ordering,
        decision_type_preserved,
        reason_code_preserved,
        not adoption.runtime_decision_changed,
        not adoption.decision_override_allowed,
        not adoption.guard_override_allowed,
        not adoption.runtime_execution_started,
    ))

    return RuntimeBiasSelectorAdoptionView(
        view_id=view_id,
        source_decision_id=decision.decision_id,
        source_decision_type=decision.decision_type,
        source_reason_code=decision.reason_code,
        candidate_set=candidate_set,
        weak_adoption=adoption,
        adopted_ordering=ordered_candidates,
        decision_type_preserved=decision_type_preserved,
        reason_code_preserved=reason_code_preserved,
        runtime_decision_changed=adoption.runtime_decision_changed,
        selector_adopted_ranking=adoption.selector_adopted_ranking,
        adoption_scope=adoption.adoption_scope,
        adoption_strength_within_cap=adoption_strength_within_cap,
        memory_bias_participated_in_ordering=memory_bias_participated_in_ordering,
        decision_override_allowed=adoption.decision_override_allowed,
        guard_override_allowed=adoption.guard_override_allowed,
        runtime_execution_started=adoption.runtime_execution_started,
        memory_write_performed=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
        adoption_view_ready=adoption_view_ready,
    )


__all__ = [
    "ADOPTION_SCOPE_SELECTOR_CANDIDATE_ORDER_ONLY",
    "RUNTIME_BIAS_SELECTOR_WEAK_ADOPTION_7_1_SOURCE_VERSION",
    "RUNTIME_BIAS_SELECTOR_WEAK_ADOPTION_7_1_VERSION",
    "RuntimeBiasSelectorAdoptionGuard",
    "RuntimeBiasSelectorAdoptionView",
    "RuntimeBiasSelectorCandidate",
    "RuntimeBiasSelectorCandidateSet",
    "RuntimeBiasSelectorWeakAdoption",
    "build_runtime_bias_selector_adoption_guard",
    "build_runtime_bias_selector_adoption_view",
    "build_runtime_bias_selector_candidate_set",
    "build_runtime_bias_selector_weak_adoption",
]
