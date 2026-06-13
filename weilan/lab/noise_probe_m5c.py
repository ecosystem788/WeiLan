"""M5c noise-probe library: does real-corpus noise mislead QA?

Reusable assertions for the verdict-item-2 (deferred OOV discount)
evidence. These run against M4c's cold-pass noisy snapshot (1000-news +
first 42-exam life, before the replay strengthens controlled facts), so
the noisy store is streamed exactly once. The clean baseline is not
re-streamed: the M5a (12/12) and M5b (10/10) suites already prove the
clean store yields the declared-correct answers, so checking the noisy
store against those same declared answers establishes clean == noisy
transitively.

The mechanism under test is the recurrence gate: controlled facts have
multi-source support and readouts rank by source count first, so
single-source news noise should never rewrite an answer.
"""

from typing import Dict, Iterable, List

from weilan.lab.question_m5b_check import QUESTIONS as M5B_QUESTIONS
from weilan.lab.readout_m5a_check import QUESTIONS as M5A_QUESTIONS, judge
from weilan.memory.deposition import recall_eligible
from weilan.speech.question import answer_question, parse_question
from weilan.speech.readout import Readout, ask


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


def _fixed_terms(*terms) -> List[str]:
    seen = set()
    fixed = []
    for term in terms:
        if term is not None and term not in seen:
            seen.add(term)
            fixed.append(term)
    return fixed


def _certify_readout_lineage(label: str, readout: Readout, fixed: Iterable[str]) -> None:
    for answer in readout.answers:
        for source in answer.sources:
            text = source.sentence_ref.split(":", 2)[2]
            for term in [answer.answered_term, *fixed]:
                if term not in text:
                    raise CheckFailure(
                        f"under noise, lineage for {label} cites"
                        f" {text!r} missing {term!r}"
                    )


def certify_lineage_noisy(records: Dict, profiles: Dict) -> None:
    """Under contamination, every cited source for all 22 questions must
    still contain the answer term and fixed query terms."""

    for name, kwargs, kind, _ in M5A_QUESTIONS:
        if kind == "abstain":
            continue
        readout = ask(records, **kwargs)
        if readout.abstained:
            continue
        fixed = _fixed_terms(kwargs.get("source_term"), kwargs.get("target_term"))
        _certify_readout_lineage(name, readout, fixed)

    for text, kind, _ in M5B_QUESTIONS:
        if kind == "abstain":
            continue
        query = parse_question(text, profiles)
        readout = answer_question(records, text, profiles)
        if readout.abstained:
            continue
        join_terms = query.same_sentence_as[1:3] if query.same_sentence_as else ()
        fixed = _fixed_terms(query.source_term, query.target_term, *join_terms)
        _certify_readout_lineage(text, readout, fixed)


def trigger_stats(records: Dict, exam_texts: set, profiles: Dict = None) -> Dict:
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
        if kwargs.get("source_term") is not None:
            controlled_slots.add((role, "source", kwargs["source_term"]))
        if kwargs.get("target_term") is not None:
            controlled_slots.add((role, "target", kwargs["target_term"]))
        join = kwargs.get("same_sentence_as")
        if join is not None:
            join_role, join_source, join_target, _ = join
            controlled_slots.add((join_role, "source", join_source))
            controlled_slots.add((join_role, "target", join_target))

    if profiles is not None:
        for text, _, _ in M5B_QUESTIONS:
            query = parse_question(text, profiles)
            if query.source_term is not None:
                controlled_slots.add((query.role_type, "source", query.source_term))
            if query.target_term is not None:
                controlled_slots.add((query.role_type, "target", query.target_term))
            if query.same_sentence_as is not None:
                join_role, join_source, join_target, _ = query.same_sentence_as
                controlled_slots.add((join_role, "source", join_source))
                controlled_slots.add((join_role, "target", join_target))

    competition = []
    for record in noise_gate:
        role, source, target, _ = record.content_key
        if (
            (role, "source", source) in controlled_slots
            or (role, "target", target) in controlled_slots
        ):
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


def enforce_trigger_stats(stats: Dict) -> None:
    required = {
        "total_records",
        "gate_records",
        "noise_gate_records",
        "same_slot_competition",
    }
    missing = sorted(required - set(stats))
    if missing:
        raise CheckFailure(f"trigger stats missing fields: {missing}")
    if stats["total_records"] <= 0:
        raise CheckFailure("trigger stats saw no records")
    if stats["gate_records"] <= 0:
        raise CheckFailure("trigger stats saw no gate-passing records")


__all__ = [
    "CheckFailure",
    "answers_match_declared",
    "certify_lineage_noisy",
    "enforce_trigger_stats",
    "forged_red_record",
    "trigger_stats",
]
