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


# ---------------------------------------------------------------------------
# JSON backend — delegates to the existing store.py JSON implementation.
# ---------------------------------------------------------------------------

class JsonBackend:
    kind = "json"

    def save_store(self, records, path):
        from weilan.memory import store
        return store._json_save_store(records, path)

    def load_store(self, path):
        from weilan.memory import store
        return store._json_load_store(path)

    def save_type_store(self, records, relations, occurrences_by_surface, path):
        from weilan.memory import store
        return store._json_save_type_store(records, relations, occurrences_by_surface, path)

    def load_type_store(self, path):
        from weilan.memory import store
        return store._json_load_type_store(path)

    def save_stream_state(self, cursor, texts, token_layers, recurrence_refs, path):
        from weilan.memory import store
        return store._json_save_stream_state(cursor, texts, token_layers, recurrence_refs, path)

    def load_stream_state(self, path):
        from weilan.memory import store
        return store._json_load_stream_state(path)


# ---------------------------------------------------------------------------
# SQLite backend — single .db, relational main fields, deterministic reads.
# ---------------------------------------------------------------------------

class SqliteBackend:
    kind = "sqlite"

    def _db(self, path) -> Path:
        return Path(path).parent / SQLITE_DB_NAME

    def _connect(self, path) -> sqlite3.Connection:
        db = self._db(path)
        db.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db))
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    # --- semantic ---------------------------------------------------------

    def save_store(self, records: Dict[ContentKey, DepositionRecord], path):
        conn = self._connect(path)
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS records(
                  role TEXT, src TEXT, tgt TEXT, neg INTEGER,
                  strength REAL, win_count INTEGER,
                  PRIMARY KEY(role, src, tgt, neg));
                CREATE TABLE IF NOT EXISTS lineage(
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                  role TEXT, src TEXT, tgt TEXT, neg INTEGER, seq INTEGER,
                  sentence_ref TEXT, slot_key TEXT, margin REAL);
                CREATE TABLE IF NOT EXISTS semantic_meta(k TEXT PRIMARY KEY, v TEXT);
                CREATE INDEX IF NOT EXISTS lineage_key
                  ON lineage(role, src, tgt, neg, seq);
                """
            )
            conn.execute("DELETE FROM records")
            conn.execute("DELETE FROM lineage")
            checks = []
            for key in sorted(records):
                record = records[key]
                role, src, tgt, neg = key[0], key[1], key[2], 1 if key[3] else 0
                conn.execute(
                    "INSERT OR REPLACE INTO records VALUES(?,?,?,?,?,?)",
                    (role, src, tgt, neg, record.strength, record.win_count),
                )
                for seq, entry in enumerate(record.lineage):
                    conn.execute(
                        "INSERT INTO lineage(role,src,tgt,neg,seq,sentence_ref,slot_key,margin)"
                        " VALUES(?,?,?,?,?,?,?,?)",
                        (role, src, tgt, neg, seq, entry.sentence_ref,
                         entry.slot_key, entry.margin),
                    )
                checks.append([list(key[:3]) + [bool(key[3])], record.strength,
                               record.win_count,
                               [[e.sentence_ref, e.slot_key, e.margin] for e in record.lineage]])
            conn.execute(
                "INSERT OR REPLACE INTO semantic_meta VALUES('checksum', ?)",
                (_canonical_checksum(checks),),
            )
            conn.commit()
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
            lineage: Dict[tuple, List[LineageEntry]] = {}
            for role, src, tgt, neg, sref, slot, margin in conn.execute(
                "SELECT role,src,tgt,neg,sentence_ref,slot_key,margin"
                " FROM lineage ORDER BY role,src,tgt,neg,seq"
            ):
                lineage.setdefault((role, src, tgt, neg), []).append(
                    LineageEntry(sentence_ref=sref, slot_key=slot, margin=margin)
                )
            records: Dict[ContentKey, DepositionRecord] = {}
            checks = []
            for role, src, tgt, neg, strength, win_count in conn.execute(
                "SELECT role,src,tgt,neg,strength,win_count FROM records"
                " ORDER BY role,src,tgt,neg"
            ):
                key: ContentKey = (role, src, tgt, bool(neg))
                entries = tuple(lineage.get((role, src, tgt, neg), ()))
                records[key] = DepositionRecord(
                    record_id=record_id_for(key), content_key=key,
                    strength=strength, win_count=win_count, lineage=entries,
                )
                checks.append([list(key[:3]) + [bool(key[3])], strength, win_count,
                               [[e.sentence_ref, e.slot_key, e.margin] for e in entries]])
            stored = conn.execute(
                "SELECT v FROM semantic_meta WHERE k='checksum'"
            ).fetchone()
            if stored and stored[0] != _canonical_checksum(checks):
                raise StorageIntegrityError("sqlite semantic checksum mismatch")
            return records
        finally:
            conn.close()

    # --- type -------------------------------------------------------------

    def save_type_store(self, records, relations, occurrences_by_surface, path):
        flat_occ = sorted(
            (occ for members in occurrences_by_surface.values() for occ in members),
            key=lambda occ: occ.occurrence_ref,
        )
        conn = self._connect(path)
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS types(
                  type_id TEXT PRIMARY KEY, surface TEXT, member_count INTEGER,
                  mean_internal_similarity REAL, member_refs TEXT);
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
                """
            )
            for t in ("types", "occurrences", "relations"):
                conn.execute(f"DELETE FROM {t}")
            tps, rels, occs = [], [], []
            for r in sorted(records, key=lambda r: r.type_id):
                conn.execute(
                    "INSERT OR REPLACE INTO types VALUES(?,?,?,?,?)",
                    (r.type_id, r.surface, r.member_count, r.mean_internal_similarity,
                     json.dumps(list(r.member_refs), ensure_ascii=False)),
                )
                tps.append({"type_id": r.type_id, "surface": r.surface,
                            "member_refs": list(r.member_refs),
                            "member_count": r.member_count,
                            "mean_internal_similarity": r.mean_internal_similarity})
            for rel in sorted(relations, key=lambda rel: rel.relation_id):
                conn.execute(
                    "INSERT OR REPLACE INTO relations VALUES(?,?,?,?,?,?)",
                    (rel.relation_id, rel.relation_type, rel.source_object_id,
                     rel.target_object_id, rel.strength,
                     json.dumps(list(rel.evidence), ensure_ascii=False)),
                )
                rels.append({"relation_id": rel.relation_id,
                             "relation_type": rel.relation_type,
                             "source_object_id": rel.source_object_id,
                             "target_object_id": rel.target_object_id,
                             "strength": rel.strength, "evidence": list(rel.evidence)})
            for occ in flat_occ:
                conn.execute(
                    "INSERT OR REPLACE INTO occurrences VALUES(?,?,?,?,?)",
                    (occ.occurrence_ref, occ.surface, occ.sentence_index,
                     occ.sentence_text, json.dumps(list(occ.context_tokens), ensure_ascii=False)),
                )
                occs.append({"occurrence_ref": occ.occurrence_ref, "surface": occ.surface,
                             "sentence_index": occ.sentence_index,
                             "sentence_text": occ.sentence_text,
                             "context_tokens": list(occ.context_tokens)})
            conn.execute("INSERT OR REPLACE INTO type_meta VALUES('checksum', ?)",
                         (_canonical_checksum(tps + rels + occs),))
            conn.commit()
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
            records = tuple(
                TypeClusterRecord(
                    type_id=type_id, surface=surface,
                    member_refs=tuple(json.loads(member_refs)),
                    member_count=member_count,
                    mean_internal_similarity=mean_sim,
                )
                for type_id, surface, member_count, mean_sim, member_refs in conn.execute(
                    "SELECT type_id,surface,member_count,mean_internal_similarity,member_refs"
                    " FROM types ORDER BY type_id"
                )
            )
            relations = tuple(
                WirRelation(
                    relation_id=rid, relation_type=rtype,
                    source_object_id=src, target_object_id=tgt,
                    strength=strength, evidence=tuple(json.loads(evidence)),
                )
                for rid, rtype, src, tgt, strength, evidence in conn.execute(
                    "SELECT relation_id,relation_type,source_object_id,target_object_id,"
                    "strength,evidence FROM relations ORDER BY relation_id"
                )
            )
            occ_by_ref = {}
            for oref, surface, sidx, stext, ctx in conn.execute(
                "SELECT occurrence_ref,surface,sentence_index,sentence_text,context_tokens"
                " FROM occurrences ORDER BY occurrence_ref"
            ):
                occ_by_ref[oref] = TypeOccurrence(
                    occurrence_ref=oref, surface=surface, sentence_index=sidx,
                    sentence_text=stext, context_tokens=tuple(json.loads(ctx)),
                )
            return records, relations, occ_by_ref
        finally:
            conn.close()

    # --- stream -----------------------------------------------------------

    def save_stream_state(self, cursor, texts, token_layers, recurrence_refs, path):
        conn = self._connect(path)
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS frames(
                  idx INTEGER PRIMARY KEY, text TEXT, tokens TEXT);
                CREATE TABLE IF NOT EXISTS recurrence(
                  role TEXT, src TEXT, tgt TEXT, neg INTEGER, ref TEXT,
                  PRIMARY KEY(role, src, tgt, neg, ref));
                CREATE TABLE IF NOT EXISTS stream_meta(k TEXT PRIMARY KEY, v TEXT);
                CREATE INDEX IF NOT EXISTS recurrence_key
                  ON recurrence(role, src, tgt, neg);
                """
            )
            conn.execute("DELETE FROM frames")
            conn.execute("DELETE FROM recurrence")
            for idx, (text, tokens) in enumerate(zip(texts, token_layers)):
                conn.execute(
                    "INSERT OR REPLACE INTO frames VALUES(?,?,?)",
                    (idx, text, json.dumps(list(tokens), ensure_ascii=False)),
                )
            recur_rows = []
            for key in sorted(recurrence_refs):
                role, src, tgt, neg = key[0], key[1], key[2], 1 if key[3] else 0
                for ref in sorted(recurrence_refs[key]):
                    conn.execute(
                        "INSERT OR REPLACE INTO recurrence VALUES(?,?,?,?,?)",
                        (role, src, tgt, neg, ref),
                    )
                recur_rows.append({"key": list(key[:3]) + [bool(key[3])],
                                   "refs": sorted(recurrence_refs[key])})
            item_rows = [{"text": t, "tokens": list(tk)}
                         for t, tk in zip(texts, token_layers)]
            conn.execute("INSERT OR REPLACE INTO stream_meta VALUES('cursor', ?)",
                         (str(int(cursor)),))
            conn.execute("INSERT OR REPLACE INTO stream_meta VALUES('checksum', ?)",
                         (_canonical_checksum(item_rows + recur_rows),))
            conn.commit()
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
            texts, token_layers = [], []
            for _idx, text, tokens in conn.execute(
                "SELECT idx,text,tokens FROM frames ORDER BY idx"
            ):
                texts.append(text)
                token_layers.append(tuple(json.loads(tokens)))
            refs: Dict[ContentKey, set] = {}
            for role, src, tgt, neg, ref in conn.execute(
                "SELECT role,src,tgt,neg,ref FROM recurrence"
            ):
                refs.setdefault((role, src, tgt, bool(neg)), set()).add(ref)
            row = conn.execute("SELECT v FROM stream_meta WHERE k='cursor'").fetchone()
            cursor = int(row[0]) if row else 0
            return cursor, texts, token_layers, refs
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

    def save_store(self, records, path):
        result = self.primary.save_store(records, path)
        self.shadow.save_store(records, path)
        return result

    def load_store(self, path):
        return self.primary.load_store(path)

    def save_type_store(self, records, relations, occurrences_by_surface, path):
        result = self.primary.save_type_store(records, relations, occurrences_by_surface, path)
        self.shadow.save_type_store(records, relations, occurrences_by_surface, path)
        return result

    def load_type_store(self, path):
        return self.primary.load_type_store(path)

    def save_stream_state(self, cursor, texts, token_layers, recurrence_refs, path):
        result = self.primary.save_stream_state(cursor, texts, token_layers, recurrence_refs, path)
        self.shadow.save_stream_state(cursor, texts, token_layers, recurrence_refs, path)
        return result

    def load_stream_state(self, path):
        return self.primary.load_stream_state(path)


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
