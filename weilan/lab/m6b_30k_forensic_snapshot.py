"""M6B-30K-FORENSIC-SNAPSHOT-1: sealed reusable 30k evidence capture.

The real run is manual and WMI-detached. Fast regression only exercises the
schema/integrity helpers in ``m6b_30k_forensic_snapshot_check``.

Run:

    python -m weilan.lab.m6b_30k_forensic_snapshot --capture
    python -m weilan.lab.m6b_30k_forensic_snapshot --validate
"""

from collections import Counter
from dataclasses import asdict, is_dataclass
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from weilan.lab.eval_20_8d import (
    POLYSEMY_HEAD_MAP,
    POLYSEMY_SUBJECT,
    evaluate_item,
    load_items,
    winners_of,
)
from weilan.lab.m6b_failure_attribution_0 import (
    BREAKDOWN,
    EXPECTED_FAILURE_IDS,
    EXPECTED_GROUPS,
    EXPECTED_OVERALL,
    SOURCE_REPORT,
    TRACE_PATH,
    _fingerprint,
)
from weilan.language_ingress.embedding_provider import cosine, default_provider
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize
from weilan.memory.deposition import distinct_source_count, recall_eligible
from weilan.memory.type_clusters import (
    AVG_LINK_THRESHOLD,
    SPLIT_DELTA,
    W_EMBEDDING,
    W_SYMBOLIC,
)
from weilan.memory.working_frame import build_working_frame, sentence_occurrences

FINAL_DIR = Path("memory_store") / "m6b_30k_forensic_snapshot"
TEMP_DIR = Path("memory_store") / "m6b_30k_forensic_snapshot.unsealed"
WATCHLIST = (
    "苹果", "红", "红色", "股价", "发布", "芯片",
    "水果", "公司", "汁水", "成熟", "果园", "甜",
)
TARGET_IDS = ("poly_company_002", "poly_company_003")
CONTROL_IDS = ("poly_fruit_002",)
SIGNAL_FILES = (
    "profiles.json",
    "apple_occurrences.jsonl.gz",
    "apple_clusters.json",
    "apple_vectors.npz",
    "assignment_matrix_002_003.json",
    "item_trace_002_003.json",
    "watchlist_surface_summary.json",
)
FORBIDDEN_SIGNAL_FIELDS = {
    "validation_group", "expected_role", "type_anchor", "contrast_key",
    "semantic_family", "company_like", "fruit_like", "company_bearing",
    "fruit_bearing",
}


class SnapshotError(Exception):
    """The capture is not a valid sealed same-scene snapshot."""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _json_bytes(value) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _write_json(path: Path, value) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )


