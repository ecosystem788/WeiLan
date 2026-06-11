"""Adapter-only semantic similarity signals for 20.5."""

from dataclasses import dataclass
from math import sqrt

from weilan.runtime.semantic_embedding_adapter import SemanticEmbeddingSignal, VERSION

DEFAULT_FIELD_MATCH_DELTA_CAP = 0.15


@dataclass(frozen=True)
class SemanticSimilaritySignal:
    """Bounded similarity signal derived from two embedding signals."""

    version: str
    signal_id: str
    left_embedding_ref: str
    right_embedding_ref: str
    left_occurrence_ref: str
    right_occurrence_ref: str
    left_type_ref: str
    right_type_ref: str
    cosine_similarity: float
    field_match_delta_cap: float
    bounded_field_match_signal: float
    bounded_field_match_signal_within_cap: bool
    attached_to_occurrence_type_carriers: bool
    adapter_only: bool
    external_library_remains_adapter_only: bool
    semantic_binding_created: bool
    semantic_attractor_created: bool
    stable_semantic_memory_write_performed: bool
    memory_write_by_external_library: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    self_modification_performed: bool
    signal_ready: bool


def cosine_similarity(left: tuple[float, ...], right: tuple[float, ...]) -> float:
    """Compute cosine similarity without pulling a numerical dependency."""

    if len(left) != len(right) or not left:
        return 0.0
    left_len = sqrt(sum(value * value for value in left)) or 1.0
    right_len = sqrt(sum(value * value for value in right)) or 1.0
    score = sum(left_value * right_value for left_value, right_value in zip(left, right)) / (left_len * right_len)
    return round(max(-1.0, min(score, 1.0)), 6)


def build_similarity_signal(
    *,
    signal_id: str,
    left: SemanticEmbeddingSignal,
    right: SemanticEmbeddingSignal,
    field_match_delta_cap: float = DEFAULT_FIELD_MATCH_DELTA_CAP,
) -> SemanticSimilaritySignal:
    """Build a bounded field-match signal from two adapter embeddings."""

    score = cosine_similarity(left.vector, right.vector)
    bounded_field_match_signal = round(max(0.0, score) * field_match_delta_cap, 6)
    bounded_field_match_signal_within_cap = abs(bounded_field_match_signal) <= field_match_delta_cap
    attached_to_occurrence_type_carriers = all((
        left.attached_to_occurrence_carrier,
        right.attached_to_occurrence_carrier,
        left.attached_to_type_carrier,
        right.attached_to_type_carrier,
        bool(left.source_occurrence_ref),
        bool(right.source_occurrence_ref),
        bool(left.source_type_ref),
        bool(right.source_type_ref),
    ))

    signal_ready = all((
        left.signal_ready,
        right.signal_ready,
        bounded_field_match_signal_within_cap,
        attached_to_occurrence_type_carriers,
        not left.semantic_binding_created,
        not right.semantic_binding_created,
    ))

    return SemanticSimilaritySignal(
        version=VERSION,
        signal_id=signal_id,
        left_embedding_ref=left.embedding_ref,
        right_embedding_ref=right.embedding_ref,
        left_occurrence_ref=left.source_occurrence_ref,
        right_occurrence_ref=right.source_occurrence_ref,
        left_type_ref=left.source_type_ref,
        right_type_ref=right.source_type_ref,
        cosine_similarity=score,
        field_match_delta_cap=field_match_delta_cap,
        bounded_field_match_signal=bounded_field_match_signal,
        bounded_field_match_signal_within_cap=bounded_field_match_signal_within_cap,
        attached_to_occurrence_type_carriers=attached_to_occurrence_type_carriers,
        adapter_only=True,
        external_library_remains_adapter_only=True,
        semantic_binding_created=False,
        semantic_attractor_created=False,
        stable_semantic_memory_write_performed=False,
        memory_write_by_external_library=False,
        runtime_decision_finalized=False,
        runtime_execution_started=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        self_modification_performed=False,
        signal_ready=signal_ready,
    )


__all__ = [
    "DEFAULT_FIELD_MATCH_DELTA_CAP",
    "SemanticSimilaritySignal",
    "build_similarity_signal",
    "cosine_similarity",
]
