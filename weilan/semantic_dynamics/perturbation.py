"""SEMANTIC-DYNAMICS-1.9: regroup perturbation and difference injection.

This module injects a small controlled difference into a copied regroup candidate
q distribution. It does not mutate the source regroup candidate set, does not
select a holder, does not commit competition, and does not write back into
semantic memory.
"""

from dataclasses import dataclass, replace
from typing import Dict, Tuple

from weilan.semantic_dynamics.regroup_candidate import (
    SemanticRegroupCandidate,
    SemanticRegroupCandidateSet,
)


CURRENT_PERTURBATION_VERSION = "SEMANTIC-DYNAMICS-1.9"
PERTURBATION_MODE = "regroup_candidate_difference_injection"
DEFAULT_PERTURBATION_STRENGTH = 0.05
Q_CONSERVATION_TOLERANCE = 1e-9


@dataclass
class SemanticRegroupPerturbation:
    """Receipt for a controlled regroup-candidate difference injection."""

    perturbation_key: str
    source_apply_result_key: str
    source_regroup_candidate_count: int
    target_candidate_key: str
    perturbation_strength: float
    applied_perturbation_strength: float
    perturbation_mode: str
    pre_q_distribution: Dict[str, float]
    post_q_distribution: Dict[str, float]
    pre_total_q: float
    post_total_q: float
    q_conserved: bool
    difference_injected: bool
    source_regroup_candidates_not_mutated: bool
    real_competition_not_started: bool
    new_holder_not_selected: bool
    semantic_memory_not_mutated: bool


@dataclass
class SemanticPerturbedRegroupCandidateSet:
    """Copied regroup candidates after controlled q perturbation."""

    source_apply_result_key: str
    source_perturbation_key: str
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
    candidates: Tuple[SemanticRegroupCandidate, ...]


def _stable_q_distribution(
    regroup_candidates: SemanticRegroupCandidateSet,
) -> Dict[str, float]:
    return {
        key: max(float(regroup_candidates.regroup_candidate_q_distribution[key]), 0.0)
        for key in sorted(regroup_candidates.regroup_candidate_q_distribution.keys())
    }


def _dominant_candidate_key(q_distribution: Dict[str, float]) -> str:
    if not q_distribution:
        return ""
    return max(q_distribution.keys(), key=lambda key: (q_distribution[key], key))


def _renormalize_to_total(
    q_distribution: Dict[str, float],
    target_total_q: float,
) -> Dict[str, float]:
    current_total = sum(q_distribution.values())
    if current_total <= 0.0 or target_total_q <= 0.0:
        return dict(q_distribution)
    scale = target_total_q / current_total
    return {key: value * scale for key, value in q_distribution.items()}


def build_semantic_regroup_perturbation(
    regroup_candidates: SemanticRegroupCandidateSet,
    perturbation_strength: float = DEFAULT_PERTURBATION_STRENGTH,
    target_candidate_key: str = "",
) -> SemanticRegroupPerturbation:
    """Build a perturbation receipt without mutating regroup candidates."""

    pre_distribution = _stable_q_distribution(regroup_candidates)
    pre_total_q = sum(pre_distribution.values())
    target_key = target_candidate_key or _dominant_candidate_key(pre_distribution)
    other_keys = tuple(key for key in pre_distribution.keys() if key != target_key)
    donor_total = sum(pre_distribution[key] for key in other_keys)
    requested_strength = max(float(perturbation_strength), 0.0)
    applied_strength = min(requested_strength, donor_total)
    difference_injected = bool(target_key and other_keys and applied_strength > 0.0)

    if not difference_injected:
        post_distribution = dict(pre_distribution)
        applied_strength = 0.0
    else:
        post_distribution = dict(pre_distribution)
        post_distribution[target_key] = post_distribution[target_key] + applied_strength
        for donor_key in other_keys:
            donor_q = pre_distribution[donor_key]
            donor_share = donor_q / donor_total if donor_total > 0.0 else 0.0
            post_distribution[donor_key] = max(
                post_distribution[donor_key] - applied_strength * donor_share,
                0.0,
            )
        post_distribution = _renormalize_to_total(post_distribution, pre_total_q)

    post_total_q = sum(post_distribution.values())
    return SemanticRegroupPerturbation(
        perturbation_key=(
            f"semantic_regroup_perturbation:{regroup_candidates.source_apply_result_key}:{target_key}"
        ),
        source_apply_result_key=regroup_candidates.source_apply_result_key,
        source_regroup_candidate_count=regroup_candidates.regroup_candidate_count,
        target_candidate_key=target_key,
        perturbation_strength=requested_strength,
        applied_perturbation_strength=applied_strength,
        perturbation_mode=PERTURBATION_MODE,
        pre_q_distribution=pre_distribution,
        post_q_distribution=post_distribution,
        pre_total_q=pre_total_q,
        post_total_q=post_total_q,
        q_conserved=abs(post_total_q - pre_total_q) <= Q_CONSERVATION_TOLERANCE,
        difference_injected=difference_injected,
        source_regroup_candidates_not_mutated=True,
        real_competition_not_started=True,
        new_holder_not_selected=True,
        semantic_memory_not_mutated=True,
    )


def apply_semantic_regroup_perturbation(
    regroup_candidates: SemanticRegroupCandidateSet,
    perturbation: SemanticRegroupPerturbation,
) -> SemanticPerturbedRegroupCandidateSet:
    """Return a copied perturbed regroup candidate set."""

    post_distribution = dict(perturbation.post_q_distribution)
    perturbed_candidates = tuple(
        replace(
            candidate,
            regroup_q_seed=post_distribution.get(candidate.candidate_key, candidate.regroup_q_seed),
        )
        for candidate in regroup_candidates.candidates
    )
    candidate_keys = tuple(candidate.candidate_key for candidate in perturbed_candidates)
    total_q = sum(post_distribution.values())
    return SemanticPerturbedRegroupCandidateSet(
        source_apply_result_key=regroup_candidates.source_apply_result_key,
        source_perturbation_key=perturbation.perturbation_key,
        regroup_candidate_count=len(perturbed_candidates),
        regroup_candidate_total_q=total_q,
        regroup_q_conserved=abs(total_q - regroup_candidates.regroup_candidate_total_q) <= Q_CONSERVATION_TOLERANCE,
        regroup_candidate_keys=candidate_keys,
        regroup_candidate_q_distribution=post_distribution,
        candidate_identity_mode=regroup_candidates.candidate_identity_mode,
        identity_reset_scope=regroup_candidates.identity_reset_scope,
        old_holder_active_identity_continues=regroup_candidates.old_holder_active_identity_continues,
        stable_semantic_memory_preserved=regroup_candidates.stable_semantic_memory_preserved,
        source_carrier_lineage_only=regroup_candidates.source_carrier_lineage_only,
        next_competition_required=True,
        real_competition_not_started=True,
        new_holder_not_selected=True,
        semantic_memory_not_mutated=True,
        candidates=perturbed_candidates,
    )


__all__ = [
    "CURRENT_PERTURBATION_VERSION",
    "DEFAULT_PERTURBATION_STRENGTH",
    "PERTURBATION_MODE",
    "Q_CONSERVATION_TOLERANCE",
    "SemanticPerturbedRegroupCandidateSet",
    "SemanticRegroupPerturbation",
    "apply_semantic_regroup_perturbation",
    "build_semantic_regroup_perturbation",
]
