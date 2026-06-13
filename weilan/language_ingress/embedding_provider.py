"""Real sentence-embedding provider (M2 sensor).

The embedding model is a sense organ: it observes text and returns a vector.
Its output enters the system only as bounded evidence at declared use sites;
it never creates bindings, labels, memory, or decisions.

This module sees raw text only. It must never receive corpus annotations.
Model loading is lazy and cached; environments without the library fall back
to a deterministic hash provider so that the pipeline stays importable and
tests stay runnable offline (callers can inspect ``provider_kind``).
"""

import atexit
import json
import os
from hashlib import sha256
from math import sqrt
from pathlib import Path
from typing import Dict, Optional, Protocol, Tuple

EMBEDDING_PROVIDER_VERSION = "embedding_provider_m2.v1"
REAL_MODEL_REF = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Persistent embedding cache (PERF): an embedding is a pure function of its
# text, so a vector computed once is reused across every suite and rerun.
# JSON float round-trips exactly in Python 3, so a cache hit is bit-for-bit
# identical to a fresh encode — the M4a replay/resume anchors still hold.
# The file lives under memory_store/ (gitignored, rebuildable).
_REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_EMBEDDING_CACHE_PATH = _REPO_ROOT / "memory_store" / "embedding_cache.json"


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
    """sentence-transformers backed provider with lazy load and a
    persistent, disk-backed cache shared across processes."""

    provider_kind = f"st:{REAL_MODEL_REF}"

    def __init__(self, cache_path: Optional[Path] = DEFAULT_EMBEDDING_CACHE_PATH) -> None:
        self._model = None
        self._cache_path = cache_path
        self._cache: Dict[str, Tuple[float, ...]] = {}
        self._dirty = False
        self._load_cache()
        if cache_path is not None:
            atexit.register(self._flush_cache)

    def _load_cache(self) -> None:
        if self._cache_path is None or not self._cache_path.exists():
            return
        try:
            document = json.loads(self._cache_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return
        if document.get("model_ref") != REAL_MODEL_REF:
            return
        self._cache = {
            text: tuple(vector)
            for text, vector in document.get("vectors", {}).items()
        }

    def _flush_cache(self) -> None:
        if not self._dirty or self._cache_path is None:
            return
        document = {
            "model_ref": REAL_MODEL_REF,
            "vectors": {text: list(vec) for text, vec in self._cache.items()},
        }
        self._cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self._cache_path.with_suffix(f".{os.getpid()}.tmp")
        tmp_path.write_text(
            json.dumps(document, ensure_ascii=False), encoding="utf-8"
        )
        os.replace(tmp_path, self._cache_path)
        self._dirty = False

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
        self._dirty = True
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
