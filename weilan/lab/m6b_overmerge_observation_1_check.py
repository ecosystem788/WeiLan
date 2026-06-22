"""Fixture-based checks for M6B-OVERMERGE-OBSERVATION-1.

The formal 4x1000 observation is not a daily regression.  This check drives
the production validator over a tiny sealed artifact package and mutates the
phase, identity, label-isolation, and pathology boundaries.
"""

from __future__ import annotations

import copy
import json
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List

from weilan.lab.m6b_overmerge_observation_1 import (
    ALLOWED_SUSPICIONS,
    ORDER_NAMES,
    TARGET_SURFACES,
    ObservationBlocked,
    _namespace_digest,
    _write_json,
    _write_jsonl,
    classify_probe,
    cluster_tracking_key,
    detect_oversplit,
    snapshot_digest,
    stable_hash,
    validate_observation_artifacts,
    validate_phase_boundary,
)
from weilan.language_ingress.embedding_provider import HashFallbackProvider
from weilan.memory.working_frame import build_working_frame
from weilan.runtime.scheduler import FrameStreamScheduler


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ObservationBlocked(message)


def _member(
    ref: str, sentence_id: str, sense: str, domain: str, surface: str = "压力"
) -> dict:
    return {
        "member_ref": ref,
        "scheduler_sentence_ref": ref.split(":")[1],
        "input_sentence_id": sentence_id,
        "source_ref": f"fixture:{sentence_id}",
        "target_surface": surface,
        "sense": sense,
        "domain": domain,
        "verification_bucket": f"{surface}:{sense}:{domain}",
    }


