"""WALL-1c segment-1: store-internal breakdown (probe-first, confirm the culprit).

WALL-4a routed the next cut to store (167s@2k, runaway superlinear) but only
measured the store PHASE total. Before cutting we confirm WHICH store sub-cost
dominates — per 3a->3b discipline. Splits (design #4):

  type_store_snapshot_build_s  = recluster()'s _online.records() + by_surface/relations rebuild (Python)
  type_store_backend_write_s   = save_type_store SQLite DELETE+INSERT (this cut's target)
  type_store_checksum_s        = _canonical_checksum full recompute inside the type save (WALL-1d 前哨)
  semantic_save_s / stream_save_s = WALL-1b delta checkpoints (expected small)

Read-only: every wrapper calls the original and returns it unchanged. Diagnostic,
NOT in run_all. Short (1k/2k) — no 5k single-pass (the laptop randomly kills those).

Run:
    python -u -m weilan.lab.wall1c_store_breakdown_probe
    python -u -m weilan.lab.wall1c_store_breakdown_probe --milestones 1000,2000
"""

import json
import shutil
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import weilan.memory.storage_backend as sb
import weilan.memory.storage_backend as sb_mod
import weilan.runtime.scheduler as sched_mod
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.language_ingress.embedding_provider import default_provider
from weilan.runtime.scheduler import FrameStreamScheduler, PERSIST_INTERVAL

DEFAULT_MILESTONES = (1000, 2000)
OUTPUT_PATH = Path("memory_store") / "wall1c_store_breakdown.json"


def _new_meter() -> Dict[str, float]:
    return {
        "recluster_total_s": 0.0,
        "recluster_count": 0,
        "type_save_s": 0.0,
        "type_save_calls": 0,
        "type_checksum_s": 0.0,
        "frame_text_recluster_s": 0.0,   # _frame_text active-window backend re-query, inside recluster
        "frame_text_calls": 0,
        "type_row_writes": 0,
        "type_full_equivalent_row_writes": 0,
        "previous_type_rows": 0,
        "semantic_save_s": 0.0,
        "stream_save_s": 0.0,
    }


@contextmanager
def instrument_store_breakdown(meter: Dict[str, float]):
    orig_save_type = sched_mod.save_type_store
    orig_save_store = sched_mod.save_store
    orig_save_stream = sched_mod.save_stream_state
    orig_checksum = sb_mod._canonical_checksum
    orig_recluster = sched_mod.FrameStreamScheduler.recluster
    orig_frame_text = sched_mod.FrameStreamScheduler._frame_text
    flag = {"in_type_save": False, "in_recluster": False}

    def timed_save_type(*a, **k):
        meter["type_save_calls"] += 1
        flag["in_type_save"] = True
        current_rows = (
            len(a[0])
            + len(a[1])
            + sum(len(members) for members in a[2].values())
        )
        meter["type_full_equivalent_row_writes"] += (
            meter["previous_type_rows"] + current_rows + 1
        )
        meter["previous_type_rows"] = current_rows
        t = time.perf_counter()
        try:
            result = orig_save_type(*a, **k)
            stats = sb_mod.get_backend().last_write_stats.get("type", {})
            meter["type_row_writes"] += int(stats.get("row_writes", 0))
            return result
        finally:
            meter["type_save_s"] += time.perf_counter() - t
            flag["in_type_save"] = False

    def timed_save_store(*a, **k):
        t = time.perf_counter()
        try:
            return orig_save_store(*a, **k)
        finally:
            meter["semantic_save_s"] += time.perf_counter() - t

    def timed_save_stream(*a, **k):
        t = time.perf_counter()
        try:
            return orig_save_stream(*a, **k)
        finally:
            meter["stream_save_s"] += time.perf_counter() - t

    def timed_checksum(*a, **k):
        t = time.perf_counter()
        try:
            return orig_checksum(*a, **k)
        finally:
            if flag["in_type_save"]:
                meter["type_checksum_s"] += time.perf_counter() - t

    def timed_recluster(self):
        meter["recluster_count"] += 1
        flag["in_recluster"] = True
        t = time.perf_counter()
        try:
            return orig_recluster(self)
        finally:
            meter["recluster_total_s"] += time.perf_counter() - t
            flag["in_recluster"] = False

    def timed_frame_text(self, gidx):
        if not flag["in_recluster"]:
            return orig_frame_text(self, gidx)
        meter["frame_text_calls"] += 1
        t = time.perf_counter()
        try:
            return orig_frame_text(self, gidx)
        finally:
            meter["frame_text_recluster_s"] += time.perf_counter() - t

    sched_mod.save_type_store = timed_save_type
    sched_mod.save_store = timed_save_store
    sched_mod.save_stream_state = timed_save_stream
    sb_mod._canonical_checksum = timed_checksum
    sched_mod.FrameStreamScheduler.recluster = timed_recluster
    sched_mod.FrameStreamScheduler._frame_text = timed_frame_text
    try:
        yield
    finally:
        sched_mod.save_type_store = orig_save_type
        sched_mod.save_store = orig_save_store
        sched_mod.save_stream_state = orig_save_stream
        sb_mod._canonical_checksum = orig_checksum
        sched_mod.FrameStreamScheduler.recluster = orig_recluster
        sched_mod.FrameStreamScheduler._frame_text = orig_frame_text


