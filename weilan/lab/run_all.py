"""WeiLan regression suite: one command, every verifier — tiered + parallelizable.

This is the project's working gate. Unlike the retired agent_gate, every
check it aggregates has demonstrated, by mutation, that it can fail.

The net only grows, never shrinks — but it is layered (回归网只增不减但分层,
DECISIONS 2026-06-14). Two tiers:

- fast tier (default): the capability / semantic net — the everyday gate.
- perf tier (``--perf``): the storage / persistence infrastructure suites,
  which re-stream corpora through several backend modes (json / sqlite full /
  delta / active-window / recurrence-externalized) and dominate wall time.

The FULL net (fast + perf) is the authoritative gate and is mandatory before
every commit / push. Running only the fast tier proves capability did not
regress; it does NOT clear a commit.

``--jobs N`` runs the selected tier's suites concurrently (each suite is an
isolated subprocess with its own temp dirs; the only shared mutable state is
the atomic-rename embedding cache, so concurrency can only lose cache entries,
never change a suite's verdict — see specs/M6a_parallel_runner_design.md).
Default ``--jobs 1`` keeps the serial behaviour bit-for-bit.

Run:

    python -m weilan.lab.run_all              # fast tier, serial (everyday)
    python -m weilan.lab.run_all --all        # full net — before every commit/push
    python -m weilan.lab.run_all --all --jobs 4   # full net, 4 suites at a time
    python -m weilan.lab.run_all --perf       # perf/storage tier only
    python -m weilan.lab.run_all --list       # show tier composition, run nothing
"""

import concurrent.futures
import subprocess
import sys
import threading
import time

# Fast tier: capability / semantic / boundary suites — the everyday gate.
FAST_CHECKS = (
    "weilan.lab.layout_check",
    "weilan.lab.doc_check",
    "weilan.lab.project_control_check",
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
    "weilan.lab.wall2a_recall_exact_index_check",
    "weilan.lab.wall2b_numpy_hot_path_check",
    "weilan.lab.wall2c_adopt_check",
    "weilan.lab.wall3b_centroid_cache_check",
    "weilan.lab.reinforcement_m3e_check",
    "weilan.lab.corpus_expansion_m3f_check",
    "weilan.lab.frame_stream_m4a_check",
    "weilan.lab.recall_loop_m4b_check",
    "weilan.lab.real_stream_m4c_check",
    "weilan.lab.readout_m5a_check",
    "weilan.lab.question_m5b_check",
    "weilan.lab.noise_probe_m5c_check",
    "weilan.lab.online_type_t1_check",
    "weilan.lab.order_audit_t1_check",
    "weilan.lab.profile_drift_m6a_check",
    "weilan.lab.m6b_failure_attribution_0_check",
    "weilan.lab.m6b_poly_company_002_attribution_check",
    "weilan.lab.m6b_30k_forensic_snapshot_check",
    "weilan.lab.m6b_floor_repair_scope_audit_check",
    "weilan.lab.m6b_floor_repair_1_check",
    "weilan.lab.m6b_floor_repair_1_verify_check",
    "weilan.lab.m6b_overmerge_observation_1_check",
    "weilan.lab.m6b_overmerge_label_audit_0_check",
    "weilan.lab.crossdomain_corpus_m6b_2_check",
    "weilan.lab.m6b_overmerge_observation_2_check",
    "weilan.lab.m6b_oversplit_attribution_0_check",
    "weilan.lab.m6b_sense_wall_reachability_1_check",
    "weilan.lab.m6b_sense_wall_reachability_2_check",
    "weilan.lab.m6b_perf_stable_base_1_check",
)

# Perf tier: storage / persistence infrastructure (WALL-1). These re-stream
# corpora through several backend modes and equivalence-compare cold reads;
# they are correctness-by-equivalence, not language capability, and they
# dominate wall time. Moved out of the everyday gate by the tiering ruling
# (DECISIONS 2026-06-14); still mandatory before commit via ``--all``.
PERF_CHECKS = (
    "weilan.lab.storage_backend_wall1a_check",
    "weilan.lab.storage_delta_wall1b_check",
    "weilan.lab.wall1b2c_active_window_check",
    "weilan.lab.wall1b2d_recurrence_externalization_check",
    "weilan.lab.wall1c_type_store_delta_check",
    "weilan.lab.wall1d_type_checksum_manifest_check",
    "weilan.lab.wall1f_type_store_row_diff_check",
)

