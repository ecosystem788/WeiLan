"""M6b-ENTRY-1: high-frequency peak/collapse entry probe
(specs/M6b_entry1_high_freq_collapse_probe_design.md).

This builds NO organ and changes none. It is a diagnostic, NOT a gate, and is
deliberately NOT in weilan.lab.run_all. It reuses M6a-SCALE-PROBE-1's life-saving
skeleton (one continuous scheduler life over nested-prefix Leipzig milestones,
partial checkpoint, Zipf provenance, quality floor) and swaps the six perf
tickets for a high-frequency-layer peak/collapse cardiogram.

Four panels (declared before any run):

  * locked_cohort_lexical_candidate (MAIN verdict): top-K surfaces passing the
    three-layer eligibility filter (is_marker + Unicode punctuation + pre-
    registered grammatical closed class PROBE_LOCAL_CLOSED_CLASS_V1_PRE10K) —
    excludes structural closed class ONLY, never selects content words. Locked at
    the official lock milestone (10k); tracked thereafter (no moving goalposts).
  * structural_exclusion_audit: the high-freq structural surfaces excluded, by
    reason (background, never in verdict).
  * marker_null_sentinel (GUARD, never in verdict): is_marker drops markers
    before the online former, so they never reach type_store; the sentinel
    asserts that contract every milestone — a leak is red, not signal.
  * rank_band_all: current-scale cross-section (assists; opposite direction to
    cohort => inconclusive).

churn three layers on the cohort:
  L1 identity-normalized long churn (theory): new-cluster birth rate by
     first-member-ref anchor + anchored growth + anchored rank stability (assist).
  L2 raw persisted row churn (store pain): actual type/relation/occurrence row
     changes (接 WALL-1f/1g row-level).
  L3 window write churn (write pain source): per-window dirty rows written.

Verdicts (deliberately soft at entry scale; no collapse_confirmed):
  2k/5k checkpoint slices -> inconclusive_checkpoint_only (life-saving rope +
     provisional cohort; never a verdict);
  10k first official -> inconclusive_baseline_only (locks cohort + baseline);
  >=30k official trend -> positive_signal[/_with_store_relief] | death_shape_pressure
     | quality_corruption_blocks_interpretation | inconclusive;
  resume across a between-milestone cursor -> inconclusive_resume_gap (the trend
     denominator changed; no trend verdict for that interval).
churn trend needs the 3rd official point (100k). store backend defaults to sqlite
(WALL-1 write path); run detached to survive agent-session recycling.

Run (detached, via the launcher — avoids agent-session kill):
    python -m weilan.lab.m6b_entry1_detached_launcher --milestones 2000,5000,10000
    python -m weilan.lab.m6b_entry1_detached_launcher --milestones 2000,5000,10000,30000
    python -u -m weilan.lab.m6b_entry1_probe --smoke      # machine/teeth check
"""

import copy
import hashlib
import json
import shutil
import sys
import tempfile
import time
import unicodedata
from types import MethodType
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import weilan.runtime.scheduler as sched_mod
from weilan.language_ingress.embedding_provider import default_provider
from weilan.language_ingress.marker_lexicon import is_marker
from weilan.lab.m6a_scale_probe import (
    ProbeError,
    SOURCE_PATH,
    clone_scheduler_for_floor,
    committed_1k_texts,
    is_real_zipf,
    leipzig_stream,
    process_rss_sample,
    refresh_type_snapshot_no_disk,
    score_replay_floor,
    uniform_synthetic_slice,
)
from weilan.memory.store import DEFAULT_STORE_PATH, load_type_store

OUTPUT_PATH = Path("memory_store") / "m6b_entry1_probe.json"
FLOOR_BREAKDOWN_PATH = (
    Path("memory_store") / "m6b_entry1_floor_breakdown_30k.json"
)
FLOOR_GROUPS = (
    "attribute_role_contrast",
    "agent_patient_reversal",
    "causal_direction",
    "polysemy_split",
)

DEFAULT_K = 50
TOP_SUBSET = 20
QUALITY_FLOOR = 30  # out of 36 scoreable controlled items (reused floor line)
# Life-saving slices: 2k/5k are CHECKPOINT-only (resume + provisional observe,
# never a verdict); the official locked cohort + baseline is at 10k. Changing the
# official lock because the OS killed a run would be changing the science — so
# the lock milestone is fixed, the slices are just the rope.
DEFAULT_MILESTONES = (2000, 5000, 10000)
DEFAULT_BUCKET = 1000
OFFICIAL_LOCK_MILESTONE = 10000
SMOKE_MILESTONES = (200, 350, 500)
SMOKE_BUCKET = 100
SMOKE_LOCK = 350

_SENTINEL_WRITE_PATHS = (
    "marker_surfaces_in_online_clusters",
    "marker_surfaces_in_dirty_surfaces",
    "marker_surfaces_in_type_store_types",
    "marker_surfaces_in_type_store_occurrences",
    "marker_surfaces_in_type_store_relations",
)

# Probe-local, pre-registered, FIXED grammatical closed class (specs ...). Only
# structural/function surfaces is_marker misses (real Zipf tops are closed-class).
# It selects NOTHING semantic: no content nouns/entities/topics/adjectives/verbs
# (人/大/多/没有/时间 are deliberately KEPT). When unsure, KEEP (don't hand-carve
# the answer). Must NOT be appended at run time — the fingerprint pins it.
COHORT_CLOSED_CLASS: Dict[str, str] = {
    "我": "pronoun", "你": "pronoun", "他": "pronoun", "她": "pronoun",
    "它": "pronoun", "我们": "pronoun", "你们": "pronoun", "他们": "pronoun",
    "她们": "pronoun", "它们": "pronoun", "自己": "pronoun",
    "这": "deictic", "那": "deictic", "这些": "deictic", "那些": "deictic",
    "这里": "deictic", "那里": "deictic", "这样": "deictic", "那样": "deictic",
    "和": "conjunction", "与": "conjunction", "或": "conjunction",
    "但": "conjunction", "而": "conjunction", "并": "conjunction",
    "及": "conjunction", "且": "conjunction",
    "的": "particle", "地": "particle", "得": "particle", "了": "particle",
    "着": "particle", "也": "particle", "就": "particle", "都": "particle",
    "还": "particle", "又": "particle", "才": "particle", "再": "particle",
    "吗": "particle", "呢": "particle", "吧": "particle", "啊": "particle",
    "嘛": "particle", "呀": "particle",
    "是": "copula", "要": "auxiliary", "会": "auxiliary", "能": "auxiliary",
    "可以": "auxiliary", "应该": "auxiliary", "将": "auxiliary",
    "在": "preposition", "对": "preposition", "给": "preposition",
    "向": "preposition", "从": "preposition", "跟": "preposition",
    "为": "preposition", "以": "preposition", "于": "preposition",
    "按": "preposition", "据": "preposition", "由": "preposition",
    # V1_PRE10K extension (smoke caught these grammatical surfaces leaking in).
    "一": "numeral", "二": "numeral", "三": "numeral", "四": "numeral",
    "五": "numeral", "六": "numeral", "七": "numeral", "八": "numeral",
    "九": "numeral", "十": "numeral", "两": "numeral", "零": "numeral",
    "个": "measure_word", "次": "measure_word", "种": "measure_word",
    "位": "measure_word", "名": "measure_word", "件": "measure_word",
    "什么": "interrogative", "怎么": "interrogative", "怎样": "interrogative",
    "为什么": "interrogative", "哪": "interrogative", "多少": "interrogative",
}
# Pre-registered, FROZEN before 10k. NOT a content selector — a structural
# closed-class excluder. When unsure, KEEP (第一/中/来/好/非常/没有 stay). After
# 10k starts, NO appends: contamination found at 10k is logged as an open
# question, never fixed by editing this set and re-claiming the same verdict.
CLOSED_CLASS_VERSION = "PROBE_LOCAL_CLOSED_CLASS_V1_PRE10K"
CLOSED_CLASS_FINGERPRINT = hashlib.sha256(
    json.dumps(COHORT_CLOSED_CLASS, ensure_ascii=False, sort_keys=True).encode("utf-8")
).hexdigest()[:16]
# Fingerprint of the WHOLE cohort eligibility filter (closed class + the three
# exclusion layers + K). A resume must refuse a partial whose fingerprint differs
# (changing the filter and continuing the same life would forge one verdict).
COHORT_FILTER_FINGERPRINT = hashlib.sha256(
    json.dumps(
        {
            "closed_class": CLOSED_CLASS_FINGERPRINT,
            "closed_class_version": CLOSED_CLASS_VERSION,
            "filter": "is_marker|unicode_punctuation|closed_class",
            "k": DEFAULT_K,
            "top_subset": TOP_SUBSET,
        },
        ensure_ascii=False,
        sort_keys=True,
    ).encode("utf-8")
).hexdigest()[:16]


