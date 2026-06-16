"""WALL-2-probe: recall cost decomposition before building an index.

Diagnostic, NOT in run_all. It measures the current recall path without
changing semantics:

  * cluster_filter: scan type_records by current-frame surfaces, or indexed
    surface-bucket reads after WALL-2a.
  * type_scoring: recall_type_assignment member similarities.
  * winner_scan: recall_winner_records scan over deposition records, or indexed
    term-bucket reads after WALL-2a.

It also records early/mid/late candidate sizes and similarity-call slope for
the next WALL-2a / WALL-2b decision. After WALL-2b, that counter is a compared
``(occurrence, member)`` pair count: numpy may batch the calls, but the semantic
pairs must stay fixed. The probe proves its wrappers are read-only
by running the same Leipzig stream through baseline and instrumented schedulers
on SQLite delta stores, then comparing backend-loaded semantic/type/stream
objects.

Run:
    python -m weilan.lab.wall2_recall_cost_probe
    python -m weilan.lab.wall2_recall_cost_probe --frames 500
"""

import json
import shutil
import sys
import tempfile
import time
from contextlib import contextmanager, nullcontext
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import weilan.memory.storage_backend as sb
import weilan.memory.working_frame as wf
import weilan.runtime.scheduler as sched_mod
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.deposition import recall_eligible
from weilan.memory.type_clusters import (
    AVG_LINK_THRESHOLD,
    INSTANCE_OF_RELATION_TYPE,
)
from weilan.runtime.scheduler import FrameStreamScheduler
from weilan.wir.relation import WirRelation

DEFAULT_FRAMES = 2000
OUTPUT_PATH = Path("memory_store") / "wall2_recall_cost.json"
SUBPATHS = ("cluster_filter", "type_scoring", "winner_scan")


class ProbeFailure(Exception):
    """Raised when a probe invariant or self-test fails."""


class RecallCostMeters:
    def __init__(self) -> None:
        self.seconds: Dict[str, float] = {name: 0.0 for name in SUBPATHS}
        # WALL-2c-adopt symbolic-residual split: of type_scoring, how much is the
        # centroid embedding cosine vs the per-member jaccard (the residual V1
        # did NOT cut). Populated only on the centroid path.
        self.seconds["type_scoring_embedding"] = 0.0
        self.seconds["type_scoring_jaccard"] = 0.0
        self.counts: Dict[str, int] = {
            "frames": 0,
            "occurrences": 0,
            "type_records_scanned": 0,
            "matched_surface_clusters": 0,
            "member_candidates": 0,
            "member_pairs": 0,
            # Backward-compatible alias; after WALL-2b this is a pair count,
            # not a Python scalar cosine call count.
            "similarity_calls": 0,
            "deposition_records_scanned": 0,
            "winner_term_matches": 0,
            "winner_records_recalled": 0,
        }
        self.frames: List[dict] = []
        self._current: dict = {}

    @contextmanager
    def frame(self, text: str, sentence_ref: str):
        self._current = {
            "frame_index": int("".join(ch for ch in sentence_ref if ch.isdigit()) or 0),
            "text": text,
            "occurrences": 0,
            "type_records_scanned": 0,
            "matched_surface_clusters": 0,
            "member_candidates": 0,
            "member_pairs": 0,
            "similarity_calls": 0,
            "deposition_records_scanned": 0,
            "winner_term_matches": 0,
            "winner_records_recalled": 0,
        }
        try:
            yield
        finally:
            self.frames.append(dict(self._current))
            self.counts["frames"] += 1
            self._current = {}

    def add_seconds(self, path: str, elapsed: float) -> None:
        self.seconds[path] += float(elapsed)

    def bump(self, key: str, by: int) -> None:
        self.counts[key] = self.counts.get(key, 0) + int(by)
        if self._current:
            self._current[key] = self._current.get(key, 0) + int(by)

    def deterministic_fingerprint(self) -> dict:
        """Counts-only fingerprint; wall seconds are intentionally excluded."""

        return {
            "counts": dict(sorted(self.counts.items())),
            "frames": [
                {k: v for k, v in row.items() if k != "text"}
                for row in self.frames
            ],
        }


