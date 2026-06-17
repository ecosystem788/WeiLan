"""WALL-4a post-3b geography watch (specs/M6a_wall4a_post3b_geography_watch_design.md).

Diagnostic, NOT in run_all, NOT a cut. After WALL-1/2/3 cut store/recall/online,
this re-ranks the geography under the WALL-1 config and lights up kernel/audit
watch — so the next cut lands on the measured biggest WALL, not the stale
2026-06-14 plan. It opens no knife: no audit-light, no PERF-1b, no cosine
reduction, no touching the M6b cluster-count cardiogram.

Six ledgers (design §怎么测):
  1. macro phase geography   store/recall/online/kernel/embed(provider) + per-1k class + ranking
  2. kernel watch            slot/step seconds+counts, candidate-count histogram
  3. audit runtime≈0         STATIC scan (no audit import in runtime path) + RUNTIME sentinel
                             (WirVerifier.verify_* call count == 0) → audit-light suspended
  4. store residual          type_store recluster full-write (WALL-2c3 registered)
  5. recall residual         member pairs / symbolic jaccard share (member-explosion)
  6. online M6b signal       cosine_comparisons + cluster_count mean/max/p95 + new-vs-absorb
                             (the first frame of the M6b cluster-pressure cardiogram; logged, never cut)

Reuses m6a_scale_probe phase timers verbatim (so phase defs never drift) and drives
the WALL-1 config (sqlite delta + active window + recurrence externalized), exactly
like wall2c3. Ranking + per-1k class only; never absolute-second promises (red line 7).

Run:
    python -m weilan.lab.wall4a_post3b_geography_watch
    python -m weilan.lab.wall4a_post3b_geography_watch --milestones 1000,2000,5000
    python -m weilan.lab.wall4a_post3b_geography_watch --smoke
"""

import json
import shutil
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import weilan.memory.online_type as online_mod
import weilan.memory.storage_backend as sb
import weilan.runtime.scheduler as sched_mod
import weilan.wir.verifier as wir_verifier_mod
from weilan.lab.layout_check import imported_names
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
from weilan.runtime.scheduler import FrameStreamScheduler, PERSIST_INTERVAL

DEFAULT_MILESTONES = (1000, 2000, 5000)
OUTPUT_PATH = Path("memory_store") / "wall4a_geography.json"
PHASES = ("store", "recall", "online", "kernel_competition")
MAJOR_PHASES = ("store", "recall", "online", "kernel_competition")

# WALL-2c3 @5k (post-WALL-1, PRE 2c-adopt / 3b). Ranking reference only — the
# point of this reprobe is to see how 2c-adopt + 3b moved this ordering.
OLD_5K_SECONDS = {
    "recall": 225.624,
    "online": 208.65,
    "store": 156.735,
    "kernel_competition": 90.208,
}

# Audit entry points that COULD appear in the runtime path (negative proof targets).
AUDIT_IMPORT_MODULES = ("weilan.wir.verifier", "weilan.wir.semantic_spine_verifier")


class ProbeError(Exception):
    """A measured property the probe asserts does not hold."""


# --------------------------------------------------------------------------- #
# Audit static scan (negative proof layer 1): the runtime stream / persistence
# path must not even import a WIR audit entry — exam-period organs stay in exams.
# --------------------------------------------------------------------------- #
def _runtime_path_sources() -> List[Tuple[str, str]]:
    import weilan.memory as mem_pkg
    import weilan.runtime.scheduler as sched_mod

    paths = [Path(sched_mod.__file__)]
    mem_dir = Path(mem_pkg.__file__).parent
    paths += [p for p in sorted(mem_dir.glob("*.py")) if p.stem != "__init__"]
    return [(p.stem, p.read_text(encoding="utf-8")) for p in paths]


def static_audit_refs() -> List[str]:
    refs: List[str] = []
    for name, src in _runtime_path_sources():
        for imported in imported_names(src):
            for marker in AUDIT_IMPORT_MODULES:
                if imported == marker or imported.startswith(marker + "."):
                    refs.append(f"{name} imports {imported}")
    return refs


