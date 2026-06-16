"""WALL-2c-shadow verifier: centroid recall representative, shadow only.

This diagnostic compares the current recall type scorer (member-average) with
the pre-registered V1 centroid representative:

    score_v1 = W_EMBEDDING * max(0, cosine(query, centroid))
               + W_SYMBOLIC * mean_jaccard(query_context, member_contexts)

It does not change the main recall path. The scheduler instrumentation calls
the original ``_recall_assignments`` and returns it unchanged, while recording
what centroid scoring would have done at the same point in the stream.

Run:
    python -m weilan.lab.wall2c_shadow_check
    python -m weilan.lab.wall2c_shadow_check --frames 500
"""

import json
import shutil
import sys
import tempfile
from collections import Counter
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass
from math import ceil
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.eval_20_8d import load_items, run_leave_one_out
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.lab.recall_loop_m4b_check import (
    HISTORY_A_IDS,
    HISTORY_B_IDS,
    PASS_MIN_NONFAIL,
    PASS_MIN_STRONG,
    POLYSEMY_SURFACE,
    PROBES,
    score_pairs,
    texts_by_id,
)
from weilan.lab.recall_m3d_check import (
    PASS_LINE as M3D_PASS_LINE,
    build_full_world,
    flatten_members,
    load_payload,
    transfer_verdict,
)
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.language_ingress.embedding_provider import cosine, default_provider
from weilan.memory.type_clusters import (
    AVG_LINK_THRESHOLD,
    W_EMBEDDING,
    W_SYMBOLIC,
    TypeClusterRecord,
    TypeOccurrence,
    _jaccard,
    build_type_clusters,
    occurrence_similarities_to_members,
)
from weilan.memory.working_frame import (
    RecallAssignment,
    TypeRecallIndex,
    _TIE_EPSILON,
    sentence_occurrences,
)
from weilan.runtime.scheduler import (
    FrameStreamScheduler,
    PERSIST_INTERVAL,
)

DEFAULT_FRAMES = 2000
OUTPUT_PATH = Path("memory_store") / "wall2c_shadow.json"
NEAR_BOUNDARY_EPS = 1e-6


class ShadowFailure(Exception):
    """Raised when a required shadow invariant does not hold."""


@dataclass(frozen=True)
class ShadowVerdict:
    occurrence_ref: str
    surface: str
    type_id: Optional[str]
    score: float
    abstained: bool
    reason: str
    raw_best_score: float
    near_boundary: bool


@dataclass(frozen=True)
class ShadowComparison:
    world: str
    frame_ref: str
    occurrence_ref: str
    surface: str
    current_type_id: Optional[str]
    centroid_type_id: Optional[str]
    current_reason: str
    centroid_reason: str
    current_abstained: bool
    centroid_abstained: bool
    current_score: float
    centroid_score: float
    abs_delta: float
    flip_category: str
    near_boundary_flip: bool

    def fingerprint(self) -> tuple:
        return (
            self.world,
            self.frame_ref,
            self.occurrence_ref,
            self.surface,
            self.current_type_id,
            self.centroid_type_id,
            self.current_reason,
            self.centroid_reason,
            self.current_abstained,
            self.centroid_abstained,
            round(self.current_score, 12),
            round(self.centroid_score, 12),
            self.flip_category,
            self.near_boundary_flip,
        )


def percentile(values: Sequence[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, ceil(q * len(ordered)) - 1))
    return ordered[index]


def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def vector_mean(vectors: Sequence[Tuple[float, ...]]) -> Tuple[float, ...]:
    if not vectors:
        return ()
    count = len(vectors)
    return tuple(sum(parts) / count for parts in zip(*vectors))


def available_members(
    record: TypeClusterRecord,
    member_occurrences: Dict[str, TypeOccurrence],
) -> Tuple[TypeOccurrence, ...]:
    return tuple(
        member_occurrences[ref]
        for ref in record.member_refs
        if ref in member_occurrences
    )


