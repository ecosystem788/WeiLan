"""WALL-1g probe: diagnose the type_store SQL write-path bottleneck.

The probe captures one real stream's type-save events, then replays the exact
same snapshots through multiple temporary SQLite arms. It changes no production
default and is intentionally not part of run_all.

Run:
    python -u -m weilan.lab.wall1g_sql_write_path_probe --smoke
    python -u -m weilan.lab.wall1g_sql_write_path_probe --milestone 2000
"""

import copy
import json
import pickle
import shutil
import sqlite3
import statistics
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Sequence, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.lab.wall4a_post3b_geography_watch import make_wall1_scheduler
from weilan.language_ingress.embedding_provider import default_provider
from weilan.runtime.scheduler import TYPE_STORE_NAME


OUTPUT_PATH = Path("memory_store") / "wall1g_sql_write_path_probe.json"
TABLES = ("types", "occurrences", "relations")
SECONDARY_INDEXES = (
    "types_surface",
    "occ_surface",
    "relations_source",
    "relations_target",
)


class ProbeError(Exception):
    """Raised when a WALL-1g measurement invariant fails."""


def _now() -> float:
    return time.perf_counter()


def _new_segments() -> dict:
    names = (
        "connect_s",
        "pragma_wal_s",
        "begin_s",
        "old_scope_query_s",
        "old_rows_fetch_s",
        "old_json_decode_s",
        "old_row_hash_recompute_s",
        "new_row_materialize_s",
        "new_row_hash_s",
        "diff_plan_s",
        "temp_stage_s",
        "delete_types_s",
        "update_types_s",
        "insert_types_s",
        "delete_occurrences_s",
        "update_occurrences_s",
        "insert_occurrences_s",
        "delete_relations_s",
        "update_relations_s",
        "insert_relations_s",
        "manifest_compute_s",
        "manifest_write_s",
        "meta_write_s",
        "commit_s",
        "close_s",
    )
    return {name: 0.0 for name in names}


class Ledger:
    def __init__(self, arm: str, safety: str, diagnostic_only: bool = False):
        self.arm = arm
        self.safety = safety
        self.diagnostic_only = diagnostic_only
        self.segments = _new_segments()
        self.calls = 0
        self.rows = {
            "fetched": 0,
            "decoded": 0,
            "hashes": 0,
            "staged": 0,
            "planned": 0,
            "executed": 0,
        }
        self.table_counts = {
            table: {"skip": 0, "upsert": 0, "insert": 0, "delete": 0}
            for table in TABLES
        }
        self.total_s = 0.0

    def add(self, name: str, elapsed: float) -> None:
        self.segments[name] += elapsed

    def add_plan(self, counts: Mapping[str, Mapping[str, int]]) -> None:
        for table in TABLES:
            for name in ("skip", "upsert", "insert", "delete"):
                value = int(counts[table][name])
                self.table_counts[table][name] += value
                if name != "skip":
                    self.rows["planned"] += value

    def finish_call(self, elapsed: float) -> None:
        self.calls += 1
        self.total_s += elapsed

    def report(self) -> dict:
        segment_sum = sum(self.segments.values())
        residual = self.total_s - segment_sum
        if residual < -1e-6:
            raise ProbeError(
                f"{self.arm}: overlapping timers exceeded total by {-residual:.6f}s"
            )
        return {
            "arm": self.arm,
            "safety": self.safety,
            "diagnostic_only": self.diagnostic_only,
            "calls": self.calls,
            "total_s": round(self.total_s, 6),
            "segments": {
                key: round(value, 6) for key, value in self.segments.items()
            },
            "segment_sum_s": round(segment_sum, 6),
            "residual_s": round(max(0.0, residual), 6),
            "residual_ratio": (
                round(max(0.0, residual) / self.total_s, 6)
                if self.total_s else 0.0
            ),
            "rows": dict(self.rows),
            "table_counts": copy.deepcopy(self.table_counts),
        }


class CaptureBackend(sb.SqliteBackend):
    """Write the normal baseline while serializing exact type-save events."""

    def __init__(self, event_dir: Path):
        super().__init__(delta_enabled=True, type_row_diff_enabled=False)
        self.event_dir = event_dir
        self.event_dir.mkdir(parents=True, exist_ok=True)
        self.events: List[Path] = []

    def save_type_store(
        self, records, relations, occurrences_by_surface, path, dirty=None
    ):
        event = {
            "records": tuple(records),
            "relations": tuple(relations),
            "occurrences_by_surface": {
                surface: tuple(rows)
                for surface, rows in occurrences_by_surface.items()
            },
            "dirty": copy.deepcopy(dirty),
        }
        target = self.event_dir / f"event_{len(self.events):04d}.pkl"
        with target.open("wb") as handle:
            pickle.dump(event, handle, protocol=pickle.HIGHEST_PROTOCOL)
        self.events.append(target)
        return super().save_type_store(
            records, relations, occurrences_by_surface, path, dirty=dirty
        )


def _load_event(path: Path) -> dict:
    with path.open("rb") as handle:
        return pickle.load(handle)


