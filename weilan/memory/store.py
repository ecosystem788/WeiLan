"""Persistent store for deposition records, with tamper detection.

Single JSON file under memory_store/ (a rebuildable, gitignored artifact).
The payload carries a checksum over the canonical record serialization;
loading verifies it, so silent corruption or hand-editing is caught instead
of absorbed. Atomic write (tmp + replace) prevents torn states.

This module touches only the system's own store file. It never reads the
corpus and never sees annotations.
"""

import json
import time
from hashlib import sha256
from pathlib import Path
from typing import Dict, Tuple

from weilan.memory.deposition import (
    DepositionRecord,
    LineageEntry,
    record_id_for,
)
from weilan.semantic_competition.recurrence import ContentKey

STORE_VERSION = "semantic_store.v1"
REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STORE_PATH = REPO_ROOT / "memory_store" / "semantic_store.json"


class StoreIntegrityError(Exception):
    """Raised when the on-disk store fails checksum or shape verification."""


def _replace_with_retry(tmp_path: Path, path: Path, attempts: int = 10) -> None:
    """Atomic replace with Windows-reality retries: antivirus/indexers
    briefly hold freshly written files, and a frame stream rewrites the
    same store hundreds of times in a tight loop."""

    for attempt in range(attempts):
        try:
            tmp_path.replace(path)
            return
        except PermissionError:
            if attempt == attempts - 1:
                raise
            time.sleep(0.05 * (attempt + 1))


def _records_payload(records: Dict[ContentKey, DepositionRecord]) -> list:
    payload = []
    for key in sorted(records):
        record = records[key]
        payload.append(
            {
                "content_key": list(key[:3]) + [bool(key[3])],
                "strength": record.strength,
                "win_count": record.win_count,
                "lineage": [
                    [entry.sentence_ref, entry.slot_key, entry.margin]
                    for entry in record.lineage
                ],
            }
        )
    return payload


def _checksum(payload: list) -> str:
    canonical = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return sha256(canonical.encode("utf-8")).hexdigest()


