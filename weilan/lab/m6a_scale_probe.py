"""M6a-SCALE-PROBE-1: the scale-slope hologram (specs/M6a_scale_probe_design.md).

This builds NO organ and changes none. It is a diagnostic, not a gate, and it
is deliberately NOT in weilan.lab.run_all (a 10k point runs for many minutes;
the whole probe is ~half an hour to over an hour on a cold embedding cache).
It straps a four-panel dashboard — TIME + I/O + MEMORY + QUALITY — onto the
existing FrameStreamScheduler and reads the real-corpus slope at 2k / 5k / 10k,
so the data (not a guess) orders M6b's six potential entry tickets.

Method (declared before any run):

  * One continuous 10k life through the SAME scheduler M4c uses. The three
    scale points are cumulative checkpoints of that one life — slice_N is the
    first N sentences of the deterministic [4,15]-char Leipzig stream, so each
    slice is a prefix of the next. Measuring a slope at nested checkpoints of
    one life is cleaner than three independent lives (no per-run variance).
  * Instrumentation is non-invasive: the probe monkeypatches timing/counting
    wrappers around run_slot_competition, run_kernel_step, the provider's
    vector(), build_working_frame and the three save_* functions for the
    duration of the run, then restores them. Organs are never edited.
  * Embedding cold/hot is split by peeking the provider cache before each
    call: a cache miss is a cold encode (the real model runs), a hit is hot.

The four checks, and how each can fail:

  1. dashboard_nonvacuous — at the smallest scale point every axis is present
     and sane (positive bucket time, positive store bytes, positive memory
     RSS sample (or an explicit degradation note), >=1 cluster, a scored floor
     somewhere in the run). Self-test: a zeroed dashboard is
     rejected.
  2. superlinear_detector_has_teeth — the detector flags a known O(n^2) series
     as superlinear and a linear series as linear. Self-test: a blind detector
     (always-linear / always-superlinear) is caught on the series it gets
     wrong.
  3. quality_floor_observed — after living the real stream, the 42-sentence
     controlled exam is replayed and scored at 2k and at the largest scale;
     skipped points are explicit. The largest scale
     must still hold >= 30/36 (exposure must not corrupt judgment). Self-test:
     a tampered score (claiming 29/36 passes) is rejected.
  4. real_zipf_corpus — the slice is verified to be real Leipzig: its first
     1000 sentences are byte-identical to the committed M4c slice (provenance),
     and its token frequencies are Zipf (steep log-log slope, top >> median).
     Self-test: a uniform synthetic slice is rejected.

Run (full 2k/5k/10k, long):

    python -m weilan.lab.m6a_scale_probe

Dev seam (fast machinery smoke over the cached region, all hot embeddings):

    python -m weilan.lab.m6a_scale_probe --smoke
    python -m weilan.lab.m6a_scale_probe --milestones 200,350,500 --bucket 100
"""

import json
import math
import os
import shutil
import sys
import time
import copy
import ctypes
from ctypes import wintypes
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from weilan.language_ingress.embedding_provider import default_provider
from weilan.language_ingress.marker_lexicon import CATEGORIES, is_marker
from weilan.language_ingress.tokenizer import tokenize
from weilan.memory.online_type import OnlineTypeFormer
from weilan.memory.store import DEFAULT_STORE_PATH
from weilan.memory.type_clusters import MIN_OCCURRENCES, TypeOccurrence

PUNCTUATION = CATEGORIES["punctuation"]

# Deterministic slice source (gitignored real corpus; present locally only).
SOURCE_PATH = (
    Path("corpus") / "external" / "zho_news_2007-2009_1M-sentences.txt"
)
COMMITTED_1K_PATH = Path("corpus") / "leipzig_slice_1k_m4c" / "corpus.json"

# Slice rule, reverse-engineered to reproduce the committed 1k slice exactly
# (manifest: "first N sentences whose non-PUNCTUATION char count is in [4,15]";
# scanned_lines 11411 -> taken 1000, matched byte-for-byte): split on
# whitespace, drop pure-punctuation tokens, sum the remaining token lengths.
SLICE_MIN_CHARS = 4
SLICE_MAX_CHARS = 15

DEFAULT_MILESTONES = (2000, 5000, 10000)
DEFAULT_BUCKET = 1000
QUALITY_FLOOR = 30  # out of 36 scoreable controlled items
COLD_REBUILD_SCALES = frozenset({2000, 5000})
# "superlinear" threshold (declared in the spec): a per-1k cost that rises
# monotonically AND whose largest-scale value exceeds the smallest by >1.5x.
SUPERLINEAR_RATIO = 1.5
# Zipf discriminator: a real corpus has a steep log-log frequency slope; a
# uniform synthetic one is ~flat. Boundary picked well inside both regimes.
ZIPF_SLOPE_CEILING = -0.6
# Externalization (ticket 6) is structural: texts/token_layers/recurrence all
# live in RAM. Flag it when the per-sentence footprint extrapolated to 10^6
# exceeds this budget (a single commodity box can't hold it).
RAM_BUDGET_10E6_BYTES = 2 * 1024 ** 3  # 2 GiB


class ProbeError(Exception):
    """A measured property the probe asserts does not hold."""


# ---------------------------------------------------------------------------
# Process memory sampling
# ---------------------------------------------------------------------------

