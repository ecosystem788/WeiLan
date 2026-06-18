"""POST-WALL-1C-GEOGRAPHY-1 (specs/M6a_post_wall1c_geography_watch_design.md).

Diagnostic, NOT in run_all, NOT a cut. WALL-1c cut store's main wall
(`_frame_text` re-query 896->40s); the承重图 is stale again. This re-ranks the
geography on the WALL-1c main line and adds a store-INTERNAL breakdown so the
checksum suspicion can be filed (or dismissed) on evidence, not on a single
point. It opens no knife: no checksum touch, no cosine reduction, no cluster cut,
no ANN.

Reuse, never rebuild: the three instruments are imported verbatim and nested —
  m6a_scale_probe.instrument         macro phase timers (store/recall/online/kernel) + provider
  wall4a.instrument_watch            cosine count + candidate hist + audit sentinels
  wall1c_store_breakdown.instrument  store-internal split (frame_text/write/checksum/pure_rebuild)
They patch different layers (save_* chain-wrap, recluster/_frame_text only in the
breakdown), so the three accumulators never cross-pollute.

Six ledgers (design §怎么测) + a store-internal ledger:
  1 macro geography     store/recall/online/kernel/provider per-1k class + ranking, vs wall4a (1c-before)
  2 kernel watch        slot/step seconds+counts (架构类 vs 可行性类)
  3 audit runtime≈0     static scan + runtime sentinel -> audit-light suspended
  4 store internal      frame_text/backend_write/checksum/pure_rebuild per-1k (checksum 立案证据)
  5 recall residual     recall per-1k slope
  6 online M6b signal   cosine + cluster_count (logged, NEVER cut)

Four-exit routing (design): A checksum->WALL-1d · B recall->WALL-2d ·
C online linear->M6b · D online superlinear->WALL-3c (簇数不砍).

Run:
    python -u -m weilan.lab.post_wall1c_geography_watch
    python -u -m weilan.lab.post_wall1c_geography_watch --milestones 1000,2000,5000
    python -u -m weilan.lab.post_wall1c_geography_watch --smoke
    python -u -m weilan.lab.post_wall1c_geography_watch --measure-only
"""

import json
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.m6a_scale_probe import (
    Meters,
    SOURCE_PATH,
    classify_per_thousand,
    instrument,
    leipzig_stream,
    wrap_online_ingest,
)
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.lab.wall1c_store_breakdown_probe import (
    _derive,
    _new_meter,
    instrument_store_breakdown,
)
from weilan.lab.wall4a_post3b_geography_watch import (
    ProbeError,
    WatchMeter,
    check_audit_confirmation,
    check_phase_accounting_sanity,
    cluster_signal,
    fresh_dir,
    instrument_watch,
    make_wall1_scheduler,
    phase_series,
    rank_walls,
    selftest_audit_sentinel_tooth,
    selftest_classify_mislabel_tooth,
    selftest_missing_phase_tooth,
    static_audit_refs,
    wall1_backend,
)
from weilan.language_ingress.embedding_provider import default_provider

DEFAULT_MILESTONES = (1000, 2000)
OUTPUT_PATH = Path("memory_store") / "post_wall1c_geography.json"

# Macro phases ranked (store/recall/online/kernel + provider). audit is the
# negative-proof ledger (≈0), it does not enter the seconds ranking.
PHASES_RANKED = ("store", "recall", "online", "kernel_competition", "provider")
MAJOR_PHASES = ("store", "recall", "online", "kernel_competition")
STORE_SUBCOSTS = (
    "type_store_frame_text_query_s",
    "type_store_pure_rebuild_s",
    "type_store_backend_write_s",
    "type_store_checksum_s",
)

# wall4a @1k/2k (1c-BEFORE, same machine/config). Ranking + magnitude reference
# only — did WALL-1c make store retreat? (red line 7: not an absolute promise.)
WALL4A_BEFORE_1C = {
    "store": {1000: 65.31, 2000: 167.26},
    "recall": {1000: 17.26, 2000: 36.30},
    "kernel_competition": {1000: 21.06, 2000: 31.69},
    "online": {1000: 5.26, 2000: 12.18},
}