def _fixture_payloads() -> Dict[str, Any]:
    milestone = 1000
    growth: List[dict] = []
    snapshots: List[dict] = []
    sidecars: List[dict] = []
    probes: List[dict] = []
    floor_orders = {}
    overmerge = []
    sealed = []

    for order_index, order in enumerate(ORDER_NAMES):
        for surface in TARGET_SURFACES:
            origin = f"occ:s00:{surface}"
            if surface == "压力":
                member_refs = [
                    f"occ:s{index:02d}:{surface}" for index in range(4)
                ]
                source_sentences = [f"s{index:02d}" for index in range(4)]
                members = [
                    _member(member_refs[0], f"{order}-p0", "physical", "engineering"),
                    _member(member_refs[1], f"{order}-p1", "physical", "engineering"),
                    _member(member_refs[2], f"{order}-a0", "abstract", "economic"),
                    _member(member_refs[3], f"{order}-a1", "abstract", "economic"),
                ]
            else:
                member_refs = [f"occ:s00:{surface}", f"occ:s01:{surface}"]
                source_sentences = ["s00", "s01"]
                members = [
                    _member(
                        member_refs[0], f"{order}-{surface}-0", "physical",
                        "control", surface,
                    ),
                    _member(
                        member_refs[1], f"{order}-{surface}-1", "physical",
                        "control", surface,
                    ),
                ]
            tracking = cluster_tracking_key(order, surface, origin)
            digest = snapshot_digest(
                order, surface, milestone, origin, member_refs, source_sentences
            )
            snapshots.append(
                {
                    "scene_id": "fixture-scene",
                    "order": order,
                    "milestone": milestone,
                    "surface": surface,
                    "cluster_tracking_key": tracking,
                    "snapshot_digest": digest,
                    "persisted_type_id": f"online:{surface}:0",
                    "origin_member_ref": origin,
                    "member_refs": member_refs,
                    "source_sentences": source_sentences,
                    "member_count": len(member_refs),
                    "centroid": [1.0, 0.0],
                    "cohesion": 1.0,
                    "nearest_rival": None,
                    "present_at_prior_milestone": False,
                }
            )
            sidecars.append(
                {
                    "order": order,
                    "milestone": milestone,
                    "surface": surface,
                    "cluster_tracking_key": tracking,
                    "snapshot_digest": digest,
                    "members": members,
                }
            )
            growth.append(
                {
                    "scene_id": "fixture-scene",
                    "order": order,
                    "milestone": milestone,
                    "consumed_learning": milestone,
                    "exposure_profile": {},
                    "surface": surface,
                    "occurrence_count": len(member_refs),
                    "cluster_count": 1,
                    "member_count": len(member_refs),
                    "deposition_record_count": 0,
                    "new_clusters_since_prior": 1,
                    "new_members_since_prior": len(member_refs),
                    "clusters_per_occ": round(1 / len(member_refs), 8),
                    "members_per_occ": 1.0,
                    "deposition_per_occ": 0.0,
                }
            )
            if surface == "压力":
                suspect = {
                    "order": order,
                    "surface": surface,
                    "cluster_tracking_key": tracking,
                    "snapshot_digest": digest,
                    "sense_counts": {"physical": 2, "abstract": 2},
                }
                overmerge.append(suspect)
                sealed_record = {
                    "suspect_kind": "suspect_overmerge",
                    "surface": surface,
                    "order": order,
                    "first_seen_milestone": milestone,
                    "final_milestone": milestone,
                    "cluster_tracking_keys": [tracking],
                    "snapshot_digests": [digest],
                    "persisted_type_ids": [f"online:{surface}:0"],
                    "member_refs": member_refs,
                    "source_sentences": source_sentences,
                    "affected_probe_ids": ["probe-physical", "probe-abstract"],
                    "observed_mixing": {"physical": 2, "abstract": 2},
                    "order_occurrences": [order],
                    "evidence_artifact_refs": [
                        "cluster_snapshot.jsonl",
                        "probe_confusion.jsonl",
                    ],
                }
                sealed_record["suspect_id"] = stable_hash(
                    {
                        "suspect_kind": "suspect_overmerge",
                        "surface": surface,
                        "order": order,
                        "snapshot_digest": digest,
                    }
                )
                sealed.append(sealed_record)

        pressure_snapshot = next(
            row
            for row in snapshots
            if row["order"] == order and row["surface"] == "压力"
        )
        for probe_id, expected in (
            ("probe-physical", "physical"),
            ("probe-abstract", "abstract"),
        ):
            probes.append(
                {
                    "probe_id": probe_id,
                    "surface": "压力",
                    "expected_sense": expected,
                    "expected_domain": "fixture",
                    "order": order,
                    "milestone": milestone,
                    "assignment_type_id": "online:压力:0",
                    "cluster_tracking_key": pressure_snapshot["cluster_tracking_key"],
                    "snapshot_digest": pressure_snapshot["snapshot_digest"],
                    "similarity": 0.8,
                    "probe_result": "mixed",
                    "abstain_reason": None,
                    "classification_reason": "sense_mixed_island",
                    "evidence_artifact_refs": ["cluster_snapshot.jsonl"],
                }
            )
        floor_rows = [
            {
                "item_id": f"item-{index:02d}",
                "correct": True,
                "verdict": "correct",
            }
            for index in range(36)
        ]
        floor_orders[order] = {
            "overall_correct": 36,
            "overall_scoreable": 36,
            "group_scores": {},
            "rows": floor_rows,
            "rows_sha256": stable_hash(floor_rows),
            "main_namespace_unchanged": True,
        }

    order_payload = {
        "schema_version": "m6b_overmerge_order_sensitivity_v1",
        "scene_fingerprint": "fixture-scene",
        "orders": list(ORDER_NAMES),
        "milestones": [milestone],
        "early_milestone_differences_are_trajectory_only": True,
        "order_sensitivity_trigger_milestone": milestone,
        "path_receipts": [],
        "lab_evidence_index": sidecars,
        "allowed_suspicions": sorted(ALLOWED_SUSPICIONS),
        "observed_suspicions": ["suspect_overmerge"],
        "overmerge_suspects": overmerge,
        "oversplit_suspects": [],
        "order_sensitivity_reasons": [],
        "sense_island_counts": {},
        "sealed_suspects": sealed,
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
    }
    floor = {
        "schema_version": "m6b_overmerge_observation_floor_v1",
        "purpose": "scene_baseline_comparison_only",
        "participates_in_overmerge_verdict": False,
        "capability_interpretation_forbidden": True,
        "baseline_sha256": "fixture",
        "orders": floor_orders,
    }
    summary = {
        "schema_version": "m6b_overmerge_observation_summary_v1",
        "program": "M6B-OVERMERGE-OBSERVATION-1",
        "status": "observation_complete",
        "scene_fingerprint": "fixture-scene",
        "observed_suspicions": ["suspect_overmerge"],
        "sealed_suspect_count": len(sealed),
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
    }
    return {
        "growth": growth,
        "snapshots": snapshots,
        "probes": probes,
        "floor": floor,
        "order": order_payload,
        "summary": summary,
        "scene": {"scene_fingerprint": "fixture-scene"},
    }


