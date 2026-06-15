"""WALL-1b-2d verifier: recurrence_refs externalization on SQLite.

This check proves only recurrence_refs no longer need to live fully in RAM.
It does not claim recall exact index or type_store changes.

Run:
    python -m weilan.lab.wall1b2d_recurrence_externalization_check
"""

import shutil
import sqlite3
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Callable, List, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.wall1b2c_active_window_check import (
    ACTIVE_WINDOW_FRAMES,
    texts,
)
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.deposition import DepositionRecord, LineageEntry
from weilan.memory.store import save_store, save_stream_state
from weilan.runtime.scheduler import (
    PERSIST_INTERVAL,
    SEMANTIC_STORE_NAME,
    STREAM_STATE_NAME,
    FrameStreamScheduler,
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


class EmptyRecurrenceQueryBackend(sb.SqliteBackend):
    def recurrence_count(self, path, content_key) -> int:
        return 0

    def load_recurrence_refs(self, path, content_key):
        return set()


class DroppingRecurrenceBackend(sb.SqliteBackend):
    def save_stream_state(self, cursor, texts, token_layers, recurrence_refs, path, dirty=None):
        if isinstance(dirty, dict):
            dirty = dict(dirty)
            dirty["recurrence_refs"] = set()
        return super().save_stream_state(
            cursor, texts, token_layers, recurrence_refs, path, dirty=dirty
        )


class BadLineageCountBackend(sb.SqliteBackend):
    def lineage_source_count(self, path, content_key) -> int:
        return 2


def fresh_dir(root: Path, name: str) -> Path:
    path = root / name
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)
    return path


def pending_size(scheduler) -> int:
    return sum(len(refs) for refs in scheduler.recurrence_refs.values())


def assert_pending_delta(scheduler) -> None:
    if pending_size(scheduler) > len(scheduler._dirty_recurrence_refs):
        raise CheckFailure("recurrence_refs holds more than pending dirty refs")
    if scheduler.cursor % PERSIST_INTERVAL == 0 and pending_size(scheduler) != 0:
        raise CheckFailure("recurrence pending delta survived checkpoint flush")


def run_full(directory: Path, backend, provider, stream_texts) -> None:
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(directory, provider=provider)
        for text in stream_texts:
            scheduler.step(text)
        scheduler.finalize()
    finally:
        sb.set_backend("json")


def run_externalized(directory: Path, backend, provider, stream_texts) -> None:
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(
            directory,
            provider=provider,
            active_window_frames=ACTIVE_WINDOW_FRAMES,
            recurrence_externalized=True,
        )
        for text in stream_texts:
            scheduler.step(text)
            assert_pending_delta(scheduler)
        scheduler.finalize()
        if pending_size(scheduler) != 0:
            raise CheckFailure("recurrence pending delta not cleared at finalize")
    finally:
        sb.set_backend("json")


def run_externalized_resumed(directory: Path, backend, provider, stream_texts) -> None:
    sb.set_backend(backend)
    try:
        half = len(stream_texts) // 2
        partial = FrameStreamScheduler(
            directory,
            provider=provider,
            active_window_frames=ACTIVE_WINDOW_FRAMES,
            recurrence_externalized=True,
        )
        for text in stream_texts[:half]:
            partial.step(text)
            assert_pending_delta(partial)
        cold = FrameStreamScheduler(
            directory,
            provider=provider,
            active_window_frames=ACTIVE_WINDOW_FRAMES,
            recurrence_externalized=True,
        )
        if pending_size(cold) != 0:
            raise CheckFailure("cold resume loaded full recurrence refs into RAM")
        for text in stream_texts[cold.cursor:]:
            cold.step(text)
            assert_pending_delta(cold)
        cold.finalize()
        if pending_size(cold) != 0:
            raise CheckFailure("resumed recurrence pending delta not cleared")
    finally:
        sb.set_backend("json")


