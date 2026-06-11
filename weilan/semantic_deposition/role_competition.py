"""Semantic role candidate competition for 20.4d."""

from dataclasses import dataclass
from typing import Dict, Tuple

from weilan.kernel.state import KernelState, KernelStepConfig, KernelStepInput
from weilan.kernel.step import run_kernel_step
from weilan.semantic_deposition.role_candidate import (
    SemanticRoleCandidateCarrier,
    candidate_by_key,
    role_candidate_to_kernel_carrier,
)


@dataclass(frozen=True)
class SemanticRoleCompetitionResult:
    """Competition output for semantic role candidates."""

    competition_id: str
    candidates: Tuple[SemanticRoleCandidateCarrier, ...]
    winner_candidate_key: str
    winner_role_type: str
    winner_q: float
    second_candidate_key: str
    second_q: float
    winner_margin_top2: float
    winner_margin_avg: float
    ranked_candidate_keys: Tuple[str, ...]
    candidate_count: int
    candidate_count_gte_2: bool
    unknown_or_defer_candidate_present: bool
    winner_selected_by_competition: bool
    rules_directly_decide_semantic_edge: bool
    semantic_role_candidate_competition_completed: bool
    q_conservation_verified: bool
    stable_semantic_memory_created: bool


def run_semantic_role_candidate_competition(
    *,
    competition_id: str,
    candidates: Tuple[SemanticRoleCandidateCarrier, ...],
) -> SemanticRoleCompetitionResult:
    """Run a kernel competition over role candidate carriers."""

    carrier_map = {
        candidate.candidate_key: role_candidate_to_kernel_carrier(candidate)
        for candidate in candidates
    }
    state = KernelState(
        state_id=f"{competition_id}:kernel_state",
        step_index=0,
        carriers=carrier_map,
        total_q=1.0,
    )
    result = run_kernel_step(
        KernelStepInput(
            state=state,
            config=KernelStepConfig(
                allow_collapse_apply=False,
                max_transfer_rate=0.10,
                pressure_growth_rate=0.20,
            ),
        )
    )
    q_after: Dict[str, float] = {
        key: carrier.q
        for key, carrier in result.post_state.carriers.items()
        if carrier.active
    }
    ranked = tuple(key for key, _ in sorted(q_after.items(), key=lambda item: item[1], reverse=True))
    winner_key = ranked[0] if ranked else ""
    second_key = ranked[1] if len(ranked) > 1 else ""
    winner_q = q_after.get(winner_key, 0.0)
    second_q = q_after.get(second_key, 0.0)
    mean_q = sum(q_after.values()) / len(q_after) if q_after else 0.0
    candidates_by_key = candidate_by_key(candidates)
    winner = candidates_by_key.get(winner_key)
    unknown_present = any(candidate.role_type == "unknown_or_defer" for candidate in candidates)
    rules_directly_decide_semantic_edge = any(
        candidate.rule_directly_decided_semantic_edge for candidate in candidates
    )
    candidate_count = len(candidates)
    completed = bool(
        candidate_count >= 2
        and unknown_present
        and winner
        and result.guard_summary.q_conserved
        and not rules_directly_decide_semantic_edge
    )
    return SemanticRoleCompetitionResult(
        competition_id=competition_id,
        candidates=candidates,
        winner_candidate_key=winner_key,
        winner_role_type=winner.role_type if winner else "",
        winner_q=winner_q,
        second_candidate_key=second_key,
        second_q=second_q,
        winner_margin_top2=winner_q - second_q,
        winner_margin_avg=winner_q - mean_q,
        ranked_candidate_keys=ranked,
        candidate_count=candidate_count,
        candidate_count_gte_2=candidate_count >= 2,
        unknown_or_defer_candidate_present=unknown_present,
        winner_selected_by_competition=bool(winner_key),
        rules_directly_decide_semantic_edge=rules_directly_decide_semantic_edge,
        semantic_role_candidate_competition_completed=completed,
        q_conservation_verified=result.guard_summary.q_conserved,
        stable_semantic_memory_created=False,
    )


__all__ = [
    "SemanticRoleCompetitionResult",
    "run_semantic_role_candidate_competition",
]
