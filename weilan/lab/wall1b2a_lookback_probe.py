"""WALL-1b-2a: lookback-depth probe — measure active-window W from real reaches.

Diagnostic, NOT a run_all gate (like m6a_compute_profile / storage_delta_perf_smoke).
It streams a deterministic Leipzig prefix through an instrumented scheduler and
records every reach into history, tagging each with the mechanism that made it
and classifying it as:

  * resident   — the live forward path; recency-sensitive; must be in RAM now.
  * on-demand  — cold-start rebuild (sequential), recluster (random old index),
                 recurrence-by-key (full per-key set); satisfiable by sqlite query.

W (the texts/token_layers active window) is bounded ONLY by the resident reaches.
The probe's job is to MEASURE observed_max_depth per mechanism and confirm or
refute the code-read hypothesis (see specs/M6a_wall1b2a_lookback_probe_design.md)
that the forward path never indexes past texts/token_layers, so the texts window
can be shallow while recluster + cold-start ride on-demand query.

It answers the four declared questions:
  Q1  M4a resume / no-future-leak: how deep does cold-start rebuild read, and
      does the forward path ever read the future (or any past texts)?
  Q2  M4b same-sentence-different-history recall: how old are the members that
      drive a recall verdict (and through which store)?
  Q3  M4c / M3e distinct-source recurrence: how far back do the lineage sources
      of a recall-eligible record span?
  Q4  if only the last W frames of texts/token_layers stay resident, which paths
      would be missing data (i.e. which must become on-demand query)?

Run:
    python -m weilan.lab.wall1b2a_lookback_probe
    python -m weilan.lab.wall1b2a_lookback_probe --frames 1200
"""

import json
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.language_ingress.embedding_provider import default_provider
from weilan.runtime.scheduler import (
    PERSIST_INTERVAL,
    RECLUSTER_INTERVAL,
    FrameStreamScheduler,
)
from weilan.semantic_competition.recurrence import candidate_content_key

DEFAULT_FRAMES = 800

# Mechanism -> classification. resident reaches bound W; on-demand reaches do not
# (they ride sqlite query); store-mediated reaches touch a different store than the
# texts/token_layers active window, so they do not bound the texts W either.
CLASSIFICATION = {
    "forward": "resident",
    "recluster": "on-demand",
    "rebuild": "on-demand",
    "persist": "write-path(checkpoint; delta-handled in 1b-1/1.5)",
    "m4b_recall": "store-mediated(type_store)",
    "m3e_recurrence": "store-mediated(recurrence_refs/lineage)",
}

# Which mechanisms actually reach into texts/token_layers (the 1b-2c window target).
TEXTS_REACHING = {"forward", "recluster", "rebuild", "persist"}


class ProbeFailure(Exception):
    """Raised when the probe's own teeth/determinism checks do not hold."""


def _parse_index(ref: object) -> Optional[int]:
    digits = "".join(ch for ch in str(ref) if ch.isdigit())
    return int(digits) if digits else None


class _TrackedList:
    """List proxy that reports element access (by index or iteration) to its owner.

    Only reads are reported; append/len/etc. delegate untouched. Semantics are
    bit-identical to the underlying list (the probe's no-side-effect contract).
    """

    def __init__(self, data: list, owner: "_LookbackScheduler", name: str) -> None:
        self.data = data
        self._owner = owner
        self._name = name

    def __getitem__(self, index):
        if isinstance(index, int):
            self._owner._note_texts_reach(self._name, index)
        return self.data[index]

    def __iter__(self):
        for i, value in enumerate(self.data):
            self._owner._note_texts_reach(self._name, i)
            yield value

    def __len__(self):
        return len(self.data)

    def append(self, value):
        self.data.append(value)

    def __eq__(self, other):
        if isinstance(other, _TrackedList):
            return self.data == other.data
        return self.data == other

    def __repr__(self):
        return repr(self.data)


