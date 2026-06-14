"""Confirming ablation: freeze the distribution profiles during the real-news
stream (records + recurrence still accumulate real-news content normally). If
attr_mod_001 recovers to correct at 5k, the distribution-profile channel is the
proven cause of the floor flip; if it stays wrong, something else is.
"""

import sys
import tempfile
from pathlib import Path

import weilan.runtime.scheduler as sched_mod
from weilan.lab.eval_20_8d import evaluate_item, load_items, winners_of
from weilan.lab.m6a_scale_probe import leipzig_stream
from weilan.language_ingress.embedding_provider import default_provider
from weilan.runtime.scheduler import FrameStreamScheduler

ITEM_ID = "attr_mod_001"


def _noop(*a, **k):
    return None


def build(n, provider, freeze_profiles):
    sched_mod.save_store = _noop
    sched_mod.save_stream_state = _noop
    sched_mod.save_type_store = _noop
    work = Path(tempfile.mkdtemp(prefix="m6a_why3_"))
    sch = FrameStreamScheduler(work, provider=provider)
    sch._ingest_online = _noop
    sch.recluster = _noop
    sch._recall_assignments = lambda *a, **k: ()

    real_advance = sch._advance_profiles
    if freeze_profiles:
        sch._advance_profiles = _noop  # real-news frames do NOT touch profiles
    for t in leipzig_stream(n):
        sch.step(t)
    if freeze_profiles:
        sch._advance_profiles = real_advance  # controlled items build profiles normally
    return sch


def floor_and_item(n, provider, freeze_profiles):
    sch = build(n, provider, freeze_profiles)
    items = load_items()
    for it in items:
        sch.step(it.text)
    correct = scoreable = 0
    item_ok = None
    for it in items:
        r = sch.step(it.text)
        v = evaluate_item(it, winners_of(r.slot_results))
        if v.scoreable:
            scoreable += 1
            correct += 1 if v.correct else 0
        if it.item_id == ITEM_ID:
            item_ok = v.correct
    return correct, scoreable, item_ok


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    provider = default_provider()
    print("baseline 0-real:")
    c, s, ok = floor_and_item(0, provider, False)
    print(f"  floor={c}/{s}  {ITEM_ID}_correct={ok}")
    print("5k-real, profiles LIVE (normal):")
    c, s, ok = floor_and_item(5000, provider, False)
    print(f"  floor={c}/{s}  {ITEM_ID}_correct={ok}")
    print("5k-real, profiles FROZEN to controlled-only (records/recurrence still real):")
    c, s, ok = floor_and_item(5000, provider, True)
    print(f"  floor={c}/{s}  {ITEM_ID}_correct={ok}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
