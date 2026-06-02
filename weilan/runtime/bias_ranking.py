"""WeiLan runtime bias ranking view layer.

RUNTIME-BIAS-RANKING-6.4 turns a weak priority hint into a candidate ranking
view. It preserves RuntimeDecision type and reason code, does not override
guards, and does not start runtime execution.
"""

from dataclasses import dataclass
from typing import Tuple

from weilan.runtime.bias_priority import RuntimeBiasPrioritizedDecision

RUNTIME_BIAS_RANKING_6_4_VERSION = "RUNTIME-BIAS-RANKING-6.4"
RUNTIME_BIAS_RANKING_6_4_SOURCE_VERSION = "RUNTIME-BIAS-PRIORITY-6.3"


@dataclass(frozen=True)
class RuntimeBiasRankingGuard:
    """Guard for building ranking view without final decision mutation."""

    guard_id: str
    source_prioritized_decision_id: str
    prioritized_decision_ready: bool
    priority_hint_ready: bool
    priority_hint_attached: bool
    decision_type_preserved: bool = True
    reason_code_preserved: bool = True
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasRankingCandidate:
    """Single candidate inside the weak bias ranking view."""

    candidate_id: str
    source_priority_hint_id: str
    candidate_target: str
    base_rank: float
    bias_shift: float
    final_rank: float
    ranking_mode: str = "weak_bias_ranking_view_only"
    candidate_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasRankingView:
    """Candidate ranking view derived from weak priority hint."""

    ranking_view_id: str
    source_prioritized_decision_id: str
    candidates: Tuple[RuntimeBiasRankingCandidate, ...]
    top_candidate_id: str
    ranking_view_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasRankedDecision:
    """RuntimeBiasPrioritizedDecision plus candidate ranking view."""

    ranked_decision_id: str
    source_prioritized_decision: RuntimeBiasPrioritizedDecision
    ranking_view: RuntimeBiasRankingView
    ranking_view_attached: bool
    decision_type_preserved: bool = True
    reason_code_preserved: bool = True
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    ranked_decision_ready: bool = True


def build_runtime_bias_ranking_guard(
    prioritized_decision: RuntimeBiasPrioritizedDecision,
    guard_id: str = "runtime_bias_ranking_6_4:guard",
) -> RuntimeBiasRankingGuard:
    """Validate that priority hint can enter ranking view only."""

    priority_hint = prioritized_decision.priority_hint
    guard_passed = bool(
        prioritized_decision.prioritized_decision_ready
        and priority_hint.hint_ready
        and prioritized_decision.priority_hint_attached
        and prioritized_decision.decision_type_preserved
        and prioritized_decision.reason_code_preserved
        and not prioritized_decision.decision_override_allowed
        and not prioritized_decision.guard_override_allowed
        and not prioritized_decision.runtime_execution_started
    )
    return RuntimeBiasRankingGuard(
        guard_id=guard_id,
        source_prioritized_decision_id=prioritized_decision.prioritized_decision_id,
        prioritized_decision_ready=prioritized_decision.prioritized_decision_ready,
        priority_hint_ready=priority_hint.hint_ready,
        priority_hint_attached=prioritized_decision.priority_hint_attached,
        decision_type_preserved=True,
        reason_code_preserved=True,
        decision_override_allowed=False,
        guard_override_allowed=False,
        runtime_execution_started=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_ranking_candidate(
    prioritized_decision: RuntimeBiasPrioritizedDecision,
    guard: RuntimeBiasRankingGuard,
    candidate_id: str = "runtime_bias_ranking_6_4:candidate:0",
) -> RuntimeBiasRankingCandidate:
    """Build one weak ranking candidate from the priority hint."""

    priority_hint = prioritized_decision.priority_hint
    base_rank = 1.0
    bias_shift = priority_hint.priority_strength
    final_rank = base_rank + bias_shift
    return RuntimeBiasRankingCandidate(
        candidate_id=candidate_id,
        source_priority_hint_id=priority_hint.hint_id,
        candidate_target=priority_hint.priority_target,
        base_rank=base_rank,
        bias_shift=bias_shift,
        final_rank=final_rank,
        ranking_mode="weak_bias_ranking_view_only",
        candidate_ready=guard.guard_passed,
    )


def build_runtime_bias_ranking_view(
    prioritized_decision: RuntimeBiasPrioritizedDecision,
    candidate: RuntimeBiasRankingCandidate,
    ranking_view_id: str = "runtime_bias_ranking_6_4:ranking_view",
) -> RuntimeBiasRankingView:
    """Build candidate ranking view from the weak ranking candidate."""

    candidates = (candidate,)
    top_candidate_id = candidate.candidate_id if candidate.candidate_ready else ""
    ranking_view_ready = bool(candidate.candidate_ready and top_candidate_id)
    return RuntimeBiasRankingView(
        ranking_view_id=ranking_view_id,
        source_prioritized_decision_id=prioritized_decision.prioritized_decision_id,
        candidates=candidates,
        top_candidate_id=top_candidate_id,
        ranking_view_ready=ranking_view_ready,
    )


def build_runtime_bias_ranked_decision(
    prioritized_decision: RuntimeBiasPrioritizedDecision,
    ranking_view: RuntimeBiasRankingView,
    ranked_decision_id: str = "runtime_bias_ranking_6_4:ranked_decision",
) -> RuntimeBiasRankedDecision:
    """Attach ranking view beside prioritized decision without decision mutation."""

    ranking_view_attached = bool(ranking_view.ranking_view_ready)
    ranked_decision_ready = bool(
        prioritized_decision.prioritized_decision_ready
        and ranking_view_attached
        and prioritized_decision.decision_type_preserved
        and prioritized_decision.reason_code_preserved
    )
    return RuntimeBiasRankedDecision(
        ranked_decision_id=ranked_decision_id,
        source_prioritized_decision=prioritized_decision,
        ranking_view=ranking_view,
        ranking_view_attached=ranking_view_attached,
        decision_type_preserved=True,
        reason_code_preserved=True,
        decision_override_allowed=False,
        guard_override_allowed=False,
        runtime_execution_started=False,
        ranked_decision_ready=ranked_decision_ready,
    )


__all__ = [
    "RUNTIME_BIAS_RANKING_6_4_SOURCE_VERSION",
    "RUNTIME_BIAS_RANKING_6_4_VERSION",
    "RuntimeBiasRankedDecision",
    "RuntimeBiasRankingCandidate",
    "RuntimeBiasRankingGuard",
    "RuntimeBiasRankingView",
    "build_runtime_bias_ranked_decision",
    "build_runtime_bias_ranking_candidate",
    "build_runtime_bias_ranking_guard",
    "build_runtime_bias_ranking_view",
]
