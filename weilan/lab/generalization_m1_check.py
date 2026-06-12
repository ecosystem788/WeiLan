"""M1 generalization exam: do the rules transfer, or did they memorize?

18 probe sentences whose content words never appear in the 42-corpus, in the
same grammatical patterns. Two conditions:

- strict (zero-shot): profiles and recurrence built from the 42-corpus only.
  Probe words have zero distributional profile. Whatever works here is
  carried by innate grammar (markers + word order) alone.
- few_shot: profiles and recurrence rebuilt over 42 + 18 raw texts (no
  labels — profiles are unsupervised). Measures whether mere exposure
  completes what innateness cannot.

Declared lines (fixed before the first scoring run):

- marker groups (reversal+attribute+causal, 14 items), strict condition:
  PASS >= 0.85; KILL < 0.60 (rules memorized samples -> rules layer 回炉).
- profile_prenominal (4 items), strict: measurement only — bare prenominal
  modification is profile-driven and predicted to fail zero-shot.
- profile_prenominal, few_shot: PASS >= 3/4 — the falsifiable prediction
  that exposure alone (very/negation contexts teach the property profile)
  fixes prenominal modification. Failure breaks the profile design.

Verdict: M1_PASS if marker_strict >= 0.85 and profile_few_shot >= 0.75;
M1_KILL if marker_strict < 0.60; else M1_MIXED.

Checks are paired with self-tests; the leak check guarantees the strict
condition is genuinely zero-shot.

Run:

    python -m weilan.lab.generalization_m1_check
"""

import json
import sys
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from weilan.language_ingress.distribution_profile import build_profiles
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize
from weilan.semantic_competition.recurrence import build_recurrence_table
from weilan.semantic_competition.slot_competition import run_slot_competition

PROBE_PATH = Path("corpus") / "generalization_probe_m1" / "probe.json"
CORPUS_PATH = Path("corpus") / "controlled_small_semantic_corpus_20_6" / "corpus.json"

MARKER_GROUPS = ("marker_reversal", "marker_attribute", "marker_causal")
PROFILE_GROUP = "profile_prenominal"

MARKER_PASS_LINE = 0.85
MARKER_KILL_LINE = 0.60
FEWSHOT_PASS_LINE = 0.75

# Words that exist only in the probe; the strict condition must not know them.
PROBE_ONLY_WORDS = ("猫", "抓", "绿", "叶子", "地震", "吹开")


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def load_probe() -> Tuple[Dict, ...]:
    payload = json.loads(PROBE_PATH.read_text(encoding="utf-8"))
    return tuple(payload["items"])


def load_corpus_texts() -> Tuple[str, ...]:
    payload = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    return tuple(row["text"] for row in payload["items"])


def winners_for_text(
    index: int, text: str, profiles, recurrence_table
) -> Tuple[Tuple[str, str, str, bool], ...]:
    """Run the real pipeline on one sentence; return winner content tuples."""

    candidates = generate_role_candidates(
        sentence_index=index, text=text, profiles=profiles
    )
    slots: Dict[str, list] = {}
    for candidate in candidates:
        slots.setdefault(candidate.slot_key, []).append(candidate)
    winners = []
    for slot_key, members in sorted(slots.items()):
        if len(members) < 2:
            continue
        result = run_slot_competition(
            slot_key=slot_key, sentence_ref=f"sentence:m1:{index}:{text}",
            candidates=tuple(members), recurrence_table=recurrence_table,
        )
        if result.deferred:
            continue
        winner = next(
            c for c in result.candidates if c.candidate_id == result.final_winner_id
        )
        if winner.role_type == "unknown_or_defer":
            continue
        winners.append(
            (winner.role_type, winner.source_term, winner.target_term, winner.negated)
        )
    return tuple(winners)


def score_item(item: Dict, winners) -> bool:
    expected = [tuple([e[0], e[1], e[2], bool(e[3])]) for e in item["expected"]]
    return all(tuple(e) in set(winners) for e in expected)


def run_condition(
    condition: str,
    probe_items,
    corpus_texts,
) -> Dict[str, object]:
    if condition == "strict":
        learning_texts = corpus_texts
    elif condition == "few_shot":
        learning_texts = corpus_texts + tuple(item["text"] for item in probe_items)
    else:
        raise ValueError(condition)
    layers = tuple(
        tuple(t.text for t in tokenize(text)) for text in learning_texts
    )
    profiles = build_profiles(layers)
    learning_candidates = tuple(
        generate_role_candidates(sentence_index=i, text=text, profiles=profiles)
        for i, text in enumerate(learning_texts)
    )
    table = build_recurrence_table(learning_candidates)

    verdicts = []
    for offset, item in enumerate(probe_items):
        winners = winners_for_text(900 + offset, item["text"], profiles, table)
        verdicts.append((item, score_item(item, winners), winners))

    groups: Dict[str, List[bool]] = {}
    for item, correct, _ in verdicts:
        groups.setdefault(item["group"], []).append(correct)
    marker_total = sum(len(groups.get(g, [])) for g in MARKER_GROUPS)
    marker_correct = sum(sum(groups.get(g, [])) for g in MARKER_GROUPS)
    profile_results = groups.get(PROFILE_GROUP, [])
    return {
        "condition": condition,
        "profiles": profiles,
        "verdicts": verdicts,
        "marker_correct": marker_correct,
        "marker_total": marker_total,
        "marker_accuracy": marker_correct / marker_total if marker_total else 0.0,
        "profile_correct": sum(profile_results),
        "profile_total": len(profile_results),
        "groups": {g: (sum(v), len(v)) for g, v in sorted(groups.items())},
    }


