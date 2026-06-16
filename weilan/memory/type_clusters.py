"""Cross-sentence type clustering (M3c): polysemy as deposited structure.

A surface form seen in many sentences may be living more than one life
(苹果 the fruit, 苹果 the company). Occurrences are clustered by context —
bounded embedding similarity blended with symbolic context overlap — and
each cluster deposits as a persistent type record, with instance_of
relations (WirRelation, M3b-adopted) carrying per-occurrence lineage.

Assignments are provisional evidence, not authority: every instance_of
relation records its similarity evidence and remains revisable by later
symbolic competition. This module sees raw texts only; annotation fields
never enter. All parameters are global calibration constants declared
below — never tuned per word.
"""

from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

from weilan.language_ingress.embedding_provider import (
    SentenceEmbeddingProvider,
    cosine,
)
from weilan.language_ingress.marker_lexicon import is_marker
from weilan.language_ingress.tokenizer import tokenize
from weilan.wir.relation import WirRelation

TYPE_CLUSTERS_VERSION = "type_clusters_m3c.v1"

# CALIBRATION_PARAM block — declared before the M3c exam was first run.
# Scale correction 2026-06-12 (logged in DECISIONS before any exam scoring):
# the original 0.55 was a raw-cosine intent mistakenly applied to the
# blended scale (effective cosine gate ~0.79 -> over-fragmentation seen in
# the instrument dry run: monosemous controls perfect, 苹果 split into 7).
# Corrected per the declared derivation: cosine midpoint 0.65 between
# measured within-subtype (>=0.7) and cross-subtype (<=0.6), times
# W_EMBEDDING: 0.65 * 0.7 = 0.455 -> 0.46.
#
# Criterion v2 (declared in specs/M3f_corpus_expansion_design.md before any
# expansion-world run): the M3f exam measured that within-sense similarity
# baselines differ by surface (median 咬 0.687 vs 鸟 0.318), so an absolute
# cut cannot transfer. A merge now constitutes a split only if BOTH hold:
# link < SPLIT_CEILING (the original 0.46, repositioned: merges above it
# are unconditionally accepted) AND min(side cohesions) - link >=
# SPLIT_DELTA, with both sides >= 2 members (the 20.4a 2+2 rule; a
# singleton never forms a cluster — it is absorbed into its nearest part).
# SPLIT_DELTA derives from old-world measurement: midpoint of 苹果's true
# split gap (0.213) and its noise gap (0.038) -> 0.125.
MIN_OCCURRENCES = 4
W_EMBEDDING = 0.7
W_SYMBOLIC = 0.3
AVG_LINK_THRESHOLD = 0.46
SPLIT_CEILING = AVG_LINK_THRESHOLD
SPLIT_DELTA = 0.125
MIN_SIDE = 2

INSTANCE_OF_RELATION_TYPE = "instance_of"


@dataclass(frozen=True)
class TypeOccurrence:
    occurrence_ref: str
    surface: str
    sentence_index: int
    sentence_text: str
    context_tokens: Tuple[str, ...]


@dataclass(frozen=True)
class TypeClusterRecord:
    type_id: str
    surface: str
    member_refs: Tuple[str, ...]
    member_count: int
    mean_internal_similarity: float
    # WALL-2c-adopt: persisted cluster centroid (mean member vector) so recall
    # can score against it in O(1) without re-embedding members. Empty for the
    # batch path (M3c/M3d/M4b score centroid on the fly); the online path
    # (scheduler recluster) fills it from OnlineCluster.vector_sum/count.
    centroid: Tuple[float, ...] = ()


def collect_surface_occurrences(
    texts: Sequence[str],
    min_occurrences: int = MIN_OCCURRENCES,
) -> Dict[str, Tuple[TypeOccurrence, ...]]:
    """Collect per-surface occurrences with symbolic context, from raw text."""

    by_surface: Dict[str, List[TypeOccurrence]] = {}
    for index, text in enumerate(texts):
        tokens = tuple(token.text for token in tokenize(text))
        for surface in set(tokens):
            if is_marker(surface):
                continue
            context = tuple(
                t for t in tokens if t != surface and not is_marker(t)
            )
            by_surface.setdefault(surface, []).append(
                TypeOccurrence(
                    occurrence_ref=f"occ:s{index:02d}:{surface}",
                    surface=surface,
                    sentence_index=index,
                    sentence_text=text,
                    context_tokens=context,
                )
            )
    return {
        surface: tuple(occurrences)
        for surface, occurrences in by_surface.items()
        if len(occurrences) >= min_occurrences
    }


