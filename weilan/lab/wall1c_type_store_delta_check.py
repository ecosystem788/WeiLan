"""WALL-1c verifier: occurrence reuse + dirty-surface type-store delta.

The check holds the cut to four claims:

1. Full member-text fetch and occurrence reuse persist bit-identical stores.
2. Reuse fetches only new member text, not every historical member.
3. SQLite delta rewrites whole dirty surfaces and leaves clean surfaces alone.
4. Cold resume and the member-average recall seam remain bit-identical.

Mutation self-tests exercise forced old-member fetch, wrong-ref reuse, missing
new-member text, stale surface rows, ghost rows, and checksum corruption.

Run:
    python -m weilan.lab.wall1c_type_store_delta_check
"""

import shutil
import sqlite3
import sys
import tempfile
import time
from pathlib import Path
from typing import Callable, Dict, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.eval_20_8d import load_items
from weilan.lab.real_stream_m4c_check import slice_texts
from weilan.language_ingress.embedding_provider import HashFallbackProvider
from weilan.memory.type_clusters import (
    INSTANCE_OF_RELATION_TYPE,
    TypeClusterRecord,
    TypeOccurrence,
)
from weilan.runtime.scheduler import (
    SEMANTIC_STORE_NAME,
    STREAM_STATE_NAME,
    TYPE_STORE_NAME,
    FrameStreamScheduler,
)
from weilan.wir.relation import WirRelation


class CheckFailure(Exception):
    """Raised when a WALL-1c claim does not hold."""


class MeasuredScheduler(FrameStreamScheduler):
    """Counts recluster member demand and actual frame-text fetches."""

    force_full_fetch = False

    def __init__(self, *args, **kwargs):
        self.recluster_member_total = 0
        self.frame_text_fetch_count = 0
        self.frame_text_query_seconds = 0.0
        super().__init__(*args, **kwargs)

    def _frame_text(self, global_idx: int) -> str:
        started = time.perf_counter()
        try:
            self.frame_text_fetch_count += 1
            return super()._frame_text(global_idx)
        finally:
            self.frame_text_query_seconds += time.perf_counter() - started

    def recluster(self) -> None:
        self.recluster_member_total += sum(
            len(cluster.member_refs)
            for bucket in self._online.clusters.values()
            for cluster in bucket
        )
        if self.force_full_fetch:
            self.member_occurrences = {}
        super().recluster()


class FullFetchScheduler(MeasuredScheduler):
    force_full_fetch = True


class MissingNewTextScheduler(MeasuredScheduler):
    def _frame_text(self, global_idx: int) -> str:
        self.frame_text_fetch_count += 1
        return ""


class FullTypeBackend(sb.SqliteBackend):
    """Keep semantic/stream delta active while forcing type snapshots full."""

    def save_type_store(
        self, records, relations, occurrences_by_surface, path, dirty=None
    ):
        return self._save_type_store_full(
            records,
            relations,
            occurrences_by_surface,
            path,
            mode="full",
        )


def exam_stream() -> Tuple[str, ...]:
    controlled = tuple(item.text for item in load_items())
    return controlled + tuple(slice_texts()[:80])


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
    if left != right:
        raise CheckFailure("backend cold reads differ")


def compare_type_loads(left, right) -> None:
    if left != right:
        raise CheckFailure("type-store cold reads differ")


def run_stream(
    directory: Path,
    backend,
    scheduler_cls,
    texts,
    provider,
    recall_use_member_avg: bool = False,
):
    sb.set_backend(backend)
    try:
        scheduler = scheduler_cls(
            directory,
            provider=provider,
            active_window_frames=10,
            recurrence_externalized=True,
            recall_use_member_avg=recall_use_member_avg,
        )
        for text in texts:
            scheduler.step(text)
        scheduler.finalize()
        return scheduler
    finally:
        sb.set_backend("json")


def type_row_writes(backend) -> int:
    return sum(
        int(stat.get("row_writes", 0))
        for stat in backend.write_history
        if stat.get("store") == "type"
    )