def _instrumented_recall_type_assignment(
    meters: RecallCostMeters,
    occurrence,
    surface_types,
    member_occurrences,
    provider,
    threshold=AVG_LINK_THRESHOLD,
    use_member_avg=False,
):
    started = time.perf_counter()
    try:
        scored = []
        for record in surface_types:
            members = [
                member_occurrences[ref]
                for ref in record.member_refs
                if ref in member_occurrences
            ]
            meters.bump("member_candidates", len(members))
            if not members:
                continue
            if record.centroid and not use_member_avg:
                # WALL-2c-adopt: embedding scored once against the centroid
                # (O(1)), symbolic jaccard still per member. embedding
                # similarity_calls drop from member count to one-per-cluster —
                # the wall being cut.
                e0 = time.perf_counter()
                emb = max(
                    0.0,
                    wf.cosine(provider.vector(occurrence.sentence_text), record.centroid),
                )
                meters.add_seconds("type_scoring_embedding", time.perf_counter() - e0)
                j0 = time.perf_counter()
                sym = sum(
                    wf._jaccard(occurrence.context_tokens, m.context_tokens)
                    for m in members
                ) / len(members)
                meters.add_seconds("type_scoring_jaccard", time.perf_counter() - j0)
                score = wf.W_EMBEDDING * emb + wf.W_SYMBOLIC * sym
                meters.bump("member_pairs", len(members))
                meters.bump("similarity_calls", 1)
            else:
                sims = wf.occurrence_similarities_to_members(
                    occurrence, members, provider
                )
                score = sum(sims) / len(sims)
                meters.bump("member_pairs", len(members))
                meters.bump("similarity_calls", len(members))
            scored.append((score, record.type_id))

        if not scored:
            return wf.RecallAssignment(
                occurrence_ref=occurrence.occurrence_ref,
                surface=occurrence.surface,
                type_id=None,
                similarity=0.0,
                abstained=True,
                reason="no_stored_types",
                relation=None,
            )

        scored.sort(key=lambda pair: (-pair[0], pair[1]))
        best_sim, best_type = scored[0]
        if best_sim < threshold:
            return wf.RecallAssignment(
                occurrence_ref=occurrence.occurrence_ref,
                surface=occurrence.surface,
                type_id=None,
                similarity=round(best_sim, 6),
                abstained=True,
                reason="below_threshold",
                relation=None,
            )
        if len(scored) > 1 and scored[1][0] >= best_sim - wf._TIE_EPSILON:
            return wf.RecallAssignment(
                occurrence_ref=occurrence.occurrence_ref,
                surface=occurrence.surface,
                type_id=None,
                similarity=round(best_sim, 6),
                abstained=True,
                reason="tie",
                relation=None,
            )

        evidence_sim = round(best_sim, 6)
        relation = WirRelation(
            relation_id=f"rel:instance_of:{occurrence.occurrence_ref}:{best_type}",
            relation_type=INSTANCE_OF_RELATION_TYPE,
            source_object_id=occurrence.occurrence_ref,
            target_object_id=best_type,
            strength=evidence_sim,
            evidence=(f"recall_avg_member_similarity={evidence_sim}", "provisional"),
        )
        return wf.RecallAssignment(
            occurrence_ref=occurrence.occurrence_ref,
            surface=occurrence.surface,
            type_id=best_type,
            similarity=evidence_sim,
            abstained=False,
            reason="recall",
            relation=relation,
        )
    finally:
        meters.add_seconds("type_scoring", time.perf_counter() - started)