def _write_jsonl_gz(path: Path, rows: Iterable[Dict]) -> int:
    count = 0
    with gzip.open(path, "wt", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
            handle.write("\n")
            count += 1
    return count


def _read_jsonl_gz(path: Path) -> List[Dict]:
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _git(command: Sequence[str]) -> str:
    completed = subprocess.run(
        ["git", *command],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    return (completed.stdout or "").strip()


def _scorer_map_hash() -> str:
    from weilan.lab.eval_20_8d import POLYSEMY_HEAD_MAP, TERM_MAP

    payload = {
        "term_map": {key: sorted(value) for key, value in TERM_MAP.items()},
        "polysemy_head_map": {
            key: sorted(value) for key, value in POLYSEMY_HEAD_MAP.items()
        },
    }
    return hashlib.sha256(_json_bytes(payload)).hexdigest()


def scene_fingerprint(provider) -> Dict:
    from weilan.lab.m6a_scale_probe import SOURCE_PATH

    corpus_path = Path(SOURCE_PATH)
    controlled_path = Path("corpus") / "controlled_small_semantic_corpus_20_6" / "corpus.json"
    cache_path = Path("memory_store") / "embedding_cache.json"
    dirty_paths = _git(["status", "--short"]).splitlines()
    diff_hash = hashlib.sha256(
        (_git(["diff", "--binary"]) + _git(["diff", "--cached", "--binary"])).encode("utf-8")
    ).hexdigest()
    return {
        "schema": "m6b_30k_forensic_snapshot.v1",
        "git_commit": _git(["rev-parse", "HEAD"]),
        "git_branch": _git(["branch", "--show-current"]),
        "dirty_paths": dirty_paths,
        "dirty_diff_hash": diff_hash,
        "run_command": (
            "python -u -m weilan.lab.m6b_30k_forensic_snapshot --capture"
        ),
        "launcher_required": "wmi_detached",
        "python": sys.version,
        "platform": platform.platform(),
        "corpus_path": str(corpus_path),
        "corpus_sha256": _sha256(corpus_path),
        "record_range": [0, 30000],
        "provider_kind": provider.provider_kind,
        "embedding_cache_sha256": _sha256(cache_path) if cache_path.exists() else None,
        "controlled_corpus_sha256": _sha256(controlled_path),
        "scorer_map_sha256": _scorer_map_hash(),
        "source_report_sha256": _fingerprint(SOURCE_REPORT),
        "breakdown_sha256": _fingerprint(BREAKDOWN),
        "failure_trace_sha256": _fingerprint(TRACE_PATH),
        "constants": {
            "AVG_LINK_THRESHOLD": AVG_LINK_THRESHOLD,
            "SPLIT_DELTA": SPLIT_DELTA,
            "W_EMBEDDING": W_EMBEDDING,
            "W_SYMBOLIC": W_SYMBOLIC,
        },
    }


def _jaccard(left: Sequence[str], right: Sequence[str]) -> float:
    a, b = set(left), set(right)
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def assignment_matrix(
    text: str,
    clusters,
    provider,
) -> Dict:
    occurrence = next(
        row
        for row in sentence_occurrences(text, "forensic")
        if row.surface == POLYSEMY_SUBJECT
    )
    vector = tuple(provider.vector(occurrence.sentence_text))
    rows = []
    for cluster in clusters:
        centroid = tuple(cluster.centroid())
        emb = max(0.0, cosine(vector, centroid))
        symbolic = (
            sum(_jaccard(occurrence.context_tokens, ctx) for ctx in cluster.member_contexts)
            / len(cluster.member_contexts)
        )
        blended = W_EMBEDDING * emb + W_SYMBOLIC * symbolic
        rows.append({
            "cluster_anchor": cluster.member_refs[0],
            "cluster_id": cluster.cluster_id,
            "embedding_component": emb,
            "symbolic_component": symbolic,
            "blended_score": blended,
            "threshold_gap": blended - AVG_LINK_THRESHOLD,
        })
    rows.sort(key=lambda row: (-row["blended_score"], row["cluster_id"]))
    for rank, row in enumerate(rows, start=1):
        row["rank"] = rank
    best = rows[0] if rows else None
    tie = bool(
        len(rows) > 1
        and rows[1]["blended_score"] >= rows[0]["blended_score"] - 1e-9
    )
    assigned = bool(best and best["blended_score"] >= AVG_LINK_THRESHOLD and not tie)
    return {
        "text": text,
        "occurrence_ref": occurrence.occurrence_ref,
        "context_tokens": list(occurrence.context_tokens),
        "vector_hash": hashlib.sha256(_json_bytes(vector)).hexdigest(),
        "scores": rows,
        "assigned_cluster_anchor": best["cluster_anchor"] if assigned else None,
        "assigned_cluster_id": best["cluster_id"] if assigned else None,
        "assigned_score": best["blended_score"] if assigned else None,
        "abstained": not assigned,
        "abstain_reason": (
            "no_clusters" if best is None
            else "tie" if tie
            else "below_threshold" if best["blended_score"] < AVG_LINK_THRESHOLD
            else None
        ),
        "nearest_rival_gap": (
            rows[0]["blended_score"] - rows[1]["blended_score"]
            if len(rows) > 1
            else None
        ),
    }


def _serialize_candidate(candidate) -> Dict:
    return {
        "candidate_id": candidate.candidate_id,
        "sentence_ref": candidate.sentence_ref,
        "slot_key": candidate.slot_key,
        "role_type": candidate.role_type,
        "source_term": candidate.source_term,
        "target_term": candidate.target_term,
        "negated": candidate.negated,
        "rule_id": candidate.rule_id,
        "pattern_evidence": candidate.pattern_evidence,
        "profile_fit": candidate.profile_fit,
        "prior": candidate.prior,
        "marker_trace": list(candidate.marker_trace),
    }


def _serialize_slot(result) -> Dict:
    return {
        "slot_key": result.slot_key,
        "sentence_ref": result.sentence_ref,
        "candidates": [_serialize_candidate(row) for row in result.candidates],
        "initial_q": dict(result.initial_q),
        "final_q": dict(result.final_q),
        "initial_top": result.initial_top,
        "final_winner_id": result.final_winner_id,
        "final_winner_role": result.final_winner_role,
        "flipped": result.flipped,
        "margin_initial": result.margin_initial,
        "margin_final": result.margin_final,
        "deferred": result.deferred,
        "q_conserved_all_steps": result.q_conserved_all_steps,
        "attribution": dict(result.attribution),
        "steps": [
            {
                "step_index": step.step_index,
                "stage": step.stage,
                "q_map": dict(step.q_map),
                "q_conserved": step.q_conserved,
                "breakdowns": {
                    candidate_id: asdict(breakdown)
                    for candidate_id, breakdown in step.breakdowns
                },
            }
            for step in result.steps
        ],
    }


def _content_key_text(key) -> str:
    role, source, target, negated = key
    return f"{role}|{source}|{target}|{int(negated)}"


def _item_signal_trace(clone, item) -> Tuple[Dict, Dict]:
    index = clone.cursor
    candidates = generate_role_candidates(
        sentence_index=index, text=item.text, profiles=clone._profiles
    )
    recurrence = {
        _content_key_text(key): count
        for key, count in clone._recurrence_table(candidates).items()
    }
    frame = build_working_frame(
        item.text,
        f"forensic:{index}",
        clone.type_records,
        clone.member_occurrences,
        clone.records,
        clone.provider(),
        type_index=clone._type_recall_index,
        winner_index=clone._winner_recall_index,
        recall_use_member_avg=clone.recall_use_member_avg,
    )
    result = clone.step(item.text)
    winners = winners_of(result.slot_results)
    verdict = evaluate_item(item, winners)
    signal = {
        "item_ref": item.item_id,
        "text": item.text,
        "frame_index": result.frame_index,
        "candidates": [_serialize_candidate(row) for row in candidates],
        "slot_groups": {
            slot: [row.candidate_id for row in candidates if row.slot_key == slot]
            for slot in sorted({row.slot_key for row in candidates})
        },
        "recurrence_table": recurrence,
        "winner_supports": dict(result.recall_supports),
        "assignments": [
            {
                "occurrence_ref": row.occurrence_ref,
                "surface": row.surface,
                "type_id": row.type_id,
                "similarity": row.similarity,
                "abstained": row.abstained,
                "reason": row.reason,
                "relation_id": row.relation.relation_id if row.relation else None,
            }
            for row in frame.assignments
        ],
        "recalled_types": [
            {
                "type_id": row.type_id,
                "surface": row.surface,
                "member_count": row.member_count,
                "member_refs": list(row.member_refs),
            }
            for row in frame.recalled_types
        ],
        "recalled_winners": [
            {
                "record_id": row.record_id,
                "content_key": list(row.content_key),
                "strength": row.strength,
                "win_count": row.win_count,
                "distinct_source_count": distinct_source_count(row),
                "eligible": recall_eligible(row),
                "lineage": [asdict(entry) for entry in row.lineage],
            }
            for row in frame.recalled_winners
        ],
        "slot_results": [_serialize_slot(row) for row in result.slot_results],
        "winner_tuples": [
            {
                "slot_key": row.slot_key,
                "role_type": row.role_type,
                "source_term": row.source_term,
                "target_term": row.target_term,
                "negated": row.negated,
                "deferred": row.deferred,
                "margin_final": row.margin_final,
            }
            for row in winners
        ],
    }
    lab = {
        "item_ref": item.item_id,
        "validation_group": item.validation_group,
        "expected_role": item.expected_role,
        "canonical_scorer": {
            "correct": verdict.correct,
            "reason": verdict.reason,
        },
    }
    return signal, lab


def _profile_snapshot(scheduler) -> Dict:
    return {
        word: {
            "occurrence_count": profile.occurrence_count,
            "after_predicative_count": profile.after_predicative_count,
            "after_nominal_intro_count": profile.after_nominal_intro_count,
        }
        for word, profile in sorted(scheduler._profiles.items())
    }


def _cluster_payload(cluster, all_occurrences: Dict) -> Dict:
    centroid = tuple(cluster.centroid())
    member_vectors = [
        all_occurrences[ref]["vector"]
        for ref in cluster.member_refs
        if ref in all_occurrences
    ]
    cohesion = (
        sum(max(0.0, cosine(vector, centroid)) for vector in member_vectors)
        / len(member_vectors)
        if member_vectors
        else 0.0
    )
    return {
        "cluster_id": cluster.cluster_id,
        "cluster_anchor": cluster.member_refs[0],
        "member_refs": list(cluster.member_refs),
        "member_count": cluster.count,
        "member_contexts": [list(row) for row in cluster.member_contexts],
        "source_sentence_refs": list(cluster.source_sentences),
        "vector_sum": list(cluster.vector_sum),
        "centroid": list(centroid),
        "centroid_hash": hashlib.sha256(_json_bytes(centroid)).hexdigest(),
        "cohesion": cohesion,
        "stable": cluster.stable,
    }


def _watchlist_summary(scheduler) -> Dict:
    out = {}
    for surface in WATCHLIST:
        clusters = scheduler._online.clusters.get(surface, ())
        pending = scheduler._online._pending.get(surface, ())
        counts = sorted((cluster.count for cluster in clusters), reverse=True)
        recalled_heads = Counter()
        for record in scheduler.records.values():
            if not recall_eligible(record):
                continue
            role, source, target, negated = record.content_key
            if negated or surface not in (source, target):
                continue
            other = target if source == surface else source
            recalled_heads[(role, other)] += distinct_source_count(record)
        out[surface] = {
            "occurrence_count": scheduler._online._seen.get(surface, 0),
            "cluster_count": len(clusters),
            "stable_cluster_count": sum(1 for cluster in clusters if cluster.stable),
            "provisional_cluster_count": sum(1 for cluster in clusters if not cluster.stable),
            "pending_or_unassigned_count": len(pending),
            "assignment_probe_count": 0,
            "assignment_abstain_count": 0,
            "assignment_abstain_reasons": {},
            "top_cluster_member_counts": counts[:10],
            "member_count_distribution": counts,
            "cohesion_summary": [
                {
                    "cluster_anchor": cluster.member_refs[0],
                    "member_count": cluster.count,
                    "stable": cluster.stable,
                }
                for cluster in sorted(clusters, key=lambda row: (-row.count, row.member_refs[0]))[:10]
            ],
            "top_recalled_heads": [
                {
                    "role_type": role,
                    "head": head,
                    "source_weight": weight,
                }
                for (role, head), weight in recalled_heads.most_common(10)
            ],
        }
    return out


def _forbidden_keys(value, path="") -> List[str]:
    found = []
    if isinstance(value, dict):
        for key, child in value.items():
            current = f"{path}.{key}" if path else key
            if key in FORBIDDEN_SIGNAL_FIELDS:
                found.append(current)
            found.extend(_forbidden_keys(child, current))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(_forbidden_keys(child, f"{path}[{index}]"))
    return found


def _manifest_entry(path: Path, row_count: Optional[int] = None) -> Dict:
    return {
        "path": path.name,
        "bytes": path.stat().st_size,
        "sha256": _sha256(path),
        "row_count": row_count,
    }


def validate_snapshot(directory: Path) -> Dict:
    directory = Path(directory)
    manifest_path = directory / "manifest.json"
    if not manifest_path.exists():
        raise SnapshotError("manifest missing (unsealed snapshot)")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("version") != "m6b_30k_forensic_snapshot.v1":
        raise SnapshotError("snapshot manifest version mismatch")
    if manifest.get("status") != "sealed":
        raise SnapshotError("snapshot is not sealed")
    entries = manifest.get("files")
    if not isinstance(entries, list):
        raise SnapshotError("snapshot manifest files missing")
    required_files = {
        "baseline_floor.json",
        *SIGNAL_FILES,
        "lab_sidecar.json",
        "integrity.json",
    }
    entry_paths = [entry.get("path") for entry in entries]
    if len(entry_paths) != len(set(entry_paths)):
        raise SnapshotError("snapshot manifest contains duplicate file entries")
    if set(entry_paths) != required_files:
        raise SnapshotError(
            f"snapshot manifest file set mismatch: {set(entry_paths)}"
        )
    entry_by_path = {entry["path"]: entry for entry in entries}
    for entry in entries:
        path = directory / entry["path"]
        if (
            not path.exists()
            or path.stat().st_size != entry.get("bytes")
            or _sha256(path) != entry.get("sha256")
        ):
            raise SnapshotError(f"file integrity failed: {entry['path']}")

    baseline = json.loads(
        (directory / "baseline_floor.json").read_text(encoding="utf-8")
    )
    scale = baseline.get("scale")
    fingerprint = manifest.get("scene_fingerprint", {})
    if (
        fingerprint.get("schema") != "m6b_30k_forensic_snapshot.v1"
        or fingerprint.get("record_range") != [0, scale]
    ):
        raise SnapshotError("scene fingerprint range/schema mismatch")
    if fingerprint.get("constants") != {
        "AVG_LINK_THRESHOLD": AVG_LINK_THRESHOLD,
        "SPLIT_DELTA": SPLIT_DELTA,
        "W_EMBEDDING": W_EMBEDDING,
        "W_SYMBOLIC": W_SYMBOLIC,
    }:
        raise SnapshotError("snapshot frozen constants moved")
    if directory.resolve() == FINAL_DIR.resolve():
        failed_ids = tuple(row.get("item_id") for row in baseline.get("failed_items", ()))
        if (
            scale != 30000
            or baseline.get("overall") != EXPECTED_OVERALL
            or baseline.get("by_group") != EXPECTED_GROUPS
            or failed_ids != EXPECTED_FAILURE_IDS
        ):
            raise SnapshotError("official snapshot floor/breakdown scene mismatch")

    occurrences = _read_jsonl_gz(directory / "apple_occurrences.jsonl.gz")
    occurrence_entry = entry_by_path["apple_occurrences.jsonl.gz"]
    if occurrence_entry.get("row_count") != len(occurrences):
        raise SnapshotError("occurrence manifest row_count mismatch")
    clusters = json.loads((directory / "apple_clusters.json").read_text(encoding="utf-8"))
    integrity = json.loads((directory / "integrity.json").read_text(encoding="utf-8"))
    occurrence_refs = [row["occurrence_ref"] for row in occurrences]
    if len(occurrence_refs) != len(set(occurrence_refs)):
        raise SnapshotError("duplicate occurrence refs")

    import numpy as np

    with np.load(directory / "apple_vectors.npz") as vector_file:
        vectors = vector_file["vectors"]
        vector_refs = [str(ref) for ref in vector_file["occurrence_refs"].tolist()]
    vector_manifest = integrity.get("vector_manifest", {})
    if (
        str(vectors.dtype) != vector_manifest.get("dtype")
        or list(vectors.shape) != vector_manifest.get("shape")
        or vector_refs != vector_manifest.get("occurrence_ref_order")
        or set(vector_refs) != set(occurrence_refs)
        or len(vector_refs) != len(occurrence_refs)
    ):
        raise SnapshotError("vector manifest/order mismatch")
    vectors_by_ref = {
        ref: tuple(float(value) for value in vector)
        for ref, vector in zip(vector_refs, vectors)
    }
    for occurrence in occurrences:
        vector = vectors_by_ref[occurrence["occurrence_ref"]]
        if hashlib.sha256(_json_bytes(vector)).hexdigest() != occurrence.get(
            "vector_hash"
        ):
            raise SnapshotError(
                f"occurrence vector hash mismatch: {occurrence['occurrence_ref']}"
            )

    member_refs = [
        ref for cluster in clusters["clusters"] for ref in cluster["member_refs"]
    ]
    pending_refs = clusters["pending_refs"]
    duplicate_count = sum(count - 1 for count in Counter(member_refs + pending_refs).values() if count > 1)
    expected = integrity["online_conservation"]
    actual = {
        "clustered_member_count": len(member_refs),
        "pending_or_unassigned_count": len(pending_refs),
        "duplicate_or_replayed_ref_count": duplicate_count,
        "total_occurrence_count": len(occurrence_refs),
    }
    if actual != expected:
        raise SnapshotError(f"online conservation mismatch: {actual} != {expected}")
    if set(member_refs + pending_refs) != set(occurrence_refs):
        raise SnapshotError("occurrence/member ref closure failed")

    for cluster in clusters["clusters"]:
        count = cluster["member_count"]
        if count <= 0 or count != len(cluster["member_refs"]):
            raise SnapshotError(
                f"cluster member count mismatch: {cluster['cluster_anchor']}"
            )
        try:
            member_vectors = [
                vectors_by_ref[ref] for ref in cluster["member_refs"]
            ]
        except KeyError as missing:
            raise SnapshotError(
                f"cluster vector ref missing: {missing.args[0]}"
            ) from missing
        vector_sum = [
            sum(parts) for parts in zip(*member_vectors)
        ]
        if vector_sum != cluster["vector_sum"]:
            raise SnapshotError(
                f"cluster vector sum replay failed: {cluster['cluster_anchor']}"
            )
        recomputed = [value / count for value in vector_sum]
        if recomputed != cluster["centroid"]:
            raise SnapshotError(f"centroid replay failed: {cluster['cluster_anchor']}")

    assignment = json.loads(
        (directory / "assignment_matrix_002_003.json").read_text(encoding="utf-8")
    )
    for row in assignment.values():
        if not row["scores"]:
            raise SnapshotError("assignment matrix stores no per-cluster scores")
        for expected_rank, score in enumerate(row["scores"], start=1):
            if any(
                key not in score
                for key in (
                "embedding_component", "symbolic_component",
                "blended_score", "threshold_gap", "rank",
                )
            ):
                raise SnapshotError(
                    "assignment matrix missing recomputable components"
                )
            blended = (
                W_EMBEDDING * score["embedding_component"]
                + W_SYMBOLIC * score["symbolic_component"]
            )
            if (
                abs(blended - score["blended_score"]) > 1e-12
                or abs(
                    score["threshold_gap"]
                    - (score["blended_score"] - AVG_LINK_THRESHOLD)
                ) > 1e-12
                or score["rank"] != expected_rank
            ):
                raise SnapshotError("assignment component replay failed")

    signal_values = [
        json.loads((directory / name).read_text(encoding="utf-8"))
        for name in (
            "profiles.json", "apple_clusters.json",
            "assignment_matrix_002_003.json",
            "item_trace_002_003.json",
            "watchlist_surface_summary.json",
        )
    ]
    forbidden = [key for value in signal_values for key in _forbidden_keys(value)]
    if forbidden:
        raise SnapshotError(f"label contamination in signal snapshot: {forbidden[:5]}")

    signal_hashes = {
        name: _sha256(directory / name) for name in SIGNAL_FILES
    }
    if signal_hashes != integrity["signal_hashes_without_sidecar"]:
        raise SnapshotError("signal hashes changed relative to sidecar-free seal")
    return {
        "passed": True,
        "files": len(manifest["files"]),
        "apple_occurrences": len(occurrences),
        "apple_clusters": len(clusters["clusters"]),
    }


def capture_snapshot(provider, limit: int = 30000, output_dir: Path = FINAL_DIR) -> Dict:
    from weilan.lab.m6a_scale_probe import leipzig_stream, refresh_type_snapshot_no_disk
    from weilan.lab.m6b_entry1_probe import (
        _install_read_only_probe_methods,
        clone_for_floor,
        floor_breakdown_from_scheduler,
    )
    from weilan.runtime.scheduler import FrameStreamScheduler

    if output_dir.exists() and (output_dir / "manifest.json").exists():
        existing = json.loads((output_dir / "manifest.json").read_text(encoding="utf-8"))
        if existing.get("status") == "sealed" and limit == 30000:
            raise SnapshotError("sealed 30k baseline already exists; repeat capture refused")

    temp_dir = (
        TEMP_DIR if output_dir == FINAL_DIR
        else Path(str(output_dir) + ".unsealed")
    )
    shutil.rmtree(temp_dir, ignore_errors=True)
    temp_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="weilan_m6b_forensic_work_") as work:
        scheduler = FrameStreamScheduler(Path(work), provider=provider)
        _install_read_only_probe_methods(scheduler)
        profiles_10k = None
        for index, text in enumerate(leipzig_stream(limit), start=1):
            scheduler.step(text)
            if index == 10000:
                profiles_10k = _profile_snapshot(scheduler)
            if index % 1000 == 0:
                print(f"  [forensic-snapshot] {index}/{limit}", flush=True)
        if limit < 30000:
            # Smoke-only fixture: a short real prefix may contain no 苹果 at all,
            # which cannot exercise topology/vector/assignment serialization.
            # Append the existing controlled texts once. The formal 30k branch
            # never enters this block.
            for item in load_items():
                scheduler.step(item.text)
            print(
                f"  [forensic-snapshot smoke] appended {len(load_items())} "
                "controlled texts for schema exercise",
                flush=True,
            )
        refresh_type_snapshot_no_disk(scheduler)
        breakdown = floor_breakdown_from_scheduler(scheduler, scheduler.cursor)
        if limit == 30000:
            if (
                breakdown["overall"] != EXPECTED_OVERALL
                or breakdown["by_group"] != EXPECTED_GROUPS
                or tuple(row["item_id"] for row in breakdown["failed_items"])
                != EXPECTED_FAILURE_IDS
            ):
                raise SnapshotError("scene mismatch: floor/breakdown differs")

        fingerprint = scene_fingerprint(provider)
        fingerprint["record_range"] = [0, scheduler.cursor]
        fingerprint["corpus_prefix_sha256"] = hashlib.sha256(
            "\n".join(scheduler.texts).encode("utf-8")
        ).hexdigest()
        fingerprint["embedding_dimension"] = len(
            provider.vector(scheduler.texts[0])
        )

        apple_clusters = scheduler._online.clusters.get(POLYSEMY_SUBJECT, ())
        apple_pending = scheduler._online._pending.get(POLYSEMY_SUBJECT, ())
        export_type_by_anchor = {
            record.member_refs[0]: record.type_id
            for record in scheduler.type_records
            if record.surface == POLYSEMY_SUBJECT and record.member_refs
        }
        occurrence_map = {}
        ordered_occurrences = []
        vector_rows = []
        vector_refs = []
        for cluster in apple_clusters:
            for ref, context in zip(cluster.member_refs, cluster.member_contexts):
                index = int(ref.split(":")[1][1:])
                text = scheduler._frame_text(index)
                tokens = list(scheduler._frame_tokens(index))
                vector = tuple(provider.vector(text))
                row = {
                    "occurrence_ref": ref,
                    "sentence_index": index,
                    "sentence_ref": f"s{index:02d}",
                    "sentence_text": text,
                    "tokens": tokens,
                    "context_tokens": list(context),
                    "runtime_token_present": POLYSEMY_SUBJECT in tokens,
                    "substring_present": POLYSEMY_SUBJECT in text,
                    "vector_hash": hashlib.sha256(_json_bytes(vector)).hexdigest(),
                    "current_cluster_anchor": cluster.member_refs[0],
                    "current_cluster_id": cluster.cluster_id,
                    "current_persisted_type_id": export_type_by_anchor.get(
                        cluster.member_refs[0]
                    ),
                }
                occurrence_map[ref] = {**row, "vector": vector}
                ordered_occurrences.append(row)
                vector_refs.append(ref)
                vector_rows.append(vector)
        for occurrence in apple_pending:
            vector = tuple(provider.vector(occurrence.sentence_text))
            row = {
                "occurrence_ref": occurrence.occurrence_ref,
                "sentence_index": occurrence.sentence_index,
                "sentence_ref": f"s{occurrence.sentence_index:02d}",
                "sentence_text": occurrence.sentence_text,
                "tokens": [
                    token.text for token in tokenize(occurrence.sentence_text)
                ],
                "context_tokens": list(occurrence.context_tokens),
                "runtime_token_present": True,
                "substring_present": POLYSEMY_SUBJECT in occurrence.sentence_text,
                "vector_hash": hashlib.sha256(_json_bytes(vector)).hexdigest(),
                "current_cluster_anchor": None,
                "current_cluster_id": None,
                "current_persisted_type_id": None,
            }
            occurrence_map[occurrence.occurrence_ref] = {**row, "vector": vector}
            ordered_occurrences.append(row)
            vector_refs.append(occurrence.occurrence_ref)
            vector_rows.append(vector)
        ordered_occurrences.sort(key=lambda row: row["sentence_index"])
        row_count = _write_jsonl_gz(
            temp_dir / "apple_occurrences.jsonl.gz", ordered_occurrences
        )

        import numpy as np

        matrix = np.asarray(vector_rows, dtype=np.float64)
        np.savez_compressed(
            temp_dir / "apple_vectors.npz",
            vectors=matrix,
            occurrence_refs=np.asarray(vector_refs, dtype=str),
        )
        vector_manifest = {
            "dtype": str(matrix.dtype),
            "shape": list(matrix.shape),
            "normalization_state": "provider_output_as_observed",
            "vector_order": "occurrence_refs array order",
            "occurrence_ref_order": vector_refs,
        }

        cluster_rows = [
            _cluster_payload(cluster, occurrence_map) for cluster in apple_clusters
        ]
        eligible_type_evidence = []
        for record in scheduler.records.values():
            role, source, target, negated = record.content_key
            if (
                role == "type_of"
                and not negated
                and POLYSEMY_SUBJECT in (source, target)
                and source != target
                and recall_eligible(record)
            ):
                eligible_type_evidence.append(record)
        for row in cluster_rows:
            row["persisted_type_id"] = export_type_by_anchor.get(
                row["cluster_anchor"]
            )
            rivals = [
                (
                    cosine(row["centroid"], other["centroid"]),
                    other["cluster_anchor"],
                )
                for other in cluster_rows
                if other["cluster_anchor"] != row["cluster_anchor"]
            ]
            rivals.sort(key=lambda pair: (-pair[0], pair[1]))
            row["nearest_rival_cluster_anchor"] = rivals[0][1] if rivals else None
            row["nearest_rival_similarity"] = rivals[0][0] if rivals else None
            member_texts = {
                occurrence_map[ref]["sentence_text"]
                for ref in row["member_refs"]
                if ref in occurrence_map
            }
            evidence = []
            for record in eligible_type_evidence:
                lineage_refs = [
                    entry.sentence_ref for entry in record.lineage
                ]
                lineage_texts = {
                    ref.split(":", 2)[2]
                    for ref in lineage_refs
                    if len(ref.split(":", 2)) == 3
                }
                overlap = sorted(member_texts & lineage_texts)
                if not overlap:
                    continue
                role, source, target, _negated = record.content_key
                evidence.append({
                    "record_id": record.record_id,
                    "head": target if source == POLYSEMY_SUBJECT else source,
                    "lineage_refs": lineage_refs,
                    "matched_member_texts": overlap,
                    "reason": (
                        "eligible type_of deposition lineage overlaps "
                        "cluster member sentence"
                    ),
                })
            row["type_evidence"] = evidence
        _write_json(
            temp_dir / "apple_clusters.json",
            {
                "surface": POLYSEMY_SUBJECT,
                "clusters": cluster_rows,
                "pending_refs": [
                    occurrence.occurrence_ref for occurrence in apple_pending
                ],
                "seen_count": scheduler._online._seen.get(POLYSEMY_SUBJECT, 0),
            },
        )

        matrices = {
            item.item_id: assignment_matrix(
                item.text, apple_clusters, provider
            )
            for item in load_items()
            if item.item_id in TARGET_IDS + ("poly_fruit_002",)
        }
        _write_json(temp_dir / "assignment_matrix_002_003.json", matrices)

        clone = clone_for_floor(scheduler)
        items = load_items()
        for item in items:
            clone.step(item.text)
        signal_traces, lab_rows = {}, {}
        for item in items:
            if item.item_id in TARGET_IDS:
                signal, lab = _item_signal_trace(clone, item)
                signal_traces[item.item_id] = signal
                lab_rows[item.item_id] = lab
            else:
                clone.step(item.text)
        _write_json(temp_dir / "item_trace_002_003.json", signal_traces)
        _write_json(
            temp_dir / "lab_sidecar.json",
            {
                "items": lab_rows,
                "polysemy_head_map": {
                    key: sorted(value) for key, value in POLYSEMY_HEAD_MAP.items()
                },
            },
        )
        _write_json(
            temp_dir / "profiles.json",
            {"at_10k": profiles_10k, "at_final": _profile_snapshot(scheduler)},
        )
        _write_json(
            temp_dir / "watchlist_surface_summary.json",
            {
                "watchlist": list(WATCHLIST),
                "baseline_only_not_verdict_input": True,
                "surfaces": _watchlist_summary(scheduler),
            },
        )
        _write_json(temp_dir / "baseline_floor.json", breakdown)

        member_refs = [
            ref for cluster in apple_clusters for ref in cluster.member_refs
        ]
        pending_refs = [row.occurrence_ref for row in apple_pending]
        duplicate_count = sum(
            count - 1
            for count in Counter(member_refs + pending_refs).values()
            if count > 1
        )
        signal_hashes = {
            name: _sha256(temp_dir / name) for name in SIGNAL_FILES
        }
        integrity = {
            "online_conservation": {
                "clustered_member_count": len(member_refs),
                "pending_or_unassigned_count": len(pending_refs),
                "duplicate_or_replayed_ref_count": duplicate_count,
                "total_occurrence_count": len(ordered_occurrences),
            },
            "signal_hashes_without_sidecar": signal_hashes,
            "watchlist_forbidden_as_verdict_input": True,
            "vector_manifest": vector_manifest,
        }
        _write_json(temp_dir / "integrity.json", integrity)

        files = []
        for name in (
            "baseline_floor.json",
            *SIGNAL_FILES,
            "lab_sidecar.json",
            "integrity.json",
        ):
            files.append(
                _manifest_entry(
                    temp_dir / name,
                    row_count if name == "apple_occurrences.jsonl.gz" else None,
                )
            )
        manifest = {
            "version": "m6b_30k_forensic_snapshot.v1",
            "status": "sealed",
            "scene_fingerprint": fingerprint,
            "files": files,
            "watchlist_file_may_only_be_referenced_by_hash": True,
        }
        _write_json(temp_dir / "manifest.json", manifest)
        validation = validate_snapshot(temp_dir)

    if output_dir.exists():
        shutil.rmtree(output_dir)
    temp_dir.replace(output_dir)
    return validation


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if "--validate" in argv:
            result = validate_snapshot(FINAL_DIR)
        elif "--smoke" in argv:
            provider = default_provider()
            result = capture_snapshot(
                provider,
                limit=200,
                output_dir=Path("memory_store") / "m6b_forensic_smoke",
            )
        elif "--capture" in argv:
            provider = default_provider()
            if provider.provider_kind.startswith("hash_fallback"):
                raise SnapshotError("real embedding model unavailable")
            result = capture_snapshot(provider)
        else:
            print("use --capture, --validate or --smoke")
            return 2
    except SnapshotError as failure:
        print(f"RESULT: FAIL ({failure})")
        return 1
    print(f"RESULT: PASS — {result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
