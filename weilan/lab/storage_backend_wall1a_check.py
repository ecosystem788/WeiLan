"""M6a-PERF-WALL-1a check: storage_backends_agree — the SQLite shadow stores the
SAME 微澜 as JSON, bit-for-bit.

Stream the 42 controlled items through the scheduler under the DUAL backend
(writes JSON + SQLite together), then load each of the three stores from BOTH
backends and compare bit-for-bit across the seven fields the spec nails:
semantic records, type records, member occurrences, stream cursor, texts,
token_layers, recurrence_refs (plus instance_of relations). Any single
divergence in lineage / strength / type relation / recurrence ref is RED.

This is WALL-1a's load-bearing falsifiable check: "prove the new warehouse and
the old warehouse hold the same organism" before any主链 switch. Storage
equivalence does not depend on the embedding model, so this runs under either
provider.

Self-tests:
  - comparator_has_teeth — the comparator flags differing records (not vacuous).
  - tamper_detected — a hand-edited SQLite row is caught (checksum), not absorbed.

Run:
    python -m weilan.lab.storage_backend_wall1a_check
"""

import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Callable, List

import weilan.memory.storage_backend as sb
from weilan.lab.eval_20_8d import load_items
from weilan.language_ingress.embedding_provider import default_provider
from weilan.runtime.scheduler import (
    SEMANTIC_STORE_NAME, STREAM_STATE_NAME, TYPE_STORE_NAME, FrameStreamScheduler,
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def build_dual_state(work: Path, provider) -> None:
    """Stream the controlled exam under the dual backend (JSON + SQLite both written)."""

    sb.set_backend("dual")
    try:
        scheduler = FrameStreamScheduler(work, provider=provider)
        for item in load_items():
            scheduler.step(item.text)
        scheduler.finalize()
    finally:
        sb.set_backend("json")


def compare_loads(j_sem, q_sem, j_type, q_type, j_stream, q_stream) -> None:
    if j_sem != q_sem:
        raise CheckFailure("semantic records differ")
    if j_type[0] != q_type[0]:
        raise CheckFailure("type records differ")
    if j_type[1] != q_type[1]:
        raise CheckFailure("instance_of relations differ")
    if j_type[2] != q_type[2]:
        raise CheckFailure("member occurrences differ")
    if j_stream[0] != q_stream[0]:
        raise CheckFailure("stream cursor differ")
    if j_stream[1] != q_stream[1]:
        raise CheckFailure("texts differ")
    if j_stream[2] != q_stream[2]:
        raise CheckFailure("token_layers differ")
    if j_stream[3] != q_stream[3]:
        raise CheckFailure("recurrence_refs differ")


def check_backends_agree(work: Path) -> None:
    j, q = sb.JsonBackend(), sb.SqliteBackend()
    compare_loads(
        j.load_store(work / SEMANTIC_STORE_NAME),
        q.load_store(work / SEMANTIC_STORE_NAME),
        j.load_type_store(work / TYPE_STORE_NAME),
        q.load_type_store(work / TYPE_STORE_NAME),
        j.load_stream_state(work / STREAM_STATE_NAME),
        q.load_stream_state(work / STREAM_STATE_NAME),
    )


def selftest_comparator_has_teeth() -> None:
    try:
        compare_loads(
            {("agent_of", "a", "b", False): None}, {},
            ((), (), {}), ((), (), {}),
            (0, [], [], {}), (0, [], [], {}),
        )
    except CheckFailure:
        return
    raise CheckFailure("comparator blind to differing records")


def selftest_tamper_detected(work: Path) -> None:
    db = sb.SqliteBackend()._db(work / SEMANTIC_STORE_NAME)
    tampered_dir = work.parent / "wall1a_tamper"
    shutil.rmtree(tampered_dir, ignore_errors=True)
    tampered_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(db, tampered_dir / "store.db")
    conn = sqlite3.connect(str(tampered_dir / "store.db"))
    conn.execute(
        "UPDATE records SET strength=999.0 WHERE rowid IN (SELECT rowid FROM records LIMIT 1)"
    )
    conn.commit()
    conn.close()
    try:
        sb.SqliteBackend().load_store(tampered_dir / SEMANTIC_STORE_NAME)
    except sb.StorageIntegrityError:
        shutil.rmtree(tampered_dir, ignore_errors=True)
        return
    raise CheckFailure("tampered sqlite records loaded without detection")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6a-PERF-WALL-1a: storage_backends_agree ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind} (storage equivalence is model-independent)")

    work = Path(tempfile.mkdtemp(prefix="wall1a_check_"))
    build_dual_state(work, provider)

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("storage_backends_agree", lambda: check_backends_agree(work))

    for name, selftest in (
        ("comparator_has_teeth", selftest_comparator_has_teeth),
        ("tamper_detected", lambda: selftest_tamper_detected(work)),
    ):
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    shutil.rmtree(work, ignore_errors=True)
    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS — sqlite shadow holds the same 微澜 as json (bit-for-bit)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
