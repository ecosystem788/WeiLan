"""M6B-OVERMERGE-PREFLIGHT-0.

This station freezes and proves the examination scene. It does not observe
overmerge, nominate suspect clusters, run counterfactual interventions, or
emit an overmerge verdict.

Run:

    python -m weilan.lab.m6b_overmerge_preflight_0

Artifacts are written below ``memory_store/m6b_overmerge_preflight_0``.
Smoke state is always created in an OS temporary directory and deleted before
its path receipt is persisted. No smoke cluster/type/deposition state is an
input to the later OBSERVATION station.
"""

from __future__ import annotations

import ast
import hashlib
import json
import platform
import subprocess
import sys
import tempfile
from collections import Counter
from contextlib import contextmanager
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple

from weilan.lab.crossdomain_corpus_m6b_check import check as check_crossdomain
from weilan.lab.eval_20_8d import (
    CORPUS_PATH,
    evaluate_item,
    load_items,
    winners_of,
)
from weilan.language_ingress.embedding_provider import (
    EMBEDDING_PROVIDER_VERSION,
    REAL_MODEL_REF,
    default_provider,
)
from weilan.language_ingress.lexicon_zh import LEXICON_VERSION
from weilan.language_ingress.role_rules import PROPERTY_PAIR_THRESHOLD
from weilan.memory import storage_backend
from weilan.runtime.scheduler import FrameStreamScheduler


ROOT = Path(__file__).resolve().parents[2]
CORPUS_DIR = ROOT / "corpus" / "crossdomain_m6b_1"
OUTPUT_DIR = ROOT / "memory_store" / "m6b_overmerge_preflight_0"
DESIGN_PATH = ROOT / "specs" / "M6B_overmerge_preflight_0_design.md"
TYPE_CONSTANTS_PATH = ROOT / "weilan" / "memory" / "type_clusters.py"
TOKENIZER_PATH = ROOT / "weilan" / "language_ingress" / "tokenizer.py"
LEXICON_PATH = ROOT / "weilan" / "language_ingress" / "lexicon_zh.py"
PROVIDER_PATH = ROOT / "weilan" / "language_ingress" / "embedding_provider.py"
SCHEDULER_PATH = ROOT / "weilan" / "runtime" / "scheduler.py"
SCORER_PATH = ROOT / "weilan" / "lab" / "eval_20_8d.py"
ROLE_RULES_PATH = ROOT / "weilan" / "language_ingress" / "role_rules.py"

ORDER_NAMES = (
    "a_then_b",
    "b_then_a",
    "interleaved",
    "original_source_order",
)
MILESTONES = (100, 250, 500, 750, 1000)
SMOKE_PREFIX = 4
CANARY_TEXT = "微澜跨域同形词现场冻结"

EXPECTED_CONSTANTS: Mapping[str, float | int] = {
    "AVG_LINK_THRESHOLD": 0.46,
    "SPLIT_CEILING": 0.46,
    "SPLIT_DELTA": 0.125,
    "MIN_OCCURRENCES": 4,
    "MIN_SIDE": 2,
    "W_EMBEDDING": 0.7,
    "W_SYMBOLIC": 0.3,
}

FORBIDDEN_PHASE_OUTPUTS = {
    "healthy_convergence",
    "false_convergence",
    "divergent_expansion",
    "inconclusive",
    "suspect_overmerge",
    "suspect_oversplit",
    "suspect_order_sensitivity",
    "no_obvious_pathology",
    "counterfactual_guilty",
}