def assert_reuse_efficiency(scheduler: MeasuredScheduler) -> None:
    if scheduler.recluster_member_total <= 0:
        raise CheckFailure("recluster member count is vacuous")
    if not scheduler.frame_text_fetch_count < scheduler.recluster_member_total:
        raise CheckFailure(
            "occurrence reuse did not reduce frame-text fetches: "
            f"fetch={scheduler.frame_text_fetch_count} "
            f"members={scheduler.recluster_member_total}"
        )


def check_stream_equivalence(root: Path, provider) -> Dict:
    texts = exam_stream()
    full_dir = fresh_dir(root, "full")
    delta_dir = fresh_dir(root, "reuse_delta")
    full_backend = FullTypeBackend(delta_enabled=True)
    delta_backend = sb.SqliteBackend(delta_enabled=True)

    full = run_stream(
        full_dir, full_backend, FullFetchScheduler, texts, provider
    )
    reused = run_stream(
        delta_dir, delta_backend, MeasuredScheduler, texts, provider
    )
    compare_loads(
        backend_loads(full_backend, full_dir),
        backend_loads(delta_backend, delta_dir),
    )
    assert_reuse_efficiency(reused)
    if full.frame_text_fetch_count != full.recluster_member_total:
        raise CheckFailure("full-fetch oracle did not fetch every recluster member")
    if not reused.frame_text_fetch_count < full.frame_text_fetch_count:
        raise CheckFailure("reuse fetch count is not below the full-fetch oracle")
    if not reused.frame_text_query_seconds < full.frame_text_query_seconds:
        raise CheckFailure("reuse frame-text query time is not below full fetch")

    full_rows = type_row_writes(full_backend)
    delta_rows = type_row_writes(delta_backend)
    if not delta_rows < full_rows:
        raise CheckFailure(
            f"type delta writes are not lower: delta={delta_rows} full={full_rows}"
        )
    if not any(
        stat.get("store") == "type" and stat.get("mode") == "delta"
        for stat in delta_backend.write_history
    ):
        raise CheckFailure("type store never entered delta mode")
    return {
        "texts": texts,
        "full_loads": backend_loads(full_backend, full_dir),
        "full_fetch": full.frame_text_fetch_count,
        "reuse_fetch": reused.frame_text_fetch_count,
        "member_total": reused.recluster_member_total,
        "full_query_s": full.frame_text_query_seconds,
        "reuse_query_s": reused.frame_text_query_seconds,
        "full_rows": full_rows,
        "delta_rows": delta_rows,
    }


def check_resume_equivalence(root: Path, provider, texts, expected_loads) -> None:
    directory = fresh_dir(root, "resume")
    backend = sb.SqliteBackend(delta_enabled=True)
    split = 70
    sb.set_backend(backend)
    try:
        partial = MeasuredScheduler(
            directory,
            provider=provider,
            active_window_frames=10,
            recurrence_externalized=True,
        )
        for text in texts[:split]:
            partial.step(text)
        cold = MeasuredScheduler(
            directory,
            provider=provider,
            active_window_frames=10,
            recurrence_externalized=True,
        )
        for text in texts[cold.cursor:]:
            cold.step(text)
        cold.finalize()
    finally:
        sb.set_backend("json")
    compare_loads(expected_loads, backend_loads(backend, directory))


