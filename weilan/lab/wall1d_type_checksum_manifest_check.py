"""WALL-1d verifier: type_store full checksum -> row_hash manifest (incremental).

The cut replaces the per-recluster O(all-rows) `_canonical_checksum` over the
whole type store with per-table row_hash manifests (row_count + keys_xor),
maintained incrementally on the dirty-surface write path. This check holds it to:

1. Manifest mode and full-checksum mode persist BIT-IDENTICAL type stores
   (the cut changes how integrity is computed, never the data).
2. Manifest mode actually drops the full 'checksum' and writes per-table
   manifests (the incremental gain is real, not cosmetic).
3. Cold resume stays bit-identical.
4. Two-layer integrity, each tooth isolating ONE layer:
     field_tamper -> row_hash      (① content; keys_xor is key-level and misses it)
     ghost_insert -> row_count     (② set; inserted row carries a CORRECT row_hash so ① passes)
     row_delete   -> row_count     (②)
     key_swap     -> keys_xor      (② delete+insert keeps count, swaps the key)
5. Integrity metadata guard: load_type_store 拒绝裸读。
     三张 manifest 全在 -> manifest mode(逐行 row_hash + manifest 双校验)
     三张 manifest 全不在 + checksum 在 -> legacy fallback(全量 checksum 校验)
     三张 manifest 全不在 + checksum 不在 -> StorageIntegrityError(拒绝裸读)
     部分 manifest -> StorageIntegrityError(拒绝半套账本)
6. Fallback: legacy store (有 checksum 无 manifest) 可加载,dirty save 回退全量重建。

Run:
    python -m weilan.lab.wall1d_type_checksum_manifest_check
"""

import json
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict

import weilan.memory.storage_backend as sb
from weilan.memory.storage_backend import _occ_row_hash
from weilan.lab.eval_20_8d import load_items
from weilan.lab.real_stream_m4c_check import slice_texts
from weilan.lab.wall1c_type_store_delta_check import FullTypeBackend
from weilan.language_ingress.embedding_provider import HashFallbackProvider
from weilan.runtime.scheduler import TYPE_STORE_NAME, FrameStreamScheduler


class CheckFailure(Exception):
    """Raised when a WALL-1d claim does not hold."""


def exam_stream():
    controlled = tuple(item.text for item in load_items())
    return controlled + tuple(slice_texts()[:80])


def fresh_dir(root: Path, name: str) -> Path:
    path = root / name
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)
    return path


def run_stream(directory: Path, backend, texts, provider) -> None:
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(
            directory, provider=provider,
            active_window_frames=10, recurrence_externalized=True,
        )
        for text in texts:
            scheduler.step(text)
        scheduler.finalize()
    finally:
        sb.set_backend("json")


def type_meta_keys(backend, directory: Path) -> set:
    conn = sqlite3.connect(str(backend._db(directory / TYPE_STORE_NAME)))
    try:
        return {k for (k,) in conn.execute("SELECT k FROM type_meta")}
    finally:
        conn.close()


def check_bit_equal(root: Path, provider) -> Dict:
    # full path (every recluster a full type save, manifest rebuilt) vs the
    # dirty-surface delta path (manifest maintained incrementally). Bit-equal
    # data AND a clean load on both proves the delta's incremental manifest
    # (remove old / add new per dirty surface) equals the full rebuild.
    texts = exam_stream()
    full_dir = fresh_dir(root, "full_path")
    delta_dir = fresh_dir(root, "delta_path")
    full_backend = FullTypeBackend(delta_enabled=True)
    delta_backend = sb.SqliteBackend(delta_enabled=True)
    run_stream(full_dir, full_backend, texts, provider)
    run_stream(delta_dir, delta_backend, texts, provider)

    full_load = full_backend.load_type_store(full_dir / TYPE_STORE_NAME)
    delta_load = delta_backend.load_type_store(delta_dir / TYPE_STORE_NAME)
    if full_load != delta_load:
        raise CheckFailure("full-path vs delta-path type store differ (data not bit-equal)")

    manifest_keys = type_meta_keys(delta_backend, delta_dir)
    if not {"manifest:types", "manifest:occurrences", "manifest:relations"} <= manifest_keys:
        raise CheckFailure("delta mode did not write per-table manifests")
    if "checksum" in manifest_keys:
        raise CheckFailure("manifest mode left a full 'checksum' (no incremental gain)")
    return {"texts": texts, "expected": delta_load, "manifest_dir": delta_dir}