# --------------------------------------------------------------------------- #
# Measured run: three-layer nest (macro + watch + store-internal)
# --------------------------------------------------------------------------- #
def _write_partial(milestones: Sequence[int], points: List[Dict]) -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(
            {"partial": True, "milestones": list(milestones), "points": points},
            ensure_ascii=False, indent=2, sort_keys=True,
        ),
        encoding="utf-8",
    )


def _point(done: int, meters: Meters, watch: WatchMeter, store_meter: Dict, former) -> Dict:
    embed = meters.timers.get("embed_cold", 0.0) + meters.timers.get("embed_hot", 0.0)
    seconds = {phase: round(meters.timers.get(phase, 0.0), 3) for phase in MAJOR_PHASES}
    seconds["provider"] = round(embed, 3)
    return {
        "scale": done,
        "seconds": seconds,
        "store_internal": _derive(store_meter),
        "kernel_step_s": round(meters.timers.get("kernel_step", 0.0), 3),
        "slot_count": meters.counts.get("slot", 0),
        "kernel_step_count": meters.counts.get("kernel_step", 0),
        "cosine_comparisons": watch.cosine_comparisons,
        "candidate_hist": {str(k): v for k, v in sorted(watch.candidate_hist.items())},
        "cluster_signal": cluster_signal(former),
    }


def run_measured(
    directory: Path,
    provider,
    milestones: Sequence[int],
    meters: Meters,
    watch: WatchMeter,
    store_meter: Dict,
) -> List[Dict]:
    largest = max(milestones)
    points: List[Dict] = []
    sb.set_backend(wall1_backend())
    try:
        scheduler = make_wall1_scheduler(directory, provider)
        wrap_online_ingest(scheduler, meters)
        with instrument(meters, provider), instrument_watch(watch), \
                instrument_store_breakdown(store_meter):
            for index, text in enumerate(leipzig_stream(largest)):
                scheduler.step(text)
                done = index + 1
                if done % 500 == 0:
                    print(f"  [measure] {done}/{largest} frames", flush=True)
                if done in milestones:
                    points.append(_point(done, meters, watch, store_meter, scheduler._online))
                    _write_partial(milestones, points)
                    print(f"  [snapshot] @{done}: partial saved ({len(points)} pts)", flush=True)
            scheduler.finalize()
    finally:
        sb.set_backend("json")
    return points


# --------------------------------------------------------------------------- #
# Self-proofs (three-layer: assert the FULL probe stack is read-only + deterministic)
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
    meters, watch, store_meter = Meters(), WatchMeter(), _new_meter()
    sb.set_backend(instrumented_backend)
    try:
        scheduler = make_wall1_scheduler(instrumented_dir, provider)
        wrap_online_ingest(scheduler, meters)
        with instrument(meters, provider), instrument_watch(watch), \
                instrument_store_breakdown(store_meter):
            for text in sample:
                scheduler.step(text)
            scheduler.finalize()
        instr_loads = backend_loads(instrumented_backend, instrumented_dir)
    finally:
        sb.set_backend("json")

    compare_loads(base_loads, instr_loads)  # raises on any divergence
    if watch.cosine_comparisons <= 0:
        raise ProbeError("watch instrument never measured a cosine comparison")
    if store_meter["type_save_calls"] <= 0:
        raise ProbeError("store-breakdown instrument never saw a type save")
    return True