def _write_fixture(directory: Path, payloads: Dict[str, Any]) -> None:
    _write_jsonl(directory / "growth.jsonl", payloads["growth"])
    _write_jsonl(directory / "cluster_snapshot.jsonl", payloads["snapshots"])
    _write_jsonl(directory / "probe_confusion.jsonl", payloads["probes"])
    _write_json(directory / "floor.json", payloads["floor"])
    _write_json(directory / "order_sensitivity.json", payloads["order"])
    _write_json(directory / "observation_summary.json", payloads["summary"])
    _write_json(directory / "scene_receipt.json", payloads["scene"])


def _expect_failure(action: Callable[[], Any], message: str) -> None:
    try:
        action()
    except ObservationBlocked:
        return
    raise ObservationBlocked(message)


def check_fixture_validator() -> dict:
    with tempfile.TemporaryDirectory(prefix="weilan_m6b_observation_fixture_") as tmp:
        directory = Path(tmp)
        _write_fixture(directory, _fixture_payloads())
        return validate_observation_artifacts(directory)


def check_pathology_teeth() -> None:
    require(
        classify_probe("physical", {"physical": 2, "abstract": 0}, system_abstained=False)[0]
        == "correct",
        "expected-sense probe is not correct",
    )
    require(
        classify_probe("physical", {"physical": 0, "abstract": 2}, system_abstained=False)[0]
        == "wrong",
        "opposite-sense probe is not wrong",
    )
    require(
        classify_probe("physical", {"physical": 2, "abstract": 2}, system_abstained=False)[0]
        == "mixed",
        "mixed-sense probe is not mixed",
    )
    require(
        classify_probe("physical", {"physical": 1, "abstract": 1}, system_abstained=False)[0]
        == "abstain",
        "below-MIN_SIDE evidence is not abstain",
    )
    same_domain_split = [
        {
            "surface": "压力",
            "cluster_tracking_key": "c1",
            "members": [
                _member("occ:s00:压力", "x0", "physical", "engineering"),
                _member("occ:s01:压力", "x1", "physical", "engineering"),
            ],
        },
        {
            "surface": "压力",
            "cluster_tracking_key": "c2",
            "members": [
                _member("occ:s02:压力", "x2", "physical", "engineering"),
                _member("occ:s03:压力", "x3", "physical", "engineering"),
            ],
        },
    ]
    require(detect_oversplit(same_domain_split), "same-domain 2+2 split was missed")
    different_domain = copy.deepcopy(same_domain_split)
    for member in different_domain[1]["members"]:
        member["domain"] = "medical"
    require(
        not detect_oversplit(different_domain),
        "same-sense different-domain islands were called oversplit",
    )


def check_read_only_probe_path() -> None:
    provider = HashFallbackProvider()
    with tempfile.TemporaryDirectory(prefix="weilan_m6b_readonly_probe_") as tmp:
        directory = Path(tmp)
        scheduler = FrameStreamScheduler(directory, provider=provider)
        for text in (
            "水 压力 很 大",
            "管道 压力 很 大",
            "市场 压力 很 大",
            "工作 压力 很 大",
        ):
            scheduler.step(text)
        scheduler.finalize()
        before = (scheduler.cursor, _namespace_digest(directory))
        build_working_frame(
            "测试 压力 很 大",
            "probe:fixture",
            scheduler.type_records,
            scheduler.member_occurrences,
            scheduler.records,
            provider,
            type_index=scheduler._type_recall_index,
            winner_index=scheduler._winner_recall_index,
        )
        after = (scheduler.cursor, _namespace_digest(directory))
        require(before == after, "read-only probe path mutated scheduler state")


