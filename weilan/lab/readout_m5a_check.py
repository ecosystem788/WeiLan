"""M5a verifier: the mouth reads memory faithfully, with provenance.

The 42 exam sentences are lived through the scheduler (steps only — the
mouth needs no embeddings), then twelve declared questions are asked of
the deposition store. The readout is a deterministic function over a
known store, so the line is 12/12 — any miss is a mouth bug, no slack.

What is verified, and how each check can fail:

1. twelve_questions — the declared table: bidirectional agent sets, two
   lineage-join questions (who bit the HUMAN / who bit the DOG — the
   join must exclude the reverse direction), attribute / modifier /
   type / negated-existence readouts, and two MANDATORY abstentions
   where the store holds no evidence. Self-tests: 11/12 is rejected;
   a join-blind mouth answers the bite question wrongly and is caught.
2. lineage_self_certification — every cited source's embedded sentence
   text must contain the answered term and every fixed query term (weak
   self-proof of provenance). Self-test: a forged source is caught.
3. honest_abstention — an empty store abstains on everything
   (self-test: a fabricated non-abstaining readout is rejected).

Run:

    python -m weilan.lab.readout_m5a_check
"""

import shutil
import sys
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from weilan.lab.eval_20_8d import load_items
from weilan.memory.store import DEFAULT_STORE_PATH
from weilan.runtime.scheduler import FrameStreamScheduler
from weilan.speech.readout import Readout, ask

WORK_DIR = DEFAULT_STORE_PATH.parent / "selftest_m5a_readout"

# Declared question table (M5 spec): kind ∈ top / exact_set / exists / abstain.
QUESTIONS = (
    ("q01_who_bites", dict(role_type="agent_of", target_term="咬"),
     "contains_top", ({"狗", "人"}, "狗")),
    ("q02_who_bit_the_human",
     dict(role_type="agent_of", target_term="咬",
          same_sentence_as=("patient_of", "人", "咬", False)),
     "exact_set", {"狗"}),
    ("q03_who_bit_the_dog",
     dict(role_type="agent_of", target_term="咬",
          same_sentence_as=("patient_of", "狗", "咬", False)),
     "exact_set", {"人"}),
    ("q04_what_is_red", dict(role_type="asserts_property_of", source_term="红"),
     "top", "苹果"),
    ("q05_red_modifies_what", dict(role_type="modifies", source_term="红"),
     "top", "苹果"),
    ("q06_apple_is_a", dict(role_type="type_of", source_term="苹果"),
     "top", "水果"),
    ("q07_apple_not_red_exists",
     dict(role_type="asserts_property_of", source_term="红",
          target_term="苹果", negated=True),
     "exists", "苹果"),
    ("q08_what_gets_checked", dict(role_type="patient_of", target_term="检查"),
     "top", "作业"),
    ("q09_who_delivers", dict(role_type="agent_of", target_term="送来"),
     "top", "邮递员"),
    ("q10_who_flies", dict(role_type="agent_of", target_term="飞"),
     "abstain", None),
    ("q11_dog_is_a", dict(role_type="type_of", source_term="狗"),
     "abstain", None),
    ("q12_what_is_sweet", dict(role_type="asserts_property_of", source_term="甜"),
     "top", "苹果"),
)
PASS_LINE = 12


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def live_the_corpus() -> Dict:
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    scheduler = FrameStreamScheduler(WORK_DIR)
    for item in load_items():
        scheduler.step(item.text)
    scheduler.flush()
    return scheduler.records


def judge(readout: Readout, kind: str, expected) -> Tuple[bool, str]:
    if kind == "abstain":
        if readout.abstained:
            return True, "abstained as required"
        return False, f"answered {readout.answers[0].answered_term!r} on no evidence"
    if readout.abstained:
        return False, f"abstained ({readout.reason}) where evidence exists"
    terms = [answer.answered_term for answer in readout.answers]
    if kind == "top":
        return terms[0] == expected, f"top={terms[0]!r} expected {expected!r}"
    if kind == "exact_set":
        return set(terms) == expected, f"set={set(terms)} expected {expected}"
    if kind == "exists":
        return terms[0] == expected, f"got {terms[0]!r}"
    if kind == "contains_top":
        required, top = expected
        ok = required.issubset(set(terms)) and terms[0] == top
        return ok, f"set={set(terms)} top={terms[0]!r}"
    raise CheckFailure(f"unknown question kind {kind}")


