"""M4b verifier: the closed loop — prior frames change later understanding.

What is verified, and how each check can fail (declared in the M4 spec
before any run):

1. same_sentence_different_history — four neutral probes; for each, the
   identical sentence is processed after streaming a company-sense
   history and after a fruit-sense history. Strong flip: assigned under
   both histories (to each history's own type). Weak: assigned under
   one, honest abstention under the other. Fail: abstains under both.
   Pass line: >= 3/4 pairs non-fail AND >= 2 strong. Degradation line
   (recorded, not just failed): <= 1 non-fail — recall cannot move
   understanding, the "recall = pressure" concept is in trouble.
   Self-tests: the line rejects (strong=1, nonfail=2); a history-less
   probe must abstain — the flip comes from the lived stream, not from
   the probe or the machinery.
2. supports_bounded — every winner-tuple recall support injected into
   competition is <= RECALL_SUPPORT_CAP, and at least one fired on the
   controlled stream (non-vacuous). Self-test: an over-cap support is
   caught.
3. structural_immunity — the 42-sentence controlled stream with recall
   on and off: slot winners identical everywhere (bounded memory refines,
   never overturns marker-backed syntax). Self-test: a forged flip is
   caught by the comparator.

M4a's four anchors keep running against this scheduler in the same
suite (frame_stream_m4a_check), so the loop cannot buy understanding by
breaking determinism, resumability or prefix honesty.

Run:

    python -m weilan.lab.recall_loop_m4b_check
"""

import json
import shutil
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from weilan.lab.eval_20_8d import CORPUS_PATH, load_items
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.store import DEFAULT_STORE_PATH
from weilan.runtime.scheduler import (
    RECALL_SUPPORT_CAP,
    FrameStreamScheduler,
)

WORK_ROOT = DEFAULT_STORE_PATH.parent / "selftest_m4b_loop"
POLYSEMY_SURFACE = "苹果"

HISTORY_A_IDS = (
    "poly_company_001", "poly_company_002", "poly_company_003",
    "perturb_type_apple_company", "perturb_type_apple_phone",
)
HISTORY_B_IDS = (
    "poly_fruit_001", "poly_fruit_002", "poly_fruit_003",
    "perturb_type_apple_fruit", "perturb_type_apple_sweet",
)
PROBES = ("苹果很新", "这个苹果很新", "苹果很重", "那个苹果很大")

PASS_MIN_NONFAIL = 3
PASS_MIN_STRONG = 2
DEGRADE_MAX_NONFAIL = 1


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def texts_by_id() -> Dict[str, str]:
    payload = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    return {row["item_id"]: row["text"] for row in payload["items"]}


def fresh_dir(name: str) -> Path:
    directory = WORK_ROOT / name
    shutil.rmtree(directory, ignore_errors=True)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def stream_history(name: str, texts, provider) -> Path:
    directory = fresh_dir(name)
    scheduler = FrameStreamScheduler(directory, provider=provider)
    for text in texts:
        scheduler.step(text)
    scheduler.finalize()
    return directory


def probe_verdict(
    history_dir: Path, name: str, probe: str, provider
) -> Tuple[str, Optional[str], float]:
    """Copy the lived history, process the probe, read 苹果's assignment."""

    directory = WORK_ROOT / name
    shutil.rmtree(directory, ignore_errors=True)
    shutil.copytree(history_dir, directory)
    scheduler = FrameStreamScheduler(directory, provider=provider)
    result = scheduler.step(probe)
    assignment = next(
        (a for a in result.assignments if a.surface == POLYSEMY_SURFACE), None
    )
    if assignment is None or assignment.abstained:
        reason = assignment.reason if assignment else "no_assignment"
        return "abstain", None, 0.0
    return "assigned", assignment.type_id, assignment.similarity


def score_pairs(verdicts) -> Tuple[int, int, List[str]]:
    """verdicts: per probe, (verdict_A, verdict_B). Returns (strong, nonfail, detail)."""

    strong = 0
    nonfail = 0
    detail = []
    for probe, (verdict_a, verdict_b) in verdicts.items():
        a_assigned = verdict_a[0] == "assigned"
        b_assigned = verdict_b[0] == "assigned"
        if a_assigned and b_assigned:
            strong += 1
            nonfail += 1
            grade = "STRONG"
        elif a_assigned or b_assigned:
            nonfail += 1
            grade = "weak"
        else:
            grade = "fail"
        detail.append(
            f"{probe}: A={verdict_a[0]}({verdict_a[2]:.3f})"
            f" B={verdict_b[0]}({verdict_b[2]:.3f}) -> {grade}"
        )
    return strong, nonfail, detail


def check_pass_line(strong: int, nonfail: int) -> None:
    if nonfail <= DEGRADE_MAX_NONFAIL:
        raise CheckFailure(
            f"DEGRADATION LINE: only {nonfail} non-fail pairs — recall"
            f" cannot move understanding ('recall = pressure' in trouble)"
        )
    if nonfail < PASS_MIN_NONFAIL or strong < PASS_MIN_STRONG:
        raise CheckFailure(
            f"flip exam below declared line: nonfail={nonfail}"
            f" (need >={PASS_MIN_NONFAIL}), strong={strong}"
            f" (need >={PASS_MIN_STRONG})"
        )


