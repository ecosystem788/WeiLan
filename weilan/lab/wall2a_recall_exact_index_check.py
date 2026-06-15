"""WALL-2a verifier: exact recall index, bit-equivalent to full scan.

This check proves only exact bucket lookup for recall input selection:
surface -> type records and term -> recall-eligible winner records. It does not
claim numpy batching, ANN, persistent indexes, or reduced member similarity
calls.

Run:
    python -m weilan.lab.wall2a_recall_exact_index_check
"""

import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, Sequence, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.lab.recall_m3d_check import build_full_world, flatten_members
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.lab.wall2_recall_cost_probe import RecallCostMeters, run_stream as probe_run_stream
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.deposition import DepositionRecord, LineageEntry
from weilan.memory.working_frame import (
    TypeRecallIndex,
    WinnerRecallIndex,
    build_working_frame,
    recall_winner_records,
    sentence_occurrences,
)
from weilan.runtime.scheduler import FrameResult, FrameStreamScheduler

DEFAULT_FRAMES = 140


class CheckFailure(Exception):
    """Raised when indexed recall differs from the full-scan oracle."""


class DroppingTypeRecallIndex:
    def __init__(self, wrapped: TypeRecallIndex) -> None:
        self.wrapped = wrapped

    def recalled_types(self, surfaces):
        records = self.wrapped.recalled_types(surfaces)
        return records[1:] if records else records


class EmptyWinnerRecallIndex(WinnerRecallIndex):
    def recalled_winners(self, terms):
        return ()

    def candidate_keys(self, terms):
        return set()


class BrokenUpdateWinnerRecallIndex(WinnerRecallIndex):
    def upsert(self, key, record) -> None:
        self._records[key] = record
        self._remove_key(key)


class ReversedWinnerRecallIndex(WinnerRecallIndex):
    def recalled_winners(self, terms):
        records = list(super().recalled_winners(terms))
        return tuple(reversed(records))


def fresh_dir(root: Path, name: str) -> Path:
    path = root / name
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)
    return path


def frame_signature(frame) -> tuple:
    return (
        frame.occurrences,
        frame.recalled_types,
        frame.recalled_winners,
        frame.assignments,
    )


def assert_frame_equal(full, indexed, label: str) -> None:
    if frame_signature(full) != frame_signature(indexed):
        raise CheckFailure(f"{label}: indexed frame differs from full scan")


def result_signature(result: FrameResult) -> tuple:
    return (
        result.frame_index,
        result.sentence_ref,
        result.text,
        result.slot_results,
        result.deposited_records,
        result.reclustered,
        result.assignments,
        result.recall_supports,
    )


def run_scheduler(directory: Path, backend, provider, texts: Sequence[str], *,
                  recall_index_enabled: bool) -> Tuple[FrameResult, ...]:
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(
            directory,
            provider=provider,
            recall_index_enabled=recall_index_enabled,
        )
        results = []
        for text in texts:
            results.append(scheduler.step(text))
        scheduler.finalize()
        return tuple(results)
    finally:
        sb.set_backend("json")


def leipzig_texts(count: int) -> Tuple[str, ...]:
    return tuple(leipzig_stream(count))


def check_working_frame_exact_equivalence(root: Path, provider, stream_texts) -> None:
    payload, records, _relations, by_surface, deposition = build_full_world(provider)
    members = flatten_members(by_surface)
    type_index = TypeRecallIndex(records)
    winner_index = WinnerRecallIndex(deposition)
    checked = 0
    for row in payload["items"]:
        full = build_working_frame(row["text"], "controlled", records, members, deposition, provider)
        indexed = build_working_frame(
            row["text"],
            "controlled",
            records,
            members,
            deposition,
            provider,
            type_index=type_index,
            winner_index=winner_index,
        )
        assert_frame_equal(full, indexed, f"controlled:{row['item_id']}")
        checked += 1

    directory = fresh_dir(root, "leipzig_frame_world")
    backend = sb.SqliteBackend(delta_enabled=True)
    run_scheduler(directory, backend, provider, stream_texts, recall_index_enabled=True)
    semantic, type_load, stream = backend_loads(backend, directory)
    type_records, _type_relations, member_occurrences = type_load
    type_index = TypeRecallIndex(type_records)
    winner_index = WinnerRecallIndex(semantic)
    texts = stream[1]
    for offset, text in enumerate(texts[-20:]):
        ref = f"leipzig{offset:02d}"
        full = build_working_frame(text, ref, type_records, member_occurrences, semantic, provider)
        indexed = build_working_frame(
            text,
            ref,
            type_records,
            member_occurrences,
            semantic,
            provider,
            type_index=type_index,
            winner_index=winner_index,
        )
        assert_frame_equal(full, indexed, f"leipzig:{offset}")
        checked += 1
    if checked == 0:
        raise CheckFailure("no frames checked")