def decide_m1(marker_strict: float, profile_few_shot: float) -> str:
    if marker_strict < MARKER_KILL_LINE:
        return "M1_KILL"
    if marker_strict >= MARKER_PASS_LINE and profile_few_shot >= FEWSHOT_PASS_LINE:
        return "M1_PASS"
    return "M1_MIXED"


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_probe_coverage(probe_items) -> None:
    for item in probe_items:
        tokens = tokenize(item["text"])
        if "".join(t.text for t in tokens) != item["text"]:
            raise CheckFailure(f"round trip broken for {item['text']!r}")
        oov = [t.text for t in tokens if not t.in_lexicon]
        if oov:
            raise CheckFailure(f"probe OOV in {item['text']!r}: {oov}")


def check_strict_isolation(strict_profiles) -> None:
    leaked = [w for w in PROBE_ONLY_WORDS if w in strict_profiles]
    if leaked:
        raise CheckFailure(
            f"strict condition knows probe-only words {leaked};"
            " zero-shot is contaminated"
        )


def check_marker_transfer(strict_result) -> None:
    accuracy = strict_result["marker_accuracy"]
    if accuracy < MARKER_PASS_LINE:
        raise CheckFailure(
            f"marker transfer {strict_result['marker_correct']}/"
            f"{strict_result['marker_total']} = {accuracy:.2f}"
            f" below pass line {MARKER_PASS_LINE}"
            + (" — BELOW KILL LINE, rules memorized samples"
               if accuracy < MARKER_KILL_LINE else "")
        )


def check_experience_completes(few_shot_result) -> None:
    correct = few_shot_result["profile_correct"]
    total = few_shot_result["profile_total"]
    if total == 0:
        raise CheckFailure("no profile-group items scored; check vacuous")
    if correct / total < FEWSHOT_PASS_LINE:
        raise CheckFailure(
            f"few-shot exposure fixed only {correct}/{total} prenominal items;"
            " profile design under pressure"
        )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_scoring_can_fail() -> None:
    item = {"expected": [["agent_of", "猫", "抓", False]]}
    wrong = (("agent_of", "鼠", "抓", False),)
    if score_item(item, wrong):
        raise CheckFailure("scoring credited a reversed winner")


def selftest_leak_detectable(few_shot_profiles) -> None:
    try:
        check_strict_isolation(few_shot_profiles)
    except CheckFailure:
        return
    raise CheckFailure("isolation check accepted probe-aware profiles")


def selftest_kill_line_can_fire() -> None:
    fabricated = {"marker_correct": 7, "marker_total": 14,
                  "marker_accuracy": 0.5}
    try:
        check_marker_transfer(fabricated)
    except CheckFailure:
        if decide_m1(0.5, 1.0) != "M1_KILL":
            raise CheckFailure("verdict table does not fire KILL below 0.6")
        return
    raise CheckFailure("marker check accepted a collapsed transfer score")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    probe_items = load_probe()
    corpus_texts = load_corpus_texts()
    strict = run_condition("strict", probe_items, corpus_texts)
    few_shot = run_condition("few_shot", probe_items, corpus_texts)

    print("== M1 generalization exam ==")
    print()
    for result in (strict, few_shot):
        print(f"[{result['condition']}]")
        for group, (correct, total) in result["groups"].items():
            print(f"  {group}: {correct}/{total}")
        print(
            f"  marker groups: {result['marker_correct']}/{result['marker_total']}"
            f" = {result['marker_accuracy']:.2f}"
        )
        print()
    print("[per-item, strict] (misses only)")
    for item, correct, winners in strict["verdicts"]:
        if not correct:
            print(f"  MISS {item['item_id']} {item['text']}: winners={list(winners)}")
    print()

    profile_few_shot = (
        few_shot["profile_correct"] / few_shot["profile_total"]
        if few_shot["profile_total"]
        else 0.0
    )
    verdict = decide_m1(strict["marker_accuracy"], profile_few_shot)
    print(f"[verdict] {verdict}")
    print()

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("probe_tokenizer_coverage", lambda: check_probe_coverage(probe_items))
    run_check(
        "strict_zero_shot_isolation",
        lambda: check_strict_isolation(strict["profiles"]),
    )
    run_check("marker_transfer", lambda: check_marker_transfer(strict))
    run_check("experience_completes_prenominal",
              lambda: check_experience_completes(few_shot))

    print()
    selftests = (
        ("scoring_can_fail", selftest_scoring_can_fail),
        ("leak_detectable", lambda: selftest_leak_detectable(few_shot["profiles"])),
        ("kill_line_can_fire", selftest_kill_line_can_fire),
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
    print(f"RESULT: PASS — {verdict}: innate grammar transfers, exposure completes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