def check_externalized_equivalence(root: Path, provider, stream_texts) -> None:
    full_dir = fresh_dir(root, "sqlite_full")
    ext_dir = fresh_dir(root, "sqlite_externalized")
    resumed_dir = fresh_dir(root, "sqlite_externalized_resumed")
    full_backend = sb.SqliteBackend(delta_enabled=True)
    ext_backend = sb.SqliteBackend(delta_enabled=True)
    resumed_backend = sb.SqliteBackend(delta_enabled=True)

    run_full(full_dir, full_backend, provider, stream_texts)
    run_externalized(ext_dir, ext_backend, provider, stream_texts)
    run_externalized_resumed(resumed_dir, resumed_backend, provider, stream_texts)

    full_loads = backend_loads(full_backend, full_dir)
    compare_loads(full_loads, backend_loads(ext_backend, ext_dir))
    compare_loads(full_loads, backend_loads(resumed_backend, resumed_dir))


def check_externalized_requires_sqlite(root: Path, provider) -> None:
    sb.set_backend("json")
    try:
        try:
            FrameStreamScheduler(
                fresh_dir(root, "json_externalized_rejected"),
                provider=provider,
                recurrence_externalized=True,
            )
        except ValueError:
            return
        raise CheckFailure("json backend accepted recurrence_externalized")
    finally:
        sb.set_backend("json")


def recurrence_candidate():
    return SimpleNamespace(
        candidate_id="mut:same_source",
        role_type="agent_of",
        source_term="小猫",
        target_term="追",
        negated=False,
    )


def seed_recurrence_store(directory: Path, backend) -> Tuple:
    key = ("agent_of", "小猫", "追", False)
    sb.set_backend(backend)
    try:
        save_stream_state(
            1,
            ["小猫 追 小球"],
            [("小猫", "追", "小球")],
            {key: {"sentence:s00:小猫 追 小球"}},
            directory / STREAM_STATE_NAME,
        )
    finally:
        sb.set_backend("json")
    return key


def selftest_query_by_key_has_teeth(root: Path, provider) -> None:
    good_dir = fresh_dir(root, "query_good")
    bad_dir = fresh_dir(root, "query_bad")
    good_backend = sb.SqliteBackend(delta_enabled=True)
    bad_backend = EmptyRecurrenceQueryBackend(delta_enabled=True)
    key = seed_recurrence_store(good_dir, good_backend)
    seed_recurrence_store(bad_dir, bad_backend)

    sb.set_backend(good_backend)
    try:
        good = FrameStreamScheduler(
            good_dir,
            provider=provider,
            recurrence_externalized=True,
        )._recurrence_table((recurrence_candidate(),))
    finally:
        sb.set_backend("json")
    sb.set_backend(bad_backend)
    try:
        bad = FrameStreamScheduler(
            bad_dir,
            provider=provider,
            recurrence_externalized=True,
        )._recurrence_table((recurrence_candidate(),))
    finally:
        sb.set_backend("json")
    if good.get(key) != 2:
        raise CheckFailure(f"good recurrence query returned {good.get(key)!r}")
    if bad.get(key, 0) == good.get(key):
        raise CheckFailure("empty query backend did not change recurrence table")


def selftest_same_source_does_not_self_prove(provider) -> None:
    key = ("agent_of", "小猫", "追", False)
    record = DepositionRecord(
        record_id="rec:test",
        content_key=key,
        strength=2.0,
        win_count=2,
        lineage=(
            LineageEntry("sentence:s00:a", "agent", 1.0),
            LineageEntry("sentence:s00:a", "agent", 1.0),
        ),
    )
    scheduler = object.__new__(FrameStreamScheduler)
    scheduler.recall_supports_enabled = True
    scheduler.records = {key: record}
    scheduler.recurrence_externalized = False
    supports = FrameStreamScheduler._recall_supports(
        scheduler,
        (recurrence_candidate(),),
    )
    if supports:
        raise CheckFailure("same-source lineage produced recall support")