class _LookbackScheduler(FrameStreamScheduler):
    """Scheduler that records every reach into history with its mechanism + depth.

    depth is measured from the newest appended frame (the frontier): depth = 0 is
    the current frame, depth = k is k frames back. A future read would be negative
    and is recorded as such so no-future-leak is checkable.
    """

    def __init__(self, *args, **kwargs) -> None:
        self.events: List[dict] = []
        self._phase = "rebuild"          # __init__ runs the cold-start rebuild
        self._track_texts = False
        super().__init__(*args, **kwargs)
        # Wrap the history lists AFTER the rebuild so forward/recluster reaches are
        # tracked through the proxy; the rebuild itself was tracked via _ingest_online.
        self.texts = _TrackedList(self.texts, self, "texts")
        self.token_layers = _TrackedList(self.token_layers, self, "token_layers")
        self._track_texts = True
        self._phase = "idle"

    # --- frontier / recording -------------------------------------------------

    def _frontier(self) -> int:
        return len(self.texts) - 1

    def _note_texts_reach(self, container: str, index: int) -> None:
        if not self._track_texts or self._phase == "idle":
            return
        frontier = self._frontier()
        self.events.append(
            {
                "mechanism": self._phase,
                "container": container,
                "index": int(index),
                "frontier": int(frontier),
                "depth": int(frontier - index),
            }
        )

    # --- phase-tagged overrides ----------------------------------------------

    def step(self, text: str):
        self._phase = "forward"
        try:
            return super().step(text)
        finally:
            self._phase = "idle"

    def recluster(self) -> None:
        prev = self._phase
        self._phase = "recluster"
        try:
            super().recluster()
        finally:
            self._phase = prev

    def _persist(self) -> None:
        # The checkpoint write serializes the stores. Under the JSON full-write
        # backend it iterates the whole history; that is the WRITE path (delta-ized
        # in 1b-1/1.5, externalized in 1b-2c), not the live competition read — so it
        # gets its own phase and does not bound the resident window.
        prev = self._phase
        self._phase = "persist"
        try:
            super()._persist()
        finally:
            self._phase = prev

    def _ingest_online(self, index: int, text: str, tokens) -> None:
        # During __init__ this loop replays the whole persisted history to rebuild
        # the online former — the cold-start rebuild reach (Q1). frontier here is the
        # full persisted length (texts is still the plain list during __init__).
        if self._phase == "rebuild":
            frontier = len(self.texts) - 1
            self.events.append(
                {
                    "mechanism": "rebuild",
                    "container": "token_layers",
                    "index": int(index),
                    "frontier": int(frontier),
                    "depth": int(frontier - index),
                }
            )
        return super()._ingest_online(index, text, tokens)

    def _recall_assignments(self, text: str, frame_ref: str):
        assignments = super()._recall_assignments(text, frame_ref)
        # Q2: how old are the members of the types considered for this sentence's
        # surfaces? These come from member_occurrences (the type store), never from
        # self.texts — so this depth is store-mediated, not a texts-W constraint.
        if assignments:
            surfaces = {a.surface for a in assignments}
            oldest: Optional[int] = None
            for type_rec in self.type_records:
                if type_rec.surface not in surfaces:
                    continue
                for ref in type_rec.member_refs:
                    occ = self.member_occurrences.get(ref)
                    if occ is None:
                        continue
                    si = int(occ.sentence_index)
                    oldest = si if oldest is None else min(oldest, si)
            if oldest is not None:
                frontier = self._frontier()
                self.events.append(
                    {
                        "mechanism": "m4b_recall",
                        "container": "type_store/member_occurrences",
                        "index": oldest,
                        "frontier": int(frontier),
                        "depth": int(frontier - oldest),
                    }
                )
        return assignments

    def _recall_supports(self, candidates) -> Dict[str, float]:
        supports = super()._recall_supports(candidates)
        # Q3: for each candidate that actually drew recall support (i.e. its record
        # is recall-eligible: distinct sources >= RECALL_MIN_SOURCES), how far back
        # do the lineage sources span? Reaches records.lineage / recurrence_refs,
        # never self.texts.
        if supports:
            frontier = self._frontier()
            for cand in candidates:
                if cand.candidate_id not in supports:
                    continue
                record = self.records.get(candidate_content_key(cand))
                if record is None:
                    continue
                idxs = [
                    _parse_index(entry.sentence_ref) for entry in record.lineage
                ]
                idxs = [i for i in idxs if i is not None]
                if idxs:
                    oldest = min(idxs)
                    self.events.append(
                        {
                            "mechanism": "m3e_recurrence",
                            "container": "records.lineage",
                            "index": int(oldest),
                            "frontier": int(frontier),
                            "depth": int(frontier - oldest),
                            "distinct_sources": len(set(idxs)),
                        }
                    )
        return supports


