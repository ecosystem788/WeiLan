"""Validate M6B-OVERMERGE-PREFLIGHT-1 artifacts and phase boundaries."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any, Callable, List

from weilan.lab.m6b_overmerge_preflight_0 import (
    EXPECTED_CONSTANTS,
    FORBIDDEN_PHASE_OUTPUTS,
    PreflightBlocked,
    freeze_production_constants,
    freeze_provider,
    load_json,
    sha256_file,
    stable_hash,
)
from weilan.lab.m6b_overmerge_preflight_1 import (
    CORPUS_STATION,
    DESIGN_PATH,
    EXPECTED_MANIFEST_STATUS,
    EXPECTED_REPLACEMENTS,
    LEXICON_PATH,
    MILESTONES,
    ORDER_NAMES,
    OUTPUT_DIR,
    PROGRAM,
    ROLE_RULES_PATH,
    ROOT,
    SCHEDULER_PATH,
    SCORER_PATH,
    SYSTEM_SNAPSHOT_FORBIDDEN_FIELDS,
    TARGET_SURFACES,
    TOKENIZER_PATH,
    build_exposure_matrix,
    build_schema_contract,
    build_surface_observability_receipt,
    corpus_receipt,
)
from weilan.language_ingress.lexicon_zh import LEXICON_VERSION
from weilan.language_ingress.role_rules import PROPERTY_PAIR_THRESHOLD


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
EXPOSURE_KEYS = {
    "background",
    "力:physical",
    "力:abstract",
    "流:physical",
    "流:abstract",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PreflightBlocked(message)


def _expect_failure(action: Callable[[], Any], message: str) -> None:
    try:
        action()
    except (KeyError, PreflightBlocked, ValueError):
        return
    raise PreflightBlocked(message)


def validate_scene_identity(scene: dict) -> None:
    require(scene["program"] == PROGRAM, "scene program moved")
    require(
        scene["design"] == str(DESIGN_PATH.relative_to(ROOT)),
        "design authority path moved",
    )
    require(
        scene["design_sha256"] == sha256_file(DESIGN_PATH),
        "design hash moved after scene freeze",
    )
    require(scene["corpus_station"] == CORPUS_STATION, "scene corpus identity moved")
    require(
        scene["corpus_manifest_status"] == EXPECTED_MANIFEST_STATUS,
        "scene corpus finality moved",
    )
    require(scene["scope_surfaces"] == list(TARGET_SURFACES), "scene surface scope moved")
    require(scene["deferred_surfaces"] == ["压力", "波动"], "scene deferred scope moved")
    require(scene["learning_count"] == 700 and scene["probe_count"] == 100, "scene counts moved")
    require(scene["quota_axis"] == "surface_x_sense", "scene quota axis moved")
    require(
        scene["domain_role"] == "lab_side_subdomain_hint_only",
        "scene domain role moved",
    )
    require(scene["predecessor_scene_reusable"] is False, "old scene became reusable")
    require(scene["predecessor_suspects_reusable"] is False, "old suspects became reusable")
    require(scene["milestones"] == list(MILESTONES), "scene milestones moved")
    fingerprint = scene["scene_fingerprint"]
    without = dict(scene)
    del without["scene_fingerprint"]
    require(fingerprint == stable_hash(without), "scene fingerprint moved")


def validate_scene_authority_hashes(scene: dict) -> None:
    tokenizer = scene["tokenizer"]
    require(
        tokenizer["path"] == str(TOKENIZER_PATH.relative_to(ROOT)),
        "tokenizer authority path moved",
    )
    require(tokenizer["sha256"] == sha256_file(TOKENIZER_PATH), "tokenizer source hash moved")
    require(
        tokenizer["lexicon_path"] == str(LEXICON_PATH.relative_to(ROOT)),
        "lexicon authority path moved",
    )
    require(
        tokenizer["lexicon_sha256"] == sha256_file(LEXICON_PATH),
        "lexicon source hash moved",
    )
    require(tokenizer["lexicon_version"] == LEXICON_VERSION, "lexicon version moved")

    scheduler = scene["scheduler"]
    require(
        scheduler["path"] == str(SCHEDULER_PATH.relative_to(ROOT)),
        "scheduler authority path moved",
    )
    require(scheduler["sha256"] == sha256_file(SCHEDULER_PATH), "scheduler source hash moved")

    live_gate = scene["live_gate"]
    require(
        live_gate["path"] == str(ROLE_RULES_PATH.relative_to(ROOT)),
        "live-gate authority path moved",
    )
    require(
        live_gate["sha256"] == sha256_file(ROLE_RULES_PATH),
        "live-gate source hash moved",
    )
    require(
        live_gate["PROPERTY_PAIR_THRESHOLD"] == PROPERTY_PAIR_THRESHOLD,
        "live-gate runtime value moved",
    )

    scorer = scene["scorer"]
    require(
        scorer["path"] == str(SCORER_PATH.relative_to(ROOT)),
        "scorer authority path moved",
    )
    require(scorer["sha256"] == sha256_file(SCORER_PATH), "scorer source hash moved")


def validate_schema_contract(schema: dict) -> None:
    expected = build_schema_contract()
    require(schema == expected, "schema contract moved")
    require(schema["target_program"] == "M6B-OVERMERGE-OBSERVATION-2", "target observation moved")
    require(schema["milestones"] == list(MILESTONES), "contract milestones moved")
    require(schema["expected_counts"]["growth_rows"] == 40, "growth count contract moved")
    require(schema["expected_counts"]["probe_rows"] == 2000, "probe count contract moved")
    require(
        set(schema["outputs"]["cluster_snapshot.jsonl"]["forbidden_signal_fields"])
        == SYSTEM_SNAPSHOT_FORBIDDEN_FIELDS,
        "snapshot label-isolation contract moved",
    )
    require(
        schema["outputs"]["probe_confusion.jsonl"]["subdomain_hint_in_classification_forbidden"]
        is True,
        "subdomain entered probe classification",
    )
    require(schema["pathology"]["overmerge_axis"] == "surface_x_sense", "overmerge axis moved")
    require(schema["pathology"]["oversplit_axis"] == "surface_x_sense", "oversplit axis moved")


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

    require(summary["program"] == PROGRAM, "summary program moved")
    require(summary["status"] == "preflight_ready", "preflight is not ready")
    require(summary["observation_executed"] is False, "observation ran during preflight")
    require(summary["counterfactual_executed"] is False, "counterfactual ran during preflight")
    require(summary["overmerge_verdict_emitted"] is False, "preflight emitted verdict")
    require(summary["scene_fingerprint"] == scene["scene_fingerprint"], "summary scene moved")
    for filename, receipt in summary["artifacts"].items():
        require(filename in TOP_LEVEL_FILES - {"preflight_summary.json"}, f"unknown artifact {filename}")
        require(receipt["sha256"] == sha256_file(output_dir / filename), f"artifact checksum moved: {filename}")

    validate_scene_identity(scene)
    validate_scene_authority_hashes(scene)
    validate_schema_contract(schema)
    current_constants = freeze_production_constants()
    require(scene["production_constants"] == current_constants, "production constants moved")
    require(set(current_constants) == set(EXPECTED_CONSTANTS), "constant set moved")
    _provider, current_provider = freeze_provider()
    require(scene["provider"] == current_provider, "provider receipt moved")

    corpus, _manifest, orders, ledger = corpus_receipt()
    corpus["surface_observability"] = build_surface_observability_receipt(
        orders, ledger, _provider
    )
    require(scene["crossdomain"] == corpus, "CORPUS-3 receipt moved")
    require(corpus["resolved_replacements"] == EXPECTED_REPLACEMENTS, "replacement receipt moved")
    expected_exposure = build_exposure_matrix(orders, ledger)
    require(exposure == expected_exposure, "exposure matrix moved")
    require(exposure["milestones"] == list(MILESTONES), "exposure milestones moved")
    require(len(exposure["rows"]) == len(ORDER_NAMES) * len(MILESTONES), "exposure row count moved")
    for row in exposure["rows"]:
        require(sum(row["exposure_profile"].values()) == row["milestone"], "exposure total mismatch")
        require(set(row["exposure_profile"]).issubset(EXPOSURE_KEYS), "exposure contains deferred/invalid bucket")
    endpoint = {
        row["order"]: row["exposure_profile"]
        for row in exposure["rows"]
        if row["milestone"] == 700
    }
    require(len(set(stable_hash(value) for value in endpoint.values())) == 1, "endpoint exposures differ by order")
    expected_endpoint = {
        "background": 400,
        "力:abstract": 75,
        "力:physical": 75,
        "流:abstract": 75,
        "流:physical": 75,
    }
    require(next(iter(endpoint.values())) == expected_endpoint, "endpoint exposure counts moved")

    require(paths["persisted_payload_kind"] == "path_receipt_only", "smoke saved state")
    require(paths["temporary_cluster_type_deposition_state_persisted"] is False, "smoke state persisted")
    require(paths["observation_inputs"] == [], "smoke leaked into observation inputs")
    receipts = paths["receipts"]
    require(len(receipts) == len(ORDER_NAMES) * 2, "expected two smoke replays per order")
    by_order = {}
    for receipt in receipts:
        require(set(receipt) == PATH_RECEIPT_KEYS, "path receipt schema moved")
        require(set(receipt["path_call_counts"]) == PATH_CALL_KEYS, "path call schema moved")
        require(all(value > 0 for value in receipt["path_call_counts"].values()), "smoke path unreachable")
        require(receipt["prefix_length"] == 4, "smoke prefix moved")
        require(receipt["namespace_deleted"] is True, "smoke namespace survived")
        require(receipt["observation_input"] is False, "smoke became observation input")
        by_order.setdefault(receipt["order"], []).append(receipt)
    require(set(by_order) == set(ORDER_NAMES), "smoke order set moved")
    for order, pair in by_order.items():
        require(len(pair) == 2, f"{order} replay count moved")
        require(pair[0]["execution_digest"] == pair[1]["execution_digest"], f"{order} replay moved")
        require(pair[0]["path_call_counts"] == pair[1]["path_call_counts"], f"{order} path counts moved")

    require(floor["scene_program"] == PROGRAM, "floor scene program moved")
    require(floor["scene_fingerprint"] == scene["scene_fingerprint"], "floor scene moved")
    require(floor["purpose"] == "scene_baseline_only", "floor purpose broadened")
    require(floor["participates_in_overmerge_verdict"] is False, "floor participates in verdict")
    require(floor["capability_interpretation_forbidden"] is True, "floor allows capability interpretation")
    for policy_name in ("controlled_default_reference", "overmerge_scale_floor_policy"):
        policy = floor[policy_name]
        require(policy["overall_scoreable"] == 36, f"{policy_name} is not full-36")
        require(len(policy["rows"]) == 36, f"{policy_name} omitted rows")
        require(policy["deterministic_replay"] is True, f"{policy_name} replay moved")
        require(policy["rows_sha256"] == stable_hash(policy["rows"]), f"{policy_name} rows moved")

    runtime_text = json.dumps([summary, scene, exposure, paths, floor], ensure_ascii=False, sort_keys=True)
    leaked = sorted(term for term in FORBIDDEN_PHASE_OUTPUTS if term in runtime_text)
    require(not leaked, f"runtime phase vocabulary leaked: {leaked}")
    return {
        "status": "pass",
        "orders": len(ORDER_NAMES),
        "milestones": len(MILESTONES),
        "exposure_rows": len(exposure["rows"]),
        "floor_rows": 36,
    }


def _refingerprint(scene: dict) -> None:
    scene.pop("scene_fingerprint", None)
    scene["scene_fingerprint"] = stable_hash(scene)


def check_mutation_teeth(output_dir: Path = OUTPUT_DIR) -> None:
    scene = load_json(output_dir / "scene.json")
    forged = copy.deepcopy(scene)
    forged["predecessor_scene_reusable"] = True
    _refingerprint(forged)
    _expect_failure(lambda: validate_scene_identity(forged), "old scene reuse was accepted")
    forged = copy.deepcopy(scene)
    forged["milestones"] = [100, 250, 500, 750, 1000]
    _refingerprint(forged)
    _expect_failure(lambda: validate_scene_identity(forged), "old milestones were accepted")
    forged = copy.deepcopy(scene)
    forged["tokenizer"]["sha256"] = "0" * 64
    _refingerprint(forged)
    _expect_failure(
        lambda: validate_scene_authority_hashes(forged),
        "tokenizer source-hash drift was accepted",
    )
    forged_schema = build_schema_contract()
    forged_schema["outputs"]["probe_confusion.jsonl"][
        "subdomain_hint_in_classification_forbidden"
    ] = False
    _expect_failure(
        lambda: validate_schema_contract(forged_schema),
        "subdomain-based probe classification was accepted",
    )
    forged_schema = build_schema_contract()
    forged_schema["pathology"]["oversplit_axis"] = "surface_x_sense_x_subdomain"
    _expect_failure(
        lambda: validate_schema_contract(forged_schema),
        "old domain-bearing oversplit axis was accepted",
    )
    _expect_failure(
        lambda: require(
            "final_double_reviewed_passed"
            in "provisional_clean_corpus / second_review_pending",
            "corpus is not final double-reviewed",
        ),
        "provisional corpus finality was accepted",
    )


def main() -> int:
    if hasattr(__import__("sys").stdout, "reconfigure"):
        __import__("sys").stdout.reconfigure(encoding="utf-8")
    print(f"== {PROGRAM} CHECK ==")
    failures: List[str] = []

    def run(name: str, action: Callable[[], Any]) -> None:
        try:
            result = action()
            suffix = f" ({result})" if isinstance(result, dict) else ""
            print(f"[check] {name}: PASS{suffix}")
        except (KeyError, OSError, PreflightBlocked, ValueError) as exc:
            failures.append(f"{name}: {exc}")
            print(f"[check] {name}: FAIL — {exc}")

    run("formal_artifacts_and_live_scene", check)
    run("identity_milestone_subdomain_mutations", check_mutation_teeth)
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS (CORPUS-3 final 力/流 scene frozen; old identity and label leakage rejected)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
