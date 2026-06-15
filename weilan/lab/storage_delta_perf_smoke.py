"""WALL-1b-1-PERF-SMOKE: sqlite full-save vs sqlite delta-save.

This is a diagnostic smoke, not a run_all gate. It streams a deterministic
Leipzig prefix through the real scheduler, measures checkpoint writes through
backend wrappers, and verifies that sqlite delta remains resume-equivalent to
sqlite full-save (and JSON full-save when included).

Run:
    python -m weilan.lab.storage_delta_perf_smoke
    python -m weilan.lab.storage_delta_perf_smoke --frames 5000
"""

import json
import shutil
import statistics
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.m6a_scale_probe import (
    SOURCE_PATH,
    clone_scheduler_for_floor,
    is_real_zipf,
    leipzig_stream,
    score_replay_floor,
)
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.language_ingress.embedding_provider import default_provider
from weilan.runtime.scheduler import (
    PERSIST_INTERVAL,
    SEMANTIC_STORE_NAME,
    STREAM_STATE_NAME,
    TYPE_STORE_NAME,
    FrameStreamScheduler,
)

DEFAULT_FRAMES = 2000
STORE_NAMES = {"semantic", "stream", "type"}
CHECKPOINT_STORES = {"semantic", "stream"}


class SmokeFailure(Exception):
    """Raised when the smoke's structural evidence does not hold."""


def _sum_lineage(records) -> int:
    return sum(len(record.lineage) for record in records.values())


def _sum_recurrence(recurrence_refs) -> int:
    return sum(len(refs) for refs in recurrence_refs.values())


def _flat_occurrence_count(occurrences_by_surface) -> int:
    return sum(len(members) for members in occurrences_by_surface.values())


class _MeterMixin:
    def __init__(self) -> None:
        self.write_events: List[dict] = []

    def _append_event(
        self,
        store: str,
        seconds: float,
        stats: Dict,
        cursor: Optional[int] = None,
    ) -> None:
        event = dict(stats)
        event["store"] = store
        event["seconds"] = seconds
        if cursor is not None:
            event["cursor"] = int(cursor)
        self.write_events.append(event)


class _TimedConnection:
    def __init__(self, conn, segments: Dict[str, float]) -> None:
        self._conn = conn
        self._segments = segments

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def execute(self, *args, **kwargs):
        started = time.perf_counter()
        try:
            return self._conn.execute(*args, **kwargs)
        finally:
            self._segments["upsert"] += time.perf_counter() - started

    def executescript(self, *args, **kwargs):
        started = time.perf_counter()
        try:
            return self._conn.executescript(*args, **kwargs)
        finally:
            self._segments["upsert"] += time.perf_counter() - started

    def commit(self):
        started = time.perf_counter()
        try:
            return self._conn.commit()
        finally:
            self._segments["commit"] += time.perf_counter() - started

    def close(self):
        return self._conn.close()


