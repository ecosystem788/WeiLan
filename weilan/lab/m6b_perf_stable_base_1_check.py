"""Fast implementation checks for M6B-PERF-STABLE-BASE-1.

The suite is intentionally small and fixture-based. It guards the station's
scope: profile attribution remains auditable and non-exact; corpus adapter
output stays staging-only; checkpoint/resume manifests fail closed; and the
new station check is registered in the fast tier without turning historical
42/7/49 counts into permanent prose.
"""

from __future__ import annotations

import ast
import copy
import json
import shutil
import tempfile
from pathlib import Path
from typing import Callable, Dict, List

from weilan.language_ingress import corpus_adapter
from weilan.language_ingress.embedding_provider import HashFallbackProvider
from weilan.lab.m6b_perf_stable_base_1 import (
    COST_CATEGORIES,
    PROGRAM,
    StableBaseError,
    profile_residual_cost,
    run_identity,
    validate_resume_manifest,
    write_checkpoint,
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


ROOT = Path(__file__).resolve().parents[2]
ADAPTER_PATH = ROOT / "weilan" / "language_ingress" / "corpus_adapter.py"
SPEC_PATH = ROOT / "specs" / "M6B_perf_stable_base_1_design.md"
FORBIDDEN_IMPORTS = {
    "weilan.runtime.scheduler",
    "weilan.memory.working_frame",
    "weilan.memory.online_type",
}
FORBIDDEN_CALLS = {
    "FrameStreamScheduler",
    "build_working_frame",
    "scheduler.step",
    "step",
    "recluster",
    "finalize",
    "online_type",
}


def _expect_failure(action: Callable[[], object], message: str, substr: str = "") -> None:
    try:
        action()
    except Exception as exc:  # noqa: BLE001 - fixture guard accepts several fail-closed types
        if substr and substr not in str(exc):
            raise CheckFailure(f"{message}: wrong failure {exc!r}")
        return
    raise CheckFailure(message)


def _write_fixture_sources(root: Path) -> List[Path]:
    root.mkdir(parents=True, exist_ok=True)
    txt = root / "sample.txt"
    txt.write_text("1\t推 力 改变 运动\n2\t河 流 穿过 城市\n", encoding="utf-8")
    jsonl = root / "sample.jsonl"
    jsonl.write_text(
        "\n".join([
            json.dumps({"text": "执行 力 影响 团队"}, ensure_ascii=False),
            json.dumps({"text": "主 流 观点 变化"}, ensure_ascii=False),
        ]),
        encoding="utf-8",
    )
    csv = root / "sample.csv"
    csv.write_text("text,source\n结构 支撑 系统,fixture\n", encoding="utf-8")
    return [txt, jsonl, csv]


def check_adapter_staging_only(root: Path) -> Dict:
    sources = _write_fixture_sources(root)

    import weilan.runtime.scheduler as scheduler_mod
    import weilan.memory.working_frame as working_mod
    import weilan.memory.online_type as online_mod

    original_step = scheduler_mod.FrameStreamScheduler.step
    original_build = working_mod.build_working_frame
    original_ingest = online_mod.OnlineTypeFormer.ingest

    def blocked(*_args, **_kwargs):
        raise CheckFailure("adapter touched semantic main-chain entry")

    try:
        scheduler_mod.FrameStreamScheduler.step = blocked
        working_mod.build_working_frame = blocked
        online_mod.OnlineTypeFormer.ingest = blocked
        manifest = corpus_adapter.stage_corpus(
            sources,
            root / "staging_manifest.json",
            max_samples=2,
        )
    finally:
        scheduler_mod.FrameStreamScheduler.step = original_step
        working_mod.build_working_frame = original_build
        online_mod.OnlineTypeFormer.ingest = original_ingest

    contract = manifest["adapter_contract"]
    if not contract["read_only"] or contract["semantic_main_chain_writes"]:
        raise CheckFailure("adapter contract is not read-only")
    if contract["scheduler_records_generated"]:
        raise CheckFailure("adapter generated scheduler-consumable records")
    if set(contract["allowed_outputs"]) != set(corpus_adapter.ALLOWED_OUTPUTS):
        raise CheckFailure("adapter allowed_outputs drifted")
    for source in manifest["sources"]:
        if source["scheduler_records_generated"]:
            raise CheckFailure("source inventory generated scheduler records")
        if not source["sample_preview"]:
            raise CheckFailure("source inventory has no sample preview")
    return {"sources": len(manifest["sources"])}


def check_adapter_static_isolation() -> Dict:
    tree = ast.parse(ADAPTER_PATH.read_text(encoding="utf-8"))
    imports = set()
    calls = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module)
        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                calls.add(func.id)
            elif isinstance(func, ast.Attribute):
                calls.add(func.attr)
    if imports & FORBIDDEN_IMPORTS:
        raise CheckFailure(f"adapter imports forbidden modules: {imports & FORBIDDEN_IMPORTS}")
    forbidden_calls = calls & FORBIDDEN_CALLS
    if forbidden_calls:
        raise CheckFailure(f"adapter calls forbidden main-chain entrypoints: {forbidden_calls}")
    return {"imports": len(imports), "calls": len(calls)}


