"""Persistent store for deposition records, with tamper detection.

Single JSON file under memory_store/ (a rebuildable, gitignored artifact).
The payload carries a checksum over the canonical record serialization;
loading verifies it, so silent corruption or hand-editing is caught instead
of absorbed. Atomic write (tmp + replace) prevents torn states.

This module touches only the system's own store file. It never reads the
corpus and never sees annotations.
"""

import json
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


def save_store(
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
    tmp_path.replace(path)
    return path


def load_store(path: Path = DEFAULT_STORE_PATH) -> Dict[ContentKey, DepositionRecord]:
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


def save_type_store(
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
    tmp_path.replace(path)
    return path


def load_type_store(path: Path = DEFAULT_TYPE_STORE_PATH):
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


__all__ = [
    "DEFAULT_STORE_PATH",
    "DEFAULT_TYPE_STORE_PATH",
    "STORE_VERSION",
    "TYPE_STORE_VERSION",
    "StoreIntegrityError",
    "load_store",
    "load_type_store",
    "save_store",
    "save_type_store",
]