class MeteredSqliteBackend(_MeterMixin, sb.SqliteBackend):
    def __init__(self, *, delta_enabled: bool):
        sb.SqliteBackend.__init__(self, delta_enabled=delta_enabled)
        _MeterMixin.__init__(self)

    def _timed_save(self, action):
        original_checksum = sb._canonical_checksum
        original_semantic_rows = sb._semantic_checksum_rows
        original_stream_rows = sb._stream_checksum_rows
        original_connect = sb.sqlite3.connect
        segments = {"checksum": 0.0, "upsert": 0.0, "commit": 0.0}

        def timed_checksum(payload):
            started = time.perf_counter()
            try:
                return original_checksum(payload)
            finally:
                segments["checksum"] += time.perf_counter() - started

        def timed_semantic_rows(records):
            started = time.perf_counter()
            try:
                return original_semantic_rows(records)
            finally:
                segments["checksum"] += time.perf_counter() - started

        def timed_stream_rows(texts, token_layers, recurrence_refs):
            started = time.perf_counter()
            try:
                return original_stream_rows(texts, token_layers, recurrence_refs)
            finally:
                segments["checksum"] += time.perf_counter() - started

        def timed_connect(*args, **kwargs):
            return _TimedConnection(original_connect(*args, **kwargs), segments)

        sb._canonical_checksum = timed_checksum
        sb._semantic_checksum_rows = timed_semantic_rows
        sb._stream_checksum_rows = timed_stream_rows
        sb.sqlite3.connect = timed_connect
        started = time.perf_counter()
        try:
            result = action()
        finally:
            elapsed = time.perf_counter() - started
            sb._canonical_checksum = original_checksum
            sb._semantic_checksum_rows = original_semantic_rows
            sb._stream_checksum_rows = original_stream_rows
            sb.sqlite3.connect = original_connect

        unmetered = max(0.0, elapsed - sum(segments.values()))
        return result, elapsed, {
            "checksum_seconds": segments["checksum"],
            "upsert_seconds": segments["upsert"],
            "commit_seconds": segments["commit"],
            "unmetered_seconds": unmetered,
        }

    def save_store(self, records, path, dirty=None):
        result, elapsed, segments = self._timed_save(
            lambda: super(MeteredSqliteBackend, self).save_store(records, path, dirty=dirty)
        )
        stats = dict(self.write_history[-1])
        stats.update(segments)
        self.write_history[-1].update(segments)
        self._append_event("semantic", elapsed, stats)
        return result

    def save_stream_state(self, cursor, texts, token_layers, recurrence_refs, path, dirty=None):
        result, elapsed, segments = self._timed_save(
            lambda: super(MeteredSqliteBackend, self).save_stream_state(
                cursor, texts, token_layers, recurrence_refs, path, dirty=dirty
            )
        )
        stats = dict(self.write_history[-1])
        stats.update(segments)
        self.write_history[-1].update(segments)
        self._append_event("stream", elapsed, stats, cursor=cursor)
        return result

    def save_type_store(self, records, relations, occurrences_by_surface, path):
        started = time.perf_counter()
        result = super().save_type_store(records, relations, occurrences_by_surface, path)
        elapsed = time.perf_counter() - started
        self._append_event("type", elapsed, self.write_history[-1])
        return result


class MeteredJsonBackend(_MeterMixin, sb.JsonBackend):
    def __init__(self):
        super().__init__()
        _MeterMixin.__init__(self)
        self.write_history: List[dict] = []

    def _record(self, store: str, elapsed: float, stats: Dict, cursor: Optional[int] = None):
        stats = dict(stats)
        stats["store"] = store
        self.write_history.append(stats)
        self._append_event(store, elapsed, stats, cursor=cursor)

    def save_store(self, records, path, dirty=None):
        started = time.perf_counter()
        result = super().save_store(records, path, dirty=dirty)
        elapsed = time.perf_counter() - started
        lineage = _sum_lineage(records)
        self._record(
            "semantic",
            elapsed,
            {
                "mode": "json_full",
                "record_upserts": len(records),
                "lineage_inserts": lineage,
                "meta_upserts": 1,
                "row_writes": len(records) + lineage + 1,
                "historical_records": len(records),
                "row_count_note": "json structural estimate",
            },
        )
        return result

    def save_stream_state(self, cursor, texts, token_layers, recurrence_refs, path, dirty=None):
        started = time.perf_counter()
        result = super().save_stream_state(
            cursor, texts, token_layers, recurrence_refs, path, dirty=dirty
        )
        elapsed = time.perf_counter() - started
        recurrence = _sum_recurrence(recurrence_refs)
        self._record(
            "stream",
            elapsed,
            {
                "mode": "json_full",
                "frame_upserts": len(texts),
                "recurrence_upserts": recurrence,
                "meta_upserts": 2,
                "row_writes": len(texts) + recurrence + 2,
                "historical_frames": len(texts),
                "row_count_note": "json structural estimate",
            },
            cursor=cursor,
        )
        return result

    def save_type_store(self, records, relations, occurrences_by_surface, path):
        started = time.perf_counter()
        result = super().save_type_store(records, relations, occurrences_by_surface, path)
        elapsed = time.perf_counter() - started
        occurrences = _flat_occurrence_count(occurrences_by_surface)
        self._record(
            "type",
            elapsed,
            {
                "mode": "json_full",
                "type_upserts": len(records),
                "relation_upserts": len(relations),
                "occurrence_upserts": occurrences,
                "meta_upserts": 1,
                "row_writes": len(records) + len(relations) + occurrences + 1,
                "row_count_note": "json structural estimate",
            },
        )
        return result


