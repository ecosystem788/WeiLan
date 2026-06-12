"""Embedding-weighted neighbor voting (M2 evidence channel).

Soft recurrence: sentences similar to the current one vote for the content
tuples they themselves settled on. Vote weight is squared positive cosine
(sharpens locality); per-candidate support is the voted fraction of total
similarity mass, scaled into a declared cap.

Label-free by construction: inputs are raw texts, the system's own past
winner tuples, and sentence vectors. M2a measured both faces of this signal:
in type slots neighbors vote correctly; in role slots reversal neighbors are
0.94-0.97 similar with opposite meaning — votes there are honestly toxic.
The cap is therefore a swept exam variable, not a tuned constant.
"""

from dataclasses import dataclass
from typing import Dict, Sequence, Tuple

from weilan.language_ingress.embedding_provider import (
    SentenceEmbeddingProvider,
    cosine,
)
from weilan.language_ingress.role_rules import RoleCandidate
from weilan.semantic_competition.recurrence import ContentKey, candidate_content_key

NEIGHBOR_VOTING_VERSION = "neighbor_voting_m2.v1"


@dataclass(frozen=True)
class WinnerMemoryEntry:
    """One past sentence and the content tuples it settled on."""

    text: str
    winner_keys: Tuple[ContentKey, ...]


def vote_supports(
    *,
    current_text: str,
    candidates: Sequence[RoleCandidate],
    memory: Sequence[WinnerMemoryEntry],
    provider: SentenceEmbeddingProvider,
    cap: float,
) -> Dict[str, float]:
    """Bounded per-candidate support from embedding-weighted winner votes."""

    if cap <= 0.0 or not memory:
        return {}
    current_vector = provider.vector(current_text)
    weights = []
    for entry in memory:
        similarity = cosine(current_vector, provider.vector(entry.text))
        weight = max(0.0, similarity) ** 2
        weights.append(weight)
    total_mass = sum(weights)
    if total_mass <= 0.0:
        return {}
    supports: Dict[str, float] = {}
    for candidate in candidates:
        if candidate.role_type == "unknown_or_defer":
            continue
        key = candidate_content_key(candidate)
        voted_mass = sum(
            weight
            for weight, entry in zip(weights, memory)
            if key in entry.winner_keys
        )
        if voted_mass > 0.0:
            supports[candidate.candidate_id] = cap * (voted_mass / total_mass)
    return supports


__all__ = [
    "NEIGHBOR_VOTING_VERSION",
    "WinnerMemoryEntry",
    "vote_supports",
]