def check_resume_bit_equal(root: Path, provider, texts, expected) -> None:
    directory = fresh_dir(root, "resume")
    backend = sb.SqliteBackend(delta_enabled=True)
    sb.set_backend(backend)
    try:
        partial = FrameStreamScheduler(
            directory, provider=provider,
            active_window_frames=10, recurrence_externalized=True,
        )
        for text in texts[:70]:
            partial.step(text)
        cold = FrameStreamScheduler(
            directory, provider=provider,
            active_window_frames=10, recurrence_externalized=True,
        )
        for text in texts[cold.cursor:]:
            cold.step(text)
        cold.finalize()
    finally:
        sb.set_backend("json")
    if backend.load_type_store(directory / TYPE_STORE_NAME) != expected:
        raise CheckFailure("resume type store differs from one-shot")


def selftest_tamper(manifest_dir: Path, mutation: str) -> None:
    target = manifest_dir.parent / f"w1d_tooth_{mutation}"
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy2(manifest_dir / "store.db", target / "store.db")
    conn = sqlite3.connect(str(target / "store.db"))
    oref, surface, sidx, stext, ctx, _rhash = conn.execute(
        "SELECT occurrence_ref,surface,sentence_index,sentence_text,context_tokens,row_hash"
        " FROM occurrences ORDER BY occurrence_ref LIMIT 1"
    ).fetchone()
    if mutation == "field_tamper":
        # content changed, row_hash column left stale -> layer ① catches.
        conn.execute(
            "UPDATE occurrences SET sentence_text=? WHERE occurrence_ref=?",
            (stext + "X", oref),
        )
    elif mutation == "ghost_insert":
        # CORRECT row_hash (① passes) but a new key -> manifest row_count ② catches.
        ghost = "occ:s99:幽灵"
        conn.execute(
            "INSERT INTO occurrences VALUES(?,?,?,?,?,?)",
            (ghost, surface, 99, "幽灵句。", "[]",
             _occ_row_hash(ghost, surface, 99, "幽灵句。", [])),
        )
    elif mutation == "row_delete":
        conn.execute("DELETE FROM occurrences WHERE occurrence_ref=?", (oref,))
    elif mutation == "key_swap":
        # delete one + insert a different key with CORRECT row_hash: count stays,
        # keys_xor flips -> ② keys_xor catches (① passes on the new row).
        conn.execute("DELETE FROM occurrences WHERE occurrence_ref=?", (oref,))
        swap = oref + ":swap"
        conn.execute(
            "INSERT INTO occurrences VALUES(?,?,?,?,?,?)",
            (swap, surface, sidx, stext, ctx,
             _occ_row_hash(swap, surface, sidx, stext, json.loads(ctx))),
        )
    else:
        conn.close()
        raise CheckFailure(f"unknown mutation: {mutation}")
    conn.commit()
    conn.close()
    try:
        sb.SqliteBackend().load_type_store(target / TYPE_STORE_NAME)
    except sb.StorageIntegrityError:
        shutil.rmtree(target, ignore_errors=True)
        return
    raise CheckFailure(f"{mutation} loaded without integrity rejection")


def check_legacy_with_checksum(root: Path, provider) -> None:
    """Tooth: legacy_no_manifest_with_checksum.
    A pre-1d store has full 'checksum' but no per-table manifests. Load must
    succeed (legacy checksum path). A dirty save over it must fallback-full
    and rebuild manifests."""
    directory = fresh_dir(root, "legacy_checksum")
    backend = sb.SqliteBackend(delta_enabled=True)
    run_stream(directory, backend, tuple(item.text for item in load_items()), provider)
    before = backend.load_type_store(directory / TYPE_STORE_NAME)

    # Simulate a pre-1d store: inject a full checksum, then strip manifests.
    records, relations, occ = before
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
    occs = [{"occurrence_ref": o.occurrence_ref, "surface": o.surface,
             "sentence_index": o.sentence_index,
             "sentence_text": o.sentence_text,
             "context_tokens": list(o.context_tokens)}
            for o in occ.values()]
    full_checksum = sb._canonical_checksum(tps + rels + occs)

    db = backend._db(directory / TYPE_STORE_NAME)
    conn = sqlite3.connect(str(db))
    conn.execute("DELETE FROM type_meta WHERE k LIKE 'manifest:%'")
    conn.execute("INSERT OR REPLACE INTO type_meta VALUES('checksum', ?)",
                 (full_checksum,))
    conn.commit()
    conn.close()
    # legacy mode: checksum present, no manifests -> load via checksum verify.
    if backend.load_type_store(directory / TYPE_STORE_NAME) != before:
        raise CheckFailure("load over a legacy (checksum-only) store changed the data")

    occ_by_surface: Dict[str, list] = {}
    for occurrence in occ.values():
        occ_by_surface.setdefault(occurrence.surface, []).append(occurrence)
    some_surface = next(iter(occ_by_surface))
    sb.set_backend(backend)
    try:
        backend.save_type_store(
            records, relations, occ_by_surface,
            directory / TYPE_STORE_NAME, dirty={some_surface},
        )
    finally:
        sb.set_backend("json")
    if backend.last_write_stats["type"]["mode"] != "fallback_full":
        raise CheckFailure("dirty save over missing manifest did not fall back to full")
    if backend.load_type_store(directory / TYPE_STORE_NAME) != before:
        raise CheckFailure("fallback-full rebuild changed the store")
    if "manifest:types" not in type_meta_keys(backend, directory):
        raise CheckFailure("fallback-full did not rebuild manifests")


