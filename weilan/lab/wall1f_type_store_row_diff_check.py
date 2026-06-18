"""WALL-1f verifier: type_store three-table row-level diff.

The suite compares the experimental row-diff path with the retained whole
dirty-surface rewrite default/seam. It also proves the dangerous boundaries:

* unchanged rows issue no UPDATE/DELETE SQL;
* old/new relation scopes are target-type based and independent;
* a polluted stored row_hash fails closed instead of falling back to full;
* a failure after row mutations rolls the transaction back with manifests;
* only total manifest absence (legacy capability gap) may fall back full;
* paired A/B changes only ``type_row_diff_enabled``.

Run:
    python -m weilan.lab.wall1f_type_store_row_diff_check
"""

import json
import shutil
import sqlite3
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.wall1c_type_store_delta_check import (
    MeasuredScheduler,
    backend_loads,
    compare_loads,
    exam_stream,
    fixture_state,
    fresh_dir,
    run_stream,
)
from weilan.language_ingress.embedding_provider import HashFallbackProvider
from weilan.memory.type_clusters import TypeClusterRecord, TypeOccurrence
from weilan.runtime.scheduler import TYPE_STORE_NAME
from weilan.wir.relation import WirRelation


class CheckFailure(Exception):
    """Raised when a WALL-1f claim does not hold."""


class TimedBackend(sb.SqliteBackend):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.type_save_seconds = 0.0

    def save_type_store(
        self, records, relations, occurrences_by_surface, path, dirty=None
    ):
        started = time.perf_counter()
        try:
            return super().save_type_store(
                records, relations, occurrences_by_surface, path, dirty=dirty
            )
        finally:
            self.type_save_seconds += time.perf_counter() - started


class LateFailureBackend(sb.SqliteBackend):
    """Inject failure after row/meta mutations but before commit."""

    def __init__(self):
        super().__init__(
            delta_enabled=True,
            type_row_diff_enabled=True,
            type_row_diff_debug_equivalence=True,
        )
        self.fail_late = False

    def _assert_type_row_diff_equivalence(self, conn, dirty_surfaces, expected):
        super()._assert_type_row_diff_equivalence(
            conn, dirty_surfaces, expected
        )
        if self.fail_late:
            raise RuntimeError("injected failure after row diff")


class WrongRelationScopeBackend(sb.SqliteBackend):
    """Mutation tooth: omit old relations as a source-only scope would."""

    def _read_type_row_diff_old(self, conn, dirty_surfaces):
        old = super()._read_type_row_diff_old(conn, dirty_surfaces)
        old["relations"] = {}
        return old


def _last_type_stats(backend: sb.SqliteBackend) -> dict:
    rows = [
        row for row in backend.write_history
        if row.get("store") == "type" and row.get("mode") == "delta"
    ]
    if not rows:
        raise CheckFailure("type store never entered delta mode")
    return rows[-1]


def _sum_type_stats(backend: sb.SqliteBackend, key: str) -> int:
    return sum(
        int(row.get(key, 0))
        for row in backend.write_history
        if row.get("store") == "type"
    )


def _raw_snapshot(backend: sb.SqliteBackend, directory: Path) -> tuple:
    conn = sqlite3.connect(str(backend._db(directory / TYPE_STORE_NAME)))
    try:
        return tuple(
            tuple(conn.execute(f"SELECT * FROM {table} ORDER BY 1"))
            for table in ("types", "occurrences", "relations", "type_meta")
        )
    finally:
        conn.close()


def _dirty_fixture() -> Tuple[tuple, tuple, dict, set, str]:
    records, relations, occurrences = fixture_state(True)
    dirty_surface = next(
        surface for surface, rows in occurrences.items() if len(rows) > 1
    )
    unchanged_ref = occurrences[dirty_surface][0].occurrence_ref
    return records, relations, occurrences, {dirty_surface}, unchanged_ref


def _save_fixture(
    backend: sb.SqliteBackend, directory: Path, state, dirty=None
) -> None:
    records, relations, occurrences = state
    backend.save_type_store(
        records,
        relations,
        occurrences,
        directory / TYPE_STORE_NAME,
        dirty=dirty,
    )