# --------------------------------------------------------------------------- #
# Watch meter: cosine count (M6b signal), candidate histogram (kernel watch),
# audit runtime sentinels (negative proof layer 2). Read-only — delegates.
# --------------------------------------------------------------------------- #
class WatchMeter:
    def __init__(self) -> None:
        self.cosine_comparisons = 0
        self.candidate_hist: Dict[int, int] = {}
        self.audit_counts: Dict[str, int] = {
            "runtime_wir_verify_call_count": 0,
            "runtime_guard_audit_call_count": 0,
            "runtime_overmerge_audit_call_count": 0,
        }

    def fingerprint(self) -> dict:
        return {
            "cosine_comparisons": self.cosine_comparisons,
            "candidate_hist": {str(k): v for k, v in sorted(self.candidate_hist.items())},
            "audit_counts": dict(sorted(self.audit_counts.items())),
        }


@contextmanager
def instrument_watch(meter: WatchMeter):
    """Nest INSIDE m6a_scale_probe.instrument: counted_slot delegates to the
    already-installed timed_slot. centroid_similarities is not wrapped by m6a.
    The WirVerifier sentinels stay at 0 unless the runtime path calls them."""

    orig_cos = online_mod.centroid_similarities
    orig_slot = sched_mod.run_slot_competition
    orig_vstate = wir_verifier_mod.WirVerifier.verify_minimal_state
    orig_vdump = wir_verifier_mod.WirVerifier.verify_minimal_dump

    def counted_cos(vec, centroids, use_numpy):
        meter.cosine_comparisons += len(centroids)
        return orig_cos(vec, centroids, use_numpy)

    def counted_slot(*args, **kwargs):
        cands = kwargs.get("candidates", ())
        n = len(cands)
        meter.candidate_hist[n] = meter.candidate_hist.get(n, 0) + 1
        return orig_slot(*args, **kwargs)

    def sentinel_vstate(self, state):
        meter.audit_counts["runtime_wir_verify_call_count"] += 1
        return orig_vstate(self, state)

    def sentinel_vdump(self, dump):
        meter.audit_counts["runtime_wir_verify_call_count"] += 1
        return orig_vdump(self, dump)

    online_mod.centroid_similarities = counted_cos
    sched_mod.run_slot_competition = counted_slot
    wir_verifier_mod.WirVerifier.verify_minimal_state = sentinel_vstate
    wir_verifier_mod.WirVerifier.verify_minimal_dump = sentinel_vdump
    try:
        yield
    finally:
        online_mod.centroid_similarities = orig_cos
        sched_mod.run_slot_competition = orig_slot
        wir_verifier_mod.WirVerifier.verify_minimal_state = orig_vstate
        wir_verifier_mod.WirVerifier.verify_minimal_dump = orig_vdump


# --------------------------------------------------------------------------- #
# WALL-1 configured scheduler (same as wall2c3 — JSON default would mismeasure).
# --------------------------------------------------------------------------- #
def wall1_backend() -> "sb.SqliteBackend":
    return sb.SqliteBackend(delta_enabled=True)


def make_wall1_scheduler(directory: Path, provider) -> FrameStreamScheduler:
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


def cluster_signal(former) -> dict:
    """M6b cardiogram (ledger 6): per-surface cluster counts + new-vs-absorb.
    Logged, never cut — the high-frequency structure count is M6b's death-line."""

    sizes = sorted(len(bucket) for bucket in former.clusters.values())
    total_clusters = sum(sizes)
    total_members = sum(c.count for bucket in former.clusters.values() for c in bucket)
    top = sorted(
        ((surface, len(bucket)) for surface, bucket in former.clusters.items()),
        key=lambda kv: (-kv[1], kv[0]),
    )[:5]
    p95 = sizes[min(len(sizes) - 1, int(0.95 * len(sizes)))] if sizes else 0
    return {
        "surfaces": len(sizes),
        "cluster_count_mean": round(total_clusters / len(sizes), 4) if sizes else 0.0,
        "cluster_count_max": sizes[-1] if sizes else 0,
        "cluster_count_p95": p95,
        "cluster_count_per_surface_top5": [[s, n] for s, n in top],
        "total_clusters": total_clusters,
        "total_members": total_members,
        "new_over_absorb_ratio": (
            round(total_clusters / total_members, 4) if total_members else 0.0
        ),
    }


