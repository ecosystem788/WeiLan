"""WALL-2c-v2-hybrid-review: real-stream flip attribution, read-only.

Decides the v2 FORM CANDIDATE (V2 shortlist / hybrid / overturn) from how V1's
centroid disagrees with member-avg on the real stream. It does NOT implement V2,
does NOT cut the main path, and does NOT promise the member-explosion wall is cut
(that needs v2-adopt's per-k cost certificate).

Two flip classes, two attributions — rank applies to ONE of them:

  A. assign->other   member-avg HAS a winner -> ask "member-avg winner's rank in
                     the centroid ordering" (V2 shortlist recoverability) + cluster
                     size direction + near/far boundary + surface consequence.
  B. abstain->assign member-avg has NO winner -> rank is undefined. Ask instead
                     "did centroid lift some cluster over the 0.46 gate" via
                     threshold_gap + cluster size direction + surface consequence.

Mixing them into one rank logic mis-bites (B has no winner). They are kept apart.

Run:
    python -u -m weilan.lab.wall2c_v2_hybrid_review_check
    python -u -m weilan.lab.wall2c_v2_hybrid_review_check --frames 500
    python -u -m weilan.lab.wall2c_v2_hybrid_review_check --smoke
"""

import json
import sys
import tempfile
import shutil
from collections import Counter
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from math import ceil
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.lab.recall_m3d_check import load_payload
from weilan.lab.wall2c_shadow_check import (
    available_members,
    centroid_score,
    current_score,
    decide,
    flip_category,
)
from weilan.language_ingress.embedding_provider import default_provider
from weilan.language_ingress.marker_lexicon import is_marker
from weilan.language_ingress.tokenizer import tokenize
from weilan.memory.type_clusters import AVG_LINK_THRESHOLD
from weilan.memory.working_frame import TypeRecallIndex, sentence_occurrences
from weilan.runtime.scheduler import FrameStreamScheduler, PERSIST_INTERVAL

DEFAULT_FRAMES = 2000
SMOKE_FRAMES = 200
OUTPUT_PATH = Path("memory_store") / "wall2c_v2_hybrid_review.json"
# Declared diagnostic constant (NOT a main-path parameter): a centroid top1-top2
# margin above this is "far boundary" (centroid is confident); at/below is "near".
FAR_MARGIN = 0.05
TOPK_VALUES = (1, 2, 3, 5)


class ReviewFailure(Exception):
    """Raised when a required attribution invariant (tooth) does not hold."""


@dataclass(frozen=True)
class AttributionRow:
    world: str
    frame_ref: str
    surface: str
    flip_category: str
    controlled: bool
    # A: assign_to_other
    ma_winner: Optional[str] = None
    ma_winner_count: Optional[int] = None
    ce_winner: Optional[str] = None
    ce_winner_count: Optional[int] = None
    ma_rank_in_centroid: Optional[int] = None
    centroid_margin: Optional[float] = None
    to_larger: Optional[bool] = None
    # B: abstain_to_assign
    ce_assigned: Optional[str] = None
    ce_score: Optional[float] = None
    ce_assigned_count: Optional[int] = None
    ma_best: Optional[str] = None
    ma_best_score: Optional[float] = None
    ma_best_count: Optional[int] = None
    threshold_gap: Optional[float] = None

    def fingerprint(self) -> tuple:
        return tuple(sorted(asdict(self).items()))


def controlled_surfaces() -> frozenset:
    payload = load_payload()
    surfaces = set()
    for row in payload["items"]:
        for token in tokenize(row["text"]):
            if not is_marker(token.text):
                surfaces.add(token.text)
    return frozenset(surfaces)


def percentile(values: Sequence[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, ceil(q * len(ordered)) - 1))
    return ordered[index]