def check_mutation_teeth() -> None:
    with tempfile.TemporaryDirectory(prefix="weilan_m6b_observation_mutation_") as tmp:
        directory = Path(tmp)
        payloads = _fixture_payloads()
        payloads["snapshots"][0]["snapshot_digest"] = "tampered"
        _write_fixture(directory, payloads)
        _expect_failure(
            lambda: validate_observation_artifacts(directory),
            "validator accepted a tampered snapshot digest",
        )
    with tempfile.TemporaryDirectory(prefix="weilan_m6b_observation_label_") as tmp:
        directory = Path(tmp)
        payloads = _fixture_payloads()
        payloads["snapshots"][0]["sense"] = "physical"
        _write_fixture(directory, payloads)
        _expect_failure(
            lambda: validate_observation_artifacts(directory),
            "validator accepted a label in the system snapshot",
        )
    for planted_surface, message in (
        (None, "validator accepted a missing probe-suspect surface"),
        ("结构", "validator accepted a mismatched probe-suspect surface"),
    ):
        with tempfile.TemporaryDirectory(
            prefix="weilan_m6b_observation_probe_surface_"
        ) as tmp:
            directory = Path(tmp)
            payloads = _fixture_payloads()
            reason = {
                "probe_id": "probe-physical",
                "kind": "probe_classification",
                "values": {
                    order: "mixed" if order == "a_then_b" else "correct"
                    for order in ORDER_NAMES
                },
            }
            record = {
                "suspect_id": stable_hash(
                    {
                        "suspect_kind": "suspect_order_sensitivity",
                        "reason": reason,
                    }
                ),
                "suspect_kind": "suspect_order_sensitivity",
                "surface": planted_surface,
                "order": None,
                "first_seen_milestone": 1000,
                "final_milestone": 1000,
                "cluster_tracking_keys": [],
                "snapshot_digests": [],
                "persisted_type_ids": [],
                "member_refs": [],
                "source_sentences": [],
                "affected_probe_ids": ["probe-physical"],
                "observed_mixing": reason,
                "order_occurrences": list(ORDER_NAMES),
                "evidence_artifact_refs": [
                    "probe_confusion.jsonl",
                    "order_sensitivity.json#order_sensitivity_reasons",
                ],
            }
            payloads["order"]["sealed_suspects"].append(record)
            payloads["order"]["order_sensitivity_reasons"].append(reason)
            payloads["order"]["observed_suspicions"].append(
                "suspect_order_sensitivity"
            )
            payloads["summary"]["observed_suspicions"].append(
                "suspect_order_sensitivity"
            )
            payloads["summary"]["sealed_suspect_count"] += 1
            _write_fixture(directory, payloads)
            _expect_failure(
                lambda: validate_observation_artifacts(directory),
                message,
            )
    _expect_failure(
        lambda: validate_phase_boundary([{"candidate_action": "split"}]),
        "phase boundary accepted a counterfactual recommendation",
    )


def main() -> int:
    print("== M6B-OVERMERGE-OBSERVATION-1 CHECK ==")
    failures: List[str] = []

    def run(name: str, action: Callable[[], Any]) -> None:
        try:
            result = action()
            suffix = f" ({result})" if isinstance(result, dict) else ""
            print(f"[check] {name}: PASS{suffix}")
        except (KeyError, OSError, ObservationBlocked, ValueError) as exc:
            failures.append(f"{name}: {exc}")
            print(f"[check] {name}: FAIL — {exc}")

    run("production_validator_fixture", check_fixture_validator)
    run("sense_domain_pathology_teeth", check_pathology_teeth)
    run("read_only_probe_path", check_read_only_probe_path)
    run("identity_label_phase_mutations", check_mutation_teeth)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS (fixture validator + pathology/isolation/phase teeth)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