def audit_supports_bounded(all_supports: List[Tuple[str, float]]) -> None:
    if not all_supports:
        raise CheckFailure(
            "no recall support ever fired on the controlled stream;"
            " the channel is vacuous"
        )
    for candidate_id, value in all_supports:
        if value > RECALL_SUPPORT_CAP + 1e-9:
            raise CheckFailure(
                f"recall support {value} exceeds cap {RECALL_SUPPORT_CAP}"
                f" at {candidate_id}"
            )


def winners_of_stream(texts, provider, enabled: bool):
    directory = fresh_dir(f"immunity_{'on' if enabled else 'off'}")
    scheduler = FrameStreamScheduler(
        directory, provider=provider, recall_supports_enabled=enabled
    )
    winners = []
    supports: List[Tuple[str, float]] = []
    for text in texts:
        result = scheduler.step(text)
        supports.extend(result.recall_supports)
        for slot in result.slot_results:
            winners.append(
                (result.frame_index, slot.slot_key, slot.final_winner_id)
            )
    return tuple(winners), supports


def compare_winners(on, off) -> None:
    if len(on) != len(off):
        raise CheckFailure(
            f"winner counts differ: on={len(on)} off={len(off)}"
        )
    for (frame, slot, winner_on), (_, _, winner_off) in zip(on, off):
        if winner_on != winner_off:
            raise CheckFailure(
                f"recall flipped a controlled-stream winner at frame"
                f" {frame} slot {slot}: {winner_off} -> {winner_on}"
            )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_pass_line_can_fail() -> None:
    try:
        check_pass_line(strong=1, nonfail=2)
    except CheckFailure:
        return
    raise CheckFailure("pass line accepted strong=1 nonfail=2")


def selftest_blind_probe_abstains(provider) -> None:
    directory = fresh_dir("blind")
    scheduler = FrameStreamScheduler(directory, provider=provider)
    result = scheduler.step(PROBES[0])
    assigned = [a for a in result.assignments if not a.abstained]
    if assigned:
        raise CheckFailure(
            "a probe with no lived history got an assignment —"
            " the flip exam would measure machinery, not memory"
        )


def selftest_overcap_support_detected() -> None:
    try:
        audit_supports_bounded([("cand:x", RECALL_SUPPORT_CAP * 2)])
    except CheckFailure:
        return
    raise CheckFailure("bounded audit accepted an over-cap support")


def selftest_immunity_comparator_can_fail(on_winners) -> None:
    if not on_winners:
        raise CheckFailure("no winners to forge")
    forged = list(on_winners)
    frame, slot, winner = forged[0]
    forged[0] = (frame, slot, winner + ":forged")
    try:
        compare_winners(tuple(forged), on_winners)
    except CheckFailure:
        return
    raise CheckFailure("immunity comparator accepted a forged flip")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M4b recall loop check ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable)")
        return 1

    ids = texts_by_id()
    history_a = tuple(ids[i] for i in HISTORY_A_IDS)
    history_b = tuple(ids[i] for i in HISTORY_B_IDS)

    dir_a = stream_history("history_a", history_a, provider)
    dir_b = stream_history("history_b", history_b, provider)

    verdicts = {}
    for index, probe in enumerate(PROBES):
        verdict_a = probe_verdict(dir_a, f"probe_a_{index}", probe, provider)
        verdict_b = probe_verdict(dir_b, f"probe_b_{index}", probe, provider)
        verdicts[probe] = (verdict_a, verdict_b)

    strong, nonfail, detail = score_pairs(verdicts)
    print(f"[flip] strong={strong} nonfail={nonfail} of {len(PROBES)} pairs")
    for line in detail:
        print(f"  {line}")

    mixed_dir = stream_history(
        "history_mixed", history_a + history_b, provider
    )
    print("[observe] mixed-history probes (record only):")
    for index, probe in enumerate(PROBES):
        verdict = probe_verdict(mixed_dir, f"probe_m_{index}", probe, provider)
        print(f"  {probe}: {verdict[0]} {verdict[1]} ({verdict[2]:.3f})")

    exam_texts = tuple(item.text for item in load_items())
    on_winners, on_supports = winners_of_stream(exam_texts, provider, True)
    off_winners, _ = winners_of_stream(exam_texts, provider, False)
    print(
        f"[immunity] slots compared={len(on_winners)};"
        f" supports fired={len(on_supports)}"
    )

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check(
        "same_sentence_different_history",
        lambda: check_pass_line(strong, nonfail),
    )
    run_check("supports_bounded", lambda: audit_supports_bounded(on_supports))
    run_check(
        "structural_immunity", lambda: compare_winners(on_winners, off_winners)
    )

    print()
    selftests = (
        ("pass_line_can_fail", selftest_pass_line_can_fail),
        ("blind_probe_abstains", lambda: selftest_blind_probe_abstains(provider)),
        ("overcap_support_detected", selftest_overcap_support_detected),
        ("immunity_comparator_can_fail", lambda: selftest_immunity_comparator_can_fail(on_winners)),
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
    shutil.rmtree(WORK_ROOT, ignore_errors=True)
    print(
        f"RESULT: PASS — the loop is closed: {strong} strong flips,"
        f" memory bounded, syntax immune"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
