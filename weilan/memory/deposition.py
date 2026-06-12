"""Deposition: competition winners become persistent semantic records.

A record's identity is its content tuple (role, source, target, negated) —
the 20.8f principle: ids never collide, content does. Strength is the sum of
winning margins; lineage keeps every win auditable. Deferred slots and
unknown winners deposit nothing: abstention leaves no sediment.

Recall admission (M3e): a record may enter recall only once its lineage
spans RECALL_MIN_SOURCES distinct sentences. The gate counts distinct
sources, never win_count or strength — replaying the same sentence grows
both, and a memory that promotes itself on replay is confirming itself.
Weak records stay in the store and keep accumulating; they just don't get
a seat in the co-presence set until a genuinely different sentence agrees.
"""

from dataclasses import dataclass, replace
from typing import Dict, Sequence, Tuple

from weilan.semantic_competition.recurrence import ContentKey
from weilan.semantic_competition.slot_competition import SlotCompetitionResult

DEPOSITION_VERSION = "deposition_m3a.v1"

# CALIBRATION_PARAM (declared in specs/M3_deposition_design.md M3e section
# before any run): recall admission requires this many distinct source
# sentences in a record's lineage.
RECALL_MIN_SOURCES = 2


@dataclass(frozen=True)
class LineageEntry:
    sentence_ref: str
    slot_key: str
    margin: float


@dataclass(frozen=True)
class DepositionRecord:
    record_id: str
    content_key: ContentKey
    strength: float
    win_count: int
    lineage: Tuple[LineageEntry, ...]


def record_id_for(key: ContentKey) -> str:
    role, source, target, negated = key
    return f"rec:{role}:{source}:{target}:{'neg' if negated else 'pos'}"


def distinct_source_count(record: DepositionRecord) -> int:
    """How many different sentences this record's lineage spans."""

    return len({entry.sentence_ref for entry in record.lineage})


def recall_eligible(record: DepositionRecord) -> bool:
    """Recurrence gate: recall admits only multi-source records."""

    return distinct_source_count(record) >= RECALL_MIN_SOURCES


def deposit_winners(
    records: Dict[ContentKey, DepositionRecord],
    slot_results: Sequence[SlotCompetitionResult],
) -> Dict[ContentKey, DepositionRecord]:
    """Return an updated record map with this run's winners deposited."""

    updated = dict(records)
    for result in slot_results:
        if result.deferred:
            continue
        winner = next(
            c for c in result.candidates if c.candidate_id == result.final_winner_id
        )
        if winner.role_type == "unknown_or_defer":
            continue
        key: ContentKey = (
            winner.role_type,
            winner.source_term,
            winner.target_term,
            winner.negated,
        )
        margin = round(result.margin_final, 6)
        entry = LineageEntry(
            sentence_ref=result.sentence_ref,
            slot_key=result.slot_key,
            margin=margin,
        )
        existing = updated.get(key)
        if existing is None:
            updated[key] = DepositionRecord(
                record_id=record_id_for(key),
                content_key=key,
                strength=margin,
                win_count=1,
                lineage=(entry,),
            )
        else:
            updated[key] = replace(
                existing,
                strength=round(existing.strength + margin, 6),
                win_count=existing.win_count + 1,
                lineage=existing.lineage + (entry,),
            )
    return updated


__all__ = [
    "DEPOSITION_VERSION",
    "DepositionRecord",
    "LineageEntry",
    "RECALL_MIN_SOURCES",
    "deposit_winners",
    "distinct_source_count",
    "recall_eligible",
    "record_id_for",
]
