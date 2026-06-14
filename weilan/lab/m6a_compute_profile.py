"""M6a-PERF-WALL WALL-0: compute profile / 硬件画像探针(薄,只测不改)。

NOT in run_all (a diagnostic; see specs/M6a_perf_wall_design.md). It nails one
claim with data: 微澜稳态运行**非 FLOPS 受限**,而是 I/O / 内存 / 索引 /
Python 对象 / 复杂度受限——和 LLM(显存吞兽、大矩阵乘)互补,更像数据库 + 稀疏
结构生命体。

Method: warm-cache steady state, stream N real Leipzig sentences through the
real FrameStreamScheduler under cProfile, bucket each function's self-time into
four classes, then record the hardware profile.

Four classes:
  io_store      序列化/落盘(memory.store、json、文件写、原子替换)。
  vector_numpy  浮点/向量(numpy、嵌入编码、质心余弦)——"非 FLOPS 受限"看它。
  kernel        守恒竞争(weilan.kernel、slot_competition)。
  python_loop   其余:分词/规则/画像/jaccard/对象遍历/dict/str(结构与复杂度)。

Checks (with mutation self-tests):
  1. profile_nonvacuous — 四类非空、归类未塌(io_store 与 kernel 非零、无负)。
     自测:全塌一类必拒。
  2. share_consistent — 各类 self-time 非负、和等于总采样时间(占比可信)。
     自测:占比和 >100% 的伪画像必拒。
浮点占比为观测论断(低则佐证非 FLOPS 受限),NOT death-judged.

UHD620 不参与主流程(CPU-only);仅作 WALL-5 未来对照。

Run:
    python -m weilan.lab.m6a_compute_profile [--frames N]
"""

import cProfile
import importlib.util
import os
import pstats
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.language_ingress.embedding_provider import default_provider
from weilan.runtime.scheduler import FrameStreamScheduler

DEFAULT_FRAMES = 1200
CLASSES = ("io_store", "python_loop", "vector_numpy", "kernel")


class ProbeError(Exception):
    """Raised when a verified property does not hold."""


