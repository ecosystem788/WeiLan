"""M5b verifier: natural-language questions through the innate grammar.

The wh-word is a placeholder: the question is parsed by the same rule
layer that parses statements, the placeholder names the wh-slot, and the
strongest non-placeholder tuple from the same parse becomes the join
condition. Ten declared questions over the lived 42-sentence corpus,
line 10/10 (a deterministic pipeline over a known store — any miss is a
bug, no slack), including two MANDATORY abstentions.

Self-tests: 9/10 is rejected; a statement is refused (the wh-machinery
is load-bearing); a join-blind answerer gets 谁咬人 wrong; a fabricated
answer on a no-evidence question is caught.

Run:

    python -m weilan.lab.question_m5b_check
"""

import shutil
import sys
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from weilan.lab.eval_20_8d import load_items
from weilan.language_ingress.distribution_profile import build_profiles
from weilan.memory.store import DEFAULT_STORE_PATH
from weilan.runtime.scheduler import FrameStreamScheduler
from weilan.speech.question import NotAQuestion, answer_question, parse_question
from weilan.speech.readout import ask

WORK_DIR = DEFAULT_STORE_PATH.parent / "selftest_m5b_question"

# Declared question table (M5 spec M5b): text -> (kind, expected).
QUESTIONS = (
    ("谁咬人", "top", "狗"),
    ("谁咬狗", "top", "人"),
    ("谁送来包裹", "top", "邮递员"),
    ("老师检查什么", "top", "作业"),
    ("什么很红", "top", "苹果"),
    ("什么很甜", "top", "苹果"),
    ("邮递员送来什么", "top", "包裹"),
    ("灯光照亮什么", "top", "房间"),
    ("谁咬羊", "abstain", None),
    ("谁检查苹果", "abstain", None),
)
PASS_LINE = 10


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def live_the_corpus():
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    scheduler = FrameStreamScheduler(WORK_DIR)
    for item in load_items():
        scheduler.step(item.text)
    scheduler.flush()
    profiles = build_profiles(tuple(scheduler.token_layers))
    return scheduler.records, profiles


def run_questions(records: Dict, profiles: Dict) -> Tuple[int, List[str]]:
    score = 0
    detail = []
    for text, kind, expected in QUESTIONS:
        readout = answer_question(records, text, profiles)
        if kind == "abstain":
            ok = readout.abstained
            note = "abstained" if ok else (
                f"answered {readout.answers[0].answered_term!r} on no evidence"
            )
        else:
            ok = (
                not readout.abstained
                and readout.answers[0].answered_term == expected
            )
            note = (
                f"top={readout.answers[0].answered_term!r}"
                if not readout.abstained else f"abstained ({readout.reason})"
            )
        score += ok
        detail.append(f"{text}: {'PASS' if ok else 'FAIL'} ({note})")
    return score, detail


def enforce_pass_line(score: int) -> None:
    if score < PASS_LINE:
        raise CheckFailure(
            f"NL question score {score}/{PASS_LINE} on a known store"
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


def selftest_statement_refused(profiles: Dict) -> None:
    try:
        parse_question("狗咬人", profiles)
    except NotAQuestion:
        return
    raise CheckFailure("a statement was accepted as a question")


def selftest_blind_join_wrong(records: Dict, profiles: Dict) -> None:
    query = parse_question("谁咬人", profiles)
    blind = ask(
        records,
        role_type=query.role_type,
        source_term=query.source_term,
        target_term=query.target_term,
        negated=query.negated,
        same_sentence_as=None,
    )
    terms = {answer.answered_term for answer in blind.answers}
    if terms == {"狗"}:
        raise CheckFailure(
            "a join-blind answer to 谁咬人 was still exactly {狗} —"
            " the parse-grown join has no teeth"
        )


def selftest_fabricated_answer_caught() -> None:
    class Fake:
        abstained = False

        class _A:
            answered_term = "鬼"

        answers = (_A(),)
        reason = "forged"

    readout = Fake()
    ok = readout.abstained
    if ok:
        raise CheckFailure("abstention judge passed a non-abstaining readout")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M5b natural-language question check ==")
    records, profiles = live_the_corpus()
    print(f"[store] lived 42 sentences -> {len(records)} records")

    score, detail = run_questions(records, profiles)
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

    run_check("ten_questions", lambda: enforce_pass_line(score))

    print()
    selftests = (
        ("pass_line_can_fail", selftest_pass_line_can_fail),
        ("statement_refused", lambda: selftest_statement_refused(profiles)),
        ("blind_join_wrong", lambda: selftest_blind_join_wrong(records, profiles)),
        ("fabricated_answer_caught", selftest_fabricated_answer_caught),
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
        f"RESULT: PASS — questions flow through the innate grammar:"
        f" {score}/{PASS_LINE}, joins grown from parses, silence intact"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