def selftest_externalized_same_source_lineage_query_has_teeth(root: Path, provider) -> None:
    key = ("agent_of", "小猫", "追", False)
    record = DepositionRecord(
        record_id="rec:test",
        content_key=key,
        strength=2.0,
        win_count=2,
        lineage=(
            LineageEntry("sentence:s00:a", "agent", 1.0),
            LineageEntry("sentence:s00:a", "agent", 1.0),
        ),
    )
    directory = fresh_dir(root, "mut_bad_lineage_count")
    scheduler = object.__new__(FrameStreamScheduler)
    scheduler.store_dir = directory
    scheduler.recall_supports_enabled = True
    scheduler.records = {key: record}
    scheduler.recurrence_externalized = True

    good_backend = sb.SqliteBackend(delta_enabled=True)
    sb.set_backend(good_backend)
    try:
        good = FrameStreamScheduler._recall_supports(
            scheduler,
            (recurrence_candidate(),),
        )
    finally:
        sb.set_backend("json")
    if good:
        raise CheckFailure("correct lineage query let same-source lineage self-prove")

    bad_backend = BadLineageCountBackend(delta_enabled=True)
    sb.set_backend(bad_backend)
    try:
        bad = FrameStreamScheduler._recall_supports(
            scheduler,
            (recurrence_candidate(),),
        )
    finally:
        sb.set_backend("json")
    if not bad:
        raise CheckFailure("bad lineage_source_count did not change recall support")


def selftest_missing_dirty_recurrence_detected(root: Path, provider, stream_texts) -> None:
    full_dir = fresh_dir(root, "mut_drop_full")
    drop_dir = fresh_dir(root, "mut_drop_recurrence")
    full_backend = sb.SqliteBackend(delta_enabled=True)
    drop_backend = DroppingRecurrenceBackend(delta_enabled=True)
    run_full(full_dir, full_backend, provider, stream_texts)
    run_externalized(drop_dir, drop_backend, provider, stream_texts)
    try:
        compare_loads(
            backend_loads(full_backend, full_dir),
            backend_loads(drop_backend, drop_dir),
        )
    except Exception:
        return
    raise CheckFailure("dropping dirty recurrence refs did not change backend loads")


def selftest_recurrence_tamper_detected(root: Path) -> None:
    directory = fresh_dir(root, "mut_recurrence_tamper")
    backend = sb.SqliteBackend(delta_enabled=True)
    key = seed_recurrence_store(directory, backend)
    with sqlite3.connect(directory / "store.db") as conn:
        conn.execute(
            "UPDATE recurrence SET ref=? WHERE role=? AND src=? AND tgt=? AND neg=?",
            ("sentence:s99:tampered", key[0], key[1], key[2], 1 if key[3] else 0),
        )
        conn.commit()
    try:
        backend.load_recurrence_refs(directory / STREAM_STATE_NAME, key)
    except sb.StorageIntegrityError:
        return
    raise CheckFailure("recurrence query accepted a tampered row")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== WALL-1b-2d: recurrence externalization check ==")
    provider = default_provider()
    stream_texts = texts()
    print(f"provider={provider.provider_kind} frames={len(stream_texts)}")

    root = Path(tempfile.mkdtemp(prefix="wall1b2d_recurrence_"))
    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL - {failure}")

    run_check("externalized_equivalence", lambda: check_externalized_equivalence(root, provider, stream_texts))
    run_check("externalized_requires_sqlite", lambda: check_externalized_requires_sqlite(root, provider))

    print()
    selftests = (
        ("query_by_key_has_teeth", lambda: selftest_query_by_key_has_teeth(root, provider)),
        ("same_source_does_not_self_prove", lambda: selftest_same_source_does_not_self_prove(provider)),
        ("externalized_same_source_lineage_query_has_teeth", lambda: selftest_externalized_same_source_lineage_query_has_teeth(root, provider)),
        ("missing_dirty_recurrence_detected", lambda: selftest_missing_dirty_recurrence_detected(root, provider, stream_texts)),
        ("recurrence_tamper_detected", lambda: selftest_recurrence_tamper_detected(root)),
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
    print("RESULT: PASS - recurrence refs are query-backed and backend-equivalent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
