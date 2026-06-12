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
MIN_OCCURRENCES = 4
W_EMBEDDING = 0.7
W_SYMBOLIC = 0.3
AVG_LINK_THRESHOLD = 0.46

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


def cluster_surface(
    occurrences: Tuple[TypeOccurrence, ...],
    provider: SentenceEmbeddingProvider,
    threshold: float = AVG_LINK_THRESHOLD,
) -> Tuple[Tuple[TypeClusterRecord, ...], Tuple[WirRelation, ...]]:
    """Deterministic average-linkage clustering of one surface's occurrences."""

    n = len(occurrences)
    sim: Dict[Tuple[int, int], float] = {}
    for i in range(n):
        for j in range(i + 1, n):
            sim[(i, j)] = occurrence_similarity(occurrences[i], occurrences[j], provider)

    clusters: List[Tuple[int, ...]] = [(i,) for i in range(n)]
    while len(clusters) > 1:
        best: Tuple[float, int, int] = (-1.0, -1, -1)
        for a in range(len(clusters)):
            for b in range(a + 1, len(clusters)):
                link = _average_link(clusters[a], clusters[b], sim)
                if link > best[0] + 1e-12:
                    best = (link, a, b)
        if best[0] < threshold:
            break
        _, a, b = best
        merged = tuple(sorted(clusters[a] + clusters[b]))
        clusters = [c for k, c in enumerate(clusters) if k not in (a, b)]
        clusters.append(merged)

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
        records, relations = cluster_surface(by_surface[surface], provider, threshold)
        all_records.extend(records)
        all_relations.extend(relations)
    return tuple(all_records), tuple(all_relations), by_surface


__all__ = [
    "AVG_LINK_THRESHOLD",
    "INSTANCE_OF_RELATION_TYPE",
    "MIN_OCCURRENCES",
    "TYPE_CLUSTERS_VERSION",
    "TypeClusterRecord",
    "TypeOccurrence",
    "W_EMBEDDING",
    "W_SYMBOLIC",
    "build_type_clusters",
    "cluster_surface",
    "collect_surface_occurrences",
    "occurrence_similarity",
]
