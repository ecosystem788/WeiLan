"""WALL-1b-1 verifier: SQLite delta checkpoint.

This check proves only the first slice of WALL-1b: delta checkpointing.
It does not claim active window or stream history externalization.

Verified properties:

1. json_full / sqlite_full / sqlite_delta cold reads are bit-equal.
2. sqlite_delta resume is bit-equal using backend-level loads, not raw JSON diff.
3. no-future-leak stays green under sqlite_delta.
4. repeat flush with no dirty state is a no-op, so recurrence/lineage cannot
   promote itself through checkpoint repetition.
5. hand-edited SQLite semantic mutations are caught by row_hash / count /
   keys_xor manifest checks.
6. delta write counts are lower than full-write counts, and one-frame delta
   writes are structurally tied to dirty rows, not historical N.

Run:
    python -m weilan.lab.storage_delta_wall1b_check
"""

import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.eval_20_8d import load_items
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.deposition import distinct_source_count, recall_eligible
from weilan.runtime.scheduler import (
    SEMANTIC_STORE_NAME,
    STREAM_STATE_NAME,
    TYPE_STORE_NAME,
    FrameStreamScheduler,
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def exam_texts() -> Tuple[str, ...]:
    return tuple(item.text for item in load_items())


def fresh_dir(root: Path, name: str) -> Path:
    path = root / name
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)
    return path


def backend_loads(backend, directory: Path):
    return (
        backend.load_store(directory / SEMANTIC_STORE_NAME),
        backend.load_type_store(directory / TYPE_STORE_NAME),
        backend.load_stream_state(directory / STREAM_STATE_NAME),
    )


def compare_loads(left, right) -> None:
    if left[0] != right[0]:
        raise CheckFailure("semantic records differ")
    if left[1][0] != right[1][0]:
        raise CheckFailure("type records differ")
    if left[1][1] != right[1][1]:
        raise CheckFailure("instance_of relations differ")
    if left[1][2] != right[1][2]:
        raise CheckFailure("member occurrences differ")
    if left[2][0] != right[2][0]:
        raise CheckFailure("stream cursor differ")
    if left[2][1] != right[2][1]:
        raise CheckFailure("texts differ")
    if left[2][2] != right[2][2]:
        raise CheckFailure("token_layers differ")
    if left[2][3] != right[2][3]:
        raise CheckFailure("recurrence_refs differ")


def run_stream(directory: Path, backend, provider, texts, finalize: bool = True):
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(directory, provider=provider)
        for text in texts:
            scheduler.step(text)
        if finalize:
            scheduler.finalize()
        return scheduler
    finally:
        sb.set_backend("json")


def row_writes(backend, store_names) -> int:
    return sum(
        int(stat.get("row_writes", 0))
        for stat in backend.write_history
        if stat.get("store") in store_names
    )


def has_delta_stats(backend, store_name: str) -> bool:
    return any(
        stat.get("store") == store_name and stat.get("mode") == "delta"
        for stat in backend.write_history
    )


def assert_delta_less(full_rows: int, delta_rows: int) -> None:
    if not delta_rows < full_rows:
        raise CheckFailure(
            f"delta writes are not lower than full writes: delta={delta_rows}, full={full_rows}"
        )


def check_three_way_equivalence(root: Path, provider, texts) -> Dict:
    json_dir = fresh_dir(root, "json_full")
    sqlite_full_dir = fresh_dir(root, "sqlite_full")
    sqlite_delta_dir = fresh_dir(root, "sqlite_delta")

    json_backend = sb.JsonBackend()
    sqlite_full = sb.SqliteBackend(delta_enabled=False)
    sqlite_delta = sb.SqliteBackend(delta_enabled=True)

    run_stream(json_dir, json_backend, provider, texts)
    run_stream(sqlite_full_dir, sqlite_full, provider, texts)
    run_stream(sqlite_delta_dir, sqlite_delta, provider, texts)

    json_load = backend_loads(json_backend, json_dir)
    full_load = backend_loads(sqlite_full, sqlite_full_dir)
    delta_load = backend_loads(sqlite_delta, sqlite_delta_dir)
    compare_loads(json_load, full_load)
    compare_loads(json_load, delta_load)

    if not has_delta_stats(sqlite_delta, "semantic"):
        raise CheckFailure("sqlite_delta never used semantic delta mode")
    if not has_delta_stats(sqlite_delta, "stream"):
        raise CheckFailure("sqlite_delta never used stream delta mode")

    full_rows = row_writes(sqlite_full, {"semantic", "stream"})
    delta_rows = row_writes(sqlite_delta, {"semantic", "stream"})
    assert_delta_less(full_rows, delta_rows)
    return {
        "json_dir": json_dir,
        "sqlite_delta_dir": sqlite_delta_dir,
        "sqlite_delta_backend": sqlite_delta,
        "full_rows": full_rows,
        "delta_rows": delta_rows,
    }