def capture_events(root: Path, milestone: int, provider) -> Tuple[List[Path], tuple, dict]:
    directory = root / "capture"
    event_dir = root / "events"
    backend = CaptureBackend(event_dir)
    sb.set_backend(backend)
    try:
        scheduler = make_wall1_scheduler(directory, provider)
        for index, text in enumerate(leipzig_stream(milestone), 1):
            scheduler.step(text)
            if index % 500 == 0:
                print(f"  [capture] {index}/{milestone}", flush=True)
        scheduler.finalize()
        expected = backend.load_type_store(directory / TYPE_STORE_NAME)
    finally:
        sb.set_backend("json")
    if len(backend.events) < 2:
        raise ProbeError("capture produced fewer than two type-save events")
    return backend.events, expected, {
        "event_count": len(backend.events),
    }


def _db_path(directory: Path) -> Path:
    return directory / sb.SQLITE_DB_NAME


def _connect_timed(directory: Path, ledger: Ledger) -> sqlite3.Connection:
    directory.mkdir(parents=True, exist_ok=True)
    started = _now()
    conn = sqlite3.connect(str(_db_path(directory)))
    ledger.add("connect_s", _now() - started)
    started = _now()
    mode = str(conn.execute("PRAGMA journal_mode=WAL").fetchone()[0]).lower()
    ledger.add("pragma_wal_s", _now() - started)
    synchronous = int(conn.execute("PRAGMA synchronous").fetchone()[0])
    if mode != "wal" or synchronous != 2:
        conn.close()
        raise ProbeError(
            f"unsafe PRAGMA in {ledger.arm}: journal={mode} synchronous={synchronous}"
        )
    return conn


def _close_timed(conn: sqlite3.Connection, ledger: Ledger) -> None:
    started = _now()
    conn.close()
    ledger.add("close_s", _now() - started)


def _initialize_arm(directory: Path, event0: dict) -> sb.SqliteBackend:
    backend = sb.SqliteBackend(delta_enabled=True, type_row_diff_enabled=False)
    backend._save_type_store_full(
        event0["records"],
        event0["relations"],
        event0["occurrences_by_surface"],
        directory / TYPE_STORE_NAME,
        mode="probe_initial",
    )
    return backend


def _dirty_surfaces(event: dict) -> set:
    return sb._type_dirty_surfaces(event["dirty"]) or set()


def _new_rows(event: dict, dirty_surfaces: set, ledger: Ledger) -> Dict[str, dict]:
    new = {table: {} for table in TABLES}
    started_materialize = _now()
    hash_elapsed = 0.0
    for record in sorted(event["records"], key=lambda item: item.type_id):
        if record.surface not in dirty_surfaces:
            continue
        started_hash = _now()
        row_hash = sb._type_row_hash(
            record.type_id,
            record.surface,
            record.member_count,
            record.mean_internal_similarity,
            record.member_refs,
            record.centroid,
        )
        hash_elapsed += _now() - started_hash
        new["types"][record.type_id] = (
            record.type_id,
            record.surface,
            record.member_count,
            record.mean_internal_similarity,
            json.dumps(list(record.member_refs), ensure_ascii=False),
            json.dumps(list(record.centroid), ensure_ascii=False),
            row_hash,
        )
    for surface in sorted(dirty_surfaces):
        for occurrence in sorted(
            event["occurrences_by_surface"].get(surface, ()),
            key=lambda item: item.occurrence_ref,
        ):
            started_hash = _now()
            row_hash = sb._occ_row_hash(
                occurrence.occurrence_ref,
                occurrence.surface,
                occurrence.sentence_index,
                occurrence.sentence_text,
                occurrence.context_tokens,
            )
            hash_elapsed += _now() - started_hash
            new["occurrences"][occurrence.occurrence_ref] = (
                occurrence.occurrence_ref,
                occurrence.surface,
                occurrence.sentence_index,
                occurrence.sentence_text,
                json.dumps(
                    list(occurrence.context_tokens), ensure_ascii=False
                ),
                row_hash,
            )
    new_type_ids = set(new["types"])
    for relation in sorted(event["relations"], key=lambda item: item.relation_id):
        if relation.target_object_id not in new_type_ids:
            continue
        started_hash = _now()
        row_hash = sb._rel_row_hash(
            relation.relation_id,
            relation.relation_type,
            relation.source_object_id,
            relation.target_object_id,
            relation.strength,
            relation.evidence,
        )
        hash_elapsed += _now() - started_hash
        new["relations"][relation.relation_id] = (
            relation.relation_id,
            relation.relation_type,
            relation.source_object_id,
            relation.target_object_id,
            relation.strength,
            json.dumps(list(relation.evidence), ensure_ascii=False),
            row_hash,
        )
    total = _now() - started_materialize
    ledger.add("new_row_hash_s", hash_elapsed)
    ledger.add("new_row_materialize_s", max(0.0, total - hash_elapsed))
    ledger.rows["hashes"] += sum(len(new[table]) for table in TABLES)
    return new


