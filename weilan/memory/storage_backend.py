"""StorageBackend 接缝(M6a-PERF-WALL-1a):JSON 主后端 + SQLite 影子,可切换。

WALL-1a 的纪律(specs/M6a_wall1_storage_design.md):sqlite-first 但 JSON 保留、
不直接替换主链;先证"新仓库和旧仓库装的是同一个微澜"(影子双写 + 双读逐位
等价),再切换。本模块定义三库(semantic / type / stream)的 save/load 抽象:

  - JsonBackend   —— 委派现有 store.py 的 JSON 实现(主后端,行为逐位不变)。
  - SqliteBackend —— 单 .db 多表,主索引字段关系化、确定 ORDER BY 复刻 JSON
    的 sorted 顺序、浮点 REAL 往返;读出对象与 JSON 后端逐位等价。
  - DualBackend   —— 影子:save 双写 JSON+SQLite,load 走主(JSON);逐位对比由
    lab/storage_backend_wall1a_check 显式做。

确定性是命根:任何顺序敏感结构(lineage / member_refs / context_tokens /
tokens / type records / relations / frames)的读出顺序必须与 JSON 一致。不参与
索引的有序结构存 JSON blob(保序最简);主索引字段(content_key 4 列 / surface /
type_id / occurrence_ref / sentence_index / recurrence key)关系化。

本模块只触碰存储;不读语料标注,不碰内核动力学。
"""

import json
import sqlite3
from hashlib import sha256
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from weilan.memory.deposition import DepositionRecord, LineageEntry, record_id_for
from weilan.memory.type_clusters import TypeClusterRecord, TypeOccurrence
from weilan.semantic_competition.recurrence import ContentKey
from weilan.wir.relation import WirRelation

STORAGE_BACKEND_VERSION = "storage_backend_wall1a.v1"
SQLITE_DB_NAME = "store.db"


class StorageIntegrityError(Exception):
    """Raised when an on-disk backend fails checksum/shape verification."""


def _canonical_checksum(payload) -> str:
    canonical = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return sha256(canonical.encode("utf-8")).hexdigest()


def _table_exists(conn, name: str) -> bool:
    # Single .db, multiple table-groups: the .db file can exist (one store
    # written) while another store's table is not yet created (that store never
    # saved). That is JSON's "file does not exist -> empty", not corruption.
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)
    ).fetchone() is not None


def _table_columns(conn, name: str) -> set:
    return {row[1] for row in conn.execute(f"PRAGMA table_info({name})")}


def _ensure_column(conn, table_name: str, column_name: str, column_type: str) -> None:
    if column_name not in _table_columns(conn, table_name):
        conn.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")


def _digest_width() -> int:
    return len(_canonical_checksum([]))


def _zero_keys_xor() -> str:
    return format(0, f"0{_digest_width()}x")


def _xor_key(keys_xor: str, key_payload) -> str:
    digest = _canonical_checksum(key_payload)
    value = int(keys_xor or "0", 16) ^ int(digest, 16)
    return format(value, f"0{len(digest)}x")


def _manifest_empty() -> dict:
    return {"row_count": 0, "keys_xor": _zero_keys_xor()}


def _manifest_add(manifest: dict, key_payload) -> None:
    manifest["row_count"] = int(manifest["row_count"]) + 1
    manifest["keys_xor"] = _xor_key(str(manifest["keys_xor"]), key_payload)


def _manifest_remove(manifest: dict, key_payload) -> None:
    manifest["row_count"] = int(manifest["row_count"]) - 1
    manifest["keys_xor"] = _xor_key(str(manifest["keys_xor"]), key_payload)
    if manifest["row_count"] < 0:
        raise StorageIntegrityError("sqlite manifest row count went negative")


def _manifest_key(table_name: str) -> str:
    return f"manifest:{table_name}"


def _write_manifest(conn, meta_table: str, table_name: str, manifest: dict) -> None:
    payload = {
        "row_count": int(manifest["row_count"]),
        "keys_xor": str(manifest["keys_xor"]),
    }
    conn.execute(
        f"INSERT OR REPLACE INTO {meta_table} VALUES(?, ?)",
        (
            _manifest_key(table_name),
            json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
        ),
    )


def _read_manifest(conn, meta_table: str, table_name: str) -> dict:
    row = conn.execute(
        f"SELECT v FROM {meta_table} WHERE k=?", (_manifest_key(table_name),)
    ).fetchone()
    if not row:
        raise _DeltaUnavailable()
    payload = json.loads(row[0])
    return {
        "row_count": int(payload["row_count"]),
        "keys_xor": str(payload["keys_xor"]),
    }


def _maybe_read_manifest(conn, meta_table: str, table_name: str) -> Optional[dict]:
    row = conn.execute(
        f"SELECT v FROM {meta_table} WHERE k=?", (_manifest_key(table_name),)
    ).fetchone()
    if not row:
        return None
    payload = json.loads(row[0])
    return {
        "row_count": int(payload["row_count"]),
        "keys_xor": str(payload["keys_xor"]),
    }


def _assert_manifest(actual: dict, stored: dict, table_name: str) -> None:
    if int(actual["row_count"]) != int(stored["row_count"]):
        raise StorageIntegrityError(f"sqlite {table_name} row_count mismatch")
    if str(actual["keys_xor"]) != str(stored["keys_xor"]):
        raise StorageIntegrityError(f"sqlite {table_name} keys_xor mismatch")


def _content_key_payload(role, src, tgt, neg) -> list:
    return [role, src, tgt, bool(neg)]


def _semantic_record_key_payload(role, src, tgt, neg) -> list:
    return _content_key_payload(role, src, tgt, neg)


def _semantic_record_row_hash(role, src, tgt, neg, strength, win_count) -> str:
    return _canonical_checksum(
        [_semantic_record_key_payload(role, src, tgt, neg), strength, win_count]
    )


def _lineage_key_payload(role, src, tgt, neg, seq) -> list:
    return [_content_key_payload(role, src, tgt, neg), int(seq)]


def _lineage_row_hash(role, src, tgt, neg, seq, sentence_ref, slot_key, margin) -> str:
    return _canonical_checksum(
        [_lineage_key_payload(role, src, tgt, neg, seq), sentence_ref, slot_key, margin]
    )


def _frame_key_payload(idx) -> list:
    return [int(idx)]


def _frame_row_hash(idx, text, tokens) -> str:
    return _canonical_checksum([int(idx), text, list(tokens)])


def _recurrence_key_payload(role, src, tgt, neg, ref) -> list:
    return [_content_key_payload(role, src, tgt, neg), ref]


def _recurrence_row_hash(role, src, tgt, neg, ref) -> str:
    return _canonical_checksum(_recurrence_key_payload(role, src, tgt, neg, ref))


# --- type_store row hashes / key payloads (WALL-1d) ---
# key_payload = primary key (drives keys_xor: insert/delete/key-swap); row_hash =
# full row content (per-row recompute on load catches field tampering). Two
# layers: keys_xor is key-level only, content integrity rides on row_hash.
def _type_key_payload(type_id) -> list:
    return [type_id]


def _type_row_hash(type_id, surface, member_count, mean_sim, member_refs, centroid) -> str:
    return _canonical_checksum(
        [type_id, surface, member_count, mean_sim, list(member_refs), list(centroid)]
    )


def _occ_key_payload(occurrence_ref) -> list:
    return [occurrence_ref]


def _occ_row_hash(occurrence_ref, surface, sentence_index, sentence_text, context_tokens) -> str:
    return _canonical_checksum(
        [occurrence_ref, surface, sentence_index, sentence_text, list(context_tokens)]
    )


def _rel_key_payload(relation_id) -> list:
    return [relation_id]


def _rel_row_hash(relation_id, relation_type, source, target, strength, evidence) -> str:
    return _canonical_checksum(
        [relation_id, relation_type, source, target, strength, list(evidence)]
    )


def _semantic_checksum_rows(records: Dict[ContentKey, DepositionRecord]) -> list:
    rows = []
    for key in sorted(records):
        record = records[key]
        rows.append(
            [
                list(key[:3]) + [bool(key[3])],
                record.strength,
                record.win_count,
                [
                    [entry.sentence_ref, entry.slot_key, entry.margin]
                    for entry in record.lineage
                ],
            ]
        )
    return rows


def _stream_checksum_rows(texts, token_layers, recurrence_refs) -> Tuple[list, list]:
    item_rows = [
        {"text": text, "tokens": list(tokens)}
        for text, tokens in zip(texts, token_layers)
    ]
    recur_rows = [
        {"key": list(key[:3]) + [bool(key[3])], "refs": sorted(recurrence_refs[key])}
        for key in sorted(recurrence_refs)
    ]
    return item_rows, recur_rows


def _semantic_dirty_keys(dirty) -> Optional[set]:
    if dirty is None:
        return None
    if isinstance(dirty, dict):
        return set(dirty.get("semantic_keys", dirty.get("keys", ())))
    return set(dirty)


def _stream_dirty_parts(dirty) -> Optional[Tuple[set, set, dict, bool]]:
    if dirty is None:
        return None
    if isinstance(dirty, dict):
        frames = set(dirty.get("frame_indices", dirty.get("frames", ())))
        recurrence_refs = set(dirty.get("recurrence_refs", ()))
        frame_rows = {
            int(k): (v[0], tuple(v[1]))
            for k, v in dict(dirty.get("frame_rows", {})).items()
        }
        active_window = bool(dirty.get("active_window", False))
        return frames, recurrence_refs, frame_rows, active_window
    return set(), set(), {}, False


def _type_dirty_surfaces(dirty) -> Optional[set]:
    if dirty is None:
        return None
    if isinstance(dirty, dict):
        return set(dirty.get("surfaces", dirty.get("dirty_surfaces", ())))
    return set(dirty)


class _DeltaUnavailable(Exception):
    """Internal signal: this database needs a full checkpoint first."""


# ---------------------------------------------------------------------------
# JSON backend — delegates to the existing store.py JSON implementation.
# ---------------------------------------------------------------------------

