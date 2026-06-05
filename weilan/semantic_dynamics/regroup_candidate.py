"""SEMANTIC-DYNAMICS-1.7: semantic regroup candidate schema.

This module builds regroup candidates from a collapsed semantic overlay. Regroup
candidates are new competition-entry slots; source carriers are lineage only.
It does not select a new holder, does not start real competition, and does not
write back into semantic memory.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

from weilan.semantic_dynamics.carrier import SemanticCarrier, SemanticDynamicsOverlay
from weilan.semantic_dynamics.collapse_apply import SemanticCollapseApplyResult


CURRENT_REGROUP_CANDIDATE_VERSION = "SEMANTIC-DYNAMICS-1.7"
REGROUP_CANDIDATE_IDENTITY_MODE = "new_regroup_candidate_slot"


@dataclass
class SemanticRegroupCandidate:
    """Candidate slot for post-collapse semantic regroup."""

    candidate_key: str
    source_apply_result_key: str
    source_carrier_key: str
    source_q: float
    regroup_q_seed: float
    candidate_identity_mode: str
    identity_reset_scope: str
    old_holder_active_identity_continues: bool
    stable_semantic_memory_preserved: bool
    lineage_preserved: bool
    source_carrier_lineage_only: bool
    next_competition_required: bool
    real_competition_not_started: bool
    new_holder_not_selected: bool
    semantic_memory_not_mutated: bool


@dataclass
class SemanticRegroupCandidateSet:
    """Read-only set of regroup candidates for the next competition cycle."""

    source_apply_result_key: str
    regroup_candidate_count: int
    regroup_candidate_total_q: float
    regroup_q_conserved: bool
    regroup_candidate_keys: Tuple[str, ...]
    regroup_candidate_q_distribution: Dict[str, float]
    candidate_identity_mode: str
    identity_reset_scope: str
    old_holder_active_identity_continues: bool
    stable_semantic_memory_preserved: bool
    source_carrier_lineage_only: bool
    next_competition_required: bool
    real_competition_not_started: bool
    new_holder_not_selected: bool
    semantic_memory_not_mutated: bool
    regroup_blocked_by_collapse_apply: bool
    regroup_contract_valid: bool
    candidates: Tuple[SemanticRegroupCandidate, ...]


def _candidate_key(index: int, source_carrier_key: str) -> str:
    return f"semantic_regroup_candidate:{index}:{source_carrier_key}"


def build_semantic_regroup_candidates(
    collapsed_overlay: SemanticDynamicsOverlay,
    collapse_apply_result: SemanticCollapseApplyResult,
) -> SemanticRegroupCandidateSet:
    """Build read-only regroup candidates from a collapsed overlay."""

    regroup_contract_valid = bool(
        collapse_apply_result.real_overlay_collapsed
        and collapse_apply_result.q_conserved_after_apply
        and collapse_apply_result.dominance_reduced
        and collapse_apply_result.entropy_increased
        and not collapse_apply_result.old_holder_active_identity_continues
        and collapse_apply_result.stable_semantic_memory_preserved
    )
    if not regroup_contract_valid:
        return SemanticRegroupCandidateSet(
            source_apply_result_key=collapse_apply_result.apply_result_key,
            regroup_candidate_count=0,
            regroup_candidate_total_q=0.0,
            regroup_q_conserved=False,
            regroup_candidate_keys=(),
            regroup_candidate_q_distribution={},
            candidate_identity_mode=REGROUP_CANDIDATE_IDENTITY_MODE,
            identity_reset_scope=collapse_apply_result.identity_reset_scope,
            old_holder_active_identity_continues=collapse_apply_result.old_holder_active_identity_continues,
            stable_semantic_memory_preserved=collapse_apply_result.stable_semantic_memory_preserved,
            source_carrier_lineage_only=True,
            next_competition_required=False,
            real_competition_not_started=True,
            new_holder_not_selected=True,
            semantic_memory_not_mutated=True,
            regroup_blocked_by_collapse_apply=True,
            regroup_contract_valid=False,
            candidates=(),
        )

    candidates = []
    for index, carrier_key in enumerate(sorted(collapsed_overlay.carriers.keys())):
        carrier: SemanticCarrier = collapsed_overlay.carriers[carrier_key]
        source_q = max(float(carrier.q), 0.0)
        if source_q <= 0.0:
            continue
        candidates.append(
            SemanticRegroupCandidate(
                candidate_key=_candidate_key(index, carrier_key),
                source_apply_result_key=collapse_apply_result.apply_result_key,
                source_carrier_key=carrier_key,
                source_q=source_q,
                regroup_q_seed=source_q,
                candidate_identity_mode=REGROUP_CANDIDATE_IDENTITY_MODE,
                identity_reset_scope=collapse_apply_result.identity_reset_scope,
                old_holder_active_identity_continues=collapse_apply_result.old_holder_active_identity_continues,
                stable_semantic_memory_preserved=collapse_apply_result.stable_semantic_memory_preserved,
                lineage_preserved=bool(carrier.source_semantic_keys or carrier.source_prestate_keys),
                source_carrier_lineage_only=True,
                next_competition_required=True,
                real_competition_not_started=True,
                new_holder_not_selected=True,
                semantic_memory_not_mutated=True,
            )
        )

    candidate_tuple = tuple(candidates)
    q_distribution = {
        candidate.candidate_key: candidate.regroup_q_seed
        for candidate in candidate_tuple
    }
    total_q = sum(q_distribution.values())
    return SemanticRegroupCandidateSet(
        source_apply_result_key=collapse_apply_result.apply_result_key,
        regroup_candidate_count=len(candidate_tuple),
        regroup_candidate_total_q=total_q,
        regroup_q_conserved=abs(total_q - collapse_apply_result.post_total_q) <= 1e-9,
        regroup_candidate_keys=tuple(candidate.candidate_key for candidate in candidate_tuple),
        regroup_candidate_q_distribution=q_distribution,
        candidate_identity_mode=REGROUP_CANDIDATE_IDENTITY_MODE,
        identity_reset_scope=collapse_apply_result.identity_reset_scope,
        old_holder_active_identity_continues=collapse_apply_result.old_holder_active_identity_continues,
        stable_semantic_memory_preserved=collapse_apply_result.stable_semantic_memory_preserved,
        source_carrier_lineage_only=True,
        next_competition_required=True,
        real_competition_not_started=True,
        new_holder_not_selected=True,
        semantic_memory_not_mutated=True,
        regroup_blocked_by_collapse_apply=False,
        regroup_contract_valid=True,
        candidates=candidate_tuple,
    )


__all__ = [
    "CURRENT_REGROUP_CANDIDATE_VERSION",
    "REGROUP_CANDIDATE_IDENTITY_MODE",
    "SemanticRegroupCandidate",
    "SemanticRegroupCandidateSet",
    "build_semantic_regroup_candidates",
]