def _derive(meter: Dict[str, float]) -> Dict[str, float]:
    backend_write = round(meter["type_save_s"] - meter["type_checksum_s"], 3)
    snapshot_build = meter["recluster_total_s"] - meter["type_save_s"]
    frame_text = meter["frame_text_recluster_s"]
    pure_rebuild = round(snapshot_build - frame_text, 3)
    return {
        "type_store_frame_text_query_s": round(frame_text, 3),   # _frame_text active-window backend re-query
        "type_store_pure_rebuild_s": pure_rebuild,               # records()+by_surface/relations pure Python
        "type_store_snapshot_build_s": round(snapshot_build, 3),  # = frame_text + pure_rebuild
        "type_store_backend_write_s": backend_write,
        "type_store_checksum_s": round(meter["type_checksum_s"], 3),
        "type_save_total_s": round(meter["type_save_s"], 3),
        "frame_text_calls": meter["frame_text_calls"],
        "type_row_writes": meter["type_row_writes"],
        "type_full_equivalent_row_writes": meter[
            "type_full_equivalent_row_writes"
        ],
        "semantic_save_s": round(meter["semantic_save_s"], 3),
        "stream_save_s": round(meter["stream_save_s"], 3),
        "recluster_count": meter["recluster_count"],
    }


def _write_partial(milestones, points) -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps({"partial": True, "milestones": list(milestones), "points": points},
                   ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )


def run(milestones: Sequence[int], provider, directory: Path) -> List[Dict]:
    largest = max(milestones)
    points: List[Dict] = []
    meter = _new_meter()
    sb.set_backend(sb.SqliteBackend(delta_enabled=True))
    try:
        scheduler = FrameStreamScheduler(
            directory, provider=provider,
            active_window_frames=PERSIST_INTERVAL, recurrence_externalized=True,
        )
        with instrument_store_breakdown(meter):
            for index, text in enumerate(leipzig_stream(largest)):
                scheduler.step(text)
                done = index + 1
                if done % 500 == 0:
                    print(f"  [measure] {done}/{largest} frames", flush=True)
                if done in milestones:
                    points.append({"scale": done, **_derive(meter)})
                    _write_partial(milestones, points)
                    print(f"  [snapshot] @{done}: partial saved ({len(points)} pts)", flush=True)
            scheduler.finalize()
    finally:
        sb.set_backend("json")
    return points


def rank_store_subcosts(point: Dict) -> List[Tuple[str, float]]:
    keys = ("type_store_frame_text_query_s", "type_store_pure_rebuild_s",
            "type_store_backend_write_s", "type_store_checksum_s",
            "semantic_save_s", "stream_save_s")
    return sorted(((k, point[k]) for k in keys), key=lambda kv: kv[1], reverse=True)


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    milestones = DEFAULT_MILESTONES
    if "--milestones" in argv:
        milestones = tuple(int(x) for x in argv[argv.index("--milestones") + 1].split(","))

    print("== WALL-1c segment-1: store-internal breakdown (probe, confirm culprit) ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    print(f"provider={provider.provider_kind} milestones={milestones} config=wall1(sqlite delta)")

    root = Path(tempfile.mkdtemp(prefix="wall1c_breakdown_"))
    failures: List[str] = []
    try:
        points = run(milestones, provider, root / "m")
        largest = points[-1]
        ranking = rank_store_subcosts(largest)
        biggest = ranking[0][0]
        if largest["recluster_count"] <= 0 or largest["type_save_total_s"] <= 0:
            failures.append("nonvacuous: no type_store save measured")

        verdict = (
            "frame_text active-window re-query dominates -> WALL-1c cut = dirty-surface SKIP at recluster "
            "(only rebuild dirty surfaces -> skips their _frame_text re-query AND write); not a backend-write delta"
            if biggest == "type_store_frame_text_query_s" else
            "pure Python rebuild dominates -> WALL-1e (records()/by_surface rebuild); dirty-surface skip still helps"
            if biggest == "type_store_pure_rebuild_s" else
            "backend write dominates -> dirty-surface backend delta (original 1c framing)"
            if biggest == "type_store_backend_write_s" else
            "checksum dominates -> WALL-1d (type checksum manifest) imminent"
            if biggest == "type_store_checksum_s" else
            f"{biggest} dominates -> reroute"
        )
        report = {
            "version": 1, "config": "wall1: sqlite delta + active_window + recurrence_externalized",
            "milestones": list(milestones), "provider": provider.provider_kind,
            "points": points,
            "store_subcost_ranking_at_largest": [[k, v] for k, v in ranking],
            "biggest_store_subcost": biggest,
            "verdict": verdict,
        }
        OUTPUT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

        print()
        print(f"-- store sub-cost ranking @{largest['scale']} (WALL-1 config) --")
        for k, v in ranking:
            print(f"  {k:<30} {v:9.3f}s")
        print(f"  recluster_count={largest['recluster_count']} type_save_total={largest['type_save_total_s']}s")
        print(
            "  type_row_writes="
            f"{largest['type_row_writes']} "
            "(full-equivalent="
            f"{largest['type_full_equivalent_row_writes']})"
        )
        print(f"-- verdict -> {verdict}")
        print(f"wrote {OUTPUT_PATH}")
    except Exception as exc:  # noqa: BLE001
        failures.append(str(exc))
        print(f"[check] wall1c_breakdown: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("RESULT: PASS - store internals broken down; culprit identified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
