"""WALL-2c3 current-wall reprobe: the post-WALL-1/2 geography (specs/
M6a_wall2c3_current_wall_probe_design.md).

Diagnostic, NOT in run_all. It answers three gating questions before any
WALL-2c / WALL-3 structural cut:

  Q1  Which phase is the biggest wall NOW — store / recall / online / kernel /
      memory — and how did WALL-1/2 move it off the stale 10k table?
  Q2  Is recall's member-pair growth still the WALL-2c trigger?
      (recall_s per-1k + share here; member_pairs slope owned by
      wall2_recall_cost_probe, already 70/202/346 @2k, late/early 4.9.)
  Q3  Is online still the WALL-3 trigger, and on WHICH side — symbolic jaccard
      (O(member)) or centroid embedding (O(cluster))? This is the one new
      measurement; everything else reuses SCALE-PROBE machinery verbatim.

CRITICAL (why this is not just "rerun SCALE-PROBE"): m6a_scale_probe.run_probe
builds the scheduler with DEFAULT config = JSON backend, no active window, no
recurrence externalization. WALL-1's store/memory cuts are sqlite-only, so a
naive rerun would measure the PRE-WALL-1 store wall (JSON full-write O(N^2)) and
report a false "store still biggest". This probe drives the WALL-1 config
(sqlite delta + active window + recurrence externalized) while importing
SCALE-PROBE's phase timers (Meters/instrument/wrap_online_ingest) so the phase
definitions never drift.

The old 10k geography (SCALE-PROBE, pre-WALL-1, JSON full-write):
  store 3161.18s / recall 2443.62s / online 925.07s / kernel 237.85s.
We compare RANKING and per-1k class only — never absolute seconds (red line 7).

Run:
    python -m weilan.lab.wall2c3_current_wall_probe
    python -m weilan.lab.wall2c3_current_wall_probe --milestones 1000,2000,5000
    python -m weilan.lab.wall2c3_current_wall_probe --smoke   # tiny machinery check
"""

import json
import shutil
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import weilan.memory.online_type as online_mod
import weilan.memory.storage_backend as sb
from weilan.lab.m6a_scale_probe import (
    Meters,
    SOURCE_PATH,
    classify_per_thousand,
    instrument,
    leipzig_stream,
    process_rss_sample,
    wrap_online_ingest,
)
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.online_type import OnlineTypeFormer
from weilan.runtime.scheduler import FrameStreamScheduler, PERSIST_INTERVAL

DEFAULT_MILESTONES = (1000, 2000, 5000)
OUTPUT_PATH = Path("memory_store") / "wall2c3_geography.json"
PHASES = ("store", "recall", "online", "kernel_competition")

# SCALE-PROBE 10k cumulative seconds, pre-WALL-1 (JSON full-write). Ranking-only
# reference (red line 7: never promise absolute seconds across configs).
OLD_10K_SECONDS = {
    "store": 3161.18,
    "recall": 2443.62,
    "online": 925.07,
    "kernel_competition": 237.85,
}


class ProbeError(Exception):
    """A measured property the probe asserts does not hold."""


# ---------------------------------------------------------------------------
# The one new measurement: online symbolic-jaccard vs centroid-embedding split
# ---------------------------------------------------------------------------

class OnlineSplitMeter:
    """Read-only timers/counters for the two halves of online assignment."""

    def __init__(self) -> None:
        self.seconds: Dict[str, float] = {"jaccard": 0.0, "centroid": 0.0}
        self.counts: Dict[str, int] = {
            "jaccard_calls": 0,
            "jaccard_member_comparisons": 0,
            "centroid_calls": 0,
            "centroid_comparisons": 0,
        }

    def fingerprint(self) -> dict:
        return {"counts": dict(sorted(self.counts.items()))}


