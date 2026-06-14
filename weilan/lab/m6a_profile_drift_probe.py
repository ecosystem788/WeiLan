"""M6a-PROFILE-DRIFT-1 fix regression (end-to-end, real stream): after the SVO
"don't hard-exclude, compete" fix (form A), living real Leipzig news no longer
corrupts the controlled floor — attr_mod_001 '红苹果放在桌上' stays correct at
scale and the 42-item floor holds at 30/36.

This is the end-to-end companion to weilan.lab.profile_drift_m6a_check (which
guards the same property fast + synthetically + with a mutation self-test, in
run_all). It is a DIAGNOSTIC, NOT in run_all (~3-4 min: a records-only
reproduction of 0 and 5k real sentences).

History (DECISIONS 2026-06-14): BEFORE the fix this same run showed 0-real=30 /
5k-real=29 — the first measured open-vocabulary corruption of a controlled
judgment, proven (by a freeze ablation) to flow through the DISTRIBUTION
PROFILE channel, not recall. AFTER the fix the floor holds at both scales.

Method: the floor verdict is a function of (rule layer + deposition records);
the online former and the working-frame type-recall are observational in
scheduler.step() (their assignments never enter the competition). So this
reproduces the records faithfully while skipping them (and disk I/O, embeddings,
which never touch records), then scores all 42 controlled items per item.

Verified:
  floor_holds_under_real_stream — 0-real and 5k-real both score 30/36 with
  attr_mod_001 correct (exposure no longer corrupts judgment).
Self-test: a forged sub-floor point is rejected (the check is non-vacuous).

Run:

    python -m weilan.lab.m6a_profile_drift_probe [--scale 5000]
"""

import sys
import tempfile
from pathlib import Path
from typing import Callable, List, Tuple

import weilan.runtime.scheduler as sched_mod
from weilan.lab.eval_20_8d import evaluate_item, load_items, winners_of
from weilan.lab.m6a_scale_probe import leipzig_stream
from weilan.language_ingress.embedding_provider import default_provider
from weilan.runtime.scheduler import FrameStreamScheduler

CORRUPTED_ITEM = "attr_mod_001"
FLOOR_FULL = 30  # the controlled floor with no real-stream exposure


class DiagFailure(Exception):
    """Raised when a verified property does not hold."""


def _noop(*args, **kwargs):
    return None


def build_records_state(n_real: int, provider):
    """Stream the first ``n_real`` Leipzig sentences, reproducing the deposition
    store faithfully while skipping everything the floor does not depend on
    (online clustering, type-recall, disk I/O, embeddings)."""

    sched_mod.save_store = _noop
    sched_mod.save_stream_state = _noop
    sched_mod.save_type_store = _noop
    work = Path(tempfile.mkdtemp(prefix="m6a_profdrift_"))
    sch = FrameStreamScheduler(work, provider=provider)
    sch._ingest_online = _noop          # observational w.r.t. records
    sch.recluster = _noop               # observational
    sch._recall_assignments = lambda *a, **k: ()  # observational (type recall)
    for text in leipzig_stream(n_real):
        sch.step(text)
    return sch


def floor_and_item(n_real: int, provider) -> Tuple[int, int, bool]:
    sch = build_records_state(n_real, provider)
    items = load_items()
    for item in items:  # cold pass
        sch.step(item.text)
    correct = scoreable = 0
    item_ok = None
    for item in items:  # scored replay pass
        result = sch.step(item.text)
        verdict = evaluate_item(item, winners_of(result.slot_results))
        if verdict.scoreable:
            scoreable += 1
            correct += 1 if verdict.correct else 0
        if item.item_id == CORRUPTED_ITEM:
            item_ok = bool(verdict.correct)
    return correct, scoreable, item_ok


def check_floor_holds(label: str, point: Tuple[int, int, bool]) -> None:
    correct, scoreable, item_ok = point
    if not (correct >= FLOOR_FULL and item_ok):
        raise DiagFailure(
            f"{label}: floor {correct}/{scoreable}, {CORRUPTED_ITEM}_ok={item_ok};"
            f" expected >= {FLOOR_FULL}/{scoreable} with the item correct"
            " (exposure must not corrupt judgment after the fix)"
        )


def selftest_rejects_subfloor() -> None:
    try:
        check_floor_holds("forged", (FLOOR_FULL - 1, 36, False))
    except DiagFailure:
        return
    raise DiagFailure("sub-floor point accepted — check is vacuous")


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    scale = 5000
    if "--scale" in argv:
        scale = int(argv[argv.index("--scale") + 1])

    print("== M6a-PROFILE-DRIFT-1 fix regression ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real embedding model unavailable)")
        return 1
    print(f"scale={scale} (records-only reproduction; ~3-4 min)")

    base = floor_and_item(0, provider)
    live = floor_and_item(scale, provider)
    print(f"  0-real        floor={base[0]}/{base[1]}  {CORRUPTED_ITEM}_ok={base[2]}")
    print(f"  {scale}-real      floor={live[0]}/{live[1]}  {CORRUPTED_ITEM}_ok={live[2]}")

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except DiagFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("floor_holds@0", lambda: check_floor_holds("0-real", base))
    run_check(f"floor_holds@{scale}", lambda: check_floor_holds(f"{scale}-real", live))

    try:
        selftest_rejects_subfloor()
        print("[self-test] rejects_subfloor: PASS (sub-floor rejected)")
    except DiagFailure as failure:
        failures.append(f"self-test rejects_subfloor: {failure}")
        print(f"[self-test] rejects_subfloor: FAIL — {failure}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(
        "RESULT: PASS — controlled floor holds under real-stream exposure"
        f" (0 and {scale}); profile drift no longer flips the bare modifier"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