def _query_old_raw(
    conn: sqlite3.Connection,
    dirty_surfaces: set,
    ledger: Ledger,
    full_safe: bool,
) -> Dict[str, dict]:
    surfaces = tuple(sorted(dirty_surfaces))
    placeholders = ",".join("?" for _ in surfaces)
    old = {table: {} for table in TABLES}
    if not surfaces:
        return old
    if full_safe:
        queries = {
            "types": (
                "SELECT type_id,surface,member_count,mean_internal_similarity,"
                "member_refs,centroid,row_hash FROM types "
                f"WHERE surface IN ({placeholders})",
                surfaces,
            ),
            "occurrences": (
                "SELECT occurrence_ref,surface,sentence_index,sentence_text,"
                "context_tokens,row_hash FROM occurrences "
                f"WHERE surface IN ({placeholders})",
                surfaces,
            ),
        }
    else:
        queries = {
            "types": (
                "SELECT type_id,row_hash FROM types "
                f"WHERE surface IN ({placeholders})",
                surfaces,
            ),
            "occurrences": (
                "SELECT occurrence_ref,row_hash FROM occurrences "
                f"WHERE surface IN ({placeholders})",
                surfaces,
            ),
        }
    for table in ("types", "occurrences"):
        started = _now()
        cursor = conn.execute(*queries[table])
        ledger.add("old_scope_query_s", _now() - started)
        started = _now()
        rows = cursor.fetchall()
        ledger.add("old_rows_fetch_s", _now() - started)
        ledger.rows["fetched"] += len(rows)
        for row in rows:
            old[table][row[0]] = row
    old_type_ids = tuple(sorted(old["types"]))
    if old_type_ids:
        placeholders = ",".join("?" for _ in old_type_ids)
        columns = (
            "relation_id,relation_type,source_object_id,target_object_id,"
            "strength,evidence,row_hash"
            if full_safe else "relation_id,row_hash"
        )
        started = _now()
        cursor = conn.execute(
            f"SELECT {columns} FROM relations "
            f"WHERE target_object_id IN ({placeholders})",
            old_type_ids,
        )
        ledger.add("old_scope_query_s", _now() - started)
        started = _now()
        rows = cursor.fetchall()
        ledger.add("old_rows_fetch_s", _now() - started)
        ledger.rows["fetched"] += len(rows)
        for row in rows:
            old["relations"][row[0]] = row
    if not full_safe:
        return old

    decoded = {table: {} for table in TABLES}
    decode_started = _now()
    for key, row in old["types"].items():
        decoded["types"][key] = (
            row,
            json.loads(row[4]),
            json.loads(row[5]) if row[5] else [],
        )
    for key, row in old["occurrences"].items():
        decoded["occurrences"][key] = (row, json.loads(row[4]))
    for key, row in old["relations"].items():
        decoded["relations"][key] = (row, json.loads(row[5]))
    ledger.add("old_json_decode_s", _now() - decode_started)
    ledger.rows["decoded"] += sum(len(decoded[table]) for table in TABLES)

    hash_started = _now()
    for key, (row, refs, centroid) in decoded["types"].items():
        expected = sb._type_row_hash(
            row[0], row[1], row[2], row[3], refs, centroid
        )
        if row[-1] != expected:
            raise sb.StorageIntegrityError("probe old types row_hash mismatch")
    for key, (row, tokens) in decoded["occurrences"].items():
        expected = sb._occ_row_hash(row[0], row[1], row[2], row[3], tokens)
        if row[-1] != expected:
            raise sb.StorageIntegrityError("probe old occurrences row_hash mismatch")
    for key, (row, evidence) in decoded["relations"].items():
        expected = sb._rel_row_hash(
            row[0], row[1], row[2], row[3], row[4], evidence
        )
        if row[-1] != expected:
            raise sb.StorageIntegrityError("probe old relations row_hash mismatch")
    ledger.add("old_row_hash_recompute_s", _now() - hash_started)
    ledger.rows["hashes"] += sum(len(decoded[table]) for table in TABLES)
    return old


def _plan(old: Dict[str, dict], new: Dict[str, dict], ledger: Ledger) -> Tuple[dict, dict]:
    started = _now()
    counts, operations = {}, {}
    for table in TABLES:
        counts[table], operations[table] = sb.SqliteBackend._type_row_diff_counts(
            old[table], new[table]
        )
    ledger.add("diff_plan_s", _now() - started)
    ledger.add_plan(counts)
    return counts, operations


def _read_manifests(conn: sqlite3.Connection) -> Dict[str, dict]:
    backend = sb.SqliteBackend()
    return backend._read_type_manifests_for_delta(conn)


def _update_manifests(
    manifests: Dict[str, dict], operations: dict, ledger: Ledger
) -> None:
    payloads = {
        "types": sb._type_key_payload,
        "occurrences": sb._occ_key_payload,
        "relations": sb._rel_key_payload,
    }
    started = _now()
    for table in TABLES:
        for key in operations[table]["delete"]:
            sb._manifest_remove(manifests[table], payloads[table](key))
        for key in operations[table]["upsert"]:
            sb._manifest_remove(manifests[table], payloads[table](key))
            sb._manifest_add(manifests[table], payloads[table](key))
        for key in operations[table]["insert"]:
            sb._manifest_add(manifests[table], payloads[table](key))
    ledger.add("manifest_compute_s", _now() - started)


def _write_manifests(conn: sqlite3.Connection, manifests: Dict[str, dict], ledger: Ledger) -> None:
    started = _now()
    for table in ("types", "relations", "occurrences"):
        sb._write_manifest(conn, "type_meta", table, manifests[table])
    ledger.add("manifest_write_s", _now() - started)
    started = _now()
    conn.execute("DELETE FROM type_meta WHERE k='checksum'")
    ledger.add("meta_write_s", _now() - started)