def determinism_check(root: Path, provider, sample: Sequence[str]) -> dict:
    def run_once(tag: str) -> dict:
        meters, watch, store_meter = Meters(), WatchMeter(), _new_meter()
        sb.set_backend(wall1_backend())
        try:
            scheduler = make_wall1_scheduler(fresh_dir(root, tag), provider)
            wrap_online_ingest(scheduler, meters)
            with instrument(meters, provider), instrument_watch(watch), \
                    instrument_store_breakdown(store_meter):
                for text in sample:
                    scheduler.step(text)
                scheduler.finalize()
        finally:
            sb.set_backend("json")
        counts = {k: v for k, v in sorted(meters.counts.items()) if not k.startswith("embed")}
        store_counts = {
            "frame_text_calls": store_meter["frame_text_calls"],
            "type_row_writes": store_meter["type_row_writes"],
            "recluster_count": store_meter["recluster_count"],
        }
        return {"counts": counts, "store": store_counts, **watch.fingerprint()}

    if run_once("det_a") != run_once("det_b"):
        raise ProbeError("same stream produced different counter output")
    return {"sample_frames": len(sample), "counts_only_match": True}


# --------------------------------------------------------------------------- #
# Report: rank walls, split store, route the next cut (four exits)
# --------------------------------------------------------------------------- #
def store_subcost_series(points: List[Dict], sub: str) -> List[Tuple[int, float]]:
    return [(p["scale"], p["store_internal"][sub]) for p in points]


def rank_store_subcosts(largest: Dict) -> List[Tuple[str, float]]:
    return sorted(
        ((sub, largest["store_internal"][sub]) for sub in STORE_SUBCOSTS),
        key=lambda kv: kv[1], reverse=True,
    )


def route_next(biggest: str, classes: Dict[str, str],
               store_rank: List[Tuple[str, float]], store_classes: Dict[str, str],
               milestones: List[int] = None) -> str:
    if biggest == "store":
        sub = store_rank[0][0]
        if sub == "type_store_checksum_s":
            c = store_classes.get("type_store_checksum_s")
            if c == "superlinear":
                max_ms = max(milestones) if milestones else 0
                if max_ms >= 5000:
                    return ("出口 A 成立：checksum 已经 1k/2k/5k 多点确认为 store 内第一 + "
                            "per-1k superlinear -> WALL-1d 立案 (row_hash+keys_xor manifest); "
                            "硬约束: 不削冷启一致 / 不放篡改 / 保 type·relation·occurrence 逐位等价")
                return ("出口 A: store 居首且 store 内 checksum 主导 + per-1k superlinear -> "
                        "补 5k 多点确认后开 WALL-1d (row_hash+keys_xor manifest); "
                        "硬约束: 不削冷启一致 / 不放篡改 / 保 type·relation·occurrence 逐位等价")
            return (f"store 内 checksum 最大但 per-1k={c} (未明显上升) -> 嫌疑未立案, "
                    "补点观察, 不动安全层 (单点不立案)")
        if sub == "type_store_backend_write_s":
            return ("store 内 backend_write 主导 (WALL-1c 已拆一轮 dirty-surface) -> "
                    "inspect dirty 粒度, 非 checksum 出口")
        if sub == "type_store_frame_text_query_s":
            return ("store 内 frame_text 仍主导 -> 预期已塌; 若未塌则 WALL-1c occurrence reuse 失效, 回查 1c")
        if sub == "type_store_pure_rebuild_s":
            return "store 内 pure_rebuild 主导 -> WALL-1e (纯 Python 建账); 段1 曾判非墙, 复核"
        return f"store biggest, 内部 {sub} 主导 -> inspect"
    if biggest == "recall":
        return ("出口 B: recall 重新成主墙 -> WALL-2d (symbolic member bound); "
                "不跳 ANN, 先 exact index / candidate bound (可复算/可解释优先)")
    if biggest == "online":
        c = classes.get("online")
        if c == "superlinear":
            return ("出口 D: online (per-cluster cosine) per-1k superlinear / 簇压力上来 -> "
                    "WALL-3c 簇结构诊断 (churn / merge-split); 钉死不砍簇数 -- "
                    "簇数超线性可能是 M6b 坍缩死刑线信号, 移交 M6b 判达峰-坍缩 vs 线性证伪")
        return ("出口 C: online 最大但 per-1k linear -> 最大项非墙, 系正常肌肉成本; "
                "PERF-WALL 阶段性过关, 转 M6b 科学测量 (或先 5k/10k 复测 PROFILE-DRIFT 后 M6a 质量门)")
    if biggest == "kernel_competition":
        c = classes.get("kernel_competition")
        if c == "superlinear":
            return "kernel per-1k superlinear -> 架构类, 触发 PERF-1b"
        return "kernel biggest 但 linear -> 可行性闸 (M6b 运行策略: 切片/并行/硬件), 不当架构墙"
    if biggest == "provider":
        return "provider (embedding) 成最大 -> WALL-5 / provider cache; 确认 cold vs hot 占比"
    return f"{biggest} biggest -> inspect ledgers before routing"


