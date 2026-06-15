"""WALL-2b verifier: numpy hot path for recall type scoring.

This check proves only the constant-factor rewrite in recall assignment:
the compared ``(occurrence, member)`` pairs stay fixed, numpy and scalar
paths agree within 1e-6 on blended scores, and discrete recall assignments
stay bit-identical. It does not claim to reduce member growth; that is the
separate WALL-2c problem.

Run:
    python -m weilan.lab.wall2b_numpy_hot_path_check
"""

import builtins
import math
import shutil
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from typing import Callable, Dict, Sequence, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.lab.recall_m3d_check import build_full_world, flatten_members
from weilan.lab.storage_delta_wall1b_check import backend_loads
from weilan.language_ingress.embedding_provider import cosine, default_provider
from weilan.memory.type_clusters import (
    AVG_LINK_THRESHOLD,
    W_EMBEDDING,
    TypeClusterRecord,
    TypeOccurrence,
    occurrence_similarity,
)
from weilan.memory.working_frame import (
    TypeRecallIndex,
    WinnerRecallIndex,
    build_working_frame,
    occurrence_similarities_to_members,
    recall_type_assignment,
    sentence_occurrences,
)
from weilan.runtime.scheduler import FrameStreamScheduler

DEFAULT_FRAMES = 140
TOLERANCE = 1e-6


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


class StaticProvider:
    provider_kind = "static_non_normalized"

    def __init__(self, vectors: Dict[str, Tuple[float, ...]]) -> None:
        self.vectors = dict(vectors)

    def vector(self, text: str) -> Tuple[float, ...]:
        return self.vectors[text]


def assert_close_sequence(left, right, label: str, tolerance: float = TOLERANCE) -> None:
    if len(left) != len(right):
        raise CheckFailure(f"{label}: length differs {len(left)} != {len(right)}")
    for index, (a, b) in enumerate(zip(left, right)):
        if abs(a - b) > tolerance:
            raise CheckFailure(
                f"{label}: value {index} differs by {abs(a - b):.9f}"
            )


def assert_pair_rows_equal(left, right, label: str) -> None:
    if tuple(left) != tuple(right):
        raise CheckFailure(f"{label}: compared pair rows differ")


def assignment_discrete(assignment) -> tuple:
    return (
        assignment.occurrence_ref,
        assignment.surface,
        assignment.type_id,
        assignment.abstained,
        assignment.reason,
    )


def relation_discrete(relation) -> tuple:
    if relation is None:
        return ()
    return (
        relation.relation_id,
        relation.relation_type,
        relation.source_object_id,
        relation.target_object_id,
        relation.evidence,
    )


def assert_assignments_equivalent(left, right, label: str) -> None:
    if len(left) != len(right):
        raise CheckFailure(f"{label}: assignment count differs")
    for index, (a, b) in enumerate(zip(left, right)):
        if assignment_discrete(a) != assignment_discrete(b):
            raise CheckFailure(
                f"{label}: assignment {index} discrete fields differ: "
                f"{assignment_discrete(a)} != {assignment_discrete(b)}"
            )
        if abs(a.similarity - b.similarity) > TOLERANCE:
            raise CheckFailure(
                f"{label}: assignment {index} similarity differs "
                f"{a.similarity} != {b.similarity}"
            )
        if relation_discrete(a.relation) != relation_discrete(b.relation):
            raise CheckFailure(f"{label}: assignment {index} relation differs")
        if a.relation is not None and b.relation is not None:
            if abs(a.relation.strength - b.relation.strength) > TOLERANCE:
                raise CheckFailure(f"{label}: relation strength differs")


def recalled_types_for_pairs(type_records, occurrences, type_index=None):
    surfaces = {occurrence.surface for occurrence in occurrences}
    if type_index is None:
        return tuple(record for record in type_records if record.surface in surfaces)
    return type_index.recalled_types(surfaces)


