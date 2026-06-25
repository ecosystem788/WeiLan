"""M6B-OVERMERGE-OBSERVATION-2 formal runner, contracts, and validators."""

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
from weilan.lab.m6b_overmerge_preflight_0 import load_json, sha256_file, stable_hash
from weilan.lab.m6b_overmerge_preflight_1 import (
    CORPUS_DIR,
    MILESTONES,
    ORDER_NAMES,
    OUTPUT_DIR as PREFLIGHT_DIR,
    PROGRAM as PREFLIGHT_PROGRAM,
    SYSTEM_SNAPSHOT_FORBIDDEN_FIELDS,
    TARGET_SURFACES,
    build_schema_contract,
    corpus_receipt,
    freeze_provider,
    frozen_json_backend,
)
from weilan.lab.m6b_overmerge_preflight_1_check import check as check_preflight
from weilan.language_ingress.embedding_provider import cosine
from weilan.memory.type_clusters import MIN_SIDE
from weilan.memory.working_frame import build_working_frame
from weilan.runtime.scheduler import FrameStreamScheduler


ROOT = Path(__file__).resolve().parents[2]
PROGRAM = "M6B-OVERMERGE-OBSERVATION-2"
DESIGN_PATH = ROOT / "specs" / "M6B_overmerge_observation_2_design.md"
OUTPUT_DIR = ROOT / "memory_store" / "m6b_overmerge_observation_2"

PREFLIGHT_FILES = (
    "scene.json",
    "exposure_matrix.json",
    "path_receipts.json",
    "full_36_baseline.json",
    "schema_contract.json",
    "preflight_summary.json",
)
OBSERVATION_FILES = (
    "growth.jsonl",
    "cluster_snapshot.jsonl",
    "probe_confusion.jsonl",
    "floor.json",
    "order_sensitivity.json",
    "sealed_suspects.jsonl",
    "scene_receipt.json",
    "observation_summary.json",
)
ALLOWED_SUSPICIONS = {
    "suspect_overmerge",
    "suspect_oversplit",
    "suspect_order_sensitivity",
    "no_obvious_pathology",
    "inconclusive",
}
FORBIDDEN_PHASE_TERMS = {
    "healthy_convergence",
    "false_convergence",
    "divergent_expansion",
    "counterfactual_guilty",
    "candidate_action",
    "why_this_action",
    "freeze_recommendation",
    "split_recommendation",
    "lineage_isolation_recommendation",
}
PROBE_STATE_KEYS = {
    "cursor",
    "namespace_digest",
    "type_count",
    "cluster_count",
    "member_count",
    "deposition_count",
}
PROBE_REQUIRED_FIELDS = {
    "probe_id",
    "surface",
    "expected_sense",
    "subdomain_hint",
    "order",
    "milestone",
    "assignment_type_id",
    "cluster_tracking_key",
    "snapshot_digest",
    "similarity",
    "probe_result",
    "abstain_reason",
    "classification_reason",
    "state_before",
    "state_after",
    "read_only_state_unchanged",
    "evidence_artifact_refs",
}


