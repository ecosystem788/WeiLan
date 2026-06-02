"""WeiLan runtime bias selector preview layer.

RUNTIME-BIAS-SELECTOR-PREVIEW-6.5 lets selector-side logic preview the
bias ranking view. It does not adopt ranking into RuntimeDecision selection,
does not override guards, and does not start runtime execution.
"""

from dataclasses import dataclass

from weilan.runtime.bias_ranking import RuntimeBiasRankedDecision

RUNTIME_BIAS_SELECTOR_PREVIEW_6_5_VERSION = "RUNTIME-BIAS-SELECTOR-PREVIEW-6.5"
RUNTIME_BIAS_SELECTOR_PREVIEW_6_5_SOURCE_VERSION = "RUNTIME-BIAS-RANKING-6.4"


@dataclass(frozen=True)
class RuntimeBiasSelectorPreviewGuard:
    """Guard for selector preview without selector adoption."""

    guard_id: str
    source_ranked_decision_id: str
    ranked_decision_ready: bool
    ranking_view_ready: bool
    ranking_view_attached: bool
    selector_can_read_ranking: bool = True
    selector_adopted_ranking: bool = False
    decision_type_preserved: bool = True
    reason_code_preserved: bool = True
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class RuntimeBiasSelectorPreview:
    """Selector-readable preview of the weak bias ranking view."""

    preview_id: str
    source_ranking_view_id: str
    preview_candidate_id: str
    preview_candidate_target: str
    preview_rank: float
    preview_mode: str = "selector_preview_only"
    selector_can_read_ranking: bool = True
    selector_adopted_ranking: bool = False
    preview_ready: bool = True


@dataclass(frozen=True)
class RuntimeBiasSelectorPreviewedDecision:
    """RuntimeBiasRankedDecision plus selector preview side channel."""

    previewed_decision_id: str
    source_ranked_decision: RuntimeBiasRankedDecision
    selector_preview: RuntimeBiasSelectorPreview
    selector_preview_attached: bool
    selector_adopted_ranking: bool = False
    decision_type_preserved: bool = True
    reason_code_preserved: bool = True
    decision_override_allowed: bool = False
    guard_override_allowed: bool = False
    runtime_execution_started: bool = False
    previewed_decision_ready: bool = True


def build_runtime_bias_selector_preview_guard(
    ranked_decision: RuntimeBiasRankedDecision,
    guard_id: str = "runtime_bias_selector_preview_6_5:guard",
) -> RuntimeBiasSelectorPreviewGuard:
    """Validate that ranking view can be previewed without adoption."""

    ranking_view = ranked_decision.ranking_view
    guard_passed = bool(
        ranked_decision.ranked_decision_ready
        and ranking_view.ranking_view_ready
        and ranked_decision.ranking_view_attached
        and ranked_decision.decision_type_preserved
        and ranked_decision.reason_code_preserved
        and not ranked_decision.decision_override_allowed
        and not ranked_decision.guard_override_allowed
        and not ranked_decision.runtime_execution_started
    )
    return RuntimeBiasSelectorPreviewGuard(
        guard_id=guard_id,
        source_ranked_decision_id=ranked_decision.ranked_decision_id,
        ranked_decision_ready=ranked_decision.ranked_decision_ready,
        ranking_view_ready=ranking_view.ranking_view_ready,
        ranking_view_attached=ranked_decision.ranking_view_attached,
        selector_can_read_ranking=True,
        selector_adopted_ranking=False,
        decision_type_preserved=True,
        reason_code_preserved=True,
        decision_override_allowed=False,
        guard_override_allowed=False,
        runtime_execution_started=False,
        guard_passed=guard_passed,
    )


def build_runtime_bias_selector_preview(
    ranked_decision: RuntimeBiasRankedDecision,
    guard: RuntimeBiasSelectorPreviewGuard,
    preview_id: str = "runtime_bias_selector_preview_6_5:preview",
) -> RuntimeBiasSelectorPreview:
    """Build selector-readable preview from the top ranking candidate."""

    ranking_view = ranked_decision.ranking_view
    top_candidate = ranking_view.candidates[0] if ranking_view.candidates else None
    return RuntimeBiasSelectorPreview(
        preview_id=preview_id,
        source_ranking_view_id=ranking_view.ranking_view_id,
        preview_candidate_id=top_candidate.candidate_id if top_candidate else "",
        preview_candidate_target=top_candidate.candidate_target if top_candidate else "",
        preview_rank=top_candidate.final_rank if top_candidate else 0.0,
        preview_mode="selector_preview_only",
        selector_can_read_ranking=True,
        selector_adopted_ranking=False,
        preview_ready=bool(guard.guard_passed and top_candidate and top_candidate.candidate_ready),
    )


def build_runtime_bias_selector_previewed_decision(
    ranked_decision: RuntimeBiasRankedDecision,
    selector_preview: RuntimeBiasSelectorPreview,
    previewed_decision_id: str = "runtime_bias_selector_preview_6_5:previewed_decision",
) -> RuntimeBiasSelectorPreviewedDecision:
    """Attach selector preview beside ranked decision without adoption."""

    selector_preview_attached = bool(selector_preview.preview_ready)
    previewed_decision_ready = bool(
        ranked_decision.ranked_decision_ready
        and selector_preview_attached
        and selector_preview.selector_can_read_ranking
        and not selector_preview.selector_adopted_ranking
        and ranked_decision.decision_type_preserved
        and ranked_decision.reason_code_preserved
    )
    return RuntimeBiasSelectorPreviewedDecision(
        previewed_decision_id=previewed_decision_id,
        source_ranked_decision=ranked_decision,
        selector_preview=selector_preview,
        selector_preview_attached=selector_preview_attached,
        selector_adopted_ranking=False,
        decision_type_preserved=True,
        reason_code_preserved=True,
        decision_override_allowed=False,
        guard_override_allowed=False,
        runtime_execution_started=False,
        previewed_decision_ready=previewed_decision_ready,
    )


__all__ = [
    "RUNTIME_BIAS_SELECTOR_PREVIEW_6_5_SOURCE_VERSION",
    "RUNTIME_BIAS_SELECTOR_PREVIEW_6_5_VERSION",
    "RuntimeBiasSelectorPreview",
    "RuntimeBiasSelectorPreviewGuard",
    "RuntimeBiasSelectorPreviewedDecision",
    "build_runtime_bias_selector_preview",
    "build_runtime_bias_selector_preview_guard",
    "build_runtime_bias_selector_previewed_decision",
]