def centroid_score(
    occurrence: TypeOccurrence,
    record: TypeClusterRecord,
    members: Tuple[TypeOccurrence, ...],
    provider,
    centroid_cache: Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]],
) -> float:
    cache_key = (record.type_id, tuple(member.occurrence_ref for member in members))
    centroid = centroid_cache.get(cache_key)
    if centroid is None:
        centroid = vector_mean(
            tuple(provider.vector(member.sentence_text) for member in members)
        )
        centroid_cache[cache_key] = centroid
    emb = max(0.0, cosine(provider.vector(occurrence.sentence_text), centroid))
    sym = mean(
        [_jaccard(occurrence.context_tokens, member.context_tokens) for member in members]
    )
    return W_EMBEDDING * emb + W_SYMBOLIC * sym


def current_score(
    occurrence: TypeOccurrence,
    members: Tuple[TypeOccurrence, ...],
    provider,
) -> float:
    sims = occurrence_similarities_to_members(
        occurrence, members, provider, use_numpy=True
    )
    return mean(sims)


def is_near_boundary(scored: Sequence[Tuple[float, str]]) -> bool:
    if not scored:
        return False
    ordered = sorted(scored, key=lambda pair: (-pair[0], pair[1]))
    best = ordered[0][0]
    if abs(best - AVG_LINK_THRESHOLD) <= NEAR_BOUNDARY_EPS:
        return True
    if len(ordered) > 1 and abs(best - ordered[1][0]) <= NEAR_BOUNDARY_EPS:
        return True
    return False


def decide(
    occurrence: TypeOccurrence,
    scored: Sequence[Tuple[float, str]],
) -> ShadowVerdict:
    if not scored:
        return ShadowVerdict(
            occurrence_ref=occurrence.occurrence_ref,
            surface=occurrence.surface,
            type_id=None,
            score=0.0,
            abstained=True,
            reason="no_stored_types",
            raw_best_score=0.0,
            near_boundary=False,
        )
    ordered = sorted(scored, key=lambda pair: (-pair[0], pair[1]))
    best_score, best_type = ordered[0]
    near = is_near_boundary(ordered)
    if best_score < AVG_LINK_THRESHOLD:
        return ShadowVerdict(
            occurrence.occurrence_ref,
            occurrence.surface,
            None,
            round(best_score, 6),
            True,
            "below_threshold",
            best_score,
            near,
        )
    if len(ordered) > 1 and ordered[1][0] >= best_score - _TIE_EPSILON:
        return ShadowVerdict(
            occurrence.occurrence_ref,
            occurrence.surface,
            None,
            round(best_score, 6),
            True,
            "tie",
            best_score,
            near,
        )
    return ShadowVerdict(
        occurrence.occurrence_ref,
        occurrence.surface,
        best_type,
        round(best_score, 6),
        False,
        "recall",
        best_score,
        near,
    )


def flip_category(current: ShadowVerdict, centroid: ShadowVerdict) -> str:
    if (
        current.type_id == centroid.type_id
        and current.abstained == centroid.abstained
        and current.reason == centroid.reason
    ):
        return "same_type"
    if not current.abstained and centroid.abstained:
        return "assign_to_abstain"
    if current.abstained and not centroid.abstained:
        return "abstain_to_assign"
    if (
        not current.abstained
        and not centroid.abstained
        and current.type_id != centroid.type_id
    ):
        return "assign_to_other"
    return "abstain_reason_change"


def score_occurrence(
    occurrence: TypeOccurrence,
    surface_types: Sequence[TypeClusterRecord],
    member_occurrences: Dict[str, TypeOccurrence],
    provider,
    centroid_cache: Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]],
) -> Tuple[ShadowVerdict, ShadowVerdict]:
    current_scored: List[Tuple[float, str]] = []
    centroid_scored: List[Tuple[float, str]] = []
    for record in surface_types:
        members = available_members(record, member_occurrences)
        if not members:
            continue
        current_scored.append((current_score(occurrence, members, provider), record.type_id))
        centroid_scored.append(
            (
                centroid_score(occurrence, record, members, provider, centroid_cache),
                record.type_id,
            )
        )
    return decide(occurrence, current_scored), decide(occurrence, centroid_scored)