def _store_now_vs_before(points: List[Dict]) -> Dict[str, str]:
    """store macro phase now vs wall4a 1c-before, at matching scales (magnitude only)."""

    out = {}
    for p in points:
        scale = p["scale"]
        before = WALL4A_BEFORE_1C["store"].get(scale)
        now = p["seconds"]["store"]
        if before:
            out[str(scale)] = f"{now:.1f}s now vs {before:.1f}s before (x{now / before:.2f})"
    return out


def build_report(milestones, provider_kind, points, zero_ok, determinism,
                 audit_refs, audit_counts) -> dict:
    largest = points[-1]
    ranking = rank_walls(largest)
    classes = {phase: classify_per_thousand(phase_series(points, phase)) for phase in PHASES_RANKED}
    store_classes = {sub: classify_per_thousand(store_subcost_series(points, sub)) for sub in STORE_SUBCOSTS}
    store_rank = rank_store_subcosts(largest)
    biggest = ranking[0][0]
    return {
        "version": 1,
        "config": "wall1c main line: sqlite delta + active_window + recurrence_externalized + occurrence reuse",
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
                "wall4a_before_1c_seconds": WALL4A_BEFORE_1C,
                "store_now_vs_before": _store_now_vs_before(points),
                "note": "ranking + per-1k class only; absolute seconds jitter ~24% across passes (red line 7)",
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
            "4_store_internal": {
                "subcost_ranking_at_largest": [[k, round(v, 3)] for k, v in store_rank],
                "biggest_subcost": store_rank[0][0],
                "per_1k_class": store_classes,
                "type_save_total_s": largest["store_internal"]["type_save_total_s"],
                "type_row_writes": largest["store_internal"]["type_row_writes"],
                "frame_text_calls": largest["store_internal"]["frame_text_calls"],
                "note": "WALL-1c cut frame_text; checksum filed ONLY if it leads AND per-1k superlinear (multi-point)",
            },
            "5_recall_residual": {
                "recall_per_1k_class": classes["recall"],
                "recall_seconds_at_largest": largest["seconds"]["recall"],
                "note": "symbolic avg-jaccard still walks members (WALL-2c-adopt cut embedding only)",
            },
            "6_online_m6b_signal": {
                "cosine_comparisons_series": [[p["scale"], p["cosine_comparisons"]] for p in points],
                "online_per_1k_class": classes["online"],
                "cluster_signal_at_largest": largest["cluster_signal"],
                "note": "M6b cardiogram — per-cluster cosine = 簇数; logged, NEVER cut",
            },
        },
        "routing": route_next(biggest, classes, store_rank, store_classes, milestones),
    }


# --------------------------------------------------------------------------- #
# Checks + the fifth tooth (store breakdown sanity)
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
    if largest["store_internal"]["type_save_total_s"] <= 0:
        raise ProbeError("store internal breakdown vacuous (no type save measured)")