def _jaccard(left: Tuple[str, ...], right: Tuple[str, ...]) -> float:
    left_set, right_set = set(left), set(right)
    union = left_set | right_set
    if not union:
        return 0.0
    return len(left_set & right_set) / len(union)


def occurrence_similarity(
    left: TypeOccurrence,
    right: TypeOccurrence,
    provider: SentenceEmbeddingProvider,
) -> float:
    embedding_term = max(
        0.0, cosine(provider.vector(left.sentence_text), provider.vector(right.sentence_text))
    )
    symbolic_term = _jaccard(left.context_tokens, right.context_tokens)
    return W_EMBEDDING * embedding_term + W_SYMBOLIC * symbolic_term


def occurrence_similarities_to_members(
    occurrence: TypeOccurrence,
    members: Sequence[TypeOccurrence],
    provider: SentenceEmbeddingProvider,
    use_numpy: bool = True,
) -> List[float]:
    """Blended similarity from one occurrence to many members.

    The numpy path batches only the embedding cosine term and keeps the same
    full-norm cosine as ``cosine``. Symbolic jaccard remains per member.
    Missing numpy, ragged vectors, or any unexpected vectorization failure
    falls back to the scalar Python path with the same formula.
    """

    if not members:
        return []

    embedding_terms = None
    if use_numpy:
        try:
            import numpy as np

            query = np.asarray(
                provider.vector(occurrence.sentence_text), dtype=np.float64
            )
            matrix = np.asarray(
                [provider.vector(member.sentence_text) for member in members],
                dtype=np.float64,
            )
            query_norm = np.linalg.norm(query) or 1.0
            member_norms = np.linalg.norm(matrix, axis=1)
            member_norms[member_norms == 0] = 1.0
            embedding_terms = (matrix @ query) / (member_norms * query_norm)
        except Exception:
            embedding_terms = None

    if embedding_terms is None:
        embedding_values = [
            cosine(
                provider.vector(occurrence.sentence_text),
                provider.vector(member.sentence_text),
            )
            for member in members
        ]
    else:
        embedding_values = [float(value) for value in embedding_terms]

    return [
        W_EMBEDDING * max(0.0, embedding_values[index])
        + W_SYMBOLIC * _jaccard(occurrence.context_tokens, member.context_tokens)
        for index, member in enumerate(members)
    ]


def _average_link(
    cluster_a: Tuple[int, ...],
    cluster_b: Tuple[int, ...],
    sim: Dict[Tuple[int, int], float],
) -> float:
    total = 0.0
    count = 0
    for i in cluster_a:
        for j in cluster_b:
            total += sim[(min(i, j), max(i, j))]
            count += 1
    return total / count if count else 0.0


def _cohesion(members: Tuple[int, ...], sim: Dict[Tuple[int, int], float]) -> float:
    if len(members) < 2:
        return 1.0
    values = [
        sim[(min(i, j), max(i, j))]
        for k, i in enumerate(members)
        for j in members[k + 1:]
    ]
    return sum(values) / len(values)


def _top_split(
    members: Tuple[int, ...], sim: Dict[Tuple[int, int], float]
) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
    """Agglomerate fully (average linkage); return the final merge's sides."""

    clusters: List[Tuple[int, ...]] = [(i,) for i in members]
    while len(clusters) > 2:
        best: Tuple[float, int, int] = (-1.0, -1, -1)
        for a in range(len(clusters)):
            for b in range(a + 1, len(clusters)):
                link = _average_link(clusters[a], clusters[b], sim)
                if link > best[0] + 1e-12:
                    best = (link, a, b)
        _, a, b = best
        merged = tuple(sorted(clusters[a] + clusters[b]))
        clusters = [c for k, c in enumerate(clusters) if k not in (a, b)]
        clusters.append(merged)
    return clusters[0], clusters[1]


def _cut(
    members: Tuple[int, ...],
    sim: Dict[Tuple[int, int], float],
    ceiling: float,
    split_delta: float,
) -> List[Tuple[int, ...]]:
    """Top-down cut, criterion v2 (declared in M3f spec): a merge is a split
    only if its link is below the ceiling AND the cohesion gap clears
    SPLIT_DELTA AND both sides have >= MIN_SIDE members. A singleton side
    never forms a cluster — it is absorbed into its nearest resulting part
    while descent continues."""

    members = tuple(sorted(members))
    if len(members) < 2 * MIN_SIDE:
        return [members]
    side_a, side_b = _top_split(members, sim)
    small, big = (
        (side_a, side_b) if len(side_a) <= len(side_b) else (side_b, side_a)
    )
    if len(small) < MIN_SIDE:
        parts = _cut(big, sim, ceiling, split_delta)
        nearest = max(
            range(len(parts)),
            key=lambda k: _average_link(small, parts[k], sim),
        )
        parts[nearest] = tuple(sorted(parts[nearest] + small))
        return parts
    link = _average_link(side_a, side_b, sim)
    gap = min(_cohesion(side_a, sim), _cohesion(side_b, sim)) - link
    if link < ceiling and gap >= split_delta:
        return (
            _cut(side_a, sim, ceiling, split_delta)
            + _cut(side_b, sim, ceiling, split_delta)
        )
    return [members]