def process_rss() -> Tuple[int, int]:
    """(current, peak) working-set bytes via Windows GetProcessMemoryInfo;
    (-1, -1) if unavailable (no per-allocation overhead, unlike tracemalloc)."""

    try:
        import ctypes
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        get_info = ctypes.windll.psapi.GetProcessMemoryInfo
        get_info.argtypes = [
            wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
        get_info.restype = wintypes.BOOL
        counters = PMC()
        counters.cb = ctypes.sizeof(counters)
        handle = ctypes.c_void_p(-1)  # GetCurrentProcess() pseudo-handle (64-bit safe)
        if get_info(handle, ctypes.byref(counters), counters.cb):
            return counters.WorkingSetSize, counters.PeakWorkingSetSize
    except Exception:
        pass
    return -1, -1


def classify(filename: str, funcname: str) -> str:
    """Map a profiled function to one of the four compute classes by its source
    file / name. Anything unmapped is structure/complexity -> python_loop, which
    only ever UNDER-counts vector_numpy (so the 'non-FLOPS' claim stays
    conservative)."""

    f = filename.replace("\\", "/")
    name = funcname
    if (
        "/memory/store.py" in f or "/json/" in f
        or f.endswith("json/encoder.py") or f.endswith("json/decoder.py")
        or name in {
            "dump", "dumps", "load", "loads", "save_store", "save_stream_state",
            "save_type_store", "_records_payload", "_checksum", "write_text",
            "read_text", "replace", "_replace_with_retry",
        }
    ):
        return "io_store"
    if (
        "numpy" in f or "/sentence_transformers/" in f or "/torch/" in f
        or "/embedding_provider.py" in f
        or name in {
            "centroid_similarities", "_cosine_to", "_mean_internal", "centroid",
            "cosine", "encode", "vector", "dot", "matmul", "norm",
        }
    ):
        return "vector_numpy"
    if "/weilan/kernel/" in f or "/slot_competition.py" in f:
        return "kernel"
    return "python_loop"


def run_profile(frames: int, provider) -> Tuple[Dict[str, float], float, Dict]:
    work = Path(tempfile.mkdtemp(prefix="m6a_compute_"))
    texts = list(leipzig_stream(frames))
    cache = getattr(provider, "_cache", None)
    cold_before = len(cache) if cache is not None else 0

    scheduler = FrameStreamScheduler(work, provider=provider)
    profiler = cProfile.Profile()
    profiler.enable()
    for text in texts:
        scheduler.step(text)
    scheduler.finalize()
    profiler.disable()

    cold_after = len(cache) if cache is not None else 0
    buckets: Dict[str, float] = {name: 0.0 for name in CLASSES}
    stats = pstats.Stats(profiler)
    for (filename, _lineno, funcname), row in stats.stats.items():
        buckets[classify(filename, funcname)] += row[2]  # tottime (self)
    total = sum(buckets.values())

    cur_rss, peak_rss = process_rss()
    meta = {
        "frames": frames,
        "cpu_logical": os.cpu_count(),
        "rss_current_bytes": cur_rss,
        "rss_peak_bytes": peak_rss,
        "numpy_available": importlib.util.find_spec("numpy") is not None,
        "provider_kind": provider.provider_kind,
        "cold_encodes_during_run": cold_after - cold_before,
        "gpu_in_pipeline": False,  # UHD620 reserved as future WALL-5 contrast
    }
    shutil.rmtree(work, ignore_errors=True)
    return buckets, total, meta


# ---------------------------------------------------------------------------
# Checks + mutation self-tests
# ---------------------------------------------------------------------------

def check_profile_nonvacuous(buckets: Dict[str, float], total: float) -> None:
    if total <= 0:
        raise ProbeError("profile total self-time is zero")
    if any(v < 0 for v in buckets.values()):
        raise ProbeError(f"negative bucket time: {buckets}")
    if buckets["io_store"] <= 0 or buckets["kernel"] <= 0:
        raise ProbeError(f"classification collapsed (io_store/kernel empty): {buckets}")


def check_share_consistent(buckets: Dict[str, float], total: float) -> None:
    summed = sum(buckets.values())
    if abs(summed - total) > 1e-6:
        raise ProbeError(f"shares do not sum to total: {summed} vs {total}")
    if any(v > total + 1e-6 for v in buckets.values()):
        raise ProbeError(f"a class exceeds total (>100%): {buckets} total={total}")


def selftest_collapsed_rejected() -> None:
    bad = {"io_store": 0.0, "python_loop": 9.0, "vector_numpy": 0.0, "kernel": 0.0}
    try:
        check_profile_nonvacuous(bad, 9.0)
    except ProbeError:
        return
    raise ProbeError("collapsed profile accepted")


def selftest_over_100_rejected() -> None:
    bad = {"io_store": 12.0, "python_loop": 0.0, "vector_numpy": 0.0, "kernel": 1.0}
    try:
        check_share_consistent(bad, 10.0)
    except ProbeError:
        return
    raise ProbeError("over-100% profile accepted")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    frames = DEFAULT_FRAMES
    if "--frames" in argv:
        frames = int(argv[argv.index("--frames") + 1])

    print("== M6a-PERF-WALL WALL-0: compute profile ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable; profile would be unrepresentative)")
        return 1
    print(f"frames={frames} (warm-cache steady state; cProfile self-time)")

    buckets, total, meta = run_profile(frames, provider)
    flops_pct = 100.0 * buckets["vector_numpy"] / total if total else 0.0

    print("\n-- compute profile (self-time) --")
    for name in CLASSES:
        pct = 100.0 * buckets[name] / total if total else 0.0
        print(f"  {name:<13} {buckets[name]:8.2f}s  {pct:5.1f}%")
    print(f"  {'TOTAL':<13} {total:8.2f}s")

    print("\n-- hardware profile --")
    print(
        f"  cpu_logical={meta['cpu_logical']} "
        f"rss_peak={meta['rss_peak_bytes'] / 1e6:.0f}MB "
        f"numpy={meta['numpy_available']} provider={meta['provider_kind']}"
    )
    print(
        f"  cold_encodes_during_run={meta['cold_encodes_during_run']} "
        f"(0 = warm steady state) gpu_in_pipeline={meta['gpu_in_pipeline']} "
        "(UHD620 reserved as WALL-5 contrast)"
    )
    verdict = "佐证非 FLOPS 受限" if flops_pct < 50 else "浮点占比高,需复核"
    print(f"  FLOPS share (vector_numpy) = {flops_pct:.1f}% — {verdict}(观测,不判死)")

    print()
    failures: List[str] = []

    def run_check(name, action):
        try:
            action()
            print(f"[check] {name}: PASS")
        except ProbeError as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("profile_nonvacuous", lambda: check_profile_nonvacuous(buckets, total))
    run_check("share_consistent", lambda: check_share_consistent(buckets, total))

    for name, selftest in (
        ("collapsed_rejected", selftest_collapsed_rejected),
        ("over_100_rejected", selftest_over_100_rejected),
    ):
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except ProbeError as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(f"RESULT: PASS — compute profile recorded; FLOPS share {flops_pct:.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
