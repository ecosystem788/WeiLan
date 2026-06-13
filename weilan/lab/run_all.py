"""WeiLan full regression suite: one command, every verifier.

This is the project's working gate. Unlike the retired agent_gate, every
check it aggregates has demonstrated, by mutation, that it can fail.

Run:

    python -m weilan.lab.run_all
"""

import subprocess
import sys

CHECKS = (
    "weilan.lab.layout_check",
    "weilan.lab.doc_check",
    "weilan.lab.ingress_20_8a_check",
    "weilan.lab.rules_20_8b_check",
    "weilan.lab.competition_20_8c_check",
    "weilan.lab.eval_20_8d_check",
    "weilan.lab.ablation_20_8e_check",
    "weilan.lab.overmerge_audit_20_8f_check",
    "weilan.lab.generalization_m1_check",
    "weilan.lab.arbitration_m2_check",
    "weilan.lab.deposition_m3a_check",
    "weilan.lab.type_clusters_m3c_check",
    "weilan.lab.recall_m3d_check",
    "weilan.lab.reinforcement_m3e_check",
    "weilan.lab.corpus_expansion_m3f_check",
    "weilan.lab.frame_stream_m4a_check",
    "weilan.lab.recall_loop_m4b_check",
    "weilan.lab.real_stream_m4c_check",
    "weilan.lab.noise_probe_m5c_check",
    "weilan.lab.readout_m5a_check",
    "weilan.lab.question_m5b_check",
)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    results = []
    for module in CHECKS:
        completed = subprocess.run(
            [sys.executable, "-m", module],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        passed = completed.returncode == 0
        results.append((module, passed))
        print(f"{'PASS' if passed else 'FAIL'}  {module}")
        if not passed:
            tail = (completed.stdout or "").splitlines()[-12:]
            for line in tail:
                print(f"      {line}")

    failed = [module for module, passed in results if not passed]
    print()
    if failed:
        print(f"RESULT: FAIL ({len(failed)}/{len(results)} suites failed)")
        return 1
    print(f"RESULT: PASS ({len(results)}/{len(results)} suites green)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
