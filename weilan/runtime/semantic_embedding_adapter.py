"""Adapter-only semantic embedding boundary for 20.5.

The adapter may observe language occurrence/type carriers and emit bounded
embedding signals. It must not create semantic bindings, write memory, start
runtime execution, or connect a corpus/vector store.
"""

from dataclasses import dataclass
from hashlib import sha256
from math import sqrt
from typing import Optional, Protocol, Tuple

from weilan.language_ingress.occurrence_carrier import LanguageOccurrenceCarrier

VERSION = "MATURE-LLM-LIBRARY-ADAPTER-BOUNDARY-20.5"
SOURCE_VERSION = "SEMANTIC-ROLE-CANDIDATE-COMPETITION-DEPOSITION-GATE-20.4d"

FAKE_PROVIDER_KIND = "fake_deterministic_embedding_provider"
FAKE_MODEL_REF = "fake://weilan/semantic-embedding-adapter-20.5"
PLANNED_REAL_PROVIDER_KIND = "sentence_transformers"
PLANNED_REAL_MODEL_REF = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DEFAULT_VECTOR_DIMENSIONS = 8


class SemanticEmbeddingProvider(Protocol):
    """Provider protocol used by the adapter boundary."""

    provider_kind: str
    model_ref: str
    real_provider_loaded: bool
    fake_provider_used: bool

    def encode(self, text: str) -> Tuple[float, ...]:
        """Return a deterministic embedding vector for adapter wrapping."""


@dataclass(frozen=True)
class FakeSemanticEmbeddingProvider:
    """Small deterministic provider used until a real provider is wired."""

    vector_dimensions: int = DEFAULT_VECTOR_DIMENSIONS
    provider_kind: str = FAKE_PROVIDER_KIND
    model_ref: str = FAKE_MODEL_REF
    real_provider_loaded: bool = False
    fake_provider_used: bool = True

    def encode(self, text: str) -> Tuple[float, ...]:
        digest = sha256(text.encode("utf-8")).digest()
        raw = tuple((digest[index] / 255.0) * 2.0 - 1.0 for index in range(self.vector_dimensions))
        length = sqrt(sum(value * value for value in raw)) or 1.0
        return tuple(round(value / length, 6) for value in raw)


@dataclass(frozen=True)
class SemanticEmbeddingSignal:
    """Adapter-wrapped embedding signal attached to real carriers."""

    version: str
    signal_id: str
    provider_kind: str
    provider_model_ref: str
    planned_real_provider_kind: str
    planned_real_model_ref: str
    embedding_ref: str
    vector: Tuple[float, ...]
    vector_dimensions: int
    source_occurrence_ref: str
    source_type_ref: str
    text_span_ref: str
    surface_form: str
    attached_to_occurrence_carrier: bool
    attached_to_type_carrier: bool
    adapter_only: bool
    external_library_remains_adapter_only: bool
    old_structural_carrier_slots_used: bool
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
    real_provider_loaded: bool
    fake_provider_used: bool
    signal_ready: bool


def build_embedding_signal_for_occurrence(
    *,
    occurrence: LanguageOccurrenceCarrier,
    signal_id: str,
    provider: Optional[SemanticEmbeddingProvider] = None,
) -> SemanticEmbeddingSignal:
    """Build one adapter-only embedding signal from a language occurrence."""

    provider = provider or FakeSemanticEmbeddingProvider()
    vector = provider.encode(occurrence.surface_form)
    attached_to_occurrence_carrier = bool(
        occurrence.occurrence_id and occurrence.carrier_type == "language_occurrence_carrier"
    )
    attached_to_type_carrier = bool(occurrence.provisional_type_ref)

    adapter_only = True
    forbidden_side_effect_absent = all((
        not provider.real_provider_loaded,
        provider.fake_provider_used,
        not occurrence.embedding_used,
    ))
    signal_ready = all((
        len(vector) > 0,
        len(vector) == len(tuple(vector)),
        attached_to_occurrence_carrier,
        attached_to_type_carrier,
        adapter_only,
        forbidden_side_effect_absent,
    ))

    return SemanticEmbeddingSignal(
        version=VERSION,
        signal_id=signal_id,
        provider_kind=provider.provider_kind,
        provider_model_ref=provider.model_ref,
        planned_real_provider_kind=PLANNED_REAL_PROVIDER_KIND,
        planned_real_model_ref=PLANNED_REAL_MODEL_REF,
        embedding_ref=f"{signal_id}:embedding",
        vector=vector,
        vector_dimensions=len(vector),
        source_occurrence_ref=occurrence.occurrence_id,
        source_type_ref=occurrence.provisional_type_ref,
        text_span_ref=occurrence.source_span_refs[0] if occurrence.source_span_refs else "",
        surface_form=occurrence.surface_form,
        attached_to_occurrence_carrier=attached_to_occurrence_carrier,
        attached_to_type_carrier=attached_to_type_carrier,
        adapter_only=adapter_only,
        external_library_remains_adapter_only=adapter_only,
        old_structural_carrier_slots_used=False,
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
        real_provider_loaded=provider.real_provider_loaded,
        fake_provider_used=provider.fake_provider_used,
        signal_ready=signal_ready,
    )


__all__ = [
    "DEFAULT_VECTOR_DIMENSIONS",
    "FAKE_MODEL_REF",
    "FAKE_PROVIDER_KIND",
    "PLANNED_REAL_MODEL_REF",
    "PLANNED_REAL_PROVIDER_KIND",
    "SOURCE_VERSION",
    "VERSION",
    "FakeSemanticEmbeddingProvider",
    "SemanticEmbeddingProvider",
    "SemanticEmbeddingSignal",
    "build_embedding_signal_for_occurrence",
]