def check_scheduler_exact_equivalence(root: Path, provider, stream_texts) -> None:
    full_dir = fresh_dir(root, "scheduler_full_scan")
    indexed_dir = fresh_dir(root, "scheduler_indexed")
    full_backend = sb.SqliteBackend(delta_enabled=True)
    indexed_backend = sb.SqliteBackend(delta_enabled=True)
    full_results = run_scheduler(
        full_dir, full_backend, provider, stream_texts, recall_index_enabled=False
    )
    indexed_results = run_scheduler(
        indexed_dir, indexed_backend, provider, stream_texts, recall_index_enabled=True
    )
    if tuple(map(result_signature, full_results)) != tuple(map(result_signature, indexed_results)):
        raise CheckFailure("FrameResult stream differs between full scan and indexed recall")
    compare_loads(
        backend_loads(full_backend, full_dir),
        backend_loads(indexed_backend, indexed_dir),
    )


def check_candidate_scan_reduced(root: Path, provider, stream_texts) -> None:
    full_meters = RecallCostMeters()
    indexed_meters = RecallCostMeters()
    probe_run_stream(
        fresh_dir(root, "scan_full"),
        sb.SqliteBackend(delta_enabled=True),
        provider,
        stream_texts,
        meters=full_meters,
        recall_index_enabled=False,
    )
    probe_run_stream(
        fresh_dir(root, "scan_indexed"),
        sb.SqliteBackend(delta_enabled=True),
        provider,
        stream_texts,
        meters=indexed_meters,
        recall_index_enabled=True,
    )
    full_type = full_meters.counts["type_records_scanned"]
    indexed_type = indexed_meters.counts["type_records_scanned"]
    full_winner = full_meters.counts["deposition_records_scanned"]
    indexed_winner = indexed_meters.counts["deposition_records_scanned"]
    if not (0 < indexed_type < full_type):
        raise CheckFailure(f"type scan not reduced: indexed={indexed_type} full={full_type}")
    if not (0 < indexed_winner < full_winner):
        raise CheckFailure(
            f"winner scan not reduced: indexed={indexed_winner} full={full_winner}"
        )
    if indexed_meters.counts["similarity_calls"] != full_meters.counts["similarity_calls"]:
        raise CheckFailure("2a changed member similarity call count")


def two_source_record(key, first="sentence:s00:a", second="sentence:s01:b"):
    return DepositionRecord(
        record_id=f"rec:{key[0]}:{key[1]}:{key[2]}:{'neg' if key[3] else 'pos'}",
        content_key=key,
        strength=2.0,
        win_count=2,
        lineage=(
            LineageEntry(first, "slot", 1.0),
            LineageEntry(second, "slot", 1.0),
        ),
    )


def one_source_record(key):
    return DepositionRecord(
        record_id=f"rec:{key[0]}:{key[1]}:{key[2]}:{'neg' if key[3] else 'pos'}",
        content_key=key,
        strength=1.0,
        win_count=1,
        lineage=(LineageEntry("sentence:s00:a", "slot", 1.0),),
    )


def assert_dirty_update_visible(index_class=WinnerRecallIndex) -> None:
    key = ("agent_of", "小猫", "追", False)
    index = index_class({key: one_source_record(key)})
    if index.recalled_winners({"小猫", "追"}):
        raise CheckFailure("single-source record entered winner index")
    index.upsert(key, two_source_record(key))
    winners = index.recalled_winners({"小猫", "追"})
    if len(winners) != 1 or winners[0].content_key != key:
        raise CheckFailure("eligible dirty record not visible in winner index")