def _execute_deletes(conn, operations, ledger):
    keys = {
        "types": "type_id",
        "occurrences": "occurrence_ref",
        "relations": "relation_id",
    }
    for table in ("relations", "types", "occurrences"):
        started = _now()
        conn.executemany(
            f"DELETE FROM {table} WHERE {keys[table]}=?",
            ((key,) for key in operations[table]["delete"]),
        )
        ledger.add(f"delete_{table}_s", _now() - started)
        ledger.rows["executed"] += len(operations[table]["delete"])


def _sql_columns(table: str) -> Tuple[str, str, str]:
    if table == "types":
        return (
            "type_id,surface,member_count,mean_internal_similarity,"
            "member_refs,centroid,row_hash",
            "?,?,?,?,?,?,?",
            "surface=?,member_count=?,mean_internal_similarity=?,"
            "member_refs=?,centroid=?,row_hash=? WHERE type_id=?",
        )
    if table == "occurrences":
        return (
            "occurrence_ref,surface,sentence_index,sentence_text,"
            "context_tokens,row_hash",
            "?,?,?,?,?,?",
            "surface=?,sentence_index=?,sentence_text=?,context_tokens=?,"
            "row_hash=? WHERE occurrence_ref=?",
        )
    return (
        "relation_id,relation_type,source_object_id,target_object_id,"
        "strength,evidence,row_hash",
        "?,?,?,?,?,?,?",
        "relation_type=?,source_object_id=?,target_object_id=?,strength=?,"
        "evidence=?,row_hash=? WHERE relation_id=?",
    )


def _execute_b(conn, new, operations, ledger):
    _execute_deletes(conn, operations, ledger)
    for table in TABLES:
        columns, placeholders, _update = _sql_columns(table)
        keys = sorted(operations[table]["upsert"] + operations[table]["insert"])
        pk = columns.split(",")[0]
        assignments = ",".join(
            f"{column}=excluded.{column}"
            for column in columns.split(",")[1:]
        )
        started = _now()
        conn.executemany(
            f"INSERT INTO {table}({columns}) VALUES({placeholders}) "
            f"ON CONFLICT({pk}) DO UPDATE SET {assignments}",
            (new[table][key] for key in keys),
        )
        elapsed = _now() - started
        ledger.add(f"update_{table}_s", elapsed)
        ledger.rows["executed"] += len(keys)


def _execute_d1(conn, new, operations, ledger):
    _execute_deletes(conn, operations, ledger)
    for table in TABLES:
        columns, placeholders, update_clause = _sql_columns(table)
        started = _now()
        update_rows = []
        for key in operations[table]["upsert"]:
            row = new[table][key]
            update_rows.append(tuple(row[1:]) + (row[0],))
        conn.executemany(f"UPDATE {table} SET {update_clause}", update_rows)
        ledger.add(f"update_{table}_s", _now() - started)
        ledger.rows["executed"] += len(update_rows)
        started = _now()
        insert_rows = [new[table][key] for key in operations[table]["insert"]]
        conn.executemany(
            f"INSERT INTO {table}({columns}) VALUES({placeholders})", insert_rows
        )
        ledger.add(f"insert_{table}_s", _now() - started)
        ledger.rows["executed"] += len(insert_rows)


def _execute_d2(conn, new, operations, ledger):
    expanded = copy.deepcopy(operations)
    for table in TABLES:
        expanded[table]["delete"] = sorted(
            set(expanded[table]["delete"] + expanded[table]["upsert"])
        )
        expanded[table]["insert"] = sorted(
            set(expanded[table]["insert"] + expanded[table]["upsert"])
        )
    _execute_deletes(conn, expanded, ledger)
    for table in TABLES:
        columns, placeholders, _update = _sql_columns(table)
        started = _now()
        rows = [new[table][key] for key in expanded[table]["insert"]]
        conn.executemany(
            f"INSERT INTO {table}({columns}) VALUES({placeholders})", rows
        )
        ledger.add(f"insert_{table}_s", _now() - started)
        ledger.rows["executed"] += len(rows)


