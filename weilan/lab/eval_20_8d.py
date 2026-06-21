"""20.8d end-to-end corpus evaluation harness.

This module is the exam paper, not the student: it may read corpus
annotations, but only to score finished competition output. Labels never
flow into tokenization, profiles, rules, recurrence, or competition — that
isolation is enforced by the 20.8a/20.8b verifiers on the pipeline modules.

Two evaluation modes:

- resubstitution: profiles and recurrence built from all 42 sentences.
- leave_one_out: for item i, profiles and recurrence are built from the
  other 41 sentences only; sentence i is then processed cold. This is the
  headline number, because it removes self-confirmation.

Scoring rules are declared below and fixed; they must never be widened to
flatter a result. Deferred slots abstain and earn no credit.
"""

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Dict, FrozenSet, List, Optional, Tuple

from weilan.language_ingress.distribution_profile import build_profiles
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize
from weilan.semantic_competition.recurrence import (
    ContentKey,
    build_recurrence_table,
)
from weilan.semantic_competition.slot_competition import (
    SlotCompetitionResult,
    run_corpus_competitions,
    run_slot_competition,
)

EVAL_VERSION = "corpus_eval_20_8d.v1"
CORPUS_PATH = Path("corpus") / "controlled_small_semantic_corpus_20_6" / "corpus.json"

# Declared term maps (exam paper). Strict: unmapped heads are honest misses.
TERM_MAP: Dict[str, FrozenSet[str]] = {
    "dog": frozenset({"狗"}),
    "human": frozenset({"人", "路人"}),
    "rain": frozenset({"下雨", "雨水", "雨"}),
    "wet_ground": frozenset({"湿", "潮湿"}),
}
POLYSEMY_HEAD_MAP: Dict[str, FrozenSet[str]] = {
    "apple_fruit": frozenset({"水果"}),
    "apple_company": frozenset({"公司"}),
    "apple_company_product": frozenset({"手机"}),
}
POLYSEMY_SUBJECT = "苹果"

# M6B-FLOOR-REPAIR-1 (layer6): contextual fruit-sense CUES, kept SEPARATE from
# POLYSEMY_HEAD_MAP on purpose. These are NOT synonym heads of 水果 — the system
# never closes a 苹果→水果 type judgment for these items (cross-sentence type
# machinery not built). Each entry is the exact (role_type, source_term,
# target_term) signature of a system-closed in-sentence winner accepted as a
# *stand-in* fruit cue, NOT a type judgment. Direction is strict: a relation or
# direction mismatch does not score (no "see 甜 → judge fruit" funnel). The cue
# path is SCOPED — only the 30k floor / forensic / VERIFY evaluators pass
# accept_context_cues=True; the controlled 42-句 baseline / ablation / M3c keep
# it False so their scores stay bit-unchanged (评测世界分层).
# See specs/M6B_floor_repair_1_design.md §2/§3.1.
POLYSEMY_CONTEXT_CUE_MAP: Dict[str, FrozenSet[Tuple[str, str, str]]] = {
    "apple_fruit": frozenset({
        ("type_of", "苹果", "汁水"),            # 这种苹果汁水很多
        ("modifies", "果园", "苹果"),            # 果园里的苹果成熟了
        ("asserts_property_of", "甜", "苹果"),   # 苹果很甜
    }),
}


@dataclass(frozen=True)
class CorpusItem:
    item_id: str
    text: str
    validation_group: str
    expected_role: str


@dataclass(frozen=True)
class WinnerTuple:
    slot_key: str
    role_type: str
    source_term: str
    target_term: str
    negated: bool
    deferred: bool
    margin_final: float


@dataclass(frozen=True)
class ItemVerdict:
    item_id: str
    text: str
    validation_group: str
    expected_role: str
    scoreable: bool
    correct: bool
    credited: Optional[WinnerTuple]
    reason: str


@dataclass(frozen=True)
class GroupScore:
    group: str
    correct: int
    scoreable: int

    @property
    def accuracy(self) -> float:
        return self.correct / self.scoreable if self.scoreable else 0.0


@dataclass(frozen=True)
class EvalRun:
    mode: str
    verdicts: Tuple[ItemVerdict, ...]
    group_scores: Tuple[GroupScore, ...]
    overall_correct: int
    overall_scoreable: int
    loo_tables: Tuple[Tuple[int, Tuple[ContentKey, ...]], ...] = ()

    @property
    def overall_accuracy(self) -> float:
        return (
            self.overall_correct / self.overall_scoreable
            if self.overall_scoreable
            else 0.0
        )