def _instrumented_recall_winner_records(
    meters: RecallCostMeters, occurrences, deposition_records, winner_index=None
):
    started = time.perf_counter()
    try:
        terms = {occurrence.surface for occurrence in occurrences}
        if winner_index is not None:
            keys = winner_index.candidate_keys(terms)
            recalled = winner_index.recalled_winners(terms)
            meters.bump("deposition_records_scanned", len(keys))
            meters.bump("winner_term_matches", len(keys))
            meters.bump("winner_records_recalled", len(recalled))
            return recalled
        recalled = []
        for key, record in deposition_records.items():
            meters.bump("deposition_records_scanned", 1)
            if key[1] in terms or key[2] in terms:
                meters.bump("winner_term_matches", 1)
                if recall_eligible(record):
                    recalled.append(record)
        meters.bump("winner_records_recalled", len(recalled))
        return tuple(sorted(recalled, key=lambda record: record.record_id))
    finally:
        meters.add_seconds("winner_scan", time.perf_counter() - started)


def _instrumented_build_working_frame(meters: RecallCostMeters, text, sentence_ref, type_records,
                                      member_occurrences, deposition_records, provider,
                                      threshold=AVG_LINK_THRESHOLD,
                                      type_index=None, winner_index=None,
                                      recall_use_numpy=True, recall_use_member_avg=False):
    with meters.frame(text, sentence_ref):
        occurrences = wf.sentence_occurrences(text, sentence_ref)
        meters.bump("occurrences", len(occurrences))
        surfaces = {occurrence.surface for occurrence in occurrences}

        started = time.perf_counter()
        if type_index is None:
            recalled_types = tuple(
                record for record in type_records if record.surface in surfaces
            )
            scanned_types = len(type_records)
        else:
            recalled_types = type_index.recalled_types(surfaces)
            scanned_types = len(recalled_types)
        by_surface: Dict[str, list] = {}
        for record in recalled_types:
            by_surface.setdefault(record.surface, []).append(record)
        meters.add_seconds("cluster_filter", time.perf_counter() - started)
        meters.bump("type_records_scanned", scanned_types)
        meters.bump("matched_surface_clusters", len(recalled_types))

        assignments = tuple(
            _instrumented_recall_type_assignment(
                meters,
                occurrence,
                by_surface.get(occurrence.surface, ()),
                member_occurrences,
                provider,
                threshold,
                use_member_avg=recall_use_member_avg,
            )
            for occurrence in occurrences
        )
        return wf.WorkingFrame(
            frame_ref=f"frame:{sentence_ref}",
            sentence_text=text,
            occurrences=occurrences,
            recalled_types=recalled_types,
            recalled_winners=_instrumented_recall_winner_records(
                meters, occurrences, deposition_records, winner_index=winner_index
            ),
            assignments=assignments,
        )


@contextmanager
def instrument_recall(meters: RecallCostMeters):
    original = sched_mod.build_working_frame

    def wrapped(*args, **kwargs):
        return _instrumented_build_working_frame(meters, *args, **kwargs)

    sched_mod.build_working_frame = wrapped
    try:
        yield
    finally:
        sched_mod.build_working_frame = original


def fresh_dir(root: Path, name: str) -> Path:
    path = root / name
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)
    return path


def run_stream(directory: Path, backend, provider, texts: Sequence[str],
               meters: RecallCostMeters = None, recall_index_enabled: bool = True) -> None:
    sb.set_backend(backend)
    context = instrument_recall(meters) if meters is not None else nullcontext()
    try:
        with context:
            scheduler = FrameStreamScheduler(
                directory,
                provider=provider,
                recall_index_enabled=recall_index_enabled,
            )
            for text in texts:
                scheduler.step(text)
            scheduler.finalize()
    finally:
        sb.set_backend("json")


def semantic_zero_check(root: Path, provider, texts: Sequence[str]) -> RecallCostMeters:
    baseline_dir = fresh_dir(root, "baseline")
    instrumented_dir = fresh_dir(root, "instrumented")
    baseline_backend = sb.SqliteBackend(delta_enabled=True)
    instrumented_backend = sb.SqliteBackend(delta_enabled=True)
    run_stream(baseline_dir, baseline_backend, provider, texts)
    meters = RecallCostMeters()
    run_stream(instrumented_dir, instrumented_backend, provider, texts, meters=meters)
    compare_loads(
        backend_loads(baseline_backend, baseline_dir),
        backend_loads(instrumented_backend, instrumented_dir),
    )
    return meters