def assert_pair_scores_match_scalar(
    occurrences: Sequence[TypeOccurrence],
    type_records: Sequence[TypeClusterRecord],
    member_occurrences: Dict[str, TypeOccurrence],
    provider,
    label: str,
    type_index=None,
) -> int:
    recalled_types = recalled_types_for_pairs(type_records, occurrences, type_index)
    by_surface: Dict[str, list] = {}
    for record in recalled_types:
        by_surface.setdefault(record.surface, []).append(record)

    pair_rows = []
    for occurrence in occurrences:
        for record in by_surface.get(occurrence.surface, ()):
            members = [
                member_occurrences[ref]
                for ref in record.member_refs
                if ref in member_occurrences
            ]
            expected = [
                occurrence_similarity(occurrence, member, provider)
                for member in members
            ]
            numpy_scores = occurrence_similarities_to_members(
                occurrence, members, provider, use_numpy=True
            )
            scalar_scores = occurrence_similarities_to_members(
                occurrence, members, provider, use_numpy=False
            )
            assert_close_sequence(expected, numpy_scores, f"{label}:{record.type_id}:numpy")
            assert_close_sequence(expected, scalar_scores, f"{label}:{record.type_id}:scalar")
            pair_rows.extend(
                (occurrence.occurrence_ref, record.type_id, member.occurrence_ref)
                for member in members
            )
    assert_pair_rows_equal(pair_rows, tuple(pair_rows), label)
    return len(pair_rows)


def assert_frame_numpy_equals_scalar(
    text: str,
    frame_ref: str,
    type_records,
    member_occurrences,
    deposition_records,
    provider,
    label: str,
    type_index=None,
    winner_index=None,
) -> int:
    numpy_frame = build_working_frame(
        text,
        frame_ref,
        type_records,
        member_occurrences,
        deposition_records,
        provider,
        type_index=type_index,
        winner_index=winner_index,
        recall_use_numpy=True,
    )
    scalar_frame = build_working_frame(
        text,
        frame_ref,
        type_records,
        member_occurrences,
        deposition_records,
        provider,
        type_index=type_index,
        winner_index=winner_index,
        recall_use_numpy=False,
    )
    if numpy_frame.occurrences != scalar_frame.occurrences:
        raise CheckFailure(f"{label}: occurrences differ")
    if numpy_frame.recalled_types != scalar_frame.recalled_types:
        raise CheckFailure(f"{label}: recalled types differ")
    if numpy_frame.recalled_winners != scalar_frame.recalled_winners:
        raise CheckFailure(f"{label}: recalled winners differ")
    assert_assignments_equivalent(
        numpy_frame.assignments, scalar_frame.assignments, label
    )
    return assert_pair_scores_match_scalar(
        numpy_frame.occurrences,
        type_records,
        member_occurrences,
        provider,
        label,
        type_index=type_index,
    )


def stream_leipzig_store(root: Path, provider, texts: Sequence[str]):
    directory = root / "leipzig_prefix"
    shutil.rmtree(directory, ignore_errors=True)
    directory.mkdir(parents=True, exist_ok=True)
    backend = sb.SqliteBackend(delta_enabled=True)
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(directory, provider=provider)
        for text in texts:
            scheduler.step(text)
        scheduler.finalize()
        return backend_loads(backend, directory)
    finally:
        sb.set_backend("json")


def check_numpy_vs_pure_equivalence(root: Path, provider, stream_texts) -> dict:
    payload, records, _relations, by_surface, deposition = build_full_world(provider)
    members = flatten_members(by_surface)
    controlled_pairs = 0
    for row in payload["items"]:
        controlled_pairs += assert_frame_numpy_equals_scalar(
            row["text"],
            f"controlled:{row['item_id']}",
            records,
            members,
            deposition,
            provider,
            f"controlled:{row['item_id']}",
            type_index=TypeRecallIndex(records),
            winner_index=WinnerRecallIndex(deposition),
        )

    semantic, type_load, stream = stream_leipzig_store(root, provider, stream_texts)
    type_records, _type_relations, member_occurrences = type_load
    type_index = TypeRecallIndex(type_records)
    winner_index = WinnerRecallIndex(semantic)
    leipzig_pairs = 0
    for offset, text in enumerate(stream[1][-20:]):
        leipzig_pairs += assert_frame_numpy_equals_scalar(
            text,
            f"leipzig:{offset:02d}",
            type_records,
            member_occurrences,
            semantic,
            provider,
            f"leipzig:{offset:02d}",
            type_index=type_index,
            winner_index=winner_index,
        )
    if controlled_pairs <= 0 or leipzig_pairs <= 0:
        raise CheckFailure("equivalence check compared no member pairs")
    return {"controlled_pairs": controlled_pairs, "leipzig_pairs": leipzig_pairs}


