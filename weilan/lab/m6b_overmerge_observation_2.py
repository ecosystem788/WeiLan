"""M6B-OVERMERGE-OBSERVATION-2 phase-1 contracts and validators.

This module deliberately does not run the formal four-order observation yet.
It provides the live PREFLIGHT-1 gate, CORPUS-3 label parser, pathology
classifiers, phase boundary, and the production artifact validator that the
later runner must call before declaring ``observation_complete``.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple

from weilan.lab.m6b_overmerge_preflight_0 import load_json, sha256_file, stable_hash
from weilan.lab.m6b_overmerge_preflight_1 import (
    MILESTONES,
    ORDER_NAMES,
    OUTPUT_DIR as PREFLIGHT_DIR,
    PROGRAM as PREFLIGHT_PROGRAM,
    SYSTEM_SNAPSHOT_FORBIDDEN_FIELDS,
    TARGET_SURFACES,
    build_schema_contract,
)
from weilan.lab.m6b_overmerge_preflight_1_check import check as check_preflight
from weilan.memory.type_clusters import MIN_SIDE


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
            if parsed["sense"] != "background":
                require(parsed["target_surface"] == sidecar["surface"], "member surface moved")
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
    sealed = order_payload["sealed_suspects"]
    require(summary["sealed_suspect_count"] == len(sealed), "sealed suspect count moved")
    for record in sealed:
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
        for digest in record["snapshot_digests"]:
            require(digest in digest_to_snapshot, "sealed suspect references unknown snapshot")
        require(
            set(record["affected_probe_ids"]) <= probe_ids,
            "sealed suspect references unknown probe",
        )

    validate_phase_boundary(
        [growth, snapshots, probes, floor, order_payload, scene, summary]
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


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--verify-preflight-only",
        action="store_true",
        help="cold-read and verify PREFLIGHT-1; formal Observation is not implemented",
    )
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"== {PROGRAM} PHASE 1 ==")
    if not args.verify_preflight_only:
        print("RESULT: BLOCKED (formal four-order runner is intentionally not implemented)")
        return 1
    try:
        receipt = verify_preflight_artifacts()
    except (KeyError, OSError, ObservationBlocked, ValueError) as exc:
        print(f"RESULT: BLOCKED ({exc})")
        return 1
    print("RESULT: READY_FOR_IMPLEMENTATION (PREFLIGHT-1 six-artifact gate passed)")
    print(f"scene: {receipt['scene_fingerprint']}")
    print("formal_observation_executed: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