def score_occurrence_centroid(
    occurrence: TypeOccurrence,
    surface_types: Sequence[TypeClusterRecord],
    member_occurrences: Dict[str, TypeOccurrence],
    provider,
    centroid_cache: Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]],
) -> ShadowVerdict:
    centroid_scored: List[Tuple[float, str]] = []
    for record in surface_types:
        members = available_members(record, member_occurrences)
        if not members:
            continue
        centroid_scored.append(
            (
                centroid_score(occurrence, record, members, provider, centroid_cache),
                record.type_id,
            )
        )
    return decide(occurrence, centroid_scored)


def verdict_from_main_assignment(assignment: RecallAssignment) -> ShadowVerdict:
    near = (
        assignment.reason in {"below_threshold", "tie"}
        or abs(assignment.similarity - AVG_LINK_THRESHOLD) <= NEAR_BOUNDARY_EPS
    )
    return ShadowVerdict(
        occurrence_ref=assignment.occurrence_ref,
        surface=assignment.surface,
        type_id=assignment.type_id,
        score=assignment.similarity,
        abstained=assignment.abstained,
        reason=assignment.reason,
        raw_best_score=assignment.similarity,
        near_boundary=near,
    )


def compare_text(
    world: str,
    text: str,
    frame_ref: str,
    type_records: Sequence[TypeClusterRecord],
    member_occurrences: Dict[str, TypeOccurrence],
    provider,
    type_index: Optional[TypeRecallIndex] = None,
    centroid_cache: Optional[Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]]] = None,
) -> Tuple[Tuple[ShadowVerdict, ...], Tuple[ShadowVerdict, ...], List[ShadowComparison]]:
    occurrences = sentence_occurrences(text, frame_ref)
    surfaces = {occurrence.surface for occurrence in occurrences}
    recalled_types = (
        tuple(record for record in type_records if record.surface in surfaces)
        if type_index is None
        else type_index.recalled_types(surfaces)
    )
    by_surface: Dict[str, List[TypeClusterRecord]] = {}
    for record in recalled_types:
        by_surface.setdefault(record.surface, []).append(record)

    current_verdicts: List[ShadowVerdict] = []
    centroid_verdicts: List[ShadowVerdict] = []
    comparisons: List[ShadowComparison] = []
    if centroid_cache is None:
        centroid_cache = {}
    for occurrence in occurrences:
        current, centroid = score_occurrence(
            occurrence,
            by_surface.get(occurrence.surface, ()),
            member_occurrences,
            provider,
            centroid_cache,
        )
        current_verdicts.append(current)
        centroid_verdicts.append(centroid)
        category = flip_category(current, centroid)
        comparisons.append(
            ShadowComparison(
                world=world,
                frame_ref=frame_ref,
                occurrence_ref=occurrence.occurrence_ref,
                surface=occurrence.surface,
                current_type_id=current.type_id,
                centroid_type_id=centroid.type_id,
                current_reason=current.reason,
                centroid_reason=centroid.reason,
                current_abstained=current.abstained,
                centroid_abstained=centroid.abstained,
                current_score=current.raw_best_score,
                centroid_score=centroid.raw_best_score,
                abs_delta=abs(current.raw_best_score - centroid.raw_best_score),
                flip_category=category,
                near_boundary_flip=(
                    category != "same_type"
                    and (current.near_boundary or centroid.near_boundary)
                ),
            )
        )
    return tuple(current_verdicts), tuple(centroid_verdicts), comparisons


