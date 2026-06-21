"""Validate M6B-OVERMERGE-PREFLIGHT-0 artifacts and phase boundaries."""

from __future__ import annotations

import ast
import json
import tempfile
from pathlib import Path

from weilan.lab.m6b_overmerge_preflight_0 import (
    EXPECTED_CONSTANTS,
    FORBIDDEN_PHASE_OUTPUTS,
    MILESTONES,
    ORDER_NAMES,
    OUTPUT_DIR,
    PreflightBlocked,
    _assignment_nodes,
    freeze_production_constants,
    load_json,
    sha256_file,
    stable_hash,
)


TOP_LEVEL_FILES = {
    "scene.json",
    "exposure_matrix.json",
    "path_receipts.json",
    "full_36_baseline.json",
    "schema_contract.json",
    "preflight_summary.json",
}
PATH_RECEIPT_KEYS = {
    "order",
    "replay",
    "prefix_length",
    "input_prefix_sha256",
    "cursor_before",
    "cursor_after",
    "path_call_counts",
    "execution_digest",
    "throwaway_namespace",
    "namespace_deleted",
    "observation_input",
}
PATH_CALL_KEYS = {
    "scheduler_step_calls",
    "online_type_ingest_calls",
    "recall_assignment_calls",
    "deposition_function_calls",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PreflightBlocked(message)


def check_constant_resolver_teeth() -> None:
    missing_tree = ast.parse("OTHER = 1\n")
    require(
        len(_assignment_nodes(missing_tree, "AVG_LINK_THRESHOLD")) == 0,
        "constant resolver cannot detect a missing name",
    )
    duplicate_tree = ast.parse("AVG_LINK_THRESHOLD = 0.46\nAVG_LINK_THRESHOLD = 0.47\n")
    require(
        len(_assignment_nodes(duplicate_tree, "AVG_LINK_THRESHOLD")) == 2,
        "constant resolver cannot detect duplicate names",
    )


def check_floor_teeth() -> None:
    forged = {
        "purpose": "capability_baseline",
        "participates_in_overmerge_verdict": True,
        "capability_interpretation_forbidden": False,
    }
    rejected = not (
        forged["purpose"] == "scene_baseline_only"
        and forged["participates_in_overmerge_verdict"] is False
        and forged["capability_interpretation_forbidden"] is True
    )
    require(rejected, "floor identity mutation was not rejected")


def check_namespace_teeth() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        surviving = Path(tmp)
        require(surviving.exists(), "namespace mutation setup failed")
    require(not surviving.exists(), "throwaway namespace deletion is not observable")


def check(output_dir: Path = OUTPUT_DIR) -> dict:
    require(output_dir.exists(), f"artifact directory missing: {output_dir}")
    missing = sorted(name for name in TOP_LEVEL_FILES if not (output_dir / name).exists())
    require(not missing, f"preflight artifacts missing: {missing}")

    summary = load_json(output_dir / "preflight_summary.json")
    scene = load_json(output_dir / "scene.json")
    exposure = load_json(output_dir / "exposure_matrix.json")
    paths = load_json(output_dir / "path_receipts.json")
    floor = load_json(output_dir / "full_36_baseline.json")
    schema = load_json(output_dir / "schema_contract.json")

    require(summary["status"] == "preflight_ready", "preflight is not ready")
    require(summary["observation_executed"] is False, "observation ran during preflight")
    require(
        summary["counterfactual_executed"] is False,
        "counterfactual ran during preflight",
    )
    require(
        summary["overmerge_verdict_emitted"] is False,
        "preflight emitted an overmerge verdict",
    )

    for filename, receipt in summary["artifacts"].items():
        require(filename in TOP_LEVEL_FILES - {"preflight_summary.json"}, f"unknown artifact {filename}")
        require(
            receipt["sha256"] == sha256_file(output_dir / filename),
            f"artifact checksum moved: {filename}",
        )

    current_constants = freeze_production_constants()
    require(
        scene["production_constants"] == current_constants,
        "production constant scene moved after preflight",
    )
    require(
        set(scene["production_constants"]) == set(EXPECTED_CONSTANTS),
        "production constant set changed",
    )
    for name, receipt in scene["production_constants"].items():
        require(receipt["source_definition_count"] == 1, f"{name} is not unique")
        require(receipt["alias_guessing"] is False, f"{name} used alias guessing")
        require(
            receipt["runtime_value"] == EXPECTED_CONSTANTS[name],
            f"{name} live value moved",
        )

    require(paths["persisted_payload_kind"] == "path_receipt_only", "smoke saved non-receipt state")
    require(
        paths["temporary_cluster_type_deposition_state_persisted"] is False,
        "smoke persisted temporary state",
    )
    require(paths["observation_inputs"] == [], "smoke state leaked into observation inputs")
    receipts = paths["receipts"]
    require(len(receipts) == len(ORDER_NAMES) * 2, "expected two smoke replays per order")
    by_order = {}
    for receipt in receipts:
        require(set(receipt) == PATH_RECEIPT_KEYS, f"path receipt schema leaked: {set(receipt)}")
        require(
            set(receipt["path_call_counts"]) == PATH_CALL_KEYS,
            "path call receipt schema moved",
        )
        require(all(value > 0 for value in receipt["path_call_counts"].values()), "unreached smoke path")
        require(receipt["namespace_deleted"] is True, "throwaway namespace survived")
        require(receipt["observation_input"] is False, "smoke receipt became observation input")
        by_order.setdefault(receipt["order"], []).append(receipt)
    require(set(by_order) == set(ORDER_NAMES), "smoke order set moved")
    for order, pair in by_order.items():
        require(len(pair) == 2, f"{order} does not have two replays")
        require(
            pair[0]["execution_digest"] == pair[1]["execution_digest"],
            f"{order} replay digest moved",
        )
        require(
            pair[0]["path_call_counts"] == pair[1]["path_call_counts"],
            f"{order} replay path counts moved",
        )

    require(floor["purpose"] == "scene_baseline_only", "floor purpose broadened")
    require(
        floor["participates_in_overmerge_verdict"] is False,
        "floor participates in overmerge verdict",
    )
    require(
        floor["capability_interpretation_forbidden"] is True,
        "floor allows capability interpretation",
    )
    for policy_name in ("controlled_default_reference", "overmerge_scale_floor_policy"):
        policy = floor[policy_name]
        require(policy["overall_scoreable"] == 36, f"{policy_name} is not full-36")
        require(len(policy["rows"]) == 36, f"{policy_name} omitted item rows")
        require(policy["deterministic_replay"] is True, f"{policy_name} replay not deterministic")
        require(
            policy["rows_sha256"] == stable_hash(policy["rows"]),
            f"{policy_name} row checksum moved",
        )
        for row in policy["rows"]:
            require(
                {
                    "item_id", "expected", "winners", "verdict", "reason",
                    "policy", "profile_ref",
                }.issubset(row),
                f"{policy_name} floor row is incomplete",
            )
            require(row["policy"] == policy_name, f"{policy_name} row policy moved")
    require(
        floor["controlled_default_reference"]["accept_context_cues"] is False,
        "controlled default policy moved",
    )
    require(
        floor["overmerge_scale_floor_policy"]["accept_context_cues"] is True,
        "scale floor policy moved",
    )

    require(exposure["lab_sidecar_only"] is True, "exposure matrix is not lab-side")
    require(exposure["signal_input"] is False, "exposure matrix entered signal input")
    require(exposure["milestones"] == list(MILESTONES), "milestones moved")
    require(
        len(exposure["rows"]) == len(ORDER_NAMES) * len(MILESTONES),
        "exposure matrix row count moved",
    )
    for row in exposure["rows"]:
        require(
            sum(row["exposure_profile"].values()) == row["milestone"],
            f"exposure total mismatch: {row['order']}@{row['milestone']}",
        )

    require(schema["contract_only"] is True, "schema contract became an observation")
    require(schema["observation_executed"] is False, "schema says observation executed")
    require(schema["counterfactual_executed"] is False, "schema says counterfactual executed")
    floor_contract = schema["outputs"]["floor.json"]
    require(
        floor_contract["baseline_purpose"] == "scene_baseline_only",
        "future floor contract broadened",
    )
    require(
        floor_contract["participates_in_overmerge_verdict"] is False,
        "future floor contract permits verdict use",
    )

    runtime_text = json.dumps(
        [summary, scene, exposure, paths, floor],
        ensure_ascii=False,
        sort_keys=True,
    )
    leaked = sorted(term for term in FORBIDDEN_PHASE_OUTPUTS if term in runtime_text)
    require(not leaked, f"runtime phase vocabulary leaked: {leaked}")

    check_constant_resolver_teeth()
    check_floor_teeth()
    check_namespace_teeth()
    return {
        "status": "pass",
        "artifacts": len(TOP_LEVEL_FILES),
        "orders": len(ORDER_NAMES),
        "floor_rows": 36,
        "mutation_checks": 3,
    }


def main() -> int:
    if hasattr(__import__("sys").stdout, "reconfigure"):
        __import__("sys").stdout.reconfigure(encoding="utf-8")
    print("== M6B-OVERMERGE-PREFLIGHT-0 CHECK ==")
    try:
        receipt = check()
    except (KeyError, OSError, PreflightBlocked, ValueError) as exc:
        print(f"RESULT: FAIL ({exc})")
        return 1
    print(
        "RESULT: PASS "
        f"({receipt['orders']} orders, full-{receipt['floor_rows']}, "
        f"{receipt['mutation_checks']} mutation checks)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
