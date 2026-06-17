"""Online type formation (TYPE-FORMATION-ONLINE-1): senses grow as the
organism lives, not by periodic batch re-clustering.

Each surface keeps a set of clusters. A new occurrence is assigned to the
nearest cluster (blended centroid embedding + average symbolic overlap),
or opens a new provisional cluster when nothing is close enough. Centroids
are stored as ``(vector_sum, count)`` — never an iterative mean — so the
same stream is reproducible bit-for-bit, which is what lets checkpoint and
resume match. A cluster becomes stable once its lineage spans
``STABLE_MIN_SOURCES`` distinct source sentences; below that it is
provisional. Assignment is provisional evidence, never authority, and the
past is never silently rewritten: this organ only appends.

Layers 3-4 (conflict pressure, split/regroup) are NOT built here. They are
failure-induced organs, forged only when the adversarial-order test goes
red. Their event names are reserved below but never emitted.

Parameters are the global calibration constants reused from type_clusters
(0.7/0.3 blend, 0.46 assign threshold = the measured within/cross-sense
boundary, MIN_OCCURRENCES=4) plus STABLE_MIN_SOURCES=2 (the recurrence-gate
value). Nothing new is tuned here — no per-word knobs.
"""

from dataclasses import dataclass, field
from math import sqrt
from typing import Dict, List, Optional, Sequence, Tuple

from weilan.language_ingress.embedding_provider import SentenceEmbeddingProvider
from weilan.memory.type_clusters import (
    AVG_LINK_THRESHOLD,
    MIN_OCCURRENCES,
    TypeClusterRecord,
    TypeOccurrence,
    W_EMBEDDING,
    W_SYMBOLIC,
    _jaccard,
)

ONLINE_TYPE_VERSION = "online_type_t1.v1"

# Stable when lineage spans this many distinct source sentences (reuses the
# recurrence-gate value; below this a cluster is provisional).
STABLE_MIN_SOURCES = 2

# RESERVED event names for layers 3-4 (conflict pressure / split / regroup).
# Declared so future work has fixed vocabulary and semantic boundaries;
# TYPE-FORMATION-ONLINE-1 NEVER emits these — they are forged only when the
# adversarial-order test goes red (see specs/TYPE-FORMATION-ONLINE_design.md).
EVENT_PRESSURE_OBSERVED = "type_pressure_observed"
EVENT_SPLIT_REQUIRED = "type_split_required"
EVENT_REGROUP = "type_regroup_event"

_TIE_EPSILON = 1e-9


@dataclass
class OnlineCluster:
    """One online sense cluster: a (sum, count) centroid plus members.

    ``centroid()`` is occ-independent — it depends only on ``(vector_sum,
    count)``, which change solely when this cluster absorbs an occurrence.
    WALL-3b memoizes it in ``_centroid`` (derived, never serialized, excluded
    from equality) and invalidates on ``absorb``; ``cache_centroid`` is the
    per-cluster seam (the former threads its ``use_centroid_cache``). The cache
    is a pure memoization — the cached tuple is the SAME ``v/count`` division —
    so cached and uncached centroids are bit-for-bit identical, and the number
    of per-cluster cosine comparisons (the M6b cluster-count cardiogram) is
    untouched."""

    cluster_id: str
    surface: str
    vector_sum: Tuple[float, ...]
    count: int
    member_refs: List[str]
    member_contexts: List[Tuple[str, ...]]
    source_sentences: List[str]
    cache_centroid: bool = field(default=True, compare=False, repr=False)
    _centroid: Optional[Tuple[float, ...]] = field(default=None, compare=False, repr=False)

    def centroid(self) -> Tuple[float, ...]:
        if not self.cache_centroid:
            return tuple(v / self.count for v in self.vector_sum)
        if self._centroid is None:
            self._centroid = tuple(v / self.count for v in self.vector_sum)
        return self._centroid

    def absorb(self, vec: Tuple[float, ...]) -> None:
        """Fold one occurrence's vector into the (sum, count) centroid and
        invalidate the cached centroid. The sole post-creation mutator of
        ``vector_sum``/``count`` — which is what keeps the cache correct."""

        self.vector_sum = tuple(s + v for s, v in zip(self.vector_sum, vec))
        self.count += 1
        self._centroid = None

    @property
    def stable(self) -> bool:
        return len(set(self.source_sentences)) >= STABLE_MIN_SOURCES


def _cosine_to(vec: Tuple[float, ...], centroid: Tuple[float, ...]) -> float:
    dot = sum(a * b for a, b in zip(vec, centroid))
    nv = sqrt(sum(v * v for v in vec)) or 1.0
    nc = sqrt(sum(v * v for v in centroid)) or 1.0
    return dot / (nv * nc)


def centroid_similarities(
    vec: Tuple[float, ...], centroids: Sequence[Tuple[float, ...]], use_numpy: bool
) -> List[float]:
    """Cosine of one vector against several centroids. numpy when available
    (病 B vectorization), pure-Python fallback; same result within 1e-6."""

    if use_numpy and centroids:
        try:
            import numpy as np

            v = np.asarray(vec, dtype=np.float64)
            c = np.asarray(centroids, dtype=np.float64)
            vn = np.linalg.norm(v) or 1.0
            cn = np.linalg.norm(c, axis=1)
            cn[cn == 0] = 1.0
            sims = (c @ v) / (cn * vn)
            return [float(s) for s in sims]
        except Exception:
            pass
    return [_cosine_to(vec, centroid) for centroid in centroids]


