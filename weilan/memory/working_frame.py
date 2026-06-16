"""Working Frame v0 (M3d): recall co-presence when processing a sentence.

Processing a sentence assembles a co-presence set — the sentence's own
occurrences, plus what memory recalls about them: type records (with their
member occurrence contexts) from the type store, and winner tuples from the
deposition store that share a content term with the sentence. New occurrences
are assigned to existing types by recall: average blended similarity to a
cluster's stored members, gated by the same global threshold that built the
clusters. Below the gate, or on a tie, or for surfaces memory has never
clustered, the frame abstains — guessing leaves no structure.

Frames do not persist: only the deposition store and the type store survive
the night. Recall assignments are provisional evidence (revisable by later
symbolic competition), never authority. This module sees raw text and store
contents only; annotation fields never enter. All parameters are the global
calibration constants declared in type_clusters — nothing new is tuned here.
"""

from dataclasses import dataclass
from typing import Dict, Optional, Sequence, Tuple

from weilan.language_ingress.embedding_provider import SentenceEmbeddingProvider, cosine
from weilan.language_ingress.marker_lexicon import is_marker
from weilan.language_ingress.tokenizer import tokenize
from weilan.memory.deposition import DepositionRecord, recall_eligible
from weilan.memory.type_clusters import (
    AVG_LINK_THRESHOLD,
    INSTANCE_OF_RELATION_TYPE,
    TypeClusterRecord,
    TypeOccurrence,
    W_EMBEDDING,
    W_SYMBOLIC,
    _jaccard,
    occurrence_similarities_to_members,
)
from weilan.semantic_competition.recurrence import ContentKey
from weilan.wir.relation import WirRelation

WORKING_FRAME_VERSION = "working_frame_m3d.v1"

_TIE_EPSILON = 1e-9


@dataclass(frozen=True)
class RecallAssignment:
    """One frame occurrence's recall verdict: a type, or an honest abstention."""

    occurrence_ref: str
    surface: str
    type_id: Optional[str]
    similarity: float
    abstained: bool
    reason: str
    relation: Optional[WirRelation]


@dataclass(frozen=True)
class WorkingFrame:
    frame_ref: str
    sentence_text: str
    occurrences: Tuple[TypeOccurrence, ...]
    recalled_types: Tuple[TypeClusterRecord, ...]
    recalled_winners: Tuple[DepositionRecord, ...]
    assignments: Tuple[RecallAssignment, ...]


class TypeRecallIndex:
    """Exact surface index over type records.

    Multi-surface queries return records in the original global type_records
    order, matching the full-scan filter exactly.
    """

    def __init__(self, type_records: Sequence[TypeClusterRecord]) -> None:
        self._rank = {record.type_id: i for i, record in enumerate(type_records)}
        by_surface: Dict[str, list] = {}
        for record in type_records:
            by_surface.setdefault(record.surface, []).append(record)
        self._by_surface = {
            surface: tuple(records) for surface, records in by_surface.items()
        }

    def recalled_types(self, surfaces) -> Tuple[TypeClusterRecord, ...]:
        records = []
        for surface in surfaces:
            records.extend(self._by_surface.get(surface, ()))
        records.sort(key=lambda record: self._rank[record.type_id])
        return tuple(records)


class WinnerRecallIndex:
    """Exact term index over recall-eligible deposition records."""

    def __init__(self, deposition_records: Dict[ContentKey, DepositionRecord]) -> None:
        self._records: Dict[ContentKey, DepositionRecord] = dict(deposition_records)
        self._by_term: Dict[str, set] = {}
        for key, record in self._records.items():
            self.upsert(key, record)

    def _remove_key(self, key: ContentKey) -> None:
        for term in (key[1], key[2]):
            bucket = self._by_term.get(term)
            if bucket is None:
                continue
            bucket.discard(key)
            if not bucket:
                self._by_term.pop(term, None)

    def upsert(self, key: ContentKey, record: DepositionRecord) -> None:
        self._records[key] = record
        self._remove_key(key)
        if not recall_eligible(record):
            return
        self._by_term.setdefault(key[1], set()).add(key)
        self._by_term.setdefault(key[2], set()).add(key)

    def recalled_winners(self, terms) -> Tuple[DepositionRecord, ...]:
        keys = self.candidate_keys(terms)
        records = [self._records[key] for key in keys]
        return tuple(sorted(records, key=lambda record: record.record_id))

    def candidate_keys(self, terms) -> set:
        keys = set()
        for term in terms:
            keys.update(self._by_term.get(term, ()))
        return keys


def sentence_occurrences(text: str, sentence_ref: str) -> Tuple[TypeOccurrence, ...]:
    """Extract the sentence's non-marker occurrences with symbolic context."""

    tokens = tuple(token.text for token in tokenize(text))
    occurrences = []
    for surface in sorted(set(tokens)):
        if is_marker(surface):
            continue
        context = tuple(t for t in tokens if t != surface and not is_marker(t))
        occurrences.append(
            TypeOccurrence(
                occurrence_ref=f"occ:{sentence_ref}:{surface}",
                surface=surface,
                sentence_index=-1,
                sentence_text=text,
                context_tokens=context,
            )
        )
    return tuple(occurrences)


