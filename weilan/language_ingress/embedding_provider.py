"""Real sentence-embedding provider (M2 sensor).

The embedding model is a sense organ: it observes text and returns a vector.
Its output enters the system only as bounded evidence at declared use sites;
it never creates bindings, labels, memory, or decisions.

This module sees raw text only. It must never receive corpus annotations.
Model loading is lazy and cached; environments without the library fall back
to a deterministic hash provider so that the pipeline stays importable and
tests stay runnable offline (callers can inspect ``provider_kind``).
"""

from hashlib import sha256
from math import sqrt
from typing import Dict, Optional, Protocol, Tuple

EMBEDDING_PROVIDER_VERSION = "embedding_provider_m2.v1"
REAL_MODEL_REF = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class SentenceEmbeddingProvider(Protocol):
    provider_kind: str

    def vector(self, text: str) -> Tuple[float, ...]:
        """Return a normalized embedding vector for raw text."""


class HashFallbackProvider:
    """Deterministic offline stand-in; carries no semantics, only stability."""

    provider_kind = "hash_fallback_64d"

    def vector(self, text: str) -> Tuple[float, ...]:
        digest = sha256(text.encode("utf-8")).digest()
        raw = tuple((b / 255.0) * 2.0 - 1.0 for b in digest[:64])
        norm = sqrt(sum(v * v for v in raw)) or 1.0
        return tuple(v / norm for v in raw)


class RealSentenceProvider:
    """sentence-transformers backed provider with lazy load and cache."""

    provider_kind = f"st:{REAL_MODEL_REF}"

    def __init__(self) -> None:
        self._model = None
        self._cache: Dict[str, Tuple[float, ...]] = {}

    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(REAL_MODEL_REF)
        return self._model

    def vector(self, text: str) -> Tuple[float, ...]:
        cached = self._cache.get(text)
        if cached is not None:
            return cached
        embedding = self._load().encode(text, normalize_embeddings=True)
        vector = tuple(float(v) for v in embedding)
        self._cache[text] = vector
        return vector


def select_real_provider() -> SentenceEmbeddingProvider:
    """Real model when available; explicit fallback otherwise."""

    try:
        import sentence_transformers  # noqa: F401
    except ImportError:
        return HashFallbackProvider()
    return RealSentenceProvider()


def cosine(left: Tuple[float, ...], right: Tuple[float, ...]) -> float:
    dot = sum(a * b for a, b in zip(left, right))
    norm_left = sqrt(sum(v * v for v in left)) or 1.0
    norm_right = sqrt(sum(v * v for v in right)) or 1.0
    return dot / (norm_left * norm_right)


_default_provider: Optional[SentenceEmbeddingProvider] = None


def default_provider() -> SentenceEmbeddingProvider:
    global _default_provider
    if _default_provider is None:
        _default_provider = select_real_provider()
    return _default_provider


__all__ = [
    "EMBEDDING_PROVIDER_VERSION",
    "HashFallbackProvider",
    "REAL_MODEL_REF",
    "RealSentenceProvider",
    "SentenceEmbeddingProvider",
    "cosine",
    "default_provider",
    "select_real_provider",
]