def process_rss_sample() -> Tuple[Optional[int], Optional[int], Optional[str]]:
    """Return (current RSS, peak RSS, degradation reason).

    The probe used to rely on a Python-allocation sampler, which observes
    interpreter allocations and perturbs long runs. RSS is sampled through the OS instead. On Windows this
    uses GetProcessMemoryInfo; portable fallbacks are best-effort and may only
    expose a peak value.
    """

    if sys.platform == "win32":
        try:
            class ProcessMemoryCounters(ctypes.Structure):
                _fields_ = [
                    ("cb", wintypes.DWORD),
                    ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            psapi = ctypes.WinDLL("psapi", use_last_error=True)
            kernel32.GetCurrentProcess.argtypes = []
            kernel32.GetCurrentProcess.restype = wintypes.HANDLE
            psapi.GetProcessMemoryInfo.argtypes = [
                wintypes.HANDLE,
                ctypes.POINTER(ProcessMemoryCounters),
                wintypes.DWORD,
            ]
            psapi.GetProcessMemoryInfo.restype = wintypes.BOOL

            counters = ProcessMemoryCounters()
            counters.cb = ctypes.sizeof(ProcessMemoryCounters)
            handle = kernel32.GetCurrentProcess()
            ok = psapi.GetProcessMemoryInfo(
                handle, ctypes.byref(counters), counters.cb
            )
            if ok:
                return (
                    int(counters.WorkingSetSize),
                    int(counters.PeakWorkingSetSize),
                    None,
                )
            return (
                None,
                None,
                f"GetProcessMemoryInfo returned false: {ctypes.get_last_error()}",
            )
        except Exception as exc:
            return None, None, f"GetProcessMemoryInfo failed: {exc}"

    try:
        statm = Path("/proc/self/statm")
        if statm.exists():
            parts = statm.read_text(encoding="ascii").split()
            rss_pages = int(parts[1])
            return rss_pages * os.sysconf("SC_PAGE_SIZE"), None, None
    except Exception:
        pass

    try:
        import resource

        peak = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        if sys.platform != "darwin":
            peak *= 1024
        return None, peak, "current RSS unavailable; only ru_maxrss peak available"
    except Exception as exc:
        return None, None, f"RSS unavailable: {exc}"


def estimate_history_bytes(scheduler) -> int:
    """Cheap fallback for stream-history growth when RSS is unavailable."""

    text_bytes = sum(len(text.encode("utf-8")) for text in scheduler.texts)
    token_bytes = sum(
        len(token.encode("utf-8"))
        for layer in scheduler.token_layers
        for token in layer
    )
    ref_bytes = sum(
        len(str(key).encode("utf-8"))
        + sum(len(str(ref).encode("utf-8")) for ref in refs)
        for key, refs in scheduler.recurrence_refs.items()
    )
    type_bytes = sum(
        len(record.type_id.encode("utf-8"))
        + len(record.surface.encode("utf-8"))
        + sum(len(ref.encode("utf-8")) for ref in record.member_refs)
        for record in scheduler.type_records
    )
    return text_bytes + token_bytes + ref_bytes + type_bytes


# ---------------------------------------------------------------------------
# Deterministic Leipzig slicing
# ---------------------------------------------------------------------------

def nonpunct_token_chars(text: str) -> int:
    """Char count over whitespace-split tokens, dropping pure-punct tokens."""

    return sum(len(tok) for tok in text.split() if tok not in PUNCTUATION)


def leipzig_stream(limit: int):
    """Yield the first ``limit`` qualifying sentences in original source order."""

    taken = 0
    with SOURCE_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if "\t" not in line:
                continue
            _ident, text = line.split("\t", 1)
            if SLICE_MIN_CHARS <= nonpunct_token_chars(text) <= SLICE_MAX_CHARS:
                yield text
                taken += 1
                if taken >= limit:
                    return


def committed_1k_texts() -> Tuple[str, ...]:
    payload = json.loads(COMMITTED_1K_PATH.read_text(encoding="utf-8"))
    return tuple(row["text"] for row in payload["items"])


# ---------------------------------------------------------------------------
# Meters: named cumulative timers/counters with embed-exclusive phases
# ---------------------------------------------------------------------------

class Meters:
    """Cumulative wall-time timers and counters, snapshot per 1k bucket."""

    PHASES = ("kernel_competition", "online", "recall", "store")

    def __init__(self) -> None:
        self.timers: Dict[str, float] = {}
        self.counts: Dict[str, int] = {}
        # When paused, all recording is a no-op — milestone capture does heavy
        # internal work (cold rebuild, floor scoring, order proxy) that runs
        # through the same wrapped functions and must NOT pollute the stream's
        # cumulative meters.
        self.paused = False

    def add(self, name: str, seconds: float) -> None:
        if self.paused:
            return
        self.timers[name] = self.timers.get(name, 0.0) + seconds

    def bump(self, name: str, by: int = 1) -> None:
        if self.paused:
            return
        self.counts[name] = self.counts.get(name, 0) + by

    def embed_total(self) -> float:
        return self.timers.get("embed_cold", 0.0) + self.timers.get("embed_hot", 0.0)

    @contextmanager
    def phase(self, name: str):
        """Time a phase, subtracting any embedding done inside it so phase
        buckets and embedding stay non-overlapping (sum to wall + residual)."""

        embed_before = self.embed_total()
        started = time.perf_counter()
        try:
            yield
        finally:
            wall = time.perf_counter() - started
            embed_inside = self.embed_total() - embed_before
            self.add(name, wall - embed_inside)

    def snapshot(self) -> Dict[str, float]:
        snap = {f"t:{k}": v for k, v in self.timers.items()}
        snap.update({f"n:{k}": float(v) for k, v in self.counts.items()})
        return snap


# ---------------------------------------------------------------------------
# Non-invasive instrumentation (monkeypatch within a context manager)
# ---------------------------------------------------------------------------

@contextmanager
def instrument(meters: Meters, provider):
    """Wrap timing around the organ's call sites for the run, then restore.

    The organs themselves are never edited; this only swaps module/instance
    attributes the scheduler resolves through, and puts them all back.
    """

    import weilan.runtime.scheduler as sched_mod
    import weilan.semantic_competition.slot_competition as slot_mod

    cache = getattr(provider, "_cache", {})
    saved: List[Tuple[object, str, object]] = []

    def save_and_set(target, attr, value):
        saved.append((target, attr, getattr(target, attr)))
        setattr(target, attr, value)

    # --- embedding cold/hot (peek cache before the call) ---
    orig_vector = provider.vector

    def timed_vector(text: str):
        hot = text in cache
        started = time.perf_counter()
        result = orig_vector(text)
        elapsed = time.perf_counter() - started
        if hot:
            meters.add("embed_hot", elapsed)
            meters.bump("embed_hot")
        else:
            meters.add("embed_cold", elapsed)
            meters.bump("embed_cold")
        return result

    provider.vector = timed_vector  # instance attr shadows the method

    # --- kernel competition (one call per slot) + kernel steps ---
    orig_slot = sched_mod.run_slot_competition

    def timed_slot(*args, **kwargs):
        meters.bump("slot")
        with meters.phase("kernel_competition"):
            return orig_slot(*args, **kwargs)

    save_and_set(sched_mod, "run_slot_competition", timed_slot)

    orig_step = slot_mod.run_kernel_step

    def timed_step(*args, **kwargs):
        meters.bump("kernel_step")
        started = time.perf_counter()
        result = orig_step(*args, **kwargs)
        meters.add("kernel_step", time.perf_counter() - started)
        return result

    save_and_set(slot_mod, "run_kernel_step", timed_step)

    # --- recall working-frame path (embedding subtracted) ---
    orig_frame = sched_mod.build_working_frame

    def timed_frame(*args, **kwargs):
        with meters.phase("recall"):
            return orig_frame(*args, **kwargs)

    save_and_set(sched_mod, "build_working_frame", timed_frame)

    # --- store / checkpoint writes ---
    for name in ("save_store", "save_stream_state", "save_type_store"):
        orig_save = getattr(sched_mod, name)

        def make(orig_save):
            def timed_save(*args, **kwargs):
                with meters.phase("store"):
                    return orig_save(*args, **kwargs)
            return timed_save

        save_and_set(sched_mod, name, make(orig_save))

    try:
        yield
    finally:
        provider.vector = orig_vector
        for target, attr, value in reversed(saved):
            setattr(target, attr, value)


def wrap_online_ingest(scheduler, meters: Meters) -> None:
    """Time the scheduler's per-frame online type ingest (embed subtracted).

    Instance-level wrap: the scheduler calls ``self._ingest_online`` which
    resolves to this instance attribute. Embedding inside is subtracted by the
    phase context, so this bucket is pure clustering compute."""

    original = scheduler._ingest_online

    def timed(*args, **kwargs):
        with meters.phase("online"):
            return original(*args, **kwargs)

    scheduler._ingest_online = timed


# ---------------------------------------------------------------------------
# Superlinear detector (declared before the run; has teeth)
# ---------------------------------------------------------------------------

def per_thousand_costs(series: Sequence[Tuple[int, float]]) -> List[float]:
    """Normalize cumulative totals to cost-per-1k-sentences."""

    return [total / (scale / 1000.0) for scale, total in series]


def _monotone_nondecreasing(values: Sequence[float]) -> bool:
    return all(b >= a - 1e-12 for a, b in zip(values, values[1:]))


def classify_per_thousand(series: Sequence[Tuple[int, float]]) -> str:
    """Classify a work-scaling total (kernel/online/recall/embed): healthy =
    flat per-1k. Rising per-1k beyond 1.5x with monotonicity = superlinear."""

    costs = per_thousand_costs(series)
    if len(costs) < 2 or costs[0] <= 0:
        return "indeterminate"
    blown = costs[-1] > costs[0] * SUPERLINEAR_RATIO
    if _monotone_nondecreasing(costs) and blown:
        return "superlinear"
    if costs[-1] < costs[0] / SUPERLINEAR_RATIO:
        return "sublinear"
    return "linear"


def classify_raw(series: Sequence[Tuple[int, float]]) -> str:
    """Classify a per-operation cost that SHOULD be O(1) (single checkpoint
    write time, store file bytes, per-sentence memory): rising beyond 1.5x
    with monotonicity = superlinear (the rewrite-everything / unbounded
    disease)."""

    values = [v for _scale, v in series]
    if len(values) < 2 or values[0] <= 0:
        return "indeterminate"
    blown = values[-1] > values[0] * SUPERLINEAR_RATIO
    if _monotone_nondecreasing(values) and blown:
        return "superlinear"
    if values[-1] < values[0] / SUPERLINEAR_RATIO:
        return "sublinear"
    return "linear"


# ---------------------------------------------------------------------------
# Zipf check
# ---------------------------------------------------------------------------

def token_frequencies(texts: Sequence[str]) -> Dict[str, int]:
    freq: Dict[str, int] = {}
    for text in texts:
        for tok in text.split():
            if tok in PUNCTUATION:
                continue
            freq[tok] = freq.get(tok, 0) + 1
    return freq


def zipf_loglog_slope(freq: Dict[str, int], top: int = 1000) -> float:
    """Least-squares slope of log(rank) vs log(freq) over the top surfaces."""

    ranked = sorted(freq.values(), reverse=True)[:top]
    if len(ranked) < 5:
        return 0.0
    xs = [math.log(i + 1) for i in range(len(ranked))]
    ys = [math.log(c) for c in ranked]
    n = len(xs)
    sx, sy = sum(xs), sum(ys)
    sxx = sum(x * x for x in xs)
    sxy = sum(x * y for x, y in zip(xs, ys))
    denom = n * sxx - sx * sx
    return (n * sxy - sx * sy) / denom if denom else 0.0


def is_real_zipf(texts: Sequence[str]) -> Tuple[bool, float, float]:
    """A real corpus: steep log-log slope and top frequency >> median."""

    freq = token_frequencies(texts)
    slope = zipf_loglog_slope(freq)
    counts = sorted(freq.values(), reverse=True)
    median = counts[len(counts) // 2] if counts else 1
    top_over_median = (counts[0] / median) if counts and median else 0.0
    real = slope <= ZIPF_SLOPE_CEILING and top_over_median >= 5.0
    return real, slope, top_over_median


def uniform_synthetic_slice(n: int) -> Tuple[str, ...]:
    """A flat (non-Zipf) corpus: every surface appears about equally often."""

    vocab = [f"w{i}" for i in range(n)]
    return tuple(f"{vocab[i]} {vocab[(i + 1) % n]} {vocab[(i + 2) % n]}" for i in range(n))


# ---------------------------------------------------------------------------
# Quality floor (42 controlled exam items, reusing M4c / eval scoring)
# ---------------------------------------------------------------------------

def score_replay_floor(scheduler) -> Tuple[int, int]:
    """Stream the 42 controlled items twice through ``scheduler`` (a throwaway
    snapshot) and score the second (replay) pass — M4c's verdict-1 method."""

    from weilan.lab.eval_20_8d import evaluate_item, load_items, winners_of

    items = load_items()
    for item in items:  # cold pass: let the exam's own evidence arrive
        scheduler.step(item.text)
    correct = scoreable = 0
    for item in items:  # replay pass: the scored one
        result = scheduler.step(item.text)
        verdict = evaluate_item(item, winners_of(result.slot_results))
        if verdict.scoreable:
            scoreable += 1
            correct += 1 if verdict.correct else 0
    return correct, scoreable


def refresh_type_snapshot_no_disk(scheduler) -> None:
    """Refresh a throwaway scheduler's type snapshot without writing files."""

    records = scheduler._online.records()
    by_surface: Dict[str, List[TypeOccurrence]] = {}
    for surface in sorted(scheduler._online.clusters):
        for cluster in scheduler._online.clusters[surface]:
            for ref, ctx in zip(cluster.member_refs, cluster.member_contexts):
                index = int(ref.split(":")[1][1:])
                by_surface.setdefault(surface, []).append(
                    TypeOccurrence(
                        occurrence_ref=ref,
                        surface=surface,
                        sentence_index=index,
                        sentence_text=scheduler.texts[index],
                        context_tokens=ctx,
                    )
                )
    scheduler.type_records = records
    scheduler.member_occurrences = {
        occurrence.occurrence_ref: occurrence
        for members in by_surface.values()
        for occurrence in members
    }


def clone_scheduler_for_floor(scheduler):
    """Clone scheduler state for floor replay without cold rebuild or disk I/O."""

    clone = object.__new__(type(scheduler))
    clone.store_dir = scheduler.store_dir
    clone._provider = scheduler.provider()
    clone.recall_supports_enabled = scheduler.recall_supports_enabled
    clone.cursor = scheduler.cursor
    clone.texts = list(scheduler.texts)
    clone.token_layers = list(scheduler.token_layers)
    clone.recurrence_refs = {
        key: set(refs) for key, refs in scheduler.recurrence_refs.items()
    }
    clone.records = dict(scheduler.records)
    clone.type_records = tuple(scheduler.type_records)
    clone.member_occurrences = dict(scheduler.member_occurrences)
    clone._occurrence = dict(scheduler._occurrence)
    clone._after_predicative = dict(scheduler._after_predicative)
    clone._after_nominal = dict(scheduler._after_nominal)
    clone._profiles = dict(scheduler._profiles)

    online = scheduler._online
    clone._online = OnlineTypeFormer(
        provider=clone.provider(),
        threshold=online.threshold,
        min_occurrences=online.min_occurrences,
        use_numpy=online.use_numpy,
        clusters=copy.deepcopy(online.clusters),
        _pending=copy.deepcopy(online._pending),
        _seen=dict(online._seen),
    )
    clone._persist = lambda: None
    clone.recluster = lambda: refresh_type_snapshot_no_disk(clone)
    return clone


# ---------------------------------------------------------------------------
# Order-sensitivity proxy (reuses ORDER-AUDIT-1's clustering comparison)
# ---------------------------------------------------------------------------

def order_divergence(occurrences: Sequence[TypeOccurrence], provider, seeds=(1, 2, 3)) -> float:
    """Cluster one surface's occurrences in natural vs shuffled orders; return
    the mean fraction of clusters that differ (as text-sets). This is the
    ORDER-AUDIT-1 'compare clusterings across orders' core, applied to real
    unlabeled data where 'clear sense' labels do not exist."""

    import random

    def cluster_sets(seq):
        former = OnlineTypeFormer(provider)
        former.ingest_all(seq)
        surface = seq[0].surface
        return frozenset(
            frozenset(c.member_refs) for c in former.clusters.get(surface, [])
        )

    natural = cluster_sets(list(occurrences))
    if not natural:
        return 0.0
    diffs = []
    for seed in seeds:
        shuffled = list(occurrences)
        random.Random(seed).shuffle(shuffled)
        shaken = cluster_sets(shuffled)
        union = natural | shaken
        diffs.append(len(union - (natural & shaken)) / len(union) if union else 0.0)
    return sum(diffs) / len(diffs)


# ---------------------------------------------------------------------------
# Milestone capture
# ---------------------------------------------------------------------------

def store_bytes(work_dir: Path) -> Dict[str, int]:
    from weilan.runtime.scheduler import (
        SEMANTIC_STORE_NAME,
        STREAM_STATE_NAME,
        TYPE_STORE_NAME,
    )

    out = {}
    for name in (SEMANTIC_STORE_NAME, TYPE_STORE_NAME, STREAM_STATE_NAME):
        path = work_dir / name
        out[name] = path.stat().st_size if path.exists() else 0
    return out


def growth_metrics(scheduler) -> Dict[str, int]:
    refs = scheduler.recurrence_refs
    ref_lens = [len(v) for v in refs.values()] or [0]
    occ_count = sum(r.member_count for r in scheduler.type_records)
    return {
        "texts": len(scheduler.texts),
        "token_layer_tokens": sum(len(layer) for layer in scheduler.token_layers),
        "recurrence_keys": len(refs),
        "recurrence_refs_total": sum(ref_lens),
        "recurrence_max_refset": max(ref_lens),
        "type_records": len(scheduler.type_records),
        "occurrences": occ_count,
    }


def high_frequency_clusters(scheduler, occ_floor: int = 20) -> Dict[str, int]:
    """Cluster counts for high-frequency surfaces (the convergence axis)."""

    by_surface: Dict[str, int] = {}
    for record in scheduler.type_records:
        by_surface[record.surface] = by_surface.get(record.surface, 0) + 1
    members: Dict[str, int] = {}
    for record in scheduler.type_records:
        members[record.surface] = members.get(record.surface, 0) + record.member_count
    high = {s: c for s, c in by_surface.items() if members.get(s, 0) >= occ_floor}
    return {
        "total_clusters": len(scheduler.type_records),
        "total_surfaces": len(by_surface),
        "high_freq_surfaces": len(high),
        "high_freq_clusters": sum(high.values()),
    }


def top_surface_occurrences(scheduler, cap: int = 200):
    """The single highest-frequency content surface's first ``cap`` occurrences
    (rebuilt from persisted texts) — the order-sensitivity proxy's sample."""

    counts: Dict[str, int] = {}
    for layer in scheduler.token_layers:
        for surface in set(layer):
            if is_marker(surface):
                continue
            counts[surface] = counts.get(surface, 0) + 1
    if not counts:
        return ()
    top = max(counts, key=lambda s: counts[s])
    occs = []
    for index, (text, layer) in enumerate(zip(scheduler.texts, scheduler.token_layers)):
        if top in layer:
            context = tuple(t for t in layer if t != top and not is_marker(t))
            occs.append(
                TypeOccurrence(
                    occurrence_ref=f"occ:s{index:02d}:{top}",
                    surface=top,
                    sentence_index=index,
                    sentence_text=text,
                    context_tokens=context,
                )
            )
            if len(occs) >= cap:
                break
    return tuple(occs)


def floor_scales_for(milestones: Sequence[int]) -> frozenset:
    """Score floor at 2k when present and at the largest requested scale."""

    largest = max(milestones)
    scales = {largest}
    if 2000 in milestones:
        scales.add(2000)
    return frozenset(scales)


def capture_milestone(
    scale: int,
    scheduler,
    work_dir: Path,
    provider,
    meters: Meters,
    floor_scales: Sequence[int],
    rss_baseline_bytes: Optional[int],
) -> Dict:
    """Point-in-time I/O + memory + quality snapshot at one scale point.

    The cumulative meters and memory reading are taken FIRST, before any
    capture-internal work; then the meters are paused so cold rebuild, floor
    scoring and order proxy do not pollute the ongoing stream's measurements."""

    # --- clean reads, before capture allocates or recomputes anything ---
    rss, rss_peak, rss_reason = process_rss_sample()
    rss_bytes_per_sentence = round(rss / scale, 1) if rss is not None else None
    rss_growth_bytes = (
        max(0, rss - rss_baseline_bytes)
        if rss is not None and rss_baseline_bytes is not None
        else None
    )
    rss_growth_bytes_per_sentence = (
        round(rss_growth_bytes / scale, 1) if rss_growth_bytes is not None else None
    )
    time_cumulative = {
        "kernel_competition_s": round(meters.timers.get("kernel_competition", 0.0), 2),
        "online_s": round(meters.timers.get("online", 0.0), 2),
        "recall_s": round(meters.timers.get("recall", 0.0), 2),
        "store_s": round(meters.timers.get("store", 0.0), 2),
        "embed_cold_s": round(meters.timers.get("embed_cold", 0.0), 2),
        "embed_hot_s": round(meters.timers.get("embed_hot", 0.0), 2),
        "embed_cold_n": meters.counts.get("embed_cold", 0),
        "embed_hot_n": meters.counts.get("embed_hot", 0),
        "slots": meters.counts.get("slot", 0),
        "kernel_steps": meters.counts.get("kernel_step", 0),
        "kernel_step_total_s": round(meters.timers.get("kernel_step", 0.0), 2),
        "avg_slots_per_sentence": round(meters.counts.get("slot", 0) / scale, 3),
        "avg_kernel_steps_per_sentence": round(
            meters.counts.get("kernel_step", 0) / scale, 3
        ),
        "run_kernel_step_avg_ms": round(
            1000.0 * meters.timers.get("kernel_step", 0.0)
            / max(1, meters.counts.get("kernel_step", 0)),
            3,
        ),
    }

    meters.paused = True
    try:
        # Ensure all three stores + type_records reflect the current life.
        scheduler.flush()
        scheduler.recluster()
        history_bytes = estimate_history_bytes(scheduler)
        history_bytes_per_sentence = round(history_bytes / scale, 1)
        growth = growth_metrics(scheduler)
        quality = high_frequency_clusters(scheduler)

        # I/O: single checkpoint write time (one explicit flush) + recluster.
        write_started = time.perf_counter()
        scheduler.flush()
        single_write_seconds = time.perf_counter() - write_started
        recluster_started = time.perf_counter()
        scheduler.recluster()
        recluster_seconds = time.perf_counter() - recluster_started
        files = store_bytes(work_dir)

        # Cold rebuild is intentionally sampled only at 2k/5k. At 10k it repeats
        # the online/store slope at high cost, so the probe records an explicit
        # skip instead of spending another long rebuilt life.
        cold_rebuild_seconds = None
        cold_rebuild_skipped = True
        cold_rebuild_skip_reason = (
            "cold rebuild measured only at 2k/5k; other milestones skip by design"
        )
        if scale in COLD_REBUILD_SCALES:
            from weilan.runtime.scheduler import FrameStreamScheduler

            snap_dir = work_dir.parent / f"m6a_snap_{scale}"
            shutil.rmtree(snap_dir, ignore_errors=True)
            shutil.copytree(work_dir, snap_dir)
            try:
                rebuild_started = time.perf_counter()
                FrameStreamScheduler(snap_dir, provider=provider)
                cold_rebuild_seconds = time.perf_counter() - rebuild_started
                cold_rebuild_skipped = False
                cold_rebuild_skip_reason = None
            finally:
                shutil.rmtree(snap_dir, ignore_errors=True)
        elif scale >= 10000:
            cold_rebuild_skip_reason = (
                "10k cold rebuild repeats online/store slope and is too costly"
            )

        # Quality floor uses an in-memory clone of the current scheduler state:
        # no cold rebuild, no persistent writes, and no contamination of the
        # main continuous life. It is scored at 2k and the largest milestone.
        floor_correct = floor_scoreable = None
        floor_seconds = None
        floor_skipped = True
        floor_skip_reason = (
            "floor scored only at 2k and the largest milestone to reduce replay cost"
        )
        if scale in floor_scales:
            floor_started = time.perf_counter()
            floor_correct, floor_scoreable = score_replay_floor(
                clone_scheduler_for_floor(scheduler)
            )
            floor_seconds = time.perf_counter() - floor_started
            floor_skipped = False
            floor_skip_reason = None

        # Order-sensitivity proxy on the top high-freq surface (bounded sample).
        occs = top_surface_occurrences(scheduler)
        divergence = (
            order_divergence(occs, provider) if len(occs) >= MIN_OCCURRENCES else 0.0
        )
        top_surface = occs[0].surface if occs else None
    finally:
        meters.paused = False

    bytes_per_sentence = (
        rss_growth_bytes_per_sentence
        if rss_growth_bytes_per_sentence is not None
        else history_bytes_per_sentence
    )
    bytes_per_sentence_source = (
        "rss_growth"
        if rss_growth_bytes_per_sentence is not None
        else "history_estimate_rss_unavailable"
    )
    return {
        "scale": scale,
        "io": {
            "files": files,
            "single_checkpoint_write_seconds": round(single_write_seconds, 4),
            "recluster_seconds": round(recluster_seconds, 4),
            "cold_rebuild_seconds": (
                round(cold_rebuild_seconds, 4)
                if cold_rebuild_seconds is not None
                else None
            ),
            "cold_rebuild_skipped": cold_rebuild_skipped,
            "cold_rebuild_skip_reason": cold_rebuild_skip_reason,
        },
        "memory": {
            "rss_bytes": rss,
            "rss_peak_bytes": rss_peak,
            "rss_bytes_per_sentence": rss_bytes_per_sentence,
            "rss_growth_bytes": rss_growth_bytes,
            "rss_growth_bytes_per_sentence": rss_growth_bytes_per_sentence,
            "history_estimated_bytes": history_bytes,
            "history_bytes_per_sentence": history_bytes_per_sentence,
            "bytes_per_sentence": bytes_per_sentence,
            "bytes_per_sentence_source": bytes_per_sentence_source,
            "memory_degraded": rss is None,
            "memory_degradation_reason": rss_reason,
        },
        "growth": growth,
        "quality": {
            **quality,
            "clusters_per_1k": round(quality["total_clusters"] / (scale / 1000.0), 2),
            "floor": (
                f"{floor_correct}/{floor_scoreable}"
                if not floor_skipped
                else "skip_by_design"
            ),
            "floor_correct": floor_correct,
            "floor_scoreable": floor_scoreable,
            "floor_seconds": round(floor_seconds, 4) if floor_seconds else None,
            "floor_skipped": floor_skipped,
            "floor_skip_reason": floor_skip_reason,
            "order_proxy_surface": top_surface,
            "order_proxy_divergence": round(divergence, 4),
        },
        "time_cumulative": time_cumulative,
    }


# ---------------------------------------------------------------------------
# The run
# ---------------------------------------------------------------------------

def seed_meters_from_point(meters: Meters, point: Dict) -> None:
    """Restore cumulative meters from the latest partial milestone."""

    tc = point.get("time_cumulative", {})
    meters.timers.update(
        {
            "kernel_competition": float(tc.get("kernel_competition_s", 0.0)),
            "online": float(tc.get("online_s", 0.0)),
            "recall": float(tc.get("recall_s", 0.0)),
            "store": float(tc.get("store_s", 0.0)),
            "embed_cold": float(tc.get("embed_cold_s", 0.0)),
            "embed_hot": float(tc.get("embed_hot_s", 0.0)),
            "kernel_step": float(tc.get("kernel_step_total_s", 0.0)),
        }
    )
    meters.counts.update(
        {
            "embed_cold": int(tc.get("embed_cold_n", 0)),
            "embed_hot": int(tc.get("embed_hot_n", 0)),
            "slot": int(tc.get("slots", 0)),
            "kernel_step": int(tc.get("kernel_steps", 0)),
        }
    )


def load_resume_payload(checkpoint_path: Optional[Path]) -> Dict:
    if checkpoint_path is None or not checkpoint_path.exists():
        raise ProbeError(
            "--resume needs memory_store/m6a_scale_probe.json plus the work store; "
            "JSON alone cannot recreate the scheduler life"
        )
    payload = json.loads(checkpoint_path.read_text(encoding="utf-8"))
    if payload.get("version") != "m6a_scale_probe.partial":
        raise ProbeError(
            "--resume only accepts a partial m6a_scale_probe checkpoint; "
            "use a fresh run for completed artifacts"
        )
    return payload


def run_probe(
    milestones: Tuple[int, ...], bucket: int, provider,
    checkpoint_path: Optional[Path] = None,
    resume: bool = False,
) -> Dict:
    from weilan.runtime.scheduler import FrameStreamScheduler, STREAM_STATE_NAME

    work_dir = DEFAULT_STORE_PATH.parent / "m6a_scale_probe_work"
    resume_payload: Dict = {}
    if resume:
        resume_payload = load_resume_payload(checkpoint_path)
        if not (work_dir / STREAM_STATE_NAME).exists():
            raise ProbeError(
                "--resume found partial JSON but no persisted work store; "
                "fallback is an engineering rerun such as "
                "--milestones 5000,10000 with a warm embedding cache, not a strict "
                "single-life slope"
            )
    else:
        shutil.rmtree(work_dir, ignore_errors=True)
        work_dir.mkdir(parents=True, exist_ok=True)

    meters = Meters()
    scheduler = FrameStreamScheduler(work_dir, provider=provider)
    wrap_online_ingest(scheduler, meters)

    largest = max(milestones)
    floor_scales = floor_scales_for(milestones)
    buckets: List[Dict] = list(resume_payload.get("buckets", []))
    milestone_rows: List[Dict] = list(resume_payload.get("points", []))
    completed_scales = {int(point["scale"]) for point in milestone_rows}
    if milestone_rows:
        seed_meters_from_point(meters, milestone_rows[-1])
    start_index = scheduler.cursor if resume else 0
    if resume and start_index <= 0:
        raise ProbeError("--resume work store has no streamed frames to continue")
    if resume and not completed_scales:
        raise ProbeError("--resume partial JSON has no completed milestone to continue from")
    if resume and completed_scales and start_index != max(completed_scales):
        raise ProbeError(
            f"--resume work store cursor {start_index} does not equal latest "
            f"completed milestone {max(completed_scales)}; strict metered resume "
            "is unsupported from a between-milestone cursor"
        )
    if start_index > largest:
        raise ProbeError(
            f"--resume work store cursor {start_index} already exceeds requested "
            f"largest milestone {largest}"
        )
    prev_snapshot = meters.snapshot()
    prev_wall = time.perf_counter()
    streamed_texts: List[str] = list(scheduler.texts) if resume else []

    rss_baseline_bytes = process_rss_sample()[0]
    started = time.perf_counter()
    elapsed_offset = float(resume_payload.get("elapsed_so_far_s", 0.0)) if resume else 0.0
    with instrument(meters, provider):
        for index, text in enumerate(leipzig_stream(largest)):
            if index < start_index:
                if index < len(streamed_texts) and streamed_texts[index] != text:
                    raise ProbeError(
                        f"--resume stream prefix mismatch at sentence {index + 1}"
                    )
                continue
            streamed_texts.append(text)
            scheduler.step(text)
            done = index + 1

            if done % bucket == 0:
                now = time.perf_counter()
                snap = meters.snapshot()
                row = {"upto": done, "wall_s": round(now - prev_wall, 2)}
                for key in (
                    "t:kernel_competition", "t:online", "t:recall", "t:store",
                    "t:embed_cold", "t:embed_hot",
                ):
                    row[key[2:]] = round(snap.get(key, 0.0) - prev_snapshot.get(key, 0.0), 2)
                buckets.append(row)
                prev_snapshot = snap
                prev_wall = now

            if done in milestones:
                if done not in completed_scales:
                    milestone_rows.append(
                        capture_milestone(
                            done,
                            scheduler,
                            work_dir,
                            provider,
                            meters,
                            floor_scales,
                            rss_baseline_bytes,
                        )
                    )
                    completed_scales.add(done)
                # Capture (cold rebuild, floor, order proxy) is NOT stream work:
                # reset the bucket clock so its wall time is not charged to the
                # next stream bucket. Milestones land on bucket boundaries, so
                # the just-finished bucket already recorded the pre-milestone
                # stream cleanly.
                prev_wall = time.perf_counter()
                # Incremental checkpoint: a long run that dies late still
                # leaves the milestones reached so far on disk.
                if checkpoint_path is not None:
                    checkpoint_path.write_text(
                        json.dumps(
                            {
                                "version": "m6a_scale_probe.partial",
                                "milestones": list(milestones),
                                "bucket": bucket,
                                "buckets": buckets,
                                "points": milestone_rows,
                                "resume": {
                                    "supported": True,
                                    "resumed": resume,
                                    "start_cursor": start_index,
                                    "work_dir": str(work_dir),
                                },
                                "elapsed_so_far_s": round(
                                    elapsed_offset + time.perf_counter() - started, 1
                                ),
                            },
                            ensure_ascii=False,
                            indent=1,
                        ),
                        encoding="utf-8",
                    )
    total_seconds = elapsed_offset + time.perf_counter() - started
    scheduler.finalize()

    result = {
        "version": "m6a_scale_probe.v1",
        "milestones": list(milestones),
        "bucket": bucket,
        "total_seconds": round(total_seconds, 1),
        "buckets": buckets,
        "points": milestone_rows,
        "resume": {
            "resumed": resume,
            "start_cursor": start_index,
            "note": (
                "resumed from persisted scheduler work store"
                if resume
                else "fresh continuous scheduler life"
            ),
        },
        "zipf": None,
        "tickets": None,
    }
    real, slope, top_over_median = is_real_zipf(streamed_texts)
    # Provenance: the deterministic slices are nested prefixes, so the streamed
    # prefix must equal the committed M4c slice over their overlap (the full
    # run covers all 1000; a short smoke run covers its prefix).
    committed = committed_1k_texts()
    overlap = min(len(streamed_texts), len(committed))
    result["zipf"] = {
        "real": real,
        "loglog_slope": round(slope, 4),
        "top_over_median": round(top_over_median, 2),
        "committed_prefix_len": overlap,
        "committed_prefix_matches": list(streamed_texts[:overlap])
        == list(committed[:overlap]),
    }
    result["tickets"] = decide_tickets(result)
    shutil.rmtree(work_dir, ignore_errors=True)
    return result


def _series(points: List[Dict], path: Tuple[str, ...]) -> List[Tuple[int, float]]:
    out = []
    for point in points:
        node = point
        for key in path:
            node = node[key]
        out.append((point["scale"], float(node)))
    return out


def decide_tickets(result: Dict) -> Dict:
    """Six-ticket trigger verdicts from the measured slopes (the probe's job:
    order M6b, not build). Each verdict carries the series it fired on."""

    points = result["points"]
    verdicts: Dict[str, Dict] = {}

    def record(ticket: str, fired: bool, basis: str, series, classification: str):
        verdicts[ticket] = {
            "fired": fired,
            "classification": classification,
            "basis": basis,
            "series": [[s, round(v, 4)] for s, v in series],
        }

    # Ticket 5 — incremental persistence: single checkpoint write rewrites the
    # whole store, so single-write time and store bytes grow with N.
    write_series = _series(points, ("io", "single_checkpoint_write_seconds"))
    total_bytes = [
        (p["scale"], float(sum(p["io"]["files"].values()))) for p in points
    ]
    write_class = classify_raw(write_series)
    bytes_class = classify_raw(total_bytes)
    record(
        "incremental_persistence",
        write_class == "superlinear" or bytes_class == "superlinear",
        "single checkpoint write time and total store bytes per checkpoint "
        f"(write={write_class}, bytes={bytes_class})",
        write_series,
        write_class,
    )

    # Ticket 6 — stream history externalization: texts/token_layers/recurrence
    # are all held in RAM; extrapolate the per-sentence footprint to 10^6.
    mem_series = _series(points, ("memory", "bytes_per_sentence"))
    largest = points[-1]
    per_sentence = largest["memory"]["bytes_per_sentence"]
    projected_10e6 = per_sentence * 1_000_000
    record(
        "stream_history_externalization",
        projected_10e6 > RAM_BUDGET_10E6_BYTES,
        f"all history in RAM; {per_sentence:.0f} B/sentence -> "
        f"{projected_10e6 / 1024 ** 3:.1f} GiB projected at 10^6 "
        f"(budget {RAM_BUDGET_10E6_BYTES / 1024 ** 3:.0f} GiB)",
        mem_series,
        classify_raw(mem_series),
    )

    # Ticket 4 — PERF-1b / audit-light: kernel step time becomes the floor.
    kernel_series = _series(points, ("time_cumulative", "kernel_competition_s"))
    kernel_class = classify_per_thousand(kernel_series)
    total_time = [
        (
            p["scale"],
            sum(
                p["time_cumulative"][k]
                for k in (
                    "kernel_competition_s", "online_s", "recall_s", "store_s",
                    "embed_cold_s", "embed_hot_s",
                )
            ),
        )
        for p in points
    ]
    kernel_share = (
        kernel_series[-1][1] / total_time[-1][1] if total_time[-1][1] else 0.0
    )
    record(
        "perf1b_or_audit_light",
        kernel_class == "superlinear" or kernel_share > 0.5,
        f"kernel competition share of measured time = {kernel_share:.2f} "
        f"(class {kernel_class}); >0.5 or superlinear triggers",
        kernel_series,
        kernel_class,
    )

    # Ticket 1 — symbolic O(1): online clustering (jaccard over members) cost.
    online_series = _series(points, ("time_cumulative", "online_s"))
    online_class = classify_per_thousand(online_series)
    record(
        "symbol_o1",
        online_class == "superlinear",
        f"online type-formation per-1k cost is {online_class} "
        "(symbolic jaccard over high-frequency cluster members)",
        online_series,
        online_class,
    )

    # Ticket 2 — batch embedding: cold encode is the main wall.
    cold_series = _series(points, ("time_cumulative", "embed_cold_s"))
    cold_share = (
        cold_series[-1][1] / total_time[-1][1] if total_time[-1][1] else 0.0
    )
    record(
        "batch_embedding",
        cold_share > 0.4,
        f"cold-embedding share of measured time = {cold_share:.2f} "
        "(>0.4 = cold encode is the main wall)",
        cold_series,
        classify_per_thousand(cold_series),
    )

    # Ticket 3 — numpy hot path: recall similarity (two-by-two cosine) cost.
    recall_series = _series(points, ("time_cumulative", "recall_s"))
    recall_class = classify_per_thousand(recall_series)
    recall_share = (
        recall_series[-1][1] / total_time[-1][1] if total_time[-1][1] else 0.0
    )
    record(
        "numpy_hot_path",
        recall_class == "superlinear" or recall_share > 0.2,
        f"recall similarity per-1k cost is {recall_class}, "
        f"share={recall_share:.2f} (>0.2 or superlinear triggers)",
        recall_series,
        recall_class,
    )

    return verdicts


# ---------------------------------------------------------------------------
# Checks + mutation self-tests
# ---------------------------------------------------------------------------

def check_dashboard_nonvacuous(result: Dict) -> None:
    if not result["points"]:
        raise ProbeError("no scale points captured")
    point = result["points"][0]
    if not result["buckets"] or result["buckets"][0]["wall_s"] <= 0:
        raise ProbeError("time axis empty: no positive bucket wall time")
    if sum(point["io"]["files"].values()) <= 0:
        raise ProbeError("I/O axis empty: store files have zero bytes")
    memory = point["memory"]
    if memory.get("rss_bytes") is None:
        if not memory.get("memory_degraded") or not memory.get("memory_degradation_reason"):
            raise ProbeError("memory axis empty: no RSS sample or degradation reason")
    elif memory["rss_bytes"] <= 0:
        raise ProbeError("memory axis empty: RSS is zero")
    if memory.get("bytes_per_sentence") is None:
        raise ProbeError("memory axis empty: no per-sentence footprint")
    if point["quality"]["total_clusters"] <= 0:
        raise ProbeError("quality axis empty: no clusters formed")
    scored_floor = [
        p for p in result["points"]
        if not p["quality"].get("floor_skipped")
        and (p["quality"].get("floor_scoreable") or 0) > 0
    ]
    if not scored_floor:
        raise ProbeError("quality axis empty: no scored floor point")


def selftest_dashboard_nonvacuous() -> None:
    empty = {
        "buckets": [],
        "points": [
            {
                "io": {"files": {}},
                "memory": {
                    "rss_bytes": None,
                    "memory_degraded": False,
                    "bytes_per_sentence": None,
                },
                "quality": {
                    "total_clusters": 0,
                    "floor_scoreable": 0,
                    "floor_skipped": False,
                },
            }
        ],
    }
    try:
        check_dashboard_nonvacuous(empty)
    except ProbeError:
        return
    raise ProbeError("vacuous dashboard accepted")


def check_superlinear_detector() -> None:
    quadratic = [(2000, 4.0e6), (5000, 25.0e6), (10000, 100.0e6)]  # ~n^2
    linear = [(2000, 2.0e3), (5000, 5.0e3), (10000, 1.0e4)]  # ~n
    if classify_per_thousand(quadratic) != "superlinear":
        raise ProbeError("detector missed an O(n^2) series")
    if classify_per_thousand(linear) != "linear":
        raise ProbeError("detector flagged a linear series as superlinear")
    if classify_raw([(2, 1.0), (5, 3.0), (10, 6.0)]) != "superlinear":
        raise ProbeError("raw detector missed a growing per-op cost")
    if classify_raw([(2, 1.0), (5, 1.0), (10, 1.0)]) != "linear":
        raise ProbeError("raw detector flagged a flat per-op cost")


def selftest_superlinear_detector_teeth() -> None:
    """The detector must DISCRIMINATE: a blind classifier that always returns
    one label would be wrong on the opposite series. Demonstrate the real
    classifier disagrees with both blind classifiers — i.e. it has teeth and
    the check above can fail."""

    quadratic = [(2000, 4.0e6), (5000, 25.0e6), (10000, 100.0e6)]  # ~n^2
    linear = [(2000, 2.0e3), (5000, 5.0e3), (10000, 1.0e4)]  # ~n
    if classify_per_thousand(quadratic) == "linear":
        raise ProbeError("blind-linear classifier would pass; detector has no teeth")
    if classify_per_thousand(linear) == "superlinear":
        raise ProbeError("blind-superlinear classifier would pass; detector has no teeth")


def quality_gate_verdict(result: Dict) -> Dict:
    """Spec check (3) is 'the floor is RECORDED + tamper self-test'; the >=30
    line is a dashboard OBSERVATION ('是否仍守'), not a hard gate — the probe is
    a diagnostic, not a门禁. So this raises ONLY when the floor is VACUOUS
    (largest scale unscored / missing) — the real failure-to-record. A sub-30
    floor is NOT washed green: it is recorded as quality_gate_pass=False and
    m6b_direct_path='blocked', loudly, with the corruption named."""

    for point in result["points"]:
        if "floor" not in point["quality"]:
            raise ProbeError(f"scale {point['scale']} has no floor field")
    largest = result["points"][-1]
    if largest["quality"].get("floor_skipped"):
        raise ProbeError(
            f"largest scale {largest['scale']} floor not scored (vacuous): "
            f"{largest['quality'].get('floor_skip_reason')}"
        )
    correct = largest["quality"]["floor_correct"]
    scoreable = largest["quality"]["floor_scoreable"]
    held = correct >= QUALITY_FLOOR
    return {
        "floor": f"{correct}/{scoreable}",
        "quality_gate_pass": held,
        "m6b_direct_path": "clear" if held else "blocked",
        "note": "" if held else (
            f"exposure corrupted controlled judgment: floor {correct}/{scoreable}"
            f" < {QUALITY_FLOOR}/36 at {largest['scale']} (see PROFILE-DRIFT-1)"
        ),
    }


def selftest_quality_floor_tamper() -> None:
    # Teeth on both sides: a vacuous (unscored) largest floor must be REJECTED
    # (the record requirement), and a sub-30 floor must be classified NOT held
    # (the gate must not vacuously / silently pass — i.e. it cannot wash green).
    vacuous = {"points": [{"scale": 10000, "quality": {
        "floor": "skip_by_design", "floor_skipped": True, "floor_skip_reason": "x"}}]}
    try:
        quality_gate_verdict(vacuous)
    except ProbeError:
        pass
    else:
        raise ProbeError("vacuous (unscored) largest floor accepted")
    sub = {"points": [{"scale": 10000, "quality": {
        "floor": "29/36", "floor_correct": QUALITY_FLOOR - 1,
        "floor_scoreable": 36, "floor_skipped": False}}]}
    verdict = quality_gate_verdict(sub)
    if verdict["quality_gate_pass"] or verdict["m6b_direct_path"] != "blocked":
        raise ProbeError("sub-30 floor reported as gate-pass (washed green)")


def check_real_zipf(result: Dict) -> None:
    zipf = result["zipf"]
    if not zipf["committed_prefix_matches"]:
        raise ProbeError(
            f"slice provenance broken: first {zipf['committed_prefix_len']} "
            "!= committed M4c slice"
        )
    if not zipf["real"]:
        raise ProbeError(
            f"slice is not Zipf (slope={zipf['loglog_slope']}, "
            f"top/median={zipf['top_over_median']}): not real Leipzig"
        )


def selftest_real_zipf_rejects_uniform() -> None:
    real, slope, _ = is_real_zipf(uniform_synthetic_slice(1500))
    if real:
        raise ProbeError(f"uniform synthetic slice accepted as Zipf (slope={slope})")


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def _fmt_bytes(value: Optional[int]) -> str:
    if value is None:
        return "n/a"
    for unit in ("B", "KiB", "MiB", "GiB"):
        if value < 1024 or unit == "GiB":
            return f"{value:.1f}{unit}" if unit != "B" else f"{value}B"
        value /= 1024.0
    return f"{value:.1f}GiB"


def _fmt_seconds(value: Optional[float]) -> str:
    return "skip" if value is None else f"{value}s"


def print_dashboard(result: Dict) -> None:
    print("\n================ M6a four-panel dashboard ================")
    print(
        f"scale points: {result['milestones']}  bucket: {result['bucket']}  "
        f"total: {result['total_seconds']}s"
    )

    print("\n-- TIME axis (per-bucket wall + phase seconds) --")
    header = f"{'upto':>6} {'wall':>8} {'kernel':>8} {'online':>8} {'recall':>8} {'store':>8} {'eCold':>8} {'eHot':>8}"
    print(header)
    for row in result["buckets"]:
        print(
            f"{row['upto']:>6} {row['wall_s']:>8.1f} {row['kernel_competition']:>8.1f} "
            f"{row['online']:>8.1f} {row['recall']:>8.1f} {row['store']:>8.1f} "
            f"{row['embed_cold']:>8.1f} {row['embed_hot']:>8.1f}"
        )

    print("\n-- per scale point --")
    for point in result["points"]:
        scale = point["scale"]
        tc = point["time_cumulative"]
        io = point["io"]
        mem = point["memory"]
        gr = point["growth"]
        ql = point["quality"]
        print(f"\n[{scale} sentences]")
        print(
            f"  TIME    kernel={tc['kernel_competition_s']}s online={tc['online_s']}s "
            f"recall={tc['recall_s']}s store={tc['store_s']}s "
            f"embed(cold={tc['embed_cold_s']}s/{tc['embed_cold_n']} "
            f"hot={tc['embed_hot_s']}s/{tc['embed_hot_n']})"
        )
        print(
            f"          slots/sent={tc['avg_slots_per_sentence']} "
            f"kstep/sent={tc['avg_kernel_steps_per_sentence']} "
            f"run_kernel_step_avg={tc['run_kernel_step_avg_ms']}ms"
        )
        print(
            f"  I/O     stores: sem={_fmt_bytes(io['files'].get('semantic_store.json'))} "
            f"type={_fmt_bytes(io['files'].get('type_store.json'))} "
            f"stream={_fmt_bytes(io['files'].get('stream_state.json'))} | "
            f"1-write={io['single_checkpoint_write_seconds']}s "
            f"recluster={io['recluster_seconds']}s "
            f"cold_rebuild={_fmt_seconds(io['cold_rebuild_seconds'])}"
        )
        print(
            f"  MEMORY  rss={_fmt_bytes(mem['rss_bytes'])} "
            f"rss_peak={_fmt_bytes(mem['rss_peak_bytes'])} "
            f"rss/sent={mem['rss_bytes_per_sentence']} "
            f"growth/sent={mem['bytes_per_sentence']}B "
            f"({mem['bytes_per_sentence_source']})"
        )
        if mem.get("memory_degraded"):
            print(f"          memory_degraded={mem['memory_degradation_reason']}")
        print(
            f"          texts={gr['texts']} tokens={gr['token_layer_tokens']} "
            f"recur_keys={gr['recurrence_keys']} recur_refs={gr['recurrence_refs_total']} "
            f"max_refset={gr['recurrence_max_refset']} types={gr['type_records']} "
            f"occ={gr['occurrences']}"
        )
        print(
            f"  QUALITY clusters={ql['total_clusters']} ({ql['clusters_per_1k']}/1k) "
            f"surfaces={ql['total_surfaces']} hi_freq_surf={ql['high_freq_surfaces']} "
            f"hi_freq_clusters={ql['high_freq_clusters']}"
        )
        print(
            f"          floor={ql['floor']} (>= {QUALITY_FLOOR}/36) "
            f"floor_time={_fmt_seconds(ql['floor_seconds'])} "
            f"order_proxy[{ql['order_proxy_surface']}]={ql['order_proxy_divergence']}"
        )
        if io.get("cold_rebuild_skipped"):
            print(f"          cold_rebuild_skip={io['cold_rebuild_skip_reason']}")
        if ql.get("floor_skipped"):
            print(f"          floor_skip={ql['floor_skip_reason']}")

    zipf = result["zipf"]
    print(
        f"\n-- Zipf -- real={zipf['real']} loglog_slope={zipf['loglog_slope']} "
        f"top/median={zipf['top_over_median']} "
        f"committed_prefix[{zipf['committed_prefix_len']}]_matches="
        f"{zipf['committed_prefix_matches']}"
    )

    print("\n================ six entry-ticket verdicts ================")
    label = {
        "symbol_o1": "1 symbol O(1)",
        "batch_embedding": "2 batch embedding",
        "numpy_hot_path": "3 numpy hot path",
        "perf1b_or_audit_light": "4 PERF-1b / audit-light",
        "incremental_persistence": "5 incremental persistence",
        "stream_history_externalization": "6 stream-history externalization",
    }
    for key in (
        "symbol_o1", "batch_embedding", "numpy_hot_path",
        "perf1b_or_audit_light", "incremental_persistence",
        "stream_history_externalization",
    ):
        verdict = result["tickets"][key]
        mark = "TRIGGERED" if verdict["fired"] else "    --    "
        print(f"  [{mark}] {label[key]:<34} {verdict['basis']}")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def parse_argv(argv: List[str]) -> Tuple[Tuple[int, ...], int, bool]:
    milestones = DEFAULT_MILESTONES
    bucket = DEFAULT_BUCKET
    resume = False
    for index, arg in enumerate(argv):
        if arg == "--smoke":
            milestones, bucket = (200, 350, 500), 100
        elif arg == "--milestones" and index + 1 < len(argv):
            milestones = tuple(int(x) for x in argv[index + 1].split(","))
        elif arg == "--bucket" and index + 1 < len(argv):
            bucket = int(argv[index + 1])
        elif arg == "--resume":
            resume = True
    return milestones, bucket, resume


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    milestones, bucket, resume = parse_argv(argv)

    print("== M6a-SCALE-PROBE-1 ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real embedding model unavailable; probe needs real Zipf geometry)")
        return 1
    print(
        f"milestones={milestones} bucket={bucket} resume={resume} "
        "(this runs for many minutes)"
    )

    failures: List[str] = []

    # Self-tests that need no run can go first (fail fast on broken machinery).
    pre_selftests = (
        ("dashboard_nonvacuous", selftest_dashboard_nonvacuous),
        ("superlinear_detector_teeth", selftest_superlinear_detector_teeth),
        ("quality_floor_tamper", selftest_quality_floor_tamper),
        ("real_zipf_rejects_uniform", selftest_real_zipf_rejects_uniform),
    )
    for name, selftest in pre_selftests:
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except ProbeError as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    out_path = DEFAULT_STORE_PATH.parent / "m6a_scale_probe.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = run_probe(
            milestones,
            bucket,
            provider,
            checkpoint_path=out_path,
            resume=resume,
        )
    except ProbeError as failure:
        print(f"RESULT: FAIL ({failure})")
        return 1
    print_dashboard(result)

    # Quality floor is a recorded OBSERVATION, not a hard gate: fold its verdict
    # into the artifact before writing (fails only if vacuous/unscored).
    result["probe_completed"] = True
    quality_verdict = None
    try:
        quality_verdict = quality_gate_verdict(result)
        result["quality_gate_pass"] = quality_verdict["quality_gate_pass"]
        result["m6b_direct_path"] = quality_verdict["m6b_direct_path"]
        result["quality_floor_note"] = quality_verdict["note"]
    except ProbeError as failure:
        failures.append(f"quality_floor_observed: {failure}")

    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n[artifact] full dashboard JSON written to {out_path}")

    print()
    checks = (
        ("dashboard_nonvacuous", lambda: check_dashboard_nonvacuous(result)),
        ("superlinear_detector_has_teeth", check_superlinear_detector),
        ("real_zipf_corpus", lambda: check_real_zipf(result)),
    )
    for name, action in checks:
        try:
            action()
            print(f"[check] {name}: PASS")
        except ProbeError as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")
    if quality_verdict is not None:
        print(f"[check] quality_floor_observed: PASS (floor recorded = {quality_verdict['floor']})")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    triggered = [k for k, v in result["tickets"].items() if v["fired"]]
    print(
        f"RESULT: PROBE COMPLETE — four-panel dashboard read; tickets triggered: "
        f"{triggered or 'none'}"
    )
    if quality_verdict is not None:
        if quality_verdict["quality_gate_pass"]:
            print("QUALITY GATE: HELD (controlled floor >= 30/36; m6b_direct_path=clear)")
        else:
            print(
                f"QUALITY GATE: NOT HELD — {quality_verdict['note']};"
                " m6b_direct_path=blocked"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
