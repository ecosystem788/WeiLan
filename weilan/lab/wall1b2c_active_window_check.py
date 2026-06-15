"""WALL-1b-2c verifier: texts/token_layers active window on SQLite.

This check proves only the texts/token_layers slice of WALL-1b-2. It does
not claim recurrence_refs externalization or sqlite main-chain switch.

Run:
    python -m weilan.lab.wall1b2c_active_window_check
"""

import json
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Callable, List, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.eval_20_8d import load_items
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.store import save_stream_state
from weilan.runtime.scheduler import (
    ACTIVE_WINDOW_FRAMES,
    PERSIST_INTERVAL,
    RECLUSTER_INTERVAL,
    SEMANTIC_STORE_NAME,
    STREAM_STATE_NAME,
    TYPE_STORE_NAME,
    FrameStreamScheduler,
)

LEARNING_CORPUS = Path("corpus") / "learning_276_m3f" / "corpus.json"
TOTAL_FRAMES = RECLUSTER_INTERVAL + ACTIVE_WINDOW_FRAMES + 5
MATURE_FRAME = ACTIVE_WINDOW_FRAMES + PERSIST_INTERVAL + 1


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


class BrokenFrameQueryBackend(sb.SqliteBackend):
    """Mutation backend: active-window recluster must fail when old-frame query is gone."""

    def load_stream_frame(self, path, idx: int):
        raise sb.StorageIntegrityError(f"frame query disabled for idx={idx}")


def texts() -> Tuple[str, ...]:
    exam = tuple(item.text for item in load_items())
    payload = json.loads(LEARNING_CORPUS.read_text(encoding="utf-8"))
    learning = tuple(row["text"] for row in payload["items"])
    return (exam + learning)[:TOTAL_FRAMES]


def fresh_dir(root: Path, name: str) -> Path:
    path = root / name
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)
    return path


def assert_window_bound(scheduler, mature: bool = False) -> None:
    if len(scheduler.texts) > ACTIVE_WINDOW_FRAMES:
        raise CheckFailure(
            f"texts window too deep: {len(scheduler.texts)} > {ACTIVE_WINDOW_FRAMES}"
        )
    if len(scheduler.token_layers) > ACTIVE_WINDOW_FRAMES:
        raise CheckFailure(
            "token_layers window too deep:"
            f" {len(scheduler.token_layers)} > {ACTIVE_WINDOW_FRAMES}"
        )
    if mature:
        if scheduler.cursor <= ACTIVE_WINDOW_FRAMES:
            raise CheckFailure("mature window check did not reach beyond W")
        if len(scheduler.texts) != ACTIVE_WINDOW_FRAMES:
            raise CheckFailure(
                f"mature texts window not clipped to W: {len(scheduler.texts)}"
            )
        if len(scheduler.token_layers) != ACTIVE_WINDOW_FRAMES:
            raise CheckFailure(
                "mature token_layers window not clipped to W:"
                f" {len(scheduler.token_layers)}"
            )


def run_full(directory: Path, backend, provider, stream_texts) -> None:
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(directory, provider=provider)
        for text in stream_texts:
            scheduler.step(text)
        scheduler.finalize()
    finally:
        sb.set_backend("json")


def run_active(directory: Path, backend, provider, stream_texts) -> None:
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(
            directory,
            provider=provider,
            active_window_frames=ACTIVE_WINDOW_FRAMES,
        )
        saw_mature = False
        for text in stream_texts:
            scheduler.step(text)
            if scheduler.cursor >= MATURE_FRAME:
                assert_window_bound(scheduler, mature=True)
                saw_mature = True
        if not saw_mature:
            raise CheckFailure("stream too short to prove mature active window")
        scheduler.finalize()
        assert_window_bound(scheduler, mature=True)
    finally:
        sb.set_backend("json")


def run_active_resumed(directory: Path, backend, provider, stream_texts) -> None:
    sb.set_backend(backend)
    try:
        half = len(stream_texts) // 2
        partial = FrameStreamScheduler(
            directory,
            provider=provider,
            active_window_frames=ACTIVE_WINDOW_FRAMES,
        )
        for text in stream_texts[:half]:
            partial.step(text)
        cold = FrameStreamScheduler(
            directory,
            provider=provider,
            active_window_frames=ACTIVE_WINDOW_FRAMES,
        )
        assert_window_bound(cold, mature=cold.cursor > ACTIVE_WINDOW_FRAMES)
        for text in stream_texts[cold.cursor:]:
            cold.step(text)
        cold.finalize()
        assert_window_bound(cold, mature=True)
    finally:
        sb.set_backend("json")