def assert_winner_index_exact(index) -> None:
    first = ("agent_of", "小猫", "追", False)
    second = ("patient_of", "小球", "追", False)
    records = {
        second: two_source_record(second, "sentence:s00:b", "sentence:s01:c"),
        first: two_source_record(first, "sentence:s00:a", "sentence:s01:b"),
    }
    index = index(records)
    occurrences = sentence_occurrences("小猫 追 小球", "probe")
    full = recall_winner_records(occurrences, records)
    indexed = index.recalled_winners({occ.surface for occ in occurrences})
    if full != indexed:
        raise CheckFailure("winner index order/dedup differs from full scan")


def selftest_missing_surface_bucket_detected(provider) -> None:
    payload, records, _relations, by_surface, deposition = build_full_world(provider)
    members = flatten_members(by_surface)
    good = TypeRecallIndex(records)
    bad = DroppingTypeRecallIndex(good)
    winner_index = WinnerRecallIndex(deposition)
    for row in payload["items"]:
        full = build_working_frame(row["text"], "mut", records, members, deposition, provider)
        if not full.recalled_types:
            continue
        try:
            indexed = build_working_frame(
                row["text"],
                "mut",
                records,
                members,
                deposition,
                provider,
                type_index=bad,
                winner_index=winner_index,
            )
            assert_frame_equal(full, indexed, "missing surface bucket")
        except CheckFailure:
            return
    raise CheckFailure("missing surface bucket mutation had no recalled type to drop")


def selftest_missing_winner_bucket_detected(provider) -> None:
    payload, records, _relations, by_surface, deposition = build_full_world(provider)
    members = flatten_members(by_surface)
    type_index = TypeRecallIndex(records)
    bad = EmptyWinnerRecallIndex(deposition)
    for row in payload["items"]:
        full = build_working_frame(row["text"], "mut", records, members, deposition, provider)
        if not full.recalled_winners:
            continue
        try:
            indexed = build_working_frame(
                row["text"],
                "mut",
                records,
                members,
                deposition,
                provider,
                type_index=type_index,
                winner_index=bad,
            )
            assert_frame_equal(full, indexed, "missing winner bucket")
        except CheckFailure:
            return
    raise CheckFailure("missing winner bucket mutation had no recalled winner to drop")


def selftest_dirty_update_detected() -> None:
    try:
        assert_dirty_update_visible(BrokenUpdateWinnerRecallIndex)
    except CheckFailure:
        return
    raise CheckFailure("broken dirty eligible update was accepted")


def selftest_order_dedup_detected() -> None:
    try:
        assert_winner_index_exact(ReversedWinnerRecallIndex)
    except CheckFailure:
        return
    raise CheckFailure("bad winner ordering was accepted")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== WALL-2a: recall exact index check ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    stream_texts = leipzig_texts(DEFAULT_FRAMES)
    print(f"provider={provider.provider_kind} frames={len(stream_texts)}")

    root = Path(tempfile.mkdtemp(prefix="wall2a_recall_index_"))
    failures = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL - {failure}")

    try:
        run_check(
            "working_frame_exact_equivalence",
            lambda: check_working_frame_exact_equivalence(root, provider, stream_texts),
        )
        run_check(
            "scheduler_exact_equivalence",
            lambda: check_scheduler_exact_equivalence(root, provider, stream_texts),
        )
        run_check(
            "candidate_scan_reduced",
            lambda: check_candidate_scan_reduced(root, provider, stream_texts),
        )
        run_check("dirty_update_visible", assert_dirty_update_visible)

        print()
        for name, selftest in (
            ("missing_surface_bucket_detected", lambda: selftest_missing_surface_bucket_detected(provider)),
            ("missing_winner_bucket_detected", lambda: selftest_missing_winner_bucket_detected(provider)),
            ("dirty_update_detected", selftest_dirty_update_detected),
            ("order_dedup_detected", selftest_order_dedup_detected),
        ):
            try:
                selftest()
                print(f"[self-test] {name}: PASS (bad input rejected)")
            except CheckFailure as failure:
                failures.append(f"self-test {name}: {failure}")
                print(f"[self-test] {name}: FAIL - {failure}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS - exact recall index matches full scan and reduces store scans")
    return 0


if __name__ == "__main__":
    sys.exit(main())