class _TeethScheduler(_LookbackScheduler):
    """Mutation: force the forward path to read a past frame. The probe MUST catch
    it as a resident reach at the injected depth — otherwise the probe is vacuous."""

    INJECT_DEPTH = 3

    def step(self, text: str):
        result = super().step(text)  # appends current frame; frontier is now this frame
        if len(self.texts) > self.INJECT_DEPTH:
            self._phase = "forward"
            try:
                # deliberate forward-path past read at exactly INJECT_DEPTH back
                _ = self.texts[len(self.texts) - 1 - self.INJECT_DEPTH]
            finally:
                self._phase = "idle"
        return result


def _run_stream(texts: Sequence[str], provider, work: Path) -> List[dict]:
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    scheduler = _LookbackScheduler(work, provider=provider)
    for text in texts:
        scheduler.step(text)
    scheduler.finalize()
    events = list(scheduler.events)
    # Cold-start rebuild reach (Q1): resume over the same stores; __init__ records
    # the rebuild events.
    resumed = _LookbackScheduler(work, provider=provider)
    events.extend(e for e in resumed.events if e["mechanism"] == "rebuild")
    return events


def _aggregate(events: Sequence[dict]) -> Dict[str, dict]:
    by_mech: Dict[str, List[dict]] = {}
    for event in events:
        by_mech.setdefault(event["mechanism"], []).append(event)
    out: Dict[str, dict] = {}
    for mech, evs in sorted(by_mech.items()):
        depths = [e["depth"] for e in evs]
        out[mech] = {
            "classification": CLASSIFICATION.get(mech, "unknown"),
            "reaches_texts_window": mech in TEXTS_REACHING,
            "event_count": len(evs),
            "observed_max_depth": max(depths),
            "observed_min_depth": min(depths),
            "future_reads": sum(1 for d in depths if d < 0),
        }
    return out


def _teeth_check(provider, work: Path) -> dict:
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    scheduler = _TeethScheduler(work, provider=provider)
    for i in range(12):
        scheduler.step(f"测试 句子 第 {i} 个")
    scheduler.finalize()
    forward_reads = [
        e for e in scheduler.events
        if e["mechanism"] == "forward" and e["container"] == "texts"
    ]
    caught = any(e["depth"] == _TeethScheduler.INJECT_DEPTH for e in forward_reads)
    if not caught:
        raise ProbeFailure(
            "teeth check: injected forward past-read at depth "
            f"{_TeethScheduler.INJECT_DEPTH} was not recorded — probe is vacuous "
            f"(forward texts reads seen: {[e['depth'] for e in forward_reads]})"
        )
    return {"injected_depth": _TeethScheduler.INJECT_DEPTH, "caught": True}


def _w_bound(aggregate: Dict[str, dict]) -> dict:
    resident = {
        mech: data
        for mech, data in aggregate.items()
        if data["classification"] == "resident"
    }
    resident_max = max((d["observed_max_depth"] for d in resident.values()), default=0)
    on_demand_texts = sorted(
        mech for mech, data in aggregate.items()
        if data["reaches_texts_window"] and data["classification"] == "on-demand"
    )
    return {
        "observed_max_depth_resident": resident_max,
        "resident_mechanisms": sorted(resident.keys()),
        "texts_window_lower_bound_frames": resident_max,
        "paths_needing_on_demand_query": on_demand_texts,
        "note": (
            "W_texts >= observed_max_depth_resident; minimum_floor + safety margin "
            "are user rulings for 1b-2c (this probe sets neither)."
        ),
    }


