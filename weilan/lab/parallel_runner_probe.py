"""M6a-PARALLEL-RUNNER probe: measure suite-level parallel speedup + safety.

Diagnostic, NOT a run_all gate (like m6a_compute_profile / storage_delta_perf_smoke
/ wall1b2a_lookback_probe). It runs a representative embedding-heavy subset of the
regression net both serially and under ``--jobs N`` (via the same ``run_modules``
that ``run_all`` uses), and checks the safety claim from
specs/M6a_parallel_runner_design.md:

  * verdicts identical — parallelism does not change any suite's PASS/FAIL
    (the only shared mutable state is the atomic-rename embedding cache, so a
    concurrency race can only lose cache entries, never flip a verdict);
  * the embedding cache still loads cleanly after the parallel run (not corrupt);
  * measured wall-time speedup serial / parallel.

Run:
    python -m weilan.lab.parallel_runner_probe
    python -m weilan.lab.parallel_runner_probe --jobs 4
"""

import json
import sys
import time
from pathlib import Path

from weilan.lab.run_all import run_modules
from weilan.language_ingress.embedding_provider import (
    DEFAULT_EMBEDDING_CACHE_PATH,
    REAL_MODEL_REF,
    default_provider,
)

# Representative embedding-heavy suites: each drives the shared provider, so
# running them concurrently exercises the embedding-cache race the safety claim
# is about. Kept to a subset so the probe (which runs them twice) stays bounded.
PROBE_MODULES = (
    "weilan.lab.arbitration_m2_check",
    "weilan.lab.type_clusters_m3c_check",
    "weilan.lab.recall_m3d_check",
    "weilan.lab.online_type_t1_check",
    "weilan.lab.readout_m5a_check",
)
DEFAULT_JOBS = 4


class ProbeFailure(Exception):
    """Raised when the probe's own safety / teeth checks do not hold."""


def _verdicts(results) -> dict:
    return {module: passed for module, passed, _ in results}


def _wall(results) -> float:
    return sum(elapsed for _module, _passed, elapsed in results)


def _cache_loads_clean() -> bool:
    path = Path(DEFAULT_EMBEDDING_CACHE_PATH)
    if not path.exists():
        return True  # nothing written (e.g. hash-fallback provider) is not corruption
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return False
    return document.get("model_ref") == REAL_MODEL_REF and isinstance(
        document.get("vectors"), dict
    )


def selftest_comparator_has_teeth() -> None:
    matched = {"a": True, "b": True}
    differ = {"a": True, "b": False}
    if matched == differ:
        raise ProbeFailure("verdict comparator is vacuous (mismatch not detected)")


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    jobs = DEFAULT_JOBS
    if "--jobs" in argv:
        index = argv.index("--jobs")
        if index + 1 < len(argv):
            jobs = max(2, int(argv[index + 1]))

    print("== M6a-PARALLEL-RUNNER probe ==")
    provider = default_provider()
    print(f"provider={provider.provider_kind} jobs={jobs} modules={len(PROBE_MODULES)}")

    failures = []

    serial_start = time.time()
    serial = run_modules(PROBE_MODULES, jobs=1)
    serial_wall = time.time() - serial_start
    serial_verdicts = _verdicts(serial)
    print(f"[serial]   wall={serial_wall:.1f}s verdicts={serial_verdicts}")

    parallel_start = time.time()
    parallel = run_modules(PROBE_MODULES, jobs=jobs)
    parallel_wall = time.time() - parallel_start
    parallel_verdicts = _verdicts(parallel)
    print(f"[parallel] wall={parallel_wall:.1f}s verdicts={parallel_verdicts}")

    # Safety: parallel must not change any suite's verdict.
    if serial_verdicts != parallel_verdicts:
        failures.append(
            f"verdicts differ under parallelism: serial={serial_verdicts} "
            f"parallel={parallel_verdicts}"
        )
    all_green = all(serial_verdicts.values()) and all(parallel_verdicts.values())

    # Cache must not be corrupted by concurrent atomic-rename writes.
    cache_ok = _cache_loads_clean()
    if not cache_ok:
        failures.append("embedding cache did not load cleanly after parallel run")

    # The probe must be able to fail.
    try:
        selftest_comparator_has_teeth()
        print("[self-test] comparator_has_teeth: PASS (mismatch detected)")
    except ProbeFailure as exc:
        failures.append(str(exc))
        print(f"[self-test] comparator_has_teeth: FAIL - {exc}")

    speedup = serial_wall / max(1e-9, parallel_wall)
    cpu_serial = _wall(serial)
    report = {
        "jobs": jobs,
        "modules": list(PROBE_MODULES),
        "serial_wall_seconds": round(serial_wall, 3),
        "parallel_wall_seconds": round(parallel_wall, 3),
        "serial_cpu_seconds": round(cpu_serial, 3),
        "speedup": round(speedup, 3),
        "verdicts_match": serial_verdicts == parallel_verdicts,
        "all_green": all_green,
        "cache_loads_clean": cache_ok,
        "serial_verdicts": serial_verdicts,
        "parallel_verdicts": parallel_verdicts,
    }

    out_dir = Path("memory_store")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "parallel_runner_probe.json"
    out_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )

    print()
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    print(f"\nwrote {out_path}")

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print(
        f"RESULT: PASS - parallel verdicts == serial, cache intact, "
        f"speedup={speedup:.2f}x at jobs={jobs}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