class PreflightBlocked(RuntimeError):
    """A hard preflight condition was not established."""


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def stable_hash(value: Any) -> str:
    payload = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return sha256_bytes(payload)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_ledger(path: Path) -> List[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def git_value(*args: str) -> str:
    completed = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    return completed.stdout.strip() if completed.returncode == 0 else ""


@contextmanager
def frozen_json_backend():
    """Run the scene on the declared production JSON backend, then restore."""

    previous = storage_backend.get_backend()
    storage_backend.set_backend("json")
    try:
        require_kind = storage_backend.get_backend().kind
        if require_kind != "json":
            raise PreflightBlocked(f"unable to freeze JSON backend: got {require_kind}")
        yield
    finally:
        storage_backend.set_backend(previous)


def _assignment_nodes(tree: ast.AST, name: str) -> List[ast.AST]:
    found: List[ast.AST] = []
    # Production calibration constants must be module-level declarations.
    # Nested locals with a matching name are neither authorities nor aliases.
    nodes = tree.body if isinstance(tree, ast.Module) else ()
    for node in nodes:
        if isinstance(node, ast.Assign):
            if any(isinstance(target, ast.Name) and target.id == name for target in node.targets):
                found.append(node.value)
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and node.target.id == name:
                found.append(node.value)
    return found


def _safe_constant_value(
    expression: ast.AST, definitions: Mapping[str, ast.AST], stack: Tuple[str, ...] = ()
) -> float | int | str:
    if isinstance(expression, ast.Constant) and isinstance(
        expression.value, (int, float, str)
    ):
        return expression.value
    if isinstance(expression, ast.UnaryOp) and isinstance(expression.op, ast.USub):
        value = _safe_constant_value(expression.operand, definitions, stack)
        if not isinstance(value, (int, float)):
            raise PreflightBlocked("non-numeric unary production constant")
        return -value
    if isinstance(expression, ast.Name):
        if expression.id in stack:
            raise PreflightBlocked(f"cyclic production constant alias: {expression.id}")
        target = definitions.get(expression.id)
        if target is None:
            raise PreflightBlocked(
                f"unresolved production constant reference: {expression.id}"
            )
        return _safe_constant_value(target, definitions, stack + (expression.id,))
    raise PreflightBlocked(
        f"unsupported production constant expression: {ast.dump(expression)}"
    )


def freeze_production_constants() -> Dict[str, dict]:
    """Resolve one explicit production authority; never search for aliases."""

    source = TYPE_CONSTANTS_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(TYPE_CONSTANTS_PATH))
    definitions: Dict[str, ast.AST] = {}
    for name in EXPECTED_CONSTANTS:
        nodes = _assignment_nodes(tree, name)
        if len(nodes) != 1:
            condition = "missing" if not nodes else "multiple"
            raise PreflightBlocked(
                f"{condition} production definition for {name} "
                f"in {TYPE_CONSTANTS_PATH.relative_to(ROOT)}"
            )
        definitions[name] = nodes[0]

    import weilan.memory.type_clusters as production

    imported_path = Path(production.__file__).resolve()
    if imported_path != TYPE_CONSTANTS_PATH.resolve():
        raise PreflightBlocked(
            "production constant module resolved to an unexpected source: "
            f"{imported_path}"
        )
    exported = set(getattr(production, "__all__", ()))
    missing_exports = sorted(set(EXPECTED_CONSTANTS) - exported)
    if missing_exports:
        raise PreflightBlocked(
            f"production authority does not export frozen names: {missing_exports}"
        )

    receipts: Dict[str, dict] = {}
    file_hash = sha256_file(TYPE_CONSTANTS_PATH)
    for name, expected in EXPECTED_CONSTANTS.items():
        source_value = _safe_constant_value(definitions[name], definitions)
        if not hasattr(production, name):
            raise PreflightBlocked(f"runtime production import missing {name}")
        runtime_value = getattr(production, name)
        if source_value != runtime_value:
            raise PreflightBlocked(
                f"source/runtime mismatch for {name}: {source_value} != {runtime_value}"
            )
        if runtime_value != expected:
            raise PreflightBlocked(
                f"frozen value moved for {name}: expected {expected}, got {runtime_value}"
            )
        receipts[name] = {
            "authority_module": "weilan.memory.type_clusters",
            "authority_path": str(TYPE_CONSTANTS_PATH.relative_to(ROOT)),
            "source_definition_count": 1,
            "source_value": source_value,
            "runtime_value": runtime_value,
            "declared_expected": expected,
            "authority_file_sha256": file_hash,
            "authority_import_resolved": True,
            "authority_name_exported": True,
            "alias_guessing": False,
        }
    return receipts