def check_profile_attribution() -> Dict:
    texts = [
        "推 力 改变 运动",
        "执行 力 影响 团队",
        "河 流 穿过 城市",
        "主 流 观点 变化",
    ] * 6
    result = profile_residual_cost(texts, provider=HashFallbackProvider())
    categories = {row["category"] for row in result["attribution"]}
    if categories != set(COST_CATEGORIES):
        raise CheckFailure(f"profile categories drifted: {categories}")
    if not result["hotspots"]:
        raise CheckFailure("profile hotspots empty")
    contract = result["profile_contract"]
    limitations = result.get("profile_limitations", {})
    if contract.get("single_n_harness") is not True:
        raise CheckFailure("profile does not self-identify as a single-N harness")
    if contract.get("n_scaling_attribution_done") is not False:
        raise CheckFailure("profile claims N-scaling attribution is done")
    if contract.get("attribution_informative") is not False:
        raise CheckFailure("profile claims current attribution is informative")
    if contract.get("no_claim_storage_structure_separated_at_scale") is not True:
        raise CheckFailure("profile does not disclaim storage/structure separation at scale")
    if limitations.get("not_n_scaling_diagnosis") is not True:
        raise CheckFailure("profile limitations do not mark non-N-scaling diagnosis")
    if limitations.get("deferred_to_scale_station") != "storage_cost vs structure_growth growth-slope attribution":
        raise CheckFailure("profile does not defer growth-slope attribution to scale station")
    if limitations.get("scale_station_prerequisite") != "widen classify_profile_row coverage":
        raise CheckFailure("profile does not warn scale station to widen classifier")
    if not contract["not_exact_percentage_claim"]:
        raise CheckFailure("profile contract claims exact percentage attribution")
    if not contract["structure_growth_not_optimized_here"]:
        raise CheckFailure("profile is allowed to optimize structure growth")
    forbidden_exact_keys = [
        key for key in json.dumps(result, ensure_ascii=False).split('"')
        if key.startswith("exact_") or key == "precise_fraction"
    ]
    if forbidden_exact_keys:
        raise CheckFailure(f"profile carries fake precision keys: {forbidden_exact_keys}")
    return {"frames": result["frames"], "hotspots": len(result["hotspots"])}


def check_checkpoint_manifest(root: Path) -> Dict:
    identity = run_identity(PROGRAM, {"frames": 10}, {"input": "fixture"})
    write_checkpoint(root, identity, 5, {"items": [1, 2, 3]})
    write_checkpoint(root, identity, 10, {"items": [1, 2, 3, 4]})
    latest = validate_resume_manifest(root, identity)
    if latest["cursor"] != 10:
        raise CheckFailure("resume did not return latest checkpoint")

    wrong = run_identity(PROGRAM, {"frames": 11}, {"input": "fixture"})
    _expect_failure(
        lambda: validate_resume_manifest(root, wrong),
        "identity mismatch accepted",
        "identity",
    )

    checkpoint_path = root / "checkpoints" / "checkpoint_00000010.json"
    tampered = json.loads(checkpoint_path.read_text(encoding="utf-8"))
    tampered["payload"]["items"].append(99)
    checkpoint_path.write_text(json.dumps(tampered, ensure_ascii=False), encoding="utf-8")
    _expect_failure(
        lambda: validate_resume_manifest(root, identity),
        "tampered checkpoint accepted",
        "checksum",
    )
    return {"latest_cursor": latest["cursor"]}


def check_run_all_registration() -> Dict:
    from weilan.lab.run_all import FAST_CHECKS, CHECKS

    module = "weilan.lab.m6b_perf_stable_base_1_check"
    if module not in FAST_CHECKS:
        raise CheckFailure("new station check is not in FAST_CHECKS")
    if module not in CHECKS:
        raise CheckFailure("new station check is not in full CHECKS")
    return {"fast": len(FAST_CHECKS), "full": len(CHECKS)}


def check_spec_has_user_guardrails() -> Dict:
    text = SPEC_PATH.read_text(encoding="utf-8")
    required = (
        "新增本站 check 单独通过",
        "不强行伪精确百分比",
        "不得生成 FrameStreamScheduler 可直接消费的 records",
        "single-N cProfile harness，不是 N-scaling 诊断",
        "残余 N-scaling attribution deferred to scale station",
        "no claim that storage_cost and structure_growth have been separated at scale",
        "当前归因 uninformative",
        "拓宽 classify_profile_row",
    )
    missing = [needle for needle in required if needle not in text]
    if missing:
        raise CheckFailure(f"spec missing guardrail text: {missing}")
    return {"guardrails": len(required)}


def main() -> int:
    print(f"== {PROGRAM} IMPLEMENTATION CHECK ==")
    failures: List[str] = []
    root = Path(tempfile.mkdtemp(prefix="m6b_stable_check_"))
    try:
        checks = (
            ("adapter_staging_only_runtime_tooth", lambda: check_adapter_staging_only(root / "adapter")),
            ("adapter_static_isolation", check_adapter_static_isolation),
            ("profile_auditable_not_fake_exact", check_profile_attribution),
            ("checkpoint_resume_manifest_fail_closed", lambda: check_checkpoint_manifest(root / "run")),
            ("run_all_fast_registration", check_run_all_registration),
            ("spec_user_guardrails", check_spec_has_user_guardrails),
        )
        for name, action in checks:
            try:
                result = action()
                suffix = f" ({result})" if isinstance(result, dict) else ""
                print(f"[check] {name}: PASS{suffix}")
            except Exception as exc:  # noqa: BLE001
                failures.append(f"{name}: {exc}")
                print(f"[check] {name}: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS (profile / staging isolation / checkpoint manifest / registration)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