def _json_save_store(
    records: Dict[ContentKey, DepositionRecord],
    path: Path = DEFAULT_STORE_PATH,
) -> Path:
    payload = _records_payload(records)
    document = {
        "version": STORE_VERSION,
        "checksum": _checksum(payload),
        "records": payload,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(
        json.dumps(document, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    _replace_with_retry(tmp_path, path)
    return path


def _json_load_store(path: Path = DEFAULT_STORE_PATH) -> Dict[ContentKey, DepositionRecord]:
    if not path.exists():
        return {}
    document = json.loads(path.read_text(encoding="utf-8"))
    if document.get("version") != STORE_VERSION:
        raise StoreIntegrityError(f"unknown store version: {document.get('version')!r}")
    payload = document.get("records", None)
    if not isinstance(payload, list):
        raise StoreIntegrityError("store records are not a list")
    if document.get("checksum") != _checksum(payload):
        raise StoreIntegrityError("store checksum mismatch: corrupted or edited")
    records: Dict[ContentKey, DepositionRecord] = {}
    for row in payload:
        raw_key = row["content_key"]
        key: ContentKey = (raw_key[0], raw_key[1], raw_key[2], bool(raw_key[3]))
        records[key] = DepositionRecord(
            record_id=record_id_for(key),
            content_key=key,
            strength=float(row["strength"]),
            win_count=int(row["win_count"]),
            lineage=tuple(
                LineageEntry(sentence_ref=e[0], slot_key=e[1], margin=float(e[2]))
                for e in row["lineage"]
            ),
        )
    return records


TYPE_STORE_VERSION = "type_store.v2"
DEFAULT_TYPE_STORE_PATH = REPO_ROOT / "memory_store" / "type_store.json"


def _json_save_type_store(
    records, relations, occurrences_by_surface, path: Path = DEFAULT_TYPE_STORE_PATH
) -> Path:
    """Persist type clusters, instance_of relations and member occurrence
    contexts (raw observations — recall must work from this file alone)."""

    flat_occurrences = sorted(
        (occ for members in occurrences_by_surface.values() for occ in members),
        key=lambda occ: occ.occurrence_ref,
    )
    payload = {
        "types": [
            {
                "type_id": r.type_id,
                "surface": r.surface,
                "member_refs": list(r.member_refs),
                "member_count": r.member_count,
                "mean_internal_similarity": r.mean_internal_similarity,
                "centroid": list(r.centroid),
            }
            for r in sorted(records, key=lambda r: r.type_id)
        ],
        "relations": [
            {
                "relation_id": rel.relation_id,
                "relation_type": rel.relation_type,
                "source_object_id": rel.source_object_id,
                "target_object_id": rel.target_object_id,
                "strength": rel.strength,
                "evidence": list(rel.evidence),
            }
            for rel in sorted(relations, key=lambda rel: rel.relation_id)
        ],
        "occurrences": [
            {
                "occurrence_ref": occ.occurrence_ref,
                "surface": occ.surface,
                "sentence_index": occ.sentence_index,
                "sentence_text": occ.sentence_text,
                "context_tokens": list(occ.context_tokens),
            }
            for occ in flat_occurrences
        ],
    }
    document = {
        "version": TYPE_STORE_VERSION,
        "checksum": _checksum(
            payload["types"] + payload["relations"] + payload["occurrences"]
        ),
        **payload,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(
        json.dumps(document, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    _replace_with_retry(tmp_path, path)
    return path


def _json_load_type_store(path: Path = DEFAULT_TYPE_STORE_PATH):
    """Load type records, relations and occurrence contexts; verify checksum."""

    from weilan.memory.type_clusters import TypeClusterRecord, TypeOccurrence
    from weilan.wir.relation import WirRelation

    if not path.exists():
        return (), (), {}
    document = json.loads(path.read_text(encoding="utf-8"))
    if document.get("version") != TYPE_STORE_VERSION:
        raise StoreIntegrityError(
            f"unknown type store version: {document.get('version')!r}"
        )
    types = document.get("types", None)
    relations = document.get("relations", None)
    occurrences = document.get("occurrences", None)
    if (
        not isinstance(types, list)
        or not isinstance(relations, list)
        or not isinstance(occurrences, list)
    ):
        raise StoreIntegrityError("type store sections are not lists")
    if document.get("checksum") != _checksum(types + relations + occurrences):
        raise StoreIntegrityError("type store checksum mismatch")
    records = tuple(
        TypeClusterRecord(
            type_id=row["type_id"],
            surface=row["surface"],
            member_refs=tuple(row["member_refs"]),
            member_count=int(row["member_count"]),
            mean_internal_similarity=float(row["mean_internal_similarity"]),
            centroid=tuple(row.get("centroid", ())),
        )
        for row in types
    )
    wir_relations = tuple(
        WirRelation(
            relation_id=row["relation_id"],
            relation_type=row["relation_type"],
            source_object_id=row["source_object_id"],
            target_object_id=row["target_object_id"],
            strength=float(row["strength"]),
            evidence=tuple(row["evidence"]),
        )
        for row in relations
    )
    occurrences_by_ref = {
        row["occurrence_ref"]: TypeOccurrence(
            occurrence_ref=row["occurrence_ref"],
            surface=row["surface"],
            sentence_index=int(row["sentence_index"]),
            sentence_text=row["sentence_text"],
            context_tokens=tuple(row["context_tokens"]),
        )
        for row in occurrences
    }
    return records, wir_relations, occurrences_by_ref


STREAM_STATE_VERSION = "stream_state.v1"


def _json_save_stream_state(
    cursor: int,
    texts,
    token_layers,
    recurrence_refs,
    path: Path,
) -> Path:
    """Persist the frame stream's whole sensation-side state (M4a).

    Resumability demands that nothing live only in memory: cursor, raw
    texts (observations), token layers and the recurrence sentence-sets
    all go to disk under one checksum."""

    payload = {
        "cursor": cursor,
        "items": [
            {"text": text, "tokens": list(tokens)}
            for text, tokens in zip(texts, token_layers)
        ],
        "recurrence": [
            {
                "key": list(key[:3]) + [bool(key[3])],
                "refs": sorted(refs),
            }
            for key, refs in sorted(recurrence_refs.items())
        ],
    }
    document = {
        "version": STREAM_STATE_VERSION,
        "checksum": _checksum(payload["items"] + payload["recurrence"]),
        **payload,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(
        json.dumps(document, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    _replace_with_retry(tmp_path, path)
    return path


def _json_load_stream_state(path: Path):
    """Load (cursor, texts, token_layers, recurrence_refs); verify checksum."""

    if not path.exists():
        return 0, [], [], {}
    document = json.loads(path.read_text(encoding="utf-8"))
    if document.get("version") != STREAM_STATE_VERSION:
        raise StoreIntegrityError(
            f"unknown stream state version: {document.get('version')!r}"
        )
    items = document.get("items", None)
    recurrence = document.get("recurrence", None)
    if not isinstance(items, list) or not isinstance(recurrence, list):
        raise StoreIntegrityError("stream state sections are not lists")
    if document.get("checksum") != _checksum(items + recurrence):
        raise StoreIntegrityError("stream state checksum mismatch")
    texts = [row["text"] for row in items]
    token_layers = [tuple(row["tokens"]) for row in items]
    refs = {
        (row["key"][0], row["key"][1], row["key"][2], bool(row["key"][3])):
            set(row["refs"])
        for row in recurrence
    }
    return int(document["cursor"]), texts, token_layers, refs


ONLINE_TYPE_STORE_VERSION = "online_type_store.v1"


def save_online_type_store(clusters, pending, seen, path: Path) -> Path:
    """Persist the online type former's whole state (TYPE-FORMATION-ONLINE-1):
    clusters (sum/count centroids + members), pending pools and seen counts —
    so a cold restart continues assigning bit-for-bit."""

    cluster_rows = []
    for surface in sorted(clusters):
        for cluster in clusters[surface]:
            cluster_rows.append(
                {
                    "surface": surface,
                    "cluster_id": cluster.cluster_id,
                    "vector_sum": list(cluster.vector_sum),
                    "count": cluster.count,
                    "member_refs": list(cluster.member_refs),
                    "member_contexts": [list(c) for c in cluster.member_contexts],
                    "source_sentences": list(cluster.source_sentences),
                }
            )
    pending_rows = []
    for surface in sorted(pending):
        for occ in pending[surface]:
            pending_rows.append(
                {
                    "occurrence_ref": occ.occurrence_ref,
                    "surface": occ.surface,
                    "sentence_index": occ.sentence_index,
                    "sentence_text": occ.sentence_text,
                    "context_tokens": list(occ.context_tokens),
                }
            )
    seen_rows = [[s, seen[s]] for s in sorted(seen)]
    payload = {"clusters": cluster_rows, "pending": pending_rows, "seen": seen_rows}
    document = {
        "version": ONLINE_TYPE_STORE_VERSION,
        "checksum": _checksum(cluster_rows + pending_rows + seen_rows),
        **payload,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(
        json.dumps(document, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    _replace_with_retry(tmp_path, path)
    return path


def load_online_type_store(path: Path):
    """Load (clusters, pending, seen); verify checksum."""

    from weilan.memory.online_type import OnlineCluster
    from weilan.memory.type_clusters import TypeOccurrence

    if not path.exists():
        return {}, {}, {}
    document = json.loads(path.read_text(encoding="utf-8"))
    if document.get("version") != ONLINE_TYPE_STORE_VERSION:
        raise StoreIntegrityError(
            f"unknown online type store version: {document.get('version')!r}"
        )
    cluster_rows = document.get("clusters", None)
    pending_rows = document.get("pending", None)
    seen_rows = document.get("seen", None)
    if (
        not isinstance(cluster_rows, list)
        or not isinstance(pending_rows, list)
        or not isinstance(seen_rows, list)
    ):
        raise StoreIntegrityError("online type store sections are not lists")
    if document.get("checksum") != _checksum(cluster_rows + pending_rows + seen_rows):
        raise StoreIntegrityError("online type store checksum mismatch")
    clusters: Dict = {}
    for row in cluster_rows:
        clusters.setdefault(row["surface"], []).append(
            OnlineCluster(
                cluster_id=row["cluster_id"],
                surface=row["surface"],
                vector_sum=tuple(row["vector_sum"]),
                count=int(row["count"]),
                member_refs=list(row["member_refs"]),
                member_contexts=[tuple(c) for c in row["member_contexts"]],
                source_sentences=list(row["source_sentences"]),
            )
        )
    pending: Dict = {}
    for row in pending_rows:
        pending.setdefault(row["surface"], []).append(
            TypeOccurrence(
                occurrence_ref=row["occurrence_ref"],
                surface=row["surface"],
                sentence_index=int(row["sentence_index"]),
                sentence_text=row["sentence_text"],
                context_tokens=tuple(row["context_tokens"]),
            )
        )
    seen = {row[0]: int(row[1]) for row in seen_rows}
    return clusters, pending, seen


# ---------------------------------------------------------------------------
# Public API dispatches to the active StorageBackend (WALL-1a). Default backend
# is JSON (the _json_* implementations above), so behavior is bit-for-bit
# unchanged until set_backend("dual"/"sqlite") is called.
# ---------------------------------------------------------------------------

def save_store(records, path=DEFAULT_STORE_PATH, dirty=None):
    from weilan.memory.storage_backend import get_backend
    return get_backend().save_store(records, path, dirty=dirty)


def load_store(path=DEFAULT_STORE_PATH):
    from weilan.memory.storage_backend import get_backend
    return get_backend().load_store(path)


def save_type_store(
    records,
    relations,
    occurrences_by_surface,
    path=DEFAULT_TYPE_STORE_PATH,
    dirty=None,
):
    import inspect

    from weilan.memory.storage_backend import get_backend
    save = get_backend().save_type_store
    parameters = inspect.signature(save).parameters.values()
    supports_dirty = any(
        parameter.name == "dirty"
        or parameter.kind == inspect.Parameter.VAR_KEYWORD
        for parameter in parameters
    )
    if not supports_dirty:
        return save(records, relations, occurrences_by_surface, path)
    return save(
        records,
        relations,
        occurrences_by_surface,
        path,
        dirty=dirty,
    )


def load_type_store(path=DEFAULT_TYPE_STORE_PATH):
    from weilan.memory.storage_backend import get_backend
    return get_backend().load_type_store(path)


def save_stream_state(cursor, texts, token_layers, recurrence_refs, path, dirty=None):
    from weilan.memory.storage_backend import get_backend
    return get_backend().save_stream_state(
        cursor, texts, token_layers, recurrence_refs, path, dirty=dirty
    )


def load_stream_state(path):
    from weilan.memory.storage_backend import get_backend
    return get_backend().load_stream_state(path)


def iter_stream_frames(path):
    from weilan.memory.storage_backend import get_backend
    return get_backend().iter_stream_frames(path)


def load_stream_frame(path, idx: int):
    from weilan.memory.storage_backend import get_backend
    return get_backend().load_stream_frame(path, idx)


def load_stream_window(path, start_idx: int):
    from weilan.memory.storage_backend import get_backend
    return get_backend().load_stream_window(path, start_idx)


def load_stream_cursor_recurrence(path):
    from weilan.memory.storage_backend import get_backend
    return get_backend().load_stream_cursor_recurrence(path)


def load_stream_cursor(path):
    from weilan.memory.storage_backend import get_backend
    return get_backend().load_stream_cursor(path)


def load_recurrence_refs(path, content_key):
    from weilan.memory.storage_backend import get_backend
    return get_backend().load_recurrence_refs(path, content_key)


def recurrence_count(path, content_key):
    from weilan.memory.storage_backend import get_backend
    return get_backend().recurrence_count(path, content_key)


def lineage_source_count(path, content_key):
    from weilan.memory.storage_backend import get_backend
    return get_backend().lineage_source_count(path, content_key)


__all__ = [
    "DEFAULT_STORE_PATH",
    "DEFAULT_TYPE_STORE_PATH",
    "ONLINE_TYPE_STORE_VERSION",
    "STORE_VERSION",
    "STREAM_STATE_VERSION",
    "TYPE_STORE_VERSION",
    "StoreIntegrityError",
    "load_online_type_store",
    "lineage_source_count",
    "load_store",
    "load_recurrence_refs",
    "load_stream_cursor",
    "iter_stream_frames",
    "load_stream_cursor_recurrence",
    "load_stream_frame",
    "load_stream_state",
    "load_stream_window",
    "load_type_store",
    "recurrence_count",
    "save_online_type_store",
    "save_store",
    "save_stream_state",
    "save_type_store",
]
