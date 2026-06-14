"""M6a-PROFILE-DRIFT-1 diagnostic: localize and prove the scale-induced floor
corruption (the evidence pointer behind DECISIONS 2026-06-14).

This is a DIAGNOSTIC, not a gate: it is NOT in weilan.lab.run_all (it streams
thousands of real sentences; ~6-7 min). It builds no organ and changes none.

Finding it reproduces: living real Leipzig news corrupts exactly one controlled
exam item — attr_mod_001 '红苹果放在桌上' (expected `modifies`) — flipping the
42-item floor 30/36 -> 29/36 at 5k. The channel is the DISTRIBUTION PROFILE,
not recall: real news dilutes property_score(红)=after_predicative/occurrence
from 6/10=0.60 down past SVO_LEFT_PROPERTY_CAP=0.4 to 6/16=0.375, so the SVO
rule wrongly promotes 苹果 to a relation (verb) and consumes it, and the bare
attributive `modifies` slot never forms.

Method (faithful but fast): the floor verdict is a function of (rule layer +
deposition store records) only — the online type former and the working-frame
type-recall are observational in scheduler.step() (their assignments never
enter the competition). So this reproduces the records faithfully while
skipping the observational clustering / type-recall / disk I/O / embeddings
(which never touch records), then scores all 42 controlled items per item.

What is verified, and how each can fail:

  1. corruption_reproduced — at 0 real sentences the floor is 30/36 and
     attr_mod_001 is correct; at 5k real sentences the floor is < 30 and
     attr_mod_001 is wrong. (The finding is real and reproducible.)
  2. profile_channel_isolated — freezing the distribution profiles during the
     real stream (while records AND recurrence still accumulate real-news
     content) RECOVERS the floor to 30/36 and fixes attr_mod_001. (The cause is
     the profile channel, proven by ablation — not recall, not clustering.)

Self-test (teeth): the freeze ablation must actually DISTINGUISH — live-5k and
frozen-5k must disagree on attr_mod_001; a no-op ablation would prove nothing
and is rejected.

Run:

    python -m weilan.lab.m6a_profile_drift_probe
    python -m weilan.lab.m6a_profile_drift_probe --scale 5000
"""

import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Tuple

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


def build_records_state(n_real: int, provider, freeze_profiles: bool):
    """Stream the first ``n_real`` Leipzig sentences, reproducing the deposition
    store faithfully while skipping everything the floor does not depend on. If
    ``freeze_profiles`` the real-news frames do NOT advance the distribution
    profiles (records and recurrence still accumulate real-news content), which
    isolates the profile channel."""

    sched_mod.save_store = _noop
    sched_mod.save_stream_state = _noop
    sched_mod.save_type_store = _noop
    work = Path(tempfile.mkdtemp(prefix="m6a_profdrift_"))
    sch = FrameStreamScheduler(work, provider=provider)
    sch._ingest_online = _noop          # observational w.r.t. records
    sch.recluster = _noop               # observational
    sch._recall_assignments = lambda *a, **k: ()  # observational (type recall)

    real_advance = sch._advance_profiles
    if freeze_profiles:
        sch._advance_profiles = _noop
    for text in leipzig_stream(n_real):
        sch.step(text)
    if freeze_profiles:
        sch._advance_profiles = real_advance  # controlled items profile normally
    return sch


def floor_and_item(n_real: int, provider, freeze_profiles: bool) -> Tuple[int, int, bool]:
    sch = build_records_state(n_real, provider, freeze_profiles)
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


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_corruption_reproduced(base, live) -> None:
    b_correct, b_score, b_item = base
    l_correct, _l_score, l_item = live
    if not (b_correct == FLOOR_FULL and b_item):
        raise DiagFailure(
            f"baseline (0 real) should be {FLOOR_FULL}/{b_score} with {CORRUPTED_ITEM}"
            f" correct; got {b_correct}/{b_score}, item_ok={b_item}"
        )
    if not (l_correct < FLOOR_FULL and not l_item):
        raise DiagFailure(
            f"5k-real should drop below {FLOOR_FULL} with {CORRUPTED_ITEM} wrong;"
            f" got {l_correct}, item_ok={l_item}"
        )


def check_profile_channel_isolated(frozen) -> None:
    f_correct, f_score, f_item = frozen
    if not (f_correct == FLOOR_FULL and f_item):
        raise DiagFailure(
            f"freezing profiles should recover {FLOOR_FULL}/{f_score} with"
            f" {CORRUPTED_ITEM} correct (channel = profiles); got"
            f" {f_correct}/{f_score}, item_ok={f_item}"
        )


def selftest_ablation_has_teeth(live, frozen) -> None:
    """The ablation must distinguish: live and frozen must disagree on the
    corrupted item, else freezing proved nothing."""

    if live[2] == frozen[2]:
        raise DiagFailure(
            "live-5k and frozen-5k agree on the item — ablation is vacuous"
        )


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    scale = 5000
    if "--scale" in argv:
        scale = int(argv[argv.index("--scale") + 1])

    print("== M6a-PROFILE-DRIFT-1 diagnostic ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real embedding model unavailable)")
        return 1
    print(f"scale={scale} (records-only reproduction; ~6-7 min)")

    base = floor_and_item(0, provider, freeze_profiles=False)
    live = floor_and_item(scale, provider, freeze_profiles=False)
    frozen = floor_and_item(scale, provider, freeze_profiles=True)
    print(f"  0-real            floor={base[0]}/{base[1]}  {CORRUPTED_ITEM}_ok={base[2]}")
    print(f"  {scale}-real live      floor={live[0]}/{live[1]}  {CORRUPTED_ITEM}_ok={live[2]}")
    print(f"  {scale}-real frozen    floor={frozen[0]}/{frozen[1]}  {CORRUPTED_ITEM}_ok={frozen[2]}")

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except DiagFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("corruption_reproduced", lambda: check_corruption_reproduced(base, live))
    run_check("profile_channel_isolated", lambda: check_profile_channel_isolated(frozen))

    try:
        selftest_ablation_has_teeth(live, frozen)
        print("[self-test] ablation_has_teeth: PASS (freeze changes the verdict)")
    except DiagFailure as failure:
        failures.append(f"self-test ablation_has_teeth: {failure}")
        print(f"[self-test] ablation_has_teeth: FAIL — {failure}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(
        "RESULT: PASS — corruption localized to "
        f"{CORRUPTED_ITEM}; profile channel proven by freeze ablation"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