def compare_text_against_main(
    world: str,
    text: str,
    frame_ref: str,
    type_records: Sequence[TypeClusterRecord],
    member_occurrences: Dict[str, TypeOccurrence],
    provider,
    main_assignments: Tuple[RecallAssignment, ...],
    type_index: Optional[TypeRecallIndex] = None,
    centroid_cache: Optional[Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]]] = None,
) -> List[ShadowComparison]:
    occurrences = sentence_occurrences(text, frame_ref)
    surfaces = {occurrence.surface for occurrence in occurrences}
    recalled_types = (
        tuple(record for record in type_records if record.surface in surfaces)
        if type_index is None
        else type_index.recalled_types(surfaces)
    )
    by_surface: Dict[str, List[TypeClusterRecord]] = {}
    for record in recalled_types:
        by_surface.setdefault(record.surface, []).append(record)
    if centroid_cache is None:
        centroid_cache = {}

    by_ref = {
        assignment.occurrence_ref: verdict_from_main_assignment(assignment)
        for assignment in main_assignments
    }
    comparisons: List[ShadowComparison] = []
    for occurrence in occurrences:
        current = by_ref.get(occurrence.occurrence_ref)
        if current is None:
            raise ShadowFailure(f"missing main assignment for {occurrence.occurrence_ref}")
        centroid = score_occurrence_centroid(
            occurrence,
            by_surface.get(occurrence.surface, ()),
            member_occurrences,
            provider,
            centroid_cache,
        )
        category = flip_category(current, centroid)
        comparisons.append(
            ShadowComparison(
                world=world,
                frame_ref=frame_ref,
                occurrence_ref=occurrence.occurrence_ref,
                surface=occurrence.surface,
                current_type_id=current.type_id,
                centroid_type_id=centroid.type_id,
                current_reason=current.reason,
                centroid_reason=centroid.reason,
                current_abstained=current.abstained,
                centroid_abstained=centroid.abstained,
                current_score=current.raw_best_score,
                centroid_score=centroid.raw_best_score,
                abs_delta=abs(current.raw_best_score - centroid.raw_best_score),
                flip_category=category,
                near_boundary_flip=(
                    category != "same_type"
                    and (current.near_boundary or centroid.near_boundary)
                ),
            )
        )
    return comparisons


@contextmanager
def instrument_scheduler_shadow(
    comparisons: List[ShadowComparison],
    assert_main: bool = True,
):
    original = FrameStreamScheduler._recall_assignments
    centroid_cache: Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]] = {}

    def wrapped(self, text: str, frame_ref: str):
        assignments = original(self, text, frame_ref)
        if self.type_records:
            rows = compare_text_against_main(
                "leipzig_stream",
                text,
                frame_ref,
                self.type_records,
                self.member_occurrences,
                self.provider(),
                assignments,
                type_index=(
                    self._type_recall_index if self.recall_index_enabled else None
                ),
                centroid_cache=centroid_cache,
            )
            comparisons.extend(rows)
        return assignments

    FrameStreamScheduler._recall_assignments = wrapped
    try:
        yield
    finally:
        FrameStreamScheduler._recall_assignments = original


def summarize(comparisons: Sequence[ShadowComparison]) -> dict:
    deltas = [row.abs_delta for row in comparisons]
    flips = Counter(row.flip_category for row in comparisons)
    top_flips = [
        {
            "world": row.world,
            "frame_ref": row.frame_ref,
            "surface": row.surface,
            "current": [row.current_type_id, row.current_reason, round(row.current_score, 6)],
            "centroid": [row.centroid_type_id, row.centroid_reason, round(row.centroid_score, 6)],
            "abs_delta": round(row.abs_delta, 6),
            "near_boundary_flip": row.near_boundary_flip,
        }
        for row in sorted(
            comparisons,
            key=lambda item: (item.flip_category == "same_type", -item.abs_delta),
        )[:20]
    ]
    return {
        "total_assignments": len(comparisons),
        "flip_counts": dict(sorted(flips.items())),
        "near_boundary_flip_count": sum(1 for row in comparisons if row.near_boundary_flip),
        "score_delta": {
            "mean": round(mean(deltas), 9),
            "p50": round(percentile(deltas, 0.50), 9),
            "p95": round(percentile(deltas, 0.95), 9),
            "max": round(max(deltas), 9) if deltas else 0.0,
        },
        "top_flips_or_deltas": top_flips,
    }


def check_summary_consistency(summary: dict) -> None:
    total = summary["total_assignments"]
    if sum(summary["flip_counts"].values()) != total:
        raise ShadowFailure("flip counts do not sum to total assignments")
    if total <= 0:
        raise ShadowFailure("summary has no assignments")


def check_scorers_different(summary: dict) -> None:
    if summary["score_delta"]["max"] <= 1e-12:
        raise ShadowFailure("centroid scorer is indistinguishable from member-average")


def fingerprint(comparisons: Sequence[ShadowComparison]) -> Tuple[tuple, ...]:
    return tuple(row.fingerprint() for row in comparisons)