def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def attribute_occurrence(
    occurrence,
    surface_types,
    member_occurrences,
    provider,
    centroid_cache,
    controlled: frozenset,
    world: str,
    frame_ref: str,
) -> AttributionRow:
    cur_scored: List[Tuple[float, str, int]] = []
    cen_scored: List[Tuple[float, str, int]] = []
    for record in surface_types:
        members = available_members(record, member_occurrences)
        if not members:
            continue
        cur_scored.append((current_score(occurrence, members, provider), record.type_id, len(members)))
        cen_scored.append(
            (centroid_score(occurrence, record, members, provider, centroid_cache), record.type_id, len(members))
        )
    cur_verdict = decide(occurrence, [(s, t) for s, t, _ in cur_scored])
    cen_verdict = decide(occurrence, [(s, t) for s, t, _ in cen_scored])
    category = flip_category(cur_verdict, cen_verdict)
    is_controlled = occurrence.surface in controlled
    base = dict(
        world=world,
        frame_ref=frame_ref,
        surface=occurrence.surface,
        flip_category=category,
        controlled=is_controlled,
    )

    if category == "assign_to_other":
        ma_count = next(c for s, t, c in cur_scored if t == cur_verdict.type_id)
        ce_count = next(c for s, t, c in cen_scored if t == cen_verdict.type_id)
        cen_order = sorted(cen_scored, key=lambda item: (-item[0], item[1]))
        rank = next(i + 1 for i, (s, t, c) in enumerate(cen_order) if t == cur_verdict.type_id)
        margin = cen_order[0][0] - cen_order[1][0] if len(cen_order) > 1 else cen_order[0][0]
        return AttributionRow(
            **base,
            ma_winner=cur_verdict.type_id,
            ma_winner_count=ma_count,
            ce_winner=cen_verdict.type_id,
            ce_winner_count=ce_count,
            ma_rank_in_centroid=rank,
            centroid_margin=round(margin, 6),
            to_larger=ce_count > ma_count,
        )

    if category == "abstain_to_assign":
        ce_count = next(c for s, t, c in cen_scored if t == cen_verdict.type_id)
        ma_best_score, ma_best_type, ma_best_count = sorted(
            cur_scored, key=lambda item: (-item[0], item[1])
        )[0]
        return AttributionRow(
            **base,
            ce_assigned=cen_verdict.type_id,
            ce_score=round(cen_verdict.raw_best_score, 6),
            ce_assigned_count=ce_count,
            ma_best=ma_best_type,
            ma_best_score=round(ma_best_score, 6),
            ma_best_count=ma_best_count,
            threshold_gap=round(AVG_LINK_THRESHOLD - ma_best_score, 6),
            to_larger=ce_count > ma_best_count,
        )

    return AttributionRow(**base)


def attribute_text(
    world, text, frame_ref, type_records, member_occurrences, provider, type_index, centroid_cache, controlled
) -> List[AttributionRow]:
    occurrences = sentence_occurrences(text, frame_ref)
    surfaces = {occ.surface for occ in occurrences}
    recalled = type_index.recalled_types(surfaces)
    by_surface: Dict[str, list] = {}
    for record in recalled:
        by_surface.setdefault(record.surface, []).append(record)
    rows = []
    for occ in occurrences:
        types = by_surface.get(occ.surface, ())
        if not types:
            continue
        rows.append(
            attribute_occurrence(
                occ, types, member_occurrences, provider, centroid_cache, controlled, world, frame_ref
            )
        )
    return rows


@contextmanager
def instrument_attribution(rows: List[AttributionRow], controlled: frozenset):
    original = FrameStreamScheduler._recall_assignments
    centroid_cache: Dict = {}

    def wrapped(self, text: str, frame_ref: str):
        assignments = original(self, text, frame_ref)
        if self.type_records:
            rows.extend(
                attribute_text(
                    "leipzig_stream",
                    text,
                    frame_ref,
                    self.type_records,
                    self.member_occurrences,
                    self.provider(),
                    self._type_recall_index if self.recall_index_enabled else TypeRecallIndex(self.type_records),
                    centroid_cache,
                    controlled,
                )
            )
        return assignments

    FrameStreamScheduler._recall_assignments = wrapped
    try:
        yield
    finally:
        FrameStreamScheduler._recall_assignments = original


def run_stream_attribution(directory: Path, provider, texts, rows: List[AttributionRow], controlled: frozenset) -> None:
    backend = sb.SqliteBackend(delta_enabled=True)
    sb.set_backend(backend)
    try:
        with instrument_attribution(rows, controlled):
            scheduler = FrameStreamScheduler(
                directory, provider=provider, active_window_frames=PERSIST_INTERVAL, recurrence_externalized=True
            )
            for text in texts:
                scheduler.step(text)
            scheduler.finalize()
    finally:
        sb.set_backend("json")