def _write_partial(milestones: Sequence[int], points: List[Dict]) -> None:
    """Persist raw points after each milestone so an OS-kill mid-stream (this
    laptop kills long single passes ~1.5k) still leaves the reached snapshots
    on disk. main() overwrites with the full report on clean completion."""

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(
            {"partial": True, "milestones": list(milestones), "points": points},
            ensure_ascii=False, indent=2, sort_keys=True,
        ),
        encoding="utf-8",
    )


def run_measured(
    directory: Path,
    provider,
    milestones: Sequence[int],
    meters: Meters,
    watch: WatchMeter,
) -> List[Dict]:
    largest = max(milestones)
    points: List[Dict] = []
    sb.set_backend(wall1_backend())
    try:
        scheduler = make_wall1_scheduler(directory, provider)
        wrap_online_ingest(scheduler, meters)
        with instrument(meters, provider), instrument_watch(watch):
            for index, text in enumerate(leipzig_stream(largest)):
                scheduler.step(text)
                done = index + 1
                if done % 500 == 0:
                    print(f"  [measure] {done}/{largest} frames", flush=True)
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
                            "kernel_step_s": round(meters.timers.get("kernel_step", 0.0), 3),
                            "slot_count": meters.counts.get("slot", 0),
                            "kernel_step_count": meters.counts.get("kernel_step", 0),
                            "cosine_comparisons": watch.cosine_comparisons,
                            "candidate_hist": {
                                str(k): v for k, v in sorted(watch.candidate_hist.items())
                            },
                            "cluster_signal": cluster_signal(scheduler._online),
                            "rss_bytes": rss,
                            "rss_peak_bytes": rss_peak,
                            "rss_bytes_per_sentence": (
                                round(rss / done, 1) if rss is not None else None
                            ),
                        }
                    )
                    _write_partial(milestones, points)
                    print(f"  [snapshot] @{done}: partial saved ({len(points)} pts)", flush=True)
            scheduler.finalize()
    finally:
        sb.set_backend("json")
    return points


# --------------------------------------------------------------------------- #
# House-style self-proofs (承 wall2c3)
# --------------------------------------------------------------------------- #
def zero_displacement_check(root: Path, provider, sample: Sequence[str]) -> bool:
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
    watch = WatchMeter()
    sb.set_backend(instrumented_backend)
    try:
        scheduler = make_wall1_scheduler(instrumented_dir, provider)
        wrap_online_ingest(scheduler, meters)
        with instrument(meters, provider), instrument_watch(watch):
            for text in sample:
                scheduler.step(text)
            scheduler.finalize()
        instr_loads = backend_loads(instrumented_backend, instrumented_dir)
    finally:
        sb.set_backend("json")

    compare_loads(base_loads, instr_loads)  # raises on any divergence
    if watch.cosine_comparisons <= 0:
        raise ProbeError("watch instrument never measured a cosine comparison")
    return True


def determinism_check(root: Path, provider, sample: Sequence[str]) -> dict:
    def run_once(tag: str) -> dict:
        meters = Meters()
        watch = WatchMeter()
        sb.set_backend(wall1_backend())
        try:
            scheduler = make_wall1_scheduler(fresh_dir(root, tag), provider)
            wrap_online_ingest(scheduler, meters)
            with instrument(meters, provider), instrument_watch(watch):
                for text in sample:
                    scheduler.step(text)
                scheduler.finalize()
        finally:
            sb.set_backend("json")
        # exclude embed_* counts: cache-state dependent (cold first run, hot
        # after), not a stream-structure determinism property.
        counts = {k: v for k, v in sorted(meters.counts.items()) if not k.startswith("embed")}
        return {"counts": counts, **watch.fingerprint()}

    if run_once("det_a") != run_once("det_b"):
        raise ProbeError("same stream produced different counter output")
    return {"sample_frames": len(sample), "counts_only_match": True}


# --------------------------------------------------------------------------- #
# Report: rank walls, classify slopes, route the next cut
# --------------------------------------------------------------------------- #
def phase_series(points: List[Dict], phase: str) -> List[Tuple[int, float]]:
    return [(p["scale"], p["seconds"][phase]) for p in points]


def rank_walls(largest_point: Dict) -> List[Tuple[str, float]]:
    return sorted(largest_point["seconds"].items(), key=lambda kv: kv[1], reverse=True)