def is_punctuation_surface(surface: str) -> bool:
    """A surface whose every character is a Unicode punctuation (category P*).
    Catches fullwidth ，？“”：！ that is_marker misses."""

    return bool(surface) and all(
        unicodedata.category(ch).startswith("P") for ch in surface
    )


def exclusion_reason(surface: str) -> Optional[str]:
    """Why a surface is NOT a lexical candidate (None == eligible). Three layers:
    is_marker (organ contract) / Unicode punctuation / pre-registered closed class."""

    if is_marker(surface):
        return "marker"
    if is_punctuation_surface(surface):
        return "punctuation"
    return COHORT_CLOSED_CLASS.get(surface)


def is_lexical_candidate(surface: str) -> bool:
    return exclusion_reason(surface) is None


def cohort_contaminated(cohort: Sequence[str]) -> bool:
    """True if any of the (top-20) cohort surfaces is a structural exclusion —
    the contamination tooth: a clean cohort must contain only lexical candidates."""

    return any(exclusion_reason(s) is not None for s in cohort[:TOP_SUBSET])


# ---------------------------------------------------------------------------
# Surface counts / cohort locking / rank band
# ---------------------------------------------------------------------------

def token_stream_counts(scheduler) -> Dict[str, int]:
    """Per-surface occurrence count over the token stream (includes markers)."""

    counts: Dict[str, int] = {}
    for layer in scheduler.token_layers:
        for surface in layer:
            counts[surface] = counts.get(surface, 0) + 1
    return counts


def surface_member_counts(scheduler) -> Dict[str, int]:
    """Per non-marker surface: total clustered members (from type_records)."""

    counts: Dict[str, int] = {}
    for record in scheduler.type_records:
        counts[record.surface] = counts.get(record.surface, 0) + record.member_count
    return counts


def lock_cohort(scheduler, k: int) -> Tuple[str, ...]:
    """Lock top-K LEXICAL-CANDIDATE surfaces by clustered member count
    (deterministic: member_count desc, then surface). Lexical candidate excludes
    is_marker + Unicode punctuation + pre-registered closed class — it selects no
    content word; whoever ranks high among the remainder is data's call."""

    members = surface_member_counts(scheduler)
    ranked = sorted(
        ((s, c) for s, c in members.items() if is_lexical_candidate(s)),
        key=lambda kv: (-kv[1], kv[0]),
    )
    return tuple(surface for surface, _ in ranked[:k])


def structural_exclusion_audit(scheduler, top: int = 20) -> Dict:
    """Report the high-frequency STRUCTURAL surfaces excluded from the cohort,
    grouped by reason (background, never in verdict). Shows what the real Zipf
    top is and why it is not a semantic exam. Markers never appear here (they do
    not reach type_records); punctuation/closed-class do (they are not markers)."""

    members = surface_member_counts(scheduler)
    by_reason: Dict[str, List[Tuple[str, int]]] = {}
    for surface, count in members.items():
        reason = exclusion_reason(surface)
        if reason is None:
            continue
        by_reason.setdefault(reason, []).append((surface, count))
    out = {}
    for reason, items in sorted(by_reason.items()):
        items.sort(key=lambda kv: (-kv[1], kv[0]))
        out[reason] = [
            {"surface": s, "member_count": c} for s, c in items[:top]
        ]
    return {"by_reason": out, "closed_class_fingerprint": CLOSED_CLASS_FINGERPRINT}


def top_marker_surfaces(scheduler, k: int = 20) -> List[str]:
    counts = token_stream_counts(scheduler)
    markers = sorted(
        ((s, c) for s, c in counts.items() if is_marker(s)),
        key=lambda kv: (-kv[1], kv[0]),
    )
    return [s for s, _ in markers[:k]]


def surface_type_counts(scheduler) -> Dict[str, int]:
    """Per non-marker surface: number of type clusters (type_records rows)."""

    counts: Dict[str, int] = {}
    for record in scheduler.type_records:
        counts[record.surface] = counts.get(record.surface, 0) + 1
    return counts


def cohort_panel(scheduler, cohort: Sequence[str]) -> Dict:
    """type_count / member_count over the LOCKED cohort + per-occurrence ratio."""

    type_counts = surface_type_counts(scheduler)
    member_counts = surface_member_counts(scheduler)
    per_surface = {
        s: {"type_count": type_counts.get(s, 0), "member_count": member_counts.get(s, 0)}
        for s in cohort
    }
    total_types = sum(v["type_count"] for v in per_surface.values())
    total_members = sum(v["member_count"] for v in per_surface.values())
    member_dist = sorted(
        (v["member_count"] for v in per_surface.values()), reverse=True
    )
    return {
        "total_type_count": total_types,
        "total_member_count": total_members,
        "per_occurrence_type_count": round(total_types / total_members, 6)
        if total_members
        else 0.0,
        "member_count_distribution": member_dist[:TOP_SUBSET],
        "per_surface": per_surface,
    }


def rank_band_panel(scheduler, k: int) -> Dict:
    """Current-scale cross-section: top-K non-marker by member_count (re-chosen
    each milestone — the moving-goalpost control)."""

    members = surface_member_counts(scheduler)
    types = surface_type_counts(scheduler)
    ranked = sorted(members.items(), key=lambda kv: (-kv[1], kv[0]))
    top = ranked[:k]
    total_types = sum(types.get(s, 0) for s, _ in top)
    total_members = sum(c for _, c in top)
    return {
        "k": k,
        "top_surfaces": [s for s, _ in top],
        "total_type_count": total_types,
        "total_member_count": total_members,
        "per_occurrence_type_count": round(total_types / total_members, 6)
        if total_members
        else 0.0,
    }


# ---------------------------------------------------------------------------
# churn L1 (identity, theory) — first-member-ref anchored
# ---------------------------------------------------------------------------

def cohort_cluster_structure(scheduler, cohort: Sequence[str]) -> Dict[str, Dict[str, int]]:
    """{surface: {first_member_ref: count}} for the cohort, from the live former.

    first_member_ref is append-only-stable (members never move), so it anchors
    the SAME cluster across milestones — unlike the export type_id, which is a
    count-rank index that re-shuffles."""

    out: Dict[str, Dict[str, int]] = {}
    cohort_set = set(cohort)
    for surface, bucket in scheduler._online.clusters.items():
        if surface not in cohort_set:
            continue
        anchored: Dict[str, int] = {}
        for cluster in bucket:
            if cluster.member_refs:
                anchored[cluster.member_refs[0]] = cluster.count
        out[surface] = anchored
    return out


