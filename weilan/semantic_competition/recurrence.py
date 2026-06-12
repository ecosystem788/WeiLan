"""Cross-sentence recurrence support for 20.8c.

Recurrence is the corpus-global evidence layer: how many distinct sentences
generated the same role-candidate content tuple with real pattern evidence.
It is computed from the candidate pool itself — pure data, no annotations.

Recurrence is deliberately bounded (RECURRENCE_CAP): it may refine near-ties
but must never override in-sentence syntax. The 20.8c verifier checks this
bound against the corpus and demonstrates by mutation that an unbounded cap
would let frequency steamroll voice markers.
"""

from typing import Dict, Tuple

from weilan.language_ingress.role_rules import RoleCandidate

RECURRENCE_VERSION = "recurrence_20_8c.v1"

# CALIBRATION_PARAM block: uniform for the whole corpus, never per-sentence.
RECURRENCE_CAP = 0.15
STRONG_EVIDENCE_FLOOR = 0.5
SATURATION_COUNT = 4

ContentKey = Tuple[str, str, str, bool]


def candidate_content_key(candidate: RoleCandidate) -> ContentKey:
    """Identity is the semantic content tuple, never the candidate id string."""

    return (
        candidate.role_type,
        candidate.source_term,
        candidate.target_term,
        candidate.negated,
    )


def build_recurrence_table(
    per_sentence_candidates: Tuple[Tuple[RoleCandidate, ...], ...],
) -> Dict[ContentKey, int]:
    """Count, per content tuple, the distinct sentences with strong evidence."""

    sentences_by_key: Dict[ContentKey, set] = {}
    for sentence_candidates in per_sentence_candidates:
        for candidate in sentence_candidates:
            if candidate.role_type == "unknown_or_defer":
                continue
            if candidate.pattern_evidence < STRONG_EVIDENCE_FLOOR:
                continue
            key = candidate_content_key(candidate)
            sentences_by_key.setdefault(key, set()).add(candidate.sentence_ref)
    return {key: len(refs) for key, refs in sentences_by_key.items()}


def recurrence_support(
    table: Dict[ContentKey, int],
    candidate: RoleCandidate,
    cap: float = RECURRENCE_CAP,
) -> float:
    """Bounded support for cross-sentence corroboration.

    A tuple seen in only one sentence gets zero: recurrence means
    corroboration by other sentences, not self-confirmation.
    """

    count = table.get(candidate_content_key(candidate), 0)
    if count <= 1:
        return 0.0
    return min(cap, cap * (count - 1) / (SATURATION_COUNT - 1))


__all__ = [
    "ContentKey",
    "RECURRENCE_CAP",
    "RECURRENCE_VERSION",
    "SATURATION_COUNT",
    "STRONG_EVIDENCE_FLOOR",
    "build_recurrence_table",
    "candidate_content_key",
    "recurrence_support",
]