def freeze_provider() -> Tuple[Any, dict]:
    provider = default_provider()
    if provider.provider_kind.startswith("hash_fallback"):
        raise PreflightBlocked("blocked_provider_unavailable")
    vector = tuple(provider.vector(CANARY_TEXT))
    if not vector:
        raise PreflightBlocked("real provider returned an empty vector")
    receipt = {
        "authority_function": "weilan.language_ingress.embedding_provider.default_provider",
        "authority_path": str(PROVIDER_PATH.relative_to(ROOT)),
        "authority_file_sha256": sha256_file(PROVIDER_PATH),
        "provider_version": EMBEDDING_PROVIDER_VERSION,
        "provider_kind": provider.provider_kind,
        "model_ref": REAL_MODEL_REF,
        "dimension": len(vector),
        "canary_text_sha256": sha256_bytes(CANARY_TEXT.encode("utf-8")),
        "canary_vector_sha256": stable_hash(list(vector)),
        "fallback": False,
    }
    return provider, receipt


def corpus_receipt() -> Tuple[dict, dict, Dict[str, List[dict]], List[dict]]:
    checked = check_crossdomain(CORPUS_DIR)
    manifest = load_json(CORPUS_DIR / "manifest.json")
    orders = {
        name: load_json(CORPUS_DIR / manifest["orders"][name])
        for name in ORDER_NAMES
    }
    ledger = load_ledger(CORPUS_DIR / "lab_ledger.jsonl")
    if manifest["status"] != "corpus_only_no_signal_integration":
        raise PreflightBlocked("crossdomain manifest status moved")
    if manifest["row_counts"] != {
        "total": 1200,
        "learning": 1000,
        "heldout_probe": 200,
    }:
        raise PreflightBlocked("crossdomain row counts moved")
    return checked, manifest, orders, ledger


def main_bucket(verification_bucket: str) -> str:
    parts = verification_bucket.split(":")
    return ":".join(parts[:2])


def build_exposure_matrix(
    orders: Mapping[str, Sequence[dict]], ledger: Sequence[dict]
) -> dict:
    ledger_by_id = {row["sentence_id"]: row for row in ledger}
    rows = []
    for order_name in ORDER_NAMES:
        order_rows = orders[order_name]
        for milestone in MILESTONES:
            prefix = order_rows[:milestone]
            counts = Counter(
                main_bucket(ledger_by_id[row["sentence_id"]]["verification_bucket"])
                for row in prefix
            )
            rows.append(
                {
                    "order": order_name,
                    "milestone": milestone,
                    "consumed_learning": len(prefix),
                    "exposure_profile": dict(sorted(counts.items())),
                    "prefix_sentence_ids_sha256": stable_hash(
                        [row["sentence_id"] for row in prefix]
                    ),
                }
            )
    return {
        "schema_version": "m6b_overmerge_exposure_matrix_v1",
        "lab_sidecar_only": True,
        "signal_input": False,
        "milestones": list(MILESTONES),
        "rows": rows,
    }