@contextmanager
def instrument_online_split(meter: OnlineSplitMeter):
    """Time the symbolic jaccard side (``_blended``, O(member)) and the centroid
    embedding side (``centroid_similarities``, O(cluster)) inside online assign.

    Pure delegation: every wrapper calls the original and returns its result
    unchanged — read-only, proven by the zero-displacement check below.
    """

    orig_blended = OnlineTypeFormer._blended
    orig_centroid = online_mod.centroid_similarities

    def timed_blended(self, occ, cluster, emb_sim):
        meter.counts["jaccard_calls"] += 1
        meter.counts["jaccard_member_comparisons"] += len(cluster.member_contexts)
        started = time.perf_counter()
        try:
            return orig_blended(self, occ, cluster, emb_sim)
        finally:
            meter.seconds["jaccard"] += time.perf_counter() - started

    def timed_centroid(vec, centroids, use_numpy):
        meter.counts["centroid_calls"] += 1
        meter.counts["centroid_comparisons"] += len(centroids)
        started = time.perf_counter()
        try:
            return orig_centroid(vec, centroids, use_numpy)
        finally:
            meter.seconds["centroid"] += time.perf_counter() - started

    OnlineTypeFormer._blended = timed_blended
    online_mod.centroid_similarities = timed_centroid
    try:
        yield
    finally:
        OnlineTypeFormer._blended = orig_blended
        online_mod.centroid_similarities = orig_centroid


# ---------------------------------------------------------------------------
# WALL-1 configured scheduler (the whole point of this reprobe)
# ---------------------------------------------------------------------------

def wall1_backend() -> "sb.SqliteBackend":
    return sb.SqliteBackend(delta_enabled=True)


def make_wall1_scheduler(directory: Path, provider) -> FrameStreamScheduler:
    """The post-WALL-1 main-line config: sqlite delta + active window +
    recurrence externalized. (JSON default would measure the old store wall.)"""

    return FrameStreamScheduler(
        directory,
        provider=provider,
        active_window_frames=PERSIST_INTERVAL,
        recurrence_externalized=True,
    )


def fresh_dir(root: Path, name: str) -> Path:
    path = root / name
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)
    return path


def run_measured(
    directory: Path,
    provider,
    milestones: Sequence[int],
    meters: Meters,
    split: OnlineSplitMeter,
) -> List[Dict]:
    """Stream to max(milestones) under the WALL-1 config; snapshot cumulative
    phase seconds + RSS at each milestone. Phase timing is SCALE-PROBE's."""

    largest = max(milestones)
    points: List[Dict] = []
    sb.set_backend(wall1_backend())
    try:
        scheduler = make_wall1_scheduler(directory, provider)
        wrap_online_ingest(scheduler, meters)
        with instrument(meters, provider), instrument_online_split(split):
            for index, text in enumerate(leipzig_stream(largest)):
                scheduler.step(text)
                done = index + 1
                if done in milestones:
                    rss, rss_peak, rss_reason = process_rss_sample()
                    points.append(
                        {
                            "scale": done,
                            "seconds": {
                                phase: round(meters.timers.get(phase, 0.0), 3)
                                for phase in PHASES
                            },
                            "embed_cold_s": round(meters.timers.get("embed_cold", 0.0), 3),
                            "embed_hot_s": round(meters.timers.get("embed_hot", 0.0), 3),
                            "online_split_seconds": {
                                "jaccard": round(split.seconds["jaccard"], 3),
                                "centroid": round(split.seconds["centroid"], 3),
                            },
                            "online_split_counts": dict(sorted(split.counts.items())),
                            "rss_bytes": rss,
                            "rss_peak_bytes": rss_peak,
                            "rss_bytes_per_sentence": (
                                round(rss / done, 1) if rss is not None else None
                            ),
                            "rss_degradation_reason": rss_reason,
                        }
                    )
            scheduler.finalize()
    finally:
        sb.set_backend("json")
    return points


# ---------------------------------------------------------------------------
# House-style self-proofs (承 WALL-0 / wall2-probe)
# ---------------------------------------------------------------------------

