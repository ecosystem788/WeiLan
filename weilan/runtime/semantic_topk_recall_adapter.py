"""Adapter-only top-k recall signals for 20.5."""

from dataclasses import dataclass
from typing import Tuple

from weilan.runtime.semantic_embedding_adapter import SemanticEmbeddingSignal, VERSION
from weilan.runtime.semantic_similarity_adapter import (
    DEFAULT_FIELD_MATCH_DELTA_CAP,
    SemanticSimilaritySignal,
    build_similarity_signal,
)

DEFAULT_PRESSURE_SIGNAL_CAP = 0.10


@dataclass(frozen=True)
class SemanticTopKRecallItem:
    """One ranked adapter recall item."""

    rank: int
    candidate_embedding_ref: str
    candidate_occurrence_ref: str
    candidate_type_ref: str
    cosine_similarity: float
    bounded_field_match_signal: float
    bounded_pressure_signal: float


@dataclass(frozen=True)
class SemanticTopKRecallSignal:
    """Bounded top-k recall signal from adapter-local candidates."""

    version: str
    signal_id: str
    query_embedding_ref: str
    query_occurrence_ref: str
    query_type_ref: str
    top_k: int
    candidate_count: int
    items: Tuple[SemanticTopKRecallItem, ...]
    similarity_signal_refs: Tuple[str, ...]
    field_match_delta_cap: float
    pressure_signal_cap: float
    all_field_match_signals_within_cap: bool
    all_pressure_signals_within_cap: bool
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


def _pressure_signal(score: float, cap: float) -> float:
    return round(max(0.0, score) * cap, 6)


def build_topk_recall_signal(
    *,
    signal_id: str,
    query: SemanticEmbeddingSignal,
    candidates: Tuple[SemanticEmbeddingSignal, ...],
    top_k: int = 2,
    field_match_delta_cap: float = DEFAULT_FIELD_MATCH_DELTA_CAP,
    pressure_signal_cap: float = DEFAULT_PRESSURE_SIGNAL_CAP,
) -> SemanticTopKRecallSignal:
    """Build a bounded top-k recall signal without corpus/vector connection."""

    similarity_signals: Tuple[SemanticSimilaritySignal, ...] = tuple(
        build_similarity_signal(
            signal_id=f"{signal_id}:similarity:{index}",
            left=query,
            right=candidate,
            field_match_delta_cap=field_match_delta_cap,
        )
        for index, candidate in enumerate(candidates)
    )
    ranked = tuple(
        sorted(
            similarity_signals,
            key=lambda signal: (signal.cosine_similarity, signal.right_occurrence_ref),
            reverse=True,
        )[:top_k]
    )
    items = tuple(
        SemanticTopKRecallItem(
            rank=index + 1,
            candidate_embedding_ref=signal.right_embedding_ref,
            candidate_occurrence_ref=signal.right_occurrence_ref,
            candidate_type_ref=signal.right_type_ref,
            cosine_similarity=signal.cosine_similarity,
            bounded_field_match_signal=signal.bounded_field_match_signal,
            bounded_pressure_signal=_pressure_signal(signal.cosine_similarity, pressure_signal_cap),
        )
        for index, signal in enumerate(ranked)
    )

    all_field_match_signals_within_cap = all(
        abs(item.bounded_field_match_signal) <= field_match_delta_cap for item in items
    )
    all_pressure_signals_within_cap = all(
        abs(item.bounded_pressure_signal) <= pressure_signal_cap for item in items
    )
    attached_to_occurrence_type_carriers = all((
        query.attached_to_occurrence_carrier,
        query.attached_to_type_carrier,
        all(signal.attached_to_occurrence_type_carriers for signal in similarity_signals),
    ))
    signal_ready = all((
        query.signal_ready,
        bool(items),
        len(items) <= top_k,
        all(signal.signal_ready for signal in similarity_signals),
        all_field_match_signals_within_cap,
        all_pressure_signals_within_cap,
        attached_to_occurrence_type_carriers,
    ))

    return SemanticTopKRecallSignal(
        version=VERSION,
        signal_id=signal_id,
        query_embedding_ref=query.embedding_ref,
        query_occurrence_ref=query.source_occurrence_ref,
        query_type_ref=query.source_type_ref,
        top_k=top_k,
        candidate_count=len(candidates),
        items=items,
        similarity_signal_refs=tuple(signal.signal_id for signal in similarity_signals),
        field_match_delta_cap=field_match_delta_cap,
        pressure_signal_cap=pressure_signal_cap,
        all_field_match_signals_within_cap=all_field_match_signals_within_cap,
        all_pressure_signals_within_cap=all_pressure_signals_within_cap,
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
    "DEFAULT_PRESSURE_SIGNAL_CAP",
    "SemanticTopKRecallItem",
    "SemanticTopKRecallSignal",
    "build_topk_recall_signal",
]