class JsonBackend:
    kind = "json"

    def save_store(self, records, path, dirty=None):
        from weilan.memory import store
        return store._json_save_store(records, path)

    def load_store(self, path):
        from weilan.memory import store
        return store._json_load_store(path)

    def save_type_store(
        self, records, relations, occurrences_by_surface, path, dirty=None
    ):
        from weilan.memory import store
        return store._json_save_type_store(records, relations, occurrences_by_surface, path)

    def load_type_store(self, path):
        from weilan.memory import store
        return store._json_load_type_store(path)

    def save_stream_state(self, cursor, texts, token_layers, recurrence_refs, path, dirty=None):
        from weilan.memory import store
        return store._json_save_stream_state(cursor, texts, token_layers, recurrence_refs, path)

    def load_stream_state(self, path):
        from weilan.memory import store
        return store._json_load_stream_state(path)

    def iter_stream_frames(self, path):
        cursor, texts, token_layers, _ = self.load_stream_state(path)
        for idx, (text, tokens) in enumerate(zip(texts, token_layers)):
            yield idx, text, tokens

    def load_stream_frame(self, path, idx: int):
        _, texts, token_layers, _ = self.load_stream_state(path)
        if idx < 0 or idx >= len(texts):
            raise KeyError(f"stream frame not found: {idx}")
        return idx, texts[idx], token_layers[idx]

    def load_stream_window(self, path, start_idx: int):
        return tuple(
            frame for frame in self.iter_stream_frames(path)
            if frame[0] >= int(start_idx)
        )

    def load_stream_cursor_recurrence(self, path):
        cursor, _texts, _token_layers, recurrence_refs = self.load_stream_state(path)
        return cursor, recurrence_refs

    def load_stream_cursor(self, path):
        return self.load_stream_state(path)[0]

    def load_recurrence_refs(self, path, content_key):
        _cursor, _texts, _token_layers, recurrence_refs = self.load_stream_state(path)
        return set(recurrence_refs.get(content_key, set()))

    def recurrence_count(self, path, content_key) -> int:
        return len(self.load_recurrence_refs(path, content_key))

    def lineage_source_count(self, path, content_key) -> int:
        records = self.load_store(path)
        record = records.get(content_key)
        if record is None:
            return 0
        return len({entry.sentence_ref for entry in record.lineage})


# ---------------------------------------------------------------------------
# SQLite backend — single .db, relational main fields, deterministic reads.
# ---------------------------------------------------------------------------