def recall_type_assignment(
    occurrence: TypeOccurrence,
    surface_types: Sequence[TypeClusterRecord],
    member_occurrences: Dict[str, TypeOccurrence],
    provider: SentenceEmbeddingProvider,
    threshold: float = AVG_LINK_THRESHOLD,
    use_numpy: bool = True,
    use_member_avg: bool = False,
) -> RecallAssignment:
    """Assign one occurrence to a stored type, or abstain.

    Average blended similarity to each cluster's stored members (same blend
    and threshold the clusters were built with); best cluster wins only if it
    clears the threshold and has no tie.
    """

    scored = []
    for record in surface_types:
        members = [
            member_occurrences[ref]
            for ref in record.member_refs
            if ref in member_occurrences
        ]
        if not members:
            continue
        if record.centroid and not use_member_avg:
            # WALL-2c-adopt V1: embedding scored once against the persisted
            # centroid (O(1), no per-member re-embed); symbolic stays the exact
            # average jaccard over members (only the embedding wall is cut).
            occ_vec = provider.vector(occurrence.sentence_text)
            emb = max(0.0, cosine(occ_vec, record.centroid))
            sym = sum(
                _jaccard(occurrence.context_tokens, m.context_tokens) for m in members
            ) / len(members)
            score = W_EMBEDDING * emb + W_SYMBOLIC * sym
        else:
            sims = occurrence_similarities_to_members(
                occurrence, members, provider, use_numpy=use_numpy
            )
            score = sum(sims) / len(sims)
        scored.append((score, record.type_id))

    if not scored:
        return RecallAssignment(
            occurrence_ref=occurrence.occurrence_ref,
            surface=occurrence.surface,
            type_id=None,
            similarity=0.0,
            abstained=True,
            reason="no_stored_types",
            relation=None,
        )

    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    best_sim, best_type = scored[0]
    if best_sim < threshold:
        return RecallAssignment(
            occurrence_ref=occurrence.occurrence_ref,
            surface=occurrence.surface,
            type_id=None,
            similarity=round(best_sim, 6),
            abstained=True,
            reason="below_threshold",
            relation=None,
        )
    if len(scored) > 1 and scored[1][0] >= best_sim - _TIE_EPSILON:
        return RecallAssignment(
            occurrence_ref=occurrence.occurrence_ref,
            surface=occurrence.surface,
            type_id=None,
            similarity=round(best_sim, 6),
            abstained=True,
            reason="tie",
            relation=None,
        )

    evidence_sim = round(best_sim, 6)
    relation = WirRelation(
        relation_id=(
            f"rel:instance_of:{occurrence.occurrence_ref}:{best_type}"
        ),
        relation_type=INSTANCE_OF_RELATION_TYPE,
        source_object_id=occurrence.occurrence_ref,
        target_object_id=best_type,
        strength=evidence_sim,
        evidence=(f"recall_avg_member_similarity={evidence_sim}", "provisional"),
    )
    return RecallAssignment(
        occurrence_ref=occurrence.occurrence_ref,
        surface=occurrence.surface,
        type_id=best_type,
        similarity=evidence_sim,
        abstained=False,
        reason="recall",
        relation=relation,
    )


def recall_winner_records(
    occurrences: Tuple[TypeOccurrence, ...],
    deposition_records: Dict,
) -> Tuple[DepositionRecord, ...]:
    """Winner tuples sharing a source/target term with the sentence.

    Gated by the M3e recurrence floor: single-source records stay in the
    store but are not recalled into the co-presence set.
    """

    terms = {occurrence.surface for occurrence in occurrences}
    recalled = [
        record
        for key, record in deposition_records.items()
        if (key[1] in terms or key[2] in terms) and recall_eligible(record)
    ]
    return tuple(sorted(recalled, key=lambda record: record.record_id))


def build_working_frame(
    text: str,
    sentence_ref: str,
    type_records: Sequence[TypeClusterRecord],
    member_occurrences: Dict[str, TypeOccurrence],
    deposition_records: Dict,
    provider: SentenceEmbeddingProvider,
    threshold: float = AVG_LINK_THRESHOLD,
    type_index: Optional[TypeRecallIndex] = None,
    winner_index: Optional[WinnerRecallIndex] = None,
    recall_use_numpy: bool = True,
    recall_use_member_avg: bool = False,
) -> WorkingFrame:
    """Assemble the co-presence set for one sentence, from stores alone."""

    occurrences = sentence_occurrences(text, sentence_ref)
    surfaces = {occurrence.surface for occurrence in occurrences}
    if type_index is None:
        recalled_types = tuple(
            record for record in type_records if record.surface in surfaces
        )
    else:
        recalled_types = type_index.recalled_types(surfaces)
    by_surface: Dict[str, list] = {}
    for record in recalled_types:
        by_surface.setdefault(record.surface, []).append(record)
    assignments = tuple(
        recall_type_assignment(
            occurrence,
            by_surface.get(occurrence.surface, ()),
            member_occurrences,
            provider,
            threshold,
            use_numpy=recall_use_numpy,
            use_member_avg=recall_use_member_avg,
        )
        for occurrence in occurrences
    )
    return WorkingFrame(
        frame_ref=f"frame:{sentence_ref}",
        sentence_text=text,
        occurrences=occurrences,
        recalled_types=recalled_types,
        recalled_winners=(
            recall_winner_records(occurrences, deposition_records)
            if winner_index is None
            else winner_index.recalled_winners(surfaces)
        ),
        assignments=assignments,
    )


__all__ = [
    "RecallAssignment",
    "TypeRecallIndex",
    "WORKING_FRAME_VERSION",
    "WinnerRecallIndex",
    "WorkingFrame",
    "build_working_frame",
    "recall_type_assignment",
    "recall_winner_records",
    "occurrence_similarities_to_members",
    "sentence_occurrences",
]
