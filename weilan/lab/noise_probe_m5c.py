"""M5c noise-probe library: does real-corpus noise mislead QA?

Reusable assertions for the verdict-item-2 (deferred OOV discount)
evidence. These run inside real_stream_m4c_check against the noisy store
it already builds (the 1000-news + 42-exam life), so the noisy store is
streamed exactly once. The clean baseline is not re-streamed: the M5a
(12/12) and M5b (10/10) suites already prove the clean store yields the
declared-correct answers, so checking the noisy store against those same
declared answers establishes clean == noisy transitively.

The mechanism under test is the recurrence gate: controlled facts have
multi-source support and readouts rank by source count first, so
single-source news noise should never rewrite an answer.
"""

from typing import Dict, List

from weilan.lab.question_m5b_check import QUESTIONS as M5B_QUESTIONS
from weilan.lab.readout_m5a_check import QUESTIONS as M5A_QUESTIONS, judge
from weilan.memory.deposition import recall_eligible
from weilan.speech.question import answer_question
from weilan.speech.readout import ask


def answers_match_declared(records: Dict, profiles: Dict) -> List[str]:
    """Return the questions whose noisy-store answer departs from the
    declared-correct answer (empty list == noise rewrote nothing)."""

    drift = []
    for name, kwargs, kind, expected in M5A_QUESTIONS:
        readout = ask(records, **kwargs)
        ok, _ = judge(readout, kind, expected)
        if not ok:
            drift.append(name)
    for text, kind, expected in M5B_QUESTIONS:
        readout = answer_question(records, text, profiles)
        if kind == "abstain":
            ok = readout.abstained
        else:
            ok = (
                not readout.abstained
                and readout.answers[0].answered_term == expected
            )
        if not ok:
            drift.append(text)
    return drift


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def certify_lineage_noisy(records: Dict) -> None:
    """Under contamination, every cited source must still contain the
    answer term and fixed query terms."""

    for name, kwargs, kind, _ in M5A_QUESTIONS:
        if kind == "abstain":
            continue
        readout = ask(records, **kwargs)
        if readout.abstained:
            continue
        fixed = [
            v for k, v in kwargs.items()
            if k in ("source_term", "target_term") and v is not None
        ]
        for answer in readout.answers:
            for source in answer.sources:
                text = source.sentence_ref.split(":", 2)[2]
                for term in [answer.answered_term] + fixed:
                    if term not in text:
                        raise CheckFailure(
                            f"under noise, lineage for {name} cites"
                            f" {text!r} missing {term!r}"
                        )


def trigger_stats(records: Dict, exam_texts: set) -> Dict:
    """Verdict-2 evidence: gate-passing noise and same-slot competition."""

    def is_noise(record) -> bool:
        for entry in record.lineage:
            if entry.sentence_ref.split(":", 2)[2] in exam_texts:
                return False
        return True

    gate_records = [r for r in records.values() if recall_eligible(r)]
    noise_gate = [r for r in gate_records if is_noise(r)]

    controlled_slots = set()
    for _, kwargs, _, _ in M5A_QUESTIONS:
        role = kwargs["role_type"]
        for term in (kwargs.get("source_term"), kwargs.get("target_term")):
            if term is not None:
                controlled_slots.add((role, term))

    competition = []
    for record in noise_gate:
        role, source, target, _ = record.content_key
        if (role, source) in controlled_slots or (role, target) in controlled_slots:
            competition.append(record.record_id)

    return {
        "total_records": len(records),
        "gate_records": len(gate_records),
        "noise_gate_records": len(noise_gate),
        "same_slot_competition": competition,
    }


def forged_red_record():
    """A high-source forged tuple that would outrank the real answer to
    'what is red' — used by the M4c guard self-test."""

    from weilan.memory.deposition import DepositionRecord, LineageEntry

    key = ("asserts_property_of", "红", "幽灵果", False)
    return key, DepositionRecord(
        record_id="rec:forged:red_ghost",
        content_key=key,
        strength=99.0,
        win_count=9,
        lineage=tuple(
            LineageEntry(f"sentence:s9{i}:红幽灵果很红", "attr:红:幽灵果", 1.0)
            for i in range(9)
        ),
    )


__all__ = [
    "CheckFailure",
    "answers_match_declared",
    "certify_lineage_noisy",
    "forged_red_record",
    "trigger_stats",
]