def summarize(rows: Sequence[AttributionRow]) -> dict:
    a_rows = [r for r in rows if r.flip_category == "assign_to_other"]
    b_rows = [r for r in rows if r.flip_category == "abstain_to_assign"]
    flip_counts = Counter(r.flip_category for r in rows)

    a_to_larger = sum(1 for r in a_rows if r.to_larger)
    a_far = sum(1 for r in a_rows if (r.centroid_margin or 0.0) > FAR_MARGIN)
    a_controlled = sum(1 for r in a_rows if r.controlled)
    ranks = [r.ma_rank_in_centroid for r in a_rows if r.ma_rank_in_centroid is not None]
    topk_coverage = {
        k: round(sum(1 for rk in ranks if rk <= k) / len(ranks), 6) if ranks else 0.0
        for k in TOPK_VALUES
    }

    b_to_larger = sum(1 for r in b_rows if r.to_larger)
    b_controlled = sum(1 for r in b_rows if r.controlled)
    gaps = [r.threshold_gap for r in b_rows if r.threshold_gap is not None]

    return {
        "total_attributions": len(rows),
        "flip_counts": dict(sorted(flip_counts.items())),
        "A_assign_to_other": {
            "count": len(a_rows),
            "to_larger_ratio": round(a_to_larger / len(a_rows), 6) if a_rows else 0.0,
            "far_boundary_ratio": round(a_far / len(a_rows), 6) if a_rows else 0.0,
            "controlled_count": a_controlled,
            "winner_rank_topk_coverage": topk_coverage,
            "rank_max": max(ranks) if ranks else 0,
        },
        "B_abstain_to_assign": {
            "count": len(b_rows),
            "to_larger_ratio": round(b_to_larger / len(b_rows), 6) if b_rows else 0.0,
            "controlled_count": b_controlled,
            "threshold_gap": {
                "mean": round(mean(gaps), 6),
                "p50": round(percentile(gaps, 0.50), 6),
                "p95": round(percentile(gaps, 0.95), 6),
            },
        },
    }


def form_candidate(summary: dict) -> dict:
    a = summary["A_assign_to_other"]
    b = summary["B_abstain_to_assign"]
    cov3 = a["winner_rank_topk_coverage"].get(3, 0.0)
    big_lift = a["to_larger_ratio"] >= 0.6
    far_dominant = a["far_boundary_ratio"] >= 0.6
    near_dominant = a["far_boundary_ratio"] <= 0.4

    if a["count"] == 0:
        candidate = "no_assign_to_other_flips"
    elif big_lift and cov3 >= 0.9:
        candidate = "V2_shortlist_candidate"
    elif near_dominant:
        candidate = "hybrid_candidate"
    elif not big_lift:
        candidate = "overturn_same_origin"
    else:
        candidate = "rank_long_tail_overturn"

    return {
        "candidate": candidate,
        "A_big_cluster_bias": big_lift,
        "A_far_boundary_dominant": far_dominant,
        "A_topk3_coverage": cov3,
        "B_supports_big_lift": b["to_larger_ratio"] >= 0.6 and b["threshold_gap"]["mean"] <= 0.05,
        "B_deeper_divergence": b["count"] > 0 and b["threshold_gap"]["mean"] > 0.05,
    }


def fingerprints(rows: Sequence[AttributionRow]) -> Tuple[tuple, ...]:
    return tuple(r.fingerprint() for r in rows)


# --------------------------------------------------------------------------- #
# Teeth.
# --------------------------------------------------------------------------- #
def check_nonvacuous(rows: Sequence[AttributionRow]) -> None:
    a = [r for r in rows if r.flip_category == "assign_to_other"]
    if not a:
        raise ReviewFailure("no assign_to_other flips — attribution vacuous on this stream")
    if not any(r.ma_winner_count != r.ce_winner_count for r in a):
        raise ReviewFailure("no comparable cluster-size difference among assign_to_other flips")


def check_rank_subdomain(rows: Sequence[AttributionRow]) -> None:
    for r in rows:
        if r.flip_category == "assign_to_other":
            if r.ma_rank_in_centroid is None or r.ma_rank_in_centroid <= 1:
                raise ReviewFailure(
                    f"assign_to_other rank must be > 1 (got {r.ma_rank_in_centroid}) at {r.surface}"
                )
        elif r.flip_category == "abstain_to_assign":
            if r.ma_rank_in_centroid is not None:
                raise ReviewFailure("abstain_to_assign must not carry a winner rank")


def selftest_size_direction_tooth(rows: Sequence[AttributionRow]) -> None:
    a_indices = [i for i, r in enumerate(rows) if r.flip_category == "assign_to_other"]
    if not a_indices:
        raise ReviewFailure("need an assign_to_other row to mutate")
    idx = a_indices[0]
    base = summarize(rows)["A_assign_to_other"]["to_larger_ratio"]
    flipped = [
        r.__class__(**{**asdict(r), "to_larger": (not r.to_larger)}) if i == idx else r
        for i, r in enumerate(rows)
    ]
    if summarize(flipped)["A_assign_to_other"]["to_larger_ratio"] == base:
        raise ReviewFailure("size-direction mutation did not change to_larger_ratio")


def selftest_subdomain_tooth(rows: Sequence[AttributionRow]) -> None:
    b = next((r for r in rows if r.flip_category == "abstain_to_assign"), None)
    if b is None:
        return  # no B rows on this sample; subdomain tooth vacuously holds
    bad = b.__class__(**{**asdict(b), "ma_rank_in_centroid": 1})
    try:
        check_rank_subdomain([bad])
    except ReviewFailure:
        return
    raise ReviewFailure("abstain_to_assign smuggled into winner-rank account was accepted")


