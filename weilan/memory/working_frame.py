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

from weilan.language_ingress.embedding_provider import SentenceEmbeddingProvider
from weilan.language_ingress.marker_lexicon import is_marker
from weilan.language_ingress.tokenizer import tokenize
from weilan.memory.deposition import DepositionRecord, recall_eligible
from weilan.memory.type_clusters import (
    AVG_LINK_THRESHOLD,
    INSTANCE_OF_RELATION_TYPE,
    TypeClusterRecord,
    TypeOccurrence,
    occurrence_similarity,
)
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
        sims = [
            occurrence_similarity(occurrence, member, provider)
            for member in members
        ]
        scored.append((sum(sims) / len(sims), record.type_id))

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
) -> WorkingFrame:
    """Assemble the co-presence set for one sentence, from stores alone."""

    occurrences = sentence_occurrences(text, sentence_ref)
    surfaces = {occurrence.surface for occurrence in occurrences}
    recalled_types = tuple(
        record for record in type_records if record.surface in surfaces
    )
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
        )
        for occurrence in occurrences
    )
    return WorkingFrame(
        frame_ref=f"frame:{sentence_ref}",
        sentence_text=text,
        occurrences=occurrences,
        recalled_types=recalled_types,
        recalled_winners=recall_winner_records(occurrences, deposition_records),
        assignments=assignments,
    )


__all__ = [
    "RecallAssignment",
    "WORKING_FRAME_VERSION",
    "WorkingFrame",
    "build_working_frame",
    "recall_type_assignment",
    "recall_winner_records",
    "sentence_occurrences",
]