def _execute_e(conn, new, operations, ledger):
    started = _now()
    for table in TABLES:
        columns, placeholders, _update = _sql_columns(table)
        conn.execute(f"DROP TABLE IF EXISTS temp_new_{table}")
        conn.execute(
            f"CREATE TEMP TABLE temp_new_{table} AS "
            f"SELECT {columns} FROM {table} WHERE 0"
        )
        pk = columns.split(",")[0]
        conn.execute(
            f"CREATE UNIQUE INDEX temp_new_{table}_pk "
            f"ON temp_new_{table}({pk})"
        )
        conn.executemany(
            f"INSERT INTO temp_new_{table}({columns}) VALUES({placeholders})",
            (new[table][key] for key in sorted(new[table])),
        )
        ledger.rows["staged"] += len(new[table])
    ledger.add("temp_stage_s", _now() - started)

    pk_map = {
        "types": "type_id",
        "occurrences": "occurrence_ref",
        "relations": "relation_id",
    }
    for table in ("relations", "types", "occurrences"):
        pk = pk_map[table]
        started = _now()
        conn.execute(
            f"DELETE FROM {table} WHERE {pk} IN ("
            f"SELECT {pk} FROM {table} "
            f"WHERE {pk} NOT IN (SELECT {pk} FROM temp_new_{table})"
            f") AND {pk} IN ({','.join('?' for _ in operations[table]['delete']) or 'NULL'})",
            tuple(operations[table]["delete"]),
        )
        ledger.add(f"delete_{table}_s", _now() - started)
        ledger.rows["executed"] += len(operations[table]["delete"])

    update_sets = {
        "types": (
            "surface=t.surface,member_count=t.member_count,"
            "mean_internal_similarity=t.mean_internal_similarity,"
            "member_refs=t.member_refs,centroid=t.centroid,row_hash=t.row_hash"
        ),
        "occurrences": (
            "surface=t.surface,sentence_index=t.sentence_index,"
            "sentence_text=t.sentence_text,context_tokens=t.context_tokens,"
            "row_hash=t.row_hash"
        ),
        "relations": (
            "relation_type=t.relation_type,source_object_id=t.source_object_id,"
            "target_object_id=t.target_object_id,strength=t.strength,"
            "evidence=t.evidence,row_hash=t.row_hash"
        ),
    }
    for table in TABLES:
        pk = pk_map[table]
        started = _now()
        conn.execute(
            f"UPDATE {table} SET {update_sets[table]} "
            f"FROM temp_new_{table} AS t "
            f"WHERE {table}.{pk}=t.{pk} AND {table}.row_hash!=t.row_hash"
        )
        ledger.add(f"update_{table}_s", _now() - started)
        ledger.rows["executed"] += len(operations[table]["upsert"])
        columns, _placeholders, _update = _sql_columns(table)
        started = _now()
        conn.execute(
            f"INSERT INTO {table}({columns}) "
            f"SELECT {columns} FROM temp_new_{table} AS t "
            f"WHERE NOT EXISTS (SELECT 1 FROM {table} AS o "
            f"WHERE o.{pk}=t.{pk})"
        )
        ledger.add(f"insert_{table}_s", _now() - started)
        ledger.rows["executed"] += len(operations[table]["insert"])


def _surface_rewrite_event(conn, event, dirty_surfaces, ledger):
    new = _new_rows(event, dirty_surfaces, ledger)
    manifests = _read_manifests(conn)

    started = _now()
    conn.executescript(
        """
        DROP TABLE IF EXISTS temp_probe_dirty_surfaces;
        DROP TABLE IF EXISTS temp_probe_old_types;
        DROP TABLE IF EXISTS temp_probe_old_occurrences;
        DROP TABLE IF EXISTS temp_probe_old_relations;
        CREATE TEMP TABLE temp_probe_dirty_surfaces(
          surface TEXT PRIMARY KEY) WITHOUT ROWID;
        CREATE TEMP TABLE temp_probe_old_types(
          type_id TEXT PRIMARY KEY) WITHOUT ROWID;
        CREATE TEMP TABLE temp_probe_old_occurrences(
          occurrence_ref TEXT PRIMARY KEY) WITHOUT ROWID;
        CREATE TEMP TABLE temp_probe_old_relations(
          relation_id TEXT PRIMARY KEY) WITHOUT ROWID;
        """
    )
    conn.executemany(
        "INSERT INTO temp_probe_dirty_surfaces VALUES(?)",
        ((surface,) for surface in sorted(dirty_surfaces)),
    )
    conn.execute(
        "INSERT INTO temp_probe_old_types "
        "SELECT type_id FROM types WHERE surface IN "
        "(SELECT surface FROM temp_probe_dirty_surfaces)"
    )
    conn.execute(
        "INSERT INTO temp_probe_old_occurrences "
        "SELECT occurrence_ref FROM occurrences WHERE surface IN "
        "(SELECT surface FROM temp_probe_dirty_surfaces)"
    )
    conn.execute(
        "INSERT INTO temp_probe_old_relations "
        "SELECT relation_id FROM relations WHERE target_object_id IN "
        "(SELECT type_id FROM temp_probe_old_types)"
    )
    ledger.add("old_scope_query_s", _now() - started)

    old_keys = {}
    started = _now()
    old_keys["types"] = [
        row[0] for row in conn.execute(
            "SELECT type_id FROM temp_probe_old_types ORDER BY type_id"
        )
    ]
    old_keys["occurrences"] = [
        row[0] for row in conn.execute(
            "SELECT occurrence_ref FROM temp_probe_old_occurrences "
            "ORDER BY occurrence_ref"
        )
    ]
    old_keys["relations"] = [
        row[0] for row in conn.execute(
            "SELECT relation_id FROM temp_probe_old_relations ORDER BY relation_id"
        )
    ]
    ledger.add("old_rows_fetch_s", _now() - started)
    ledger.rows["fetched"] += sum(len(old_keys[table]) for table in TABLES)

    counts = {}
    for table in TABLES:
        counts[table] = {
            "skip": 0,
            "upsert": 0,
            "insert": len(new[table]),
            "delete": len(old_keys[table]),
        }
    ledger.add_plan(counts)

    payloads = {
        "types": sb._type_key_payload,
        "occurrences": sb._occ_key_payload,
        "relations": sb._rel_key_payload,
    }
    started = _now()
    for table in TABLES:
        for key in old_keys[table]:
            sb._manifest_remove(manifests[table], payloads[table](key))
        for key in sorted(new[table]):
            sb._manifest_add(manifests[table], payloads[table](key))
    ledger.add("manifest_compute_s", _now() - started)

    started = _now()
    conn.execute(
        "DELETE FROM relations WHERE relation_id IN "
        "(SELECT relation_id FROM temp_probe_old_relations)"
    )
    ledger.add("delete_relations_s", _now() - started)
    ledger.rows["executed"] += len(old_keys["relations"])
    started = _now()
    conn.execute(
        "DELETE FROM types WHERE type_id IN "
        "(SELECT type_id FROM temp_probe_old_types)"
    )
    ledger.add("delete_types_s", _now() - started)
    ledger.rows["executed"] += len(old_keys["types"])
    started = _now()
    conn.execute(
        "DELETE FROM occurrences WHERE occurrence_ref IN "
        "(SELECT occurrence_ref FROM temp_probe_old_occurrences)"
    )
    ledger.add("delete_occurrences_s", _now() - started)
    ledger.rows["executed"] += len(old_keys["occurrences"])

    for table in TABLES:
        columns, placeholders, _update = _sql_columns(table)
        started = _now()
        for key in sorted(new[table]):
            conn.execute(
                f"INSERT OR REPLACE INTO {table}({columns}) "
                f"VALUES({placeholders})",
                new[table][key],
            )
        ledger.add(f"insert_{table}_s", _now() - started)
        ledger.rows["executed"] += len(new[table])
    _write_manifests(conn, manifests, ledger)
    return counts, None


