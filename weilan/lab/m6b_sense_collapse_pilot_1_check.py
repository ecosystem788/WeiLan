"""Fast implementation checks for M6B-SENSE-COLLAPSE-PILOT-1 (scaffold increment).

Design: ``specs/M6B_sense_collapse_pilot_1_design.md``. This suite guards the
scaffold the station rests on, each tooth demonstrated to fail on bad input:

- step-0 audit: the kernel conserved collapse loop is present AND enforces its
  invariants AND fails closed when not collapse_ready (premise of the station);
- the runner's conserved competition write-back keeps q summed to 1 and lets the
  higher field_match sense gain q (the kernel-read / runner-write seam works);
- collapse is routed THROUGH the kernel path, never re-implemented in the runner
  (KERNEL-PRINCIPLE-CONTRACT §13);
- the spec carries its scope guardrails (pilot-only, projection-bind, J1/J2/J3).

The J1/J2/J3 judges, baselines and run_all registration land in later
increments; this suite is intentionally not yet wired into run_all.
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Dict, List

from weilan.kernel.existence import ExistenceBudget
from weilan.lab.m6b_sense_collapse_pilot_1 import (
    PREMISE_KEYS,
    PROGRAM,
    conserved_competition_step,
    j1_re_merge_survival,
    j3_deflation_null,
    project_sense_to_carrier,
    step0_audit,
)

ROOT = Path(__file__).resolve().parents[2]
RUNNER_PATH = ROOT / "weilan" / "lab" / "m6b_sense_collapse_pilot_1.py"
SPEC_PATH = ROOT / "specs" / "M6B_sense_collapse_pilot_1_design.md"


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def check_step0_audit_premises() -> Dict:
    audit = step0_audit()
    false_premises = [key for key in PREMISE_KEYS if not audit.get(key)]
    if false_premises:
        raise CheckFailure(f"step-0 audit premise(s) not satisfied: {false_premises}")
    # demonstrate the audit is discriminating, not vacuously true: the guard
    # ConservationGuard/ExistenceBudget must reject a non-conserved distribution.
    budget = ExistenceBudget()
    if budget.check_conserved({"a": 0.5, "b": 0.7}):
        raise CheckFailure("ExistenceBudget accepted a non-conserved distribution")
    return {"baseline_b_mode": audit["baseline_b_mode"]}


def check_conserved_competition_writeback() -> Dict:
    # two senses, equal q, only field_match differs -> the higher-match sense
    # must gain q, and total q must stay conserved (runner write-back).
    carriers = {
        "sense:行:0": project_sense_to_carrier(surface="行", cluster_id="0", q=0.5, lineage=("walk",)),
        "sense:行:1": project_sense_to_carrier(surface="行", cluster_id="1", q=0.5, lineage=("row",)),
    }
    field_matches = {"sense:行:0": 0.0, "sense:行:1": 0.6}
    next_carriers, _authority, _winner = conserved_competition_step(carriers, field_matches, lr=0.5)

    total = sum(carrier.q for carrier in next_carriers.values())
    if abs(total - 1.0) > 1e-9:
        raise CheckFailure(f"competition write-back broke conservation: total={total}")
    if not next_carriers["sense:行:1"].q > next_carriers["sense:行:0"].q:
        raise CheckFailure("higher field_match sense did not gain q under competition")

    # demonstrate the conservation guard is discriminating (rejects a 0.8-sum).
    if ExistenceBudget().check_conserved({"x": 0.4, "y": 0.4}):
        raise CheckFailure("conservation guard accepted a 0.8-sum distribution")
    return {"winner_q": round(next_carriers["sense:行:1"].q, 3)}


def check_collapse_routed_through_kernel() -> Dict:
    tree = ast.parse(RUNNER_PATH.read_text(encoding="utf-8"))
    imported: set = set()
    call_names: set = set()
    defined_funcs: set = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                imported.add(f"{node.module}.{alias.name}")
        elif isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                call_names.add(func.id)
            elif isinstance(func, ast.Attribute):
                call_names.add(func.attr)
        elif isinstance(node, ast.FunctionDef):
            defined_funcs.add(node.name)

    if "weilan.kernel.collapse_regroup_path.apply_kernel_collapse_regroup_path" not in imported:
        raise CheckFailure("runner does not import the kernel collapse/regroup path")
    if "apply_kernel_collapse_regroup_path" not in call_names:
        raise CheckFailure("runner does not call the kernel collapse/regroup path")
    if "check_conserved" not in call_names:
        raise CheckFailure("runner does not delegate conservation to ExistenceBudget.check_conserved")
    # §13 guard: the runner must not re-implement the kernel collapse apply.
    forbidden = {name for name in defined_funcs if "apply_kernel_collapse" in name}
    if forbidden:
        raise CheckFailure(f"runner re-defines kernel collapse apply: {forbidden}")
    return {"imports": len(imported), "calls": len(call_names)}


def check_spec_scope_guardrails() -> Dict:
    text = SPEC_PATH.read_text(encoding="utf-8")
    required = (
        "投影接线 + 杀死测试",
        '不提供"挪 q"的写入函数',
        "内容相干分裂是 lab runner 的 projection-bind",
        "J1 不回弹存活",
        "零内核改动",
        "pilot_only_no_terminal_verdict",
    )
    missing = [needle for needle in required if needle not in text]
    if missing:
        raise CheckFailure(f"spec missing scope guardrail text: {missing}")
    return {"guardrails": len(required)}


def _separable_two_sense_fixture():
    # two well-separated senses on controlled vectors; labels are lab-side
    # scoring only and never enter the signal path.
    occurrences = []
    for i in range(6):
        fruit = (1.0, 0.05 * ((i % 3) - 1), 0.0, 0.0)
        company = (0.05 * ((i % 3) - 1), 1.0, 0.0, 0.0)
        occurrences.append((f"fruit{i}", fruit, "fruit"))
        occurrences.append((f"company{i}", company, "company"))
    return occurrences


def _homogeneous_fixture():
    return [(f"x{i}", (1.0, 0.03 * ((i % 4) - 2), 0.0, 0.0), "one") for i in range(12)]


def check_j1_separable_split_survives() -> Dict:
    # genuine two-sense surface: the kernel-driven collapse must fire AND the
    # post-bound sub-senses must survive free competition (not re-merge).
    result = j1_re_merge_survival(_separable_two_sense_fixture(), surface="苹果")
    if not result["collapse_fired"]:
        raise CheckFailure(f"collapse did not fire on a genuinely two-sense surface: {result}")
    if not result["survives"]:
        raise CheckFailure(f"kernel-driven split re-merged on separable data (collapse vacuous): {result}")
    return {"purity": result["purity"], "max_pair_cosine": result["max_pair_cosine"]}


def check_j1_homogeneous_no_spurious_collapse() -> Dict:
    # single-sense surface: collapse must NOT fire (selective, not trigger-happy).
    # This also exercises the survives=False path, proving the metric is not
    # vacuously true.
    result = j1_re_merge_survival(_homogeneous_fixture(), surface="行")
    if result["collapse_fired"]:
        raise CheckFailure(f"collapse fired on a homogeneous (single-sense) surface: {result}")
    if result["survives"]:
        raise CheckFailure(f"survives reported True without a collapse: {result}")
    return {"pre_incoherence": result["pre_incoherence"]}


def check_post_bind_split_detector() -> Dict:
    # the empty-child detector that keeps a phantom (member-less) sub-sense from
    # passing as a surviving split: separable members must split into two
    # non-empty groups; identical members must expose an empty child.
    from weilan.lab.m6b_sense_collapse_pilot_1 import _two_means

    separable = _two_means([(1.0, 0.0), (0.0, 1.0), (1.0, 0.05), (0.05, 1.0)])
    if any(len(group) == 0 for group in separable):
        raise CheckFailure(f"2-means collapsed a separable set into an empty child: {separable}")
    identical = _two_means([(1.0, 0.0), (1.0, 0.0), (1.0, 0.0)])
    if all(len(group) > 0 for group in identical):
        raise CheckFailure(f"2-means did not expose an empty child on identical members: {identical}")
    result = j1_re_merge_survival(_separable_two_sense_fixture(), surface="果")
    if result.get("degenerate_split"):
        raise CheckFailure(f"separable J1 split wrongly flagged degenerate: {result}")
    return {"identical_empty_child": True}


def check_j3_deflation_null_fair_and_deterministic() -> Dict:
    # the deflation null must be FAIR (append-only baseline really recovers on
    # cleanly separable data, so it is not a strawman) and DETERMINISTIC. This
    # tooth deliberately does NOT assert that full beats the baseline — that
    # verdict is a recorded scientific finding, not a regression pass condition
    # (tuning a fixture until full wins would be post-hoc selection).
    separable = j3_deflation_null(_separable_two_sense_fixture(), surface="苹果")
    if not separable["append_only_recovers"]:
        raise CheckFailure(f"append-only baseline failed on separable data (strawman null): {separable}")
    if separable != j3_deflation_null(_separable_two_sense_fixture(), surface="苹果"):
        raise CheckFailure("j3 deflation null is non-deterministic")
    if not isinstance(separable["full_beats_append_only"], bool):
        raise CheckFailure("j3 verdict is not a clean boolean finding")
    return {"separable_verdict": separable["verdict"]}


def main() -> int:
    print(f"== {PROGRAM} IMPLEMENTATION CHECK (scaffold + J1 + J3) ==")
    failures: List[str] = []
    checks = (
        ("step0_audit_premises", check_step0_audit_premises),
        ("conserved_competition_writeback", check_conserved_competition_writeback),
        ("collapse_routed_through_kernel", check_collapse_routed_through_kernel),
        ("spec_scope_guardrails", check_spec_scope_guardrails),
        ("j1_separable_split_survives", check_j1_separable_split_survives),
        ("j1_homogeneous_no_spurious_collapse", check_j1_homogeneous_no_spurious_collapse),
        ("post_bind_split_detector", check_post_bind_split_detector),
        ("j3_deflation_null_fair_and_deterministic", check_j3_deflation_null_fair_and_deterministic),
    )
    for name, action in checks:
        try:
            result = action()
            suffix = f" ({result})" if isinstance(result, dict) else ""
            print(f"[check] {name}: PASS{suffix}")
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{name}: {exc}")
            print(f"[check] {name}: FAIL - {exc}")

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS (step-0 audit / conserved competition / kernel-routed collapse / spec / J1 re-merge survival)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