def m3d_centroid_loo(provider) -> Tuple[dict, List[ShadowComparison]]:
    payload = load_payload()
    rows = payload["items"]
    items = load_items()
    structural = {
        verdict.item_id: verdict.correct
        for verdict in run_leave_one_out(items).verdicts
        if verdict.scoreable and verdict.validation_group == "polysemy_split"
    }
    score = 0
    detail: Dict[str, str] = {}
    comparisons: List[ShadowComparison] = []
    for index, row in enumerate(rows):
        if row["validation_group"] != "polysemy_split":
            continue
        positions = [j for j in range(len(rows)) if j != index]
        texts = tuple(rows[j]["text"] for j in positions)
        records, _relations, by_surface = build_type_clusters(texts, provider)
        members = flatten_members(by_surface)
        anchors = {
            f"occ:s{k:02d}:{POLYSEMY_SURFACE}": rows[positions[k]]["type_anchor"]
            for k in range(len(positions))
        }
        _current_verdicts, centroid_verdicts, rows_cmp = compare_text(
            "m3d_loo",
            row["text"],
            f"loo{index:02d}",
            records,
            members,
            provider,
            type_index=TypeRecallIndex(records),
        )
        comparisons.extend(rows_cmp)
        assignment = next(
            verdict for verdict in centroid_verdicts if verdict.surface == POLYSEMY_SURFACE
        )
        members_by_type = {record.type_id: record.member_refs for record in records}
        t_ok = transfer_verdict(
            assignment.type_id, members_by_type, anchors, row["type_anchor"]
        )
        s_ok = structural[row["item_id"]]
        if s_ok or t_ok:
            score += 1
        detail[row["item_id"]] = f"{'S' if s_ok else '-'}{'C' if t_ok else '-'}"
    return {"score": score, "pass_line": M3D_PASS_LINE, "detail": detail}, comparisons


def m4b_shadow(provider, root: Path) -> Tuple[dict, List[ShadowComparison]]:
    ids = texts_by_id()
    history_a = tuple(ids[item_id] for item_id in HISTORY_A_IDS)
    history_b = tuple(ids[item_id] for item_id in HISTORY_B_IDS)

    def stream_history(name: str, texts) -> Path:
        directory = root / name
        shutil.rmtree(directory, ignore_errors=True)
        directory.mkdir(parents=True, exist_ok=True)
        scheduler = FrameStreamScheduler(directory, provider=provider)
        for text in texts:
            scheduler.step(text)
        scheduler.finalize()
        return directory

    def probe_verdict(history_dir: Path, name: str, probe: str) -> Tuple[Tuple[str, Optional[str], float], List[ShadowComparison]]:
        directory = root / name
        shutil.rmtree(directory, ignore_errors=True)
        shutil.copytree(history_dir, directory)
        scheduler = FrameStreamScheduler(directory, provider=provider)
        _current_verdicts, centroid_verdicts, rows = compare_text(
            "m4b_probe",
            probe,
            name,
            scheduler.type_records,
            scheduler.member_occurrences,
            provider,
            type_index=TypeRecallIndex(scheduler.type_records),
        )
        assignment = next(
            (verdict for verdict in centroid_verdicts if verdict.surface == POLYSEMY_SURFACE),
            None,
        )
        if assignment is None or assignment.abstained:
            return ("abstain", None, 0.0), rows
        return ("assigned", assignment.type_id, assignment.score), rows

    dir_a = stream_history("history_a", history_a)
    dir_b = stream_history("history_b", history_b)
    verdicts = {}
    comparisons: List[ShadowComparison] = []
    for index, probe in enumerate(PROBES):
        verdict_a, rows_a = probe_verdict(dir_a, f"probe_a_{index}", probe)
        verdict_b, rows_b = probe_verdict(dir_b, f"probe_b_{index}", probe)
        verdicts[probe] = (verdict_a, verdict_b)
        comparisons.extend(rows_a)
        comparisons.extend(rows_b)
    strong, nonfail, detail = score_pairs(verdicts)
    return {
        "strong": strong,
        "nonfail": nonfail,
        "pass_min_nonfail": PASS_MIN_NONFAIL,
        "pass_min_strong": PASS_MIN_STRONG,
        "detail": detail,
    }, comparisons