def percentile95(values: Sequence[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = max(0, int(0.95 * (len(ordered) - 1)))
    return ordered[index]


def mean(values: Sequence[float]) -> float:
    return statistics.fmean(values) if values else 0.0


def round_float(value: float, digits: int = 6) -> float:
    return round(float(value), digits)


def db_size_bytes(directory: Path, kind: str) -> int:
    if kind == "sqlite":
        return sum(path.stat().st_size for path in directory.glob("store.db*") if path.exists())
    names = (SEMANTIC_STORE_NAME, STREAM_STATE_NAME, TYPE_STORE_NAME)
    return sum((directory / name).stat().st_size for name in names if (directory / name).exists())


def aggregate_checkpoints(events: Sequence[dict]) -> List[dict]:
    checkpoints: List[dict] = []
    pending_semantic: Optional[dict] = None
    for event in events:
        if event.get("store") == "semantic":
            pending_semantic = event
            continue
        if event.get("store") != "stream":
            continue
        if pending_semantic is None:
            continue
        rows = int(pending_semantic.get("row_writes", 0)) + int(event.get("row_writes", 0))
        seconds = float(pending_semantic.get("seconds", 0.0)) + float(event.get("seconds", 0.0))
        checksum_seconds = (
            float(pending_semantic.get("checksum_seconds", 0.0))
            + float(event.get("checksum_seconds", 0.0))
        )
        upsert_seconds = (
            float(pending_semantic.get("upsert_seconds", 0.0))
            + float(event.get("upsert_seconds", 0.0))
        )
        commit_seconds = (
            float(pending_semantic.get("commit_seconds", 0.0))
            + float(event.get("commit_seconds", 0.0))
        )
        unmetered_seconds = (
            float(pending_semantic.get("unmetered_seconds", 0.0))
            + float(event.get("unmetered_seconds", 0.0))
        )
        checkpoints.append(
            {
                "cursor": int(event.get("cursor", event.get("historical_frames", 0))),
                "seconds": seconds,
                "checksum_seconds": checksum_seconds,
                "upsert_seconds": upsert_seconds,
                "commit_seconds": commit_seconds,
                "unmetered_seconds": unmetered_seconds,
                "checksum_ratio": checksum_seconds / max(1e-12, seconds),
                "row_writes": rows,
                "semantic_mode": pending_semantic.get("mode"),
                "stream_mode": event.get("mode"),
                "semantic_rows": int(pending_semantic.get("row_writes", 0)),
                "stream_rows": int(event.get("row_writes", 0)),
            }
        )
        pending_semantic = None
    return checkpoints


def summarize_bins(checkpoints: Sequence[dict], frames: int) -> Dict[str, dict]:
    bins = {
        "early": [],
        "mid": [],
        "late": [],
    }
    first = frames / 3.0
    second = 2.0 * frames / 3.0
    for checkpoint in checkpoints:
        cursor = checkpoint["cursor"]
        if cursor <= first:
            bins["early"].append(checkpoint)
        elif cursor <= second:
            bins["mid"].append(checkpoint)
        else:
            bins["late"].append(checkpoint)
    out = {}
    for name, rows in bins.items():
        row_values = [float(row["row_writes"]) for row in rows]
        seconds = [float(row["seconds"]) for row in rows]
        checksum = [float(row.get("checksum_seconds", 0.0)) for row in rows]
        upsert = [float(row.get("upsert_seconds", 0.0)) for row in rows]
        commit = [float(row.get("commit_seconds", 0.0)) for row in rows]
        unmetered = [float(row.get("unmetered_seconds", 0.0)) for row in rows]
        checksum_ratio = [float(row.get("checksum_ratio", 0.0)) for row in rows]
        out[name] = {
            "checkpoint_count": len(rows),
            "rows_written_mean": round_float(mean(row_values), 3),
            "rows_written_p95": round_float(percentile95(row_values), 3),
            "seconds_mean": round_float(mean(seconds), 6),
            "seconds_p95": round_float(percentile95(seconds), 6),
            "checksum_seconds_mean": round_float(mean(checksum), 6),
            "upsert_seconds_mean": round_float(mean(upsert), 6),
            "commit_seconds_mean": round_float(mean(commit), 6),
            "unmetered_seconds_mean": round_float(mean(unmetered), 6),
            "checksum_ratio_mean": round_float(mean(checksum_ratio), 6),
        }
    return out


def summarize_mode(name: str, backend, directory: Path, frames: int, quality_floor: Tuple[int, int]) -> dict:
    events = backend.write_events
    checkpoints = aggregate_checkpoints(events)
    checkpoint_seconds = [float(row["seconds"]) for row in checkpoints]
    checkpoint_rows = [float(row["row_writes"]) for row in checkpoints]
    checkpoint_checksum = [float(row.get("checksum_seconds", 0.0)) for row in checkpoints]
    checkpoint_upsert = [float(row.get("upsert_seconds", 0.0)) for row in checkpoints]
    checkpoint_commit = [float(row.get("commit_seconds", 0.0)) for row in checkpoints]
    total_store_seconds = sum(float(event.get("seconds", 0.0)) for event in events)
    store_rows_total = sum(
        int(event.get("row_writes", 0))
        for event in events
        if event.get("store") in STORE_NAMES
    )
    checkpoint_rows_total = sum(int(row["row_writes"]) for row in checkpoints)
    return {
        "mode": name,
        "total_frames": frames,
        "checkpoint_interval": PERSIST_INTERVAL,
        "checkpoint_count": len(checkpoints),
        "total_store_seconds": round_float(total_store_seconds, 6),
        "checkpoint_store_seconds": round_float(sum(checkpoint_seconds), 6),
        "checkpoint_checksum_seconds": round_float(sum(checkpoint_checksum), 6),
        "checkpoint_upsert_seconds": round_float(sum(checkpoint_upsert), 6),
        "checkpoint_commit_seconds": round_float(sum(checkpoint_commit), 6),
        "checkpoint_checksum_ratio": round_float(
            sum(checkpoint_checksum) / max(1e-12, sum(checkpoint_seconds)),
            6,
        ),
        "type_store_seconds": round_float(
            sum(float(event.get("seconds", 0.0)) for event in events if event.get("store") == "type"),
            6,
        ),
        "mean_checkpoint_seconds": round_float(mean(checkpoint_seconds), 6),
        "p95_checkpoint_seconds": round_float(percentile95(checkpoint_seconds), 6),
        "rows_written_total": store_rows_total,
        "checkpoint_rows_written_total": checkpoint_rows_total,
        "rows_written_per_checkpoint_mean": round_float(mean(checkpoint_rows), 3),
        "rows_written_per_checkpoint_p95": round_float(percentile95(checkpoint_rows), 3),
        "db_size_bytes": db_size_bytes(directory, backend.kind),
        "quality_floor": f"{quality_floor[0]}/{quality_floor[1]}",
        "early_mid_late": summarize_bins(checkpoints, frames),
        "write_modes": sorted(
            {
                str(event.get("mode"))
                for event in events
                if event.get("store") in CHECKPOINT_STORES
            }
        ),
    }


def cold_scheduler_snapshot(directory: Path, backend, provider) -> dict:
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(directory, provider=provider)
        return {
            "cursor": scheduler.cursor,
            "texts": tuple(scheduler.texts),
            "token_layers": tuple(scheduler.token_layers),
            "recurrence_refs": {
                key: frozenset(refs) for key, refs in scheduler.recurrence_refs.items()
            },
            "records": scheduler.records,
            "type_records": tuple(scheduler.type_records),
            "member_occurrences": dict(scheduler.member_occurrences),
        }
    finally:
        sb.set_backend("json")


def score_quality_floor(scheduler) -> Tuple[int, int]:
    clone = clone_scheduler_for_floor(scheduler)
    clone._dirty_semantic_keys = set()
    clone._dirty_frame_indices = set()
    clone._dirty_recurrence_refs = set()
    return score_replay_floor(clone)


def run_mode(name: str, backend, directory: Path, provider, texts: Sequence[str]) -> Tuple[object, object, Tuple[int, int]]:
    shutil.rmtree(directory, ignore_errors=True)
    directory.mkdir(parents=True, exist_ok=True)
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(directory, provider=provider)
        for text in texts:
            scheduler.step(text)
        scheduler.finalize()
        quality = score_quality_floor(scheduler)
        return backend, scheduler, quality
    finally:
        sb.set_backend("json")


def make_modes(include_json: bool) -> List[Tuple[str, object]]:
    modes: List[Tuple[str, object]] = []
    if include_json:
        modes.append(("json_full", MeteredJsonBackend()))
    modes.append(("sqlite_full", MeteredSqliteBackend(delta_enabled=False)))
    modes.append(("sqlite_delta", MeteredSqliteBackend(delta_enabled=True)))
    return modes


def verify_equivalence(results: Dict[str, dict], provider) -> bool:
    baseline_name = "json_full" if "json_full" in results else "sqlite_full"
    baseline = results[baseline_name]
    baseline_loads = backend_loads(baseline["backend"], baseline["directory"])
    baseline_snapshot = cold_scheduler_snapshot(
        baseline["directory"], baseline["backend"], provider
    )
    for name, result in results.items():
        loads = backend_loads(result["backend"], result["directory"])
        compare_loads(baseline_loads, loads)
        snapshot = cold_scheduler_snapshot(result["directory"], result["backend"], provider)
        if snapshot != baseline_snapshot:
            raise SmokeFailure(f"cold scheduler snapshot differs for {name}")
    return True


def verify_quality(results: Dict[str, dict]) -> bool:
    floors = {name: result["quality"] for name, result in results.items()}
    if any(scoreable <= 0 for _correct, scoreable in floors.values()):
        raise SmokeFailure(f"quality floor is vacuous: {floors}")
    if len(set(floors.values())) != 1:
        raise SmokeFailure(f"quality floor regressed or diverged across modes: {floors}")
    return True


def verify_delta_structural(summaries: Dict[str, dict]) -> Dict[str, object]:
    full = summaries["sqlite_full"]
    delta = summaries["sqlite_delta"]
    if not delta["checkpoint_rows_written_total"] < full["checkpoint_rows_written_total"]:
        raise SmokeFailure(
            "sqlite delta checkpoint rows are not lower than sqlite full rows: "
            f"delta={delta['checkpoint_rows_written_total']} "
            f"full={full['checkpoint_rows_written_total']}"
        )

    full_early = full["early_mid_late"]["early"]["rows_written_mean"]
    full_late = full["early_mid_late"]["late"]["rows_written_mean"]
    delta_early = delta["early_mid_late"]["early"]["rows_written_mean"]
    delta_late = delta["early_mid_late"]["late"]["rows_written_mean"]
    full_growth = full_late / max(1.0, full_early)
    delta_growth = delta_late / max(1.0, delta_early)
    if not delta_late < full_late:
        raise SmokeFailure(
            f"late delta checkpoint rows are not lower than late full rows: "
            f"delta={delta_late} full={full_late}"
        )
    if not delta_growth < full_growth:
        raise SmokeFailure(
            "delta checkpoint row trend is not flatter than full-save trend: "
            f"delta_growth={delta_growth:.3f} full_growth={full_growth:.3f}"
        )
    return {
        "checkpoint_rows_delta_vs_full_ratio": round_float(
            delta["checkpoint_rows_written_total"]
            / max(1.0, full["checkpoint_rows_written_total"]),
            6,
        ),
        "checkpoint_seconds_delta_vs_full_ratio": round_float(
            delta["checkpoint_store_seconds"] / max(1e-9, full["checkpoint_store_seconds"]),
            6,
        ),
        "full_rows_late_over_early": round_float(full_growth, 6),
        "delta_rows_late_over_early": round_float(delta_growth, 6),
    }


def verify_delta_timing(summaries: Dict[str, dict]) -> Dict[str, object]:
    full = summaries["sqlite_full"]
    delta = summaries["sqlite_delta"]
    if not delta["checkpoint_checksum_seconds"] < full["checkpoint_checksum_seconds"]:
        raise SmokeFailure(
            "delta checkpoint checksum seconds did not fall below full-save checksum seconds: "
            f"delta={delta['checkpoint_checksum_seconds']} "
            f"full={full['checkpoint_checksum_seconds']}"
        )
    if not delta["checkpoint_checksum_ratio"] < full["checkpoint_checksum_ratio"]:
        raise SmokeFailure(
            "delta checkpoint checksum share did not fall below full-save checksum share: "
            f"delta={delta['checkpoint_checksum_ratio']} "
            f"full={full['checkpoint_checksum_ratio']}"
        )

    bins = delta["early_mid_late"]
    seconds = [
        bins["early"]["seconds_mean"],
        bins["mid"]["seconds_mean"],
        bins["late"]["seconds_mean"],
    ]
    checksum = [
        bins["early"]["checksum_seconds_mean"],
        bins["mid"]["checksum_seconds_mean"],
        bins["late"]["checksum_seconds_mean"],
    ]
    full_bins = full["early_mid_late"]
    full_seconds = [
        full_bins["early"]["seconds_mean"],
        full_bins["mid"]["seconds_mean"],
        full_bins["late"]["seconds_mean"],
    ]
    full_growth = full_seconds[2] / max(1e-12, full_seconds[0])
    delta_growth = seconds[2] / max(1e-12, seconds[0])
    if not delta_growth < full_growth:
        raise SmokeFailure(
            "delta checkpoint core trend is not flatter than full-save trend: "
            f"delta_late_over_early={delta_growth:.6f} "
            f"full_late_over_early={full_growth:.6f}"
        )
    if checksum[0] < checksum[1] < checksum[2]:
        raise SmokeFailure(
            f"delta checkpoint checksum seconds still rise monotonically: {checksum}"
        )
    return {
        "checkpoint_checksum_delta_vs_full_ratio": round_float(
            delta["checkpoint_checksum_seconds"]
            / max(1e-12, full["checkpoint_checksum_seconds"]),
            6,
        ),
        "checkpoint_checksum_share_delta_vs_full_ratio": round_float(
            delta["checkpoint_checksum_ratio"]
            / max(1e-12, full["checkpoint_checksum_ratio"]),
            6,
        ),
        "delta_checkpoint_seconds_early_mid_late": seconds,
        "delta_checksum_seconds_early_mid_late": checksum,
        "full_checkpoint_seconds_early_mid_late": full_seconds,
        "delta_checkpoint_seconds_late_over_early": round_float(delta_growth, 6),
        "full_checkpoint_seconds_late_over_early": round_float(full_growth, 6),
    }


def parse_args(argv: Sequence[str]) -> Tuple[int, bool, bool]:
    frames = DEFAULT_FRAMES
    include_json = True
    keep_work = False
    args = list(argv)
    if "--frames" in args:
        frames = int(args[args.index("--frames") + 1])
    if "--skip-json" in args:
        include_json = False
    if "--keep-work" in args:
        keep_work = True
    return frames, include_json, keep_work


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    frames, include_json, keep_work = parse_args(sys.argv[1:] if argv is None else argv)

    print("== WALL-1b-1-PERF-SMOKE: sqlite delta checkpoint ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    if frames <= 0:
        print("RESULT: FAIL (--frames must be positive)")
        return 1

    provider = default_provider()
    texts = tuple(leipzig_stream(frames))
    if len(texts) != frames:
        print(f"RESULT: FAIL (only loaded {len(texts)} Leipzig frames, wanted {frames})")
        return 1
    real_zipf, slope, top_over_median = is_real_zipf(texts)
    if not real_zipf:
        print(
            "RESULT: FAIL (Leipzig slice did not pass Zipf check: "
            f"slope={slope:.4f}, top_over_median={top_over_median:.2f})"
        )
        return 1

    root = Path(tempfile.mkdtemp(prefix="wall1b_delta_perf_"))
    print(
        f"provider={provider.provider_kind} frames={frames} "
        f"checkpoint_interval={PERSIST_INTERVAL} work={root}"
    )
    print(
        f"zipf=real slope={slope:.4f} top_over_median={top_over_median:.2f}"
    )

    failures: List[str] = []
    results: Dict[str, dict] = {}
    summaries: Dict[str, dict] = {}

    try:
        for mode_name, backend in make_modes(include_json):
            directory = root / mode_name
            started = time.perf_counter()
            print(f"[run] {mode_name}: start")
            backend, _scheduler, floor = run_mode(mode_name, backend, directory, provider, texts)
            elapsed = time.perf_counter() - started
            results[mode_name] = {
                "backend": backend,
                "directory": directory,
                "quality": floor,
                "wall_seconds": elapsed,
            }
            summaries[mode_name] = summarize_mode(mode_name, backend, directory, frames, floor)
            summaries[mode_name]["wall_seconds"] = round_float(elapsed, 3)
            print(
                f"[run] {mode_name}: done wall={elapsed:.2f}s "
                f"quality={floor[0]}/{floor[1]} "
                f"checkpoint_rows={summaries[mode_name]['checkpoint_rows_written_total']}"
            )
    except Exception as exc:
        failures.append(f"stream run: {exc}")

    evidence: Dict[str, object] = {}
    if not failures:
        for check_name, check in (
            ("resume_equivalent", lambda: verify_equivalence(results, provider)),
            ("quality_not_regressed", lambda: verify_quality(results)),
            ("delta_structural", lambda: verify_delta_structural(summaries)),
            ("delta_timing", lambda: verify_delta_timing(summaries)),
        ):
            try:
                value = check()
                evidence[check_name] = value
                print(f"[check] {check_name}: PASS")
            except Exception as exc:
                failures.append(f"{check_name}: {exc}")
                print(f"[check] {check_name}: FAIL - {exc}")

    report = {
        "frames": frames,
        "checkpoint_interval": PERSIST_INTERVAL,
        "include_json": include_json,
        "resume_equivalent": not any(f.startswith("resume_equivalent") for f in failures),
        "quality_not_regressed": not any(f.startswith("quality_not_regressed") for f in failures),
        "sqlite_delta_started_store_wall_break": not any(
            f.startswith("delta_structural") for f in failures
        ),
        "sqlite_delta_checkpoint_timing_flattened": not any(
            f.startswith("delta_timing") for f in failures
        ),
        "evidence": evidence,
        "modes": summaries,
    }
    print()
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    print()

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        if not keep_work:
            shutil.rmtree(root, ignore_errors=True)
        return 1
    if not keep_work:
        shutil.rmtree(root, ignore_errors=True)
    print("RESULT: PASS - sqlite delta checkpoint shows structural and timing relief")
    return 0


if __name__ == "__main__":
    sys.exit(main())