def fixture_state(reordered: bool = False):
    clean_occ = TypeOccurrence("occ:s00:鸟", "鸟", 0, "鸟飞。", ("飞",))
    clean_record = TypeClusterRecord(
        "online:鸟:0", "鸟", (clean_occ.occurrence_ref,), 1, 1.0, (1.0, 0.0)
    )
    clean_relation = relation(clean_occ.occurrence_ref, clean_record.type_id)

    a0 = TypeOccurrence("occ:s01:苹果", "苹果", 1, "苹果很甜。", ("甜",))
    a1 = TypeOccurrence("occ:s02:苹果", "苹果", 2, "苹果公司发布产品。", ("公司", "发布", "产品"))
    a2 = TypeOccurrence("occ:s03:苹果", "苹果", 3, "这个苹果很重。", ("这个", "重"))
    a3 = TypeOccurrence("occ:s04:苹果", "苹果", 4, "苹果公司股价上涨。", ("公司", "股价", "上涨"))
    if reordered:
        apple_records = (
            TypeClusterRecord(
                "online:苹果:0", "苹果", (a1.occurrence_ref, a3.occurrence_ref),
                2, 0.8, (0.0, 1.0),
            ),
            TypeClusterRecord(
                "online:苹果:1", "苹果", (a0.occurrence_ref,), 1, 1.0, (1.0, 0.0)
            ),
        )
        apple_occurrences = (a0, a1, a3)
    else:
        apple_records = (
            TypeClusterRecord(
                "online:苹果:0", "苹果", (a0.occurrence_ref, a2.occurrence_ref),
                2, 0.7, (1.0, 0.0),
            ),
            TypeClusterRecord(
                "online:苹果:1", "苹果", (a1.occurrence_ref,), 1, 1.0, (0.0, 1.0)
            ),
        )
        apple_occurrences = (a0, a1, a2)
    target_by_ref = {
        ref: record.type_id
        for record in apple_records
        for ref in record.member_refs
    }
    apple_relations = tuple(
        relation(occ.occurrence_ref, target_by_ref[occ.occurrence_ref])
        for occ in apple_occurrences
    )
    return (
        (clean_record,) + apple_records,
        (clean_relation,) + apple_relations,
        {"鸟": (clean_occ,), "苹果": apple_occurrences},
    )


def relation(source: str, target: str) -> WirRelation:
    return WirRelation(
        relation_id=f"rel:instance_of:{source}:{target}",
        relation_type=INSTANCE_OF_RELATION_TYPE,
        source_object_id=source,
        target_object_id=target,
        strength=1.0,
        evidence=(f"online_member_of={target}", "provisional"),
    )


def clean_surface_rows(db: Path):
    conn = sqlite3.connect(str(db))
    try:
        return (
            tuple(conn.execute("SELECT * FROM types WHERE surface='鸟' ORDER BY type_id")),
            tuple(conn.execute(
                "SELECT * FROM occurrences WHERE surface='鸟' ORDER BY occurrence_ref"
            )),
            tuple(conn.execute(
                "SELECT * FROM relations WHERE source_object_id='occ:s00:鸟'"
                " OR target_object_id='online:鸟:0' ORDER BY relation_id"
            )),
        )
    finally:
        conn.close()


def check_surface_delta(root: Path) -> Dict:
    delta_dir = fresh_dir(root, "surface_delta")
    full_dir = fresh_dir(root, "surface_full")
    fallback_dir = fresh_dir(root, "surface_fallback")
    initial = fixture_state(False)
    current = fixture_state(True)
    delta = sb.SqliteBackend(delta_enabled=True)
    full = sb.SqliteBackend(delta_enabled=False)
    fallback = sb.SqliteBackend(delta_enabled=True)

    delta.save_type_store(*initial, delta_dir / TYPE_STORE_NAME)
    clean_before = clean_surface_rows(delta._db(delta_dir / TYPE_STORE_NAME))
    delta.save_type_store(
        *current, delta_dir / TYPE_STORE_NAME, dirty={"苹果"}
    )
    clean_after = clean_surface_rows(delta._db(delta_dir / TYPE_STORE_NAME))
    if clean_before != clean_after:
        raise CheckFailure("non-dirty surface rows were touched")

    full.save_type_store(*current, full_dir / TYPE_STORE_NAME)
    compare_type_loads(
        delta.load_type_store(delta_dir / TYPE_STORE_NAME),
        full.load_type_store(full_dir / TYPE_STORE_NAME),
    )
    loaded = delta.load_type_store(delta_dir / TYPE_STORE_NAME)
    if "occ:s03:苹果" in loaded[2]:
        raise CheckFailure("old occurrence survived dirty-surface rewrite")
    if any(rel.source_object_id == "occ:s03:苹果" for rel in loaded[1]):
        raise CheckFailure("old relation survived dirty-surface rewrite")

    fallback.save_type_store(
        *current, fallback_dir / TYPE_STORE_NAME, dirty={"苹果"}
    )
    if fallback.last_write_stats["type"]["mode"] != "fallback_full":
        raise CheckFailure("missing type tables did not fall back to full save")
    compare_type_loads(
        fallback.load_type_store(fallback_dir / TYPE_STORE_NAME),
        full.load_type_store(full_dir / TYPE_STORE_NAME),
    )
    return {
        "delta_dir": delta_dir,
        "full_type": full.load_type_store(full_dir / TYPE_STORE_NAME),
        "delta_stats": dict(delta.last_write_stats["type"]),
    }