def check_resume_bit_equal(root: Path, provider, texts) -> None:
    one_shot_dir = fresh_dir(root, "resume_one_shot")
    resumed_dir = fresh_dir(root, "resume_resumed")
    backend_one = sb.SqliteBackend(delta_enabled=True)
    backend_resumed = sb.SqliteBackend(delta_enabled=True)

    run_stream(one_shot_dir, backend_one, provider, texts)

    sb.set_backend(backend_resumed)
    try:
        half = len(texts) // 2
        partial = FrameStreamScheduler(resumed_dir, provider=provider)
        for text in texts[:half]:
            partial.step(text)
        cold = FrameStreamScheduler(resumed_dir, provider=provider)
        for text in texts[cold.cursor:]:
            cold.step(text)
        cold.finalize()
    finally:
        sb.set_backend("json")

    compare_loads(
        backend_loads(backend_one, one_shot_dir),
        backend_loads(backend_resumed, resumed_dir),
    )


def sentence_id(ref: str) -> str:
    parts = ref.split(":")
    return parts[1] if len(parts) > 1 else ref


def audit_references(loads, allowed_sentence_ids) -> None:
    semantic, type_load, stream = loads
    for record in semantic.values():
        for entry in record.lineage:
            if sentence_id(entry.sentence_ref) not in allowed_sentence_ids:
                raise CheckFailure(f"lineage points outside processed frames: {entry.sentence_ref}")
    for refs in stream[3].values():
        for ref in refs:
            if sentence_id(ref) not in allowed_sentence_ids:
                raise CheckFailure(f"recurrence points outside processed frames: {ref}")
    for ref in type_load[2]:
        if sentence_id(ref) not in allowed_sentence_ids:
            raise CheckFailure(f"type occurrence outside processed frames: {ref}")


def check_no_future_leakage(root: Path, provider, texts) -> None:
    prefix_len = len(texts) // 2
    prefix = texts[:prefix_len]
    suffix_a = texts[prefix_len:prefix_len + 6]
    suffix_b = tuple(reversed(suffix_a))
    prefix_loads = []

    for name, suffix in (("leak_a", suffix_a), ("leak_b", suffix_b)):
        directory = fresh_dir(root, name)
        backend = sb.SqliteBackend(delta_enabled=True)
        sb.set_backend(backend)
        try:
            scheduler = FrameStreamScheduler(directory, provider=provider)
            for text in prefix:
                scheduler.step(text)
            scheduler.flush()
            snap = backend_loads(backend, directory)
            prefix_loads.append(snap)
            for text in suffix:
                scheduler.step(text)
            scheduler.finalize()
        finally:
            sb.set_backend("json")

    compare_loads(prefix_loads[0], prefix_loads[1])
    allowed = {f"s{i:02d}" for i in range(prefix_len)}
    audit_references(prefix_loads[0], allowed)


def eligible_ids(records) -> List[str]:
    return sorted(record.record_id for record in records.values() if recall_eligible(record))


def check_recurrence_refs_do_not_self_prove(delta_dir: Path, backend, provider) -> None:
    before = backend_loads(backend, delta_dir)
    before_eligible = eligible_ids(before[0])
    for record in before[0].values():
        if recall_eligible(record) and distinct_source_count(record) < 2:
            raise CheckFailure(f"single-source record became recall eligible: {record.record_id}")

    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(delta_dir, provider=provider)
        scheduler.flush()
    finally:
        sb.set_backend("json")

    after = backend_loads(backend, delta_dir)
    compare_loads(before, after)
    if eligible_ids(after[0]) != before_eligible:
        raise CheckFailure("empty delta flush changed recall eligibility")


def copy_sqlite_store(delta_dir: Path, target: Path) -> None:
    for path in delta_dir.glob("store.db*"):
        shutil.copy2(path, target / path.name)