# The full net — only grows, never shrinks. Tooling that wants every suite
# reads this union.
CHECKS = FAST_CHECKS + PERF_CHECKS


def _select_tier(argv) -> tuple:
    args = set(argv)
    if "--all" in args:
        return "full", CHECKS
    if "--perf" in args:
        return "perf", PERF_CHECKS
    return "fast", FAST_CHECKS


def _parse_jobs(argv) -> int:
    if "--jobs" in argv:
        index = argv.index("--jobs")
        if index + 1 < len(argv):
            return max(1, int(argv[index + 1]))
    return 1


def _print_list() -> None:
    print(f"fast tier ({len(FAST_CHECKS)} suites) — default everyday gate:")
    for module in FAST_CHECKS:
        print(f"  {module}")
    print(f"perf tier ({len(PERF_CHECKS)} suites) — run with --perf or --all:")
    for module in PERF_CHECKS:
        print(f"  {module}")
    print(
        f"full net = {len(CHECKS)} suites; `python -m weilan.lab.run_all --all` "
        "is the authoritative gate before every commit/push."
    )


def _run_one(module: str) -> tuple:
    """Run one suite as an isolated subprocess. Returns (module, passed,
    elapsed, stdout)."""

    started = time.time()
    completed = subprocess.run(
        [sys.executable, "-m", module],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    elapsed = time.time() - started
    output = completed.stdout or ""
    if completed.stderr:
        if output and not output.endswith("\n"):
            output += "\n"
        output += completed.stderr
    return module, completed.returncode == 0, elapsed, output


def _print_result(module: str, passed: bool, elapsed: float, stdout: str) -> None:
    print(f"{'PASS' if passed else 'FAIL'}  {elapsed:6.1f}s  {module}")
    if not passed:
        for line in stdout.splitlines()[-12:]:
            print(f"      {line}")


def run_modules(checks, jobs: int = 1, on_result=None) -> list:
    """Run ``checks`` and return [(module, passed, elapsed), ...].

    ``jobs == 1`` runs serially in listed order (bit-for-bit the historical
    behaviour). ``jobs > 1`` runs that many isolated suite subprocesses at a
    time; results come back in completion order, but each suite's verdict is
    independent of the others (shared cache writes are atomic-rename, so
    concurrency cannot change a verdict). ``on_result(module, passed, elapsed,
    stdout)`` is invoked once per suite (under a lock in parallel mode).
    """

    results = []
    if jobs <= 1:
        for module in checks:
            outcome = _run_one(module)
            results.append(outcome[:3])
            if on_result is not None:
                on_result(*outcome)
        return results

    lock = threading.Lock()
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as executor:
        futures = [executor.submit(_run_one, module) for module in checks]
        for future in concurrent.futures.as_completed(futures):
            outcome = future.result()
            results.append(outcome[:3])
            if on_result is not None:
                with lock:
                    on_result(*outcome)
    return results


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else list(argv)

    if "--list" in argv:
        _print_list()
        return 0

    tier, checks = _select_tier(argv)
    jobs = _parse_jobs(argv)

    started = time.time()
    results = run_modules(checks, jobs=jobs, on_result=_print_result)
    failed = [module for module, passed, _ in results if not passed]
    total = time.time() - started

    jobs_note = f", jobs={jobs}" if jobs > 1 else ""
    print()
    if failed:
        print(f"RESULT: FAIL ({len(failed)}/{len(results)} {tier}-tier suites failed{jobs_note})")
        return 1
    if tier == "fast":
        print(f"RESULT: PASS ({len(results)}/{len(results)} fast-tier suites green, {total:.1f}s{jobs_note})")
        print(
            "NOTE: perf tier NOT run — `python -m weilan.lab.run_all --all` "
            "is the full gate (mandatory before commit/push)."
        )
    elif tier == "perf":
        print(f"RESULT: PASS ({len(results)}/{len(results)} perf-tier suites green, {total:.1f}s{jobs_note})")
    else:
        print(
            f"RESULT: PASS ({len(results)}/{len(results)} suites green "
            f"[{len(FAST_CHECKS)} fast + {len(PERF_CHECKS)} perf], {total:.1f}s{jobs_note})"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