def l1_identity_churn(prev: Optional[Dict], cur: Dict) -> Dict:
    """new_cluster_birth_rate (load-bearing) + anchored_cluster_growth_slope
    (load-bearing) + anchored_rank_stability (assist only)."""

    prev_anchors = set()
    if prev:
        for anchored in prev.values():
            prev_anchors.update(anchored.keys())
    cur_anchors = set()
    for anchored in cur.values():
        cur_anchors.update(anchored.keys())

    born = cur_anchors - prev_anchors
    birth_rate = len(born) / len(prev_anchors) if prev_anchors else None

    # anchored growth: mean count delta of clusters present in BOTH snapshots.
    growth_deltas: List[int] = []
    if prev:
        prev_count = {ref: c for anchored in prev.values() for ref, c in anchored.items()}
        cur_count = {ref: c for anchored in cur.values() for ref, c in anchored.items()}
        for ref in prev_anchors & cur_anchors:
            growth_deltas.append(cur_count[ref] - prev_count[ref])
    growth_slope = (
        round(sum(growth_deltas) / len(growth_deltas), 4) if growth_deltas else None
    )

    # assist: rank stability of shared anchors within each surface (Spearman-free
    # proxy = fraction of shared anchors whose count-rank changed).
    rank_changes = shared = 0
    if prev:
        for surface, cur_anchored in cur.items():
            prev_anchored = prev.get(surface, {})
            common = set(prev_anchored) & set(cur_anchored)
            if len(common) < 2:
                continue
            prev_rank = _rank(prev_anchored, common)
            cur_rank = _rank(cur_anchored, common)
            for ref in common:
                shared += 1
                if prev_rank[ref] != cur_rank[ref]:
                    rank_changes += 1
    rank_instability = round(rank_changes / shared, 4) if shared else None

    return {
        "new_cluster_birth_rate": round(birth_rate, 4) if birth_rate is not None else None,
        "anchored_cluster_growth_slope": growth_slope,
        "anchored_rank_stability_assist": rank_instability,
        "clusters_born": len(born),
        "anchors_total": len(cur_anchors),
    }


def _rank(anchored: Dict[str, int], common: set) -> Dict[str, int]:
    ordered = sorted(common, key=lambda ref: (-anchored[ref], ref))
    return {ref: i for i, ref in enumerate(ordered)}


# ---------------------------------------------------------------------------
# churn L2 (raw persisted row churn, store pain) — read the persisted store
# ---------------------------------------------------------------------------

def _surface_of_ref(occurrence_ref: str) -> str:
    return occurrence_ref.split(":")[-1]


def persisted_cohort_rows(path: Path, cohort: Sequence[str]) -> Dict[str, Dict[str, int]]:
    """Hash each persisted type/relation/occurrence row for cohort surfaces.

    Returns {table: {row_key: content_hash}}. row_key is the primary key; the
    hash is over the full row content so a same-key content change shows as a
    changed row (接 WALL-1f/1g row-level)."""

    records, relations, occurrences = load_type_store(path)
    cohort_set = set(cohort)
    type_rows: Dict[str, int] = {}
    cohort_type_ids = set()
    for record in records:
        if record.surface not in cohort_set:
            continue
        cohort_type_ids.add(record.type_id)
        type_rows[record.type_id] = hash(
            (
                record.type_id,
                record.surface,
                record.member_count,
                round(record.mean_internal_similarity, 6),
                tuple(record.member_refs),
            )
        )
    occ_rows: Dict[str, int] = {}
    for surface, occ_list in occurrences.items():
        if surface not in cohort_set:
            continue
        for occ in occ_list:
            occ_rows[occ.occurrence_ref] = hash(
                (occ.occurrence_ref, occ.surface, occ.sentence_index, tuple(occ.context_tokens))
            )
    rel_rows: Dict[str, int] = {}
    for rel in relations:
        if rel.target_object_id in cohort_type_ids:
            rel_rows[rel.relation_id] = hash(
                (rel.relation_id, rel.source_object_id, rel.target_object_id)
            )
    return {"types": type_rows, "occurrences": occ_rows, "relations": rel_rows}


def l2_row_churn(prev: Optional[Dict], cur: Dict) -> Dict:
    """Per-table changed-row fraction = (added + deleted + content-changed) /
    union of keys. None on the first (baseline) point."""

    if prev is None:
        return {"per_table": None, "overall": None}
    per_table = {}
    total_changed = total_union = 0
    for table in ("types", "occurrences", "relations"):
        p, c = prev[table], cur[table]
        keys = set(p) | set(c)
        changed = sum(1 for k in keys if p.get(k) != c.get(k))
        per_table[table] = round(changed / len(keys), 4) if keys else 0.0
        total_changed += changed
        total_union += len(keys)
    return {
        "per_table": per_table,
        "overall": round(total_changed / total_union, 4) if total_union else 0.0,
    }


# ---------------------------------------------------------------------------
# churn L3 (window write churn) — save_type_store seam
# ---------------------------------------------------------------------------

class WriteMeter:
    """Counts cohort rows written + dirty surfaces + write seconds per window,
    by wrapping sched_mod.save_type_store. Reset at each milestone."""

    def __init__(self) -> None:
        self.cohort: set = set()
        self.member_rows = 0
        self.relation_rows = 0
        self.dirty_count = 0
        self.write_seconds = 0.0
        self.calls = 0
        self._orig = None

    def reset_window(self) -> None:
        self.member_rows = self.relation_rows = self.dirty_count = self.calls = 0
        self.write_seconds = 0.0

    def __enter__(self):
        self._orig = sched_mod.save_type_store

        def wrapped(records, relations, occurrences_by_surface, path, dirty=None):
            scope = self.cohort
            if scope:
                member_rows = sum(
                    len(occurrences_by_surface.get(s, ())) for s in scope
                )
                cohort_type_ids = {r.type_id for r in records if r.surface in scope}
                relation_rows = sum(
                    1 for rel in relations if rel.target_object_id in cohort_type_ids
                )
            else:
                member_rows = sum(len(v) for v in occurrences_by_surface.values())
                relation_rows = len(relations)
            self.member_rows += member_rows
            self.relation_rows += relation_rows
            self.dirty_count += len(dirty or ())
            self.calls += 1
            started = time.perf_counter()
            result = self._orig(
                records, relations, occurrences_by_surface, path, dirty=dirty
            )
            self.write_seconds += time.perf_counter() - started
            return result

        sched_mod.save_type_store = wrapped
        return self

    def __exit__(self, *exc):
        if self._orig is not None:
            sched_mod.save_type_store = self._orig
        return False

    def window_snapshot(self) -> Dict:
        return {
            "cohort_member_rows": self.member_rows,
            "cohort_relation_rows": self.relation_rows,
            "dirty_surface_writes": self.dirty_count,
            "recluster_calls": self.calls,
            "write_seconds": round(self.write_seconds, 4),
        }


# ---------------------------------------------------------------------------
# marker_null_sentinel (GUARD — never in verdict)
# ---------------------------------------------------------------------------

def evaluate_marker_sentinel(
    token_markers: Sequence[str],
    cluster_surfaces: Sequence[str],
    dirty_surfaces: Sequence[str],
    type_surfaces: Sequence[str],
    occ_surfaces: Sequence[str],
    rel_surfaces: Sequence[str],
) -> Dict:
    """Pure: asserts marker is absent from every type_store write path.
    token-stream markers MAY be non-empty (background); the five write-path
    sets MUST be empty, else contract violation."""

    sentinel = {
        "marker_surfaces_seen_in_token_stream": sorted(set(token_markers)),
        "marker_surfaces_in_online_clusters": sorted(s for s in set(cluster_surfaces) if is_marker(s)),
        "marker_surfaces_in_dirty_surfaces": sorted(s for s in set(dirty_surfaces) if is_marker(s)),
        "marker_surfaces_in_type_store_types": sorted(s for s in set(type_surfaces) if is_marker(s)),
        "marker_surfaces_in_type_store_occurrences": sorted(s for s in set(occ_surfaces) if is_marker(s)),
        "marker_surfaces_in_type_store_relations": sorted(s for s in set(rel_surfaces) if is_marker(s)),
    }
    sentinel["passed"] = all(not sentinel[k] for k in _SENTINEL_WRITE_PATHS)
    return sentinel


def marker_sentinel_from_state(scheduler, path: Path, token_markers: Sequence[str]) -> Dict:
    records, relations, occurrences = load_type_store(path)
    return evaluate_marker_sentinel(
        token_markers=token_markers,
        cluster_surfaces=list(scheduler._online.clusters.keys()),
        dirty_surfaces=list(scheduler._dirty_surfaces),
        type_surfaces=[r.surface for r in records],
        occ_surfaces=list(occurrences.keys()),
        rel_surfaces=[_surface_of_ref(rel.source_object_id) for rel in relations],
    )


# ---------------------------------------------------------------------------
# Quality floor (reuse M4c / M6a method via clone)
# ---------------------------------------------------------------------------