def run_wall1_stream(
    directory: Path,
    backend,
    provider,
    texts: Sequence[str],
    comparisons: Optional[List[ShadowComparison]] = None,
) -> None:
    sb.set_backend(backend)
    try:
        context = (
            instrument_scheduler_shadow(comparisons)
            if comparisons is not None
            else nullcontext()
        )
        with context:
            scheduler = FrameStreamScheduler(
                directory,
                provider=provider,
                active_window_frames=PERSIST_INTERVAL,
                recurrence_externalized=True,
            )
            for text in texts:
                scheduler.step(text)
            scheduler.finalize()
    finally:
        sb.set_backend("json")


def semantic_zero_check(root: Path, provider, texts: Sequence[str]) -> Tuple[bool, List[ShadowComparison]]:
    baseline_dir = root / "baseline"
    shadow_dir = root / "shadow"
    baseline_backend = sb.SqliteBackend(delta_enabled=True)
    shadow_backend = sb.SqliteBackend(delta_enabled=True)
    run_wall1_stream(baseline_dir, baseline_backend, provider, texts)
    comparisons: List[ShadowComparison] = []
    run_wall1_stream(shadow_dir, shadow_backend, provider, texts, comparisons=comparisons)
    compare_loads(
        backend_loads(baseline_backend, baseline_dir),
        backend_loads(shadow_backend, shadow_dir),
    )
    return True, comparisons


def determinism_check(root: Path, provider, texts: Sequence[str]) -> dict:
    def run_once(tag: str) -> Tuple[tuple, dict]:
        directory = root / tag
        backend = sb.SqliteBackend(delta_enabled=True)
        comparisons: List[ShadowComparison] = []
        run_wall1_stream(directory, backend, provider, texts, comparisons=comparisons)
        return fingerprint(comparisons), summarize(comparisons)

    first_fp, _first_summary = run_once("det_a")
    second_fp, _second_summary = run_once("det_b")
    if first_fp != second_fp:
        raise ShadowFailure("same stream produced different shadow comparisons")
    return {"sample_frames": len(texts), "shadow_fingerprint_match": True}


def build_report(
    provider_kind: str,
    frames: int,
    m3d: dict,
    m4b: dict,
    semantic_zero: bool,
    determinism: dict,
    comparisons: Sequence[ShadowComparison],
) -> dict:
    by_world = {}
    for world in sorted({row.world for row in comparisons}):
        by_world[world] = summarize([row for row in comparisons if row.world == world])
    summary = summarize(comparisons)
    return {
        "version": 1,
        "frames": frames,
        "provider": provider_kind,
        "semantic_zero_displacement": semantic_zero,
        "determinism": determinism,
        "m3d_centroid_loo": m3d,
        "m4b_centroid": m4b,
        "shadow_summary": summary,
        "by_world": by_world,
        "adopt_gate_preview": {
            "m3d_line_holds": m3d["score"] >= m3d["pass_line"],
            "m4b_line_holds": (
                m4b["nonfail"] >= m4b["pass_min_nonfail"]
                and m4b["strong"] >= m4b["pass_min_strong"]
            ),
            "semantic_zero_holds": semantic_zero,
            "requires_human_flip_review": summary["flip_counts"].get("same_type", 0)
            != summary["total_assignments"],
        },
    }


def check_report_nonvacuous(report: dict) -> None:
    if not report["semantic_zero_displacement"]:
        raise ShadowFailure("shadow instrumentation changed backend-loaded stores")
    if not report["m3d_centroid_loo"]:
        raise ShadowFailure("missing M3d centroid score")
    if not report["m4b_centroid"]:
        raise ShadowFailure("missing M4b centroid score")
    check_summary_consistency(report["shadow_summary"])
    check_scorers_different(report["shadow_summary"])


def selftest_clone_scorer_rejected(report: dict) -> None:
    bad = json.loads(json.dumps(report, ensure_ascii=False))
    bad["shadow_summary"]["score_delta"]["max"] = 0.0
    try:
        check_scorers_different(bad["shadow_summary"])
    except ShadowFailure:
        return
    raise ShadowFailure("member-average clone scorer was accepted")