def check_member_avg_seam(root: Path, provider) -> None:
    texts = tuple(item.text for item in load_items()) * 2
    full_dir = fresh_dir(root, "member_avg_full")
    reuse_dir = fresh_dir(root, "member_avg_reuse")
    full_backend = FullTypeBackend(delta_enabled=True)
    reuse_backend = sb.SqliteBackend(delta_enabled=True)
    run_stream(
        full_dir, full_backend, FullFetchScheduler, texts, provider,
        recall_use_member_avg=True,
    )
    run_stream(
        reuse_dir, reuse_backend, MeasuredScheduler, texts, provider,
        recall_use_member_avg=True,
    )
    compare_loads(
        backend_loads(full_backend, full_dir),
        backend_loads(reuse_backend, reuse_dir),
    )


def selftest_forced_fetch_rejected(root: Path, provider) -> None:
    directory = fresh_dir(root, "tooth_forced_fetch")
    scheduler = run_stream(
        directory,
        FullTypeBackend(delta_enabled=True),
        FullFetchScheduler,
        tuple(item.text for item in load_items()) * 2,
        provider,
    )
    try:
        assert_reuse_efficiency(scheduler)
    except CheckFailure:
        return
    raise CheckFailure("reuse performance guard accepted full historical fetch")


def selftest_wrong_ref_reuse(root: Path, provider) -> None:
    texts = tuple(item.text for item in load_items()) * 3
    clean_dir = fresh_dir(root, "tooth_wrong_ref_clean")
    bad_dir = fresh_dir(root, "tooth_wrong_ref_bad")
    clean_backend = sb.SqliteBackend(delta_enabled=True)
    bad_backend = sb.SqliteBackend(delta_enabled=True)
    run_stream(clean_dir, clean_backend, MeasuredScheduler, texts, provider)

    sb.set_backend(bad_backend)
    try:
        bad = MeasuredScheduler(
            bad_dir,
            provider=provider,
            active_window_frames=10,
            recurrence_externalized=True,
        )
        for text in texts[:50]:
            bad.step(text)
        refs = sorted(bad.member_occurrences)
        if len(refs) < 2:
            raise CheckFailure("wrong-ref mutation setup has fewer than two members")
        bad.member_occurrences[refs[0]] = bad.member_occurrences[refs[1]]
        for text in texts[50:]:
            bad.step(text)
        bad.finalize()
    finally:
        sb.set_backend("json")
    try:
        compare_type_loads(
            clean_backend.load_type_store(clean_dir / TYPE_STORE_NAME),
            bad_backend.load_type_store(bad_dir / TYPE_STORE_NAME),
        )
    except (CheckFailure, sb.StorageIntegrityError):
        return
    raise CheckFailure("wrong-ref occurrence reuse escaped equivalence comparison")


def selftest_missing_new_text(root: Path, provider) -> None:
    texts = tuple(item.text for item in load_items()) * 2
    clean_dir = fresh_dir(root, "tooth_new_text_clean")
    bad_dir = fresh_dir(root, "tooth_new_text_bad")
    clean_backend = sb.SqliteBackend(delta_enabled=True)
    bad_backend = sb.SqliteBackend(delta_enabled=True)
    run_stream(clean_dir, clean_backend, MeasuredScheduler, texts, provider)
    run_stream(bad_dir, bad_backend, MissingNewTextScheduler, texts, provider)
    try:
        compare_type_loads(
            clean_backend.load_type_store(clean_dir / TYPE_STORE_NAME),
            bad_backend.load_type_store(bad_dir / TYPE_STORE_NAME),
        )
    except CheckFailure:
        return
    raise CheckFailure("missing sentence_text for new refs escaped comparison")