def _answers(aggregate: Dict[str, dict], wbound: dict) -> dict:
    def depth_of(mech: str) -> Optional[int]:
        return aggregate[mech]["observed_max_depth"] if mech in aggregate else None

    return {
        "Q1_resume_rebuild_and_no_future_leak": {
            "rebuild_observed_max_depth": depth_of("rebuild"),
            "rebuild_classification": "on-demand (sequential full-history replay)",
            "forward_texts_observed_max_depth": (
                aggregate["forward"]["observed_max_depth"]
                if "forward" in aggregate else 0
            ),
            "any_future_reads": sum(
                d.get("future_reads", 0) for d in aggregate.values()
            ),
        },
        "Q2_m4b_recall_flip_depth": {
            "observed_max_depth": depth_of("m4b_recall"),
            "via": "type_store/member_occurrences (NOT texts) — not a texts-W bound",
        },
        "Q3_m3e_distinct_source_recurrence_depth": {
            "observed_max_depth": depth_of("m3e_recurrence"),
            "via": "records.lineage / recurrence_refs (1b-2d target) — not a texts-W bound",
        },
        "Q4_paths_missing_data_under_window_W": {
            "resident_into_texts_window": wbound["resident_mechanisms"],
            "must_become_on_demand_query": wbound["paths_needing_on_demand_query"],
            "texts_window_lower_bound_frames": wbound["texts_window_lower_bound_frames"],
        },
    }


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = list(sys.argv[1:] if argv is None else argv)
    frames = DEFAULT_FRAMES
    if "--frames" in args:
        frames = int(args[args.index("--frames") + 1])

    print("== WALL-1b-2a: lookback-depth probe (measure active-window W) ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    if frames <= 0:
        print("RESULT: FAIL (--frames must be positive)")
        return 1

    provider = default_provider()
    texts = tuple(leipzig_stream(frames))
    if len(texts) != frames:
        print(f"RESULT: FAIL (loaded {len(texts)} Leipzig frames, wanted {frames})")
        return 1

    root = Path(tempfile.mkdtemp(prefix="wall1b2a_lookback_"))
    print(
        f"provider={provider.provider_kind} frames={frames} "
        f"persist_interval={PERSIST_INTERVAL} recluster_interval={RECLUSTER_INTERVAL}"
    )

    failures: List[str] = []
    try:
        teeth = _teeth_check(provider, root / "teeth")
        print(f"[check] probe_has_teeth: PASS (caught forward read at depth {teeth['injected_depth']})")
    except ProbeFailure as exc:
        failures.append(str(exc))
        print(f"[check] probe_has_teeth: FAIL - {exc}")
        teeth = {"caught": False}

    aggregate: Dict[str, dict] = {}
    wbound: dict = {}
    answers: dict = {}
    if not failures:
        events = _run_stream(texts, provider, root / "stream")
        if not events:
            failures.append("no history-reach events recorded — probe is vacuous")
        else:
            aggregate = _aggregate(events)
            wbound = _w_bound(aggregate)
            answers = _answers(aggregate, wbound)

    report = {
        "frames": frames,
        "persist_interval": PERSIST_INTERVAL,
        "recluster_interval": RECLUSTER_INTERVAL,
        "teeth": teeth,
        "per_mechanism": aggregate,
        "w_bound": wbound,
        "answers": answers,
    }

    out_dir = Path("memory_store")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "wall1b2a_lookback.json"
    out_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
        encoding="utf-8",
    )

    print()
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    print()
    print(f"wrote {out_path}")
    shutil.rmtree(root, ignore_errors=True)

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - lookback depths measured; W bounded by resident reaches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