def selftest_flip_count_tamper_rejected(report: dict) -> None:
    bad = json.loads(json.dumps(report, ensure_ascii=False))
    bad["shadow_summary"]["flip_counts"]["same_type"] = (
        bad["shadow_summary"]["flip_counts"].get("same_type", 0) + 1
    )
    try:
        check_summary_consistency(bad["shadow_summary"])
    except ShadowFailure:
        return
    raise ShadowFailure("tampered flip count was accepted")


def parse_frames(argv: Sequence[str]) -> int:
    args = list(argv)
    if "--frames" in args:
        return int(args[args.index("--frames") + 1])
    if "--smoke" in args:
        return 120
    return DEFAULT_FRAMES


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    frames = parse_frames(argv)

    print("== WALL-2c-shadow: centroid recall representative check ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    print(f"provider={provider.provider_kind} frames={frames}")

    root = Path(tempfile.mkdtemp(prefix="wall2c_shadow_"))
    failures: List[str] = []
    report = None
    try:
        m3d, m3d_rows = m3d_centroid_loo(provider)
        print(f"[observe] M3d centroid LOO score={m3d['score']}/{m3d['pass_line']}")

        m4b_root = root / "m4b"
        m4b_root.mkdir(parents=True, exist_ok=True)
        m4b, m4b_rows = m4b_shadow(provider, m4b_root)
        print(
            "[observe] M4b centroid "
            f"strong={m4b['strong']} nonfail={m4b['nonfail']}"
        )

        texts = tuple(leipzig_stream(frames))
        if len(texts) != frames:
            raise ShadowFailure(f"loaded {len(texts)} Leipzig frames, wanted {frames}")
        semantic_zero, leipzig_rows = semantic_zero_check(root / "zero", provider, texts)
        print("[check] shadow_semantic_zero_displacement: PASS")

        sample = tuple(texts[: min(150, len(texts))])
        determinism = determinism_check(root / "det", provider, sample)
        print(f"[check] deterministic_shadow: PASS ({determinism['sample_frames']} frames)")

        all_rows = list(m3d_rows) + list(m4b_rows) + list(leipzig_rows)
        report = build_report(
            provider.provider_kind,
            frames,
            m3d,
            m4b,
            semantic_zero,
            determinism,
            all_rows,
        )

        for name, check in (
            ("shadow_report_nonvacuous", check_report_nonvacuous),
        ):
            try:
                check(report)
                print(f"[check] {name}: PASS")
            except ShadowFailure as exc:
                failures.append(f"{name}: {exc}")
                print(f"[check] {name}: FAIL - {exc}")

        print()
        for name, selftest in (
            ("clone_scorer_rejected", selftest_clone_scorer_rejected),
            ("flip_count_tamper_rejected", selftest_flip_count_tamper_rejected),
        ):
            try:
                selftest(report)
                print(f"[self-test] {name}: PASS (bad input rejected)")
            except ShadowFailure as exc:
                failures.append(f"self-test {name}: {exc}")
                print(f"[self-test] {name}: FAIL - {exc}")

        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )

        summary = report["shadow_summary"]
        print()
        print("-- shadow assignment flips --")
        for key, value in summary["flip_counts"].items():
            print(f"  {key:<22} {value}")
        delta = summary["score_delta"]
        print(
            "-- score delta --\n"
            f"  mean={delta['mean']} p50={delta['p50']} "
            f"p95={delta['p95']} max={delta['max']}"
        )
        print(
            "-- adopt gate preview --\n"
            f"  m3d={report['adopt_gate_preview']['m3d_line_holds']} "
            f"m4b={report['adopt_gate_preview']['m4b_line_holds']} "
            f"semantic_zero={report['adopt_gate_preview']['semantic_zero_holds']} "
            f"needs_flip_review={report['adopt_gate_preview']['requires_human_flip_review']}"
        )
        print(f"wrote {OUTPUT_PATH}")
    except Exception as exc:
        failures.append(str(exc))
        print(f"[check] wall2c_shadow: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - centroid recall representative measured in shadow")
    return 0


if __name__ == "__main__":
    sys.exit(main())