def check_store_breakdown_sanity(report: dict) -> None:
    """The fifth tooth's check (design): the checksum suspicion is filed on this
    account, so the account itself must be complete — a dropped checksum or
    frame_text subcost makes the verdict untrustworthy."""

    largest = report["points"][-1]["store_internal"]
    for sub in STORE_SUBCOSTS:
        if sub not in largest or largest[sub] is None:
            raise ProbeError(f"store_breakdown_sanity: subcost {sub} absent from account")
    if largest["type_save_total_s"] <= 0:
        raise ProbeError("store_breakdown_sanity: type save total vacuous")
    ledger = report["ledgers"]["4_store_internal"]
    if ledger["subcost_ranking_at_largest"][0][0] != ledger["biggest_subcost"]:
        raise ProbeError("store_breakdown_sanity: declared biggest subcost disagrees with ranking head")


def selftest_store_breakdown_tooth(report: dict) -> None:
    # drop the checksum subcost from the account → sanity must catch it.
    bad = json.loads(json.dumps(report, ensure_ascii=False))
    bad["points"][-1]["store_internal"].pop("type_store_checksum_s", None)
    try:
        check_store_breakdown_sanity(bad)
    except ProbeError:
        return
    raise ProbeError("dropped checksum subcost was accepted")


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

    print("== POST-WALL-1C-GEOGRAPHY-1: re-rank after 1c + store-internal split (no cut) ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    print(
        f"provider={provider.provider_kind} milestones={milestones} "
        f"config=wall1c(sqlite delta + active window + recurrence externalized + occurrence reuse)"
    )

    root = Path(tempfile.mkdtemp(prefix="post_wall1c_geo_"))
    failures: List[str] = []
    report = None
    try:
        audit_refs = static_audit_refs()
        print(f"[scan] audit_static_refs_in_runtime_path: {audit_refs if audit_refs else 'none'}")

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
            meters, watch, store_meter = Meters(), WatchMeter(), _new_meter()
            points = run_measured(fresh_dir(root, "measure"), provider, milestones,
                                  meters, watch, store_meter)
            report = build_report(milestones, provider.provider_kind, points, zero_ok,
                                  determinism, audit_refs, dict(watch.audit_counts))

            for name, check in (
                ("report_nonvacuous", check_report_nonvacuous),
                ("phase_accounting_sanity", check_phase_accounting_sanity),
                ("audit_confirmation", check_audit_confirmation),
                ("store_breakdown_sanity", check_store_breakdown_sanity),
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
                ("store_breakdown_tooth", lambda: selftest_store_breakdown_tooth(report)),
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
            st = report["ledgers"]["4_store_internal"]
            print()
            print("-- macro geography (seconds @ largest, wall1c config) --")
            for phase, sec in geo["ranking_seconds_at_largest"]:
                print(f"  {phase:<20} {sec:9.2f}s  per-1k:{geo['per_1k_class'][phase]}")
            print(f"  store now vs 1c-before: {geo['store_now_vs_before']}")
            print("-- store internal split @ largest --")
            for sub, sec in st["subcost_ranking_at_largest"]:
                print(f"  {sub:<32} {sec:9.3f}s  per-1k:{st['per_1k_class'][sub]}")
            au = report["ledgers"]["3_audit_runtime_confirmation"]
            print(f"-- audit runtime: static={au['static_refs_in_runtime_path'] or 'none'} "
                  f"sentinel={au['runtime_sentinel_counts']} -> {au['audit_light_trigger']}")
            sig = report["ledgers"]["6_online_m6b_signal"]["cluster_signal_at_largest"]
            print(f"-- M6b signal: cluster_count mean={sig['cluster_count_mean']} "
                  f"max={sig['cluster_count_max']} p95={sig['cluster_count_p95']} "
                  f"new/absorb={sig['new_over_absorb_ratio']}")
            print(f"-- routing -> {report['routing']}")
            print(f"wrote {OUTPUT_PATH}")
    except Exception as exc:  # noqa: BLE001
        failures.append(str(exc))
        print(f"[check] post_wall1c_geography: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - geography re-ranked after WALL-1c; store split; next cut routed (no cut opened)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