@contextmanager
def path_instrumentation(scheduler: FrameStreamScheduler):
    import weilan.runtime.scheduler as scheduler_module

    counts = {
        "scheduler_step_calls": 0,
        "online_type_ingest_calls": 0,
        "recall_assignment_calls": 0,
        "deposition_function_calls": 0,
    }
    original_step = scheduler.step
    original_online = scheduler._ingest_online
    original_recall = scheduler._recall_assignments
    original_deposit = scheduler_module.deposit_winners

    def step(*args, **kwargs):
        counts["scheduler_step_calls"] += 1
        return original_step(*args, **kwargs)

    def online(*args, **kwargs):
        counts["online_type_ingest_calls"] += 1
        return original_online(*args, **kwargs)

    def recall(*args, **kwargs):
        counts["recall_assignment_calls"] += 1
        return original_recall(*args, **kwargs)

    def deposit(*args, **kwargs):
        counts["deposition_function_calls"] += 1
        return original_deposit(*args, **kwargs)

    scheduler.step = step
    scheduler._ingest_online = online
    scheduler._recall_assignments = recall
    scheduler_module.deposit_winners = deposit
    try:
        yield counts
    finally:
        scheduler_module.deposit_winners = original_deposit
        scheduler.step = original_step
        scheduler._ingest_online = original_online
        scheduler._recall_assignments = original_recall


def one_smoke_execution(
    order_name: str, rows: Sequence[dict], provider: Any, replay: int
) -> dict:
    namespace_path: Path
    with tempfile.TemporaryDirectory(prefix=f"weilan_m6b_preflight_{order_name}_") as tmp:
        namespace_path = Path(tmp)
        scheduler = FrameStreamScheduler(namespace_path, provider=provider)
        before = scheduler.cursor
        trace = []
        with path_instrumentation(scheduler) as calls:
            for row in rows:
                result = scheduler.step(row["text"])
                trace.append(
                    {
                        "frame_index": result.frame_index,
                        "sentence_ref": result.sentence_ref,
                        "reclustered": result.reclustered,
                    }
                )
        after = scheduler.cursor
        execution_digest = stable_hash(trace)
        call_counts = dict(calls)
    namespace_deleted = not namespace_path.exists()
    if not namespace_deleted:
        raise PreflightBlocked(f"throwaway namespace survived for {order_name}")
    return {
        "order": order_name,
        "replay": replay,
        "prefix_length": len(rows),
        "input_prefix_sha256": stable_hash(list(rows)),
        "cursor_before": before,
        "cursor_after": after,
        "path_call_counts": call_counts,
        "execution_digest": execution_digest,
        "throwaway_namespace": True,
        "namespace_deleted": namespace_deleted,
        "observation_input": False,
    }


def build_path_receipts(
    orders: Mapping[str, Sequence[dict]], provider: Any
) -> dict:
    receipts = []
    for order_name in ORDER_NAMES:
        prefix = list(orders[order_name][:SMOKE_PREFIX])
        first = one_smoke_execution(order_name, prefix, provider, replay=1)
        second = one_smoke_execution(order_name, prefix, provider, replay=2)
        if first["execution_digest"] != second["execution_digest"]:
            raise PreflightBlocked(f"smoke replay moved for {order_name}")
        if first["path_call_counts"] != second["path_call_counts"]:
            raise PreflightBlocked(f"smoke path calls moved for {order_name}")
        required = first["path_call_counts"]
        if any(required[name] <= 0 for name in required):
            raise PreflightBlocked(f"smoke path unreachable for {order_name}: {required}")
        receipts.extend((first, second))
    return {
        "schema_version": "m6b_overmerge_path_receipts_v1",
        "persisted_payload_kind": "path_receipt_only",
        "temporary_cluster_type_deposition_state_persisted": False,
        "observation_inputs": [],
        "receipts": receipts,
    }


def _winner_payload(winner: Any) -> dict | None:
    return asdict(winner) if winner is not None else None