def _run_mutation_event(conn, event, arm, ledger):
    dirty = _dirty_surfaces(event)
    full_safe = arm in ("B", "D1", "D2")
    old = _query_old_raw(conn, dirty, ledger, full_safe=full_safe)
    new = _new_rows(event, dirty, ledger)
    counts, operations = _plan(old, new, ledger)
    manifests = _read_manifests(conn)
    _update_manifests(manifests, operations, ledger)
    if arm == "B":
        _execute_b(conn, new, operations, ledger)
    elif arm == "D1":
        _execute_d1(conn, new, operations, ledger)
    elif arm == "D2":
        _execute_d2(conn, new, operations, ledger)
    elif arm == "E":
        _execute_e(conn, new, operations, ledger)
    else:
        raise ProbeError(f"unknown mutation arm {arm}")
    _write_manifests(conn, manifests, ledger)
    return counts, operations


def _replay_arm(
    root: Path,
    event_paths: Sequence[Path],
    arm: str,
    drop_secondary_indexes: bool = False,
) -> Tuple[dict, tuple]:
    directory = root / f"arm_{arm}_{'noidx' if drop_secondary_indexes else 'normal'}"
    shutil.rmtree(directory, ignore_errors=True)
    event0 = _load_event(event_paths[0])
    backend = _initialize_arm(directory, event0)
    if drop_secondary_indexes:
        conn = sqlite3.connect(str(_db_path(directory)))
        for index_name in SECONDARY_INDEXES:
            conn.execute(f"DROP INDEX {index_name}")
        conn.commit()
        conn.close()
    safety = {
        "A": "production_baseline",
        "B": "full_write_time_sanity",
        "C1": "full_safe_plan_only",
        "C2": "lower_bound_only",
        "D1": "full_write_time_sanity",
        "D2": "full_write_time_sanity",
        "E": "sql_shape_only_missing_write_time_old_sanity",
    }[arm]
    ledger = Ledger(arm, safety=safety, diagnostic_only=arm in ("C2", "E"))
    for event_path in event_paths[1:]:
        event = _load_event(event_path)
        dirty = _dirty_surfaces(event)
        if not dirty:
            continue
        call_started = _now()
        conn = _connect_timed(directory, ledger)
        try:
            started = _now()
            conn.execute("BEGIN IMMEDIATE")
            ledger.add("begin_s", _now() - started)
            if arm == "A":
                _surface_rewrite_event(conn, event, dirty, ledger)
                started = _now()
                conn.commit()
                ledger.add("commit_s", _now() - started)
            elif arm in ("B", "D1", "D2", "E"):
                _run_mutation_event(conn, event, arm, ledger)
                started = _now()
                conn.commit()
                ledger.add("commit_s", _now() - started)
            elif arm in ("C1", "C2"):
                old = _query_old_raw(
                    conn, dirty, ledger, full_safe=(arm == "C1")
                )
                new = _new_rows(event, dirty, ledger)
                _plan(old, new, ledger)
                conn.rollback()
            else:
                raise ProbeError(f"unknown arm {arm}")
        finally:
            _close_timed(conn, ledger)
        ledger.finish_call(_now() - call_started)
        if arm in ("C1", "C2"):
            backend._save_type_store_surface_rewrite(
                event["records"],
                event["relations"],
                event["occurrences_by_surface"],
                directory / TYPE_STORE_NAME,
                dirty,
            )
    final_load = backend.load_type_store(directory / TYPE_STORE_NAME)
    report = ledger.report()
    report["secondary_indexes"] = (
        "without_non_unique_secondary" if drop_secondary_indexes else "normal"
    )
    return report, final_load


def _config_fingerprint(milestone: int, provider_kind: str) -> dict:
    return {
        "milestone": milestone,
        "provider": provider_kind,
        "journal_mode": "wal",
        "synchronous": "full",
        "type_row_diff_default": False,
        "snapshot_replay": True,
        "active_window": "PERSIST_INTERVAL",
        "recurrence_externalized": True,
    }


def _assert_same_counts(left: dict, right: dict, label: str) -> None:
    if left["table_counts"] != right["table_counts"]:
        raise ProbeError(f"{label}: planned table counts differ")