def clone_for_floor(scheduler):
    clone = clone_scheduler_for_floor(scheduler)
    # m6a's clone_scheduler_for_floor predates WALL-1 dirty tracking + the recall
    # index; backfill what scheduler.step()/recluster() now touch so the throwaway
    # floor replay does not crash. Floor scoring is a throwaway clone (no disk, no
    # active-window history), so empty dirty sets and non-active mode are correct.
    clone._dirty_surfaces = set()
    clone._dirty_semantic_keys = set()
    clone._dirty_frame_indices = set()
    clone._dirty_recurrence_refs = set()
    clone._dirty_frame_rows = {}
    clone._active_window_enabled = False
    clone.active_window_frames = None
    clone.window_start = 0
    clone.recurrence_externalized = False
    clone._pending_recurrence_refs = {}
    clone.recall_index_enabled = getattr(scheduler, "recall_index_enabled", True)
    clone.recall_use_member_avg = getattr(scheduler, "recall_use_member_avg", False)
    clone._type_recall_index = getattr(scheduler, "_type_recall_index", None)
    clone._winner_recall_index = getattr(scheduler, "_winner_recall_index", None)
    return clone


def score_floor(scheduler) -> Tuple[int, int]:
    clone = clone_for_floor(scheduler)
    return score_replay_floor(clone)


def _winner_payload(winner) -> Optional[Dict]:
    if winner is None:
        return None
    return {
        "slot_key": winner.slot_key,
        "role_type": winner.role_type,
        "source_term": winner.source_term,
        "target_term": winner.target_term,
        "negated": winner.negated,
        "deferred": winner.deferred,
        "margin_final": winner.margin_final,
    }


def floor_breakdown_from_scheduler(scheduler, scale: int) -> Dict:
    """Replay the controlled floor on a throwaway clone and retain diagnostics.

    This is the exact score_replay_floor口径: one cold exam pass followed by the
    scored replay pass. The source scheduler is never stepped or persisted.
    """

    from weilan.lab.eval_20_8d import evaluate_item, load_items, winners_of

    clone = clone_for_floor(scheduler)
    items = load_items()
    for item in items:
        clone.step(item.text)

    verdict_rows = []
    group_counts = {
        group: {"correct": 0, "scoreable": 0}
        for group in FLOOR_GROUPS
    }
    for item in items:
        result = clone.step(item.text)
        winners = winners_of(result.slot_results)
        verdict = evaluate_item(item, winners)
        if verdict.scoreable:
            counts = group_counts.setdefault(
                verdict.validation_group, {"correct": 0, "scoreable": 0}
            )
            counts["scoreable"] += 1
            if verdict.correct:
                counts["correct"] += 1
        verdict_rows.append((verdict, winners))

    overall_correct = sum(v["correct"] for v in group_counts.values())
    overall_scoreable = sum(v["scoreable"] for v in group_counts.values())
    failed_items = []
    for verdict, winners in verdict_rows:
        if not verdict.scoreable or verdict.correct:
            continue
        failed_items.append(
            {
                "item_id": verdict.item_id,
                "text": verdict.text,
                "validation_group": verdict.validation_group,
                "expected_role": verdict.expected_role,
                "reason": verdict.reason,
                "credited_winner": _winner_payload(verdict.credited),
                "live_winners": [
                    _winner_payload(winner)
                    for winner in winners
                    if not winner.deferred
                ],
            }
        )

    return {
        "version": "m6b_entry1_floor_breakdown.v1",
        "scale": scale,
        "overall": f"{overall_correct}/{overall_scoreable}",
        "by_group": {
            group: (
                f"{group_counts[group]['correct']}/"
                f"{group_counts[group]['scoreable']}"
            )
            for group in FLOOR_GROUPS
        },
        "failed_items": failed_items,
    }


def _install_read_only_probe_methods(scheduler) -> None:
    """Disable store writes while retaining the scheduler's in-memory semantics."""

    from weilan.memory.working_frame import TypeRecallIndex

    def persist_no_disk(self) -> None:
        self._dirty_semantic_keys.clear()
        self._dirty_frame_indices.clear()
        self._dirty_recurrence_refs.clear()
        self._dirty_frame_rows.clear()
        if self.recurrence_externalized:
            self._pending_recurrence_refs.clear()

    def recluster_no_disk(self) -> None:
        refresh_type_snapshot_no_disk(self)
        self._dirty_surfaces.clear()
        self._type_recall_index = TypeRecallIndex(self.type_records)

    scheduler._persist = MethodType(persist_no_disk, scheduler)
    scheduler.recluster = MethodType(recluster_no_disk, scheduler)