def assert_semantic_integrity_error(directory: Path, label: str) -> None:
    try:
        sb.SqliteBackend().load_store(directory / SEMANTIC_STORE_NAME)
    except sb.StorageIntegrityError:
        return
    raise CheckFailure(f"{label} loaded without integrity failure")


def check_field_tamper_row_hash_detected(root: Path, delta_dir: Path) -> None:
    tampered = fresh_dir(root, "tampered_field")
    copy_sqlite_store(delta_dir, tampered)
    conn = sqlite3.connect(str(tampered / "store.db"))
    try:
        conn.execute(
            "UPDATE records SET strength=999.0 "
            "WHERE rowid IN (SELECT rowid FROM records LIMIT 1)"
        )
        conn.commit()
    finally:
        conn.close()
    assert_semantic_integrity_error(tampered, "field tamper")


def check_delete_row_count_detected(root: Path, delta_dir: Path) -> None:
    tampered = fresh_dir(root, "tampered_delete")
    copy_sqlite_store(delta_dir, tampered)
    conn = sqlite3.connect(str(tampered / "store.db"))
    try:
        conn.execute("DELETE FROM records WHERE rowid IN (SELECT rowid FROM records LIMIT 1)")
        conn.commit()
    finally:
        conn.close()
    assert_semantic_integrity_error(tampered, "row delete")


def insert_record(conn, role: str, src: str, tgt: str, neg: int, strength: float, win_count: int) -> None:
    conn.execute(
        "INSERT INTO records(role,src,tgt,neg,strength,win_count,row_hash)"
        " VALUES(?,?,?,?,?,?,?)",
        (
            role, src, tgt, neg, strength, win_count,
            sb._semantic_record_row_hash(role, src, tgt, neg, strength, win_count),
        ),
    )


def check_insert_row_count_detected(root: Path, delta_dir: Path) -> None:
    tampered = fresh_dir(root, "tampered_insert")
    copy_sqlite_store(delta_dir, tampered)
    conn = sqlite3.connect(str(tampered / "store.db"))
    try:
        insert_record(conn, "__tamper_role__", "__tamper_src__", "__tamper_tgt__", 0, 1.0, 1)
        conn.commit()
    finally:
        conn.close()
    assert_semantic_integrity_error(tampered, "row insert")


def check_equal_replace_keys_xor_detected(root: Path, delta_dir: Path) -> None:
    tampered = fresh_dir(root, "tampered_replace")
    copy_sqlite_store(delta_dir, tampered)
    conn = sqlite3.connect(str(tampered / "store.db"))
    try:
        conn.execute("DELETE FROM records WHERE rowid IN (SELECT rowid FROM records LIMIT 1)")
        insert_record(conn, "__replace_role__", "__replace_src__", "__replace_tgt__", 0, 1.0, 1)
        conn.commit()
    finally:
        conn.close()
    assert_semantic_integrity_error(tampered, "equal-count replacement")


def last_stat(backend, store_name: str) -> dict:
    for stat in reversed(backend.write_history):
        if stat.get("store") == store_name:
            return stat
    raise CheckFailure(f"no write stat for {store_name}")


def one_frame_delta_stats(root: Path, provider, texts, prefix_count: int) -> Tuple[dict, dict]:
    directory = fresh_dir(root, f"one_frame_{prefix_count}")
    backend = sb.SqliteBackend(delta_enabled=True)
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(directory, provider=provider)
        for text in texts[:prefix_count]:
            scheduler.step(text)
        scheduler.flush()
        backend.write_history.clear()
        scheduler.step(texts[0])
        scheduler.flush()
        return last_stat(backend, "semantic"), last_stat(backend, "stream")
    finally:
        sb.set_backend("json")