def _validate_contract(report: dict) -> None:
    if report["arms"]["C2"]["safety"] != "lower_bound_only":
        raise ProbeError("C2 missing lower-bound-only safety label")
    if not report["arms"]["E"]["diagnostic_only"]:
        raise ProbeError("E missing diagnostic_only label")
    if "missing_write_time_old_sanity" not in report["arms"]["E"]["safety"]:
        raise ProbeError("E missing write-time integrity caveat")
    for arm in report["arms"].values():
        if arm["residual_s"] < 0:
            raise ProbeError("negative residual accepted")
    for name in ("A", "B", "E", "D1", "D2"):
        if report["arms"][name]["rows"]["executed"] <= 0:
            raise ProbeError(f"{name} mutation arm executed no rows")


def _must_reject(mutated: dict, label: str) -> None:
    try:
        _validate_contract(mutated)
    except ProbeError:
        return
    raise ProbeError(f"contract mutation escaped: {label}")


def _selftests(report: dict) -> dict:
    _validate_contract(report)
    bad_c2 = copy.deepcopy(report)
    bad_c2["arms"]["C2"]["safety"] = "safe"
    _must_reject(bad_c2, "C2 safety label")
    bad_e = copy.deepcopy(report)
    bad_e["arms"]["E"]["diagnostic_only"] = False
    _must_reject(bad_e, "E diagnostic label")
    bad_timer = copy.deepcopy(report)
    bad_timer["arms"]["A"]["residual_s"] = -1.0
    _must_reject(bad_timer, "negative timer")
    bad_rows = copy.deepcopy(report)
    bad_rows["arms"]["D1"]["rows"]["executed"] = 0
    _must_reject(bad_rows, "empty mutation arm")
    return {
        "timing_conservation": True,
        "paired_config_fingerprint": True,
        "c2_lower_bound_label": True,
        "e_diagnostic_integrity_caveat": True,
        "mutation_arms_nonempty": True,
        "contract_mutation_teeth": True,
    }


def _route(arms: Mapping[str, dict]) -> str:
    c1, c2, b, e, d1, d2, a = (
        arms["C1"], arms["C2"], arms["B"], arms["E"],
        arms["D1"], arms["D2"], arms["A"],
    )
    sanity_tax = max(0.0, c1["total_s"] - c2["total_s"])
    safe_best = min(b["total_s"], d1["total_s"], d2["total_s"])
    e_materially_beats_a = e["total_s"] < 0.95 * a["total_s"]
    if safe_best >= a["total_s"] and not e_materially_beats_a:
        return (
            "no safe SQL shape beats surface rewrite; E diagnostic-only set merge "
            "is within noise of A -> keep surface rewrite default, close WALL-1g, "
            "and re-rank M6b/WALL-2d"
        )
    if c1["total_s"] >= 0.70 * b["total_s"] or sanity_tax >= 0.50 * b["total_s"]:
        return (
            "Python old fetch/decode/hash/diff is a major culprit -> "
            "pause per-row row-diff or open safe-planner design before SQL merge"
        )
    if e["total_s"] < min(a["total_s"], b["total_s"]):
        return (
            "TEMP staging + set-based merge is the leading WALL-1g knife candidate; "
            "write-time integrity requires a separate design"
        )
    if d1["total_s"] < b["total_s"]:
        return "ON CONFLICT path is costly -> direct UPDATE/INSERT split candidate"
    if d2["total_s"] < min(d1["total_s"], b["total_s"]):
        return "DELETE+INSERT shape leads -> inspect physical/index double-write"
    return (
        "no safe SQL shape beats surface rewrite -> keep default and stop grinding "
        "SQLite; re-rank M6b/WALL-2d"
    )


def _comparison_block(arms: Mapping[str, dict], index_arm: Mapping[str, object]) -> dict:
    return {
        "c1_vs_c2_sanity_tax_s": round(
            arms["C1"]["total_s"] - arms["C2"]["total_s"], 6
        ),
        "b_minus_c1_sql_mutation_tax_s": round(
            arms["B"]["total_s"] - arms["C1"]["total_s"], 6
        ),
        "e_vs_a_ratio": round(
            arms["E"]["total_s"] / arms["A"]["total_s"], 6
        ),
        "e_vs_b_ratio": round(
            arms["E"]["total_s"] / arms["B"]["total_s"], 6
        ),
        "d1_vs_b_ratio": round(
            arms["D1"]["total_s"] / arms["B"]["total_s"], 6
        ),
        "d2_vs_b_ratio": round(
            arms["D2"]["total_s"] / arms["B"]["total_s"], 6
        ),
        "secondary_index_clone_effect_ratio": round(
            index_arm["total_s"] / arms["E"]["total_s"], 6
        ),
    }


def _median_arm(run_arms: Sequence[Mapping[str, object]]) -> dict:
    first = copy.deepcopy(run_arms[0])
    for other in run_arms[1:]:
        if other["table_counts"] != first["table_counts"]:
            raise ProbeError("repeat table counts differ")
        if other["safety"] != first["safety"]:
            raise ProbeError("repeat safety labels differ")
    first["repeat_total_s"] = [arm["total_s"] for arm in run_arms]
    first["total_s"] = round(
        statistics.median(arm["total_s"] for arm in run_arms), 6
    )
    first["segments"] = {
        key: round(
            statistics.median(arm["segments"][key] for arm in run_arms), 6
        )
        for key in first["segments"]
    }
    first["segment_sum_s"] = round(sum(first["segments"].values()), 6)
    first["residual_s"] = round(
        statistics.median(arm["residual_s"] for arm in run_arms), 6
    )
    first["residual_ratio"] = (
        round(first["residual_s"] / first["total_s"], 6)
        if first["total_s"] else 0.0
    )
    return first