def run_floor_breakdown_probe(provider) -> Dict:
    """Rebuild the completed report's latest scale without mutating its stores."""

    from weilan.runtime.scheduler import FrameStreamScheduler

    if not OUTPUT_PATH.exists():
        raise ProbeError(f"--floor-breakdown: missing source report {OUTPUT_PATH}")
    report = json.loads(OUTPUT_PATH.read_text(encoding="utf-8"))
    points = report.get("points") or []
    if not points:
        raise ProbeError("--floor-breakdown: source report has no milestone points")
    point = max(points, key=lambda row: int(row["scale"]))
    scale = int(point["scale"])
    if scale != 30000:
        raise ProbeError(
            "--floor-breakdown requires a completed 30k source report; "
            f"latest scale is {scale}"
        )
    expected_overall = point.get("quality", {}).get("floor")
    if not expected_overall:
        raise ProbeError("--floor-breakdown: 30k source report has no floor score")

    with tempfile.TemporaryDirectory(prefix="weilan_m6b_floor_breakdown_") as temp_dir:
        scheduler = FrameStreamScheduler(Path(temp_dir), provider=provider)
        _install_read_only_probe_methods(scheduler)
        for index, text in enumerate(leipzig_stream(scale), start=1):
            scheduler.step(text)
            if index % DEFAULT_BUCKET == 0:
                print(f"  [floor-breakdown stream] {index}/{scale}", flush=True)
        breakdown = floor_breakdown_from_scheduler(scheduler, scale)

    if breakdown["overall"] != expected_overall:
        raise ProbeError(
            "--floor-breakdown parity failure: "
            f"replayed {breakdown['overall']} != report {expected_overall}"
        )
    breakdown["source_report"] = str(OUTPUT_PATH)
    breakdown["source_report_floor"] = expected_overall
    FLOOR_BREAKDOWN_PATH.write_text(
        json.dumps(breakdown, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    return breakdown


# ---------------------------------------------------------------------------
# Verdict (soft at entry scale)
# ---------------------------------------------------------------------------

def _down(prev: Optional[float], cur: Optional[float]) -> bool:
    return prev is not None and cur is not None and cur < prev


def decide_point_verdict(points: List[Dict], index: int, cohort_size: int = TOP_SUBSET) -> str:
    """index 0 = locked-cohort baseline -> inconclusive_baseline_only.
    A churn TREND needs two churn values (three milestone points): index 1 has
    only one churn value, so its trend dimension is incomplete -> inconclusive.
    index >= 2 = full trend point. collapse_confirmed is NEVER emitted here.
    Too few lexical candidates -> inconclusive_insufficient_lexical_candidates
    (never a hard positive)."""

    point = points[index]
    if not point.get("official", True):
        # 2k/5k checkpoint slices: life-saving rope + provisional observation,
        # NEVER a verdict (cohort isn't officially locked until 10k).
        return "inconclusive_checkpoint_only"
    if point.get("resume_gap"):
        # This official interval's churn baseline is a between-milestone resume
        # cursor (work_store persists per-frame, leading the last milestone), NOT
        # the previous official milestone — the trend denominator silently
        # shortened. No trend verdict for this interval.
        return "inconclusive_resume_gap"
    if cohort_size < TOP_SUBSET:
        return "inconclusive_insufficient_lexical_candidates"
    # official points form their own subsequence; trend is computed among them.
    officials = [p for p in points[: index + 1] if p.get("official", True)]
    opos = len(officials) - 1
    if opos == 0:
        return "inconclusive_baseline_only"
    cur, prev = officials[opos], officials[opos - 1]
    if not bool(cur["quality"]["floor_held"]):
        return "quality_corruption_blocks_interpretation"

    cohort_down = _down(
        prev["cohort"]["per_occurrence_type_count"],
        cur["cohort"]["per_occurrence_type_count"],
    )
    rank_down = _down(
        prev["rank_band_all"]["per_occurrence_type_count"],
        cur["rank_band_all"]["per_occurrence_type_count"],
    )
    # moving-goalpost guard: cohort and rank band must agree in direction.
    if cohort_down != rank_down:
        return "inconclusive"
    # churn trend (L1/L3 下降) needs a 2nd churn value -> a 3rd OFFICIAL point.
    if opos < 2:
        return "inconclusive"

    l1_down = _down(
        prev["churn"]["L1_identity"].get("new_cluster_birth_rate"),
        cur["churn"]["L1_identity"].get("new_cluster_birth_rate"),
    )
    l3_down = _down(
        prev["churn"]["L3_window_write"]["cohort_member_rows"] or None,
        cur["churn"]["L3_window_write"]["cohort_member_rows"] or None,
    )
    member_grew = (
        cur["cohort"]["total_member_count"] > prev["cohort"]["total_member_count"]
    )
    # 湖面不变、底下暗流: member size capped but window write churn not down ->
    # store not self-healed; can't read it as a clean collapse.
    if (not member_grew) and (not l3_down):
        return "inconclusive"
    if cohort_down and l1_down:
        return "positive_signal_with_store_relief" if l3_down else "positive_signal"
    if (not cohort_down) and (not l1_down):
        return "death_shape_pressure"
    return "inconclusive"


# ---------------------------------------------------------------------------
# Self-tests (synthetic curves + guard teeth)
# ---------------------------------------------------------------------------

def _synthetic_point(per_occ, birth_rate, l3_rows, floor_held, member=1000, rank_per_occ=None, official=True) -> Dict:
    return {
        "official": official,
        "cohort": {
            "per_occurrence_type_count": per_occ,
            "total_member_count": member,
        },
        "rank_band_all": {
            "per_occurrence_type_count": per_occ if rank_per_occ is None else rank_per_occ
        },
        "churn": {
            "L1_identity": {"new_cluster_birth_rate": birth_rate},
            "L3_window_write": {"cohort_member_rows": l3_rows},
        },
        "quality": {"floor_held": floor_held},
    }


def selftest_death_shape() -> None:
    # per-occ rises, identity churn rises, members grow -> death-shape pressure.
    pts = [
        _synthetic_point(0.30, None, 100, True, member=1000),
        _synthetic_point(0.32, 0.30, 110, True, member=1100),
        _synthetic_point(0.34, 0.35, 130, True, member=1200),
    ]
    if decide_point_verdict(pts, 2) != "death_shape_pressure":
        raise ProbeError("death-shape curve not classified death_shape_pressure")


def selftest_positive_signal() -> None:
    # per-occ falls, identity churn falls, members grow; L3 down -> with_relief.
    pts = [
        _synthetic_point(0.40, None, 300, True, member=1000),
        _synthetic_point(0.34, 0.40, 200, True, member=1100),
        _synthetic_point(0.30, 0.20, 120, True, member=1200),
    ]
    if decide_point_verdict(pts, 2) != "positive_signal_with_store_relief":
        raise ProbeError("collapse+relief curve not classified positive_signal_with_store_relief")
    pts[2]["churn"]["L3_window_write"]["cohort_member_rows"] = 300  # L3 not down
    if decide_point_verdict(pts, 2) != "positive_signal":
        raise ProbeError("collapse w/o store relief not classified positive_signal")


def selftest_member_plateau_but_churn_high() -> None:
    # member size capped (members flat) but window write churn high -> store not
    # self-healed: must be inconclusive, NEVER positive.
    pts = [
        _synthetic_point(0.30, None, 100, True, member=1000),
        _synthetic_point(0.30, 0.30, 200, True, member=1000),
        _synthetic_point(0.30, 0.30, 320, True, member=1000),
    ]
    verdict = decide_point_verdict(pts, 2)
    if verdict in ("positive_signal", "positive_signal_with_store_relief"):
        raise ProbeError("member-plateau-but-churn-high leaked a positive verdict")
    if verdict != "inconclusive":
        raise ProbeError(f"member-plateau-but-churn-high expected inconclusive, got {verdict}")


def selftest_type_slope_down_but_floor_29() -> None:
    # pretty type slope + churn down, but the quality floor broke at the last
    # point -> blocked, NEVER positive.
    pts = [
        _synthetic_point(0.40, None, 200, True, member=1000),
        _synthetic_point(0.34, 0.40, 150, True, member=1100),
        _synthetic_point(0.30, 0.20, 120, False, member=1200),
    ]
    if decide_point_verdict(pts, 2) != "quality_corruption_blocks_interpretation":
        raise ProbeError("floor=29 with pretty slope not classified blocked")


def selftest_baseline_only_wording() -> None:
    pts = [_synthetic_point(0.40, None, 200, True)]
    if decide_point_verdict(pts, 0) != "inconclusive_baseline_only":
        raise ProbeError("first cohort point verdict is not inconclusive_baseline_only")


def selftest_cohort_lock_teeth() -> None:
    # A locked cohort must not silently change surfaces between milestones.
    locked = ("苹果", "咬", "红")
    tampered = ("苹果", "咬", "桌")  # swapped one surface
    if set(locked) == set(tampered):
        raise ProbeError("cohort-lock teeth vacuous")
    if not _cohort_locked_consistent(locked, locked):
        raise ProbeError("identical cohort wrongly flagged as drifted")
    if _cohort_locked_consistent(locked, tampered):
        raise ProbeError("cohort drift not caught")


def _cohort_locked_consistent(locked: Sequence[str], used: Sequence[str]) -> bool:
    return tuple(locked) == tuple(used)


def selftest_marker_sentinel_not_in_verdict() -> None:
    # The verdict function must not read any marker_null_sentinel field.
    pts = [
        _synthetic_point(0.40, None, 200, True),
        _synthetic_point(0.30, 0.10, 120, True),
    ]
    baseline = decide_point_verdict(pts, 1)
    for point in pts:
        point["marker_null_sentinel"] = {"passed": False, "leak": ["，"]}
    if decide_point_verdict(pts, 1) != baseline:
        raise ProbeError("verdict changed when marker_null_sentinel was injected")


def selftest_marker_leak_tamper() -> None:
    # Use a REAL marker (把 is in the lexicon; is_marker('把')==True). The
    # fullwidth comma '，' is NOT a marker, so it would not exercise the guard.
    marker = "把"
    clean = evaluate_marker_sentinel([marker, "被"], ["苹果"], ["苹果"], ["苹果"], ["苹果"], ["苹果"])
    if not clean["passed"]:
        raise ProbeError("clean state (marker only in token stream) failed sentinel")
    for field in (
        "cluster_surfaces", "dirty_surfaces", "type_surfaces",
        "occ_surfaces", "rel_surfaces",
    ):
        base = dict(
            token_markers=[marker],
            cluster_surfaces=["苹果"],
            dirty_surfaces=["苹果"],
            type_surfaces=["苹果"],
            occ_surfaces=["苹果"],
            rel_surfaces=["苹果"],
        )
        base[field] = ["苹果", marker]
        if evaluate_marker_sentinel(**base)["passed"]:
            raise ProbeError(f"marker leak into {field} not caught")


def selftest_cohort_contamination_teeth() -> None:
    if cohort_contaminated(("苹果", "银行", "人", "时间")):
        raise ProbeError("clean lexical cohort wrongly flagged contaminated")
    if not cohort_contaminated(("苹果", "，", "人")):
        raise ProbeError("punctuation in cohort not caught")
    if not cohort_contaminated(("苹果", "我", "人")):
        raise ProbeError("closed-class in cohort not caught")


def selftest_insufficient_candidates_teeth() -> None:
    pts = [_synthetic_point(0.40, None, 200, True)]
    if (
        decide_point_verdict(pts, 0, cohort_size=5)
        != "inconclusive_insufficient_lexical_candidates"
    ):
        raise ProbeError("too-few candidates not classified insufficient")
    if decide_point_verdict(pts, 0, cohort_size=50) != "inconclusive_baseline_only":
        raise ProbeError("sufficient baseline misclassified")


def selftest_closed_class_fingerprint() -> None:
    tampered = dict(COHORT_CLOSED_CLASS)
    tampered["苹果"] = "noun_LEAK"  # appending a content word must change the fp
    fp = hashlib.sha256(
        json.dumps(tampered, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]
    if fp == CLOSED_CLASS_FINGERPRINT:
        raise ProbeError("closed-class fingerprint did not change on tamper")


def selftest_checkpoint_only_not_verdict() -> None:
    # A checkpoint slice (official=False) must be inconclusive_checkpoint_only,
    # never a baseline/trend verdict — even with a perfect collapse curve. Only
    # OFFICIAL points form the verdict subsequence.
    pts = [
        _synthetic_point(0.40, None, 300, True, member=1000, official=False),  # 2k checkpoint
        _synthetic_point(0.40, None, 300, True, member=1000, official=True),   # official baseline
        _synthetic_point(0.34, 0.40, 200, True, member=1100, official=True),   # official #2
        _synthetic_point(0.30, 0.20, 120, True, member=1200, official=True),   # official #3
    ]
    if decide_point_verdict(pts, 0, cohort_size=50) != "inconclusive_checkpoint_only":
        raise ProbeError("checkpoint slice did not get checkpoint_only verdict")
    if decide_point_verdict(pts, 1, cohort_size=50) != "inconclusive_baseline_only":
        raise ProbeError("first official point is not baseline_only")
    if decide_point_verdict(pts, 2, cohort_size=50) != "inconclusive":
        raise ProbeError("2nd official (churn trend incomplete) is not inconclusive")
    if decide_point_verdict(pts, 3, cohort_size=50) != "positive_signal_with_store_relief":
        raise ProbeError("3rd official trend point misclassified")


def selftest_resume_gap_not_trend() -> None:
    # An official point tainted by a between-milestone resume gap must NOT emit a
    # trend verdict — its churn baseline is the gap cursor, not the prior official.
    pts = [
        _synthetic_point(0.40, None, 300, True, member=1000, official=True),
        _synthetic_point(0.34, 0.40, 200, True, member=1100, official=True),
        _synthetic_point(0.30, 0.20, 120, True, member=1200, official=True),
    ]
    if decide_point_verdict(pts, 2, cohort_size=50) not in (
        "positive_signal", "positive_signal_with_store_relief"
    ):
        raise ProbeError("sanity: gap-free positive curve is not positive")
    pts[2]["resume_gap"] = {"detected": True, "from_milestone": 10000, "to_cursor": 24000}
    if decide_point_verdict(pts, 2, cohort_size=50) != "inconclusive_resume_gap":
        raise ProbeError("resume-gap official not downgraded from a positive trend")


def _resume_fingerprints_match(partial: Dict) -> bool:
    """A resume may only continue under the SAME cohort filter + closed class."""

    return (
        partial.get("cohort_filter_fingerprint") == COHORT_FILTER_FINGERPRINT
        and partial.get("closed_class_fingerprint") == CLOSED_CLASS_FINGERPRINT
    )


def selftest_resume_fingerprint_teeth() -> None:
    good = {
        "cohort_filter_fingerprint": COHORT_FILTER_FINGERPRINT,
        "closed_class_fingerprint": CLOSED_CLASS_FINGERPRINT,
    }
    if not _resume_fingerprints_match(good):
        raise ProbeError("matching fingerprints wrongly rejected on resume")
    for field in ("cohort_filter_fingerprint", "closed_class_fingerprint"):
        bad = dict(good)
        bad[field] = "deadbeefdeadbeef"
        if _resume_fingerprints_match(bad):
            raise ProbeError(f"changed {field} not rejected on resume")


SELFTESTS = (
    ("death_shape", selftest_death_shape),
    ("positive_signal", selftest_positive_signal),
    ("member_plateau_but_churn_high", selftest_member_plateau_but_churn_high),
    ("type_slope_down_but_floor_29", selftest_type_slope_down_but_floor_29),
    ("baseline_only_wording", selftest_baseline_only_wording),
    ("cohort_lock_teeth", selftest_cohort_lock_teeth),
    ("marker_sentinel_not_in_verdict", selftest_marker_sentinel_not_in_verdict),
    ("marker_leak_tamper", selftest_marker_leak_tamper),
    ("cohort_contamination_teeth", selftest_cohort_contamination_teeth),
    ("insufficient_candidates_teeth", selftest_insufficient_candidates_teeth),
    ("closed_class_fingerprint", selftest_closed_class_fingerprint),
    ("resume_fingerprint_teeth", selftest_resume_fingerprint_teeth),
    ("checkpoint_only_not_verdict", selftest_checkpoint_only_not_verdict),
    ("resume_gap_not_trend", selftest_resume_gap_not_trend),
)


# ---------------------------------------------------------------------------
# The run
# ---------------------------------------------------------------------------

def run_probe(
    milestones: Tuple[int, ...], bucket: int, provider,
    resume: bool = False, lock_at: int = OFFICIAL_LOCK_MILESTONE,
) -> Dict:
    from weilan.runtime.scheduler import (
        FrameStreamScheduler,
        STREAM_STATE_NAME,
        TYPE_STORE_NAME,
    )

    work_dir = DEFAULT_STORE_PATH.parent / "m6b_entry1_work"
    type_path = work_dir / TYPE_STORE_NAME
    largest = max(milestones)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    cohort: Tuple[str, ...] = ()
    cohort_locked_at: Optional[int] = None
    marker_surfaces: List[str] = []
    points: List[Dict] = []
    completed: List[int] = []
    prev_struct: Optional[Dict] = None
    prev_rows: Optional[Dict] = None
    streamed: List[str] = []
    start_cursor = 0
    gap_pending: Optional[Dict] = None

    if resume:
        partial = _load_partial_for_resume(milestones)
        if not (work_dir / STREAM_STATE_NAME).exists():
            raise ProbeError("--resume: partial found but work store missing; cannot rebuild the life")
        scheduler = FrameStreamScheduler(work_dir, provider=provider)
        completed = [int(m) for m in partial["milestones_completed"]]
        # work_store persists per-frame (PERSIST_INTERVAL), so its cursor may LEAD
        # the last milestone checkpoint when killed BETWEEN milestones. Resume from
        # the work_store's real position; require only that it is >= the last
        # completed milestone (behind that = corrupt) and < the largest target.
        # No official cohort is locked before the official milestone, so continuing
        # from a between-milestone cursor cannot desync the verdict subsequence.
        start_cursor = int(scheduler.cursor)
        if start_cursor < max(completed):
            raise ProbeError(
                f"--resume: work store cursor {start_cursor} is behind latest completed "
                f"milestone {max(completed)} (corrupt/mismatched store)"
            )
        if start_cursor >= max(milestones):
            raise ProbeError(
                f"--resume: work store cursor {start_cursor} already at/past largest "
                f"milestone {max(milestones)} (nothing to continue)"
            )
        lc = partial["locked_cohort_lexical_candidate"]
        cohort = tuple(lc["surfaces"])
        cohort_locked_at = lc["locked_at"]
        marker_surfaces = list(partial["marker_sentinel_surfaces"])
        points = list(partial["points"])
        streamed = list(scheduler.texts)
        if cohort:
            prev_struct = cohort_cluster_structure(scheduler, cohort)
            prev_rows = persisted_cohort_rows(type_path, cohort)
        # resume-gap guard: work_store persists per-frame and may LEAD the last
        # completed milestone. If so, the next official interval's churn baseline
        # is this between-milestone cursor, not the prior official milestone — the
        # trend denominator silently shortened. Tag the next official point so its
        # verdict downgrades to inconclusive_resume_gap (never a silent trend).
        if start_cursor > max(completed):
            gap_pending = {
                "detected": True,
                "from_milestone": max(completed),
                "to_cursor": start_cursor,
            }
            print(
                f"resume GAP: work_store cursor {start_cursor} > last milestone "
                f"{max(completed)}; next official verdict -> inconclusive_resume_gap",
                flush=True,
            )
        print(f"resumed at cursor={start_cursor}, completed={completed}", flush=True)
    else:
        shutil.rmtree(work_dir, ignore_errors=True)
        work_dir.mkdir(parents=True, exist_ok=True)
        scheduler = FrameStreamScheduler(work_dir, provider=provider)

    write_meter = WriteMeter()
    if cohort:
        write_meter.cohort = set(cohort)
    with write_meter:
        for index, text in enumerate(leipzig_stream(largest)):
            if index < start_cursor:
                continue
            streamed.append(text)
            scheduler.step(text)
            done = index + 1
            if done % bucket == 0:
                print(f"  [stream] {done}/{largest}", flush=True)
            if done in milestones and done not in completed:
                scheduler.flush()
                scheduler.recluster()
                is_official = done >= lock_at
                if is_official and cohort_locked_at is None:
                    cohort = lock_cohort(scheduler, DEFAULT_K)
                    cohort_locked_at = done
                    marker_surfaces = top_marker_surfaces(scheduler)
                    write_meter.cohort = set(cohort)
                markers_for_point = (
                    marker_surfaces if marker_surfaces else top_marker_surfaces(scheduler)
                )
                point = capture_point(
                    done, scheduler, type_path, cohort, markers_for_point,
                    prev_struct, prev_rows, write_meter, official=is_official,
                )
                if is_official and gap_pending is not None:
                    point["resume_gap"] = gap_pending
                    gap_pending = None  # only the FIRST resume official is tainted
                points.append(point)
                point["verdict"] = decide_point_verdict(
                    points, len(points) - 1, cohort_size=len(cohort)
                )
                if is_official:
                    prev_struct = cohort_cluster_structure(scheduler, cohort)
                    prev_rows = persisted_cohort_rows(type_path, cohort)
                    write_meter.reset_window()
                completed.append(done)
                _checkpoint(
                    milestones, bucket, cohort, cohort_locked_at, marker_surfaces,
                    points, cursor=done, completed=completed,
                )
    scheduler.finalize()

    result = _checkpoint(
        milestones, bucket, cohort, cohort_locked_at, marker_surfaces, points,
        cursor=largest, completed=completed, final=True,
    )
    real, slope, top_over_median = is_real_zipf(streamed)
    committed = committed_1k_texts()
    overlap = min(len(streamed), len(committed))
    result["zipf"] = {
        "real": real,
        "loglog_slope": round(slope, 4),
        "top_over_median": round(top_over_median, 2),
        "committed_prefix_len": overlap,
        "committed_prefix_matches": list(streamed[:overlap]) == list(committed[:overlap]),
    }
    OUTPUT_PATH.write_text(
        json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    shutil.rmtree(work_dir, ignore_errors=True)
    return result


def capture_point(
    scale, scheduler, type_path, cohort, marker_surfaces,
    prev_struct, prev_rows, write_meter, official,
) -> Dict:
    # RSS sampled FIRST (before the floor clone allocates) so it reflects the
    # live stream's footprint, not the throwaway floor scorer. Observation only.
    rss_cur, rss_peak, _rss_reason = process_rss_sample()
    # Background panels are captured at every point (checkpoint OR official):
    # they are observation, not verdict.
    rank_pan = rank_band_panel(scheduler, DEFAULT_K)
    audit = structural_exclusion_audit(scheduler)
    sentinel = marker_sentinel_from_state(scheduler, type_path, marker_surfaces)
    correct, scoreable = score_floor(scheduler)
    floor_held = correct >= QUALITY_FLOOR
    type_bytes = type_path.stat().st_size if type_path.exists() else 0
    point = {
        "scale": scale,
        "official": official,
        "memory": {
            "rss_mb": round(rss_cur / 1048576, 1) if rss_cur else None,
            "rss_peak_mb": round(rss_peak / 1048576, 1) if rss_peak else None,
        },
        "rank_band_all": rank_pan,
        "structural_exclusion_audit": audit,
        "marker_null_sentinel": sentinel,
        "quality": {
            "floor": f"{correct}/{scoreable}",
            "floor_correct": correct,
            "floor_scoreable": scoreable,
            "floor_held": floor_held,
        },
    }
    if not official:
        # Checkpoint slice (2k/5k): provisional cohort, EXPLICITLY not for verdict.
        prov = lock_cohort(scheduler, DEFAULT_K)
        point["provisional_cohort"] = {
            "surfaces": list(prov),
            "size": len(prov),
            "not_used_for_verdict": True,
        }
        point["cohort"] = None
        point["churn"] = None
        point["store_io"] = {
            "type_store_bytes": type_bytes,
            "backend_write_window_seconds": None,
        }
        return point
    # Official point (>= lock milestone): the locked cohort + churn drive verdict.
    cohort_pan = cohort_panel(scheduler, cohort)
    cur_struct = cohort_cluster_structure(scheduler, cohort)
    l1 = l1_identity_churn(prev_struct, cur_struct)
    cur_rows = persisted_cohort_rows(type_path, cohort)
    l2 = l2_row_churn(prev_rows, cur_rows)
    l3 = write_meter.window_snapshot()
    point["cohort"] = cohort_pan
    point["churn"] = {"L1_identity": l1, "L2_raw_persisted_row": l2, "L3_window_write": l3}
    point["store_io"] = {
        "type_store_bytes": type_bytes,
        "backend_write_window_seconds": l3["write_seconds"],
    }
    return point


def _checkpoint(
    milestones, bucket, cohort, locked_at, markers, points, cursor, completed, final=False
) -> Dict:
    result = {
        "version": "m6b_entry1_probe.v1" if final else "m6b_entry1_probe.partial",
        "milestones": list(milestones),
        "milestones_completed": list(completed),
        "cursor": cursor,
        "bucket": bucket,
        "locked_cohort_lexical_candidate": {
            "locked_at": locked_at,
            "k": DEFAULT_K,
            "surfaces": list(cohort),
            "top_subset": list(cohort[:TOP_SUBSET]),
        },
        "closed_class_version": CLOSED_CLASS_VERSION,
        "closed_class_fingerprint": CLOSED_CLASS_FINGERPRINT,
        "cohort_filter_fingerprint": COHORT_FILTER_FINGERPRINT,
        "marker_sentinel_surfaces": list(markers),
        "points": points,
    }
    OUTPUT_PATH.write_text(
        json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    return result


def _load_partial_for_resume(milestones: Tuple[int, ...]) -> Dict:
    """Load + validate a partial for --resume. Refuses across a changed cohort
    filter (fingerprint mismatch) or a different milestone plan — a resume may
    only continue the SAME life under the SAME verdict machinery."""

    if not OUTPUT_PATH.exists():
        raise ProbeError(f"--resume: no partial at {OUTPUT_PATH}")
    partial = json.loads(OUTPUT_PATH.read_text(encoding="utf-8"))
    if partial.get("version") != "m6b_entry1_probe.partial":
        raise ProbeError("--resume only accepts a partial checkpoint, not a completed artifact")
    if not _resume_fingerprints_match(partial):
        raise ProbeError(
            "--resume refused: cohort filter fingerprint changed "
            f"(partial cohort_filter={partial.get('cohort_filter_fingerprint')} "
            f"closed_class={partial.get('closed_class_fingerprint')}; "
            f"now cohort_filter={COHORT_FILTER_FINGERPRINT} closed_class={CLOSED_CLASS_FINGERPRINT}); "
            "the eligibility filter was edited — start fresh, do not forge one verdict across two filters"
        )
    if partial.get("milestones") != list(milestones):
        raise ProbeError("--resume refused: milestone plan differs from the partial")
    if not partial.get("milestones_completed"):
        raise ProbeError("--resume: partial has no completed milestone to continue from")
    return partial


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_nonvacuous(result: Dict) -> None:
    if not result["points"]:
        raise ProbeError("no milestone points captured")
    officials = [p for p in result["points"] if p.get("official")]
    if not officials:
        raise ProbeError("no official point reached (cohort never locked at the lock milestone)")
    cohort = result["locked_cohort_lexical_candidate"]["surfaces"]
    if not cohort:
        raise ProbeError("official cohort empty (no lexical candidate crossed the gate)")
    # cohort contamination tooth: top-20 must be lexical candidates only.
    contaminants = [s for s in cohort[:TOP_SUBSET] if exclusion_reason(s) is not None]
    if contaminants:
        raise ProbeError(
            f"cohort top-20 contaminated by structural surfaces: {contaminants}"
        )
    first_official = officials[0]["verdict"]
    if first_official not in (
        "inconclusive_baseline_only",
        "inconclusive_insufficient_lexical_candidates",
    ):
        raise ProbeError(f"first official verdict must be baseline/insufficient, got {first_official}")
    for point in result["points"]:
        verdict = str(point["verdict"])
        if "collapse_confirmed" in verdict:
            raise ProbeError("collapse_confirmed must not appear at entry scale")
        # checkpoint slices (2k/5k) must never emit a verdict beyond checkpoint_only.
        if not point.get("official") and verdict != "inconclusive_checkpoint_only":
            raise ProbeError(
                f"checkpoint slice {point['scale']} verdict must be checkpoint_only, got {verdict}"
            )
        # resume-gap official points must not silently emit a trend verdict.
        if point.get("resume_gap") and verdict != "inconclusive_resume_gap":
            raise ProbeError(
                f"resume_gap official {point['scale']} not downgraded: {verdict}"
            )
        if not point["marker_null_sentinel"]["passed"]:
            raise ProbeError(
                f"marker leaked into type_store at scale {point['scale']}: "
                f"{point['marker_null_sentinel']}"
            )


def check_cohort_locked(result: Dict) -> None:
    """The cohort surfaces are fixed; every point's per_surface keys must be a
    subset of the locked set (no moving goalposts)."""

    locked = set(result["locked_cohort_lexical_candidate"]["surfaces"])
    for point in result["points"]:
        if not point.get("official"):
            continue  # checkpoint slices carry only a provisional cohort
        used = set(point["cohort"]["per_surface"].keys())
        if used != locked:
            raise ProbeError(
                f"cohort drifted at scale {point['scale']}: {used ^ locked}"
            )


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def parse_argv(argv: List[str]) -> Tuple[Tuple[int, ...], int, bool, int]:
    milestones, bucket, resume = DEFAULT_MILESTONES, DEFAULT_BUCKET, False
    lock_at = OFFICIAL_LOCK_MILESTONE
    for index, arg in enumerate(argv):
        if arg == "--smoke":
            milestones, bucket, lock_at = SMOKE_MILESTONES, SMOKE_BUCKET, SMOKE_LOCK
        elif arg == "--milestones" and index + 1 < len(argv):
            milestones = tuple(int(x) for x in argv[index + 1].split(","))
        elif arg == "--bucket" and index + 1 < len(argv):
            bucket = int(argv[index + 1])
        elif arg == "--lock-at" and index + 1 < len(argv):
            lock_at = int(argv[index + 1])
        elif arg == "--resume":
            resume = True
    return milestones, bucket, resume, lock_at


def print_report(result: Dict) -> None:
    cohort = result["locked_cohort_lexical_candidate"]
    print(
        f"\nlocked_cohort_lexical_candidate: k={cohort['k']} locked_at={cohort['locked_at']}"
        f"\n  top20={cohort['top_subset']}"
    )
    print(f"  closed_class_fingerprint={result.get('closed_class_fingerprint')}")
    if result["points"]:
        audit = result["points"][-1].get("structural_exclusion_audit", {}).get("by_reason", {})
        for reason in sorted(audit):
            top = [d["surface"] for d in audit[reason][:8]]
            print(f"  excluded[{reason}]: {top}")
    for point in result["points"]:
        ql = point["quality"]
        sen = point["marker_null_sentinel"]
        tag = "official" if point.get("official") else "checkpoint"
        print(f"\n[{point['scale']}] ({tag}) verdict={point['verdict']}")
        if point.get("official"):
            co = point["cohort"]
            ch = point["churn"]
            print(
                f"  cohort: types={co['total_type_count']} members={co['total_member_count']} "
                f"per_occ={co['per_occurrence_type_count']}"
            )
            print(
                f"  churn L1: birth={ch['L1_identity']['new_cluster_birth_rate']} "
                f"growth={ch['L1_identity']['anchored_cluster_growth_slope']} "
                f"rank_assist={ch['L1_identity']['anchored_rank_stability_assist']}"
            )
            print(
                f"  churn L2: overall={ch['L2_raw_persisted_row']['overall']} | "
                f"L3: member_rows={ch['L3_window_write']['cohort_member_rows']} "
                f"dirty={ch['L3_window_write']['dirty_surface_writes']}"
            )
        else:
            prov = point["provisional_cohort"]
            print(
                f"  provisional_cohort: size={prov['size']} (not_used_for_verdict) "
                f"top={prov['surfaces'][:8]}"
            )
        mem = point.get("memory", {})
        print(f"  quality floor={ql['floor']} held={ql['floor_held']}  "
              f"marker_sentinel passed={sen['passed']}  "
              f"rss={mem.get('rss_mb')}MB peak={mem.get('rss_peak_mb')}MB")
    zipf = result.get("zipf", {})
    print(
        f"\nzipf real={zipf.get('real')} slope={zipf.get('loglog_slope')} "
        f"committed_prefix_matches={zipf.get('committed_prefix_matches')}"
    )


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    floor_breakdown_only = "--floor-breakdown" in argv
    milestones, bucket, resume, lock_at = parse_argv(argv)

    print("== M6b-ENTRY-1: high-frequency peak/collapse entry probe ==")

    if floor_breakdown_only:
        if not SOURCE_PATH.exists():
            print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
            return 1
        provider = default_provider()
        print(f"provider: {provider.provider_kind}")
        if provider.provider_kind.startswith("hash_fallback"):
            print("RESULT: FAIL (real embedding model unavailable)")
            return 1
        try:
            breakdown = run_floor_breakdown_probe(provider)
        except ProbeError as failure:
            print(f"RESULT: FAIL ({failure})")
            return 1
        print(f"overall: {breakdown['overall']}")
        for group, score in breakdown["by_group"].items():
            print(f"  {group}: {score}")
        print(f"failed_items: {len(breakdown['failed_items'])}")
        print(f"[artifact] {FLOOR_BREAKDOWN_PATH}")
        print("RESULT: FLOOR BREAKDOWN COMPLETE")
        return 0

    failures: List[str] = []
    for name, selftest in SELFTESTS:
        try:
            selftest()
            print(f"[self-test] {name}: PASS")
        except ProbeError as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    if failures:
        print(f"\nRESULT: FAIL ({len(failures)} self-test problems — machinery not trustworthy)")
        for failure in failures:
            print(f"  - {failure}")
        return 1

    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real embedding model unavailable; probe needs real Zipf geometry)")
        return 1
    print(f"milestones={milestones} bucket={bucket} resume={resume} lock_at={lock_at}")

    # WALL-1 store write optimizations (delta checkpoint / occurrence reuse /
    # checksum manifest) are sqlite-only; the default json backend full-writes
    # O(N^2) and is the wall here. Switch to sqlite for the run. Active window /
    # recurrence externalization are NOT enabled — those are a 10^6 memory bound
    # (10k-100k full history is a few MB) and conflict with the floor clone's
    # texts[index]. WALL-1's invariant is bit-equal stores, so cohort/churn/
    # verdict are unchanged; only the write path gets faster.
    import weilan.memory.storage_backend as sb
    sb.set_backend("sqlite")
    try:
        result = run_probe(milestones, bucket, provider, resume=resume, lock_at=lock_at)
    finally:
        sb.set_backend("json")
    print_report(result)

    print()
    checks = (
        ("nonvacuous", lambda: check_nonvacuous(result)),
        ("cohort_locked", lambda: check_cohort_locked(result)),
    )
    for name, action in checks:
        try:
            action()
            print(f"[check] {name}: PASS")
        except ProbeError as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    print(f"\n[artifact] {OUTPUT_PATH}")
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    verdicts = [p["verdict"] for p in result["points"]]
    print(f"RESULT: PROBE COMPLETE — verdicts {verdicts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