def check_stripped_manifest_no_checksum(root: Path, provider, manifest_dir: Path) -> None:
    """Tooth: stripped_manifest_without_checksum.
    A manifest-mode DB (no full checksum) has its manifests deleted. Load must
    raise StorageIntegrityError — naked read is not allowed. Partial manifest
    deletion must also be rejected."""
    # --- All manifests gone, no checksum -> StorageIntegrityError ---
    target_full = root / "w1d_stripped_full"
    shutil.rmtree(target_full, ignore_errors=True)
    target_full.mkdir(parents=True)
    shutil.copy2(manifest_dir / "store.db", target_full / "store.db")
    conn = sqlite3.connect(str(target_full / "store.db"))
    conn.execute("DELETE FROM type_meta WHERE k LIKE 'manifest:%'")
    conn.commit()
    conn.close()
    try:
        sb.SqliteBackend().load_type_store(target_full / TYPE_STORE_NAME)
    except sb.StorageIntegrityError:
        pass
    else:
        raise CheckFailure("stripped manifests (no checksum) loaded without rejection")
    shutil.rmtree(target_full, ignore_errors=True)

    # --- Partial manifest (only 'types' kept) -> StorageIntegrityError ---
    target_partial = root / "w1d_stripped_partial"
    shutil.rmtree(target_partial, ignore_errors=True)
    target_partial.mkdir(parents=True)
    shutil.copy2(manifest_dir / "store.db", target_partial / "store.db")
    conn = sqlite3.connect(str(target_partial / "store.db"))
    conn.execute("DELETE FROM type_meta WHERE k IN ('manifest:relations', 'manifest:occurrences')")
    conn.commit()
    conn.close()
    try:
        sb.SqliteBackend().load_type_store(target_partial / TYPE_STORE_NAME)
    except sb.StorageIntegrityError:
        pass
    else:
        raise CheckFailure("partial manifests loaded without rejection")
    shutil.rmtree(target_partial, ignore_errors=True)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6a-WALL-1d: type_store checksum -> row_hash manifest ==")
    provider = HashFallbackProvider()
    root = Path(tempfile.mkdtemp(prefix="wall1d_manifest_"))
    failures = []

    def run_check(name: str, action: Callable[[], object]):
        try:
            result = action()
            print(f"[check] {name}: PASS")
            return result
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL - {failure}")
            return None

    bit = run_check("full_vs_manifest_bit_equal", lambda: check_bit_equal(root, provider))
    if bit is not None:
        run_check(
            "resume_bit_equal",
            lambda: check_resume_bit_equal(root, provider, bit["texts"], bit["expected"]),
        )
    run_check("legacy_no_manifest_with_checksum",
              lambda: check_legacy_with_checksum(root, provider))
    if bit is not None:
        run_check("stripped_manifest_without_checksum",
                  lambda: check_stripped_manifest_no_checksum(
                      root, provider, bit["manifest_dir"]))

    if bit is not None:
        manifest_dir = bit["manifest_dir"]
        for mutation in ("field_tamper", "ghost_insert", "row_delete", "key_swap"):
            try:
                selftest_tamper(manifest_dir, mutation)
                print(f"[self-test] {mutation}_caught: PASS (bad input rejected)")
            except CheckFailure as failure:
                failures.append(f"self-test {mutation}: {failure}")
                print(f"[self-test] {mutation}_caught: FAIL - {failure}")

    shutil.rmtree(root, ignore_errors=True)
    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS - manifest is bit-equal, incremental, and two-layer tamper-proof")
    return 0


if __name__ == "__main__":
    sys.exit(main())