def run_floor_once(
    provider: Any, accept_context_cues: bool, policy_name: str
) -> dict:
    items = load_items()
    with tempfile.TemporaryDirectory(prefix="weilan_m6b_floor_") as tmp:
        namespace_path = Path(tmp)
        scheduler = FrameStreamScheduler(namespace_path, provider=provider)
        for item in items:
            scheduler.step(item.text)
        rows = []
        group_scores: Dict[str, List[int]] = {}
        for item in items:
            result = scheduler.step(item.text)
            winners = winners_of(result.slot_results)
            verdict = evaluate_item(
                item,
                winners,
                accept_context_cues=accept_context_cues,
            )
            if not verdict.scoreable:
                continue
            score = group_scores.setdefault(item.validation_group, [0, 0])
            score[1] += 1
            if verdict.correct:
                score[0] += 1
            rows.append(
                {
                    "item_id": item.item_id,
                    "validation_group": item.validation_group,
                    "expected": item.expected_role,
                    "expected_role": item.expected_role,
                    "verdict": "correct" if verdict.correct else "incorrect",
                    "correct": verdict.correct,
                    "credited_winner": _winner_payload(verdict.credited),
                    "winners": [_winner_payload(winner) for winner in winners],
                    "reason": verdict.reason,
                    "policy": policy_name,
                    "profile_ref": f"frame:{result.frame_index}",
                }
            )
    if namespace_path.exists():
        raise PreflightBlocked("floor throwaway namespace survived")
    if len(rows) != 36:
        raise PreflightBlocked(f"full floor produced {len(rows)} scoreable rows, expected 36")
    return {
        "accept_context_cues": accept_context_cues,
        "live_property_pair_threshold": PROPERTY_PAIR_THRESHOLD,
        "overall_correct": sum(1 for row in rows if row["correct"]),
        "overall_scoreable": len(rows),
        "group_scores": {
            group: {"correct": values[0], "scoreable": values[1]}
            for group, values in sorted(group_scores.items())
        },
        "rows": rows,
        "rows_sha256": stable_hash(rows),
        "throwaway_namespace_deleted": True,
    }


def deterministic_floor(
    provider: Any, accept_context_cues: bool, policy_name: str
) -> dict:
    first = run_floor_once(provider, accept_context_cues, policy_name)
    second = run_floor_once(provider, accept_context_cues, policy_name)
    if first != second:
        raise PreflightBlocked(
            f"full-36 replay non-deterministic for accept_context_cues={accept_context_cues}"
        )
    first["deterministic_replay"] = True
    return first


def build_full_36_baseline(provider: Any) -> dict:
    controlled_reference = deterministic_floor(
        provider, False, "controlled_default_reference"
    )
    scene_baseline = deterministic_floor(
        provider, True, "overmerge_scale_floor_policy"
    )
    return {
        "schema_version": "m6b_overmerge_full_36_baseline_v1",
        "purpose": "scene_baseline_only",
        "participates_in_overmerge_verdict": False,
        "capability_interpretation_forbidden": True,
        "interpretation": (
            "Only a frozen-scene before/after floor comparator. It is not an "
            "overmerge verdict and must not be interpreted as capability change."
        ),
        "controlled_default_reference": {
            "purpose": "legacy_controlled_world_sanity_only",
            **controlled_reference,
        },
        "overmerge_scale_floor_policy": {
            "purpose": "scene_baseline_only",
            **scene_baseline,
        },
        "controlled_corpus": {
            "path": str(CORPUS_PATH),
            "sha256": sha256_file(ROOT / CORPUS_PATH),
            "item_count": len(load_items()),
            "scoreable_count": 36,
        },
        "scorer": {
            "path": str(SCORER_PATH.relative_to(ROOT)),
            "sha256": sha256_file(SCORER_PATH),
        },
    }