def route_next(biggest: str, classes: Dict[str, str]) -> str:
    if biggest == "kernel_competition":
        return (
            "kernel biggest — PERF-1b only if 架构类 superlinear; if linear, 可行性闸 (另议运行策略, 不当架构墙)"
            if classes.get("kernel_competition") == "superlinear"
            else "kernel biggest but LINEAR — 可行性闸 only (M6b 实验运行策略), NOT an architecture wall"
        )
    if biggest == "store":
        return "store biggest — candidate WALL-1c (type_store / recluster delta)"
    if biggest == "recall":
        return "recall biggest — candidate WALL-2d (symbolic member bound); confirm via member pairs"
    if biggest == "online":
        return "online biggest — its head is per-cluster cosine = M6b 簇数, hand to M6b, do NOT cut"
    return f"{biggest} biggest — inspect ledgers before routing"


def build_report(
    milestones, provider_kind, points, zero_ok, determinism, audit_refs, audit_counts
) -> dict:
    largest = points[-1]
    ranking = rank_walls(largest)
    classes = {phase: classify_per_thousand(phase_series(points, phase)) for phase in PHASES}
    biggest, _ = ranking[0]
    old_rank = sorted(OLD_5K_SECONDS.items(), key=lambda kv: kv[1], reverse=True)
    return {
        "version": 1,
        "config": "wall1: sqlite delta + active_window + recurrence_externalized",
        "milestones": list(milestones),
        "provider": provider_kind,
        "semantic_zero_displacement": zero_ok,
        "determinism_counts_only": determinism,
        "points": points,
        "ledgers": {
            "1_macro_geography": {
                "ranking_seconds_at_largest": [[k, round(v, 3)] for k, v in ranking],
                "biggest": biggest,
                "per_1k_class": classes,
                "old_5k_ranking_wall2c3": [[k, v] for k, v in old_rank],
                "note": "ranking + per-1k class only; absolute seconds not comparable across configs",
            },
            "2_kernel_watch": {
                "kernel_competition_seconds": largest["seconds"]["kernel_competition"],
                "kernel_step_seconds": largest["kernel_step_s"],
                "slot_count": largest["slot_count"],
                "kernel_step_count": largest["kernel_step_count"],
                "seconds_per_slot": (
                    round(largest["seconds"]["kernel_competition"] / largest["slot_count"], 6)
                    if largest["slot_count"] else 0.0
                ),
                "candidate_hist": largest["candidate_hist"],
                "kernel_per_1k_class": classes["kernel_competition"],
            },
            "3_audit_runtime_confirmation": {
                "static_refs_in_runtime_path": audit_refs,
                "runtime_sentinel_counts": audit_counts,
                "audit_light_trigger": (
                    "suspended"
                    if not audit_refs and not any(audit_counts.values())
                    else "REVIEW: runtime audit present"
                ),
                "note": "negative proof: static (no import) + runtime sentinel (call count==0)",
            },
            "4_store_residual": {
                "store_per_1k_class": classes["store"],
                "store_seconds_at_largest": largest["seconds"]["store"],
                "note": "type_store recluster full-write registered residual (WALL-2c3); WALL-1c candidate",
            },
            "5_recall_residual": {
                "recall_per_1k_class": classes["recall"],
                "recall_seconds_at_largest": largest["seconds"]["recall"],
                "note": "symbolic avg-jaccard still walks members (WALL-2c-adopt cut embedding only); "
                "member-pair slope owned by wall2_recall_cost_probe",
            },
            "6_online_m6b_signal": {
                "cosine_comparisons_series": [[p["scale"], p["cosine_comparisons"]] for p in points],
                "cluster_signal_at_largest": largest["cluster_signal"],
                "note": "M6b cardiogram first frame — per-cluster cosine = 簇数; logged, NEVER cut",
            },
        },
        "routing": route_next(biggest, classes),
    }