def zero_displacement_check(root: Path, provider, sample: Sequence[str]) -> bool:
    """Instrumentation must be read-only: a baseline run and an instrumented run
    over the same WALL-1 stream must leave bit-identical backend-loaded stores."""

    baseline_dir = fresh_dir(root, "zero_base")
    instrumented_dir = fresh_dir(root, "zero_instr")
    baseline_backend = wall1_backend()
    sb.set_backend(baseline_backend)
    try:
        scheduler = make_wall1_scheduler(baseline_dir, provider)
        for text in sample:
            scheduler.step(text)
        scheduler.finalize()
        base_loads = backend_loads(baseline_backend, baseline_dir)
    finally:
        sb.set_backend("json")

    instrumented_backend = wall1_backend()
    meters = Meters()
    split = OnlineSplitMeter()
    sb.set_backend(instrumented_backend)
    try:
        scheduler = make_wall1_scheduler(instrumented_dir, provider)
        wrap_online_ingest(scheduler, meters)
        with instrument(meters, provider), instrument_online_split(split):
            for text in sample:
                scheduler.step(text)
            scheduler.finalize()
        instr_loads = backend_loads(instrumented_backend, instrumented_dir)
    finally:
        sb.set_backend("json")

    compare_loads(base_loads, instr_loads)  # raises on any divergence
    if split.counts["jaccard_calls"] <= 0 and split.counts["centroid_calls"] <= 0:
        raise ProbeError("online split instrument never fired on the sample")
    return True


def determinism_check(root: Path, provider, sample: Sequence[str]) -> dict:
    """Same stream, same counts-only fingerprint (seconds excluded by design)."""

    def run_once(tag: str) -> dict:
        meters = Meters()
        split = OnlineSplitMeter()
        sb.set_backend(wall1_backend())
        try:
            scheduler = make_wall1_scheduler(fresh_dir(root, tag), provider)
            wrap_online_ingest(scheduler, meters)
            with instrument(meters, provider), instrument_online_split(split):
                for text in sample:
                    scheduler.step(text)
                scheduler.finalize()
        finally:
            sb.set_backend("json")
        return {"counts": dict(sorted(meters.counts.items())), **split.fingerprint()}

    first = run_once("det_a")
    second = run_once("det_b")
    if first != second:
        raise ProbeError("same stream produced different counter output")
    return {"sample_frames": len(sample), "counts_only_match": True}


# ---------------------------------------------------------------------------
# Report: rank the walls, classify slopes, answer the three questions
# ---------------------------------------------------------------------------

def phase_series(points: List[Dict], phase: str) -> List[Tuple[int, float]]:
    return [(p["scale"], p["seconds"][phase]) for p in points]


def split_series(points: List[Dict], side: str) -> List[Tuple[int, float]]:
    return [(p["scale"], p["online_split_seconds"][side]) for p in points]


def rank_walls(largest_point: Dict) -> List[Tuple[str, float]]:
    return sorted(
        largest_point["seconds"].items(), key=lambda kv: kv[1], reverse=True
    )


