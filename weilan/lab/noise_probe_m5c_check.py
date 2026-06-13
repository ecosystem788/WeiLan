"""M5c verifier: read-only noise-probe over M4c's persisted real-stream.

M4c (real_stream_m4c_check) streams 1,000 Leipzig news sentences + the
first 42 exam sentences and PERSISTS that cold-pass state as a snapshot
before the replay strengthens controlled facts. This check reads that
snapshot read-only and never streams — so the 1000-sentence life is paid
exactly once across the regression net. If the snapshot is absent it
refuses with a clear message to run M4c first, rather than re-streaming.

The verdict-item-2 question (deferred OOV discount): does real-corpus
noise mislead question answering? The 22 declared M5a/M5b questions are
answered against the noisy snapshot and must match the declared-correct
answers (which the clean store already yields, per the M5a 12/12 and
M5b 10/10 suites) — so a match means noise rewrote nothing. The defense
is the recurrence gate: controlled facts are multi-source, news noise is
mostly single-source, and readouts rank by source count.

What is verified, and how each check can fail:

1. noise_guard — all 22 answers on the noisy snapshot match declared
   (self-test: a forged high-source record outranks the real answer and
   is caught).
2. lineage_self_certifies — every cited source still contains the answer.
3. trigger_stats — verdict-2 evidence measured (gate-passing noise tuples
   and same-slot competition); self-test: empty stats rejected.

Run (after M4c has produced the snapshot):

    python -m weilan.lab.noise_probe_m5c_check
"""

import sys
from typing import Callable, Dict, List

from weilan.lab.noise_probe_m5c import (
    CheckFailure,
    answers_match_declared,
    certify_lineage_noisy,
    enforce_trigger_stats,
    forged_red_record,
    trigger_stats,
)
from weilan.lab.eval_20_8d import load_items
from weilan.lab.real_stream_m4c_check import (
    COLD_SNAPSHOT_DIR as SNAPSHOT_DIR,
    slice_texts,
)
from weilan.language_ingress.distribution_profile import build_profiles
from weilan.memory.store import load_store, load_stream_state
from weilan.runtime.scheduler import SEMANTIC_STORE_NAME, STREAM_STATE_NAME


def load_snapshot():
    store_path = SNAPSHOT_DIR / SEMANTIC_STORE_NAME
    state_path = SNAPSHOT_DIR / STREAM_STATE_NAME
    if not store_path.exists() or not state_path.exists():
        return None
    records = load_store(store_path)
    cursor, texts, token_layers, _ = load_stream_state(state_path)
    expected = len(slice_texts()) + len(load_items())
    if cursor != expected or len(texts) != expected:
        raise CheckFailure(
            f"snapshot has {cursor}/{len(texts)} frames, expected {expected}"
        )
    profiles = build_profiles(tuple(token_layers))
    return records, profiles, cursor


def selftest_guard_can_fail(records: Dict, profiles: Dict) -> None:
    poisoned = dict(records)
    key, forged = forged_red_record()
    poisoned[key] = forged
    if not answers_match_declared(poisoned, profiles):
        raise CheckFailure(
            "noise guard did not notice a forged record outranking the answer"
        )


def selftest_empty_stats_rejected() -> None:
    try:
        enforce_trigger_stats(trigger_stats({}, set(), {}))
    except CheckFailure:
        return
    raise CheckFailure("empty trigger stats were accepted")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M5c noise-probe check (read-only over M4c snapshot) ==")
    try:
        loaded = load_snapshot()
    except CheckFailure as failure:
        print(f"RESULT: FAIL — {failure}")
        return 1
    if loaded is None:
        print(
            f"RESULT: FAIL — no real-stream snapshot at {SNAPSHOT_DIR};"
            f" run `python -m weilan.lab.real_stream_m4c_check` first"
        )
        return 1
    records, profiles, cursor = loaded
    print(f"[snapshot] {len(records)} records loaded read-only at {cursor} frames")

    exam_texts = {item.text for item in load_items()}
    failures: List[str] = []
    stats_holder: Dict = {}

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    def guard() -> None:
        drift = answers_match_declared(records, profiles)
        if drift:
            raise CheckFailure(
                f"noise rewrote {len(drift)} answer(s): {drift[:4]} —"
                f" verdict-2 TRIGGER, OOV discount back to the table"
            )

    run_check("noise_guard", guard)
    run_check(
        "lineage_self_certifies",
        lambda: certify_lineage_noisy(records, profiles),
    )

    def stats() -> None:
        stats_holder.update(trigger_stats(records, exam_texts, profiles))
        enforce_trigger_stats(stats_holder)

    run_check("trigger_stats", stats)
    if stats_holder:
        competition = len(stats_holder["same_slot_competition"])
        verdict = (
            "CONFIRMED-DEFERRED (gate suffices)"
            if competition == 0 else "TRIGGER (discount back to table)"
        )
        print(
            f"  [verdict-2 evidence] total={stats_holder['total_records']}"
            f" gate_passing={stats_holder['gate_records']}"
            f" noise_gate={stats_holder['noise_gate_records']}"
            f" same_slot_competition={competition} -> {verdict}"
        )

    print()
    try:
        selftest_guard_can_fail(records, profiles)
        print("[self-test] guard_can_fail: PASS (forged record caught)")
    except CheckFailure as failure:
        failures.append(f"self-test guard_can_fail: {failure}")
        print(f"[self-test] guard_can_fail: FAIL — {failure}")
    try:
        selftest_empty_stats_rejected()
        print("[self-test] empty_stats_rejected: PASS (bad input rejected)")
    except CheckFailure as failure:
        failures.append(f"self-test empty_stats_rejected: {failure}")
        print(f"[self-test] empty_stats_rejected: FAIL — {failure}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(
        "RESULT: PASS — noise does not mislead the mouth; the recurrence"
        " gate holds question answering, verdict-2 evidence on record"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