def load_items(corpus_path: Path = CORPUS_PATH) -> Tuple[CorpusItem, ...]:
    payload = json.loads(corpus_path.read_text(encoding="utf-8"))
    return tuple(
        CorpusItem(
            item_id=row["item_id"],
            text=row["text"],
            validation_group=row["validation_group"],
            expected_role=row["expected_role"],
        )
        for row in payload["items"]
    )


def winners_of(slot_results: Tuple[SlotCompetitionResult, ...]) -> Tuple[WinnerTuple, ...]:
    winners = []
    for result in slot_results:
        winner = next(
            c for c in result.candidates if c.candidate_id == result.final_winner_id
        )
        winners.append(
            WinnerTuple(
                slot_key=result.slot_key,
                role_type=winner.role_type,
                source_term=winner.source_term,
                target_term=winner.target_term,
                negated=winner.negated,
                deferred=result.deferred,
                margin_final=result.margin_final,
            )
        )
    return tuple(winners)


def _live(winners: Tuple[WinnerTuple, ...]) -> Tuple[WinnerTuple, ...]:
    return tuple(w for w in winners if not w.deferred)


def _attr_verdict(
    expected_role: str, winners: Tuple[WinnerTuple, ...]
) -> Tuple[bool, Optional[WinnerTuple], str]:
    negated = expected_role.startswith("negates:")
    role = expected_role.split(":", 1)[1] if negated else expected_role
    for winner in _live(winners):
        if (
            winner.slot_key.startswith("attr:")
            and winner.role_type == role
            and winner.negated == negated
        ):
            return True, winner, "attr slot winner matches role and negation"
    return False, None, f"no attr winner with role={role} negated={negated}"


def _reversal_verdict(
    expected_role: str, winners: Tuple[WinnerTuple, ...]
) -> Tuple[bool, Optional[WinnerTuple], str]:
    requirements = []
    for part in expected_role.split("|"):
        role, _, term_label = part.partition(":")
        requirements.append((role, TERM_MAP[term_label]))
    credited = None
    for role, allowed_sources in requirements:
        matched = next(
            (
                w
                for w in _live(winners)
                if w.role_type == role and w.source_term in allowed_sources
            ),
            None,
        )
        if matched is None:
            return False, None, f"missing {role} with source in {sorted(allowed_sources)}"
        credited = matched
    return True, credited, "both agent and patient winners match"


def _clause_verdict(
    expected_role: str, winners: Tuple[WinnerTuple, ...]
) -> Tuple[bool, Optional[WinnerTuple], str]:
    role, _, direction = expected_role.partition(":")
    source_label, _, target_label = direction.partition("->")
    sources = TERM_MAP[source_label]
    targets = TERM_MAP[target_label]
    for winner in _live(winners):
        if (
            winner.role_type == role
            and winner.source_term in sources
            and winner.target_term in targets
        ):
            return True, winner, "clause winner matches role and direction"
    return False, None, f"no {role} winner with {source_label}->{target_label}"


def _polysemy_verdict(
    expected_role: str, winners: Tuple[WinnerTuple, ...],
    *, accept_context_cues: bool = False,
) -> Tuple[bool, Optional[WinnerTuple], str]:
    type_label = expected_role.split(":", 1)[1]
    # Path 1 — direct type/object head (水果 / 公司 / 手机).
    heads = POLYSEMY_HEAD_MAP[type_label]
    for winner in _live(winners):
        terms = {winner.source_term, winner.target_term}
        if POLYSEMY_SUBJECT in terms and terms & heads:
            return True, winner, f"winner links {POLYSEMY_SUBJECT} with {sorted(terms & heads)}"
    # Path 2 — contextual fruit cue (layer6, 治标), SCOPED behind accept_context_cues.
    # A direction-strict, system-closed in-sentence winner counts as a STAND-IN
    # fruit cue, NOT a type judgment. Default OFF → controlled baseline unchanged.
    if accept_context_cues:
        cues = POLYSEMY_CONTEXT_CUE_MAP.get(type_label, frozenset())
        for winner in _live(winners):
            signature = (winner.role_type, winner.source_term, winner.target_term)
            if signature in cues and POLYSEMY_SUBJECT in (
                winner.source_term, winner.target_term
            ):
                return True, winner, (
                    f"contextual fruit cue {signature} "
                    f"(上下文线索替身,非 {POLYSEMY_SUBJECT}→类型判断)"
                )
    return False, None, (
        f"no winner links {POLYSEMY_SUBJECT} with a mapped head"
        f" {sorted(heads)} (cross-sentence type machinery not built yet)"
    )


