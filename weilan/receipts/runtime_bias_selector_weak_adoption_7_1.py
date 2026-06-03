"""Receipt for RUNTIME-BIAS-SELECTOR-WEAK-ADOPTION-7.1."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.runtime_bias_handoff_continuity_7_0 import (
    build_runtime_bias_handoff_continuity_7_0_sample,
)
from weilan.runtime.bias_selector_adoption import (
    ADOPTION_SCOPE_SELECTOR_CANDIDATE_ORDER_ONLY,
    RUNTIME_BIAS_SELECTOR_WEAK_ADOPTION_7_1_SOURCE_VERSION,
    RUNTIME_BIAS_SELECTOR_WEAK_ADOPTION_7_1_VERSION,
    build_runtime_bias_selector_adoption_guard,
    build_runtime_bias_selector_adoption_view,
    build_runtime_bias_selector_candidate_set,
    build_runtime_bias_selector_weak_adoption,
)


@dataclass(frozen=True)
class RuntimeBiasSelectorWeakAdoption71Receipt:
    current_version: str
    source_version: str
    source_runtime_bias_handoff_continuity_7_0_ready: bool
    real_handoff_continuity_preserved: bool
    minimal_sample_used: bool
    selector_preview_ready: bool
    selector_can_read_ranking: bool
    selector_adopted_ranking: bool
    adoption_scope: str
    adoption_strength: float
    adoption_cap: float
    adoption_strength_within_cap: bool
    baseline_candidate_ready: bool
    memory_bias_candidate_ready: bool
    candidate_set_ready: bool
    candidate_count: int
    adopted_candidate_id: str
    adopted_ranking_view_ready: bool
    memory_bias_participated_in_ordering: bool
    decision_type_preserved: bool
    reason_code_preserved: bool
    runtime_decision_changed: bool
    decision_override_allowed: bool
    guard_override_allowed: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    runtime_bias_selector_weak_adoption_7_1_ready: bool
    close_mode: str


def build_runtime_bias_selector_weak_adoption_7_1_sample() -> Dict[str, object]:
    """Build the real 7.1 selector weak adoption object bundle."""

    sample = build_runtime_bias_handoff_continuity_7_0_sample()
    decision = sample["runtime_decision"]
    previewed_decision = sample["runtime_bias_previewed_decision"]
    continuity_view = sample["runtime_bias_handoff_continuity_view"]

    candidate_set = build_runtime_bias_selector_candidate_set(
        decision=decision,
        continuity_view=continuity_view,
        candidate_set_id="runtime_bias_selector_weak_adoption_7_1:candidate_set",
    )
    adoption_guard = build_runtime_bias_selector_adoption_guard(
        continuity_view=continuity_view,
        previewed_decision=previewed_decision,
        candidate_set=candidate_set,
        guard_id="runtime_bias_selector_weak_adoption_7_1:guard",
    )
    weak_adoption = build_runtime_bias_selector_weak_adoption(
        candidate_set=candidate_set,
        guard=adoption_guard,
        adoption_id="runtime_bias_selector_weak_adoption_7_1:adoption",
    )
    adoption_view = build_runtime_bias_selector_adoption_view(
        decision=decision,
        candidate_set=candidate_set,
        adoption=weak_adoption,
        view_id="runtime_bias_selector_weak_adoption_7_1:view",
    )

    sample.update({
        "runtime_bias_selector_candidate_set": candidate_set,
        "runtime_bias_selector_adoption_guard": adoption_guard,
        "runtime_bias_selector_weak_adoption": weak_adoption,
        "runtime_bias_selector_adoption_view": adoption_view,
    })
    return sample


def generate_runtime_bias_selector_weak_adoption_7_1_receipt() -> Dict[str, object]:
    """Generate the RUNTIME-BIAS-SELECTOR-WEAK-ADOPTION-7.1 receipt."""

    sample = build_runtime_bias_selector_weak_adoption_7_1_sample()
    lineage = sample["lineage"]
    previewed_decision = sample["runtime_bias_previewed_decision"]
    continuity_guard = sample["runtime_bias_handoff_continuity_guard"]
    continuity_view = sample["runtime_bias_handoff_continuity_view"]
    candidate_set = sample["runtime_bias_selector_candidate_set"]
    weak_adoption = sample["runtime_bias_selector_weak_adoption"]
    adoption_view = sample["runtime_bias_selector_adoption_view"]

    source_runtime_bias_handoff_continuity_7_0_ready = bool(
        continuity_guard.guard_passed
        and continuity_view.continuity_ready
        and continuity_guard.real_handoff_envelope_loaded
        and not continuity_guard.minimal_sample_used
    )

    real_handoff_continuity_preserved = bool(
        continuity_guard.real_handoff_envelope_loaded
        and continuity_view.continuity_ready
        and continuity_view.source_runtime_decision_id_preserved
        and continuity_view.payload_ref_only_preserved
    )
    minimal_sample_used = continuity_guard.minimal_sample_used
    selector_preview_ready = previewed_decision.selector_preview.preview_ready
    selector_can_read_ranking = previewed_decision.selector_preview.selector_can_read_ranking
    adoption_strength = weak_adoption.adoption_strength
    adoption_cap = weak_adoption.adoption_cap
    adoption_strength_within_cap = bool(
        adoption_cap == lineage.bias_cap
        and 0.0 < adoption_strength <= adoption_cap
    )

    ready = all((
        source_runtime_bias_handoff_continuity_7_0_ready,
        real_handoff_continuity_preserved,
        not minimal_sample_used,
        selector_preview_ready,
        selector_can_read_ranking,
        weak_adoption.selector_adopted_ranking,
        weak_adoption.adoption_scope == ADOPTION_SCOPE_SELECTOR_CANDIDATE_ORDER_ONLY,
        adoption_strength_within_cap,
        candidate_set.baseline_candidate.candidate_ready,
        candidate_set.memory_bias_candidate.candidate_ready,
        candidate_set.candidate_set_ready,
        candidate_set.candidate_count == 2,
        adoption_view.adoption_view_ready,
        adoption_view.memory_bias_participated_in_ordering,
        adoption_view.decision_type_preserved,
        adoption_view.reason_code_preserved,
        not adoption_view.runtime_decision_changed,
        not adoption_view.decision_override_allowed,
        not adoption_view.guard_override_allowed,
        not adoption_view.runtime_execution_started,
        not adoption_view.memory_write_performed,
        not adoption_view.output_created,
        not adoption_view.corpus_loaded,
        not adoption_view.vector_connected,
        not adoption_view.frontend_started,
    ))

    return asdict(RuntimeBiasSelectorWeakAdoption71Receipt(
        current_version=RUNTIME_BIAS_SELECTOR_WEAK_ADOPTION_7_1_VERSION,
        source_version=RUNTIME_BIAS_SELECTOR_WEAK_ADOPTION_7_1_SOURCE_VERSION,
        source_runtime_bias_handoff_continuity_7_0_ready=source_runtime_bias_handoff_continuity_7_0_ready,
        real_handoff_continuity_preserved=real_handoff_continuity_preserved,
        minimal_sample_used=minimal_sample_used,
        selector_preview_ready=selector_preview_ready,
        selector_can_read_ranking=selector_can_read_ranking,
        selector_adopted_ranking=weak_adoption.selector_adopted_ranking,
        adoption_scope=weak_adoption.adoption_scope,
        adoption_strength=adoption_strength,
        adoption_cap=adoption_cap,
        adoption_strength_within_cap=adoption_strength_within_cap,
        baseline_candidate_ready=candidate_set.baseline_candidate.candidate_ready,
        memory_bias_candidate_ready=candidate_set.memory_bias_candidate.candidate_ready,
        candidate_set_ready=candidate_set.candidate_set_ready,
        candidate_count=candidate_set.candidate_count,
        adopted_candidate_id=weak_adoption.adopted_candidate_id,
        adopted_ranking_view_ready=adoption_view.adoption_view_ready,
        memory_bias_participated_in_ordering=adoption_view.memory_bias_participated_in_ordering,
        decision_type_preserved=adoption_view.decision_type_preserved,
        reason_code_preserved=adoption_view.reason_code_preserved,
        runtime_decision_changed=adoption_view.runtime_decision_changed,
        decision_override_allowed=adoption_view.decision_override_allowed,
        guard_override_allowed=adoption_view.guard_override_allowed,
        runtime_execution_started=adoption_view.runtime_execution_started,
        memory_write_performed=adoption_view.memory_write_performed,
        output_created=adoption_view.output_created,
        corpus_loaded=adoption_view.corpus_loaded,
        vector_connected=adoption_view.vector_connected,
        frontend_started=adoption_view.frontend_started,
        runtime_bias_selector_weak_adoption_7_1_ready=ready,
        close_mode="selector_weak_adoption_candidate_order_only_no_decision_override",
    ))


def main() -> None:
    receipt = generate_runtime_bias_selector_weak_adoption_7_1_receipt()
    print("=" * 60)
    print("=== RUNTIME BIAS SELECTOR WEAK ADOPTION 7.1 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["runtime_bias_selector_weak_adoption_7_1_ready"]:
        print("RUNTIME-BIAS-SELECTOR-WEAK-ADOPTION-7.1 PASSED")
    else:
        print("RUNTIME-BIAS-SELECTOR-WEAK-ADOPTION-7.1 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