def check_delta_structural_scaling(root: Path, provider, texts) -> Dict:
    small_sem, small_stream = one_frame_delta_stats(root, provider, texts, 12)
    large_sem, large_stream = one_frame_delta_stats(root, provider, texts, 36)
    for label, sem, stream in (
        ("small", small_sem, small_stream),
        ("large", large_sem, large_stream),
    ):
        if stream.get("frame_upserts") != 1:
            raise CheckFailure(f"{label} one-frame delta wrote {stream.get('frame_upserts')} frames")
        if sem.get("record_upserts") != sem.get("dirty_keys"):
            raise CheckFailure(f"{label} semantic dirty/upsert count diverged")
        expected_sem_rows = (
            sem.get("record_upserts", 0)
            + sem.get("lineage_inserts", 0)
            + sem.get("lineage_deletes", 0)
            + sem.get("meta_upserts", 0)
        )
        if sem.get("row_writes") != expected_sem_rows:
            raise CheckFailure(f"{label} semantic row count is not dirty-derived")
        expected_stream_rows = (
            stream.get("frame_upserts", 0)
            + stream.get("recurrence_upserts", 0)
            + stream.get("meta_upserts", 0)
        )
        if stream.get("row_writes") != expected_stream_rows:
            raise CheckFailure(f"{label} stream row count is not dirty-derived")
    if large_stream["row_writes"] >= large_stream["historical_frames"]:
        raise CheckFailure("large-history one-frame stream delta scales like full history")
    return {
        "small": (small_sem, small_stream),
        "large": (large_sem, large_stream),
    }


def selftest_comparator_has_teeth() -> None:
    try:
        compare_loads(
            ({("agent_of", "a", "b", False): None}, ((), (), {}), (0, [], [], {})),
            ({}, ((), (), {}), (0, [], [], {})),
        )
    except CheckFailure:
        return
    raise CheckFailure("comparator accepted divergent semantic records")


def selftest_delta_count_has_teeth() -> None:
    try:
        assert_delta_less(10, 10)
    except CheckFailure:
        return
    raise CheckFailure("delta count check accepted equal full/delta writes")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== WALL-1b-1: sqlite delta checkpoint ==")
    provider = default_provider()
    texts = exam_texts()
    root = Path(tempfile.mkdtemp(prefix="wall1b_delta_"))
    print(f"provider: {provider.provider_kind}")
    print(f"[stream] exam corpus {len(texts)} sentences; work dir {root}")

    failures: List[str] = []
    observations: Dict = {}

    def run_check(name: str, action: Callable[[], object]) -> None:
        try:
            result = action()
            if isinstance(result, dict):
                observations[name] = result
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL - {failure}")

    run_check("three_way_cold_read_equivalence", lambda: check_three_way_equivalence(root, provider, texts))
    run_check("resume_bit_equal", lambda: check_resume_bit_equal(root, provider, texts))
    run_check("no_future_leakage", lambda: check_no_future_leakage(root, provider, texts))

    three_way = observations.get("three_way_cold_read_equivalence", {})
    if three_way:
        run_check(
            "recurrence_refs_do_not_self_prove",
            lambda: check_recurrence_refs_do_not_self_prove(
                three_way["sqlite_delta_dir"],
                three_way["sqlite_delta_backend"],
                provider,
            ),
        )
        run_check(
            "field_tamper_row_hash_detected",
            lambda: check_field_tamper_row_hash_detected(
                root, three_way["sqlite_delta_dir"]
            ),
        )
        run_check(
            "delete_row_count_detected",
            lambda: check_delete_row_count_detected(root, three_way["sqlite_delta_dir"]),
        )
        run_check(
            "insert_row_count_detected",
            lambda: check_insert_row_count_detected(root, three_way["sqlite_delta_dir"]),
        )
        run_check(
            "equal_replace_keys_xor_detected",
            lambda: check_equal_replace_keys_xor_detected(
                root, three_way["sqlite_delta_dir"]
            ),
        )

    run_check("delta_structural_scaling", lambda: check_delta_structural_scaling(root, provider, texts))

    print()
    for name, selftest in (
        ("comparator_has_teeth", selftest_comparator_has_teeth),
        ("delta_count_has_teeth", selftest_delta_count_has_teeth),
    ):
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL - {failure}")

    if three_way:
        print(
            f"[observe] semantic+stream row writes: full={three_way['full_rows']} "
            f"delta={three_way['delta_rows']}"
        )
    scaling = observations.get("delta_structural_scaling")
    if scaling:
        small_sem, small_stream = scaling["small"]
        large_sem, large_stream = scaling["large"]
        print(
            "[observe] one-frame delta rows: "
            f"N={small_stream['historical_frames']} sem={small_sem['row_writes']} "
            f"stream={small_stream['row_writes']}; "
            f"N={large_stream['historical_frames']} sem={large_sem['row_writes']} "
            f"stream={large_stream['row_writes']}"
        )

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    shutil.rmtree(root, ignore_errors=True)
    print("RESULT: PASS - sqlite delta checkpoint is bit-equal and structurally incremental")
    return 0


if __name__ == "__main__":
    sys.exit(main())