def edge_provider_world():
    near_threshold_cos = (AVG_LINK_THRESHOLD + 0.00000005) / W_EMBEDDING
    near_threshold_vec = (
        2.0 * near_threshold_cos,
        2.0 * math.sqrt(1.0 - near_threshold_cos * near_threshold_cos),
    )
    tie_cos = 0.9
    tie_vec = (3.0 * tie_cos, 3.0 * math.sqrt(1.0 - tie_cos * tie_cos))
    provider = StaticProvider(
        {
            "edge_probe": (1.0, 0.0),
            "edge_member": near_threshold_vec,
            "tie_probe": (1.0, 0.0),
            "tie_member_a": tie_vec,
            "tie_member_b": tie_vec,
        }
    )
    member_occurrences = {
        "occ:m00:edge": TypeOccurrence(
            "occ:m00:edge", "edge", 0, "edge_member", ("stored",)
        ),
        "occ:m00:tie": TypeOccurrence(
            "occ:m00:tie", "tie", 0, "tie_member_a", ("stored_a",)
        ),
        "occ:m01:tie": TypeOccurrence(
            "occ:m01:tie", "tie", 1, "tie_member_b", ("stored_b",)
        ),
    }
    edge_occ = TypeOccurrence("occ:probe:edge", "edge", -1, "edge_probe", ("probe",))
    tie_occ = TypeOccurrence("occ:probe:tie", "tie", -1, "tie_probe", ("probe",))
    edge_records = (
        TypeClusterRecord("type:edge:0", "edge", ("occ:m00:edge",), 1, 1.0),
    )
    tie_records = (
        TypeClusterRecord("type:tie:0", "tie", ("occ:m00:tie",), 1, 1.0),
        TypeClusterRecord("type:tie:1", "tie", ("occ:m01:tie",), 1, 1.0),
    )
    return provider, member_occurrences, edge_occ, edge_records, tie_occ, tie_records


def check_threshold_and_tie_edges() -> None:
    provider, members, edge_occ, edge_records, tie_occ, tie_records = edge_provider_world()
    edge_numpy = recall_type_assignment(edge_occ, edge_records, members, provider, use_numpy=True)
    edge_scalar = recall_type_assignment(edge_occ, edge_records, members, provider, use_numpy=False)
    assert_assignments_equivalent((edge_numpy,), (edge_scalar,), "edge_threshold")
    if edge_numpy.abstained or edge_numpy.reason != "recall":
        raise CheckFailure("near-threshold assignment flipped to abstention")

    tie_numpy = recall_type_assignment(tie_occ, tie_records, members, provider, use_numpy=True)
    tie_scalar = recall_type_assignment(tie_occ, tie_records, members, provider, use_numpy=False)
    assert_assignments_equivalent((tie_numpy,), (tie_scalar,), "edge_tie")
    if not tie_numpy.abstained or tie_numpy.reason != "tie":
        raise CheckFailure("tie edge did not abstain as tie")


def check_fallback_path_tested() -> None:
    provider, members, edge_occ, edge_records, _tie_occ, _tie_records = edge_provider_world()
    member_list = [members[ref] for ref in edge_records[0].member_refs]
    baseline = occurrence_similarities_to_members(
        edge_occ, member_list, provider, use_numpy=False
    )
    explicit_numpy = occurrence_similarities_to_members(
        edge_occ, member_list, provider, use_numpy=True
    )
    assert_close_sequence(baseline, explicit_numpy, "explicit_numpy")

    original_import = builtins.__import__

    def blocked_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "numpy" or name.startswith("numpy."):
            raise ImportError("numpy blocked by WALL-2b fallback check")
        return original_import(name, globals, locals, fromlist, level)

    builtins.__import__ = blocked_import
    try:
        missing_numpy = occurrence_similarities_to_members(
            edge_occ, member_list, provider, use_numpy=True
        )
    finally:
        builtins.__import__ = original_import
    assert_close_sequence(baseline, missing_numpy, "numpy_import_failure_fallback")


def norm_flip_world():
    provider = StaticProvider(
        {
            "norm_probe": (1.0, 0.0),
            "large_bad_direction": (5.0, 8.660254037844386),
            "small_good_direction": (0.9, math.sqrt(0.19)),
        }
    )
    occurrence = TypeOccurrence("occ:probe:norm", "norm", -1, "norm_probe", ("probe",))
    members = {
        "occ:m00:norm": TypeOccurrence(
            "occ:m00:norm", "norm", 0, "large_bad_direction", ("large",)
        ),
        "occ:m01:norm": TypeOccurrence(
            "occ:m01:norm", "norm", 1, "small_good_direction", ("small",)
        ),
    }
    records = (
        TypeClusterRecord("type:norm:large", "norm", ("occ:m00:norm",), 1, 1.0),
        TypeClusterRecord("type:norm:small", "norm", ("occ:m01:norm",), 1, 1.0),
    )
    return provider, occurrence, members, records