# --------------------------------------------------------------------------- #
# Checks + teeth
# --------------------------------------------------------------------------- #
def check_report_nonvacuous(report: dict) -> None:
    if not report["semantic_zero_displacement"]:
        raise ProbeError("instrumented run changed backend-loaded stores")
    if len(report["points"]) < 2:
        raise ProbeError("need >=2 scale points to read a slope")
    largest = report["points"][-1]
    if sum(largest["seconds"].values()) <= 0:
        raise ProbeError("all phase timers empty")
    if largest["cosine_comparisons"] <= 0:
        raise ProbeError("online cosine (M6b signal) never measured")
    if largest["cluster_signal"]["total_clusters"] <= 0:
        raise ProbeError("cluster signal vacuous")


def check_phase_accounting_sanity(report: dict) -> None:
    """SOFT (design refinement 1): every MAJOR phase must appear and be nonzero —
    catch a dropped big account. NOT a strict sum==total closure (m6a timing has
    nested wrapper overhead; strict closure would make the probe brittle)."""

    largest = report["points"][-1]
    for phase in MAJOR_PHASES:
        if phase not in largest["seconds"]:
            raise ProbeError(f"missing_phase: major phase {phase} absent from account")
        if largest["seconds"][phase] <= 0:
            raise ProbeError(f"missing_phase: major phase {phase} measured zero (likely uncounted)")
    ranking = report["ledgers"]["1_macro_geography"]["ranking_seconds_at_largest"]
    values = [v for _k, v in ranking]
    if values != sorted(values, reverse=True):
        raise ProbeError("ranking_sanity: ranking not sorted descending")
    if report["ledgers"]["1_macro_geography"]["biggest"] != ranking[0][0]:
        raise ProbeError("ranking_sanity: declared biggest disagrees with ranking head")


def check_audit_confirmation(report: dict) -> None:
    """audit≈0 negative proof (design refinement 2): static (no import) AND
    runtime sentinel (call count 0). Either non-empty trips it."""

    audit = report["ledgers"]["3_audit_runtime_confirmation"]
    if audit["static_refs_in_runtime_path"]:
        raise ProbeError(f"runtime path statically references audit: {audit['static_refs_in_runtime_path']}")
    if any(audit["runtime_sentinel_counts"].values()):
        raise ProbeError(f"runtime audit sentinel fired: {audit['runtime_sentinel_counts']}")
    if audit["audit_light_trigger"] != "suspended":
        raise ProbeError("audit_light_trigger not suspended despite ≈0 evidence")


def selftest_audit_sentinel_tooth(report: dict) -> None:
    # plant a single runtime audit call → confirmation must go red.
    bad = json.loads(json.dumps(report, ensure_ascii=False))
    bad["ledgers"]["3_audit_runtime_confirmation"]["runtime_sentinel_counts"][
        "runtime_wir_verify_call_count"
    ] = 1
    try:
        check_audit_confirmation(bad)
    except ProbeError:
        return
    raise ProbeError("planted runtime audit call was accepted")


def selftest_classify_mislabel_tooth() -> None:
    # a clearly superlinear series must NOT be classified linear.
    superlinear = [(1000, 1.0), (2000, 4.0), (5000, 25.0)]
    if classify_per_thousand(superlinear) != "superlinear":
        raise ProbeError("classifier mislabelled a superlinear series as non-superlinear")
    linear = [(1000, 1.0), (2000, 2.0), (5000, 5.0)]
    if classify_per_thousand(linear) == "superlinear":
        raise ProbeError("classifier mislabelled a linear series as superlinear")


def selftest_missing_phase_tooth(report: dict) -> None:
    # drop a major phase to zero → soft sanity must catch it.
    bad = json.loads(json.dumps(report, ensure_ascii=False))
    bad["points"][-1]["seconds"]["store"] = 0.0
    try:
        check_phase_accounting_sanity(bad)
    except ProbeError:
        return
    raise ProbeError("dropped major phase was accepted")