def build_report(
    milestones: Sequence[int],
    provider_kind: str,
    points: List[Dict],
    zero_ok: bool,
    determinism: dict,
) -> dict:
    largest = points[-1]
    ranking = rank_walls(largest)
    classes = {phase: classify_per_thousand(phase_series(points, phase)) for phase in PHASES}
    jaccard_class = classify_per_thousand(split_series(points, "jaccard"))
    centroid_class = classify_per_thousand(split_series(points, "centroid"))
    online_total = largest["online_split_seconds"]["jaccard"] + largest["online_split_seconds"]["centroid"]
    jaccard_share = (
        largest["online_split_seconds"]["jaccard"] / online_total if online_total else 0.0
    )
    biggest, biggest_s = ranking[0]
    old_rank = sorted(OLD_10K_SECONDS.items(), key=lambda kv: kv[1], reverse=True)
    return {
        "version": 1,
        "config": "wall1: sqlite delta + active_window + recurrence_externalized",
        "milestones": list(milestones),
        "provider": provider_kind,
        "semantic_zero_displacement": zero_ok,
        "determinism_counts_only": determinism,
        "points": points,
        "answers": {
            "Q1_current_biggest_wall": {
                "ranking_seconds_at_largest": [[k, round(v, 3)] for k, v in ranking],
                "biggest": biggest,
                "per_1k_class": classes,
                "old_10k_ranking_pre_wall1_json": [[k, v] for k, v in old_rank],
                "note": (
                    "ranking + per-1k class only; absolute seconds not comparable "
                    "across configs (old=JSON full-write, new=sqlite delta)"
                ),
                "rss_peak_bytes": largest["rss_peak_bytes"],
                "rss_bytes_per_sentence_series": [
                    [p["scale"], p["rss_bytes_per_sentence"]] for p in points
                ],
            },
            "Q2_recall_member_pair_trigger": {
                "recall_per_1k_class": classes["recall"],
                "recall_seconds_at_largest": largest["seconds"]["recall"],
                "member_pairs_note": (
                    "pair slope owned by wall2_recall_cost_probe: 70/202/346 @2k, "
                    "late/early 4.9 (O(member) untouched by 2a/2b)"
                ),
            },
            "Q3_online_side": {
                "online_per_1k_class": classes["online"],
                "jaccard_seconds_at_largest": largest["online_split_seconds"]["jaccard"],
                "centroid_seconds_at_largest": largest["online_split_seconds"]["centroid"],
                "jaccard_share_of_split": round(jaccard_share, 4),
                "jaccard_per_1k_class": jaccard_class,
                "centroid_per_1k_class": centroid_class,
                "jaccard_member_comparisons_series": [
                    [p["scale"], p["online_split_counts"]["jaccard_member_comparisons"]]
                    for p in points
                ],
                "centroid_comparisons_series": [
                    [p["scale"], p["online_split_counts"]["centroid_comparisons"]]
                    for p in points
                ],
                "interpretation": (
                    "symbolic jaccard is the online wall side"
                    if jaccard_share >= 0.6
                    else "centroid embedding is the online wall side"
                    if jaccard_share <= 0.4
                    else "online cost split between symbolic and embedding sides"
                ),
            },
        },
    }


def check_report_nonvacuous(report: dict) -> None:
    if not report["semantic_zero_displacement"]:
        raise ProbeError("instrumented run changed backend-loaded stores")
    points = report["points"]
    if len(points) < 2:
        raise ProbeError("need >=2 scale points to read a slope")
    largest = points[-1]
    if sum(largest["seconds"].values()) <= 0:
        raise ProbeError("all phase timers empty")
    counts = largest["online_split_counts"]
    if counts["jaccard_member_comparisons"] <= 0:
        raise ProbeError("online jaccard side never measured")
    if counts["centroid_comparisons"] <= 0:
        raise ProbeError("online centroid side never measured")


def check_ranking_consistency(report: dict) -> None:
    ranking = report["answers"]["Q1_current_biggest_wall"]["ranking_seconds_at_largest"]
    values = [v for _k, v in ranking]
    if values != sorted(values, reverse=True):
        raise ProbeError("ranking is not sorted descending by seconds")
    biggest = report["answers"]["Q1_current_biggest_wall"]["biggest"]
    if biggest != ranking[0][0]:
        raise ProbeError("declared biggest wall disagrees with ranking head")


def selftest_ranking_tamper(report: dict) -> None:
    bad = json.loads(json.dumps(report, ensure_ascii=False))
    # Claim a different biggest wall than the ranking head supports.
    head = bad["answers"]["Q1_current_biggest_wall"]["ranking_seconds_at_largest"][0][0]
    bad["answers"]["Q1_current_biggest_wall"]["biggest"] = (
        "online" if head != "online" else "store"
    )
    try:
        check_ranking_consistency(bad)
    except ProbeError:
        return
    raise ProbeError("tampered biggest-wall claim was accepted")


def selftest_split_count_tamper(report: dict) -> None:
    bad = json.loads(json.dumps(report, ensure_ascii=False))
    bad["points"][-1]["online_split_counts"]["jaccard_member_comparisons"] = 0
    try:
        check_report_nonvacuous(bad)
    except ProbeError:
        return
    raise ProbeError("zeroed online jaccard count was accepted")


# ---------------------------------------------------------------------------
# Entry
# ---------------------------------------------------------------------------