def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def early_mid_late(frames: Sequence[dict]) -> Dict[str, dict]:
    n = len(frames)
    if n == 0:
        return {}
    third = max(1, n // 3)
    buckets = {
        "early": frames[:third],
        "mid": frames[max(0, (n - third) // 2): max(0, (n - third) // 2) + third],
        "late": frames[-third:],
    }
    fields = (
        "matched_surface_clusters",
        "member_candidates",
        "similarity_calls",
        "member_pairs",
        "deposition_records_scanned",
        "winner_term_matches",
        "winner_records_recalled",
        "type_records_scanned",
        "occurrences",
    )
    return {
        name: {
            "frame_count": len(rows),
            **{
                f"{field}_mean": round(mean([row[field] for row in rows]), 3)
                for field in fields
            },
            "similarity_calls_max": max((row["similarity_calls"] for row in rows), default=0),
        }
        for name, rows in buckets.items()
    }


def slope_ratio(summary: Dict[str, dict], field: str) -> float:
    early = summary.get("early", {}).get(f"{field}_mean", 0.0)
    late = summary.get("late", {}).get(f"{field}_mean", 0.0)
    if early == 0:
        return float("inf") if late > 0 else 1.0
    return late / early


def build_report(frames: int, provider_kind: str, meters: RecallCostMeters,
                 semantic_zero: bool, determinism: dict, teeth: dict) -> dict:
    total_seconds = sum(meters.seconds.values())
    phase_seconds = {
        name: round(meters.seconds[name], 6)
        for name in SUBPATHS
    }
    phase_share = {
        name: round(meters.seconds[name] / total_seconds, 6) if total_seconds else 0.0
        for name in SUBPATHS
    }
    scale = early_mid_late(meters.frames)
    pair_ratio = slope_ratio(scale, "member_pairs")
    scoring_share = phase_share["type_scoring"]
    numpy_recommendation = (
        "candidate_for_2b"
        if scoring_share >= 0.20 and meters.counts["member_pairs"] > 0
        else "defer_until_after_2a"
    )
    return {
        "version": 1,
        "frames": frames,
        "provider": provider_kind,
        "semantic_zero_displacement": semantic_zero,
        "determinism_counts_only": determinism,
        "teeth": teeth,
        "recall_seconds": {
            "total_measured_subpaths": round(total_seconds, 6),
            "subpath_seconds": phase_seconds,
            "subpath_share": phase_share,
            "type_scoring_split": {
                "embedding": round(meters.seconds.get("type_scoring_embedding", 0.0), 6),
                "jaccard": round(meters.seconds.get("type_scoring_jaccard", 0.0), 6),
            },
        },
        "counts": dict(sorted(meters.counts.items())),
        "candidate_scale": scale,
        "member_pairs": {
            "total": meters.counts["member_pairs"],
            "late_over_early_mean": (
                "inf" if pair_ratio == float("inf") else round(pair_ratio, 6)
            ),
            "early_mean_per_frame": scale.get("early", {}).get("member_pairs_mean", 0.0),
            "mid_mean_per_frame": scale.get("mid", {}).get("member_pairs_mean", 0.0),
            "late_mean_per_frame": scale.get("late", {}).get("member_pairs_mean", 0.0),
        },
        "similarity_calls": {
            "note": "compatibility alias for compared member_pairs after WALL-2b",
            "total": meters.counts["similarity_calls"],
            "late_over_early_mean": (
                "inf" if pair_ratio == float("inf") else round(pair_ratio, 6)
            ),
            "early_mean_per_frame": scale.get("early", {}).get("similarity_calls_mean", 0.0),
            "mid_mean_per_frame": scale.get("mid", {}).get("similarity_calls_mean", 0.0),
            "late_mean_per_frame": scale.get("late", {}).get("similarity_calls_mean", 0.0),
        },
        "answers": {
            "Q1_subpath_distribution": {
                "seconds": phase_seconds,
                "share": phase_share,
            },
            "Q2_candidate_scale": scale,
            "Q3_similarity_call_slope": {
                "late_over_early_mean": (
                    "inf" if pair_ratio == float("inf") else round(pair_ratio, 6)
                ),
                "interpretation": (
                    "member pairs grow across the stream"
                    if pair_ratio > 1.25 else
                    "member pairs are roughly flat on this prefix"
                ),
            },
            "Q4_numpy_recommendation": {
                "decision": numpy_recommendation,
                "reason": (
                    "type_scoring subpath is material and made of member-pair comparisons"
                    if numpy_recommendation == "candidate_for_2b"
                    else "measure exact index first; current scoring share is not decisive"
                ),
            },
        },
    }


def check_report_nonvacuous(report: dict) -> None:
    if not report["semantic_zero_displacement"]:
        raise ProbeFailure("instrumented run changed backend-loaded stores")
    if report["counts"]["frames"] <= 0:
        raise ProbeFailure("no recall frames measured")
    if report["counts"]["type_records_scanned"] <= 0:
        raise ProbeFailure("cluster filter never scanned type records")
    if report["counts"]["deposition_records_scanned"] <= 0:
        raise ProbeFailure("winner scan never scanned deposition records")
    if report["counts"]["similarity_calls"] <= 0:
        raise ProbeFailure("type scoring compared no member pairs")
    if report["counts"]["member_pairs"] <= 0:
        raise ProbeFailure("type scoring compared no member pairs")
    if report["recall_seconds"]["total_measured_subpaths"] <= 0:
        raise ProbeFailure("subpath timing is empty")


def check_count_consistency(report: dict) -> None:
    counts = report["counts"]
    if counts["member_pairs"] != counts["member_candidates"]:
        raise ProbeFailure(
            "member_pairs does not match member_candidates: "
            f"{counts['member_pairs']} vs {counts['member_candidates']}"
        )
    # WALL-2c-adopt: under the centroid path embedding is scored once per cluster,
    # so similarity_calls (embedding) <= member_pairs (per-member jaccard); they
    # are equal only on the member-avg path. The cut shows up as this inequality.
    if counts["similarity_calls"] > counts["member_pairs"]:
        raise ProbeFailure(
            "embedding similarity_calls exceed member_pairs: "
            f"{counts['similarity_calls']} vs {counts['member_pairs']}"
        )
    frame_sum = sum(row["member_pairs"] for row in report["_frame_rows"])
    if frame_sum != counts["member_pairs"]:
        raise ProbeFailure(
            f"frame member-pair sum {frame_sum} != total {counts['member_pairs']}"
        )


def selftest_bad_count_rejected(report: dict) -> None:
    bad = json.loads(json.dumps(report, ensure_ascii=False))
    bad["counts"]["member_pairs"] += 1
    try:
        check_count_consistency(bad)
    except ProbeFailure:
        return
    raise ProbeFailure("tampered similarity counter was accepted")


def determinism_check(root: Path, provider, texts: Sequence[str]) -> dict:
    sample = tuple(texts[: min(80, len(texts))])
    first = RecallCostMeters()
    second = RecallCostMeters()
    run_stream(
        fresh_dir(root, "determinism_a"),
        sb.SqliteBackend(delta_enabled=True),
        provider,
        sample,
        meters=first,
    )
    run_stream(
        fresh_dir(root, "determinism_b"),
        sb.SqliteBackend(delta_enabled=True),
        provider,
        sample,
        meters=second,
    )
    matched = first.deterministic_fingerprint() == second.deterministic_fingerprint()
    if not matched:
        raise ProbeFailure("same stream produced different recall counter output")
    return {"sample_frames": len(sample), "counts_only_match": True}


def parse_args(argv: Sequence[str]) -> int:
    frames = DEFAULT_FRAMES
    args = list(argv)
    if "--frames" in args:
        frames = int(args[args.index("--frames") + 1])
    if frames <= 0:
        raise ProbeFailure("--frames must be positive")
    return frames


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    try:
        frames = parse_args(argv)
    except ProbeFailure as exc:
        print(f"RESULT: FAIL ({exc})")
        return 1

    print("== WALL-2-probe: recall cost decomposition ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1

    provider = default_provider()
    texts = tuple(leipzig_stream(frames))
    if len(texts) != frames:
        print(f"RESULT: FAIL (loaded {len(texts)} frames, wanted {frames})")
        return 1
    print(f"provider={provider.provider_kind} frames={frames}")

    root = Path(tempfile.mkdtemp(prefix="wall2_recall_cost_"))
    failures: List[str] = []
    report = None
    try:
        try:
            determinism = determinism_check(root, provider, texts)
            print(
                "[check] deterministic_counts: PASS "
                f"({determinism['sample_frames']} frame sample)"
            )
        except ProbeFailure as exc:
            failures.append(str(exc))
            determinism = {"sample_frames": 0, "counts_only_match": False}
            print(f"[check] deterministic_counts: FAIL - {exc}")

        try:
            meters = semantic_zero_check(root, provider, texts)
            print("[check] wrapper_semantic_zero_displacement: PASS")
        except Exception as exc:
            failures.append(f"semantic zero displacement failed: {exc}")
            meters = RecallCostMeters()
            print(f"[check] wrapper_semantic_zero_displacement: FAIL - {exc}")

        teeth = {"bad_count_rejected": False}
        if not failures:
            report = build_report(
                frames,
                provider.provider_kind,
                meters,
                semantic_zero=True,
                determinism=determinism,
                teeth=teeth,
            )
            report["_frame_rows"] = meters.frames
            try:
                check_report_nonvacuous(report)
                print("[check] recall_probe_nonvacuous: PASS")
            except ProbeFailure as exc:
                failures.append(str(exc))
                print(f"[check] recall_probe_nonvacuous: FAIL - {exc}")
            try:
                check_count_consistency(report)
                print("[check] counter_consistency: PASS")
            except ProbeFailure as exc:
                failures.append(str(exc))
                print(f"[check] counter_consistency: FAIL - {exc}")
            try:
                selftest_bad_count_rejected(report)
                teeth["bad_count_rejected"] = True
                report["teeth"] = teeth
                print("[self-test] bad_member_pair_count_rejected: PASS (bad input rejected)")
            except ProbeFailure as exc:
                failures.append(str(exc))
                print(f"[self-test] bad_member_pair_count_rejected: FAIL - {exc}")

            public_report = dict(report)
            public_report.pop("_frame_rows", None)
            OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
            OUTPUT_PATH.write_text(
                json.dumps(public_report, ensure_ascii=False, indent=2, sort_keys=True),
                encoding="utf-8",
            )

            print()
            seconds = public_report["recall_seconds"]
            print("-- recall seconds share --")
            for name in SUBPATHS:
                sec = seconds["subpath_seconds"][name]
                share = seconds["subpath_share"][name]
                print(f"  {name:<15} {sec:9.4f}s  {share:6.2%}")
            split = seconds.get("type_scoring_split", {})
            emb_s = split.get("embedding", 0.0)
            jac_s = split.get("jaccard", 0.0)
            ts_s = seconds["subpath_seconds"].get("type_scoring", 0.0)
            print(
                f"  type_scoring split (centroid): embedding {emb_s:.4f}s | "
                f"jaccard {jac_s:.4f}s (jaccard/type_scoring "
                f"{(jac_s / ts_s if ts_s else 0.0):.1%})"
            )
            print("-- early/mid/late member pairs per frame --")
            sim = public_report["member_pairs"]
            print(
                "  "
                f"early={sim['early_mean_per_frame']} "
                f"mid={sim['mid_mean_per_frame']} "
                f"late={sim['late_mean_per_frame']} "
                f"late/early={sim['late_over_early_mean']}"
            )
            print("-- numpy recommendation --")
            print(
                "  "
                f"{public_report['answers']['Q4_numpy_recommendation']['decision']}: "
                f"{public_report['answers']['Q4_numpy_recommendation']['reason']}"
            )
            print(f"wrote {OUTPUT_PATH}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - recall cost decomposition measured with read-only wrappers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