@dataclass
class OnlineTypeFormer:
    """Streaming type former: ingest occurrences in order, grow clusters."""

    provider: SentenceEmbeddingProvider
    threshold: float = AVG_LINK_THRESHOLD
    min_occurrences: int = MIN_OCCURRENCES
    use_numpy: bool = True
    use_centroid_cache: bool = True
    clusters: Dict[str, List[OnlineCluster]] = field(default_factory=dict)
    _pending: Dict[str, List[TypeOccurrence]] = field(default_factory=dict)
    _seen: Dict[str, int] = field(default_factory=dict)

    def _blended(self, occ: TypeOccurrence, cluster: OnlineCluster, emb_sim: float) -> float:
        sym = (
            sum(_jaccard(occ.context_tokens, ctx) for ctx in cluster.member_contexts)
            / len(cluster.member_contexts)
        )
        return W_EMBEDDING * max(0.0, emb_sim) + W_SYMBOLIC * sym

    def _assign_one(self, occ: TypeOccurrence) -> str:
        surface = occ.surface
        bucket = self.clusters.setdefault(surface, [])
        vec = self.provider.vector(occ.sentence_text)
        if bucket:
            emb_sims = centroid_similarities(
                vec, [c.centroid() for c in bucket], self.use_numpy
            )
            scored = sorted(
                (
                    (self._blended(occ, cluster, emb_sims[i]), cluster.cluster_id, i)
                    for i, cluster in enumerate(bucket)
                ),
                key=lambda t: (-t[0], t[1]),
            )
            best_score, _, best_i = scored[0]
        else:
            best_score, best_i = -1.0, -1
        if best_i >= 0 and best_score >= self.threshold:
            cluster = bucket[best_i]
            cluster.absorb(vec)
            cluster.member_refs.append(occ.occurrence_ref)
            cluster.member_contexts.append(occ.context_tokens)
            cluster.source_sentences.append(occ.occurrence_ref.split(":")[1])
            return cluster.cluster_id
        cluster_id = f"online:{surface}:{len(bucket)}"
        bucket.append(
            OnlineCluster(
                cluster_id=cluster_id,
                surface=surface,
                vector_sum=tuple(vec),
                count=1,
                member_refs=[occ.occurrence_ref],
                member_contexts=[occ.context_tokens],
                source_sentences=[occ.occurrence_ref.split(":")[1]],
                cache_centroid=self.use_centroid_cache,
            )
        )
        return cluster_id

    def ingest(self, occ: TypeOccurrence) -> Optional[str]:
        """Stream one occurrence. Surfaces below min_occurrences are held in
        a provisional pool and flushed (in arrival order) once the surface
        crosses the threshold — matching batch's 'cluster only frequent
        surfaces' while staying online thereafter."""

        surface = occ.surface
        self._seen[surface] = self._seen.get(surface, 0) + 1
        if self._seen[surface] < self.min_occurrences:
            self._pending.setdefault(surface, []).append(occ)
            return None
        flush = self._pending.pop(surface, [])
        assigned = None
        for held in flush:
            assigned = self._assign_one(held)
        return self._assign_one(occ)

    def ingest_all(self, occurrences: Sequence[TypeOccurrence]) -> None:
        for occ in occurrences:
            self.ingest(occ)

    @classmethod
    def from_state(
        cls,
        provider: SentenceEmbeddingProvider,
        clusters: Dict,
        pending: Dict,
        seen: Dict,
        use_numpy: bool = True,
        use_centroid_cache: bool = True,
    ) -> "OnlineTypeFormer":
        """Rebuild a former from loaded store state (cold resume). Loaded
        clusters carry no live centroid cache; sync each to the seam and clear
        the derived slot so the first centroid() recomputes."""

        for bucket in clusters.values():
            for cluster in bucket:
                cluster.cache_centroid = use_centroid_cache
                cluster._centroid = None
        return cls(
            provider=provider,
            use_numpy=use_numpy,
            use_centroid_cache=use_centroid_cache,
            clusters=clusters,
            _pending=pending,
            _seen=seen,
        )

    def records(self) -> Tuple[TypeClusterRecord, ...]:
        """Stable snapshot as TypeClusterRecord, ordered like batch output
        (larger clusters first, then by first member ref) for comparison."""

        out: List[TypeClusterRecord] = []
        for surface in sorted(self.clusters):
            ordered = sorted(
                self.clusters[surface], key=lambda c: (-c.count, c.member_refs[0])
            )
            for index, cluster in enumerate(ordered):
                internal = _mean_internal(cluster, self.use_numpy)
                out.append(
                    TypeClusterRecord(
                        type_id=f"online:{surface}:{index}",
                        surface=surface,
                        member_refs=tuple(cluster.member_refs),
                        member_count=cluster.count,
                        mean_internal_similarity=internal,
                        centroid=cluster.centroid(),
                    )
                )
        return tuple(out)


def _mean_internal(cluster: OnlineCluster, use_numpy: bool) -> float:
    if cluster.count < 2:
        return 1.0
    centroid = cluster.centroid()
    # cohesion proxy: mean cosine of members to centroid (O(n), not O(n^2))
    # — members' vectors are recoverable only via re-embed, so use the
    # centroid self-consistency: ||centroid|| of normalized members.
    return round(sqrt(sum(v * v for v in centroid)), 6)


__all__ = [
    "EVENT_PRESSURE_OBSERVED",
    "EVENT_REGROUP",
    "EVENT_SPLIT_REQUIRED",
    "ONLINE_TYPE_VERSION",
    "STABLE_MIN_SOURCES",
    "OnlineCluster",
    "OnlineTypeFormer",
    "centroid_similarities",
]