def combine_reports(paths: Sequence[Path]) -> dict:
    runs = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in paths
    ]
    if len(runs) < 2:
        raise ProbeError("combine requires at least two reports")
    fingerprint = runs[0]["config_fingerprint"]
    milestone = runs[0]["milestone"]
    for run in runs[1:]:
        if run["config_fingerprint"] != fingerprint:
            raise ProbeError("cannot combine runs with different config fingerprints")
        if run["milestone"] != milestone:
            raise ProbeError("cannot combine runs with different milestones")
    arms = {
        arm: _median_arm([run["arms"][arm] for run in runs])
        for arm in ("A", "B", "C1", "C2", "E", "D1", "D2")
    }
    index_arm = _median_arm([run["index_clone"] for run in runs])
    report = {
        "version": 1,
        "milestone": milestone,
        "environment": runs[0]["environment"],
        "config_fingerprint": fingerprint,
        "evidence_grade": "snapshot_replay_repeated",
        "repeat_count": len(runs),
        "capture": runs[0]["capture"],
        "arms": arms,
        "index_clone": index_arm,
        "comparisons": _comparison_block(arms, index_arm),
        "raw_repeat_summaries": [
            {
                "arms": {
                    arm: run["arms"][arm]["total_s"]
                    for arm in ("A", "B", "C1", "C2", "E", "D1", "D2")
                },
                "index_clone": run["index_clone"]["total_s"],
            }
            for run in runs
        ],
    }
    report["selftests"] = _selftests(report)
    report["routing"] = _route(arms)
    return report


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else list(argv)
    if "--refresh-report" in argv:
        report = json.loads(OUTPUT_PATH.read_text(encoding="utf-8"))
        report["selftests"] = _selftests(report)
        report["routing"] = _route(report["arms"])
        OUTPUT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        print(f"refreshed contract/routing -> {OUTPUT_PATH}")
        print(f"routing -> {report['routing']}")
        return 0
    if "--combine-runs" in argv:
        value = argv[argv.index("--combine-runs") + 1]
        report = combine_reports(
            [Path(item) for item in value.split(",")]
        )
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        print(
            f"combined {report['repeat_count']} snapshot-replay runs -> "
            f"{OUTPUT_PATH}"
        )
        print(f"routing -> {report['routing']}")
        return 0
    milestone = 300 if "--smoke" in argv else 2000
    if "--milestone" in argv:
        milestone = int(argv[argv.index("--milestone") + 1])
    print("== M6a-WALL-1g-PROBE: type_store SQL write-path ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    root = Path(tempfile.mkdtemp(prefix="wall1g_sql_probe_"))
    failures: List[str] = []
    report = None
    try:
        event_paths, expected_type_store, capture = capture_events(
            root, milestone, provider
        )
        print(f"captured {len(event_paths)} identical replay events")
        arms, final_loads = {}, {}
        for arm in ("A", "B", "C1", "C2", "E", "D1", "D2"):
            print(f"  [arm {arm}] replay", flush=True)
            arms[arm], final_loads[arm] = _replay_arm(root, event_paths, arm)
            print(
                f"    total={arms[arm]['total_s']:.3f}s "
                f"planned={arms[arm]['rows']['planned']} "
                f"executed={arms[arm]['rows']['executed']}",
                flush=True,
            )
        print("  [index clone E] replay", flush=True)
        index_arm, index_load = _replay_arm(
            root, event_paths, "E", drop_secondary_indexes=True
        )
        for arm in ("A", "B", "E", "D1", "D2"):
            if final_loads[arm] != expected_type_store:
                raise ProbeError(f"{arm} final canonical rows differ from target")
        if index_load != expected_type_store:
            raise ProbeError("index clone E final rows differ from target")
        _assert_same_counts(arms["B"], arms["C1"], "B/C1")
        _assert_same_counts(arms["B"], arms["C2"], "B/C2")
        report = {
            "version": 1,
            "milestone": milestone,
            "environment": {
                "sqlite_version": sqlite3.sqlite_version,
                "journal_mode": "wal",
                "synchronous": "full",
                "secondary_indexes": list(SECONDARY_INDEXES),
            },
            "config_fingerprint": _config_fingerprint(
                milestone, provider.provider_kind
            ),
            "evidence_grade": "snapshot_replay",
            "capture": capture,
            "arms": arms,
            "index_clone": index_arm,
            "comparisons": _comparison_block(arms, index_arm),
        }
        report["selftests"] = _selftests(report)
        report["routing"] = _route(arms)
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        print(f"routing -> {report['routing']}")
        print(f"wrote {OUTPUT_PATH}")
    except Exception as exc:  # noqa: BLE001
        failures.append(str(exc))
        print(f"[check] wall1g probe: FAIL - {exc}")
    finally:
        sb.set_backend("json")
        shutil.rmtree(root, ignore_errors=True)
    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - SQL write-path arms replayed from identical snapshots")
    return 0


if __name__ == "__main__":
    sys.exit(main())
