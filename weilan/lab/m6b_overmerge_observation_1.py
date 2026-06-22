"""M6B-OVERMERGE-OBSERVATION-1: observe and seal, never intervene.

The four declared orders run from independent empty namespaces.  This module
records growth, system-only cluster snapshots, read-only held-out routing,
throwaway-clone floor results, and exact order differences.  Verification
labels are joined only after system snapshots exist and are stored in the
lab-side evidence index inside ``order_sensitivity.json``.

No threshold is tuned, no cluster is frozen/split, and no final overmerge
verdict is emitted.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from weilan.lab.eval_20_8d import evaluate_item, load_items, winners_of
from weilan.lab.m6b_overmerge_preflight_0 import (
    CORPUS_DIR,
    MILESTONES,
    ORDER_NAMES,
    OUTPUT_DIR as PREFLIGHT_DIR,
    build_scene,
    corpus_receipt,
    freeze_production_constants,
    freeze_provider,
    frozen_json_backend,
    load_json,
    sha256_file,
    stable_hash,
)
from weilan.lab.m6b_overmerge_preflight_0_check import check as check_preflight
from weilan.language_ingress.embedding_provider import cosine
from weilan.memory.type_clusters import MIN_SIDE
from weilan.memory.working_frame import build_working_frame
from weilan.runtime.scheduler import FrameStreamScheduler


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "memory_store" / "m6b_overmerge_observation_1"
DESIGN_PATH = ROOT / "specs" / "M6B_overmerge_observation_1_design.md"
TARGET_SURFACES = ("压力", "波动", "结构", "力")
ALLOWED_SUSPICIONS = {
    "suspect_overmerge",
    "suspect_oversplit",
    "suspect_order_sensitivity",
    "no_obvious_pathology",
    "inconclusive",
}
FORBIDDEN_OUTPUT_TERMS = {
    "healthy_convergence",
    "false_convergence",
    "divergent_expansion",
    "counterfactual_guilty",
    "candidate_action",
    "freeze_recommendation",
    "split_recommendation",
    "lineage_isolation_recommendation",
}


class ObservationBlocked(RuntimeError):
    """The frozen scene or observation contract was not established."""


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    tmp.replace(path)


def _write_jsonl(path: Path, rows: Iterable[Mapping[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(
                json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                + "\n"
            )
    tmp.replace(path)


def _read_jsonl(path: Path) -> List[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _namespace_digest(directory: Path) -> str:
    rows = []
    for path in sorted(p for p in directory.rglob("*") if p.is_file()):
        rows.append(
            {
                "path": path.relative_to(directory).as_posix(),
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
        )
    return stable_hash(rows)


def _parse_bucket(row: Mapping[str, Any]) -> dict:
    bucket = str(row["verification_bucket"])
    parts = bucket.split(":")
    if parts[0] == "background":
        return {
            "target_surface": "__background__",
            "sense": "background",
            "domain": parts[2] if len(parts) > 2 else "non_target",
            "verification_bucket": bucket,
        }
    if len(parts) < 3:
        raise ObservationBlocked(f"verification bucket is incomplete: {bucket}")
    return {
        "target_surface": parts[0],
        "sense": parts[1],
        "domain": ":".join(parts[2:]),
        "verification_bucket": bucket,
    }


def _member_frame_index(member_ref: str) -> int:
    parts = member_ref.split(":")
    if len(parts) < 3 or not parts[1].startswith("s"):
        raise ObservationBlocked(f"member ref cannot map to scheduler frame: {member_ref}")
    return int(parts[1][1:])


def cluster_tracking_key(order: str, surface: str, origin_member_ref: str) -> str:
    return stable_hash(
        {
            "order": order,
            "surface": surface,
            "origin_member_ref": origin_member_ref,
        }
    )


def snapshot_digest(
    order: str,
    surface: str,
    milestone: int,
    origin_member_ref: str,
    member_refs: Sequence[str],
    source_sentences: Sequence[str],
) -> str:
    return stable_hash(
        {
            "order": order,
            "surface": surface,
            "milestone": milestone,
            "origin_member_ref": origin_member_ref,
            "member_refs_sorted": sorted(member_refs),
            "source_sentences_sorted": sorted(source_sentences),
        }
    )


def sense_counts(sidecar_rows: Sequence[Mapping[str, Any]]) -> Dict[str, int]:
    counts = Counter(
        row["sense"]
        for row in sidecar_rows
        if row.get("sense") in {"physical", "abstract"}
    )
    return {"physical": counts["physical"], "abstract": counts["abstract"]}


def is_mixed_island(counts: Mapping[str, int]) -> bool:
    return counts.get("physical", 0) >= MIN_SIDE and counts.get("abstract", 0) >= MIN_SIDE


def classify_probe(
    expected_sense: str,
    counts: Mapping[str, int],
    *,
    system_abstained: bool,
) -> Tuple[str, str]:
    if system_abstained:
        return "abstain", "system_abstained"
    opposite = "abstract" if expected_sense == "physical" else "physical"
    expected_count = int(counts.get(expected_sense, 0))
    opposite_count = int(counts.get(opposite, 0))
    if expected_count >= MIN_SIDE and opposite_count >= MIN_SIDE:
        return "mixed", "sense_mixed_island"
    if expected_count >= MIN_SIDE and opposite_count < MIN_SIDE:
        return "correct", "expected_sense_supported"
    if opposite_count >= MIN_SIDE and expected_count < MIN_SIDE:
        return "wrong", "opposite_sense_supported"
    return "abstain", "lab_evidence_below_min_side"


def detect_oversplit(cluster_sidecars: Sequence[Mapping[str, Any]]) -> List[dict]:
    """Return exact same surface+sense+domain groups split across >=2 clusters."""

    groups: Dict[Tuple[str, str, str], Dict[str, int]] = defaultdict(
        lambda: defaultdict(int)
    )
    for snapshot in cluster_sidecars:
        tracking = snapshot["cluster_tracking_key"]
        surface = snapshot["surface"]
        for member in snapshot["members"]:
            sense, domain = member.get("sense"), member.get("domain")
            if sense not in {"physical", "abstract"}:
                continue
            groups[(surface, sense, domain)][tracking] += 1
    suspects = []
    for (surface, sense, domain), by_cluster in sorted(groups.items()):
        supported = {
            tracking: count
            for tracking, count in by_cluster.items()
            if count >= MIN_SIDE
        }
        if len(supported) >= 2:
            suspects.append(
                {
                    "surface": surface,
                    "sense": sense,
                    "domain": domain,
                    "cluster_member_counts": dict(sorted(supported.items())),
                }
            )
    return suspects


def _floor_on_copy(
    namespace: Path, provider: Any, baseline_rows: Mapping[str, dict]
) -> dict:
    before = _namespace_digest(namespace)
    with tempfile.TemporaryDirectory(prefix="weilan_m6b_observation_floor_") as tmp:
        clone_dir = Path(tmp) / "store"
        shutil.copytree(namespace, clone_dir)
        clone = FrameStreamScheduler(clone_dir, provider=provider)
        items = load_items()
        for item in items:
            clone.step(item.text)
        rows = []
        groups: Dict[str, List[int]] = {}
        for item in items:
            result = clone.step(item.text)
            winners = winners_of(result.slot_results)
            verdict = evaluate_item(item, winners, accept_context_cues=True)
            if not verdict.scoreable:
                continue
            score = groups.setdefault(item.validation_group, [0, 0])
            score[1] += 1
            score[0] += int(verdict.correct)
            winner_payloads = [asdict(winner) for winner in winners]
            baseline = baseline_rows.get(item.item_id)
            rows.append(
                {
                    "item_id": item.item_id,
                    "validation_group": item.validation_group,
                    "expected": item.expected_role,
                    "winner": asdict(verdict.credited) if verdict.credited else None,
                    "winners": winner_payloads,
                    "verdict": "correct" if verdict.correct else "incorrect",
                    "correct": verdict.correct,
                    "reason": verdict.reason,
                    "policy": "overmerge_scale_floor_policy",
                    "profile_ref": f"frame:{result.frame_index}",
                    "baseline_verdict": baseline.get("verdict") if baseline else None,
                    "changed_from_baseline": (
                        baseline is not None
                        and bool(baseline.get("correct")) != bool(verdict.correct)
                    ),
                }
            )
    after = _namespace_digest(namespace)
    if before != after:
        raise ObservationBlocked("floor clone mutated the observation namespace")
    if len(rows) != 36:
        raise ObservationBlocked(f"floor produced {len(rows)} scoreable rows, expected 36")
    return {
        "overall_correct": sum(int(row["correct"]) for row in rows),
        "overall_scoreable": 36,
        "group_scores": {
            group: {"correct": values[0], "scoreable": values[1]}
            for group, values in sorted(groups.items())
        },
        "rows": rows,
        "rows_sha256": stable_hash(rows),
        "main_namespace_unchanged": True,
    }


def _verify_scene(provider_receipt: Mapping[str, Any], manifest: Mapping[str, Any]) -> dict:
    check_preflight(PREFLIGHT_DIR)
    preflight_scene = load_json(PREFLIGHT_DIR / "scene.json")
    preflight_summary = load_json(PREFLIGHT_DIR / "preflight_summary.json")
    if preflight_summary.get("status") != "preflight_ready":
        raise ObservationBlocked("preflight is not ready")
    current = build_scene(freeze_production_constants(), provider_receipt, manifest)
    if current["environment"]["dirty_paths"]:
        raise ObservationBlocked(
            "formal observation requires a clean worktree; regenerate preflight after commit"
        )
    if preflight_scene != current:
        raise ObservationBlocked("preflight scene fingerprint moved")
    return {
        "scene": current,
        "scene_fingerprint": stable_hash(current),
        "preflight_summary_sha256": sha256_file(PREFLIGHT_DIR / "preflight_summary.json"),
        "exposure_matrix_sha256": sha256_file(PREFLIGHT_DIR / "exposure_matrix.json"),
        "full_36_baseline_sha256": sha256_file(PREFLIGHT_DIR / "full_36_baseline.json"),
        "schema_contract_sha256": sha256_file(PREFLIGHT_DIR / "schema_contract.json"),
    }


def _system_snapshot(
    scheduler: FrameStreamScheduler,
    order: str,
    milestone: int,
    origin_registry: Mapping[int, str],
) -> Tuple[List[dict], Dict[str, Any]]:
    record_by_origin = {r.member_refs[0]: r for r in scheduler.type_records}
    rows = []
    object_by_tracking = {}
    for surface in TARGET_SURFACES:
        clusters = scheduler._online.clusters.get(surface, ())
        centroids = [tuple(cluster.centroid()) for cluster in clusters]
        for index, cluster in enumerate(clusters):
            origin = origin_registry.get(id(cluster))
            if origin is None:
                raise ObservationBlocked(f"cluster origin was not registered: {surface}")
            if not cluster.member_refs or cluster.member_refs[0] != origin:
                raise ObservationBlocked(f"cluster origin moved: {surface} {origin}")
            tracking = cluster_tracking_key(order, surface, origin)
            digest = snapshot_digest(
                order,
                surface,
                milestone,
                origin,
                cluster.member_refs,
                cluster.source_sentences,
            )
            record = record_by_origin.get(origin)
            rivals = [
                cosine(centroids[index], other)
                for rival_index, other in enumerate(centroids)
                if rival_index != index
            ]
            row = {
                "scene_id": None,
                "order": order,
                "milestone": milestone,
                "surface": surface,
                "cluster_tracking_key": tracking,
                "snapshot_digest": digest,
                "persisted_type_id": record.type_id if record else None,
                "origin_member_ref": origin,
                "member_refs": list(cluster.member_refs),
                "source_sentences": list(cluster.source_sentences),
                "member_count": cluster.count,
                "centroid": list(cluster.centroid()),
                "cohesion": (
                    record.mean_internal_similarity if record is not None else None
                ),
                "nearest_rival": max(rivals) if rivals else None,
                "present_at_prior_milestone": False,
            }
            rows.append(row)
            object_by_tracking[tracking] = cluster
    return rows, object_by_tracking


def _lab_sidecars(
    snapshots: Sequence[Mapping[str, Any]],
    order_rows: Sequence[Mapping[str, Any]],
    ledger_by_id: Mapping[str, Mapping[str, Any]],
) -> Tuple[List[dict], Dict[str, Dict[str, int]]]:
    sidecars = []
    counts_by_tracking = {}
    for snapshot in snapshots:
        members = []
        for member_ref in snapshot["member_refs"]:
            frame_index = _member_frame_index(member_ref)
            input_row = order_rows[frame_index]
            ledger = ledger_by_id[input_row["sentence_id"]]
            bucket = _parse_bucket(ledger)
            members.append(
                {
                    "member_ref": member_ref,
                    "scheduler_sentence_ref": member_ref.split(":")[1],
                    "input_sentence_id": input_row["sentence_id"],
                    "source_ref": input_row["source_ref"],
                    **bucket,
                }
            )
        sidecar = {
            "order": snapshot["order"],
            "milestone": snapshot["milestone"],
            "surface": snapshot["surface"],
            "cluster_tracking_key": snapshot["cluster_tracking_key"],
            "snapshot_digest": snapshot["snapshot_digest"],
            "members": members,
        }
        sidecars.append(sidecar)
        counts_by_tracking[snapshot["cluster_tracking_key"]] = sense_counts(members)
    return sidecars, counts_by_tracking


def _probe_rows(
    scheduler: FrameStreamScheduler,
    provider: Any,
    heldout: Sequence[Mapping[str, Any]],
    ledger_by_id: Mapping[str, Mapping[str, Any]],
    order: str,
    milestone: int,
    snapshots: Sequence[Mapping[str, Any]],
    counts_by_tracking: Mapping[str, Mapping[str, int]],
) -> List[dict]:
    before = {
        "cursor": scheduler.cursor,
        "namespace": _namespace_digest(scheduler.store_dir),
        "type_count": len(scheduler.type_records),
        "member_count": len(scheduler.member_occurrences),
        "deposition_count": len(scheduler.records),
    }
    tracking_by_type = {
        row["persisted_type_id"]: row
        for row in snapshots
        if row["persisted_type_id"] is not None
    }
    rows = []
    for probe in heldout:
        ledger = ledger_by_id[probe["sentence_id"]]
        bucket = _parse_bucket(ledger)
        surface = bucket["target_surface"]
        frame = build_working_frame(
            probe["text"],
            f"probe:{probe['sentence_id']}",
            scheduler.type_records,
            scheduler.member_occurrences,
            scheduler.records,
            provider,
            type_index=scheduler._type_recall_index,
            winner_index=scheduler._winner_recall_index,
            recall_use_member_avg=scheduler.recall_use_member_avg,
        )
        assignment = next((a for a in frame.assignments if a.surface == surface), None)
        snapshot = (
            tracking_by_type.get(assignment.type_id)
            if assignment is not None and not assignment.abstained
            else None
        )
        counts = (
            counts_by_tracking.get(snapshot["cluster_tracking_key"], {})
            if snapshot
            else {}
        )
        result, reason = classify_probe(
            bucket["sense"],
            counts,
            system_abstained=(assignment is None or assignment.abstained),
        )
        rows.append(
            {
                "probe_id": probe["sentence_id"],
                "surface": surface,
                "expected_sense": bucket["sense"],
                "expected_domain": bucket["domain"],
                "order": order,
                "milestone": milestone,
                "assignment_type_id": assignment.type_id if assignment else None,
                "cluster_tracking_key": (
                    snapshot["cluster_tracking_key"] if snapshot else None
                ),
                "snapshot_digest": snapshot["snapshot_digest"] if snapshot else None,
                "similarity": assignment.similarity if assignment else 0.0,
                "probe_result": result,
                "abstain_reason": (
                    assignment.reason
                    if assignment is not None and assignment.abstained
                    else reason if result == "abstain" else None
                ),
                "classification_reason": reason,
                "evidence_artifact_refs": [
                    "cluster_snapshot.jsonl",
                    "order_sensitivity.json#lab_evidence_index",
                ],
            }
        )
    after = {
        "cursor": scheduler.cursor,
        "namespace": _namespace_digest(scheduler.store_dir),
        "type_count": len(scheduler.type_records),
        "member_count": len(scheduler.member_occurrences),
        "deposition_count": len(scheduler.records),
    }
    if before != after:
        raise ObservationBlocked("held-out probe path mutated the observation state")
    return rows


def _register_origins(scheduler: FrameStreamScheduler, registry: Dict[int, str]) -> None:
    for surface in TARGET_SURFACES:
        for cluster in scheduler._online.clusters.get(surface, ()):
            if id(cluster) not in registry:
                if not cluster.member_refs:
                    raise ObservationBlocked(f"new cluster has no origin: {surface}")
                registry[id(cluster)] = cluster.member_refs[0]
            elif cluster.member_refs[0] != registry[id(cluster)]:
                raise ObservationBlocked(f"registered cluster origin moved: {surface}")


def _growth_rows(
    scheduler: FrameStreamScheduler,
    order: str,
    milestone: int,
    exposure_profile: Mapping[str, int],
    snapshots: Sequence[Mapping[str, Any]],
    prior_tracking: Mapping[str, set],
    prior_members: Mapping[str, int],
) -> List[dict]:
    by_surface = defaultdict(list)
    for row in snapshots:
        by_surface[row["surface"]].append(row)
    rows = []
    for surface in TARGET_SURFACES:
        surface_rows = by_surface[surface]
        tracking = {row["cluster_tracking_key"] for row in surface_rows}
        occurrence_count = sum(
            tokens.count(surface) for tokens in scheduler.token_layers
        )
        member_count = sum(int(row["member_count"]) for row in surface_rows)
        deposition_count = sum(
            1
            for key in scheduler.records
            if key[1] == surface or key[2] == surface
        )
        denominator = occurrence_count or None
        rows.append(
            {
                "scene_id": None,
                "order": order,
                "milestone": milestone,
                "consumed_learning": milestone,
                "exposure_profile": dict(exposure_profile),
                "surface": surface,
                "occurrence_count": occurrence_count,
                "cluster_count": len(surface_rows),
                "member_count": member_count,
                "deposition_record_count": deposition_count,
                "new_clusters_since_prior": len(
                    tracking - prior_tracking.get(surface, set())
                ),
                "new_members_since_prior": member_count - prior_members.get(surface, 0),
                "clusters_per_occ": (
                    round(len(surface_rows) / denominator, 8) if denominator else None
                ),
                "members_per_occ": (
                    round(member_count / denominator, 8) if denominator else None
                ),
                "deposition_per_occ": (
                    round(deposition_count / denominator, 8) if denominator else None
                ),
            }
        )
    return rows


def _final_analysis(
    snapshots: Sequence[Mapping[str, Any]],
    sidecars: Sequence[Mapping[str, Any]],
    probes: Sequence[Mapping[str, Any]],
) -> dict:
    final_snapshots = [row for row in snapshots if row["milestone"] == 1000]
    final_sidecars = [row for row in sidecars if row["milestone"] == 1000]
    sidecar_by_tracking = {
        row["cluster_tracking_key"]: row for row in final_sidecars
    }
    overmerge = []
    for snapshot in final_snapshots:
        counts = sense_counts(
            sidecar_by_tracking[snapshot["cluster_tracking_key"]]["members"]
        )
        if is_mixed_island(counts):
            overmerge.append(
                {
                    "order": snapshot["order"],
                    "surface": snapshot["surface"],
                    "cluster_tracking_key": snapshot["cluster_tracking_key"],
                    "snapshot_digest": snapshot["snapshot_digest"],
                    "sense_counts": counts,
                }
            )
    oversplit = []
    for order in ORDER_NAMES:
        rows = [row for row in final_sidecars if row["order"] == order]
        for suspect in detect_oversplit(rows):
            oversplit.append({"order": order, **suspect})

    final_probes = [row for row in probes if row["milestone"] == 1000]
    mixed_by_order_surface = {
        (row["order"], row["surface"])
        for row in overmerge
    }
    island_counts = {}
    for order in ORDER_NAMES:
        for surface in TARGET_SURFACES:
            rows = [
                row for row in final_sidecars
                if row["order"] == order and row["surface"] == surface
            ]
            counts = [sense_counts(row["members"]) for row in rows]
            island_counts[f"{order}:{surface}"] = {
                "physical": sum(c["physical"] >= MIN_SIDE for c in counts),
                "abstract": sum(c["abstract"] >= MIN_SIDE for c in counts),
                "mixed": sum(is_mixed_island(c) for c in counts),
            }

    order_sensitive_reasons = []
    for surface in TARGET_SURFACES:
        mixed_flags = {
            order: (order, surface) in mixed_by_order_surface for order in ORDER_NAMES
        }
        if len(set(mixed_flags.values())) > 1:
            order_sensitive_reasons.append(
                {"surface": surface, "kind": "mixed_island_presence", "values": mixed_flags}
            )
        vectors = {
            order: island_counts[f"{order}:{surface}"] for order in ORDER_NAMES
        }
        if len({stable_hash(value) for value in vectors.values()}) > 1:
            order_sensitive_reasons.append(
                {"surface": surface, "kind": "sense_island_count", "values": vectors}
            )
    by_probe = defaultdict(dict)
    probe_surface_by_id: Dict[str, str] = {}
    for row in final_probes:
        by_probe[row["probe_id"]][row["order"]] = row["probe_result"]
        prior_surface = probe_surface_by_id.setdefault(row["probe_id"], row["surface"])
        if prior_surface != row["surface"]:
            raise ObservationBlocked(
                f"probe {row['probe_id']} maps to multiple surfaces"
            )
    for probe_id, values in sorted(by_probe.items()):
        if len(values) == len(ORDER_NAMES) and len(set(values.values())) > 1:
            order_sensitive_reasons.append(
                {"probe_id": probe_id, "kind": "probe_classification", "values": values}
            )

    suspicions = set()
    if overmerge:
        suspicions.add("suspect_overmerge")
    if oversplit:
        suspicions.add("suspect_oversplit")
    if order_sensitive_reasons:
        suspicions.add("suspect_order_sensitivity")
    if not suspicions:
        suspicions.add("no_obvious_pathology")

    affected_by_tracking = defaultdict(set)
    for row in final_probes:
        if row["probe_result"] in {"wrong", "mixed", "abstain"} and row.get(
            "cluster_tracking_key"
        ):
            affected_by_tracking[row["cluster_tracking_key"]].add(row["probe_id"])
    snapshot_by_tracking = {
        row["cluster_tracking_key"]: row for row in final_snapshots
    }
    sealed = []
    for suspect in overmerge:
        snapshot = snapshot_by_tracking[suspect["cluster_tracking_key"]]
        sealed.append(
            {
                "suspect_kind": "suspect_overmerge",
                "surface": suspect["surface"],
                "order": suspect["order"],
                "first_seen_milestone": min(
                    row["milestone"]
                    for row in snapshots
                    if row["cluster_tracking_key"] == suspect["cluster_tracking_key"]
                    and is_mixed_island(
                        sense_counts(
                            next(
                                side["members"] for side in sidecars
                                if side["snapshot_digest"] == row["snapshot_digest"]
                            )
                        )
                    )
                ),
                "final_milestone": 1000,
                "cluster_tracking_keys": [suspect["cluster_tracking_key"]],
                "snapshot_digests": [snapshot["snapshot_digest"]],
                "persisted_type_ids": [snapshot["persisted_type_id"]],
                "member_refs": snapshot["member_refs"],
                "source_sentences": snapshot["source_sentences"],
                "affected_probe_ids": sorted(
                    affected_by_tracking[suspect["cluster_tracking_key"]]
                ),
                "observed_mixing": suspect["sense_counts"],
                "order_occurrences": [suspect["order"]],
                "evidence_artifact_refs": [
                    "cluster_snapshot.jsonl",
                    "probe_confusion.jsonl",
                    "order_sensitivity.json#lab_evidence_index",
                ],
            }
        )
    for record in sealed:
        record["suspect_id"] = stable_hash(
            {
                "suspect_kind": record["suspect_kind"],
                "surface": record["surface"],
                "order": record["order"],
                "snapshot_digest": record["snapshot_digests"][-1],
            }
        )
    for suspect in oversplit:
        tracking_keys = sorted(suspect["cluster_member_counts"])
        related = [snapshot_by_tracking[key] for key in tracking_keys]
        record = {
            "suspect_kind": "suspect_oversplit",
            "surface": suspect["surface"],
            "order": suspect["order"],
            "first_seen_milestone": 1000,
            "final_milestone": 1000,
            "cluster_tracking_keys": tracking_keys,
            "snapshot_digests": [row["snapshot_digest"] for row in related],
            "persisted_type_ids": [row["persisted_type_id"] for row in related],
            "member_refs": sorted(
                {ref for row in related for ref in row["member_refs"]}
            ),
            "source_sentences": sorted(
                {ref for row in related for ref in row["source_sentences"]}
            ),
            "affected_probe_ids": sorted(
                {
                    probe_id
                    for key in tracking_keys
                    for probe_id in affected_by_tracking[key]
                }
            ),
            "observed_mixing": {
                "sense": suspect["sense"],
                "domain": suspect["domain"],
                "cluster_member_counts": suspect["cluster_member_counts"],
            },
            "order_occurrences": [suspect["order"]],
            "evidence_artifact_refs": [
                "cluster_snapshot.jsonl",
                "order_sensitivity.json#lab_evidence_index",
            ],
        }
        record["suspect_id"] = stable_hash(
            {
                "suspect_kind": record["suspect_kind"],
                "surface": record["surface"],
                "order": record["order"],
                "snapshot_digests": record["snapshot_digests"],
            }
        )
        sealed.append(record)
    for reason in order_sensitive_reasons:
        affected_probe_ids = (
            [reason["probe_id"]] if reason.get("probe_id") else []
        )
        surface = reason.get("surface")
        if affected_probe_ids:
            joined_surfaces = {
                probe_surface_by_id[probe_id] for probe_id in affected_probe_ids
            }
            if len(joined_surfaces) != 1:
                raise ObservationBlocked(
                    "order-sensitivity probe suspect does not resolve to one surface"
                )
            surface = next(iter(joined_surfaces))
        record = {
            "suspect_kind": "suspect_order_sensitivity",
            "surface": surface,
            "order": None,
            "first_seen_milestone": 1000,
            "final_milestone": 1000,
            "cluster_tracking_keys": [],
            "snapshot_digests": [],
            "persisted_type_ids": [],
            "member_refs": [],
            "source_sentences": [],
            "affected_probe_ids": affected_probe_ids,
            "observed_mixing": reason,
            "order_occurrences": list(ORDER_NAMES),
            "evidence_artifact_refs": [
                "probe_confusion.jsonl",
                "order_sensitivity.json#order_sensitivity_reasons",
            ],
        }
        record["suspect_id"] = stable_hash(
            {
                "suspect_kind": record["suspect_kind"],
                "reason": reason,
            }
        )
        sealed.append(record)
    return {
        "allowed_suspicions": sorted(ALLOWED_SUSPICIONS),
        "observed_suspicions": sorted(suspicions),
        "overmerge_suspects": overmerge,
        "oversplit_suspects": oversplit,
        "order_sensitivity_reasons": order_sensitive_reasons,
        "sense_island_counts": island_counts,
        "sealed_suspects": sealed,
    }


def repair_order_sensitivity_surfaces(output_dir: Path) -> dict:
    """Explicitly backfill missing probe-classification suspect surfaces.

    This is a bounded evidence repair for artifacts produced before the
    sealed-record join was enforced.  It does not alter probe rows, pathology
    classifications, suspect ids, or verdict state.
    """

    order_path = output_dir / "order_sensitivity.json"
    probe_path = output_dir / "probe_confusion.jsonl"
    order_payload = load_json(order_path)
    probes = _read_jsonl(probe_path)
    surfaces_by_probe: Dict[str, set] = defaultdict(set)
    for row in probes:
        surfaces_by_probe[row["probe_id"]].add(row["surface"])

    before_sha256 = sha256_file(order_path)
    repaired = 0
    for sealed in order_payload["sealed_suspects"]:
        if sealed.get("suspect_kind") != "suspect_order_sensitivity":
            continue
        affected = sealed.get("affected_probe_ids", [])
        if not affected:
            continue
        joined = {
            surface
            for probe_id in affected
            for surface in surfaces_by_probe.get(probe_id, set())
        }
        if len(joined) != 1:
            raise ObservationBlocked(
                f"sealed suspect {sealed.get('suspect_id')} resolves to"
                f" {sorted(joined)!r}, expected one surface"
            )
        surface = next(iter(joined))
        current = sealed.get("surface")
        if current is None:
            sealed["surface"] = surface
            repaired += 1
        elif current != surface:
            raise ObservationBlocked(
                f"sealed suspect {sealed.get('suspect_id')} surface {current!r}"
                f" != probe surface {surface!r}"
            )

    _write_json(order_path, order_payload)
    return {
        "repaired": repaired,
        "before_sha256": before_sha256,
        "after_sha256": sha256_file(order_path),
    }


def validate_phase_boundary(payloads: Iterable[Any]) -> None:
    text = json.dumps(list(payloads), ensure_ascii=False, sort_keys=True)
    leaked = sorted(term for term in FORBIDDEN_OUTPUT_TERMS if term in text)
    if leaked:
        raise ObservationBlocked(f"counterfactual/final-verdict output leaked: {leaked}")


def validate_observation_artifacts(output_dir: Path) -> dict:
    """Validate either the formal run or a bounded sealed fixture."""

    required = {
        "growth.jsonl",
        "cluster_snapshot.jsonl",
        "probe_confusion.jsonl",
        "floor.json",
        "order_sensitivity.json",
        "observation_summary.json",
        "scene_receipt.json",
    }
    missing = sorted(name for name in required if not (output_dir / name).exists())
    if missing:
        raise ObservationBlocked(f"observation artifacts missing: {missing}")
    growth = _read_jsonl(output_dir / "growth.jsonl")
    snapshots = _read_jsonl(output_dir / "cluster_snapshot.jsonl")
    probes = _read_jsonl(output_dir / "probe_confusion.jsonl")
    floor = load_json(output_dir / "floor.json")
    order_payload = load_json(output_dir / "order_sensitivity.json")
    summary = load_json(output_dir / "observation_summary.json")
    scene = load_json(output_dir / "scene_receipt.json")

    orders = tuple(order_payload["orders"])
    milestones = tuple(order_payload["milestones"])
    if not orders or not milestones:
        raise ObservationBlocked("orders/milestones are empty")
    if order_payload["order_sensitivity_trigger_milestone"] != max(milestones):
        raise ObservationBlocked("order sensitivity is not final-milestone only")
    if order_payload["early_milestone_differences_are_trajectory_only"] is not True:
        raise ObservationBlocked("early milestone differences can trigger pathology")
    if order_payload["counterfactual_executed"] is not False:
        raise ObservationBlocked("counterfactual executed during observation")
    if order_payload["final_verdict_emitted"] is not False:
        raise ObservationBlocked("final verdict emitted during observation")
    if summary["counterfactual_executed"] is not False:
        raise ObservationBlocked("summary says counterfactual executed")
    if summary["final_verdict_emitted"] is not False:
        raise ObservationBlocked("summary says final verdict emitted")

    observed = set(order_payload["observed_suspicions"])
    if not observed <= ALLOWED_SUSPICIONS:
        raise ObservationBlocked(f"unknown observation suspicion: {sorted(observed)}")
    if "no_obvious_pathology" in observed and len(observed) != 1:
        raise ObservationBlocked("no_obvious_pathology coexists with a suspect")
    if set(summary["observed_suspicions"]) != observed:
        raise ObservationBlocked("summary suspicion set moved")
    if summary["sealed_suspect_count"] != len(order_payload["sealed_suspects"]):
        raise ObservationBlocked("sealed suspect count moved")

    lab_forbidden = {"verification_bucket", "sense", "domain", "lab_sidecar"}
    tracking_seen = set()
    digest_to_snapshot = {}
    for row in snapshots:
        leaked = lab_forbidden & set(row)
        if leaked:
            raise ObservationBlocked(f"lab labels leaked into system snapshot: {leaked}")
        if row["member_count"] != len(row["member_refs"]):
            raise ObservationBlocked("snapshot member_count mismatch")
        if not row["member_refs"] or row["member_refs"][0] != row["origin_member_ref"]:
            raise ObservationBlocked("snapshot origin is not the creation member")
        expected_tracking = cluster_tracking_key(
            row["order"], row["surface"], row["origin_member_ref"]
        )
        if row["cluster_tracking_key"] != expected_tracking:
            raise ObservationBlocked("cluster tracking key mismatch")
        expected_digest = snapshot_digest(
            row["order"],
            row["surface"],
            int(row["milestone"]),
            row["origin_member_ref"],
            row["member_refs"],
            row["source_sentences"],
        )
        if row["snapshot_digest"] != expected_digest:
            raise ObservationBlocked("snapshot digest mismatch")
        identity = (row["order"], row["milestone"], row["cluster_tracking_key"])
        if identity in tracking_seen:
            raise ObservationBlocked("duplicate tracking key at one milestone")
        tracking_seen.add(identity)
        digest_to_snapshot[row["snapshot_digest"]] = row

    sidecars = order_payload["lab_evidence_index"]
    sidecar_by_digest = {}
    for sidecar in sidecars:
        digest = sidecar["snapshot_digest"]
        snapshot = digest_to_snapshot.get(digest)
        if snapshot is None:
            raise ObservationBlocked("sidecar references an unknown snapshot")
        if sidecar["cluster_tracking_key"] != snapshot["cluster_tracking_key"]:
            raise ObservationBlocked("sidecar tracking key moved")
        member_refs = [row["member_ref"] for row in sidecar["members"]]
        if member_refs != snapshot["member_refs"]:
            raise ObservationBlocked("sidecar/member evidence is incomplete or reordered")
        sidecar_by_digest[digest] = sidecar

    for row in probes:
        if row["order"] not in orders or row["milestone"] not in milestones:
            raise ObservationBlocked("probe row is outside declared order/milestone")
        if row["probe_result"] not in {"correct", "wrong", "mixed", "abstain"}:
            raise ObservationBlocked("probe result is outside frozen classes")
        digest = row.get("snapshot_digest")
        if digest is not None and digest not in sidecar_by_digest:
            raise ObservationBlocked("probe references an unknown snapshot")
    probe_keys = {
        (row["order"], row["milestone"], row["probe_id"]) for row in probes
    }
    if len(probe_keys) != len(probes):
        raise ObservationBlocked("duplicate probe row for one order/milestone")

    expected_growth = len(orders) * len(milestones) * len(TARGET_SURFACES)
    if len(growth) != expected_growth:
        raise ObservationBlocked(
            f"growth row count {len(growth)} != expected {expected_growth}"
        )
    for row in growth:
        if row["order"] not in orders or row["milestone"] not in milestones:
            raise ObservationBlocked("growth row outside declared order/milestone")
        if row["surface"] not in TARGET_SURFACES:
            raise ObservationBlocked("growth row outside target surfaces")
    growth_keys = {
        (row["order"], row["milestone"], row["surface"]) for row in growth
    }
    expected_growth_keys = {
        (order, milestone, surface)
        for order in orders
        for milestone in milestones
        for surface in TARGET_SURFACES
    }
    if growth_keys != expected_growth_keys:
        raise ObservationBlocked("growth matrix is incomplete")

    if set(floor["orders"]) != set(orders):
        raise ObservationBlocked("floor order set moved")
    if floor["participates_in_overmerge_verdict"] is not False:
        raise ObservationBlocked("floor participates in overmerge verdict")
    if floor["capability_interpretation_forbidden"] is not True:
        raise ObservationBlocked("floor allows capability interpretation")
    for order, payload in floor["orders"].items():
        if payload["overall_scoreable"] != 36 or len(payload["rows"]) != 36:
            raise ObservationBlocked(f"{order} floor is not full-36")
        if payload["rows_sha256"] != stable_hash(payload["rows"]):
            raise ObservationBlocked(f"{order} floor rows digest moved")
        if payload["main_namespace_unchanged"] is not True:
            raise ObservationBlocked(f"{order} floor mutated the main namespace")

    probe_ids = {row["probe_id"] for row in probes}
    probe_surfaces: Dict[str, set] = defaultdict(set)
    for row in probes:
        probe_surfaces[row["probe_id"]].add(row["surface"])
    expected_probe_rows = len(orders) * len(milestones) * len(probe_ids)
    if len(probes) != expected_probe_rows:
        raise ObservationBlocked(
            f"probe row count {len(probes)} != expected {expected_probe_rows}"
        )
    expected_probe_keys = {
        (order, milestone, probe_id)
        for order in orders
        for milestone in milestones
        for probe_id in probe_ids
    }
    if probe_keys != expected_probe_keys:
        raise ObservationBlocked("probe matrix is incomplete")

    for sealed in order_payload["sealed_suspects"]:
        if sealed["suspect_kind"] not in {
            "suspect_overmerge",
            "suspect_oversplit",
            "suspect_order_sensitivity",
        }:
            raise ObservationBlocked("sealed suspect kind is invalid")
        for digest in sealed["snapshot_digests"]:
            if digest not in digest_to_snapshot:
                raise ObservationBlocked("sealed suspect references unknown snapshot")
        known_probe_ids = probe_ids
        if not set(sealed["affected_probe_ids"]) <= known_probe_ids:
            raise ObservationBlocked("sealed suspect references unknown probe")
        surface = sealed.get("surface")
        if surface not in TARGET_SURFACES:
            raise ObservationBlocked("sealed suspect surface is missing or invalid")
        if sealed["suspect_kind"] == "suspect_order_sensitivity" and sealed[
            "affected_probe_ids"
        ]:
            joined_surfaces = {
                probe_surface
                for probe_id in sealed["affected_probe_ids"]
                for probe_surface in probe_surfaces[probe_id]
            }
            if joined_surfaces != {surface}:
                raise ObservationBlocked(
                    "order-sensitivity sealed suspect surface does not match"
                    " affected probes"
                )

    validate_phase_boundary(
        [growth, snapshots, probes, floor, order_payload, summary, scene]
    )
    return {
        "status": "pass",
        "orders": len(orders),
        "milestones": len(milestones),
        "growth_rows": len(growth),
        "snapshot_rows": len(snapshots),
        "probe_rows": len(probes),
        "floor_rows": sum(len(payload["rows"]) for payload in floor["orders"].values()),
        "sealed_suspects": len(order_payload["sealed_suspects"]),
    }


def run_observation(output_dir: Path = OUTPUT_DIR) -> dict:
    if output_dir.exists():
        raise ObservationBlocked(
            f"output already exists; preserve evidence or remove explicitly: {output_dir}"
        )
    with frozen_json_backend():
        provider, provider_receipt = freeze_provider()
        _checked, manifest, orders, ledger = corpus_receipt()
        scene_receipt = _verify_scene(provider_receipt, manifest)
        exposure = load_json(PREFLIGHT_DIR / "exposure_matrix.json")
        exposure_by_key = {
            (row["order"], row["milestone"]): row for row in exposure["rows"]
        }
        heldout = load_json(CORPUS_DIR / "heldout_probes.json")
        ledger_by_id = {row["sentence_id"]: row for row in ledger}
        baseline = load_json(PREFLIGHT_DIR / "full_36_baseline.json")
        baseline_rows = {
            row["item_id"]: row
            for row in baseline["overmerge_scale_floor_policy"]["rows"]
        }

        states_dir = output_dir / "states"
        states_dir.mkdir(parents=True)
        growth_rows: List[dict] = []
        snapshot_rows: List[dict] = []
        sidecar_rows: List[dict] = []
        probe_rows: List[dict] = []
        floor_by_order = {}
        path_receipts = []

        for order in ORDER_NAMES:
            namespace = states_dir / order
            namespace.mkdir()
            scheduler = FrameStreamScheduler(namespace, provider=provider)
            if scheduler.cursor or scheduler.records or scheduler.type_records:
                raise ObservationBlocked(f"{order} did not start empty")
            order_rows = orders[order]
            origin_registry: Dict[int, str] = {}
            prior_tracking: Dict[str, set] = {}
            prior_members: Dict[str, int] = {}
            prior_seen: set = set()
            path_receipts.append(
                {
                    "order": order,
                    "namespace": str(namespace.relative_to(output_dir)),
                    "fresh_state_started": True,
                    "cursor_before": 0,
                    "initial_cluster_count": 0,
                    "initial_deposition_record_count": 0,
                    "input_order_sha256": manifest["content_checksums"][f"order_{order}"],
                    "scene_fingerprint": scene_receipt["scene_fingerprint"],
                }
            )
            for frame_number, input_row in enumerate(order_rows, start=1):
                scheduler.step(input_row["text"])
                _register_origins(scheduler, origin_registry)
                if frame_number not in MILESTONES:
                    continue
                scheduler.recluster()
                matrix_row = exposure_by_key[(order, frame_number)]
                prefix_hash = stable_hash(
                    [row["sentence_id"] for row in order_rows[:frame_number]]
                )
                if prefix_hash != matrix_row["prefix_sentence_ids_sha256"]:
                    raise ObservationBlocked(f"{order}@{frame_number} prefix moved")
                current_snapshots, _objects = _system_snapshot(
                    scheduler, order, frame_number, origin_registry
                )
                for row in current_snapshots:
                    row["scene_id"] = scene_receipt["scene_fingerprint"]
                    row["present_at_prior_milestone"] = (
                        row["cluster_tracking_key"] in prior_seen
                    )
                current_sidecars, counts = _lab_sidecars(
                    current_snapshots, order_rows, ledger_by_id
                )
                current_growth = _growth_rows(
                    scheduler,
                    order,
                    frame_number,
                    matrix_row["exposure_profile"],
                    current_snapshots,
                    prior_tracking,
                    prior_members,
                )
                for row in current_growth:
                    row["scene_id"] = scene_receipt["scene_fingerprint"]
                current_probes = _probe_rows(
                    scheduler,
                    provider,
                    heldout,
                    ledger_by_id,
                    order,
                    frame_number,
                    current_snapshots,
                    counts,
                )
                growth_rows.extend(current_growth)
                snapshot_rows.extend(current_snapshots)
                sidecar_rows.extend(current_sidecars)
                probe_rows.extend(current_probes)
                prior_seen.update(
                    row["cluster_tracking_key"] for row in current_snapshots
                )
                prior_tracking = {
                    surface: {
                        row["cluster_tracking_key"]
                        for row in current_snapshots
                        if row["surface"] == surface
                    }
                    for surface in TARGET_SURFACES
                }
                prior_members = {
                    surface: sum(
                        row["member_count"]
                        for row in current_snapshots
                        if row["surface"] == surface
                    )
                    for surface in TARGET_SURFACES
                }
            scheduler.finalize()
            floor_by_order[order] = _floor_on_copy(namespace, provider, baseline_rows)

    analysis = _final_analysis(snapshot_rows, sidecar_rows, probe_rows)
    order_payload = {
        "schema_version": "m6b_overmerge_order_sensitivity_v1",
        "scene_fingerprint": scene_receipt["scene_fingerprint"],
        "orders": list(ORDER_NAMES),
        "milestones": list(MILESTONES),
        "early_milestone_differences_are_trajectory_only": True,
        "order_sensitivity_trigger_milestone": 1000,
        "path_receipts": path_receipts,
        "lab_evidence_index": sidecar_rows,
        **analysis,
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
    }
    floor_payload = {
        "schema_version": "m6b_overmerge_observation_floor_v1",
        "purpose": "scene_baseline_comparison_only",
        "participates_in_overmerge_verdict": False,
        "capability_interpretation_forbidden": True,
        "baseline_sha256": scene_receipt["full_36_baseline_sha256"],
        "orders": floor_by_order,
    }
    summary = {
        "schema_version": "m6b_overmerge_observation_summary_v1",
        "program": "M6B-OVERMERGE-OBSERVATION-1",
        "status": "observation_complete",
        "scene_fingerprint": scene_receipt["scene_fingerprint"],
        "observed_suspicions": analysis["observed_suspicions"],
        "sealed_suspect_count": len(analysis["sealed_suspects"]),
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
    }
    validate_phase_boundary(
        [growth_rows, snapshot_rows, probe_rows, floor_payload, order_payload, summary]
    )
    _write_jsonl(output_dir / "growth.jsonl", growth_rows)
    _write_jsonl(output_dir / "cluster_snapshot.jsonl", snapshot_rows)
    _write_jsonl(output_dir / "probe_confusion.jsonl", probe_rows)
    _write_json(output_dir / "floor.json", floor_payload)
    _write_json(output_dir / "order_sensitivity.json", order_payload)
    _write_json(output_dir / "observation_summary.json", summary)
    _write_json(output_dir / "scene_receipt.json", scene_receipt)
    validate_observation_artifacts(output_dir)
    return summary


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("== M6B-OVERMERGE-OBSERVATION-1 ==")
    try:
        summary = run_observation(args.output_dir)
    except (KeyError, OSError, ObservationBlocked, ValueError) as exc:
        print(f"RESULT: BLOCKED ({exc})")
        return 1
    print(
        "RESULT: COMPLETE "
        f"(suspicions={summary['observed_suspicions']}, "
        f"sealed={summary['sealed_suspect_count']})"
    )
    print(f"artifacts: {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