def check_active_equivalence(root: Path, provider, stream_texts) -> None:
    full_dir = fresh_dir(root, "sqlite_full")
    active_dir = fresh_dir(root, "sqlite_active")
    resumed_dir = fresh_dir(root, "sqlite_active_resumed")
    full_backend = sb.SqliteBackend(delta_enabled=True)
    active_backend = sb.SqliteBackend(delta_enabled=True)
    resumed_backend = sb.SqliteBackend(delta_enabled=True)

    run_full(full_dir, full_backend, provider, stream_texts)
    run_active(active_dir, active_backend, provider, stream_texts)
    run_active_resumed(resumed_dir, resumed_backend, provider, stream_texts)

    full_loads = backend_loads(full_backend, full_dir)
    compare_loads(full_loads, backend_loads(active_backend, active_dir))
    compare_loads(full_loads, backend_loads(resumed_backend, resumed_dir))


def check_active_requires_sqlite(root: Path, provider, stream_texts) -> None:
    sb.set_backend("json")
    try:
        try:
            FrameStreamScheduler(
                fresh_dir(root, "json_active_rejected"),
                provider=provider,
                active_window_frames=ACTIVE_WINDOW_FRAMES,
            )
        except ValueError:
            return
        raise CheckFailure("json backend accepted active_window_frames")
    finally:
        sb.set_backend("json")


def selftest_old_frame_query_has_teeth(root: Path, provider, stream_texts) -> None:
    backend = BrokenFrameQueryBackend(delta_enabled=True)
    try:
        run_active(fresh_dir(root, "mut_broken_query"), backend, provider, stream_texts)
    except sb.StorageIntegrityError:
        return
    raise CheckFailure("active recluster did not require old-frame backend query")


def selftest_window_bound_has_teeth() -> None:
    class FakeScheduler:
        cursor = MATURE_FRAME
        texts = [None] * MATURE_FRAME
        token_layers = [None] * MATURE_FRAME

    try:
        assert_window_bound(FakeScheduler(), mature=True)
    except CheckFailure:
        return
    raise CheckFailure("window bound accepted full-history resident lists")


def selftest_missing_frame_row_detected(root: Path) -> None:
    directory = fresh_dir(root, "mut_missing_frame_row")
    backend = sb.SqliteBackend(delta_enabled=True)
    sb.set_backend(backend)
    try:
        stream_path = directory / STREAM_STATE_NAME
        save_stream_state(
            1,
            ["seed"],
            [("seed",)],
            {},
            stream_path,
            dirty={
                "active_window": True,
                "frame_indices": {0},
                "frame_rows": {0: ("seed", ("seed",))},
            },
        )
        try:
            save_stream_state(
                2,
                ["second"],
                [("second",)],
                {},
                stream_path,
                dirty={
                    "active_window": True,
                    "frame_indices": {1},
                    "frame_rows": {},
                },
            )
        except sb.StorageIntegrityError:
            return
        raise CheckFailure("active delta accepted dirty frame without frame_rows")
    finally:
        sb.set_backend("json")


def selftest_iter_manifest_delete_detected(root: Path, provider, stream_texts) -> None:
    directory = fresh_dir(root, "mut_iter_manifest_delete")
    backend = sb.SqliteBackend(delta_enabled=True)
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(
            directory,
            provider=provider,
            active_window_frames=ACTIVE_WINDOW_FRAMES,
        )
        for text in stream_texts[:MATURE_FRAME]:
            scheduler.step(text)
        scheduler.flush()
        with sqlite3.connect(directory / "store.db") as conn:
            conn.execute("DELETE FROM frames WHERE idx=?", (0,))
            conn.commit()
        try:
            FrameStreamScheduler(
                directory,
                provider=provider,
                active_window_frames=ACTIVE_WINDOW_FRAMES,
            )
        except sb.StorageIntegrityError:
            return
        raise CheckFailure("active cold resume accepted a deleted frame row")
    finally:
        sb.set_backend("json")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== WALL-1b-2c: active window check ==")
    provider = default_provider()
    stream_texts = texts()
    print(
        f"provider={provider.provider_kind} frames={len(stream_texts)} "
        f"W={ACTIVE_WINDOW_FRAMES} persist={PERSIST_INTERVAL}"
    )
    if len(stream_texts) < TOTAL_FRAMES:
        print(f"RESULT: FAIL (loaded {len(stream_texts)} frames, need {TOTAL_FRAMES})")
        return 1

    root = Path(tempfile.mkdtemp(prefix="wall1b2c_active_"))
    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL - {failure}")

    run_check("active_equivalence", lambda: check_active_equivalence(root, provider, stream_texts))
    run_check("active_requires_sqlite", lambda: check_active_requires_sqlite(root, provider, stream_texts))

    print()
    selftests = (
        ("old_frame_query_has_teeth", lambda: selftest_old_frame_query_has_teeth(root, provider, stream_texts)),
        ("window_bound_has_teeth", selftest_window_bound_has_teeth),
        ("missing_frame_row_detected", lambda: selftest_missing_frame_row_detected(root)),
        ("iter_manifest_delete_detected", lambda: selftest_iter_manifest_delete_detected(root, provider, stream_texts)),
    )
    for name, selftest in selftests:
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL - {failure}")

    shutil.rmtree(root, ignore_errors=True)
    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS - sqlite active window is bounded and backend-equivalent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