# --------------------------------------------------------------------------- #
def parse_milestones(argv: Sequence[str]) -> Tuple[int, ...]:
    args = list(argv)
    if "--smoke" in args:
        return (100, 200, 300)
    if "--milestones" in args:
        return tuple(int(x) for x in args[args.index("--milestones") + 1].split(","))
    return DEFAULT_MILESTONES


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    milestones = parse_milestones(argv)

    print("== WALL-4a: post-3b geography watch (re-rank + kernel/audit watch, no cut) ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    print(
        f"provider={provider.provider_kind} milestones={milestones} "
        f"config=wall1(sqlite delta + active window + recurrence externalized)"
    )

    root = Path(tempfile.mkdtemp(prefix="wall4a_geography_"))
    failures: List[str] = []
    report = None
    try:
        # audit static scan first — cheap, independent of the stream.
        audit_refs = static_audit_refs()
        print(f"[scan] audit_static_refs_in_runtime_path: {audit_refs if audit_refs else 'none'}")

        # --measure-only: the equivalence passes (zero_displacement, determinism)
        # are scale-invariant and validated at smoke; skipping them keeps the
        # measure pass in a clean process with full RAM headroom (the 3 small
        # pre-passes' residue + the 5k pass tipped the laptop into an OS-kill at
        # ~1.5k). Partial JSON is written per milestone regardless.
        measure_only = "--measure-only" in argv
        if measure_only:
            zero_ok = True
            determinism = {"sample_frames": 0, "counts_only_match": True, "validated_at": "smoke"}
            print("[check] wrapper_semantic_zero_displacement: SKIP (validated at smoke; --measure-only)")
            print("[check] deterministic_counts: SKIP (validated at smoke; --measure-only)")
        else:
            sample = tuple(leipzig_stream(min(150, max(milestones))))
            try:
                zero_ok = zero_displacement_check(root, provider, sample)
                print("[check] wrapper_semantic_zero_displacement: PASS")
            except Exception as exc:  # noqa: BLE001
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
            watch = WatchMeter()
            points = run_measured(fresh_dir(root, "measure"), provider, milestones, meters, watch)
            report = build_report(
                milestones, provider.provider_kind, points, zero_ok, determinism,
                audit_refs, dict(watch.audit_counts),
            )
            for name, check in (
                ("report_nonvacuous", check_report_nonvacuous),
                ("phase_accounting_sanity", check_phase_accounting_sanity),
                ("audit_confirmation", check_audit_confirmation),
            ):
                try:
                    check(report)
                    print(f"[check] {name}: PASS")
                except ProbeError as exc:
                    failures.append(str(exc))
                    print(f"[check] {name}: FAIL - {exc}")

            print()
            for name, selftest in (
                ("audit_sentinel_tooth", lambda: selftest_audit_sentinel_tooth(report)),
                ("classify_mislabel_tooth", selftest_classify_mislabel_tooth),
                ("missing_phase_tooth", lambda: selftest_missing_phase_tooth(report)),
            ):
                try:
                    selftest()
                    print(f"[self-test] {name}: PASS (bad input rejected)")
                except ProbeError as exc:
                    failures.append(f"self-test {name}: {exc}")
                    print(f"[self-test] {name}: FAIL - {exc}")

            OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
            OUTPUT_PATH.write_text(
                json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
                encoding="utf-8",
            )

            geo = report["ledgers"]["1_macro_geography"]
            print()
            print("-- macro geography (seconds @ largest, WALL-1 config) --")
            for phase, sec in geo["ranking_seconds_at_largest"]:
                print(f"  {phase:<20} {sec:9.2f}s  per-1k:{geo['per_1k_class'][phase]}")
            print(f"  (WALL-2c3 旧序 @5k: {[k for k,_ in geo['old_5k_ranking_wall2c3']]})")
            au = report["ledgers"]["3_audit_runtime_confirmation"]
            print(f"-- audit runtime: static_refs={au['static_refs_in_runtime_path'] or 'none'} "
                  f"sentinel={au['runtime_sentinel_counts']} -> {au['audit_light_trigger']}")
            sig = report["ledgers"]["6_online_m6b_signal"]["cluster_signal_at_largest"]
            print(f"-- M6b signal: cluster_count mean={sig['cluster_count_mean']} max={sig['cluster_count_max']} "
                  f"p95={sig['cluster_count_p95']} new/absorb={sig['new_over_absorb_ratio']}")
            print(f"-- routing -> {report['routing']}")
            print(f"wrote {OUTPUT_PATH}")
    except Exception as exc:  # noqa: BLE001
        failures.append(str(exc))
        print(f"[check] wall4a_geography: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - post-3b geography re-ranked; kernel/audit watch lit; no cut opened")
    return 0


if __name__ == "__main__":
    sys.exit(main())