def selftest_sqlite_tamper(surface_result: Dict, mutation: str) -> None:
    source = surface_result["delta_dir"]
    target = source.parent / f"tooth_{mutation}"
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source / "store.db", target / "store.db")
    conn = sqlite3.connect(str(target / "store.db"))
    # WALL-1d: type_store gained a row_hash column per table (6/7 cols) and moved
    # from a full 'checksum' to row_hash manifests. Ghost rows carry a bogus
    # row_hash (caught by load layer ①); field_tamper edits content without
    # touching row_hash (also ①; the full 'checksum' key no longer exists).
    if mutation == "ghost_occurrence":
        conn.execute(
            "INSERT INTO occurrences VALUES(?,?,?,?,?,?)",
            ("occ:s99:苹果", "苹果", 99, "幽灵苹果。", "[]", "x"),
        )
    elif mutation == "ghost_relation":
        conn.execute(
            "INSERT INTO relations VALUES(?,?,?,?,?,?,?)",
            (
                "rel:ghost",
                INSTANCE_OF_RELATION_TYPE,
                "occ:s99:苹果",
                "online:苹果:0",
                1.0,
                "[]",
                "x",
            ),
        )
    elif mutation == "stale_cluster":
        conn.execute(
            "INSERT INTO types VALUES(?,?,?,?,?,?,?)",
            ("online:苹果:9", "苹果", 1, 1.0, '["occ:s03:苹果"]', "[]", "x"),
        )
    elif mutation == "field_tamper":
        conn.execute(
            "UPDATE occurrences SET sentence_text='篡改内容'"
            " WHERE occurrence_ref=(SELECT occurrence_ref FROM occurrences"
            " ORDER BY occurrence_ref LIMIT 1)"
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


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6a-WALL-1c: occurrence reuse + dirty-surface type delta ==")
    provider = HashFallbackProvider()
    root = Path(tempfile.mkdtemp(prefix="wall1c_delta_"))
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

    stream_result = run_check(
        "full_vs_reuse_delta_bit_equal",
        lambda: check_stream_equivalence(root, provider),
    )
    if stream_result is not None:
        print(
            "  [observe] frame_text fetch "
            f"{stream_result['full_fetch']} -> {stream_result['reuse_fetch']} "
            f"of members={stream_result['member_total']}; "
            f"query_s {stream_result['full_query_s']:.4f} -> "
            f"{stream_result['reuse_query_s']:.4f}; "
            f"type row_writes {stream_result['full_rows']} -> "
            f"{stream_result['delta_rows']}"
        )
        run_check(
            "resume_bit_equal",
            lambda: check_resume_equivalence(
                root,
                provider,
                stream_result["texts"],
                stream_result["full_loads"],
            ),
        )
    surface_result = run_check(
        "dirty_surface_whole_rewrite",
        lambda: check_surface_delta(root),
    )
    run_check(
        "member_avg_seam_bit_equal",
        lambda: check_member_avg_seam(root, provider),
    )

    selftests = (
        ("forced_old_fetch_caught", lambda: selftest_forced_fetch_rejected(root, provider)),
        ("wrong_ref_reuse_caught", lambda: selftest_wrong_ref_reuse(root, provider)),
        ("missing_new_text_caught", lambda: selftest_missing_new_text(root, provider)),
    )
    if surface_result is not None:
        selftests += tuple(
            (
                f"{mutation}_caught",
                lambda mutation=mutation: selftest_sqlite_tamper(
                    surface_result, mutation
                ),
            )
            for mutation in (
                "ghost_occurrence",
                "ghost_relation",
                "stale_cluster",
                "field_tamper",
            )
        )
    for name, action in selftests:
        try:
            action()
            print(f"[self-test] {name}: PASS (bad path rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL - {failure}")

    shutil.rmtree(root, ignore_errors=True)
    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(
        "RESULT: PASS - old occurrence text is reused and SQLite rewrites "
        "only whole dirty surfaces"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