class ObservationBlocked(RuntimeError):
    """The frozen scene or Observation-2 contract was violated."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ObservationBlocked(message)


def _read_jsonl(path: Path) -> List[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _namespace_digest(directory: Path) -> str:
    rows = []
    for path in sorted(item for item in directory.rglob("*") if item.is_file()):
        rows.append({
            "path": path.relative_to(directory).as_posix(),
            "sha256": sha256_file(path),
            "bytes": path.stat().st_size,
        })
    return stable_hash(rows)


def _member_frame_index(member_ref: str) -> int:
    parts = member_ref.split(":")
    require(
        len(parts) >= 3 and parts[1].startswith("s"),
        f"member ref cannot map to scheduler frame: {member_ref}",
    )
    return int(parts[1][1:])


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def write_jsonl(path: Path, rows: Iterable[Mapping[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(
                json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                + "\n"
            )
    temporary.replace(path)


def parse_verification_bucket(row: Mapping[str, Any]) -> dict:
    """Parse CORPUS-3 buckets; target buckets are exactly surface:sense."""

    bucket = str(row["verification_bucket"])
    if bucket == "background:non_target:diverse_source":
        require(
            row.get("target_surface") == "__background__",
            "background bucket target moved",
        )
        return {
            "target_surface": "__background__",
            "sense": "background",
            "subdomain_hint": row.get("subdomain_hint"),
            "verification_bucket": bucket,
        }
    parts = bucket.split(":")
    require(len(parts) == 2, f"CORPUS-3 bucket must be surface:sense: {bucket}")
    surface, sense = parts
    require(surface in TARGET_SURFACES, f"bucket surface outside CORPUS-3: {surface}")
    require(sense in {"physical", "abstract"}, f"bucket sense is invalid: {sense}")
    require(row.get("target_surface") == surface, "bucket/target surface mismatch")
    require(
        isinstance(row.get("subdomain_hint"), str) and row["subdomain_hint"],
        "target bucket subdomain audit hint is missing",
    )
    return {
        "target_surface": surface,
        "sense": sense,
        "subdomain_hint": row.get("subdomain_hint"),
        "verification_bucket": bucket,
    }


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


def sense_counts(members: Sequence[Mapping[str, Any]]) -> Dict[str, int]:
    counts = Counter(
        row.get("sense")
        for row in members
        if row.get("label_applicable_to_surface", True)
        if row.get("sense") in {"physical", "abstract"}
    )
    return {"physical": counts["physical"], "abstract": counts["abstract"]}


def is_mixed_island(counts: Mapping[str, int]) -> bool:
    return (
        int(counts.get("physical", 0)) >= MIN_SIDE
        and int(counts.get("abstract", 0)) >= MIN_SIDE
    )


def classify_probe(
    expected_sense: str,
    counts: Mapping[str, int],
    *,
    system_abstained: bool,
) -> Tuple[str, str]:
    require(expected_sense in {"physical", "abstract"}, "probe expected sense moved")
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
    """Detect surface+sense islands; subdomain is descriptive only."""

    groups: Dict[Tuple[str, str], Dict[str, List[Mapping[str, Any]]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for sidecar in cluster_sidecars:
        tracking = sidecar["cluster_tracking_key"]
        surface = sidecar["surface"]
        require(surface in TARGET_SURFACES, "oversplit sidecar surface moved")
        for member in sidecar["members"]:
            sense = member.get("sense")
            if sense in {"physical", "abstract"}:
                groups[(surface, sense)][tracking].append(member)

    suspects = []
    for (surface, sense), by_cluster in sorted(groups.items()):
        supported = {
            tracking: members
            for tracking, members in by_cluster.items()
            if len(members) >= MIN_SIDE
        }
        if len(supported) < 2:
            continue
        suspects.append(
            {
                "surface": surface,
                "sense": sense,
                "cluster_member_counts": {
                    tracking: len(members)
                    for tracking, members in sorted(supported.items())
                },
                "subdomain_audit": {
                    tracking: dict(
                        sorted(
                            Counter(
                                str(member.get("subdomain_hint") or "__missing__")
                                for member in members
                            ).items()
                        )
                    )
                    for tracking, members in sorted(supported.items())
                },
            }
        )
    return suspects


def validate_phase_boundary(payloads: Iterable[Any]) -> None:
    text = json.dumps(list(payloads), ensure_ascii=False, sort_keys=True)
    leaked = sorted(term for term in FORBIDDEN_PHASE_TERMS if term in text)
    require(not leaked, f"counterfactual/final-verdict output leaked: {leaked}")


def validate_probe_state_receipt(row: Mapping[str, Any]) -> None:
    before = row["state_before"]
    after = row["state_after"]
    require(set(before) == PROBE_STATE_KEYS, "probe state-before schema moved")
    require(set(after) == PROBE_STATE_KEYS, "probe state-after schema moved")
    require(row.get("read_only_state_unchanged") is True, "probe is not declared read-only")
    require(before == after, "probe path mutated observation state")


def verify_preflight_artifacts(preflight_dir: Path = PREFLIGHT_DIR) -> dict:
    """Cold-read all six PREFLIGHT-1 artifacts and run the live scene gate."""

    missing = [name for name in PREFLIGHT_FILES if not (preflight_dir / name).exists()]
    require(not missing, f"PREFLIGHT-1 artifacts missing: {missing}")
    check_result = check_preflight(preflight_dir)
    payloads = {name: load_json(preflight_dir / name) for name in PREFLIGHT_FILES}
    summary = payloads["preflight_summary.json"]
    scene = payloads["scene.json"]
    schema = payloads["schema_contract.json"]
    exposure = payloads["exposure_matrix.json"]

    require(summary["status"] == "preflight_ready", "PREFLIGHT-1 is not ready")
    require(summary["scene_fingerprint"] == scene["scene_fingerprint"], "preflight scene moved")
    require(schema == build_schema_contract(), "Observation-2 schema contract moved")
    require(exposure["milestones"] == list(MILESTONES), "preflight milestones moved")
    require(len(exposure["rows"]) == len(ORDER_NAMES) * len(MILESTONES), "exposure matrix moved")
    for row in exposure["rows"]:
        require(
            "consumed_sentence_ids_sha256" in row,
            "new consumed sentence-id hash is missing",
        )
        require(
            "prefix_sentence_ids_sha256" not in row,
            "legacy prefix sentence-id hash was accepted",
        )
    for filename in PREFLIGHT_FILES[:-1]:
        receipt = summary["artifacts"].get(filename)
        require(receipt is not None, f"preflight summary omitted {filename}")
        require(
            receipt["sha256"] == sha256_file(preflight_dir / filename),
            f"preflight artifact checksum moved: {filename}",
        )
    require(scene["predecessor_suspects_reusable"] is False, "old suspects became reusable")
    require(
        not scene["environment"]["dirty_paths"],
        "formal observation requires PREFLIGHT frozen on a clean worktree",
    )
    return {
        "schema_version": "m6b_overmerge_observation_2_scene_receipt_v1",
        "program": PROGRAM,
        "preflight_program": PREFLIGHT_PROGRAM,
        "scene_fingerprint": scene["scene_fingerprint"],
        "preflight_check": check_result,
        "preflight_artifacts": {
            name: sha256_file(preflight_dir / name) for name in PREFLIGHT_FILES
        },
        "predecessor_scene_reused": False,
        "predecessor_suspects_consumed": False,
        "suspect_input_artifacts": [],
        "formal_observation_executed": False,
    }


def _state_receipt(scheduler: FrameStreamScheduler) -> dict:
    return {
        "cursor": scheduler.cursor,
        "namespace_digest": _namespace_digest(scheduler.store_dir),
        "type_count": len(scheduler.type_records),
        "cluster_count": sum(
            len(clusters) for clusters in scheduler._online.clusters.values()
        ),
        "member_count": len(scheduler.member_occurrences),
        "deposition_count": len(scheduler.records),
    }


def _register_origins(
    scheduler: FrameStreamScheduler, registry: Dict[int, str]
) -> None:
    for surface in TARGET_SURFACES:
        for cluster in scheduler._online.clusters.get(surface, ()):
            if id(cluster) not in registry:
                require(cluster.member_refs, f"new cluster has no origin: {surface}")
                registry[id(cluster)] = cluster.member_refs[0]
            require(
                cluster.member_refs[0] == registry[id(cluster)],
                f"registered cluster origin moved: {surface}",
            )


def _system_snapshot(
    scheduler: FrameStreamScheduler,
    order: str,
    milestone: int,
    origin_registry: Mapping[int, str],
) -> List[dict]:
    record_by_origin = {record.member_refs[0]: record for record in scheduler.type_records}
    rows = []
    for surface in TARGET_SURFACES:
        clusters = scheduler._online.clusters.get(surface, ())
        centroids = [tuple(cluster.centroid()) for cluster in clusters]
        for index, cluster in enumerate(clusters):
            origin = origin_registry.get(id(cluster))
            require(origin is not None, f"cluster origin was not registered: {surface}")
            require(cluster.member_refs[0] == origin, f"cluster origin moved: {surface}")
            record = record_by_origin.get(origin)
            rivals = [
                cosine(centroids[index], other)
                for rival_index, other in enumerate(centroids)
                if rival_index != index
            ]
            rows.append({
                "scene_id": None,
                "order": order,
                "milestone": milestone,
                "surface": surface,
                "cluster_tracking_key": cluster_tracking_key(order, surface, origin),
                "snapshot_digest": snapshot_digest(
                    order,
                    surface,
                    milestone,
                    origin,
                    cluster.member_refs,
                    cluster.source_sentences,
                ),
                "persisted_type_id": record.type_id if record else None,
                "origin_member_ref": origin,
                "member_refs": list(cluster.member_refs),
                "source_sentences": list(cluster.source_sentences),
                "member_count": cluster.count,
                "centroid": list(cluster.centroid()),
                "cohesion": record.mean_internal_similarity if record else None,
                "nearest_rival": max(rivals) if rivals else None,
                "present_at_prior_milestone": False,
            })
    return rows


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
            require(frame_index < len(order_rows), f"member frame outside order: {member_ref}")
            input_row = order_rows[frame_index]
            ledger_row = ledger_by_id[input_row["sentence_id"]]
            parsed = parse_verification_bucket(ledger_row)
            label_applicable = (
                parsed["sense"] != "background"
                and parsed["target_surface"] == snapshot["surface"]
            )
            members.append({
                "member_ref": member_ref,
                "scheduler_sentence_ref": member_ref.split(":")[1],
                "input_sentence_id": input_row["sentence_id"],
                "source_ref": input_row["source_ref"],
                "label_applicable_to_surface": label_applicable,
                "incidental_cross_surface_occurrence": (
                    parsed["sense"] != "background"
                    and parsed["target_surface"] != snapshot["surface"]
                ),
                **parsed,
            })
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
    before = _state_receipt(scheduler)
    tracking_by_type = {
        row["persisted_type_id"]: row
        for row in snapshots
        if row["persisted_type_id"] is not None
    }
    rows = []
    for probe in heldout:
        parsed = parse_verification_bucket(ledger_by_id[probe["sentence_id"]])
        surface = parsed["target_surface"]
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
        assignment = next(
            (item for item in frame.assignments if item.surface == surface), None
        )
        snapshot = (
            tracking_by_type.get(assignment.type_id)
            if assignment is not None and not assignment.abstained
            else None
        )
        counts = (
            counts_by_tracking.get(snapshot["cluster_tracking_key"], {})
            if snapshot else {}
        )
        result, reason = classify_probe(
            parsed["sense"],
            counts,
            system_abstained=(assignment is None or assignment.abstained or snapshot is None),
        )
        rows.append({
            "probe_id": probe["sentence_id"],
            "surface": surface,
            "expected_sense": parsed["sense"],
            "subdomain_hint": parsed["subdomain_hint"],
            "order": order,
            "milestone": milestone,
            "assignment_type_id": assignment.type_id if assignment else None,
            "cluster_tracking_key": snapshot["cluster_tracking_key"] if snapshot else None,
            "snapshot_digest": snapshot["snapshot_digest"] if snapshot else None,
            "similarity": assignment.similarity if assignment else 0.0,
            "probe_result": result,
            "abstain_reason": (
                assignment.reason
                if assignment is not None and assignment.abstained
                else reason if result == "abstain" else None
            ),
            "classification_reason": reason,
            "state_before": before,
            "state_after": before,
            "read_only_state_unchanged": True,
            "evidence_artifact_refs": [
                "cluster_snapshot.jsonl",
                "order_sensitivity.json#lab_evidence_index",
            ],
        })
    after = _state_receipt(scheduler)
    require(before == after, "held-out probe path mutated observation state")
    for row in rows:
        row["state_after"] = after
    return rows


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
        current = by_surface[surface]
        tracking = {row["cluster_tracking_key"] for row in current}
        occurrence_count = sum(tokens.count(surface) for tokens in scheduler.token_layers)
        member_count = sum(int(row["member_count"]) for row in current)
        deposition_count = sum(
            1 for key in scheduler.records if key[1] == surface or key[2] == surface
        )
        rows.append({
            "scene_id": None,
            "order": order,
            "milestone": milestone,
            "consumed_learning": milestone,
            "exposure_profile": dict(exposure_profile),
            "surface": surface,
            "occurrence_count": occurrence_count,
            "cluster_count": len(current),
            "member_count": member_count,
            "deposition_record_count": deposition_count,
            "new_clusters_since_prior": len(
                tracking - prior_tracking.get(surface, set())
            ),
            "new_members_since_prior": member_count - prior_members.get(surface, 0),
            "clusters_per_occ": round(len(current) / occurrence_count, 8)
            if occurrence_count else None,
            "members_per_occ": round(member_count / occurrence_count, 8)
            if occurrence_count else None,
            "deposition_per_occ": round(deposition_count / occurrence_count, 8)
            if occurrence_count else None,
        })
    return rows


def _floor_on_copy(
    namespace: Path, provider: Any, baseline_rows: Mapping[str, dict]
) -> dict:
    before = _namespace_digest(namespace)
    with tempfile.TemporaryDirectory(prefix="weilan_m6b_observation2_floor_") as tmp:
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
            baseline = baseline_rows.get(item.item_id)
            rows.append({
                "item_id": item.item_id,
                "validation_group": item.validation_group,
                "expected": item.expected_role,
                "winner": asdict(verdict.credited) if verdict.credited else None,
                "winners": [asdict(winner) for winner in winners],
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
            })
    require(before == _namespace_digest(namespace), "floor clone mutated observation state")
    require(len(rows) == 36, f"floor produced {len(rows)} scoreable rows, expected 36")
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


def _first_seen_mixed(
    tracking: str,
    snapshots: Sequence[Mapping[str, Any]],
    sidecar_by_digest: Mapping[str, Mapping[str, Any]],
) -> int:
    milestones = [
        row["milestone"]
        for row in snapshots
        if row["cluster_tracking_key"] == tracking
        and is_mixed_island(
            sense_counts(sidecar_by_digest[row["snapshot_digest"]]["members"])
        )
    ]
    require(milestones, f"mixed cluster has no first-seen evidence: {tracking}")
    return min(milestones)


def _sealed_suspect_id(record: Mapping[str, Any]) -> str:
    kind = record["suspect_kind"]
    if kind == "suspect_overmerge":
        payload = {
            "suspect_kind": kind,
            "surface": record["surface"],
            "order": record["order"],
            "snapshot_digest": record["snapshot_digests"][0],
        }
    elif kind == "suspect_oversplit":
        payload = {
            "suspect_kind": kind,
            "surface": record["surface"],
            "order": record["order"],
            "snapshot_digests": record["snapshot_digests"],
        }
    elif kind == "suspect_order_sensitivity":
        payload = {
            "suspect_kind": kind,
            "surface": record["surface"],
            "reason": record["observed_mixing"],
        }
    else:
        raise ObservationBlocked(f"unknown sealed suspect kind: {kind}")
    return stable_hash(payload)


def _member_set_overlap_matrix(
    final_sidecars: Sequence[Mapping[str, Any]],
) -> List[dict]:
    blocks = []
    for surface in TARGET_SURFACES:
        by_order = {
            order: sorted(
                (
                    row
                    for row in final_sidecars
                    if row["surface"] == surface and row["order"] == order
                ),
                key=lambda row: row["cluster_tracking_key"],
            )
            for order in ORDER_NAMES
        }
        member_sets = {
            row["cluster_tracking_key"]: frozenset(
                member["input_sentence_id"] for member in row["members"]
            )
            for rows in by_order.values()
            for row in rows
        }
        for left_order_index, left_order in enumerate(ORDER_NAMES):
            left_rows = by_order[left_order]
            for right_order in ORDER_NAMES[left_order_index + 1:]:
                right_rows = by_order[right_order]
                cells = []
                for left_index, left in enumerate(left_rows):
                    left_members = member_sets[left["cluster_tracking_key"]]
                    for right_index, right in enumerate(right_rows):
                        right_members = member_sets[right["cluster_tracking_key"]]
                        cells.append([
                            left_index,
                            right_index,
                            len(left_members & right_members),
                            left_members == right_members,
                        ])
                blocks.append({
                    "surface": surface,
                    "left_order": left_order,
                    "left_clusters": [
                        {
                            "cluster_tracking_key": row["cluster_tracking_key"],
                            "member_count": len(
                                member_sets[row["cluster_tracking_key"]]
                            ),
                            "member_sentence_ids_sha256": stable_hash(sorted(
                                member_sets[row["cluster_tracking_key"]]
                            )),
                        }
                        for row in left_rows
                    ],
                    "right_order": right_order,
                    "right_clusters": [
                        {
                            "cluster_tracking_key": row["cluster_tracking_key"],
                            "member_count": len(
                                member_sets[row["cluster_tracking_key"]]
                            ),
                            "member_sentence_ids_sha256": stable_hash(sorted(
                                member_sets[row["cluster_tracking_key"]]
                            )),
                        }
                        for row in right_rows
                    ],
                    "cell_schema": [
                        "left_index",
                        "right_index",
                        "intersection_count",
                        "exact_same_members",
                    ],
                    "cells": cells,
                    "cell_count": len(left_rows) * len(right_rows),
                })
    return blocks


def _endpoint_probe_classifications(
    final_probes: Sequence[Mapping[str, Any]],
) -> List[dict]:
    by_probe: Dict[str, dict] = {}
    for row in final_probes:
        payload = by_probe.setdefault(
            row["probe_id"],
            {
                "probe_id": row["probe_id"],
                "surface": row["surface"],
                "results": {},
            },
        )
        require(payload["surface"] == row["surface"], "probe surface moved at endpoint")
        payload["results"][row["order"]] = row["probe_result"]
    return [by_probe[probe_id] for probe_id in sorted(by_probe)]


def _final_analysis(
    scene_fingerprint: str,
    snapshots: Sequence[Mapping[str, Any]],
    sidecars: Sequence[Mapping[str, Any]],
    probes: Sequence[Mapping[str, Any]],
) -> dict:
    endpoint = max(MILESTONES)
    final_snapshots = [row for row in snapshots if row["milestone"] == endpoint]
    final_sidecars = [row for row in sidecars if row["milestone"] == endpoint]
    sidecar_by_tracking = {
        row["cluster_tracking_key"]: row for row in final_sidecars
    }
    sidecar_by_digest = {row["snapshot_digest"]: row for row in sidecars}
    snapshot_by_tracking = {
        row["cluster_tracking_key"]: row for row in final_snapshots
    }

    overmerge = []
    for snapshot in final_snapshots:
        counts = sense_counts(
            sidecar_by_tracking[snapshot["cluster_tracking_key"]]["members"]
        )
        if is_mixed_island(counts):
            overmerge.append({
                "order": snapshot["order"],
                "surface": snapshot["surface"],
                "cluster_tracking_key": snapshot["cluster_tracking_key"],
                "sense_counts": counts,
            })

    oversplit = []
    for order in ORDER_NAMES:
        order_rows = [row for row in final_sidecars if row["order"] == order]
        oversplit.extend(
            {"order": order, **suspect} for suspect in detect_oversplit(order_rows)
        )

    final_probes = [row for row in probes if row["milestone"] == endpoint]
    member_set_overlap_matrix = _member_set_overlap_matrix(final_sidecars)
    endpoint_probe_classifications = _endpoint_probe_classifications(final_probes)
    mixed_flags = {
        (row["order"], row["surface"]) for row in overmerge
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
                "physical_island_count": sum(
                    item["physical"] >= MIN_SIDE for item in counts
                ),
                "abstract_island_count": sum(
                    item["abstract"] >= MIN_SIDE for item in counts
                ),
                "mixed_island_count": sum(is_mixed_island(item) for item in counts),
            }

    reasons = []
    for surface in TARGET_SURFACES:
        values = {
            order: (order, surface) in mixed_flags for order in ORDER_NAMES
        }
        if len(set(values.values())) > 1:
            reasons.append({
                "surface": surface,
                "kind": "mixed_island_presence",
                "values": values,
            })
        vectors = {
            order: island_counts[f"{order}:{surface}"] for order in ORDER_NAMES
        }
        if len({stable_hash(value) for value in vectors.values()}) > 1:
            reasons.append({
                "surface": surface,
                "kind": "sense_island_count",
                "values": vectors,
            })

    by_probe = defaultdict(dict)
    probe_surface = {}
    for row in final_probes:
        by_probe[row["probe_id"]][row["order"]] = row["probe_result"]
        previous = probe_surface.setdefault(row["probe_id"], row["surface"])
        require(previous == row["surface"], f"probe maps to multiple surfaces: {row['probe_id']}")
    for probe_id, values in sorted(by_probe.items()):
        if len(values) == len(ORDER_NAMES) and len(set(values.values())) > 1:
            reasons.append({
                "probe_id": probe_id,
                "kind": "probe_classification",
                "values": values,
            })

    suspicions = set()
    if overmerge:
        suspicions.add("suspect_overmerge")
    if oversplit:
        suspicions.add("suspect_oversplit")
    if reasons:
        suspicions.add("suspect_order_sensitivity")
    if not suspicions:
        suspicions.add("no_obvious_pathology")

    affected_by_tracking = defaultdict(set)
    for row in final_probes:
        if row["probe_result"] in {"wrong", "mixed", "abstain"} and row.get(
            "cluster_tracking_key"
        ):
            affected_by_tracking[row["cluster_tracking_key"]].add(row["probe_id"])

    sealed = []
    for suspect in overmerge:
        tracking = suspect["cluster_tracking_key"]
        snapshot = snapshot_by_tracking[tracking]
        sidecar = sidecar_by_tracking[tracking]
        record = {
            "suspect_kind": "suspect_overmerge",
            "source_program": PROGRAM,
            "scene_fingerprint": scene_fingerprint,
            "surface": suspect["surface"],
            "order": suspect["order"],
            "first_seen_milestone": _first_seen_mixed(
                tracking, snapshots, sidecar_by_digest
            ),
            "final_milestone": endpoint,
            "cluster_tracking_keys": [tracking],
            "snapshot_digests": [snapshot["snapshot_digest"]],
            "persisted_type_ids": [snapshot["persisted_type_id"]],
            "member_refs": snapshot["member_refs"],
            "source_sentences": snapshot["source_sentences"],
            "affected_probe_ids": sorted(affected_by_tracking[tracking]),
            "observed_mixing": suspect["sense_counts"],
            "subdomain_audit": dict(sorted(Counter(
                str(member["subdomain_hint"]) for member in sidecar["members"]
            ).items())),
            "order_occurrences": [suspect["order"]],
            "evidence_artifact_refs": [
                "cluster_snapshot.jsonl",
                "probe_confusion.jsonl",
                "order_sensitivity.json#lab_evidence_index",
            ],
        }
        record["suspect_id"] = _sealed_suspect_id(record)
        sealed.append(record)

    for suspect in oversplit:
        tracking_keys = sorted(suspect["cluster_member_counts"])
        related = [snapshot_by_tracking[key] for key in tracking_keys]
        record = {
            "suspect_kind": "suspect_oversplit",
            "source_program": PROGRAM,
            "scene_fingerprint": scene_fingerprint,
            "surface": suspect["surface"],
            "order": suspect["order"],
            "first_seen_milestone": endpoint,
            "final_milestone": endpoint,
            "cluster_tracking_keys": tracking_keys,
            "snapshot_digests": [row["snapshot_digest"] for row in related],
            "persisted_type_ids": [row["persisted_type_id"] for row in related],
            "member_refs": sorted({
                ref for row in related for ref in row["member_refs"]
            }),
            "source_sentences": sorted({
                ref for row in related for ref in row["source_sentences"]
            }),
            "affected_probe_ids": sorted({
                probe_id
                for key in tracking_keys
                for probe_id in affected_by_tracking[key]
            }),
            "observed_mixing": {
                "sense": suspect["sense"],
                "cluster_member_counts": suspect["cluster_member_counts"],
            },
            "subdomain_audit": suspect["subdomain_audit"],
            "order_occurrences": [suspect["order"]],
            "evidence_artifact_refs": [
                "cluster_snapshot.jsonl",
                "order_sensitivity.json#lab_evidence_index",
            ],
        }
        record["suspect_id"] = _sealed_suspect_id(record)
        sealed.append(record)

    for reason in reasons:
        affected = [reason["probe_id"]] if reason.get("probe_id") else []
        surface = reason.get("surface")
        if affected:
            surfaces = {probe_surface[probe_id] for probe_id in affected}
            require(len(surfaces) == 1, "probe sensitivity does not resolve to one surface")
            surface = next(iter(surfaces))
        record = {
            "suspect_kind": "suspect_order_sensitivity",
            "source_program": PROGRAM,
            "scene_fingerprint": scene_fingerprint,
            "surface": surface,
            "order": None,
            "first_seen_milestone": endpoint,
            "final_milestone": endpoint,
            "cluster_tracking_keys": [],
            "snapshot_digests": [],
            "persisted_type_ids": [],
            "member_refs": [],
            "source_sentences": [],
            "affected_probe_ids": affected,
            "observed_mixing": reason,
            "subdomain_audit": {},
            "order_occurrences": list(ORDER_NAMES),
            "evidence_artifact_refs": [
                "probe_confusion.jsonl",
                "order_sensitivity.json#order_sensitivity_reasons",
            ],
        }
        record["suspect_id"] = _sealed_suspect_id(record)
        sealed.append(record)

    return {
        "allowed_suspicions": sorted(ALLOWED_SUSPICIONS),
        "observed_suspicions": sorted(suspicions),
        "overmerge_suspects": overmerge,
        "oversplit_suspects": oversplit,
        "order_sensitivity_reasons": reasons,
        "sense_island_counts": island_counts,
        "member_set_overlap_matrix": member_set_overlap_matrix,
        "endpoint_probe_classifications": endpoint_probe_classifications,
        "sealed_suspects": sealed,
    }


def _validate_exposure_receipts(order_payload: Mapping[str, Any]) -> None:
    rows = order_payload["exposure_receipts"]
    expected_keys = {
        (order, milestone) for order in ORDER_NAMES for milestone in MILESTONES
    }
    actual_keys = {(row["order"], row["milestone"]) for row in rows}
    require(actual_keys == expected_keys, "observation exposure receipt matrix moved")
    require(len(rows) == len(expected_keys), "duplicate exposure receipt")
    for row in rows:
        require(
            "consumed_sentence_ids_sha256" in row,
            "consumed sentence-id hash missing",
        )
        require(
            "prefix_sentence_ids_sha256" not in row,
            "legacy prefix sentence-id hash was read",
        )
        require(row["consumed_learning"] == row["milestone"], "consumed learning moved")


def _validate_declared_pathology(
    order_payload: Mapping[str, Any],
    sidecars: Sequence[Mapping[str, Any]],
) -> None:
    final_sidecars = [
        row for row in sidecars if row["milestone"] == max(MILESTONES)
    ]
    expected_overmerge = []
    for sidecar in final_sidecars:
        counts = sense_counts(sidecar["members"])
        if is_mixed_island(counts):
            expected_overmerge.append(
                {
                    "order": sidecar["order"],
                    "surface": sidecar["surface"],
                    "cluster_tracking_key": sidecar["cluster_tracking_key"],
                    "sense_counts": counts,
                }
            )
    expected_oversplit = []
    for order in ORDER_NAMES:
        order_rows = [row for row in final_sidecars if row["order"] == order]
        expected_oversplit.extend(
            {"order": order, **suspect} for suspect in detect_oversplit(order_rows)
        )
    require(
        stable_hash(order_payload["overmerge_suspects"]) == stable_hash(expected_overmerge),
        "declared overmerge suspects do not match frozen evidence",
    )
    require(
        stable_hash(order_payload["oversplit_suspects"]) == stable_hash(expected_oversplit),
        "declared oversplit suspects do not match surface+sense evidence",
    )


def validate_observation_artifacts(
    output_dir: Path = OUTPUT_DIR,
    *,
    fixture: bool = False,
) -> dict:
    """Validate either the formal Observation-2 package or its tiny fixture."""

    missing = [name for name in OBSERVATION_FILES if not (output_dir / name).exists()]
    require(not missing, f"Observation-2 artifacts missing: {missing}")
    growth = _read_jsonl(output_dir / "growth.jsonl")
    snapshots = _read_jsonl(output_dir / "cluster_snapshot.jsonl")
    probes = _read_jsonl(output_dir / "probe_confusion.jsonl")
    sealed = _read_jsonl(output_dir / "sealed_suspects.jsonl")
    floor = load_json(output_dir / "floor.json")
    order_payload = load_json(output_dir / "order_sensitivity.json")
    scene = load_json(output_dir / "scene_receipt.json")
    summary = load_json(output_dir / "observation_summary.json")

    require(scene["program"] == PROGRAM, "scene receipt program moved")
    require(scene["preflight_program"] == PREFLIGHT_PROGRAM, "preflight identity moved")
    if fixture:
        require(scene.get("fixture") is True, "fixture receipt is not marked fixture")
        require(summary["status"] == "fixture_complete", "fixture summary status moved")
        require(
            scene["formal_observation_executed"] is False
            and summary["formal_observation_executed"] is False,
            "fixture claims formal observation execution",
        )
    else:
        require(scene.get("fixture") in {None, False}, "formal receipt is marked fixture")
        require(summary["status"] == "observation_complete", "formal summary is incomplete")
        require(
            scene["formal_observation_executed"] is True
            and summary["formal_observation_executed"] is True,
            "formal observation execution receipt is missing",
        )
        require(
            set(scene["preflight_artifacts"]) == set(PREFLIGHT_FILES),
            "formal scene omitted PREFLIGHT-1 artifact receipts",
        )
    require(scene["predecessor_scene_reused"] is False, "predecessor scene was reused")
    require(
        scene["predecessor_suspects_consumed"] is False,
        "OBSERVATION-1 suspects were consumed",
    )
    require(scene["suspect_input_artifacts"] == [], "suspect input artifacts are forbidden")
    require(order_payload["suspect_source_program"] == PROGRAM, "suspect source program moved")
    require(
        order_payload["predecessor_suspects_consumed"] is False,
        "order payload consumed predecessor suspects",
    )
    require(order_payload["suspect_input_artifacts"] == [], "old suspect artifact was read")
    require(
        order_payload["sealed_suspects_file"] == "sealed_suspects.jsonl",
        "sealed suspect artifact reference moved",
    )
    require(
        order_payload["sealed_suspect_count"] == len(sealed),
        "sealed suspect artifact count moved",
    )
    require(
        order_payload["sealed_suspects_sha256"]
        == sha256_file(output_dir / "sealed_suspects.jsonl"),
        "sealed suspect artifact hash moved",
    )
    require(
        "sealed_suspects" not in order_payload,
        "sealed suspects were embedded in order sensitivity",
    )

    require(order_payload["orders"] == list(ORDER_NAMES), "order set moved")
    require(
        order_payload["scene_fingerprint"] == scene["scene_fingerprint"],
        "order payload scene moved",
    )
    require(order_payload["milestones"] == list(MILESTONES), "old/invalid milestones accepted")
    require(
        order_payload["order_sensitivity_trigger_milestone"] == max(MILESTONES),
        "order sensitivity endpoint moved",
    )
    require(
        order_payload["early_milestone_differences_are_trajectory_only"] is True,
        "early differences can trigger pathology",
    )
    require(order_payload["counterfactual_executed"] is False, "counterfactual executed")
    require(order_payload["final_verdict_emitted"] is False, "final verdict emitted")
    require(summary["program"] == PROGRAM, "summary program moved")
    require(summary["counterfactual_executed"] is False, "summary says counterfactual ran")
    require(summary["final_verdict_emitted"] is False, "summary says final verdict emitted")
    require(summary["scene_fingerprint"] == scene["scene_fingerprint"], "summary scene moved")
    _validate_exposure_receipts(order_payload)
    path_receipts = order_payload["path_receipts"]
    require(len(path_receipts) == len(ORDER_NAMES), "path receipt count moved")
    require(
        {row["order"] for row in path_receipts} == set(ORDER_NAMES),
        "path receipt order set moved",
    )
    require(
        len({row["namespace"] for row in path_receipts}) == len(ORDER_NAMES),
        "order namespaces are not independent",
    )
    for row in path_receipts:
        require(row["fresh_state_started"] is True, "order did not start fresh")
        require(row["cursor_before"] == 0, "order cursor did not start at zero")
        require(row["initial_cluster_count"] == 0, "order cluster state was not empty")
        require(
            row["initial_deposition_record_count"] == 0,
            "order deposition state was not empty",
        )
        require(
            row["scene_fingerprint"] == scene["scene_fingerprint"],
            "path receipt scene moved",
        )
        require(bool(row["input_order_sha256"]), "path receipt input hash missing")
    if not fixture:
        exposure = load_json(PREFLIGHT_DIR / "exposure_matrix.json")
        require(
            order_payload["exposure_receipts"] == exposure["rows"],
            "formal exposure receipts moved from PREFLIGHT-1",
        )
        _receipt, _manifest, formal_orders, _ledger = corpus_receipt()
        path_by_order = {row["order"]: row for row in path_receipts}
        for order in ORDER_NAMES:
            require(
                path_by_order[order]["input_order_sha256"]
                == stable_hash(formal_orders[order]),
                f"{order} input order hash moved",
            )

    expected_growth_keys = {
        (order, milestone, surface)
        for order in ORDER_NAMES
        for milestone in MILESTONES
        for surface in TARGET_SURFACES
    }
    growth_keys = {
        (row["order"], row["milestone"], row["surface"]) for row in growth
    }
    require(growth_keys == expected_growth_keys, "growth matrix moved")
    require(len(growth) == 40, "growth row count moved")
    growth_required = set(
        build_schema_contract()["outputs"]["growth.jsonl"]["required"]
    )
    for row in growth:
        require(growth_required <= set(row), "growth row schema is incomplete")
        require(row["scene_id"] == scene["scene_fingerprint"], "growth scene moved")

    tracking_seen = set()
    digest_to_snapshot = {}
    for row in snapshots:
        require(row["scene_id"] == scene["scene_fingerprint"], "snapshot scene moved")
        require(row["order"] in ORDER_NAMES, "snapshot order moved")
        require(row["milestone"] in MILESTONES, "snapshot milestone moved")
        require(row["surface"] in TARGET_SURFACES, "snapshot surface moved")
        leaked = SYSTEM_SNAPSHOT_FORBIDDEN_FIELDS & set(row)
        require(not leaked, f"lab labels leaked into system snapshot: {sorted(leaked)}")
        require(row["member_count"] == len(row["member_refs"]), "snapshot member count moved")
        require(row["member_refs"][0] == row["origin_member_ref"], "snapshot origin moved")
        require(
            row["cluster_tracking_key"]
            == cluster_tracking_key(row["order"], row["surface"], row["origin_member_ref"]),
            "cluster tracking key moved",
        )
        require(
            row["snapshot_digest"]
            == snapshot_digest(
                row["order"],
                row["surface"],
                row["milestone"],
                row["origin_member_ref"],
                row["member_refs"],
                row["source_sentences"],
            ),
            "snapshot digest moved",
        )
        identity = (row["order"], row["milestone"], row["cluster_tracking_key"])
        require(identity not in tracking_seen, "duplicate tracking key at one milestone")
        tracking_seen.add(identity)
        digest_to_snapshot[row["snapshot_digest"]] = row

    sidecars = order_payload["lab_evidence_index"]
    sidecar_by_digest = {}
    for sidecar in sidecars:
        snapshot = digest_to_snapshot.get(sidecar["snapshot_digest"])
        require(snapshot is not None, "sidecar references unknown snapshot")
        require(
            sidecar["cluster_tracking_key"] == snapshot["cluster_tracking_key"],
            "sidecar tracking key moved",
        )
        require(sidecar["surface"] == snapshot["surface"], "sidecar surface moved")
        require(
            [member["member_ref"] for member in sidecar["members"]]
            == snapshot["member_refs"],
            "sidecar member evidence moved",
        )
        for member in sidecar["members"]:
            parsed = parse_verification_bucket(member)
            expected_applicable = (
                parsed["sense"] != "background"
                and parsed["target_surface"] == sidecar["surface"]
            )
            require(
                member.get("label_applicable_to_surface", expected_applicable)
                is expected_applicable,
                "member label applicability moved",
            )
            require(
                member.get(
                    "incidental_cross_surface_occurrence",
                    parsed["sense"] != "background" and not expected_applicable,
                )
                is (parsed["sense"] != "background" and not expected_applicable),
                "incidental cross-surface marker moved",
            )
        sidecar_by_digest[sidecar["snapshot_digest"]] = sidecar
    require(set(sidecar_by_digest) == set(digest_to_snapshot), "sidecar coverage incomplete")
    _validate_declared_pathology(order_payload, sidecars)

    probe_ids = {row["probe_id"] for row in probes}
    expected_probe_count = len(ORDER_NAMES) * len(MILESTONES) * len(probe_ids)
    require(len(probes) == expected_probe_count, "probe matrix row count moved")
    if not fixture:
        require(len(probe_ids) == 100 and len(probes) == 2000, "formal probe matrix moved")
    probe_keys = {
        (row["order"], row["milestone"], row["probe_id"]) for row in probes
    }
    require(len(probe_keys) == len(probes), "duplicate probe row")
    for row in probes:
        require(PROBE_REQUIRED_FIELDS <= set(row), "probe row schema is incomplete")
        require(row["order"] in ORDER_NAMES, "probe order moved")
        require(row["milestone"] in MILESTONES, "probe milestone moved")
        require(row["surface"] in TARGET_SURFACES, "probe surface moved")
        require(row["expected_sense"] in {"physical", "abstract"}, "probe sense moved")
        require(
            row["probe_result"] in {"correct", "wrong", "mixed", "abstain"},
            "probe result moved",
        )
        digest = row.get("snapshot_digest")
        require(digest is None or digest in sidecar_by_digest, "probe references unknown snapshot")
        counts = (
            sense_counts(sidecar_by_digest[digest]["members"]) if digest is not None else {}
        )
        expected_result, expected_reason = classify_probe(
            row["expected_sense"],
            counts,
            system_abstained=(digest is None),
        )
        require(row["probe_result"] == expected_result, "probe classification moved")
        require(
            row["classification_reason"] == expected_reason,
            "probe classification reason moved",
        )
        validate_probe_state_receipt(row)
    final_probes = [row for row in probes if row["milestone"] == max(MILESTONES)]
    require(
        order_payload["endpoint_probe_classifications"]
        == _endpoint_probe_classifications(final_probes),
        "endpoint probe classification index moved",
    )
    final_sidecars = [
        row for row in sidecars if row["milestone"] == max(MILESTONES)
    ]
    require(
        order_payload["member_set_overlap_matrix"]
        == _member_set_overlap_matrix(final_sidecars),
        "member-set overlap matrix moved",
    )
    expected_trajectory = []
    snapshots_by_key = defaultdict(list)
    for row in snapshots:
        snapshots_by_key[(row["order"], row["milestone"], row["surface"])].append(
            row["snapshot_digest"]
        )
    growth_by_key = {
        (row["order"], row["milestone"], row["surface"]): row for row in growth
    }
    for order in ORDER_NAMES:
        for milestone in MILESTONES:
            for surface in TARGET_SURFACES:
                key = (order, milestone, surface)
                expected_trajectory.append({
                    "order": order,
                    "milestone": milestone,
                    "surface": surface,
                    "growth_row_sha256": stable_hash(growth_by_key[key]),
                    "snapshot_digests": sorted(snapshots_by_key[key]),
                })
    require(
        order_payload["trajectory_index"] == expected_trajectory,
        "trajectory index moved",
    )

    require(set(floor["orders"]) == set(ORDER_NAMES), "floor order set moved")
    require(floor["participates_in_overmerge_verdict"] is False, "floor entered verdict")
    require(floor["capability_interpretation_forbidden"] is True, "floor allows capability claim")
    floor_rows = 0
    for order, payload in floor["orders"].items():
        require(payload["overall_scoreable"] == 36, f"{order} floor is not full-36")
        require(len(payload["rows"]) == 36, f"{order} floor rows moved")
        require(payload["rows_sha256"] == stable_hash(payload["rows"]), f"{order} floor hash moved")
        require(payload["main_namespace_unchanged"] is True, f"{order} floor mutated state")
        floor_rows += len(payload["rows"])
    require(floor_rows == 144, "post-observation floor row count moved")

    observed = set(order_payload["observed_suspicions"])
    require(
        order_payload["allowed_suspicions"] == sorted(ALLOWED_SUSPICIONS),
        "allowed suspicion contract moved",
    )
    require(observed <= ALLOWED_SUSPICIONS, "unknown observation suspicion")
    require(
        not ("no_obvious_pathology" in observed and len(observed) != 1),
        "no_obvious_pathology coexists with suspects",
    )
    derived = set()
    if order_payload["overmerge_suspects"]:
        derived.add("suspect_overmerge")
    if order_payload["oversplit_suspects"]:
        derived.add("suspect_oversplit")
    if order_payload["order_sensitivity_reasons"]:
        derived.add("suspect_order_sensitivity")
    if "inconclusive" in observed:
        require(observed == {"inconclusive"} and not derived, "inconclusive coexists with evidence")
    else:
        if not derived:
            derived.add("no_obvious_pathology")
        require(observed == derived, "observed suspicions do not match evidence")
    require(set(summary["observed_suspicions"]) == observed, "summary suspicions moved")
    require(summary["sealed_suspect_count"] == len(sealed), "sealed suspect count moved")
    sealed_ids = set()
    probe_surface_by_id = {}
    for row in probes:
        prior = probe_surface_by_id.setdefault(row["probe_id"], row["surface"])
        require(prior == row["surface"], "probe id maps to multiple surfaces")
    for record in sealed:
        require(record["suspect_id"] not in sealed_ids, "duplicate sealed suspect id")
        sealed_ids.add(record["suspect_id"])
        require(record["suspect_kind"] in {
            "suspect_overmerge",
            "suspect_oversplit",
            "suspect_order_sensitivity",
        }, "sealed suspect kind moved")
        require(record["source_program"] == PROGRAM, "sealed suspect came from old observation")
        require(
            record["scene_fingerprint"] == scene["scene_fingerprint"],
            "sealed suspect scene moved",
        )
        require(record["surface"] in TARGET_SURFACES, "sealed suspect surface moved")
        require(record["final_milestone"] == max(MILESTONES), "sealed suspect endpoint moved")
        require(
            record["suspect_id"] == _sealed_suspect_id(record),
            "sealed suspect id moved",
        )
        for digest in record["snapshot_digests"]:
            require(digest in digest_to_snapshot, "sealed suspect references unknown snapshot")
            require(
                digest_to_snapshot[digest]["surface"] == record["surface"],
                "sealed suspect surface moved from snapshot evidence",
            )
        require(
            set(record["affected_probe_ids"]) <= probe_ids,
            "sealed suspect references unknown probe",
        )
        for probe_id in record["affected_probe_ids"]:
            require(
                probe_surface_by_id[probe_id] == record["surface"],
                "sealed suspect surface moved from probe evidence",
            )

    validate_phase_boundary(
        [growth, snapshots, probes, sealed, floor, order_payload, scene, summary]
    )
    return {
        "status": "pass",
        "fixture": fixture,
        "orders": len(ORDER_NAMES),
        "milestones": len(MILESTONES),
        "growth_rows": len(growth),
        "snapshot_rows": len(snapshots),
        "probe_rows": len(probes),
        "floor_rows": floor_rows,
        "sealed_suspects": len(sealed),
    }


def run_observation(output_dir: Path = OUTPUT_DIR) -> dict:
    require(
        not output_dir.exists(),
        f"output already exists; preserve evidence or remove explicitly: {output_dir}",
    )
    with frozen_json_backend():
        provider, _provider_receipt = freeze_provider()
        scene_receipt = verify_preflight_artifacts()
        _corpus_receipt, manifest, orders, ledger = corpus_receipt()
        require(
            manifest["station"] == "M6B-CROSSDOMAIN-CORPUS-3",
            "formal corpus identity moved",
        )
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
            require(
                scheduler.cursor == 0
                and not scheduler.records
                and not scheduler.type_records,
                f"{order} did not start empty",
            )
            order_rows = orders[order]
            require(len(order_rows) == 700, f"{order} learning count moved")
            origin_registry: Dict[int, str] = {}
            prior_tracking: Dict[str, set] = {}
            prior_members: Dict[str, int] = {}
            prior_seen = set()
            path_receipts.append({
                "order": order,
                "namespace": str(namespace.relative_to(output_dir)),
                "fresh_state_started": True,
                "cursor_before": 0,
                "initial_cluster_count": 0,
                "initial_deposition_record_count": 0,
                "input_order_sha256": stable_hash(order_rows),
                "scene_fingerprint": scene_receipt["scene_fingerprint"],
            })
            for frame_number, input_row in enumerate(order_rows, start=1):
                scheduler.step(input_row["text"])
                _register_origins(scheduler, origin_registry)
                if frame_number not in MILESTONES:
                    continue
                scheduler.recluster()
                matrix_row = exposure_by_key[(order, frame_number)]
                prefix_hash = stable_hash([
                    row["sentence_id"] for row in order_rows[:frame_number]
                ])
                require(
                    prefix_hash == matrix_row["consumed_sentence_ids_sha256"],
                    f"{order}@{frame_number} consumed sentence hash moved",
                )
                current_snapshots = _system_snapshot(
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
            require(scheduler.cursor == 700, f"{order} final cursor moved")
            floor_by_order[order] = _floor_on_copy(
                namespace, provider, baseline_rows
            )

    analysis = _final_analysis(
        scene_receipt["scene_fingerprint"],
        snapshot_rows,
        sidecar_rows,
        probe_rows,
    )
    order_payload = {
        "schema_version": "m6b_overmerge_order_sensitivity_v3",
        "scene_fingerprint": scene_receipt["scene_fingerprint"],
        "orders": list(ORDER_NAMES),
        "milestones": list(MILESTONES),
        "early_milestone_differences_are_trajectory_only": True,
        "order_sensitivity_trigger_milestone": max(MILESTONES),
        "exposure_receipts": [
            exposure_by_key[(order, milestone)]
            for order in ORDER_NAMES
            for milestone in MILESTONES
        ],
        "path_receipts": path_receipts,
        "lab_evidence_index": sidecar_rows,
        "allowed_suspicions": analysis["allowed_suspicions"],
        "observed_suspicions": analysis["observed_suspicions"],
        "overmerge_suspects": analysis["overmerge_suspects"],
        "oversplit_suspects": analysis["oversplit_suspects"],
        "order_sensitivity_reasons": analysis["order_sensitivity_reasons"],
        "sense_island_counts": analysis["sense_island_counts"],
        "trajectory_index": [
            {
                "order": order,
                "milestone": milestone,
                "surface": surface,
                "growth_row_sha256": stable_hash(next(
                    row
                    for row in growth_rows
                    if row["order"] == order
                    and row["milestone"] == milestone
                    and row["surface"] == surface
                )),
                "snapshot_digests": sorted(
                    row["snapshot_digest"]
                    for row in snapshot_rows
                    if row["order"] == order
                    and row["milestone"] == milestone
                    and row["surface"] == surface
                ),
            }
            for order in ORDER_NAMES
            for milestone in MILESTONES
            for surface in TARGET_SURFACES
        ],
        "endpoint_probe_classifications": analysis[
            "endpoint_probe_classifications"
        ],
        "member_set_overlap_matrix": analysis["member_set_overlap_matrix"],
        "sealed_suspects_file": "sealed_suspects.jsonl",
        "sealed_suspect_count": len(analysis["sealed_suspects"]),
        "sealed_suspects_sha256": "",
        "suspect_source_program": PROGRAM,
        "predecessor_suspects_consumed": False,
        "suspect_input_artifacts": [],
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
    }
    floor_payload = {
        "schema_version": "m6b_overmerge_observation_floor_v2",
        "purpose": "scene_baseline_comparison_only",
        "participates_in_overmerge_verdict": False,
        "capability_interpretation_forbidden": True,
        "baseline_sha256": scene_receipt["preflight_artifacts"][
            "full_36_baseline.json"
        ],
        "orders": floor_by_order,
    }
    scene_receipt["formal_observation_executed"] = True
    summary = {
        "schema_version": "m6b_overmerge_observation_summary_v3",
        "program": PROGRAM,
        "status": "observation_complete",
        "scene_fingerprint": scene_receipt["scene_fingerprint"],
        "observed_suspicions": analysis["observed_suspicions"],
        "sealed_suspect_count": len(analysis["sealed_suspects"]),
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
        "formal_observation_executed": True,
    }
    validate_phase_boundary([
        growth_rows, snapshot_rows, probe_rows, analysis["sealed_suspects"],
        floor_payload, order_payload, scene_receipt, summary,
    ])
    write_jsonl(output_dir / "growth.jsonl", growth_rows)
    write_jsonl(output_dir / "cluster_snapshot.jsonl", snapshot_rows)
    write_jsonl(output_dir / "probe_confusion.jsonl", probe_rows)
    write_jsonl(output_dir / "sealed_suspects.jsonl", analysis["sealed_suspects"])
    order_payload["sealed_suspects_sha256"] = sha256_file(
        output_dir / "sealed_suspects.jsonl"
    )
    write_json(output_dir / "floor.json", floor_payload)
    write_json(output_dir / "order_sensitivity.json", order_payload)
    write_json(output_dir / "scene_receipt.json", scene_receipt)
    write_json(output_dir / "observation_summary.json", summary)
    validate_observation_artifacts(output_dir)
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-preflight-only",
        action="store_true",
        help="cold-read and verify PREFLIGHT-1 without running Observation",
    )
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"== {PROGRAM} ==")
    try:
        if args.verify_preflight_only:
            receipt = verify_preflight_artifacts()
        else:
            summary = run_observation(args.output_dir)
    except (KeyError, OSError, ObservationBlocked, ValueError) as exc:
        print(f"RESULT: BLOCKED ({exc})")
        return 1
    if args.verify_preflight_only:
        print("RESULT: READY (PREFLIGHT-1 six-artifact gate passed)")
        print(f"scene: {receipt['scene_fingerprint']}")
        print("formal_observation_executed: false")
    else:
        print(
            "RESULT: COMPLETE "
            f"(suspicions={summary['observed_suspicions']}, "
            f"sealed={summary['sealed_suspect_count']})"
        )
        print(f"artifacts: {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
