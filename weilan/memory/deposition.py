"""Deposition: competition winners become persistent semantic records.

A record's identity is its content tuple (role, source, target, negated) —
the 20.8f principle: ids never collide, content does. Strength is the sum of
winning margins; lineage keeps every win auditable. Deferred slots and
unknown winners deposit nothing: abstention leaves no sediment.
"""

from dataclasses import dataclass, replace
from typing import Dict, Sequence, Tuple

from weilan.semantic_competition.recurrence import ContentKey
from weilan.semantic_competition.slot_competition import SlotCompetitionResult

DEPOSITION_VERSION = "deposition_m3a.v1"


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
    "deposit_winners",
    "record_id_for",
]