class SqliteBackend:
    kind = "sqlite"

    def __init__(
        self,
        delta_enabled: bool = True,
        full_checksum_per_checkpoint: bool = False,
        type_row_diff_enabled: bool = False,
        type_row_diff_debug_equivalence: bool = False,
    ):
        self.delta_enabled = delta_enabled
        self.full_checksum_per_checkpoint = (
            full_checksum_per_checkpoint or not delta_enabled
        )
        self.type_row_diff_enabled = bool(type_row_diff_enabled)
        self.type_row_diff_debug_equivalence = bool(
            type_row_diff_debug_equivalence
        )
        self.last_write_stats: Dict[str, dict] = {}
        self.write_history: List[dict] = []

    def _record_stats(self, store_name: str, stats: dict) -> None:
        stats = dict(stats)
        stats["store"] = store_name
        self.last_write_stats[store_name] = stats
        self.write_history.append(stats)

    def _db(self, path) -> Path:
        return Path(path).parent / SQLITE_DB_NAME

    def _connect(self, path) -> sqlite3.Connection:
        db = self._db(path)
        db.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db))
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    # --- semantic ---------------------------------------------------------

    def _ensure_semantic_schema(self, conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS records(
              role TEXT, src TEXT, tgt TEXT, neg INTEGER,
              strength REAL, win_count INTEGER, row_hash TEXT,
              PRIMARY KEY(role, src, tgt, neg));
            CREATE TABLE IF NOT EXISTS lineage(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              role TEXT, src TEXT, tgt TEXT, neg INTEGER, seq INTEGER,
              sentence_ref TEXT, slot_key TEXT, margin REAL, row_hash TEXT);
            CREATE TABLE IF NOT EXISTS semantic_meta(k TEXT PRIMARY KEY, v TEXT);
            CREATE INDEX IF NOT EXISTS lineage_key
              ON lineage(role, src, tgt, neg, seq);
            """
        )
        _ensure_column(conn, "records", "row_hash", "TEXT")
        _ensure_column(conn, "lineage", "row_hash", "TEXT")

    def save_store(self, records: Dict[ContentKey, DepositionRecord], path, dirty=None):
        dirty_keys = _semantic_dirty_keys(dirty)
        if dirty_keys is not None and self.delta_enabled:
            try:
                return self._save_store_delta(records, path, dirty_keys)
            except Exception:
                return self._save_store_full(records, path, mode="fallback_full")
        mode = "full_disabled" if dirty_keys is not None else "full"
        return self._save_store_full(records, path, mode=mode)

    def _save_store_full(
        self, records: Dict[ContentKey, DepositionRecord], path, mode: str = "full"
    ):
        conn = self._connect(path)
        try:
            self._ensure_semantic_schema(conn)
            conn.execute("DELETE FROM records")
            conn.execute("DELETE FROM lineage")
            records_manifest = _manifest_empty()
            lineage_manifest = _manifest_empty()
            for key in sorted(records):
                record = records[key]
                role, src, tgt, neg = key[0], key[1], key[2], 1 if key[3] else 0
                conn.execute(
                    "INSERT OR REPLACE INTO records VALUES(?,?,?,?,?,?,?)",
                    (
                        role, src, tgt, neg, record.strength, record.win_count,
                        _semantic_record_row_hash(
                            role, src, tgt, neg, record.strength, record.win_count
                        ),
                    ),
                )
                _manifest_add(records_manifest, _semantic_record_key_payload(role, src, tgt, neg))
                for seq, entry in enumerate(record.lineage):
                    conn.execute(
                        "INSERT INTO lineage(role,src,tgt,neg,seq,sentence_ref,slot_key,margin,row_hash)"
                        " VALUES(?,?,?,?,?,?,?,?,?)",
                        (role, src, tgt, neg, seq, entry.sentence_ref,
                         entry.slot_key, entry.margin,
                         _lineage_row_hash(
                             role, src, tgt, neg, seq,
                             entry.sentence_ref, entry.slot_key, entry.margin,
                         )),
                    )
                    _manifest_add(
                        lineage_manifest, _lineage_key_payload(role, src, tgt, neg, seq)
                    )
            _write_manifest(conn, "semantic_meta", "records", records_manifest)
            _write_manifest(conn, "semantic_meta", "lineage", lineage_manifest)
            meta_upserts = 2
            if self.full_checksum_per_checkpoint:
                conn.execute(
                    "INSERT OR REPLACE INTO semantic_meta VALUES('checksum', ?)",
                    (_canonical_checksum(_semantic_checksum_rows(records)),),
                )
                meta_upserts += 1
            else:
                conn.execute("DELETE FROM semantic_meta WHERE k='checksum'")
            conn.commit()
            lineage_count = sum(len(record.lineage) for record in records.values())
            self._record_stats(
                "semantic",
                {
                    "mode": mode,
                    "record_upserts": len(records),
                    "lineage_inserts": lineage_count,
                    "lineage_deletes": "all",
                    "meta_upserts": meta_upserts,
                    "row_writes": len(records) + lineage_count + meta_upserts,
                    "historical_records": len(records),
                    "full_checksum_per_checkpoint": self.full_checksum_per_checkpoint,
                },
            )
        finally:
            conn.close()
        return self._db(path)

    def _save_store_delta(
        self, records: Dict[ContentKey, DepositionRecord], path, dirty_keys: set
    ):
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "records"):
                raise _DeltaUnavailable()
            self._ensure_semantic_schema(conn)
            records_manifest = _read_manifest(conn, "semantic_meta", "records")
            lineage_manifest = _read_manifest(conn, "semantic_meta", "lineage")
            record_upserts = 0
            lineage_inserts = 0
            lineage_deletes = 0
            for key in sorted(dirty_keys):
                role, src, tgt, neg = key[0], key[1], key[2], 1 if key[3] else 0
                record = records.get(key)
                if record is None:
                    existed = conn.execute(
                        "SELECT 1 FROM records WHERE role=? AND src=? AND tgt=? AND neg=?",
                        (role, src, tgt, neg),
                    ).fetchone()
                    if existed:
                        _manifest_remove(
                            records_manifest,
                            _semantic_record_key_payload(role, src, tgt, neg),
                        )
                    lineage_rows = conn.execute(
                        "SELECT seq FROM lineage"
                        " WHERE role=? AND src=? AND tgt=? AND neg=?",
                        (role, src, tgt, neg),
                    ).fetchall()
                    for (seq,) in lineage_rows:
                        _manifest_remove(
                            lineage_manifest,
                            _lineage_key_payload(role, src, tgt, neg, seq),
                        )
                    conn.execute(
                        "DELETE FROM records WHERE role=? AND src=? AND tgt=? AND neg=?",
                        (role, src, tgt, neg),
                    )
                    conn.execute(
                        "DELETE FROM lineage WHERE role=? AND src=? AND tgt=? AND neg=?",
                        (role, src, tgt, neg),
                    )
                    record_upserts += 1
                    lineage_deletes += len(lineage_rows)
                    continue
                existed = conn.execute(
                    "SELECT 1 FROM records WHERE role=? AND src=? AND tgt=? AND neg=?",
                    (role, src, tgt, neg),
                ).fetchone()
                if not existed:
                    _manifest_add(
                        records_manifest,
                        _semantic_record_key_payload(role, src, tgt, neg),
                    )
                conn.execute(
                    "INSERT OR REPLACE INTO records VALUES(?,?,?,?,?,?,?)",
                    (
                        role, src, tgt, neg, record.strength, record.win_count,
                        _semantic_record_row_hash(
                            role, src, tgt, neg, record.strength, record.win_count
                        ),
                    ),
                )
                record_upserts += 1
                row = conn.execute(
                    "SELECT COALESCE(MAX(seq) + 1, 0) FROM lineage"
                    " WHERE role=? AND src=? AND tgt=? AND neg=?",
                    (role, src, tgt, neg),
                ).fetchone()
                existing_count = int(row[0]) if row else 0
                if existing_count > len(record.lineage):
                    existing_rows = conn.execute(
                        "SELECT seq FROM lineage"
                        " WHERE role=? AND src=? AND tgt=? AND neg=?",
                        (role, src, tgt, neg),
                    ).fetchall()
                    for (seq,) in existing_rows:
                        _manifest_remove(
                            lineage_manifest,
                            _lineage_key_payload(role, src, tgt, neg, seq),
                        )
                    conn.execute(
                        "DELETE FROM lineage WHERE role=? AND src=? AND tgt=? AND neg=?",
                        (role, src, tgt, neg),
                    )
                    existing_count = 0
                    lineage_deletes += len(existing_rows)
                for seq, entry in enumerate(record.lineage[existing_count:], existing_count):
                    conn.execute(
                        "INSERT INTO lineage(role,src,tgt,neg,seq,sentence_ref,slot_key,margin,row_hash)"
                        " VALUES(?,?,?,?,?,?,?,?,?)",
                        (role, src, tgt, neg, seq, entry.sentence_ref,
                         entry.slot_key, entry.margin,
                         _lineage_row_hash(
                             role, src, tgt, neg, seq,
                             entry.sentence_ref, entry.slot_key, entry.margin,
                         )),
                    )
                    _manifest_add(
                        lineage_manifest,
                        _lineage_key_payload(role, src, tgt, neg, seq),
                    )
                    lineage_inserts += 1
            _write_manifest(conn, "semantic_meta", "records", records_manifest)
            _write_manifest(conn, "semantic_meta", "lineage", lineage_manifest)
            meta_upserts = 2
            if self.full_checksum_per_checkpoint:
                conn.execute(
                    "INSERT OR REPLACE INTO semantic_meta VALUES('checksum', ?)",
                    (_canonical_checksum(_semantic_checksum_rows(records)),),
                )
                meta_upserts += 1
            else:
                conn.execute("DELETE FROM semantic_meta WHERE k='checksum'")
            conn.commit()
            self._record_stats(
                "semantic",
                {
                    "mode": "delta",
                    "record_upserts": record_upserts,
                    "lineage_inserts": lineage_inserts,
                    "lineage_deletes": lineage_deletes,
                    "meta_upserts": meta_upserts,
                    "row_writes": record_upserts + lineage_inserts + lineage_deletes + meta_upserts,
                    "dirty_keys": len(dirty_keys),
                    "historical_records": len(records),
                    "full_checksum_per_checkpoint": self.full_checksum_per_checkpoint,
                },
            )
        finally:
            conn.close()
        return self._db(path)

    def load_store(self, path) -> Dict[ContentKey, DepositionRecord]:
        db = self._db(path)
        if not db.exists():
            return {}
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "records"):
                return {}
            self._ensure_semantic_schema(conn)
            records_stored_manifest = _maybe_read_manifest(conn, "semantic_meta", "records")
            lineage_stored_manifest = _maybe_read_manifest(conn, "semantic_meta", "lineage")
            has_manifest = (
                records_stored_manifest is not None and lineage_stored_manifest is not None
            )
            records_manifest = _manifest_empty()
            lineage_manifest = _manifest_empty()
            lineage: Dict[tuple, List[LineageEntry]] = {}
            for role, src, tgt, neg, seq, sref, slot, margin, row_hash in conn.execute(
                "SELECT role,src,tgt,neg,seq,sentence_ref,slot_key,margin,row_hash"
                " FROM lineage ORDER BY role,src,tgt,neg,seq"
            ):
                key_payload = _lineage_key_payload(role, src, tgt, neg, seq)
                expected_hash = _lineage_row_hash(
                    role, src, tgt, neg, seq, sref, slot, margin
                )
                if has_manifest and row_hash != expected_hash:
                    raise StorageIntegrityError("sqlite lineage row_hash mismatch")
                _manifest_add(lineage_manifest, key_payload)
                lineage.setdefault((role, src, tgt, neg), []).append(
                    LineageEntry(sentence_ref=sref, slot_key=slot, margin=margin)
                )
            records: Dict[ContentKey, DepositionRecord] = {}
            checks = []
            for role, src, tgt, neg, strength, win_count, row_hash in conn.execute(
                "SELECT role,src,tgt,neg,strength,win_count,row_hash FROM records"
                " ORDER BY role,src,tgt,neg"
            ):
                key: ContentKey = (role, src, tgt, bool(neg))
                expected_hash = _semantic_record_row_hash(
                    role, src, tgt, neg, strength, win_count
                )
                if has_manifest and row_hash != expected_hash:
                    raise StorageIntegrityError("sqlite semantic row_hash mismatch")
                _manifest_add(
                    records_manifest, _semantic_record_key_payload(role, src, tgt, neg)
                )
                entries = tuple(lineage.get((role, src, tgt, neg), ()))
                records[key] = DepositionRecord(
                    record_id=record_id_for(key), content_key=key,
                    strength=strength, win_count=win_count, lineage=entries,
                )
                checks.append([list(key[:3]) + [bool(key[3])], strength, win_count,
                               [[e.sentence_ref, e.slot_key, e.margin] for e in entries]])
            if has_manifest:
                _assert_manifest(records_manifest, records_stored_manifest, "records")
                _assert_manifest(lineage_manifest, lineage_stored_manifest, "lineage")
                return records
            stored = conn.execute(
                "SELECT v FROM semantic_meta WHERE k='checksum'"
            ).fetchone()
            if stored and stored[0] != _canonical_checksum(checks):
                raise StorageIntegrityError("sqlite semantic checksum mismatch")
            return records
        finally:
            conn.close()

    # --- type -------------------------------------------------------------

    def _ensure_type_schema(self, conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS types(
              type_id TEXT PRIMARY KEY, surface TEXT, member_count INTEGER,
              mean_internal_similarity REAL, member_refs TEXT, centroid TEXT);
            CREATE TABLE IF NOT EXISTS occurrences(
              occurrence_ref TEXT PRIMARY KEY, surface TEXT,
              sentence_index INTEGER, sentence_text TEXT, context_tokens TEXT);
            CREATE TABLE IF NOT EXISTS relations(
              relation_id TEXT PRIMARY KEY, relation_type TEXT,
              source_object_id TEXT, target_object_id TEXT,
              strength REAL, evidence TEXT);
            CREATE TABLE IF NOT EXISTS type_meta(k TEXT PRIMARY KEY, v TEXT);
            CREATE INDEX IF NOT EXISTS types_surface ON types(surface);
            CREATE INDEX IF NOT EXISTS occ_surface ON occurrences(surface);
            CREATE INDEX IF NOT EXISTS relations_source
              ON relations(source_object_id);
            CREATE INDEX IF NOT EXISTS relations_target
              ON relations(target_object_id);
            """
        )
        _ensure_column(conn, "types", "row_hash", "TEXT")
        _ensure_column(conn, "occurrences", "row_hash", "TEXT")
        _ensure_column(conn, "relations", "row_hash", "TEXT")

    def save_type_store(
        self, records, relations, occurrences_by_surface, path, dirty=None
    ):
        dirty_surfaces = _type_dirty_surfaces(dirty)
        if dirty_surfaces is not None and self.delta_enabled:
            if not dirty_surfaces:
                self._record_stats(
                    "type",
                    {
                        "mode": "delta",
                        "dirty_surfaces": 0,
                        "type_upserts": 0,
                        "type_deletes": 0,
                        "relation_upserts": 0,
                        "relation_deletes": 0,
                        "occurrence_upserts": 0,
                        "occurrence_deletes": 0,
                        "meta_upserts": 0,
                        "row_writes": 0,
                    },
                )
                return self._db(path)
            try:
                return self._save_type_store_delta(
                    records,
                    relations,
                    occurrences_by_surface,
                    path,
                    dirty_surfaces,
                )
            except _DeltaUnavailable:
                return self._save_type_store_full(
                    records,
                    relations,
                    occurrences_by_surface,
                    path,
                    mode="fallback_full",
                )
        mode = "full_disabled" if dirty_surfaces is not None else "full"
        return self._save_type_store_full(
            records,
            relations,
            occurrences_by_surface,
            path,
            mode=mode,
        )

    def _save_type_store_full(
        self,
        records,
        relations,
        occurrences_by_surface,
        path,
        mode: str = "full",
    ):
        flat_occ = sorted(
            (occ for members in occurrences_by_surface.values() for occ in members),
            key=lambda occ: occ.occurrence_ref,
        )
        conn = self._connect(path)
        try:
            self._ensure_type_schema(conn)
            type_deletes = int(
                conn.execute("SELECT COUNT(*) FROM types").fetchone()[0]
            )
            occurrence_deletes = int(
                conn.execute("SELECT COUNT(*) FROM occurrences").fetchone()[0]
            )
            relation_deletes = int(
                conn.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
            )
            for t in ("types", "occurrences", "relations"):
                conn.execute(f"DELETE FROM {t}")
            tps, rels, occs = [], [], []
            types_manifest = _manifest_empty()
            rel_manifest = _manifest_empty()
            occ_manifest = _manifest_empty()
            for r in sorted(records, key=lambda r: r.type_id):
                conn.execute(
                    "INSERT OR REPLACE INTO types VALUES(?,?,?,?,?,?,?)",
                    (r.type_id, r.surface, r.member_count, r.mean_internal_similarity,
                     json.dumps(list(r.member_refs), ensure_ascii=False),
                     json.dumps(list(r.centroid), ensure_ascii=False),
                     _type_row_hash(r.type_id, r.surface, r.member_count,
                                    r.mean_internal_similarity, r.member_refs, r.centroid)),
                )
                _manifest_add(types_manifest, _type_key_payload(r.type_id))
                tps.append({"type_id": r.type_id, "surface": r.surface,
                            "member_refs": list(r.member_refs),
                            "member_count": r.member_count,
                            "mean_internal_similarity": r.mean_internal_similarity,
                            "centroid": list(r.centroid)})
            for rel in sorted(relations, key=lambda rel: rel.relation_id):
                conn.execute(
                    "INSERT OR REPLACE INTO relations VALUES(?,?,?,?,?,?,?)",
                    (rel.relation_id, rel.relation_type, rel.source_object_id,
                     rel.target_object_id, rel.strength,
                     json.dumps(list(rel.evidence), ensure_ascii=False),
                     _rel_row_hash(rel.relation_id, rel.relation_type, rel.source_object_id,
                                   rel.target_object_id, rel.strength, rel.evidence)),
                )
                _manifest_add(rel_manifest, _rel_key_payload(rel.relation_id))
                rels.append({"relation_id": rel.relation_id,
                             "relation_type": rel.relation_type,
                             "source_object_id": rel.source_object_id,
                             "target_object_id": rel.target_object_id,
                             "strength": rel.strength, "evidence": list(rel.evidence)})
            for occ in flat_occ:
                conn.execute(
                    "INSERT OR REPLACE INTO occurrences VALUES(?,?,?,?,?,?)",
                    (occ.occurrence_ref, occ.surface, occ.sentence_index,
                     occ.sentence_text, json.dumps(list(occ.context_tokens), ensure_ascii=False),
                     _occ_row_hash(occ.occurrence_ref, occ.surface, occ.sentence_index,
                                   occ.sentence_text, occ.context_tokens)),
                )
                _manifest_add(occ_manifest, _occ_key_payload(occ.occurrence_ref))
                occs.append({"occurrence_ref": occ.occurrence_ref, "surface": occ.surface,
                             "sentence_index": occ.sentence_index,
                             "sentence_text": occ.sentence_text,
                             "context_tokens": list(occ.context_tokens)})
            _write_manifest(conn, "type_meta", "types", types_manifest)
            _write_manifest(conn, "type_meta", "relations", rel_manifest)
            _write_manifest(conn, "type_meta", "occurrences", occ_manifest)
            if self.full_checksum_per_checkpoint:
                conn.execute("INSERT OR REPLACE INTO type_meta VALUES('checksum', ?)",
                             (_canonical_checksum(tps + rels + occs),))
            else:
                conn.execute("DELETE FROM type_meta WHERE k='checksum'")
            conn.commit()
            self._record_stats(
                "type",
                {
                    "mode": mode,
                    "type_upserts": len(records),
                    "type_deletes": type_deletes,
                    "relation_upserts": len(relations),
                    "relation_deletes": relation_deletes,
                    "occurrence_upserts": len(flat_occ),
                    "occurrence_deletes": occurrence_deletes,
                    "meta_upserts": 1,
                    "row_writes": (
                        len(records)
                        + type_deletes
                        + len(relations)
                        + relation_deletes
                        + len(flat_occ)
                        + occurrence_deletes
                        + 1
                    ),
                },
            )
        finally:
            conn.close()
        return self._db(path)

    def _save_type_store_delta(
        self,
        records,
        relations,
        occurrences_by_surface,
        path,
        dirty_surfaces: set,
    ):
        if self.type_row_diff_enabled:
            return self._save_type_store_row_diff(
                records,
                relations,
                occurrences_by_surface,
                path,
                dirty_surfaces,
            )
        return self._save_type_store_surface_rewrite(
            records,
            relations,
            occurrences_by_surface,
            path,
            dirty_surfaces,
        )

    def _read_type_manifests_for_delta(
        self, conn: sqlite3.Connection
    ) -> Dict[str, dict]:
        manifests = {
            table: _maybe_read_manifest(conn, "type_meta", table)
            for table in ("types", "occurrences", "relations")
        }
        present = [value is not None for value in manifests.values()]
        if not any(present):
            raise _DeltaUnavailable()
        if not all(present):
            raise StorageIntegrityError(
                "sqlite type store has partial manifests: "
                "delta write refuses an incomplete integrity ledger"
            )
        return manifests

    @staticmethod
    def _type_row_diff_counts(old_rows: dict, new_rows: dict) -> Tuple[dict, dict]:
        operations = {"skip": [], "upsert": [], "insert": [], "delete": []}
        for key in sorted(old_rows.keys() | new_rows.keys()):
            old = old_rows.get(key)
            new = new_rows.get(key)
            if old is None:
                operations["insert"].append(key)
            elif new is None:
                operations["delete"].append(key)
            elif old[-1] == new[-1]:
                operations["skip"].append(key)
            else:
                operations["upsert"].append(key)
        current = len(old_rows) + len(new_rows)
        actual = (
            len(operations["upsert"])
            + len(operations["insert"])
            + len(operations["delete"])
        )
        counts = {
            "old_rows": len(old_rows),
            "new_rows": len(new_rows),
            "skip": len(operations["skip"]),
            "upsert": len(operations["upsert"]),
            "insert": len(operations["insert"]),
            "delete": len(operations["delete"]),
            "current_dirty_surface_write_rows": current,
            "row_level_actual_write_rows": actual,
            "write_reduction_ratio": (
                (current - actual) / current if current else 0.0
            ),
        }
        return counts, operations

    @staticmethod
    def _type_checksum_payload(records, relations, occurrences_by_surface) -> list:
        all_occurrences = sorted(
            (
                occurrence
                for members in occurrences_by_surface.values()
                for occurrence in members
            ),
            key=lambda occurrence: occurrence.occurrence_ref,
        )
        type_payload = [
            {
                "type_id": record.type_id,
                "surface": record.surface,
                "member_refs": list(record.member_refs),
                "member_count": record.member_count,
                "mean_internal_similarity": record.mean_internal_similarity,
                "centroid": list(record.centroid),
            }
            for record in sorted(records, key=lambda record: record.type_id)
        ]
        relation_payload = [
            {
                "relation_id": relation.relation_id,
                "relation_type": relation.relation_type,
                "source_object_id": relation.source_object_id,
                "target_object_id": relation.target_object_id,
                "strength": relation.strength,
                "evidence": list(relation.evidence),
            }
            for relation in sorted(relations, key=lambda relation: relation.relation_id)
        ]
        occurrence_payload = [
            {
                "occurrence_ref": occurrence.occurrence_ref,
                "surface": occurrence.surface,
                "sentence_index": occurrence.sentence_index,
                "sentence_text": occurrence.sentence_text,
                "context_tokens": list(occurrence.context_tokens),
            }
            for occurrence in all_occurrences
        ]
        return type_payload + relation_payload + occurrence_payload

    def _read_type_row_diff_old(
        self, conn: sqlite3.Connection, dirty_surfaces: set
    ) -> Dict[str, dict]:
        surfaces = tuple(sorted(dirty_surfaces))
        placeholders = ",".join("?" for _ in surfaces)
        old = {"types": {}, "occurrences": {}, "relations": {}}
        for row in conn.execute(
            "SELECT type_id,surface,member_count,mean_internal_similarity,"
            "member_refs,centroid,row_hash FROM types "
            f"WHERE surface IN ({placeholders})",
            surfaces,
        ):
            type_id, surface, count, mean_sim, refs, centroid, stored_hash = row
            refs_value = json.loads(refs)
            centroid_value = json.loads(centroid) if centroid else []
            expected = _type_row_hash(
                type_id, surface, count, mean_sim, refs_value, centroid_value
            )
            if stored_hash != expected:
                raise StorageIntegrityError("sqlite types row_hash mismatch")
            old["types"][type_id] = row
        for row in conn.execute(
            "SELECT occurrence_ref,surface,sentence_index,sentence_text,"
            "context_tokens,row_hash FROM occurrences "
            f"WHERE surface IN ({placeholders})",
            surfaces,
        ):
            occurrence_ref, surface, sidx, text, tokens, stored_hash = row
            tokens_value = json.loads(tokens)
            expected = _occ_row_hash(
                occurrence_ref, surface, sidx, text, tokens_value
            )
            if stored_hash != expected:
                raise StorageIntegrityError("sqlite occurrences row_hash mismatch")
            old["occurrences"][occurrence_ref] = row
        old_type_ids = tuple(sorted(old["types"]))
        if old_type_ids:
            type_placeholders = ",".join("?" for _ in old_type_ids)
            relation_rows = conn.execute(
                "SELECT relation_id,relation_type,source_object_id,"
                "target_object_id,strength,evidence,row_hash FROM relations "
                f"WHERE target_object_id IN ({type_placeholders})",
                old_type_ids,
            )
            for row in relation_rows:
                rid, rtype, source, target, strength, evidence, stored_hash = row
                evidence_value = json.loads(evidence)
                expected = _rel_row_hash(
                    rid, rtype, source, target, strength, evidence_value
                )
                if stored_hash != expected:
                    raise StorageIntegrityError("sqlite relations row_hash mismatch")
                old["relations"][rid] = row
        return old

    @staticmethod
    def _build_type_row_diff_new(
        records, relations, occurrences_by_surface, dirty_surfaces: set
    ) -> Dict[str, dict]:
        new = {"types": {}, "occurrences": {}, "relations": {}}
        for record in sorted(records, key=lambda item: item.type_id):
            if record.surface not in dirty_surfaces:
                continue
            row_hash = _type_row_hash(
                record.type_id,
                record.surface,
                record.member_count,
                record.mean_internal_similarity,
                record.member_refs,
                record.centroid,
            )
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
                occurrences_by_surface.get(surface, ()),
                key=lambda item: item.occurrence_ref,
            ):
                row_hash = _occ_row_hash(
                    occurrence.occurrence_ref,
                    occurrence.surface,
                    occurrence.sentence_index,
                    occurrence.sentence_text,
                    occurrence.context_tokens,
                )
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
        for relation in sorted(relations, key=lambda item: item.relation_id):
            if relation.target_object_id not in new_type_ids:
                continue
            row_hash = _rel_row_hash(
                relation.relation_id,
                relation.relation_type,
                relation.source_object_id,
                relation.target_object_id,
                relation.strength,
                relation.evidence,
            )
            new["relations"][relation.relation_id] = (
                relation.relation_id,
                relation.relation_type,
                relation.source_object_id,
                relation.target_object_id,
                relation.strength,
                json.dumps(list(relation.evidence), ensure_ascii=False),
                row_hash,
            )
        return new

    def _assert_type_row_diff_equivalence(
        self,
        conn: sqlite3.Connection,
        dirty_surfaces: set,
        expected: Dict[str, dict],
    ) -> None:
        actual = self._read_type_row_diff_old(conn, dirty_surfaces)
        for table in ("types", "occurrences", "relations"):
            actual_hashes = {
                key: row[-1] for key, row in actual[table].items()
            }
            expected_hashes = {
                key: row[-1] for key, row in expected[table].items()
            }
            if actual_hashes != expected_hashes:
                raise StorageIntegrityError(
                    f"sqlite {table} row-diff debug equivalence mismatch"
                )

    def _save_type_store_row_diff(
        self,
        records,
        relations,
        occurrences_by_surface,
        path,
        dirty_surfaces: set,
    ):
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "types"):
                raise _DeltaUnavailable()
            self._ensure_type_schema(conn)
            conn.execute("BEGIN IMMEDIATE")
            manifests = self._read_type_manifests_for_delta(conn)
            old = self._read_type_row_diff_old(conn, dirty_surfaces)
            new = self._build_type_row_diff_new(
                records, relations, occurrences_by_surface, dirty_surfaces
            )
            counts = {}
            operations = {}
            for table in ("types", "occurrences", "relations"):
                counts[table], operations[table] = self._type_row_diff_counts(
                    old[table], new[table]
                )

            key_payloads = {
                "types": _type_key_payload,
                "occurrences": _occ_key_payload,
                "relations": _rel_key_payload,
            }
            for table in ("types", "occurrences", "relations"):
                manifest = manifests[table]
                for key in operations[table]["delete"]:
                    _manifest_remove(manifest, key_payloads[table](key))
                for key in operations[table]["upsert"]:
                    _manifest_remove(manifest, key_payloads[table](key))
                    _manifest_add(manifest, key_payloads[table](key))
                for key in operations[table]["insert"]:
                    _manifest_add(manifest, key_payloads[table](key))

            conn.executemany(
                "DELETE FROM relations WHERE relation_id=?",
                ((key,) for key in operations["relations"]["delete"]),
            )
            conn.executemany(
                "DELETE FROM types WHERE type_id=?",
                ((key,) for key in operations["types"]["delete"]),
            )
            conn.executemany(
                "DELETE FROM occurrences WHERE occurrence_ref=?",
                ((key,) for key in operations["occurrences"]["delete"]),
            )

            type_write_keys = sorted(
                operations["types"]["upsert"] + operations["types"]["insert"]
            )
            occurrence_write_keys = sorted(
                operations["occurrences"]["upsert"]
                + operations["occurrences"]["insert"]
            )
            relation_write_keys = sorted(
                operations["relations"]["upsert"]
                + operations["relations"]["insert"]
            )
            conn.executemany(
                "INSERT INTO types(type_id,surface,member_count,"
                "mean_internal_similarity,member_refs,centroid,row_hash)"
                " VALUES(?,?,?,?,?,?,?)"
                " ON CONFLICT(type_id) DO UPDATE SET"
                " surface=excluded.surface,"
                " member_count=excluded.member_count,"
                " mean_internal_similarity=excluded.mean_internal_similarity,"
                " member_refs=excluded.member_refs,"
                " centroid=excluded.centroid,"
                " row_hash=excluded.row_hash",
                (new["types"][key] for key in type_write_keys),
            )
            conn.executemany(
                "INSERT INTO occurrences(occurrence_ref,surface,sentence_index,"
                "sentence_text,context_tokens,row_hash) VALUES(?,?,?,?,?,?)"
                " ON CONFLICT(occurrence_ref) DO UPDATE SET"
                " surface=excluded.surface,"
                " sentence_index=excluded.sentence_index,"
                " sentence_text=excluded.sentence_text,"
                " context_tokens=excluded.context_tokens,"
                " row_hash=excluded.row_hash",
                (new["occurrences"][key] for key in occurrence_write_keys),
            )
            conn.executemany(
                "INSERT INTO relations(relation_id,relation_type,"
                "source_object_id,target_object_id,strength,evidence,row_hash)"
                " VALUES(?,?,?,?,?,?,?)"
                " ON CONFLICT(relation_id) DO UPDATE SET"
                " relation_type=excluded.relation_type,"
                " source_object_id=excluded.source_object_id,"
                " target_object_id=excluded.target_object_id,"
                " strength=excluded.strength,"
                " evidence=excluded.evidence,"
                " row_hash=excluded.row_hash",
                (new["relations"][key] for key in relation_write_keys),
            )

            for table in ("types", "relations", "occurrences"):
                _write_manifest(conn, "type_meta", table, manifests[table])
            if self.full_checksum_per_checkpoint:
                conn.execute(
                    "INSERT OR REPLACE INTO type_meta VALUES('checksum', ?)",
                    (
                        _canonical_checksum(
                            self._type_checksum_payload(
                                records, relations, occurrences_by_surface
                            )
                        ),
                    ),
                )
            else:
                conn.execute("DELETE FROM type_meta WHERE k='checksum'")
            if self.type_row_diff_debug_equivalence:
                self._assert_type_row_diff_equivalence(
                    conn, dirty_surfaces, new
                )
            conn.commit()
            meta_upserts = 3 + (1 if self.full_checksum_per_checkpoint else 0)
            actual_rows = sum(
                counts[table]["row_level_actual_write_rows"]
                for table in ("types", "occurrences", "relations")
            )
            self._record_stats(
                "type",
                {
                    "mode": "delta",
                    "delta_strategy": "row_diff",
                    "dirty_surfaces": len(dirty_surfaces),
                    "tables": counts,
                    "type_upserts": counts["types"]["upsert"]
                    + counts["types"]["insert"],
                    "type_deletes": counts["types"]["delete"],
                    "relation_upserts": counts["relations"]["upsert"]
                    + counts["relations"]["insert"],
                    "relation_deletes": counts["relations"]["delete"],
                    "occurrence_upserts": counts["occurrences"]["upsert"]
                    + counts["occurrences"]["insert"],
                    "occurrence_deletes": counts["occurrences"]["delete"],
                    "current_dirty_surface_write_rows": sum(
                        counts[table]["current_dirty_surface_write_rows"]
                        for table in ("types", "occurrences", "relations")
                    ),
                    "row_level_actual_write_rows": actual_rows,
                    "meta_upserts": meta_upserts,
                    "row_writes": actual_rows + meta_upserts,
                    "mutation_fingerprint": {
                        table: {
                            name: list(operations[table][name])
                            for name in ("upsert", "insert", "delete")
                        }
                        for table in ("types", "occurrences", "relations")
                    },
                },
            )
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
        return self._db(path)

    def _save_type_store_surface_rewrite(
        self,
        records,
        relations,
        occurrences_by_surface,
        path,
        dirty_surfaces: set,
    ):
        flat_occ = sorted(
            (
                occ
                for surface, members in occurrences_by_surface.items()
                if surface in dirty_surfaces
                for occ in members
            ),
            key=lambda occ: occ.occurrence_ref,
        )
        dirty_records = sorted(
            (record for record in records if record.surface in dirty_surfaces),
            key=lambda record: record.type_id,
        )
        dirty_type_ids = {record.type_id for record in dirty_records}
        dirty_relations = sorted(
            (
                relation
                for relation in relations
                if relation.target_object_id in dirty_type_ids
            ),
            key=lambda relation: relation.relation_id,
        )

        conn = self._connect(path)
        try:
            if not _table_exists(conn, "types"):
                raise _DeltaUnavailable()
            self._ensure_type_schema(conn)
            conn.execute("BEGIN IMMEDIATE")
            # WALL-1d: incremental manifests (raises _DeltaUnavailable on a
            # pre-1d store with no manifest -> save_type_store falls back to full,
            # which rebuilds them). keys_xor is key-level; content rides on row_hash.
            manifests = self._read_type_manifests_for_delta(conn)
            types_manifest = manifests["types"]
            occ_manifest = manifests["occurrences"]
            rel_manifest = manifests["relations"]

            conn.execute(
                "CREATE TEMP TABLE dirty_type_surfaces("
                "surface TEXT PRIMARY KEY) WITHOUT ROWID"
            )
            conn.executemany(
                "INSERT INTO dirty_type_surfaces VALUES(?)",
                ((surface,) for surface in sorted(dirty_surfaces)),
            )
            conn.execute(
                "CREATE TEMP TABLE dirty_old_occurrences("
                "occurrence_ref TEXT PRIMARY KEY) WITHOUT ROWID"
            )
            conn.execute(
                "INSERT INTO dirty_old_occurrences"
                " SELECT occurrence_ref FROM occurrences"
                " WHERE surface IN (SELECT surface FROM dirty_type_surfaces)"
            )
            conn.execute(
                "CREATE TEMP TABLE dirty_old_types("
                "type_id TEXT PRIMARY KEY) WITHOUT ROWID"
            )
            conn.execute(
                "INSERT INTO dirty_old_types"
                " SELECT type_id FROM types"
                " WHERE surface IN (SELECT surface FROM dirty_type_surfaces)"
            )
            conn.execute(
                "CREATE TEMP TABLE dirty_old_relations("
                "relation_id TEXT PRIMARY KEY) WITHOUT ROWID"
            )
            conn.execute(
                "INSERT INTO dirty_old_relations"
                " SELECT relation_id FROM relations"
                " WHERE target_object_id IN"
                " (SELECT type_id FROM dirty_old_types)"
            )
            type_deletes = int(
                conn.execute("SELECT COUNT(*) FROM dirty_old_types").fetchone()[0]
            )
            occurrence_deletes = int(
                conn.execute(
                    "SELECT COUNT(*) FROM dirty_old_occurrences"
                ).fetchone()[0]
            )
            relation_deletes = int(
                conn.execute("SELECT COUNT(*) FROM dirty_old_relations").fetchone()[0]
            )
            for (old_type_id,) in conn.execute("SELECT type_id FROM dirty_old_types"):
                _manifest_remove(types_manifest, _type_key_payload(old_type_id))
            for (old_ref,) in conn.execute(
                "SELECT occurrence_ref FROM dirty_old_occurrences"
            ):
                _manifest_remove(occ_manifest, _occ_key_payload(old_ref))
            for (old_rel_id,) in conn.execute(
                "SELECT relation_id FROM dirty_old_relations"
            ):
                _manifest_remove(rel_manifest, _rel_key_payload(old_rel_id))
            conn.execute(
                "DELETE FROM relations"
                " WHERE relation_id IN (SELECT relation_id FROM dirty_old_relations)"
            )
            conn.execute(
                "DELETE FROM types"
                " WHERE type_id IN (SELECT type_id FROM dirty_old_types)"
            )
            conn.execute(
                "DELETE FROM occurrences"
                " WHERE occurrence_ref IN"
                " (SELECT occurrence_ref FROM dirty_old_occurrences)"
            )

            for record in dirty_records:
                conn.execute(
                    "INSERT OR REPLACE INTO types VALUES(?,?,?,?,?,?,?)",
                    (
                        record.type_id,
                        record.surface,
                        record.member_count,
                        record.mean_internal_similarity,
                        json.dumps(list(record.member_refs), ensure_ascii=False),
                        json.dumps(list(record.centroid), ensure_ascii=False),
                        _type_row_hash(record.type_id, record.surface, record.member_count,
                                       record.mean_internal_similarity, record.member_refs,
                                       record.centroid),
                    ),
                )
                _manifest_add(types_manifest, _type_key_payload(record.type_id))
            for relation in dirty_relations:
                conn.execute(
                    "INSERT OR REPLACE INTO relations VALUES(?,?,?,?,?,?,?)",
                    (
                        relation.relation_id,
                        relation.relation_type,
                        relation.source_object_id,
                        relation.target_object_id,
                        relation.strength,
                        json.dumps(list(relation.evidence), ensure_ascii=False),
                        _rel_row_hash(relation.relation_id, relation.relation_type,
                                      relation.source_object_id, relation.target_object_id,
                                      relation.strength, relation.evidence),
                    ),
                )
                _manifest_add(rel_manifest, _rel_key_payload(relation.relation_id))
            for occurrence in flat_occ:
                conn.execute(
                    "INSERT OR REPLACE INTO occurrences VALUES(?,?,?,?,?,?)",
                    (
                        occurrence.occurrence_ref,
                        occurrence.surface,
                        occurrence.sentence_index,
                        occurrence.sentence_text,
                        json.dumps(
                            list(occurrence.context_tokens), ensure_ascii=False
                        ),
                        _occ_row_hash(occurrence.occurrence_ref, occurrence.surface,
                                      occurrence.sentence_index, occurrence.sentence_text,
                                      occurrence.context_tokens),
                    ),
                )
                _manifest_add(occ_manifest, _occ_key_payload(occurrence.occurrence_ref))

            _write_manifest(conn, "type_meta", "types", types_manifest)
            _write_manifest(conn, "type_meta", "relations", rel_manifest)
            _write_manifest(conn, "type_meta", "occurrences", occ_manifest)
            if self.full_checksum_per_checkpoint:
                #退路全量 checksum: 仅此模式才付 O(全量) payload 代价。默认 manifest
                # 模式跳过这段 —— 这正是 WALL-1d 砍掉的 O(全量)/recluster checksum 墙。
                all_occurrences = sorted(
                    (
                        occurrence
                        for members in occurrences_by_surface.values()
                        for occurrence in members
                    ),
                    key=lambda occurrence: occurrence.occurrence_ref,
                )
                type_payload = [
                    {
                        "type_id": record.type_id,
                        "surface": record.surface,
                        "member_refs": list(record.member_refs),
                        "member_count": record.member_count,
                        "mean_internal_similarity": record.mean_internal_similarity,
                        "centroid": list(record.centroid),
                    }
                    for record in sorted(records, key=lambda record: record.type_id)
                ]
                relation_payload = [
                    {
                        "relation_id": relation.relation_id,
                        "relation_type": relation.relation_type,
                        "source_object_id": relation.source_object_id,
                        "target_object_id": relation.target_object_id,
                        "strength": relation.strength,
                        "evidence": list(relation.evidence),
                    }
                    for relation in sorted(
                        relations, key=lambda relation: relation.relation_id
                    )
                ]
                occurrence_payload = [
                    {
                        "occurrence_ref": occurrence.occurrence_ref,
                        "surface": occurrence.surface,
                        "sentence_index": occurrence.sentence_index,
                        "sentence_text": occurrence.sentence_text,
                        "context_tokens": list(occurrence.context_tokens),
                    }
                    for occurrence in all_occurrences
                ]
                conn.execute(
                    "INSERT OR REPLACE INTO type_meta VALUES('checksum', ?)",
                    (
                        _canonical_checksum(
                            type_payload + relation_payload + occurrence_payload
                        ),
                    ),
                )
            else:
                conn.execute("DELETE FROM type_meta WHERE k='checksum'")
            conn.commit()
            self._record_stats(
                "type",
                {
                    "mode": "delta",
                    "delta_strategy": "surface_rewrite",
                    "dirty_surfaces": len(dirty_surfaces),
                    "type_upserts": len(dirty_records),
                    "type_deletes": type_deletes,
                    "relation_upserts": len(dirty_relations),
                    "relation_deletes": relation_deletes,
                    "occurrence_upserts": len(flat_occ),
                    "occurrence_deletes": occurrence_deletes,
                    "meta_upserts": 1,
                    "row_writes": (
                        len(dirty_records)
                        + type_deletes
                        + len(dirty_relations)
                        + relation_deletes
                        + len(flat_occ)
                        + occurrence_deletes
                        + 1
                    ),
                },
            )
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
        return self._db(path)

    def load_type_store(self, path):
        db = self._db(path)
        if not db.exists():
            return (), (), {}
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "types"):
                return (), (), {}
            # WALL-1d two-layer verify: ① per-row row_hash recompute (content)
            # ② rebuilt manifest vs stored (set: insert/delete/key-swap). A
            # pre-1d store has no manifest -> manifest_mode False, falls back to
            # the full 'checksum' compare (and has no row_hash column to read).
            manifest_stored = {
                table: _maybe_read_manifest(conn, "type_meta", table)
                for table in ("types", "relations", "occurrences")
            }
            manifests_present = all(v is not None for v in manifest_stored.values())
            manifests_absent = all(v is None for v in manifest_stored.values())
            stored_checksum_row = conn.execute(
                "SELECT v FROM type_meta WHERE k='checksum'"
            ).fetchone()
            if manifests_present:
                mode = "manifest"
            elif manifests_absent and stored_checksum_row is not None:
                mode = "legacy"
            elif manifests_absent:
                raise StorageIntegrityError(
                    "sqlite type store has no manifests and no checksum: "
                    "integrity metadata fully absent, refusing naked read"
                )
            else:
                raise StorageIntegrityError(
                    "sqlite type store has partial manifests: "
                    "integrity metadata incomplete, refusing load"
                )
            row_hash_col = ",row_hash" if mode == "manifest" else ""
            types_actual = _manifest_empty()
            rel_actual = _manifest_empty()
            occ_actual = _manifest_empty()

            records_list = []
            for row in conn.execute(
                "SELECT type_id,surface,member_count,mean_internal_similarity,"
                "member_refs,centroid" + row_hash_col + " FROM types ORDER BY type_id"
            ):
                type_id, surface, member_count, mean_sim, member_refs, centroid = row[:6]
                member_refs_list = json.loads(member_refs)
                centroid_list = json.loads(centroid) if centroid else []
                if mode == "manifest":
                    if row[6] != _type_row_hash(type_id, surface, member_count, mean_sim,
                                                member_refs_list, centroid_list):
                        raise StorageIntegrityError("sqlite types row_hash mismatch")
                    _manifest_add(types_actual, _type_key_payload(type_id))
                records_list.append(TypeClusterRecord(
                    type_id=type_id, surface=surface,
                    member_refs=tuple(member_refs_list), member_count=member_count,
                    mean_internal_similarity=mean_sim,
                    centroid=tuple(centroid_list) if centroid else (),
                ))
            records = tuple(records_list)

            relations_list = []
            for row in conn.execute(
                "SELECT relation_id,relation_type,source_object_id,target_object_id,"
                "strength,evidence" + row_hash_col + " FROM relations ORDER BY relation_id"
            ):
                rid, rtype, src, tgt, strength, evidence = row[:6]
                evidence_list = json.loads(evidence)
                if mode == "manifest":
                    if row[6] != _rel_row_hash(rid, rtype, src, tgt, strength, evidence_list):
                        raise StorageIntegrityError("sqlite relations row_hash mismatch")
                    _manifest_add(rel_actual, _rel_key_payload(rid))
                relations_list.append(WirRelation(
                    relation_id=rid, relation_type=rtype,
                    source_object_id=src, target_object_id=tgt,
                    strength=strength, evidence=tuple(evidence_list),
                ))
            relations = tuple(relations_list)

            occ_by_ref = {}
            occs = []
            for row in conn.execute(
                "SELECT occurrence_ref,surface,sentence_index,sentence_text,"
                "context_tokens" + row_hash_col + " FROM occurrences ORDER BY occurrence_ref"
            ):
                oref, surface, sidx, stext, ctx = row[:5]
                context_tokens = json.loads(ctx)
                if mode == "manifest":
                    if row[5] != _occ_row_hash(oref, surface, sidx, stext, context_tokens):
                        raise StorageIntegrityError("sqlite occurrences row_hash mismatch")
                    _manifest_add(occ_actual, _occ_key_payload(oref))
                occ_by_ref[oref] = TypeOccurrence(
                    occurrence_ref=oref, surface=surface, sentence_index=sidx,
                    sentence_text=stext, context_tokens=tuple(context_tokens),
                )
                occs.append({"occurrence_ref": oref, "surface": surface,
                             "sentence_index": sidx, "sentence_text": stext,
                             "context_tokens": list(context_tokens)})

            if mode == "legacy":
                tps = [{"type_id": r.type_id, "surface": r.surface,
                        "member_refs": list(r.member_refs),
                        "member_count": r.member_count,
                        "mean_internal_similarity": r.mean_internal_similarity,
                        "centroid": list(r.centroid)}
                       for r in records]
                rels = [{"relation_id": rel.relation_id,
                         "relation_type": rel.relation_type,
                         "source_object_id": rel.source_object_id,
                         "target_object_id": rel.target_object_id,
                         "strength": rel.strength, "evidence": list(rel.evidence)}
                        for rel in relations]
                if stored_checksum_row[0] != _canonical_checksum(tps + rels + occs):
                    raise StorageIntegrityError("sqlite type checksum mismatch")
            else:
                _assert_manifest(types_actual, manifest_stored["types"], "types")
                _assert_manifest(rel_actual, manifest_stored["relations"], "relations")
                _assert_manifest(occ_actual, manifest_stored["occurrences"], "occurrences")
            return records, relations, occ_by_ref
        finally:
            conn.close()

    # --- stream -----------------------------------------------------------

    def _ensure_stream_schema(self, conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS frames(
              idx INTEGER PRIMARY KEY, text TEXT, tokens TEXT, row_hash TEXT);
            CREATE TABLE IF NOT EXISTS recurrence(
              role TEXT, src TEXT, tgt TEXT, neg INTEGER, ref TEXT, row_hash TEXT,
              PRIMARY KEY(role, src, tgt, neg, ref));
            CREATE TABLE IF NOT EXISTS stream_meta(k TEXT PRIMARY KEY, v TEXT);
            CREATE INDEX IF NOT EXISTS recurrence_key
              ON recurrence(role, src, tgt, neg);
            """
        )
        _ensure_column(conn, "frames", "row_hash", "TEXT")
        _ensure_column(conn, "recurrence", "row_hash", "TEXT")

    def save_stream_state(self, cursor, texts, token_layers, recurrence_refs, path, dirty=None):
        dirty_parts = _stream_dirty_parts(dirty)
        if dirty_parts is not None and self.delta_enabled:
            try:
                return self._save_stream_state_delta(
                    cursor, texts, token_layers, recurrence_refs, path, dirty_parts
                )
            except Exception:
                active_window = dirty_parts[3]
                if active_window and len(texts) != int(cursor):
                    raise
                return self._save_stream_state_full(
                    cursor, texts, token_layers, recurrence_refs, path,
                    mode="fallback_full",
                )
        mode = "full_disabled" if dirty_parts is not None else "full"
        return self._save_stream_state_full(
            cursor, texts, token_layers, recurrence_refs, path, mode=mode
        )

    def _save_stream_state_full(
        self, cursor, texts, token_layers, recurrence_refs, path, mode: str = "full"
    ):
        conn = self._connect(path)
        try:
            self._ensure_stream_schema(conn)
            conn.execute("DELETE FROM frames")
            conn.execute("DELETE FROM recurrence")
            frames_manifest = _manifest_empty()
            recurrence_manifest = _manifest_empty()
            for idx, (text, tokens) in enumerate(zip(texts, token_layers)):
                tokens_json = json.dumps(list(tokens), ensure_ascii=False)
                conn.execute(
                    "INSERT OR REPLACE INTO frames VALUES(?,?,?,?)",
                    (idx, text, tokens_json, _frame_row_hash(idx, text, tokens)),
                )
                _manifest_add(frames_manifest, _frame_key_payload(idx))
            for key in sorted(recurrence_refs):
                role, src, tgt, neg = key[0], key[1], key[2], 1 if key[3] else 0
                for ref in sorted(recurrence_refs[key]):
                    conn.execute(
                        "INSERT OR REPLACE INTO recurrence VALUES(?,?,?,?,?,?)",
                        (role, src, tgt, neg, ref,
                         _recurrence_row_hash(role, src, tgt, neg, ref)),
                    )
                    _manifest_add(
                        recurrence_manifest,
                        _recurrence_key_payload(role, src, tgt, neg, ref),
                    )
            conn.execute("INSERT OR REPLACE INTO stream_meta VALUES('cursor', ?)",
                         (str(int(cursor)),))
            _write_manifest(conn, "stream_meta", "frames", frames_manifest)
            _write_manifest(conn, "stream_meta", "recurrence", recurrence_manifest)
            meta_upserts = 3
            if self.full_checksum_per_checkpoint:
                item_rows, recur_rows = _stream_checksum_rows(
                    texts, token_layers, recurrence_refs
                )
                conn.execute("INSERT OR REPLACE INTO stream_meta VALUES('checksum', ?)",
                             (_canonical_checksum(item_rows + recur_rows),))
                meta_upserts += 1
            else:
                conn.execute("DELETE FROM stream_meta WHERE k='checksum'")
            conn.commit()
            recurrence_count = sum(len(refs) for refs in recurrence_refs.values())
            self._record_stats(
                "stream",
                {
                    "mode": mode,
                    "frame_upserts": len(texts),
                    "recurrence_upserts": recurrence_count,
                    "meta_upserts": meta_upserts,
                    "row_writes": len(texts) + recurrence_count + meta_upserts,
                    "historical_frames": len(texts),
                    "full_checksum_per_checkpoint": self.full_checksum_per_checkpoint,
                },
            )
        finally:
            conn.close()
        return self._db(path)

    def _save_stream_state_delta(
        self, cursor, texts, token_layers, recurrence_refs, path, dirty_parts
    ):
        frame_indices, dirty_recurrence_refs, frame_rows, active_window = dirty_parts
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "frames"):
                raise _DeltaUnavailable()
            self._ensure_stream_schema(conn)
            frames_manifest = _read_manifest(conn, "stream_meta", "frames")
            recurrence_manifest = _read_manifest(conn, "stream_meta", "recurrence")
            frame_upserts = 0
            for idx in sorted(frame_indices):
                if idx in frame_rows:
                    text, tokens = frame_rows[idx]
                elif active_window:
                    raise StorageIntegrityError(
                        f"active window dirty frame missing row: {idx}"
                    )
                else:
                    if idx < 0 or idx >= len(texts):
                        continue
                    text, tokens = texts[idx], token_layers[idx]
                existed = conn.execute(
                    "SELECT 1 FROM frames WHERE idx=?", (idx,)
                ).fetchone()
                if not existed:
                    _manifest_add(frames_manifest, _frame_key_payload(idx))
                tokens_json = json.dumps(list(tokens), ensure_ascii=False)
                conn.execute(
                    "INSERT OR REPLACE INTO frames VALUES(?,?,?,?)",
                    (
                        idx, text, tokens_json,
                        _frame_row_hash(idx, text, tokens),
                    ),
                )
                frame_upserts += 1
            recurrence_upserts = 0
            for key, ref in sorted(dirty_recurrence_refs):
                role, src, tgt, neg = key[0], key[1], key[2], 1 if key[3] else 0
                existed = conn.execute(
                    "SELECT 1 FROM recurrence"
                    " WHERE role=? AND src=? AND tgt=? AND neg=? AND ref=?",
                    (role, src, tgt, neg, ref),
                ).fetchone()
                if not existed:
                    _manifest_add(
                        recurrence_manifest,
                        _recurrence_key_payload(role, src, tgt, neg, ref),
                    )
                conn.execute(
                    "INSERT OR REPLACE INTO recurrence VALUES(?,?,?,?,?,?)",
                    (role, src, tgt, neg, ref,
                     _recurrence_row_hash(role, src, tgt, neg, ref)),
                )
                recurrence_upserts += 1
            conn.execute("INSERT OR REPLACE INTO stream_meta VALUES('cursor', ?)",
                         (str(int(cursor)),))
            _write_manifest(conn, "stream_meta", "frames", frames_manifest)
            _write_manifest(conn, "stream_meta", "recurrence", recurrence_manifest)
            meta_upserts = 3
            if self.full_checksum_per_checkpoint:
                if active_window:
                    raise StorageIntegrityError(
                        "active window cannot run full stream checksum checkpoint"
                    )
                item_rows, recur_rows = _stream_checksum_rows(
                    texts, token_layers, recurrence_refs
                )
                conn.execute("INSERT OR REPLACE INTO stream_meta VALUES('checksum', ?)",
                             (_canonical_checksum(item_rows + recur_rows),))
                meta_upserts += 1
            else:
                conn.execute("DELETE FROM stream_meta WHERE k='checksum'")
            conn.commit()
            self._record_stats(
                "stream",
                {
                    "mode": "delta",
                    "frame_upserts": frame_upserts,
                    "recurrence_upserts": recurrence_upserts,
                    "meta_upserts": meta_upserts,
                    "row_writes": frame_upserts + recurrence_upserts + meta_upserts,
                    "historical_frames": len(texts),
                    "full_checksum_per_checkpoint": self.full_checksum_per_checkpoint,
                },
            )
        finally:
            conn.close()
        return self._db(path)

    def load_stream_state(self, path):
        db = self._db(path)
        if not db.exists():
            return 0, [], [], {}
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "frames"):
                return 0, [], [], {}
            self._ensure_stream_schema(conn)
            frames_stored_manifest = _maybe_read_manifest(conn, "stream_meta", "frames")
            recurrence_stored_manifest = _maybe_read_manifest(
                conn, "stream_meta", "recurrence"
            )
            has_manifest = (
                frames_stored_manifest is not None
                and recurrence_stored_manifest is not None
            )
            frames_manifest = _manifest_empty()
            recurrence_manifest = _manifest_empty()
            texts, token_layers = [], []
            for idx, text, tokens, row_hash in conn.execute(
                "SELECT idx,text,tokens,row_hash FROM frames ORDER BY idx"
            ):
                parsed_tokens = tuple(json.loads(tokens))
                if has_manifest and row_hash != _frame_row_hash(idx, text, parsed_tokens):
                    raise StorageIntegrityError("sqlite frame row_hash mismatch")
                _manifest_add(frames_manifest, _frame_key_payload(idx))
                texts.append(text)
                token_layers.append(parsed_tokens)
            refs: Dict[ContentKey, set] = {}
            for role, src, tgt, neg, ref, row_hash in conn.execute(
                "SELECT role,src,tgt,neg,ref,row_hash FROM recurrence"
                " ORDER BY role,src,tgt,neg,ref"
            ):
                if has_manifest and row_hash != _recurrence_row_hash(
                    role, src, tgt, neg, ref
                ):
                    raise StorageIntegrityError("sqlite recurrence row_hash mismatch")
                _manifest_add(
                    recurrence_manifest,
                    _recurrence_key_payload(role, src, tgt, neg, ref),
                )
                refs.setdefault((role, src, tgt, bool(neg)), set()).add(ref)
            row = conn.execute("SELECT v FROM stream_meta WHERE k='cursor'").fetchone()
            cursor = int(row[0]) if row else 0
            if has_manifest:
                _assert_manifest(frames_manifest, frames_stored_manifest, "frames")
                _assert_manifest(
                    recurrence_manifest, recurrence_stored_manifest, "recurrence"
                )
                return cursor, texts, token_layers, refs
            item_rows, recur_rows = _stream_checksum_rows(texts, token_layers, refs)
            stored = conn.execute(
                "SELECT v FROM stream_meta WHERE k='checksum'"
            ).fetchone()
            if stored and stored[0] != _canonical_checksum(item_rows + recur_rows):
                raise StorageIntegrityError("sqlite stream checksum mismatch")
            return cursor, texts, token_layers, refs
        finally:
            conn.close()

    def iter_stream_frames(self, path):
        db = self._db(path)
        if not db.exists():
            return
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "frames"):
                return
            self._ensure_stream_schema(conn)
            frames_stored_manifest = _maybe_read_manifest(conn, "stream_meta", "frames")
            frames_manifest = _manifest_empty()
            for idx, text, tokens, row_hash in conn.execute(
                "SELECT idx,text,tokens,row_hash FROM frames ORDER BY idx"
            ):
                parsed_tokens = tuple(json.loads(tokens))
                if (
                    frames_stored_manifest is not None
                    and row_hash != _frame_row_hash(idx, text, parsed_tokens)
                ):
                    raise StorageIntegrityError("sqlite frame row_hash mismatch")
                _manifest_add(frames_manifest, _frame_key_payload(idx))
                yield int(idx), text, parsed_tokens
            if frames_stored_manifest is not None:
                _assert_manifest(frames_manifest, frames_stored_manifest, "frames")
        finally:
            conn.close()

    def load_stream_frame(self, path, idx: int):
        db = self._db(path)
        if not db.exists():
            raise KeyError(f"stream frame not found: {idx}")
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "frames"):
                raise KeyError(f"stream frame not found: {idx}")
            self._ensure_stream_schema(conn)
            row = conn.execute(
                "SELECT idx,text,tokens,row_hash FROM frames WHERE idx=?",
                (int(idx),),
            ).fetchone()
            if not row:
                raise KeyError(f"stream frame not found: {idx}")
            frame_idx, text, tokens, row_hash = row
            parsed_tokens = tuple(json.loads(tokens))
            if row_hash != _frame_row_hash(frame_idx, text, parsed_tokens):
                raise StorageIntegrityError("sqlite frame row_hash mismatch")
            return int(frame_idx), text, parsed_tokens
        finally:
            conn.close()

    def load_stream_window(self, path, start_idx: int):
        db = self._db(path)
        if not db.exists():
            return ()
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "frames"):
                return ()
            self._ensure_stream_schema(conn)
            out = []
            for idx, text, tokens, row_hash in conn.execute(
                "SELECT idx,text,tokens,row_hash FROM frames"
                " WHERE idx>=? ORDER BY idx",
                (int(start_idx),),
            ):
                parsed_tokens = tuple(json.loads(tokens))
                if row_hash != _frame_row_hash(idx, text, parsed_tokens):
                    raise StorageIntegrityError("sqlite frame row_hash mismatch")
                out.append((int(idx), text, parsed_tokens))
            return tuple(out)
        finally:
            conn.close()

    def load_stream_cursor_recurrence(self, path):
        db = self._db(path)
        if not db.exists():
            return 0, {}
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "frames"):
                return 0, {}
            self._ensure_stream_schema(conn)
            recurrence_stored_manifest = _maybe_read_manifest(
                conn, "stream_meta", "recurrence"
            )
            has_manifest = recurrence_stored_manifest is not None
            recurrence_manifest = _manifest_empty()
            refs: Dict[ContentKey, set] = {}
            for role, src, tgt, neg, ref, row_hash in conn.execute(
                "SELECT role,src,tgt,neg,ref,row_hash FROM recurrence"
                " ORDER BY role,src,tgt,neg,ref"
            ):
                if has_manifest and row_hash != _recurrence_row_hash(
                    role, src, tgt, neg, ref
                ):
                    raise StorageIntegrityError("sqlite recurrence row_hash mismatch")
                _manifest_add(
                    recurrence_manifest,
                    _recurrence_key_payload(role, src, tgt, neg, ref),
                )
                refs.setdefault((role, src, tgt, bool(neg)), set()).add(ref)
            if has_manifest:
                _assert_manifest(
                    recurrence_manifest, recurrence_stored_manifest, "recurrence"
                )
            row = conn.execute("SELECT v FROM stream_meta WHERE k='cursor'").fetchone()
            cursor = int(row[0]) if row else 0
            return cursor, refs
        finally:
            conn.close()

    def load_stream_cursor(self, path):
        db = self._db(path)
        if not db.exists():
            return 0
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "frames"):
                return 0
            self._ensure_stream_schema(conn)
            row = conn.execute("SELECT v FROM stream_meta WHERE k='cursor'").fetchone()
            return int(row[0]) if row else 0
        finally:
            conn.close()

    def load_recurrence_refs(self, path, content_key):
        db = self._db(path)
        if not db.exists():
            return set()
        role, src, tgt, neg = content_key[0], content_key[1], content_key[2], 1 if content_key[3] else 0
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "recurrence"):
                return set()
            self._ensure_stream_schema(conn)
            refs = set()
            for ref, row_hash in conn.execute(
                "SELECT ref,row_hash FROM recurrence"
                " WHERE role=? AND src=? AND tgt=? AND neg=?"
                " ORDER BY ref",
                (role, src, tgt, neg),
            ):
                if row_hash != _recurrence_row_hash(role, src, tgt, neg, ref):
                    raise StorageIntegrityError("sqlite recurrence row_hash mismatch")
                refs.add(ref)
            return refs
        finally:
            conn.close()

    def recurrence_count(self, path, content_key) -> int:
        return len(self.load_recurrence_refs(path, content_key))

    def lineage_source_count(self, path, content_key) -> int:
        db = self._db(path)
        if not db.exists():
            return 0
        role, src, tgt, neg = content_key[0], content_key[1], content_key[2], 1 if content_key[3] else 0
        conn = self._connect(path)
        try:
            if not _table_exists(conn, "lineage"):
                return 0
            self._ensure_semantic_schema(conn)
            refs = set()
            for seq, sentence_ref, slot_key, margin, row_hash in conn.execute(
                "SELECT seq,sentence_ref,slot_key,margin,row_hash FROM lineage"
                " WHERE role=? AND src=? AND tgt=? AND neg=?"
                " ORDER BY seq",
                (role, src, tgt, neg),
            ):
                expected_hash = _lineage_row_hash(
                    role, src, tgt, neg, seq, sentence_ref, slot_key, margin
                )
                if row_hash != expected_hash:
                    raise StorageIntegrityError("sqlite lineage row_hash mismatch")
                refs.add(sentence_ref)
            return len(refs)
        finally:
            conn.close()


# ---------------------------------------------------------------------------
# Dual backend — shadow: write both, read primary (JSON).
# ---------------------------------------------------------------------------

class DualBackend:
    kind = "dual"

    def __init__(self, primary=None, shadow=None):
        self.primary = primary or JsonBackend()
        self.shadow = shadow or SqliteBackend()

    def save_store(self, records, path, dirty=None):
        result = self.primary.save_store(records, path, dirty=dirty)
        self.shadow.save_store(records, path, dirty=dirty)
        return result

    def load_store(self, path):
        return self.primary.load_store(path)

    def save_type_store(
        self, records, relations, occurrences_by_surface, path, dirty=None
    ):
        result = self.primary.save_type_store(
            records,
            relations,
            occurrences_by_surface,
            path,
            dirty=dirty,
        )
        self.shadow.save_type_store(
            records,
            relations,
            occurrences_by_surface,
            path,
            dirty=dirty,
        )
        return result

    def load_type_store(self, path):
        return self.primary.load_type_store(path)

    def save_stream_state(self, cursor, texts, token_layers, recurrence_refs, path, dirty=None):
        result = self.primary.save_stream_state(
            cursor, texts, token_layers, recurrence_refs, path, dirty=dirty
        )
        self.shadow.save_stream_state(
            cursor, texts, token_layers, recurrence_refs, path, dirty=dirty
        )
        return result

    def load_stream_state(self, path):
        return self.primary.load_stream_state(path)

    def iter_stream_frames(self, path):
        return self.primary.iter_stream_frames(path)

    def load_stream_frame(self, path, idx: int):
        return self.primary.load_stream_frame(path, idx)

    def load_stream_window(self, path, start_idx: int):
        return self.primary.load_stream_window(path, start_idx)

    def load_stream_cursor_recurrence(self, path):
        return self.primary.load_stream_cursor_recurrence(path)

    def load_stream_cursor(self, path):
        return self.primary.load_stream_cursor(path)

    def load_recurrence_refs(self, path, content_key):
        return self.primary.load_recurrence_refs(path, content_key)

    def recurrence_count(self, path, content_key) -> int:
        return self.primary.recurrence_count(path, content_key)

    def lineage_source_count(self, path, content_key) -> int:
        return self.primary.lineage_source_count(path, content_key)


_BACKENDS = {"json": JsonBackend, "sqlite": SqliteBackend, "dual": DualBackend}
_active: Optional[object] = None


def set_backend(name_or_backend) -> None:
    global _active
    if isinstance(name_or_backend, str):
        _active = _BACKENDS[name_or_backend]()
    else:
        _active = name_or_backend


def get_backend():
    global _active
    if _active is None:
        _active = JsonBackend()
    return _active


__all__ = [
    "STORAGE_BACKEND_VERSION",
    "StorageIntegrityError",
    "JsonBackend",
    "SqliteBackend",
    "DualBackend",
    "get_backend",
    "set_backend",
]