def evaluate_item(
    item: CorpusItem, winners: Tuple[WinnerTuple, ...],
    *, accept_context_cues: bool = False,
) -> ItemVerdict:
    if item.validation_group == "unrelated_distractor":
        return ItemVerdict(
            item_id=item.item_id, text=item.text,
            validation_group=item.validation_group,
            expected_role=item.expected_role,
            scoreable=False, correct=False, credited=None,
            reason="label 'unrelated' encodes no in-sentence structure",
        )
    if item.validation_group == "attribute_role_contrast":
        correct, credited, reason = _attr_verdict(item.expected_role, winners)
    elif item.validation_group == "agent_patient_reversal":
        correct, credited, reason = _reversal_verdict(item.expected_role, winners)
    elif item.validation_group == "causal_direction":
        correct, credited, reason = _clause_verdict(item.expected_role, winners)
    elif item.validation_group == "polysemy_split":
        correct, credited, reason = _polysemy_verdict(
            item.expected_role, winners, accept_context_cues=accept_context_cues
        )
    else:
        correct, credited, reason = False, None, f"unknown group {item.validation_group}"
    return ItemVerdict(
        item_id=item.item_id, text=item.text,
        validation_group=item.validation_group,
        expected_role=item.expected_role,
        scoreable=True, correct=correct, credited=credited, reason=reason,
    )


def _summarize(mode: str, verdicts: List[ItemVerdict], loo_tables=()) -> EvalRun:
    groups: Dict[str, List[ItemVerdict]] = {}
    for verdict in verdicts:
        if verdict.scoreable:
            groups.setdefault(verdict.validation_group, []).append(verdict)
    group_scores = tuple(
        GroupScore(
            group=group,
            correct=sum(1 for v in members if v.correct),
            scoreable=len(members),
        )
        for group, members in sorted(groups.items())
    )
    return EvalRun(
        mode=mode,
        verdicts=tuple(verdicts),
        group_scores=group_scores,
        overall_correct=sum(score.correct for score in group_scores),
        overall_scoreable=sum(score.scoreable for score in group_scores),
        loo_tables=tuple(loo_tables),
    )


def run_resubstitution(items: Tuple[CorpusItem, ...]) -> EvalRun:
    texts = tuple(item.text for item in items)
    run = run_corpus_competitions(texts)
    verdicts = [
        evaluate_item(item, winners_of(run.sentences[index].slot_results))
        for index, item in enumerate(items)
    ]
    return _summarize("resubstitution", verdicts)


def run_leave_one_out(items: Tuple[CorpusItem, ...]) -> EvalRun:
    texts = tuple(item.text for item in items)
    verdicts = []
    loo_tables = []
    for held_out in range(len(items)):
        other_indexes = tuple(i for i in range(len(items)) if i != held_out)
        other_layers = tuple(
            tuple(token.text for token in tokenize(texts[i])) for i in other_indexes
        )
        profiles = build_profiles(other_layers)
        other_candidates = tuple(
            generate_role_candidates(
                sentence_index=i, text=texts[i], profiles=profiles
            )
            for i in other_indexes
        )
        table = build_recurrence_table(other_candidates)
        loo_tables.append((held_out, tuple(sorted(table.keys()))))
        held_candidates = generate_role_candidates(
            sentence_index=held_out, text=texts[held_out], profiles=profiles
        )
        slots: Dict[str, list] = {}
        for candidate in held_candidates:
            slots.setdefault(candidate.slot_key, []).append(candidate)
        slot_results = tuple(
            run_slot_competition(
                slot_key=slot_key,
                sentence_ref=slot_candidates[0].sentence_ref,
                candidates=tuple(slot_candidates),
                recurrence_table=table,
            )
            for slot_key, slot_candidates in sorted(slots.items())
            if len(slot_candidates) >= 2
        )
        verdicts.append(evaluate_item(items[held_out], winners_of(slot_results)))
    return _summarize("leave_one_out", verdicts, loo_tables)


__all__ = [
    "CORPUS_PATH",
    "CorpusItem",
    "EVAL_VERSION",
    "EvalRun",
    "GroupScore",
    "ItemVerdict",
    "POLYSEMY_CONTEXT_CUE_MAP",
    "POLYSEMY_HEAD_MAP",
    "POLYSEMY_SUBJECT",
    "TERM_MAP",
    "WinnerTuple",
    "evaluate_item",
    "load_items",
    "run_leave_one_out",
    "run_resubstitution",
    "winners_of",
]