def build_schema_contract() -> dict:
    return {
        "schema_version": "m6b_overmerge_observation_contract_v1",
        "contract_only": True,
        "observation_executed": False,
        "counterfactual_executed": False,
        "outputs": {
            "growth.jsonl": {
                "required": [
                    "scene_id", "order", "milestone", "consumed_learning",
                    "exposure_profile", "surface", "occurrence_count",
                    "cluster_count", "member_count", "new_clusters_since_prior",
                    "new_members_since_prior", "clusters_per_occ",
                    "members_per_occ", "deposition_per_occ",
                ]
            },
            "cluster_snapshot.jsonl": {
                "verification_bucket_signal_field_forbidden": True,
                "lab_join_after_run_only": True,
            },
            "probe_confusion.jsonl": {
                "heldout_count": 200,
                "verification_bucket_scoring_only": True,
            },
            "floor.json": {
                "full_36_rows_required": True,
                "baseline_purpose": "scene_baseline_only",
                "participates_in_overmerge_verdict": False,
                "capability_interpretation_forbidden": True,
            },
            "order_sensitivity.json": {
                "orders": list(ORDER_NAMES),
                "modifier_not_main_verdict": "order_sensitive",
            },
        },
        "milestones": list(MILESTONES),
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
    manifest: Mapping[str, Any],
) -> dict:
    dirty_paths = [
        line[3:] for line in git_value("status", "--porcelain").splitlines() if line
    ]
    return {
        "schema_version": "m6b_overmerge_preflight_scene_v1",
        "program": "M6B-OVERMERGE-PREFLIGHT-0",
        "design": str(DESIGN_PATH.relative_to(ROOT)),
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
        "crossdomain": {
            "manifest_path": str((CORPUS_DIR / "manifest.json").relative_to(ROOT)),
            "manifest_sha256": sha256_file(CORPUS_DIR / "manifest.json"),
            "row_counts": manifest["row_counts"],
            "order_checksums": {
                name: manifest["content_checksums"][f"order_{name}"]
                for name in ORDER_NAMES
            },
        },
        "environment": {
            "git_commit": git_value("rev-parse", "HEAD"),
            "git_branch": git_value("branch", "--show-current"),
            "dirty_paths": dirty_paths,
            "python": sys.version,
            "platform": platform.platform(),
        },
    }


def assert_no_phase_output(payloads: Iterable[Any]) -> None:
    text = json.dumps(list(payloads), ensure_ascii=False, sort_keys=True)
    leaked = sorted(term for term in FORBIDDEN_PHASE_OUTPUTS if term in text)
    # Contract declarations contain the future allowed vocabulary. Only runtime
    # artifacts are passed here, never schema_contract.
    if leaked:
        raise PreflightBlocked(f"phase-boundary output leaked: {leaked}")


def run_preflight(output_dir: Path = OUTPUT_DIR) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    with frozen_json_backend():
        constants = freeze_production_constants()
        provider, provider_receipt = freeze_provider()
        corpus_check, manifest, orders, ledger = corpus_receipt()

        scene = build_scene(constants, provider_receipt, manifest)
        exposure = build_exposure_matrix(orders, ledger)
        path_receipts = build_path_receipts(orders, provider)
        floor = build_full_36_baseline(provider)
        schema = build_schema_contract()

    assert_no_phase_output((scene, exposure, path_receipts, floor))

    artifacts = {
        "scene.json": scene,
        "exposure_matrix.json": exposure,
        "path_receipts.json": path_receipts,
        "full_36_baseline.json": floor,
        "schema_contract.json": schema,
    }
    for filename, payload in artifacts.items():
        write_json(output_dir / filename, payload)

    summary = {
        "schema_version": "m6b_overmerge_preflight_summary_v1",
        "program": "M6B-OVERMERGE-PREFLIGHT-0",
        "status": "preflight_ready",
        "observation_executed": False,
        "counterfactual_executed": False,
        "overmerge_verdict_emitted": False,
        "checks": {
            "crossdomain_artifacts": "pass",
            "crossdomain_check_receipt_sha256": stable_hash(corpus_check),
            "production_scene_frozen": "pass",
            "real_provider": "pass",
            "four_order_smoke": "pass",
            "throwaway_namespace_isolation": "pass",
            "full_36_scene_baseline": "pass",
            "output_schema_contract": "pass",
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
    print("== M6B-OVERMERGE-PREFLIGHT-0 ==")
    try:
        summary = run_preflight()
    except (AssertionError, OSError, PreflightBlocked, ValueError) as exc:
        blocked = {
            "schema_version": "m6b_overmerge_preflight_summary_v1",
            "program": "M6B-OVERMERGE-PREFLIGHT-0",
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
    print(f"artifacts: {OUTPUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
