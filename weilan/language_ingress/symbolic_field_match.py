"""Symbolic field matching for 20.4a.

This module intentionally avoids embedding, parser labels, and external
similarity. It compares explicit WIR/context anchors only.
"""

from dataclasses import dataclass
from typing import Dict, FrozenSet, Iterable, Tuple

from weilan.language_ingress.occurrence_carrier import TrajectorySignature

CALIBRATION_PARAM_INNER_MATCH_THRESHOLD = 0.45
CALIBRATION_PARAM_CROSS_MATCH_THRESHOLD = 0.20
CALIBRATION_PARAM_SPLIT_DELTA_THRESHOLD = 0.25

FEATURE_WEIGHTS: Dict[str, float] = {
    "context": 0.40,
    "offset": 0.20,
    "adjacency": 0.30,
    "span": 0.10,
}


@dataclass(frozen=True)
class SymbolicMatchResult:
    """Weighted symbolic match result."""

    left_signature_id: str
    right_signature_id: str
    context_score: float
    offset_score: float
    adjacency_score: float
    span_score: float
    weighted_score: float
    embedding_used: bool
    thresholds_are_calibration_params: bool


def _jaccard(left: Iterable[str], right: Iterable[str]) -> float:
    left_set: FrozenSet[str] = frozenset(left)
    right_set: FrozenSet[str] = frozenset(right)
    union = left_set | right_set
    if not union:
        return 0.0
    return len(left_set & right_set) / len(union)


def symbolic_field_match(
    left: TrajectorySignature,
    right: TrajectorySignature,
) -> SymbolicMatchResult:
    """Compare two raw trajectory signatures with weighted Jaccard features."""

    left_features = left.raw_context_features
    right_features = right.raw_context_features
    context_score = _jaccard(left_features.context_carrier_keys, right_features.context_carrier_keys)
    offset_score = _jaccard(left_features.offset_pattern, right_features.offset_pattern)
    adjacency_score = _jaccard(left_features.adjacency_pattern, right_features.adjacency_pattern)
    span_score = _jaccard(left_features.source_span_refs, right_features.source_span_refs)
    weighted_score = (
        context_score * FEATURE_WEIGHTS["context"]
        + offset_score * FEATURE_WEIGHTS["offset"]
        + adjacency_score * FEATURE_WEIGHTS["adjacency"]
        + span_score * FEATURE_WEIGHTS["span"]
    )
    return SymbolicMatchResult(
        left_signature_id=left.signature_id,
        right_signature_id=right.signature_id,
        context_score=context_score,
        offset_score=offset_score,
        adjacency_score=adjacency_score,
        span_score=span_score,
        weighted_score=weighted_score,
        embedding_used=False,
        thresholds_are_calibration_params=True,
    )


def average_pair_score(pairs: Tuple[Tuple[TrajectorySignature, TrajectorySignature], ...]) -> float:
    """Average symbolic score for a non-empty tuple of signature pairs."""

    if not pairs:
        return 0.0
    return sum(symbolic_field_match(left, right).weighted_score for left, right in pairs) / len(pairs)


__all__ = [
    "CALIBRATION_PARAM_CROSS_MATCH_THRESHOLD",
    "CALIBRATION_PARAM_INNER_MATCH_THRESHOLD",
    "CALIBRATION_PARAM_SPLIT_DELTA_THRESHOLD",
    "FEATURE_WEIGHTS",
    "SymbolicMatchResult",
    "average_pair_score",
    "symbolic_field_match",
]