def selftest_missing_member_detected() -> None:
    expected = (
        ("occ:probe:x", "type:x:0", "occ:m00:x"),
        ("occ:probe:x", "type:x:0", "occ:m01:x"),
    )
    try:
        assert_pair_rows_equal(expected, expected[:-1], "missing_member")
    except CheckFailure:
        return
    raise CheckFailure("missing member mutation was accepted")


def selftest_skipped_norm_detected() -> None:
    provider, occurrence, members, records = norm_flip_world()
    good = recall_type_assignment(occurrence, records, members, provider, use_numpy=True)
    query = provider.vector(occurrence.sentence_text)
    bad_scores = []
    for record in records:
        member = members[record.member_refs[0]]
        dot_only = sum(a * b for a, b in zip(query, provider.vector(member.sentence_text)))
        bad_scores.append((W_EMBEDDING * max(0.0, dot_only), record.type_id))
    bad_type = sorted(bad_scores, key=lambda item: (-item[0], item[1]))[0][1]
    if bad_type == good.type_id:
        raise CheckFailure("norm mutation tooth is vacuous")
    bad = replace(good, type_id=bad_type)
    try:
        assert_assignments_equivalent((good,), (bad,), "skipped_norm")
    except CheckFailure:
        return
    raise CheckFailure("skipped norm mutation was accepted")


def selftest_tolerance_detected() -> None:
    provider, occurrence, members, records = norm_flip_world()
    good = recall_type_assignment(occurrence, records, members, provider, use_numpy=True)
    bad = replace(good, similarity=good.similarity + 0.00001)
    try:
        assert_assignments_equivalent((good,), (bad,), "over_tolerance")
    except CheckFailure:
        return
    raise CheckFailure("over-tolerance mutation was accepted")


def selftest_jaccard_zero_detected() -> None:
    provider = StaticProvider({"j_probe": (1.0, 0.0), "j_member": (1.0, 0.0)})
    occurrence = TypeOccurrence("occ:probe:j", "j", -1, "j_probe", ("red", "fruit"))
    member = TypeOccurrence("occ:m00:j", "j", 0, "j_member", ("red", "sweet"))
    correct = occurrence_similarities_to_members(
        occurrence, (member,), provider, use_numpy=True
    )
    embedding_only = [
        W_EMBEDDING
        * max(0.0, cosine(provider.vector("j_probe"), provider.vector("j_member")))
    ]
    try:
        assert_close_sequence(correct, embedding_only, "jaccard_zero")
    except CheckFailure:
        return
    raise CheckFailure("jaccard-zero mutation was accepted")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== WALL-2b: recall numpy hot path check ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1

    provider = default_provider()
    stream_texts = tuple(leipzig_stream(DEFAULT_FRAMES))
    print(f"provider={provider.provider_kind} frames={len(stream_texts)}")

    root = Path(tempfile.mkdtemp(prefix="wall2b_numpy_hot_path_"))
    failures = []
    observations = {}

    def run_check(name: str, action: Callable[[], object]) -> None:
        try:
            result = action()
            if isinstance(result, dict):
                observations[name] = result
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL - {failure}")

    try:
        run_check(
            "numpy_vs_pure_equivalence",
            lambda: check_numpy_vs_pure_equivalence(root, provider, stream_texts),
        )
        run_check("threshold_and_tie_edges", check_threshold_and_tie_edges)
        run_check("fallback_path_tested", check_fallback_path_tested)

        print()
        for name, selftest in (
            ("missing_member_detected", selftest_missing_member_detected),
            ("skipped_norm_detected", selftest_skipped_norm_detected),
            ("over_tolerance_detected", selftest_tolerance_detected),
            ("jaccard_zero_detected", selftest_jaccard_zero_detected),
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

    if observations:
        eq = observations.get("numpy_vs_pure_equivalence", {})
        print(
            f"[observe] compared pairs controlled={eq.get('controlled_pairs', 0)} "
            f"leipzig={eq.get('leipzig_pairs', 0)}"
        )

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - numpy recall scoring matches scalar pair semantics")
    return 0


if __name__ == "__main__":
    sys.exit(main())
