"""Structured readout (M5a): ask the deposition store, get lineage-bearing
answers.

A query fixes a role type and any subset of {source_term, target_term,
negated}; the unfixed term position is the wh-slot. Matching records
become answers ranked by the declared global order — distinct source
count first (recurrence over corroboration), then strength, then term —
never tuned per question. An optional same-sentence condition joins
through lineage: an answer survives only if it shares at least one
source sentence with the conditioning tuple's record.

Zero matches yield an explicit abstention with a reason. The mouth never
guesses and never generates.
"""

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from weilan.memory.deposition import (
    DepositionRecord,
    distinct_source_count,
    recall_eligible,
)

READOUT_VERSION = "speech_readout_m5a.v1"


@dataclass(frozen=True)
class AnswerSource:
    sentence_ref: str
    slot_key: str
    margin: float


@dataclass(frozen=True)
class Answer:
    role_type: str
    source_term: str
    target_term: str
    negated: bool
    answered_term: str
    strength: float
    win_count: int
    source_count: int
    gate_passed: bool
    sources: Tuple[AnswerSource, ...]


@dataclass(frozen=True)
class Readout:
    role_type: str
    queried_source: Optional[str]
    queried_target: Optional[str]
    negated: bool
    answers: Tuple[Answer, ...]
    abstained: bool
    reason: str


def _record_sentences(record: DepositionRecord) -> set:
    return {entry.sentence_ref for entry in record.lineage}


def ask(
    records: Dict,
    role_type: str,
    source_term: Optional[str] = None,
    target_term: Optional[str] = None,
    negated: bool = False,
    same_sentence_as: Optional[Tuple[str, str, str, bool]] = None,
) -> Readout:
    """Query the store. The unfixed term position is the wh-slot; with
    both terms fixed this is an existence question."""

    join_sentences = None
    if same_sentence_as is not None:
        join_record = records.get(same_sentence_as)
        join_sentences = (
            _record_sentences(join_record) if join_record is not None else set()
        )

    answers = []
    for key, record in records.items():
        key_role, key_source, key_target, key_negated = key
        if key_role != role_type or key_negated != negated:
            continue
        if source_term is not None and key_source != source_term:
            continue
        if target_term is not None and key_target != target_term:
            continue
        if join_sentences is not None and not (
            _record_sentences(record) & join_sentences
        ):
            continue
        answered = key_source if source_term is None else key_target
        answers.append(
            Answer(
                role_type=key_role,
                source_term=key_source,
                target_term=key_target,
                negated=key_negated,
                answered_term=answered,
                strength=record.strength,
                win_count=record.win_count,
                source_count=distinct_source_count(record),
                gate_passed=recall_eligible(record),
                sources=tuple(
                    AnswerSource(
                        sentence_ref=entry.sentence_ref,
                        slot_key=entry.slot_key,
                        margin=entry.margin,
                    )
                    for entry in record.lineage
                ),
            )
        )

    answers.sort(
        key=lambda a: (-a.source_count, -a.strength, a.answered_term)
    )
    if not answers:
        return Readout(
            role_type=role_type,
            queried_source=source_term,
            queried_target=target_term,
            negated=negated,
            answers=(),
            abstained=True,
            reason="no_deposited_evidence",
        )
    return Readout(
        role_type=role_type,
        queried_source=source_term,
        queried_target=target_term,
        negated=negated,
        answers=tuple(answers),
        abstained=False,
        reason="readout",
    )


__all__ = [
    "READOUT_VERSION",
    "Answer",
    "AnswerSource",
    "Readout",
    "ask",
]