def cluster_surface(
    occurrences: Tuple[TypeOccurrence, ...],
    provider: SentenceEmbeddingProvider,
    threshold: float = AVG_LINK_THRESHOLD,
    split_delta: float = SPLIT_DELTA,
) -> Tuple[Tuple[TypeClusterRecord, ...], Tuple[WirRelation, ...]]:
    """Deterministic clustering of one surface's occurrences (criterion v2:
    ``threshold`` is the split ceiling; splits also need a cohesion gap)."""

    n = len(occurrences)
    sim: Dict[Tuple[int, int], float] = {}
    for i in range(n):
        for j in range(i + 1, n):
            sim[(i, j)] = occurrence_similarity(occurrences[i], occurrences[j], provider)

    clusters = _cut(tuple(range(n)), sim, threshold, split_delta)

    surface = occurrences[0].surface
    ordered = sorted(clusters, key=lambda c: (-len(c), occurrences[c[0]].occurrence_ref))
    records: List[TypeClusterRecord] = []
    relations: List[WirRelation] = []
    for cluster_index, members in enumerate(ordered):
        type_id = f"type:{surface}:{cluster_index}"
        internal = [
            sim[(min(i, j), max(i, j))]
            for k, i in enumerate(members)
            for j in members[k + 1:]
        ]
        records.append(
            TypeClusterRecord(
                type_id=type_id,
                surface=surface,
                member_refs=tuple(occurrences[i].occurrence_ref for i in members),
                member_count=len(members),
                mean_internal_similarity=(
                    round(sum(internal) / len(internal), 6) if internal else 1.0
                ),
            )
        )
        for i in members:
            mate_sims = [
                sim[(min(i, j), max(i, j))] for j in members if j != i
            ]
            evidence_sim = (
                round(sum(mate_sims) / len(mate_sims), 6) if mate_sims else 1.0
            )
            relations.append(
                WirRelation(
                    relation_id=f"rel:instance_of:{occurrences[i].occurrence_ref}:{type_id}",
                    relation_type=INSTANCE_OF_RELATION_TYPE,
                    source_object_id=occurrences[i].occurrence_ref,
                    target_object_id=type_id,
                    strength=evidence_sim,
                    evidence=(f"avg_member_similarity={evidence_sim}", "provisional"),
                )
            )
    return tuple(records), tuple(relations)


def build_type_clusters(
    texts: Sequence[str],
    provider: SentenceEmbeddingProvider,
    threshold: float = AVG_LINK_THRESHOLD,
    min_occurrences: int = MIN_OCCURRENCES,
    split_delta: float = SPLIT_DELTA,
) -> Tuple[
    Tuple[TypeClusterRecord, ...],
    Tuple[WirRelation, ...],
    Dict[str, Tuple[TypeOccurrence, ...]],
]:
    """Cluster every eligible surface across the given texts."""

    by_surface = collect_surface_occurrences(texts, min_occurrences)
    all_records: List[TypeClusterRecord] = []
    all_relations: List[WirRelation] = []
    for surface in sorted(by_surface):
        records, relations = cluster_surface(
            by_surface[surface], provider, threshold, split_delta
        )
        all_records.extend(records)
        all_relations.extend(relations)
    return tuple(all_records), tuple(all_relations), by_surface


__all__ = [
    "AVG_LINK_THRESHOLD",
    "INSTANCE_OF_RELATION_TYPE",
    "MIN_OCCURRENCES",
    "MIN_SIDE",
    "SPLIT_CEILING",
    "SPLIT_DELTA",
    "TYPE_CLUSTERS_VERSION",
    "TypeClusterRecord",
    "TypeOccurrence",
    "W_EMBEDDING",
    "W_SYMBOLIC",
    "build_type_clusters",
    "cluster_surface",
    "collect_surface_occurrences",
    "occurrence_similarity",
    "occurrence_similarities_to_members",
]