def check_stream_equivalence_and_paired_cost(root: Path, provider) -> Dict:
    texts = exam_stream()
    row_dir = fresh_dir(root, "stream_row")
    rewrite_dir = fresh_dir(root, "stream_rewrite")
    row = TimedBackend(
        delta_enabled=True,
        type_row_diff_enabled=True,
        type_row_diff_debug_equivalence=True,
    )
    rewrite = TimedBackend(
        delta_enabled=True,
        type_row_diff_enabled=False,
        type_row_diff_debug_equivalence=False,
    )
    run_stream(row_dir, row, MeasuredScheduler, texts, provider)
    run_stream(rewrite_dir, rewrite, MeasuredScheduler, texts, provider)
    compare_loads(
        backend_loads(row, row_dir),
        backend_loads(rewrite, rewrite_dir),
    )
    actual = _sum_type_stats(row, "row_level_actual_write_rows")
    current = _sum_type_stats(row, "current_dirty_surface_write_rows")
    rewrite_rows = _sum_type_stats(rewrite, "row_writes")
    if actual <= 0 or current <= 0:
        raise CheckFailure("row-diff structural account is empty")
    reduction = (current - actual) / current
    if reduction <= 0.0:
        raise CheckFailure(f"row-diff reduction is not positive: {reduction:.3f}")
    if actual >= rewrite_rows:
        raise CheckFailure(
            f"row diff did not reduce mutations: {actual} >= {rewrite_rows}"
        )
    for table in ("types", "occurrences", "relations"):
        table_total = sum(
            int(row_stat.get("tables", {}).get(table, {}).get(
                "row_level_actual_write_rows", 0
            ))
            for row_stat in row.write_history
            if row_stat.get("store") == "type"
        )
        if table_total <= 0:
            raise CheckFailure(f"{table} row-diff account is empty")
    return {
        "texts": texts,
        "expected": backend_loads(row, row_dir),
        "actual_rows": actual,
        "current_rows": current,
        "rewrite_rows": rewrite_rows,
        "reduction": reduction,
        "row_seconds": row.type_save_seconds,
        "rewrite_seconds": rewrite.type_save_seconds,
    }


def check_resume_equivalence(root: Path, provider, texts, expected) -> None:
    directory = fresh_dir(root, "resume")
    backend = sb.SqliteBackend(
        delta_enabled=True,
        type_row_diff_enabled=True,
        type_row_diff_debug_equivalence=True,
    )
    split = len(texts) // 2
    run_stream(directory, backend, MeasuredScheduler, texts[:split], provider)
    run_stream(directory, backend, MeasuredScheduler, texts[split:], provider)
    compare_loads(backend_loads(backend, directory), expected)


def check_true_skip_and_surface_rewrite_tooth(root: Path) -> None:
    initial = fixture_state(False)
    current = _dirty_fixture()
    records, relations, occurrences, dirty, unchanged_ref = current
    outcomes = {}
    for enabled, tag in ((True, "row"), (False, "rewrite")):
        directory = fresh_dir(root, f"skip_{tag}")
        backend = sb.SqliteBackend(
            delta_enabled=True, type_row_diff_enabled=enabled
        )
        _save_fixture(backend, directory, initial)
        conn = sqlite3.connect(str(backend._db(directory / TYPE_STORE_NAME)))
        quoted_ref = unchanged_ref.replace("'", "''")
        conn.executescript(
            f"""
            CREATE TRIGGER reject_unchanged_occ_update
            BEFORE UPDATE ON occurrences
            WHEN OLD.occurrence_ref='{quoted_ref}'
            BEGIN SELECT RAISE(ABORT, 'unchanged occurrence updated'); END;
            CREATE TRIGGER reject_unchanged_occ_delete
            BEFORE DELETE ON occurrences
            WHEN OLD.occurrence_ref='{quoted_ref}'
            BEGIN SELECT RAISE(ABORT, 'unchanged occurrence deleted'); END;
            """
        )
        conn.commit()
        conn.close()
        try:
            _save_fixture(
                backend,
                directory,
                (records, relations, occurrences),
                dirty={"surfaces": dirty},
            )
            outcomes[tag] = "passed"
        except sqlite3.DatabaseError:
            outcomes[tag] = "triggered"
    if outcomes != {"row": "passed", "rewrite": "triggered"}:
        raise CheckFailure(f"skip tooth disagreed: {outcomes}")


def _scope_fixture(version: int):
    surface = "scope"
    occurrence = TypeOccurrence(
        occurrence_ref=f"occ:scope:{version}",
        surface=surface,
        sentence_index=version,
        sentence_text=f"scope sentence {version}",
        context_tokens=("scope", str(version)),
    )
    type_id = f"online:{surface}:{version}"
    record = TypeClusterRecord(
        type_id=type_id,
        surface=surface,
        member_refs=(occurrence.occurrence_ref,),
        member_count=1,
        mean_internal_similarity=1.0,
        centroid=(1.0, float(version)),
    )
    relation = WirRelation(
        relation_id=f"rel:external:{version}",
        relation_type="instance_of",
        source_object_id="external-source-without-surface",
        target_object_id=type_id,
        strength=1.0,
        evidence=("target_scope_only",),
    )
    return (record,), (relation,), {surface: (occurrence,)}