def parse_frames(argv: Sequence[str]) -> int:
    args = list(argv)
    if "--frames" in args:
        return int(args[args.index("--frames") + 1])
    if "--smoke" in args:
        return SMOKE_FRAMES
    return DEFAULT_FRAMES


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    frames = parse_frames(argv)

    print("== WALL-2c-v2-hybrid-review: real-stream flip attribution (read-only) ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    controlled = controlled_surfaces()
    print(f"provider={provider.provider_kind} frames={frames} controlled_surfaces={len(controlled)}")

    root = Path(tempfile.mkdtemp(prefix="wall2c_v2_"))
    failures: List[str] = []
    report = None
    try:
        texts = tuple(leipzig_stream(frames))
        if len(texts) != frames:
            raise ReviewFailure(f"loaded {len(texts)} Leipzig frames, wanted {frames}")

        rows: List[AttributionRow] = []
        run_stream_attribution(root / "main", provider, texts, rows, controlled)
        summary = summarize(rows)
        candidate = form_candidate(summary)

        a = summary["A_assign_to_other"]
        b = summary["B_abstain_to_assign"]
        print(
            f"[A assign->other] n={a['count']} to_larger={a['to_larger_ratio']} "
            f"far_boundary={a['far_boundary_ratio']} controlled={a['controlled_count']} "
            f"topk_cov={a['winner_rank_topk_coverage']}"
        )
        print(
            f"[B abstain->assign] n={b['count']} to_larger={b['to_larger_ratio']} "
            f"controlled={b['controlled_count']} gap_mean={b['threshold_gap']['mean']}"
        )
        print(f"[form candidate] {candidate['candidate']}")

        # determinism: re-run a small sample, compare row fingerprints
        sample = tuple(texts[: min(150, len(texts))])
        det_rows: List[AttributionRow] = []
        run_stream_attribution(root / "det", provider, sample, det_rows, controlled)
        det_rows_2: List[AttributionRow] = []
        run_stream_attribution(root / "det2", provider, sample, det_rows_2, controlled)
        deterministic = fingerprints(det_rows) == fingerprints(det_rows_2)
        if not deterministic:
            failures.append("determinism: same stream produced different attributions")
        print(f"[check] deterministic_attribution: {'PASS' if deterministic else 'FAIL'} ({len(sample)} frames)")

        # A-class teeth (nonvacuous / size-direction) need assign_to_other flips,
        # which only accrue once the type store matures (shadow's 130 came at 2k).
        # Conditional on a small sample; a full run (>= DEFAULT_FRAMES) with none is
        # a real failure (attribution broken), never a silent skip.
        a_present = summary["A_assign_to_other"]["count"] > 0

        checks = [("rank_subdomain", lambda: check_rank_subdomain(rows))]
        if a_present:
            checks.insert(0, ("attribution_nonvacuous", lambda: check_nonvacuous(rows)))
        for name, tooth in checks:
            try:
                tooth()
                print(f"[check] {name}: PASS")
            except ReviewFailure as exc:
                failures.append(f"{name}: {exc}")
                print(f"[check] {name}: FAIL - {exc}")
        if not a_present:
            note = "no assign_to_other in sample; use larger --frames"
            if frames >= DEFAULT_FRAMES:
                failures.append(f"attribution_nonvacuous: full run produced none ({note})")
                print("[check] attribution_nonvacuous: FAIL - full run produced none")
            else:
                print(f"[check] attribution_nonvacuous: SKIP ({note})")

        print()
        selftests = [("subdomain_tooth", lambda: selftest_subdomain_tooth(rows))]
        if a_present:
            selftests.insert(0, ("size_direction_tooth", lambda: selftest_size_direction_tooth(rows)))
        for name, selftest in selftests:
            try:
                selftest()
                print(f"[self-test] {name}: PASS (bad input rejected)")
            except ReviewFailure as exc:
                failures.append(f"self-test {name}: {exc}")
                print(f"[self-test] {name}: FAIL - {exc}")

        report = {
            "version": 1,
            "frames": frames,
            "provider": provider.provider_kind,
            "far_margin": FAR_MARGIN,
            "summary": summary,
            "form_candidate": candidate,
            "determinism": {"sample_frames": len(sample), "deterministic": deterministic},
        }
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8"
        )
        print(f"wrote {OUTPUT_PATH}")
    except Exception as exc:  # noqa: BLE001
        failures.append(str(exc))
        print(f"[check] wall2c_v2_hybrid_review: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - v2 form candidate attributed (see form_candidate)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
