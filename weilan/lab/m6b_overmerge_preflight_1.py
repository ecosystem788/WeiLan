"""M6B-OVERMERGE-PREFLIGHT-1: freeze the CORPUS-3 examination scene.

This station proves inputs, production authorities, the real provider,
four-order runner reachability, full-36 floor reproducibility, and the
OBSERVATION-2 artifact contract. It does not execute Observation, nominate
suspects, run counterfactuals, or emit an overmerge verdict.

Run:

    python -m weilan.lab.m6b_overmerge_preflight_1

Artifacts are written to ``memory_store/m6b_overmerge_preflight_1``.
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple

from weilan.lab.m6b_overmerge_preflight_0 import (
    EXPECTED_CONSTANTS,
    FORBIDDEN_PHASE_OUTPUTS,
    LEXICON_PATH,
    LEXICON_VERSION,
    PROVIDER_PATH,
    ROLE_RULES_PATH,
    ROOT,
    SCHEDULER_PATH,
    SCORER_PATH,
    TOKENIZER_PATH,
    PreflightBlocked,
    build_full_36_baseline,
    build_path_receipts,
    freeze_production_constants,
    freeze_provider,
    frozen_json_backend,
    git_value,
    load_json,
    load_ledger,
    sha256_file,
    stable_hash,
    write_json,
)
from weilan.language_ingress.role_rules import PROPERTY_PAIR_THRESHOLD
from weilan.runtime.scheduler import FrameStreamScheduler


PROGRAM = "M6B-OVERMERGE-PREFLIGHT-1"
CORPUS_STATION = "M6B-CROSSDOMAIN-CORPUS-3"
CORPUS_DIR = ROOT / "corpus" / "crossdomain_m6b_3"
OUTPUT_DIR = ROOT / "memory_store" / "m6b_overmerge_preflight_1"
DESIGN_PATH = ROOT / "specs" / "M6B_overmerge_preflight_1_design.md"

ORDER_NAMES = (
    "a_then_b",
    "b_then_a",
    "interleaved",
    "original_source_order",
)
MILESTONES = (140, 280, 420, 560, 700)
TARGET_SURFACES = ("力", "流")
RETIRED_SURFACES = ("结构",)
DEFERRED_SURFACES = ("压力", "波动")
SENSES = ("physical", "abstract")
EXPECTED_BUCKETS = {
    "background:non_target:diverse_source",
    "力:physical",
    "力:abstract",
    "流:physical",
    "流:abstract",
}
EXPECTED_TOTALS = {
    "learning": 700,
    "probe": 100,
    "all": 800,
    "new": 200,
    "kept": 600,
}
EXPECTED_MANIFEST_STATUS = "final_clean_corpus / final_double_reviewed_passed"
EXPECTED_INTERRATER_ROWS = 280
EXPECTED_REPLACEMENTS = 8
PUBLIC_KEYS = {"sentence_id", "text", "source_ref"}

FORMAL_INPUTS = (
    "manifest.json",
    "audit_summary.json",
    "artifact_precheck.json",
    "interrater_audit.jsonl",
    "interrater_summary.json",
    "learning_corpus.json",
    "heldout_probes.json",
    "lab_ledger.jsonl",
    "provenance.json",
    "orders/a_then_b.json",
    "orders/b_then_a.json",
    "orders/interleaved.json",
    "orders/original_source_order.json",
)

SYSTEM_SNAPSHOT_FORBIDDEN_FIELDS = {
    "verification_bucket",
    "sense",
    "domain",
    "subdomain_hint",
    "lab_sidecar",
}


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.replace(" ", "").encode("utf-8")).hexdigest()


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise PreflightBlocked(message)


def _load_jsonl(path: Path) -> List[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _input_hashes() -> Dict[str, str]:
    hashes = {}
    for relative in FORMAL_INPUTS:
        path = CORPUS_DIR / relative
        _require(path.exists(), f"formal corpus input missing: {relative}")
        hashes[relative] = sha256_file(path)
    return hashes


def validate_corpus_payload(
    manifest: Mapping[str, Any],
    audit_summary: Mapping[str, Any],
    interrater: Sequence[Mapping[str, Any]],
    interrater_summary: Mapping[str, Any],
    learning: Sequence[Mapping[str, Any]],
    heldout: Sequence[Mapping[str, Any]],
    ledger: Sequence[Mapping[str, Any]],
    orders: Mapping[str, Sequence[Mapping[str, Any]]],
    provenance: Mapping[str, Any],
) -> None:
    _require(manifest.get("station") == CORPUS_STATION, "corpus station identity moved")
    _require(manifest.get("status") == EXPECTED_MANIFEST_STATUS, "corpus is not final double-reviewed")
    _require(audit_summary.get("status") == EXPECTED_MANIFEST_STATUS, "audit summary finality moved")
    _require(manifest.get("totals") == EXPECTED_TOTALS, "corpus totals moved")
    _require(audit_summary.get("totals") == EXPECTED_TOTALS, "audit totals moved")
    _require(manifest.get("scope_surfaces") == list(TARGET_SURFACES), "scope surfaces moved")
    _require(manifest.get("retired_surfaces") == list(RETIRED_SURFACES), "retired surfaces moved")
    _require(
        manifest.get("deferred_surfaces") == list(DEFERRED_SURFACES),
        "deferred surfaces moved",
    )

    _require(len(interrater) == EXPECTED_INTERRATER_ROWS, "interrater row count moved")
    _require(
        all(row.get("status") == "double_reviewed_passed" for row in interrater),
        "interrater is not uniformly double_reviewed_passed",
    )
    _require(all(row.get("agreement") is True for row in interrater), "interrater disagreement remains")
    _require(
        all(row.get("second_judged_sense") != "uncertain" for row in interrater),
        "interrater uncertain row remains",
    )
    replacements = [row for row in interrater if row.get("replaces")]
    _require(len(replacements) == EXPECTED_REPLACEMENTS, "resolved replacement count moved")
    _require(
        interrater_summary.get("replacement_required", {}).get("total") == 0,
        "interrater summary still requires replacement",
    )
    _require(
        interrater_summary.get("resolved_replacements", {}).get("total")
        == EXPECTED_REPLACEMENTS,
        "resolved replacement receipt moved",
    )
    _require(
        interrater_summary.get("final_status_recommendation", {}).get("status")
        == "final_double_reviewed_passed",
        "interrater final recommendation moved",
    )

    _require(len(learning) == EXPECTED_TOTALS["learning"], "learning count moved")
    _require(len(heldout) == EXPECTED_TOTALS["probe"], "heldout count moved")
    _require(len(ledger) == EXPECTED_TOTALS["all"], "ledger count moved")
    public = list(learning) + list(heldout)
    _require(all(set(row) == PUBLIC_KEYS for row in public), "public schema leaks labels")
    _require(
        len({row["sentence_id"] for row in public}) == len(public),
        "duplicate public sentence_id",
    )
    _require(len({row["text"] for row in public}) == len(public), "duplicate public text")
    slot_counts = Counter(
        (row["target_surface"], row["verification_bucket"], row["split"])
        for row in ledger
        if row["target_surface"] in TARGET_SURFACES
    )
    for surface in TARGET_SURFACES:
        for sense in SENSES:
            _require(
                slot_counts[(surface, f"{surface}:{sense}", "learning")] == 75,
                f"{surface}:{sense} learning slot moved",
            )
            _require(
                slot_counts[(surface, f"{surface}:{sense}", "heldout_probe")] == 25,
                f"{surface}:{sense} probe slot moved",
            )
    _require(
        all(row["target_surface"] not in DEFERRED_SURFACES for row in ledger),
        "deferred target surface leaked",
    )
    _require(
        all(row["target_surface"] not in RETIRED_SURFACES for row in ledger),
        "retired target surface leaked",
    )
    _require(set(orders) == set(ORDER_NAMES), "order set moved")

    learning_ids = {row["sentence_id"] for row in learning}
    heldout_ids = {row["sentence_id"] for row in heldout}
    ledger_ids = {row["sentence_id"] for row in ledger}
    _require(not (learning_ids & heldout_ids), "learning and heldout overlap")
    _require(learning_ids | heldout_ids == ledger_ids, "public/ledger membership moved")
    for name, rows in orders.items():
        _require(
            {row["sentence_id"] for row in rows} == learning_ids,
            f"{name} membership moved",
        )
        _require(
            all(set(row) == PUBLIC_KEYS for row in rows),
            f"{name} public schema leaked",
        )

    ledger_by_id = {row["sentence_id"]: row for row in ledger}
    public_by_id = {row["sentence_id"]: row for row in public}
    _require(len(ledger_by_id) == len(ledger), "duplicate ledger sentence_id")
    _require(len(public_by_id) == len(public), "duplicate public sentence_id")
    for sentence_id, ledger_row in ledger_by_id.items():
        public_row = public_by_id[sentence_id]
        _require(
            ledger_row["source"] == public_row["source_ref"],
            f"source_ref moved for {sentence_id}",
        )
        _require(
            ledger_row["checksum"] == _sha256_text(public_row["text"]),
            f"checksum moved for {sentence_id}",
        )
        expected_split = "learning" if sentence_id in learning_ids else "heldout_probe"
        _require(ledger_row["split"] == expected_split, f"split moved for {sentence_id}")
        _require(
            ledger_row["verification_bucket"] in EXPECTED_BUCKETS,
            f"unexpected verification bucket: {ledger_row['verification_bucket']}",
        )
        _require(
            ledger_row["target_surface"] not in DEFERRED_SURFACES,
            f"deferred target leaked: {sentence_id}",
        )

    _require(set(provenance.get("deferred_surfaces", [])) == set(DEFERRED_SURFACES), "provenance deferred set moved")
    _require(set(provenance.get("retired_surfaces", [])) == set(RETIRED_SURFACES), "provenance retired set moved")
    _require(
        len(provenance.get("carried_from_corpus2", [])) == EXPECTED_TOTALS["kept"],
        "provenance carried count moved",
    )
    _require(
        len(provenance.get("new_liu", [])) == EXPECTED_TOTALS["new"],
        "provenance new 流 count moved",
    )


def corpus_receipt() -> Tuple[dict, dict, Dict[str, List[dict]], List[dict]]:
    manifest = load_json(CORPUS_DIR / "manifest.json")
    audit_summary = load_json(CORPUS_DIR / "audit_summary.json")
    interrater = _load_jsonl(CORPUS_DIR / "interrater_audit.jsonl")
    interrater_summary = load_json(CORPUS_DIR / "interrater_summary.json")
    learning = load_json(CORPUS_DIR / "learning_corpus.json")
    heldout = load_json(CORPUS_DIR / "heldout_probes.json")
    ledger = load_ledger(CORPUS_DIR / "lab_ledger.jsonl")
    provenance = load_json(CORPUS_DIR / "provenance.json")
    orders = {
        name: load_json(CORPUS_DIR / "orders" / f"{name}.json")
        for name in ORDER_NAMES
    }
    validate_corpus_payload(
        manifest,
        audit_summary,
        interrater,
        interrater_summary,
        learning,
        heldout,
        ledger,
        orders,
        provenance,
    )
    receipt = {
        "station": manifest["station"],
        "status": manifest["status"],
        "totals": manifest["totals"],
        "scope_surfaces": manifest["scope_surfaces"],
        "deferred_surfaces": manifest["deferred_surfaces"],
        "interrater_rows": len(interrater),
        "interrater_statuses": sorted({row["status"] for row in interrater}),
        "resolved_replacements": len([row for row in interrater if row.get("replaces")]),
        "formal_input_hashes": _input_hashes(),
    }
    return receipt, manifest, orders, ledger


def build_surface_observability_receipt(
    orders: Mapping[str, Sequence[dict]],
    ledger: Sequence[dict],
    provider: Any,
) -> dict:
    """Prove both target surfaces become online clusters in a fresh namespace."""
    order = orders["original_source_order"]
    public_by_id = {row["sentence_id"]: row for row in order}
    samples = []
    sample_ids = {}
    for surface in TARGET_SURFACES:
        ids = [
            row["sentence_id"]
            for row in ledger
            if row["target_surface"] == surface and row["split"] == "learning"
        ][:4]
        _require(len(ids) == 4, f"surface observability sample missing: {surface}")
        sample_ids[surface] = ids
        samples.extend(public_by_id[sentence_id]["text"] for sentence_id in ids)
    with tempfile.TemporaryDirectory(prefix="weilan_preflight1_surface_") as tmp:
        scheduler = FrameStreamScheduler(Path(tmp), provider=provider)
        scheduler.run(samples)
        clustered = sorted(set(TARGET_SURFACES) & set(scheduler._online.clusters))
        retired = sorted(set(RETIRED_SURFACES) & set(scheduler._online.clusters))
    _require(clustered == sorted(TARGET_SURFACES), f"target surfaces did not cluster: {clustered}")
    _require(not retired, f"retired surfaces clustered in target smoke: {retired}")
    return {
        "status": "pass",
        "fresh_namespace": True,
        "sample_size_per_surface": 4,
        "sample_sentence_ids": sample_ids,
        "clustered_target_surfaces": clustered,
        "retired_surface_clusters": retired,
    }


def _main_bucket(verification_bucket: str) -> str:
    if verification_bucket == "background:non_target:diverse_source":
        return "background"
    return verification_bucket


def _subdomain_bucket(row: Mapping[str, Any]) -> str:
    if row["target_surface"] == "__background__":
        return "background"
    sense = row["verification_bucket"].split(":", 1)[1]
    return f"{row['target_surface']}:{sense}:{row['subdomain_hint']}"


def build_exposure_matrix(
    orders: Mapping[str, Sequence[dict]], ledger: Sequence[dict]
) -> dict:
    ledger_by_id = {row["sentence_id"]: row for row in ledger}
    rows = []
    for order_name in ORDER_NAMES:
        order_rows = orders[order_name]
        for milestone in MILESTONES:
            prefix = order_rows[:milestone]
            exposure = Counter(
                _main_bucket(ledger_by_id[row["sentence_id"]]["verification_bucket"])
                for row in prefix
            )
            subdomain = Counter(
                _subdomain_bucket(ledger_by_id[row["sentence_id"]])
                for row in prefix
            )
            _require(set(exposure).issubset({"background", "力:physical", "力:abstract", "流:physical", "流:abstract"}), "exposure contains an invalid bucket")
            rows.append(
                {
                    "order": order_name,
                    "milestone": milestone,
                    "consumed_learning": len(prefix),
                    "exposure_profile": dict(sorted(exposure.items())),
                    "subdomain_audit_profile": dict(sorted(subdomain.items())),
                    "consumed_sentence_ids_sha256": stable_hash(
                        [row["sentence_id"] for row in prefix]
                    ),
                }
            )
    return {
        "schema_version": "m6b_overmerge_exposure_matrix_v2",
        "corpus_station": CORPUS_STATION,
        "quota_axis": "surface_x_sense",
        "domain_role": "lab_side_subdomain_hint_only",
        "lab_sidecar_only": True,
        "signal_input": False,
        "subdomain_audit_signal_input": False,
        "milestones": list(MILESTONES),
        "rows": rows,
    }


def build_schema_contract() -> dict:
    return {
        "schema_version": "m6b_overmerge_observation_2_contract_v1",
        "target_program": "M6B-OVERMERGE-OBSERVATION-2",
        "contract_only": True,
        "observation_executed": False,
        "counterfactual_executed": False,
        "corpus": {
            "station": CORPUS_STATION,
            "learning_count": 700,
            "heldout_count": 100,
            "target_surfaces": list(TARGET_SURFACES),
            "deferred_surfaces": list(DEFERRED_SURFACES),
            "quota_axis": "surface_x_sense",
            "domain_role": "lab_side_subdomain_hint_only",
        },
        "milestones": list(MILESTONES),
        "expected_counts": {
            "growth_rows": 40,
            "probe_rows": 2000,
            "post_observation_floor_rows": 144,
        },
        "outputs": {
            "growth.jsonl": {
                "required": [
                    "scene_id",
                    "order",
                    "milestone",
                    "consumed_learning",
                    "exposure_profile",
                    "surface",
                    "occurrence_count",
                    "cluster_count",
                    "member_count",
                    "deposition_record_count",
                    "new_clusters_since_prior",
                    "new_members_since_prior",
                    "clusters_per_occ",
                    "members_per_occ",
                    "deposition_per_occ",
                ]
            },
            "cluster_snapshot.jsonl": {
                "forbidden_signal_fields": sorted(SYSTEM_SNAPSHOT_FORBIDDEN_FIELDS),
                "lab_join_after_snapshot_freeze_only": True,
                "incidental_cross_surface_ledger_label_role": (
                    "trace_only_not_counted_for_cluster_surface"
                ),
            },
            "probe_confusion.jsonl": {
                "heldout_count": 100,
                "expected_rows": 2000,
                "sense_is_primary_axis": True,
                "subdomain_hint_in_classification_forbidden": True,
                "read_only_probe_path_required": True,
            },
            "floor.json": {
                "full_36_rows_required": True,
                "baseline_purpose": "scene_baseline_only",
                "participates_in_overmerge_verdict": False,
                "capability_interpretation_forbidden": True,
            },
            "order_sensitivity.json": {
                "orders": list(ORDER_NAMES),
                "trigger_milestone": 700,
                "early_differences_are_trajectory_only": True,
                "modifier_not_main_verdict": "order_sensitive",
            },
            "sealed_suspects.jsonl": {
                "independent_counterfactual_input": True,
                "source_program": "M6B-OVERMERGE-OBSERVATION-2",
                "embedded_in_order_sensitivity_forbidden": True,
                "candidate_action_forbidden": True,
                "final_verdict_forbidden": True,
            },
        },
        "pathology": {
            "min_side": EXPECTED_CONSTANTS["MIN_SIDE"],
            "overmerge_axis": "surface_x_sense",
            "oversplit_axis": "surface_x_sense",
            "subdomain_hint_role": "descriptive_audit_only",
        },
        "allowed_observation_suspicions": [
            "suspect_overmerge",
            "suspect_oversplit",
            "suspect_order_sensitivity",
            "no_obvious_pathology",
            "inconclusive",
        ],
        "allowed_counterfactual_verdicts": [
            "healthy_convergence",
            "false_convergence",
            "divergent_expansion",
            "inconclusive",
        ],
    }


def build_scene(
    constants: Mapping[str, dict],
    provider_receipt: Mapping[str, Any],
    corpus: Mapping[str, Any],
    schema_contract: Mapping[str, Any],
) -> dict:
    dirty_paths = [
        line[3:] for line in git_value("status", "--porcelain").splitlines() if line
    ]
    scene = {
        "schema_version": "m6b_overmerge_preflight_scene_v2",
        "program": PROGRAM,
        "design": str(DESIGN_PATH.relative_to(ROOT)),
        "design_sha256": sha256_file(DESIGN_PATH),
        "corpus_station": CORPUS_STATION,
        "corpus_manifest_status": EXPECTED_MANIFEST_STATUS,
        "scope_surfaces": list(TARGET_SURFACES),
        "deferred_surfaces": list(DEFERRED_SURFACES),
        "learning_count": 700,
        "probe_count": 100,
        "quota_axis": "surface_x_sense",
        "domain_role": "lab_side_subdomain_hint_only",
        "predecessor_scene_reusable": False,
        "predecessor_suspects_reusable": False,
        "production_constants": constants,
        "provider": provider_receipt,
        "tokenizer": {
            "authority_function": "weilan.language_ingress.tokenizer.tokenize",
            "path": str(TOKENIZER_PATH.relative_to(ROOT)),
            "sha256": sha256_file(TOKENIZER_PATH),
            "lexicon_version": LEXICON_VERSION,
            "lexicon_path": str(LEXICON_PATH.relative_to(ROOT)),
            "lexicon_sha256": sha256_file(LEXICON_PATH),
        },
        "scheduler": {
            "authority_class": "weilan.runtime.scheduler.FrameStreamScheduler",
            "path": str(SCHEDULER_PATH.relative_to(ROOT)),
            "sha256": sha256_file(SCHEDULER_PATH),
            "storage_backend": "json",
            "recall_supports_enabled": True,
            "recall_index_enabled": True,
            "recall_use_member_avg": False,
        },
        "live_gate": {
            "PROPERTY_PAIR_THRESHOLD": PROPERTY_PAIR_THRESHOLD,
            "path": str(ROLE_RULES_PATH.relative_to(ROOT)),
            "sha256": sha256_file(ROLE_RULES_PATH),
        },
        "scorer": {
            "path": str(SCORER_PATH.relative_to(ROOT)),
            "sha256": sha256_file(SCORER_PATH),
        },
        "crossdomain": corpus,
        "orders": list(ORDER_NAMES),
        "milestones": list(MILESTONES),
        "schema_contract_sha256": stable_hash(schema_contract),
        "environment": {
            "git_commit": git_value("rev-parse", "HEAD"),
            "git_branch": git_value("branch", "--show-current"),
            "dirty_paths": dirty_paths,
            "python": sys.version,
            "platform": platform.platform(),
        },
    }
    scene["scene_fingerprint"] = stable_hash(scene)
    return scene


def assert_no_phase_output(payloads: Iterable[Any]) -> None:
    text = json.dumps(list(payloads), ensure_ascii=False, sort_keys=True)
    leaked = sorted(term for term in FORBIDDEN_PHASE_OUTPUTS if term in text)
    if leaked:
        raise PreflightBlocked(f"phase-boundary output leaked: {leaked}")


def run_preflight(output_dir: Path = OUTPUT_DIR) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    with frozen_json_backend():
        constants = freeze_production_constants()
        provider, provider_receipt = freeze_provider()
        corpus, _manifest, orders, ledger = corpus_receipt()
        corpus["surface_observability"] = build_surface_observability_receipt(
            orders, ledger, provider
        )
        schema = build_schema_contract()
        scene = build_scene(constants, provider_receipt, corpus, schema)
        exposure = build_exposure_matrix(orders, ledger)
        paths = build_path_receipts(orders, provider)
        paths["schema_version"] = "m6b_overmerge_path_receipts_v2"
        paths["corpus_station"] = CORPUS_STATION
        floor = build_full_36_baseline(provider)
        floor["schema_version"] = "m6b_overmerge_full_36_baseline_v2"
        floor["scene_program"] = PROGRAM
        floor["scene_fingerprint"] = scene["scene_fingerprint"]

    assert_no_phase_output((scene, exposure, paths, floor))
    artifacts = {
        "scene.json": scene,
        "exposure_matrix.json": exposure,
        "path_receipts.json": paths,
        "full_36_baseline.json": floor,
        "schema_contract.json": schema,
    }
    for filename, payload in artifacts.items():
        write_json(output_dir / filename, payload)

    summary = {
        "schema_version": "m6b_overmerge_preflight_1_summary_v1",
        "program": PROGRAM,
        "status": "preflight_ready",
        "scene_fingerprint": scene["scene_fingerprint"],
        "observation_executed": False,
        "counterfactual_executed": False,
        "overmerge_verdict_emitted": False,
        "checks": {
            "corpus3_final_artifacts": "pass",
            "interrater_finality": "pass",
            "two_surface_deferred_boundary": "pass",
            "target_surface_cluster_observability": "pass",
            "production_scene_frozen": "pass",
            "real_provider": "pass",
            "four_order_smoke": "pass",
            "throwaway_namespace_isolation": "pass",
            "exposure_matrix_700": "pass",
            "full_36_scene_baseline": "pass",
            "observation_2_schema_contract": "pass",
            "predecessor_identity_isolation": "pass",
            "phase_boundary": "pass",
        },
        "artifacts": {
            filename: {
                "sha256": sha256_file(output_dir / filename),
                "bytes": (output_dir / filename).stat().st_size,
            }
            for filename in artifacts
        },
    }
    write_json(output_dir / "preflight_summary.json", summary)
    return summary


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"== {PROGRAM} ==")
    try:
        summary = run_preflight()
    except (AssertionError, KeyError, OSError, PreflightBlocked, ValueError) as exc:
        blocked = {
            "schema_version": "m6b_overmerge_preflight_1_summary_v1",
            "program": PROGRAM,
            "status": "preflight_blocked",
            "reason": str(exc),
            "observation_executed": False,
            "counterfactual_executed": False,
            "overmerge_verdict_emitted": False,
        }
        write_json(OUTPUT_DIR / "preflight_summary.json", blocked)
        print(f"RESULT: BLOCKED ({exc})")
        return 1
    print(f"RESULT: READY ({summary['status']})")
    print(f"scene: {summary['scene_fingerprint']}")
    print(f"artifacts: {OUTPUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
