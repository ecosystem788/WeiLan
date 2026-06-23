"""Fixture and mutation checks for the OBSERVATION-2 formal runner."""

from __future__ import annotations

import copy
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List

from weilan.lab.m6b_overmerge_observation_2 import (
    ALLOWED_SUSPICIONS,
    MILESTONES,
    ORDER_NAMES,
    PROGRAM,
    TARGET_SURFACES,
    ObservationBlocked,
    _endpoint_probe_classifications,
    _member_set_overlap_matrix,
    cluster_tracking_key,
    detect_oversplit,
    parse_verification_bucket,
    sense_counts,
    sha256_file,
    snapshot_digest,
    stable_hash,
    validate_observation_artifacts,
    validate_phase_boundary,
    write_json,
    write_jsonl,
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ObservationBlocked(message)


def _expect_failure(
    action: Callable[[], Any], message: str, expect_substr: str
) -> None:
    try:
        action()
    except ObservationBlocked as exc:
        require(
            expect_substr in str(exc),
            f"{message}: wrong failure reason {exc!r}",
        )
        return
    raise ObservationBlocked(message)


def _state(cursor: int = 700) -> dict:
    return {
        "cursor": cursor,
        "namespace_digest": "fixture-namespace",
        "type_count": 3,
        "cluster_count": 3,
        "member_count": 8,
        "deposition_count": 0,
    }


def _member(
    order: str,
    milestone: int,
    surface: str,
    cluster: str,
    index: int,
    sense: str,
    subdomain: str,
) -> dict:
    ref = f"occ:s{index:03d}:{surface}:{cluster}"
    sentence_id = f"{order}:{milestone}:{surface}:{cluster}:{index}"
    return {
        "member_ref": ref,
        "scheduler_sentence_ref": ref.split(":")[1],
        "input_sentence_id": sentence_id,
        "source_ref": f"fixture:{sentence_id}",
        "label_applicable_to_surface": True,
        "incidental_cross_surface_occurrence": False,
        "target_surface": surface,
        "sense": sense,
        "subdomain_hint": subdomain,
        "verification_bucket": f"{surface}:{sense}",
    }


def _fixture_payloads() -> Dict[str, Any]:
    scene_id = "fixture-observation-2-scene"
    growth: List[dict] = []
    snapshots: List[dict] = []
    sidecars: List[dict] = []
    probes: List[dict] = []
    exposure_receipts: List[dict] = []
    floor_orders = {}

    for order in ORDER_NAMES:
        for milestone in MILESTONES:
            exposure_receipts.append(
                {
                    "order": order,
                    "milestone": milestone,
                    "consumed_learning": milestone,
                    "exposure_profile": {},
                    "subdomain_audit_profile": {},
                    "consumed_sentence_ids_sha256": stable_hash(
                        [f"{order}:{index}" for index in range(milestone)]
                    ),
                }
            )
            cluster_specs = (
                (
                    "力",
                    "force-mixed",
                    [
                        ("physical", "mechanics"),
                        ("physical", "biomechanics"),
                        ("abstract", "organization"),
                        ("abstract", "competition"),
                    ],
                ),
                (
                    "流",
                    "flow-a",
                    [("physical", "building"), ("physical", "building")],
                ),
                (
                    "流",
                    "flow-b",
                    [("physical", "cell"), ("physical", "cell")],
                ),
            )
            current_force_tracking = None
            current_force_digest = None
            for surface, cluster_name, labels in cluster_specs:
                members = [
                    _member(
                        order,
                        milestone,
                        surface,
                        cluster_name,
                        index,
                        sense,
                        subdomain,
                    )
                    for index, (sense, subdomain) in enumerate(labels)
                ]
                member_refs = [member["member_ref"] for member in members]
                origin = member_refs[0]
                sources = [member["input_sentence_id"] for member in members]
                tracking = cluster_tracking_key(order, surface, origin)
                digest = snapshot_digest(
                    order, surface, milestone, origin, member_refs, sources
                )
                snapshots.append(
                    {
                        "scene_id": scene_id,
                        "order": order,
                        "milestone": milestone,
                        "surface": surface,
                        "cluster_tracking_key": tracking,
                        "snapshot_digest": digest,
                        "persisted_type_id": f"online:{surface}:{cluster_name}",
                        "origin_member_ref": origin,
                        "member_refs": member_refs,
                        "source_sentences": sources,
                        "member_count": len(member_refs),
                        "centroid": [1.0, 0.0],
                        "cohesion": 1.0,
                        "nearest_rival": None,
                        "present_at_prior_milestone": milestone != MILESTONES[0],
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
                if surface == "力":
                    current_force_tracking = tracking
                    current_force_digest = digest

            for surface in TARGET_SURFACES:
                surface_snapshots = [
                    row
                    for row in snapshots
                    if row["order"] == order
                    and row["milestone"] == milestone
                    and row["surface"] == surface
                ]
                member_count = sum(row["member_count"] for row in surface_snapshots)
                growth.append(
                    {
                        "scene_id": scene_id,
                        "order": order,
                        "milestone": milestone,
                        "consumed_learning": milestone,
                        "exposure_profile": {},
                        "surface": surface,
                        "occurrence_count": member_count,
                        "cluster_count": len(surface_snapshots),
                        "member_count": member_count,
                        "deposition_record_count": 0,
                        "new_clusters_since_prior": (
                            len(surface_snapshots) if milestone == MILESTONES[0] else 0
                        ),
                        "new_members_since_prior": (
                            member_count if milestone == MILESTONES[0] else 0
                        ),
                        "clusters_per_occ": len(surface_snapshots) / member_count,
                        "members_per_occ": 1.0,
                        "deposition_per_occ": 0.0,
                    }
                )
            probes.append(
                {
                    "probe_id": "fixture-probe-force",
                    "surface": "力",
                    "expected_sense": "physical",
                    "subdomain_hint": "mechanics",
                    "order": order,
                    "milestone": milestone,
                    "assignment_type_id": "online:力:force-mixed",
                    "cluster_tracking_key": current_force_tracking,
                    "snapshot_digest": current_force_digest,
                    "similarity": 0.8,
                    "probe_result": "mixed",
                    "abstain_reason": None,
                    "classification_reason": "sense_mixed_island",
                    "state_before": _state(milestone),
                    "state_after": _state(milestone),
                    "read_only_state_unchanged": True,
                    "evidence_artifact_refs": ["cluster_snapshot.jsonl"],
                }
            )

        floor_rows = [
            {"item_id": f"item-{index:02d}", "correct": True, "verdict": "correct"}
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

    final_sidecars = [row for row in sidecars if row["milestone"] == max(MILESTONES)]
    overmerge = []
    oversplit = []
    for order in ORDER_NAMES:
        order_rows = [row for row in final_sidecars if row["order"] == order]
        force = next(row for row in order_rows if row["surface"] == "力")
        overmerge.append(
            {
                "order": order,
                "surface": "力",
                "cluster_tracking_key": force["cluster_tracking_key"],
                "sense_counts": {"physical": 2, "abstract": 2},
            }
        )
        oversplit.extend(
            {"order": order, **suspect} for suspect in detect_oversplit(order_rows)
        )

    sealed = []
    for suspect in overmerge:
        snapshot = next(
            row
            for row in snapshots
            if row["milestone"] == max(MILESTONES)
            and row["cluster_tracking_key"] == suspect["cluster_tracking_key"]
        )
        record = {
            "suspect_kind": "suspect_overmerge",
            "source_program": PROGRAM,
            "scene_fingerprint": scene_id,
            "surface": suspect["surface"],
            "order": suspect["order"],
            "first_seen_milestone": MILESTONES[0],
            "final_milestone": max(MILESTONES),
            "cluster_tracking_keys": [snapshot["cluster_tracking_key"]],
            "snapshot_digests": [snapshot["snapshot_digest"]],
            "persisted_type_ids": [snapshot["persisted_type_id"]],
            "member_refs": snapshot["member_refs"],
            "source_sentences": snapshot["source_sentences"],
            "affected_probe_ids": ["fixture-probe-force"],
            "observed_mixing": suspect["sense_counts"],
            "subdomain_audit": {},
            "order_occurrences": [suspect["order"]],
            "evidence_artifact_refs": ["cluster_snapshot.jsonl"],
        }
        record["suspect_id"] = stable_hash(
            {
                "suspect_kind": record["suspect_kind"],
                "surface": record["surface"],
                "order": record["order"],
                "snapshot_digest": record["snapshot_digests"][0],
            }
        )
        sealed.append(record)
    for suspect in oversplit:
        related = [
            row
            for row in snapshots
            if row["order"] == suspect["order"]
            and row["milestone"] == max(MILESTONES)
            and row["cluster_tracking_key"] in suspect["cluster_member_counts"]
        ]
        record = {
            "suspect_kind": "suspect_oversplit",
            "source_program": PROGRAM,
            "scene_fingerprint": scene_id,
            "surface": suspect["surface"],
            "order": suspect["order"],
            "first_seen_milestone": MILESTONES[0],
            "final_milestone": max(MILESTONES),
            "cluster_tracking_keys": [row["cluster_tracking_key"] for row in related],
            "snapshot_digests": [row["snapshot_digest"] for row in related],
            "persisted_type_ids": [row["persisted_type_id"] for row in related],
            "member_refs": sorted({ref for row in related for ref in row["member_refs"]}),
            "source_sentences": sorted(
                {text for row in related for text in row["source_sentences"]}
            ),
            "affected_probe_ids": [],
            "observed_mixing": {
                "sense": suspect["sense"],
                "cluster_member_counts": suspect["cluster_member_counts"],
            },
            "subdomain_audit": suspect["subdomain_audit"],
            "order_occurrences": [suspect["order"]],
            "evidence_artifact_refs": ["cluster_snapshot.jsonl"],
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

    order_payload = {
        "schema_version": "m6b_overmerge_order_sensitivity_v2",
        "scene_fingerprint": scene_id,
        "orders": list(ORDER_NAMES),
        "milestones": list(MILESTONES),
        "early_milestone_differences_are_trajectory_only": True,
        "order_sensitivity_trigger_milestone": max(MILESTONES),
        "exposure_receipts": exposure_receipts,
        "path_receipts": [
            {
                "order": order,
                "namespace": f"states/{order}",
                "fresh_state_started": True,
                "cursor_before": 0,
                "initial_cluster_count": 0,
                "initial_deposition_record_count": 0,
                "input_order_sha256": stable_hash({"fixture_order": order}),
                "scene_fingerprint": scene_id,
            }
            for order in ORDER_NAMES
        ],
        "lab_evidence_index": sidecars,
        "allowed_suspicions": sorted(ALLOWED_SUSPICIONS),
        "observed_suspicions": ["suspect_overmerge", "suspect_oversplit"],
        "overmerge_suspects": overmerge,
        "oversplit_suspects": oversplit,
        "order_sensitivity_reasons": [],
        "sense_island_counts": {},
        "trajectory_index": [
            {
                "order": order,
                "milestone": milestone,
                "surface": surface,
                "growth_row_sha256": stable_hash(next(
                    row
                    for row in growth
                    if row["order"] == order
                    and row["milestone"] == milestone
                    and row["surface"] == surface
                )),
                "snapshot_digests": sorted(
                    row["snapshot_digest"]
                    for row in snapshots
                    if row["order"] == order
                    and row["milestone"] == milestone
                    and row["surface"] == surface
                ),
            }
            for order in ORDER_NAMES
            for milestone in MILESTONES
            for surface in TARGET_SURFACES
        ],
        "endpoint_probe_classifications": _endpoint_probe_classifications([
            row for row in probes if row["milestone"] == max(MILESTONES)
        ]),
        "member_set_overlap_matrix": _member_set_overlap_matrix([
            row for row in sidecars if row["milestone"] == max(MILESTONES)
        ]),
        "sealed_suspects_file": "sealed_suspects.jsonl",
        "sealed_suspect_count": len(sealed),
        "sealed_suspects_sha256": "",
        "suspect_source_program": PROGRAM,
        "predecessor_suspects_consumed": False,
        "suspect_input_artifacts": [],
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
    }
    floor = {
        "schema_version": "m6b_overmerge_observation_floor_v2",
        "purpose": "scene_baseline_comparison_only",
        "participates_in_overmerge_verdict": False,
        "capability_interpretation_forbidden": True,
        "baseline_sha256": "fixture",
        "orders": floor_orders,
    }
    scene = {
        "schema_version": "m6b_overmerge_observation_2_scene_receipt_v1",
        "program": PROGRAM,
        "preflight_program": "M6B-OVERMERGE-PREFLIGHT-1",
        "scene_fingerprint": scene_id,
        "preflight_artifacts": {},
        "predecessor_scene_reused": False,
        "predecessor_suspects_consumed": False,
        "suspect_input_artifacts": [],
        "formal_observation_executed": False,
        "fixture": True,
    }
    summary = {
        "schema_version": "m6b_overmerge_observation_summary_v2",
        "program": PROGRAM,
        "status": "fixture_complete",
        "scene_fingerprint": scene_id,
        "observed_suspicions": ["suspect_overmerge", "suspect_oversplit"],
        "sealed_suspect_count": len(sealed),
        "counterfactual_executed": False,
        "final_verdict_emitted": False,
        "formal_observation_executed": False,
    }
    return {
        "growth": growth,
        "snapshots": snapshots,
        "probes": probes,
        "floor": floor,
        "order": order_payload,
        "scene": scene,
        "summary": summary,
        "sealed": sealed,
    }


def _write_fixture(directory: Path, payloads: Dict[str, Any]) -> None:
    write_jsonl(directory / "growth.jsonl", payloads["growth"])
    write_jsonl(directory / "cluster_snapshot.jsonl", payloads["snapshots"])
    write_jsonl(directory / "probe_confusion.jsonl", payloads["probes"])
    write_jsonl(directory / "sealed_suspects.jsonl", payloads["sealed"])
    payloads["order"]["sealed_suspects_sha256"] = sha256_file(
        directory / "sealed_suspects.jsonl"
    )
    write_json(directory / "floor.json", payloads["floor"])
    write_json(directory / "order_sensitivity.json", payloads["order"])
    write_json(directory / "scene_receipt.json", payloads["scene"])
    write_json(directory / "observation_summary.json", payloads["summary"])


def _validate_payloads(payloads: Dict[str, Any]) -> dict:
    with tempfile.TemporaryDirectory(prefix="weilan_m6b_observation_2_fixture_") as tmp:
        directory = Path(tmp)
        _write_fixture(directory, payloads)
        return validate_observation_artifacts(directory, fixture=True)


def check_fixture_validator() -> dict:
    return _validate_payloads(_fixture_payloads())


def check_bucket_parser() -> None:
    parsed = parse_verification_bucket(
        {
            "target_surface": "力",
            "verification_bucket": "力:physical",
            "subdomain_hint": "mechanics",
        }
    )
    require(parsed["sense"] == "physical", "surface:sense bucket did not parse")
    _expect_failure(
        lambda: parse_verification_bucket(
            {
                "target_surface": "力",
                "verification_bucket": "力:physical:mechanics",
                "subdomain_hint": "mechanics",
            }
        ),
        "surface:sense:domain parser was accepted",
        "surface:sense",
    )


def check_legacy_1000_milestone_tooth() -> None:
    payloads = _fixture_payloads()
    payloads["order"]["milestones"] = [100, 250, 500, 750, 1000]
    payloads["order"]["order_sensitivity_trigger_milestone"] = 1000
    _expect_failure(
        lambda: _validate_payloads(payloads),
        "legacy 1000 milestone was accepted",
        "milestones",
    )


def check_legacy_prefix_hash_tooth() -> None:
    payloads = _fixture_payloads()
    row = payloads["order"]["exposure_receipts"][0]
    row["prefix_sentence_ids_sha256"] = row.pop("consumed_sentence_ids_sha256")
    _expect_failure(
        lambda: _validate_payloads(payloads),
        "legacy prefix_sentence_ids_sha256 was accepted",
        "consumed sentence-id hash missing",
    )


def check_subdomain_oversplit_exemption_tooth() -> None:
    payloads = _fixture_payloads()
    payloads["order"]["oversplit_suspects"] = []
    payloads["order"]["observed_suspicions"] = ["suspect_overmerge"]
    payloads["summary"]["observed_suspicions"] = ["suspect_overmerge"]
    _expect_failure(
        lambda: _validate_payloads(payloads),
        "subdomain-based oversplit exemption was accepted",
        "declared oversplit",
    )


def check_probe_state_write_tooth() -> None:
    payloads = _fixture_payloads()
    payloads["probes"][0]["state_after"]["cursor"] += 1
    _expect_failure(
        lambda: _validate_payloads(payloads),
        "state-writing probe was accepted",
        "probe path mutated",
    )


def check_final_verdict_action_tooth() -> None:
    payloads = _fixture_payloads()
    payloads["summary"]["final_verdict_emitted"] = True
    payloads["summary"]["final_verdict"] = "healthy_convergence"
    _expect_failure(
        lambda: _validate_payloads(payloads),
        "final verdict was accepted",
        "final verdict",
    )
    _expect_failure(
        lambda: validate_phase_boundary([{"candidate_action": "split"}]),
        "counterfactual action was accepted",
        "output leaked",
    )


def check_observation_1_suspect_input_tooth() -> None:
    payloads = _fixture_payloads()
    old_path = "memory_store/m6b_overmerge_observation_1/order_sensitivity.json"
    payloads["scene"]["predecessor_suspects_consumed"] = True
    payloads["scene"]["suspect_input_artifacts"] = [old_path]
    payloads["order"]["predecessor_suspects_consumed"] = True
    payloads["order"]["suspect_input_artifacts"] = [old_path]
    payloads["order"]["suspect_source_program"] = "M6B-OVERMERGE-OBSERVATION-1"
    _expect_failure(
        lambda: _validate_payloads(payloads),
        "OBSERVATION-1 suspect input was accepted",
        "OBSERVATION-1 suspects were consumed",
    )


def check_sealed_artifact_hash_tooth() -> None:
    payloads = _fixture_payloads()
    payloads["sealed"][0]["surface"] = "流"
    _expect_failure(
        lambda: _validate_payloads(payloads),
        "tampered sealed suspect artifact was accepted",
        "sealed suspect id moved",
    )


def check_embedded_sealed_suspects_tooth() -> None:
    payloads = _fixture_payloads()
    payloads["order"]["sealed_suspects"] = copy.deepcopy(payloads["sealed"])
    _expect_failure(
        lambda: _validate_payloads(payloads),
        "embedded sealed suspects were accepted",
        "embedded in order sensitivity",
    )


def check_cross_surface_label_tooth() -> None:
    counts = sense_counts([
        {"sense": "physical", "label_applicable_to_surface": False},
        {"sense": "abstract", "label_applicable_to_surface": True},
    ])
    require(
        counts == {"physical": 0, "abstract": 1},
        "cross-surface ledger label entered sense counts",
    )
    payloads = _fixture_payloads()
    member = payloads["order"]["lab_evidence_index"][0]["members"][0]
    other_surface = next(
        surface for surface in TARGET_SURFACES if surface != member["target_surface"]
    )
    member["target_surface"] = other_surface
    member["verification_bucket"] = f"{other_surface}:{member['sense']}"
    _expect_failure(
        lambda: _validate_payloads(payloads),
        "cross-surface member kept an applicable label",
        "member label applicability moved",
    )


def main() -> int:
    print(f"== {PROGRAM} IMPLEMENTATION CHECK ==")
    failures: List[str] = []

    def run(name: str, action: Callable[[], Any]) -> None:
        try:
            result = action()
            suffix = f" ({result})" if isinstance(result, dict) else ""
            print(f"[check] {name}: PASS{suffix}")
        except (KeyError, OSError, ObservationBlocked, ValueError) as exc:
            failures.append(f"{name}: {exc}")
            print(f"[check] {name}: FAIL — {exc}")

    run("production_validator_tiny_sealed_fixture", check_fixture_validator)
    run("corpus3_surface_sense_bucket_parser_and_domain_rejection", check_bucket_parser)
    run("legacy_1000_milestone_rejected", check_legacy_1000_milestone_tooth)
    run("legacy_prefix_sentence_ids_hash_rejected", check_legacy_prefix_hash_tooth)
    run("subdomain_oversplit_exemption_rejected", check_subdomain_oversplit_exemption_tooth)
    run("probe_state_write_rejected", check_probe_state_write_tooth)
    run("final_verdict_and_counterfactual_action_rejected", check_final_verdict_action_tooth)
    run("observation_1_suspect_input_rejected", check_observation_1_suspect_input_tooth)
    run("sealed_suspect_artifact_tamper_rejected", check_sealed_artifact_hash_tooth)
    run("embedded_sealed_suspects_rejected", check_embedded_sealed_suspects_tooth)
    run("cross_surface_label_applicability_enforced", check_cross_surface_label_tooth)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS (runner validator/parser/fixture/mutation teeth)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