def parse_milestones(argv: Sequence[str]) -> Tuple[int, ...]:
    args = list(argv)
    if "--smoke" in args:
        return (100, 200, 300)
    if "--milestones" in args:
        raw = args[args.index("--milestones") + 1]
        return tuple(int(x) for x in raw.split(","))
    return DEFAULT_MILESTONES


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    milestones = parse_milestones(argv)

    print("== WALL-2c3: current-wall reprobe (post-WALL-1/2 geography) ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1

    provider = default_provider()
    largest = max(milestones)
    print(
        f"provider={provider.provider_kind} milestones={milestones} "
        f"config=wall1(sqlite delta + active window + recurrence externalized)"
    )

    root = Path(tempfile.mkdtemp(prefix="wall2c3_geography_"))
    failures: List[str] = []
    report = None
    try:
        sample = tuple(leipzig_stream(min(150, largest)))
        try:
            zero_ok = zero_displacement_check(root, provider, sample)
            print("[check] wrapper_semantic_zero_displacement: PASS")
        except Exception as exc:
            failures.append(f"zero displacement failed: {exc}")
            zero_ok = False
            print(f"[check] wrapper_semantic_zero_displacement: FAIL - {exc}")

        try:
            determinism = determinism_check(root, provider, sample)
            print(f"[check] deterministic_counts: PASS ({determinism['sample_frames']} frame sample)")
        except ProbeError as exc:
            failures.append(str(exc))
            determinism = {"sample_frames": 0, "counts_only_match": False}
            print(f"[check] deterministic_counts: FAIL - {exc}")

        if not failures:
            meters = Meters()
            split = OnlineSplitMeter()
            points = run_measured(
                fresh_dir(root, "measure"), provider, milestones, meters, split
            )
            report = build_report(
                milestones, provider.provider_kind, points, zero_ok, determinism
            )
            for name, check in (
                ("reprobe_nonvacuous", check_report_nonvacuous),
                ("ranking_consistency", check_ranking_consistency),
            ):
                try:
                    check(report)
                    print(f"[check] {name}: PASS")
                except ProbeError as exc:
                    failures.append(str(exc))
                    print(f"[check] {name}: FAIL - {exc}")

            print()
            for name, selftest in (
                ("ranking_tamper_rejected", selftest_ranking_tamper),
                ("split_count_tamper_rejected", selftest_split_count_tamper),
            ):
                try:
                    selftest(report)
                    print(f"[self-test] {name}: PASS (bad input rejected)")
                except ProbeError as exc:
                    failures.append(f"self-test {name}: {exc}")
                    print(f"[self-test] {name}: FAIL - {exc}")

            OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
            OUTPUT_PATH.write_text(
                json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
                encoding="utf-8",
            )

            ans = report["answers"]
            print()
            print("-- Q1 current wall ranking (seconds @ largest, WALL-1 config) --")
            for phase, sec in ans["Q1_current_biggest_wall"]["ranking_seconds_at_largest"]:
                cls = ans["Q1_current_biggest_wall"]["per_1k_class"][phase]
                print(f"  {phase:<20} {sec:9.2f}s  per-1k:{cls}")
            print(f"  RSS peak: {ans['Q1_current_biggest_wall']['rss_peak_bytes']} bytes")
            print("-- Q3 online side split (seconds @ largest) --")
            print(
                f"  jaccard={ans['Q3_online_side']['jaccard_seconds_at_largest']}s "
                f"({ans['Q3_online_side']['jaccard_per_1k_class']}) "
                f"centroid={ans['Q3_online_side']['centroid_seconds_at_largest']}s "
                f"({ans['Q3_online_side']['centroid_per_1k_class']}) "
                f"jaccard_share={ans['Q3_online_side']['jaccard_share_of_split']}"
            )
            print(f"  -> {ans['Q3_online_side']['interpretation']}")
            print(f"wrote {OUTPUT_PATH}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - current-wall geography measured under WALL-1 config")
    return 0


if __name__ == "__main__":
    sys.exit(main())