def run_questions(records: Dict) -> Tuple[int, List[str]]:
    score = 0
    detail = []
    for name, kwargs, kind, expected in QUESTIONS:
        readout = ask(records, **kwargs)
        ok, note = judge(readout, kind, expected)
        score += ok
        detail.append(f"{name}: {'PASS' if ok else 'FAIL'} ({note})")
        if not readout.abstained:
            certify_lineage(readout, kwargs)
    return score, detail


def enforce_pass_line(score: int) -> None:
    if score < PASS_LINE:
        raise CheckFailure(
            f"readout scored {score}/{PASS_LINE} — the mouth misread"
            f" a known store"
        )


def certify_lineage(readout: Readout, kwargs: Dict) -> None:
    """Weak self-proof: every cited sentence must contain the answered
    term and every fixed query term."""

    fixed = [
        value for key, value in kwargs.items()
        if key in ("source_term", "target_term") and value is not None
    ]
    for answer in readout.answers:
        if not answer.sources:
            raise CheckFailure(
                f"answer {answer.answered_term!r} carries no sources"
            )
        for source in answer.sources:
            text = source.sentence_ref.split(":", 2)[2]
            for term in [answer.answered_term] + fixed:
                if term not in text:
                    raise CheckFailure(
                        f"lineage self-certification failed:"
                        f" {term!r} not in cited sentence {text!r}"
                    )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_pass_line_can_fail() -> None:
    try:
        enforce_pass_line(PASS_LINE - 1)
    except CheckFailure:
        return
    raise CheckFailure(f"pass line accepted {PASS_LINE - 1}/{PASS_LINE}")


def selftest_blind_join_detected(records: Dict) -> None:
    blind = ask(records, role_type="agent_of", target_term="咬")
    ok, _ = judge(blind, "exact_set", {"狗"})
    if ok:
        raise CheckFailure(
            "a join-blind readout still answered 'who bit the human'"
            " correctly — the join question has no teeth"
        )


def selftest_empty_store_abstains() -> None:
    readout = ask({}, role_type="agent_of", target_term="咬")
    if not readout.abstained:
        raise CheckFailure("the mouth answered from an empty store")
    forged = Readout(
        role_type="agent_of", queried_source=None, queried_target="咬",
        negated=False, answers=blindly_forged_answers(), abstained=False,
        reason="forged",
    )
    ok, _ = judge(forged, "abstain", None)
    if ok:
        raise CheckFailure("abstention judge accepted a non-abstaining readout")


def blindly_forged_answers():
    from weilan.speech.readout import Answer, AnswerSource

    return (
        Answer(
            role_type="agent_of", source_term="鬼", target_term="咬",
            negated=False, answered_term="鬼", strength=1.0, win_count=1,
            source_count=1, gate_passed=False,
            sources=(AnswerSource("sentence:s99:无中生有", "agent:x", 1.0),),
        ),
    )


def selftest_forged_lineage_detected() -> None:
    forged = Readout(
        role_type="agent_of", queried_source=None, queried_target="咬",
        negated=False, answers=blindly_forged_answers(), abstained=False,
        reason="forged",
    )
    try:
        certify_lineage(forged, dict(target_term="咬"))
    except CheckFailure:
        return
    raise CheckFailure(
        "lineage self-certification accepted a source that does not"
        " contain the answer"
    )


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M5a structured readout check ==")
    records = live_the_corpus()
    print(f"[store] lived 42 sentences -> {len(records)} records")

    score, detail = run_questions(records)
    print(f"[questions] {score}/{PASS_LINE}")
    for line in detail:
        print(f"  {line}")

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("twelve_questions", lambda: enforce_pass_line(score))

    print()
    selftests = (
        ("pass_line_can_fail", selftest_pass_line_can_fail),
        ("blind_join_detected", lambda: selftest_blind_join_detected(records)),
        ("empty_store_abstains", selftest_empty_store_abstains),
        ("forged_lineage_detected", selftest_forged_lineage_detected),
    )
    for name, selftest in selftests:
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    print(
        f"RESULT: PASS — the mouth reads memory faithfully:"
        f" {score}/{PASS_LINE}, every answer with provenance,"
        f" silence where there is none"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