def check_relation_scope_and_type_id_reorder(root: Path) -> None:
    good_dir = fresh_dir(root, "scope_good")
    good = sb.SqliteBackend(
        delta_enabled=True,
        type_row_diff_enabled=True,
        type_row_diff_debug_equivalence=True,
    )
    _save_fixture(good, good_dir, _scope_fixture(0))
    _save_fixture(
        good,
        good_dir,
        _scope_fixture(1),
        dirty={"surfaces": {"scope"}},
    )
    loaded = good.load_type_store(good_dir / TYPE_STORE_NAME)
    if {row.type_id for row in loaded[0]} != {"online:scope:1"}:
        raise CheckFailure("old type_id survived reorder")
    if {row.relation_id for row in loaded[1]} != {"rel:external:1"}:
        raise CheckFailure("old target-scoped relation survived reorder")

    bad_dir = fresh_dir(root, "scope_bad")
    bad = WrongRelationScopeBackend(
        delta_enabled=True,
        type_row_diff_enabled=True,
        type_row_diff_debug_equivalence=True,
    )
    _save_fixture(bad, bad_dir, _scope_fixture(0))
    try:
        _save_fixture(
            bad,
            bad_dir,
            _scope_fixture(1),
            dirty={"surfaces": {"scope"}},
        )
    except sb.StorageIntegrityError:
        return
    raise CheckFailure("wrong relation scope escaped debug A==B tooth")


def check_hash_pollution_fails_closed(root: Path) -> None:
    directory = fresh_dir(root, "hash_pollution")
    backend = sb.SqliteBackend(delta_enabled=True, type_row_diff_enabled=True)
    initial = fixture_state(False)
    current = _dirty_fixture()
    _save_fixture(backend, directory, initial)
    db = backend._db(directory / TYPE_STORE_NAME)
    conn = sqlite3.connect(str(db))
    ref = current[2][next(iter(current[3]))][0].occurrence_ref
    conn.execute(
        "UPDATE occurrences SET row_hash='polluted' WHERE occurrence_ref=?",
        (ref,),
    )
    conn.commit()
    conn.close()
    before = _raw_snapshot(backend, directory)
    try:
        _save_fixture(
            backend,
            directory,
            current[:3],
            dirty={"surfaces": current[3]},
        )
    except sb.StorageIntegrityError:
        after = _raw_snapshot(backend, directory)
        if after != before:
            raise CheckFailure("hash pollution failure changed the database")
        return
    raise CheckFailure("polluted stored row_hash fell back instead of failing closed")


def check_transaction_rollback(root: Path) -> None:
    directory = fresh_dir(root, "rollback")
    backend = LateFailureBackend()
    initial = fixture_state(False)
    current = _dirty_fixture()
    _save_fixture(backend, directory, initial)
    before = _raw_snapshot(backend, directory)
    backend.fail_late = True
    try:
        _save_fixture(
            backend,
            directory,
            current[:3],
            dirty={"surfaces": current[3]},
        )
    except RuntimeError:
        after = _raw_snapshot(backend, directory)
        if after != before:
            raise CheckFailure("late failure left rows or manifests committed")
        backend.load_type_store(directory / TYPE_STORE_NAME)
        return
    raise CheckFailure("late transaction failure did not fire")


def check_fallback_and_partial_manifest(root: Path) -> None:
    initial = fixture_state(False)
    current = _dirty_fixture()

    legacy_dir = fresh_dir(root, "legacy_fallback")
    legacy = sb.SqliteBackend(
        delta_enabled=True,
        full_checksum_per_checkpoint=True,
        type_row_diff_enabled=True,
    )
    _save_fixture(legacy, legacy_dir, initial)
    conn = sqlite3.connect(str(legacy._db(legacy_dir / TYPE_STORE_NAME)))
    conn.execute("DELETE FROM type_meta WHERE k LIKE 'manifest:%'")
    conn.commit()
    conn.close()
    _save_fixture(
        legacy,
        legacy_dir,
        current[:3],
        dirty={"surfaces": current[3]},
    )
    if legacy.last_write_stats["type"].get("mode") != "fallback_full":
        raise CheckFailure("legacy capability gap did not fall back full")

    partial_dir = fresh_dir(root, "partial_manifest")
    partial = sb.SqliteBackend(delta_enabled=True, type_row_diff_enabled=True)
    _save_fixture(partial, partial_dir, initial)
    conn = sqlite3.connect(str(partial._db(partial_dir / TYPE_STORE_NAME)))
    conn.execute("DELETE FROM type_meta WHERE k='manifest:relations'")
    conn.commit()
    conn.close()
    before = _raw_snapshot(partial, partial_dir)
    try:
        _save_fixture(
            partial,
            partial_dir,
            current[:3],
            dirty={"surfaces": current[3]},
        )
    except sb.StorageIntegrityError:
        if _raw_snapshot(partial, partial_dir) != before:
            raise CheckFailure("partial manifest rejection changed database")
        return
    raise CheckFailure("partial manifest was silently rebuilt")


def check_non_dirty_raw_isolation(root: Path) -> None:
    directory = fresh_dir(root, "non_dirty")
    backend = sb.SqliteBackend(delta_enabled=True, type_row_diff_enabled=True)
    initial = fixture_state(False)
    current = _dirty_fixture()
    _save_fixture(backend, directory, initial)
    clean_surface = next(
        surface for surface, rows in initial[2].items() if len(rows) == 1
    )
    conn = sqlite3.connect(str(backend._db(directory / TYPE_STORE_NAME)))
    before = (
        tuple(conn.execute("SELECT * FROM types WHERE surface=?", (clean_surface,))),
        tuple(conn.execute(
            "SELECT * FROM occurrences WHERE surface=?", (clean_surface,)
        )),
    )
    conn.close()
    _save_fixture(
        backend,
        directory,
        current[:3],
        dirty={"surfaces": current[3]},
    )
    conn = sqlite3.connect(str(backend._db(directory / TYPE_STORE_NAME)))
    after = (
        tuple(conn.execute("SELECT * FROM types WHERE surface=?", (clean_surface,))),
        tuple(conn.execute(
            "SELECT * FROM occurrences WHERE surface=?", (clean_surface,)
        )),
    )
    conn.close()
    if before != after:
        raise CheckFailure("non-dirty raw rows changed")


def check_determinism(root: Path, provider, texts) -> None:
    fingerprints = []
    loads = []
    for tag in ("det_a", "det_b"):
        directory = fresh_dir(root, tag)
        backend = sb.SqliteBackend(
            delta_enabled=True,
            type_row_diff_enabled=True,
            type_row_diff_debug_equivalence=True,
        )
        run_stream(directory, backend, MeasuredScheduler, texts, provider)
        fingerprints.append([
            row.get("mutation_fingerprint")
            for row in backend.write_history
            if row.get("store") == "type"
        ])
        loads.append(backend_loads(backend, directory))
    if fingerprints[0] != fingerprints[1]:
        raise CheckFailure("mutation order/count fingerprint is nondeterministic")
    compare_loads(loads[0], loads[1])


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6a-WALL-1f: type_store three-table row-level diff ==")
    provider = HashFallbackProvider()
    root = Path(tempfile.mkdtemp(prefix="wall1f_row_diff_"))
    failures = []
    result = None
    try:
        checks = []
        try:
            result = check_stream_equivalence_and_paired_cost(root, provider)
            print(
                "[check] row_diff_vs_surface_rewrite: PASS "
                f"(rows {result['current_rows']} -> {result['actual_rows']}, "
                f"reduction={result['reduction']:.3f}; "
                f"type_save_ratio="
                f"{result['row_seconds'] / result['rewrite_seconds']:.3f})"
            )
        except Exception as exc:  # noqa: BLE001
            failures.append(f"row_diff_vs_surface_rewrite: {exc}")
            print(f"[check] row_diff_vs_surface_rewrite: FAIL - {exc}")

        if result is not None:
            checks.extend((
                ("resume_bit_equal", lambda: check_resume_equivalence(
                    root, provider, result["texts"], result["expected"]
                )),
                ("deterministic_diff", lambda: check_determinism(
                    root, provider, result["texts"]
                )),
            ))
        checks.extend((
            ("true_skip", lambda: check_true_skip_and_surface_rewrite_tooth(root)),
            ("relation_scope_and_type_id_reorder",
             lambda: check_relation_scope_and_type_id_reorder(root)),
            ("hash_pollution_fail_closed",
             lambda: check_hash_pollution_fails_closed(root)),
            ("transaction_rollback", lambda: check_transaction_rollback(root)),
            ("fallback_and_partial_manifest",
             lambda: check_fallback_and_partial_manifest(root)),
            ("non_dirty_raw_isolation",
             lambda: check_non_dirty_raw_isolation(root)),
        ))
        for name, check in checks:
            try:
                check()
                print(f"[check] {name}: PASS")
            except Exception as exc:  # noqa: BLE001
                failures.append(f"{name}: {exc}")
                print(f"[check] {name}: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print(
        "RESULT: PASS - three-table row diff is bit-equal, fail-closed, "
        "atomic, and paired against the surface-rewrite seam"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
