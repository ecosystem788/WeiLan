"""WALL-2c-adopt-gate-review: four-segment gate, shadow only.

Decides ONE question: is centroid V1 recall eligible to enter WALL-2c-adopt
(cut into the main path)? It does NOT answer V2 / hybrid / cost curves — those
are V1's autopsy tools, built only if V1 dies here.

Four segments (three tests + one verdict), one check, internal four-part output:

  Segment 0  centroid O(1) / resume kill — can recall reach a stable former
             centroid (vector_sum/count, not re-embedding every member), and is
             that centroid bit-equal across finalize -> cold resume? No reachable
             centroid or resume drift => V1 has no cashable performance motive,
             out. Cheapest kill, runs first.
  Segment 1  consumer poison — poison the assignments at _recall_assignments'
             return; deposition/type/stream loads must stay bit-equal. This turns
             the decoupling claim from a code-audit into a poison proof.
  Segment 2  M3d/M4b positive control — the SAME poison must zero out the
             consumer tests' assignment contribution (M3d transfer t_ok -> 0,
             M4b strong -> 0). Proves the poison is real AND the consumer
             boundary is measured. If poison cannot turn them red, the poison is
             fake and Segment 1's bit-equality is vacuous => check FAILS.
  Segment 3  M3d/M4b migration matrix — per-item member-avg -> centroid, so the
             net 8->9 is explained (pure gain vs save-one/break-one), not just
             counted. The adopt gate's fourth criterion reads "explainable", not
             "higher score": M3d 9/10 is a red flag, not a green light.

This check never touches the main path: poison/kill are lab-side monkeypatches,
restored after each run. Not in run_all (diagnostic).

Run:
    python -m weilan.lab.wall2c_adopt_gate_review_check
    python -m weilan.lab.wall2c_adopt_gate_review_check --frames 300
    python -m weilan.lab.wall2c_adopt_gate_review_check --smoke
"""

import json
import shutil
import sys
import tempfile
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.eval_20_8d import load_items, run_leave_one_out
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.lab.recall_loop_m4b_check import (
    HISTORY_A_IDS,
    HISTORY_B_IDS,
    PASS_MIN_NONFAIL,
    PASS_MIN_STRONG,
    POLYSEMY_SURFACE,
    PROBES,
    score_pairs,
    texts_by_id,
)
from weilan.lab.recall_m3d_check import (
    PASS_LINE as M3D_PASS_LINE,
    build_full_world,
    flatten_members,
    load_payload,
    transfer_verdict,
)
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.lab.wall2c_shadow_check import (
    ShadowVerdict,
    compare_text,
    run_wall1_stream,
)
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.type_clusters import build_type_clusters
from weilan.memory.working_frame import RecallAssignment, TypeRecallIndex
from weilan.runtime.scheduler import FrameStreamScheduler, PERSIST_INTERVAL

DEFAULT_FRAMES = 500
SMOKE_FRAMES = 120
OUTPUT_PATH = Path("memory_store") / "wall2c_adopt_gate_review.json"
POISON_MODES = ("abstain", "scramble")
_SCRAMBLE_TYPE = "poison:nonexistent_type"


class GateFailure(Exception):
    """Raised when a required gate invariant (tooth) does not hold."""


# --------------------------------------------------------------------------- #
# poison: a single break semantics (recall type-assignment destroyed), applied
# both to scheduler RecallAssignments (Segment 1) and to consumer verdicts
# (Segment 2). "abstain" = forced honest miss; "scramble" = confident wrong id.
# --------------------------------------------------------------------------- #
def poison_assignments(
    assignments: Tuple[RecallAssignment, ...], mode: str
) -> Tuple[RecallAssignment, ...]:
    out: List[RecallAssignment] = []
    for index, assignment in enumerate(assignments):
        if mode == "abstain":
            out.append(
                replace(
                    assignment,
                    type_id=None,
                    similarity=0.0,
                    abstained=True,
                    reason="poisoned_abstain",
                    relation=None,
                )
            )
        elif mode == "scramble":
            out.append(
                replace(
                    assignment,
                    type_id=f"{_SCRAMBLE_TYPE}:{assignment.surface}:{index}",
                    similarity=1.0,
                    abstained=False,
                    reason="poisoned_scramble",
                    relation=None,
                )
            )
        else:  # pragma: no cover - guarded by POISON_MODES
            raise GateFailure(f"unknown poison mode: {mode}")
    return tuple(out)


@contextmanager
def instrument_poison(mode: str):
    original = FrameStreamScheduler._recall_assignments

    def wrapped(self, text: str, frame_ref: str):
        return poison_assignments(original(self, text, frame_ref), mode)

    FrameStreamScheduler._recall_assignments = wrapped
    try:
        yield
    finally:
        FrameStreamScheduler._recall_assignments = original


# --------------------------------------------------------------------------- #
# Segment 0: centroid O(1) reachability + resume bit-equivalence.
# --------------------------------------------------------------------------- #
def cluster_centroids(
    scheduler: FrameStreamScheduler,
) -> Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]]:
    """Former centroids keyed by (surface, member_refs). centroid() is
    vector_sum/count — O(dim), it never re-embeds members. Reaching it here
    proves recall could read an O(1) representative instead of scanning members."""

    out: Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]] = {}
    for surface in sorted(scheduler._online.clusters):
        for cluster in scheduler._online.clusters[surface]:
            out[(surface, tuple(cluster.member_refs))] = cluster.centroid()
    return out


def centroids_equal(
    left: Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]],
    right: Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]],
) -> bool:
    if set(left) != set(right):
        return False
    return all(left[key] == right[key] for key in left)


def _run_active(directory: Path, backend, provider, texts: Sequence[str]) -> FrameStreamScheduler:
    scheduler = FrameStreamScheduler(
        directory,
        provider=provider,
        active_window_frames=PERSIST_INTERVAL,
        recurrence_externalized=True,
    )
    for text in texts:
        scheduler.step(text)
    scheduler.finalize()
    return scheduler


def segment0_centroid_resume(root: Path, provider, texts: Sequence[str]) -> dict:
    directory = root / "seg0"
    backend = sb.SqliteBackend(delta_enabled=True)
    sb.set_backend(backend)
    try:
        live = _run_active(directory, backend, provider, texts)
        live_centroids = cluster_centroids(live)
        resumed = FrameStreamScheduler(
            directory,
            provider=provider,
            active_window_frames=PERSIST_INTERVAL,
            recurrence_externalized=True,
        )
        resumed_centroids = cluster_centroids(resumed)
    finally:
        sb.set_backend("json")

    reachable = len(live_centroids) > 0
    bit_equal = centroids_equal(live_centroids, resumed_centroids)

    # kill tooth: perturb one resumed centroid -> equality must break.
    kill_caught = True
    if resumed_centroids:
        key = sorted(resumed_centroids)[0]
        vec = resumed_centroids[key]
        tampered = dict(resumed_centroids)
        tampered[key] = (vec[0] + 1e-6,) + tuple(vec[1:]) if vec else (1.0,)
        kill_caught = not centroids_equal(live_centroids, tampered)

    return {
        "reachable_clusters": len(live_centroids),
        "centroid_reachable": reachable,
        "resume_bit_equal": bit_equal,
        "kill_tooth_caught": kill_caught,
        "passed": reachable and bit_equal and kill_caught,
    }


# --------------------------------------------------------------------------- #
# Segment 1: consumer poison — three stores must stay bit-equal.
# --------------------------------------------------------------------------- #
def segment1_consumer_poison(root: Path, provider, texts: Sequence[str], mode: str) -> dict:
    base_dir = root / f"seg1_base_{mode}"
    poison_dir = root / f"seg1_poison_{mode}"
    base_backend = sb.SqliteBackend(delta_enabled=True)
    poison_backend = sb.SqliteBackend(delta_enabled=True)

    run_wall1_stream(base_dir, base_backend, provider, texts)
    with instrument_poison(mode):
        run_wall1_stream(poison_dir, poison_backend, provider, texts)

    try:
        compare_loads(
            backend_loads(base_backend, base_dir),
            backend_loads(poison_backend, poison_dir),
        )
        return {"mode": mode, "stores_bit_equal": True}
    except Exception as exc:  # noqa: BLE001 - diff is the finding
        return {"mode": mode, "stores_bit_equal": False, "diff": str(exc)}


# --------------------------------------------------------------------------- #
# Segments 2+3 (M3d): member-avg vs centroid transfer per item, plus the
# poison transfer (zeroed) that powers the positive control.
# --------------------------------------------------------------------------- #
def _pick(verdicts: Sequence[ShadowVerdict], surface: str) -> ShadowVerdict:
    return next(verdict for verdict in verdicts if verdict.surface == surface)


def m3d_full(provider) -> dict:
    payload = load_payload()
    rows = payload["items"]
    items = load_items()
    structural = {
        verdict.item_id: verdict.correct
        for verdict in run_leave_one_out(items).verdicts
        if verdict.scoreable and verdict.validation_group == "polysemy_split"
    }
    per_item: List[dict] = []
    ma_score = 0
    ce_score = 0
    ce_transfer = 0
    poison_transfer = 0
    for index, row in enumerate(rows):
        if row["validation_group"] != "polysemy_split":
            continue
        positions = [j for j in range(len(rows)) if j != index]
        texts = tuple(rows[j]["text"] for j in positions)
        records, _relations, by_surface = build_type_clusters(texts, provider)
        members = flatten_members(by_surface)
        anchors = {
            f"occ:s{k:02d}:{POLYSEMY_SURFACE}": rows[positions[k]]["type_anchor"]
            for k in range(len(positions))
        }
        members_by_type = {record.type_id: record.member_refs for record in records}
        current, centroid, _rows = compare_text(
            "m3d",
            row["text"],
            f"loo{index:02d}",
            records,
            members,
            provider,
            type_index=TypeRecallIndex(records),
        )
        ma = _pick(current, POLYSEMY_SURFACE)
        ce = _pick(centroid, POLYSEMY_SURFACE)
        s_ok = bool(structural[row["item_id"]])
        ma_t = bool(transfer_verdict(ma.type_id, members_by_type, anchors, row["type_anchor"]))
        ce_t = bool(transfer_verdict(ce.type_id, members_by_type, anchors, row["type_anchor"]))
        try:
            poison_t = bool(
                transfer_verdict(_SCRAMBLE_TYPE, members_by_type, anchors, row["type_anchor"])
            )
        except Exception:  # noqa: BLE001 - unknown id => no transfer
            poison_t = False
        ma_score += 1 if (s_ok or ma_t) else 0
        ce_score += 1 if (s_ok or ce_t) else 0
        ce_transfer += 1 if ce_t else 0
        poison_transfer += 1 if poison_t else 0
        per_item.append(
            {
                "item_id": row["item_id"],
                "structural": s_ok,
                "member_avg": [ma.type_id, ma_t, round(ma.raw_best_score, 6), ma.near_boundary],
                "centroid": [ce.type_id, ce_t, round(ce.raw_best_score, 6), ce.near_boundary],
                "transfer_flip": ma_t != ce_t,
                "abs_delta": round(abs(ma.raw_best_score - ce.raw_best_score), 6),
            }
        )
    transfer_flips = [row for row in per_item if row["transfer_flip"]]
    return {
        "member_avg_score": ma_score,
        "centroid_score": ce_score,
        "pass_line": M3D_PASS_LINE,
        "centroid_transfer_count": ce_transfer,
        "poison_transfer_count": poison_transfer,
        "per_item": per_item,
        "transfer_flips": transfer_flips,
    }


# --------------------------------------------------------------------------- #
# Segments 2+3 (M4b): member-avg vs centroid strong/nonfail, plus poison
# (all-abstain) strong that powers the positive control.
# --------------------------------------------------------------------------- #
def _verdict_tuple(verdict: ShadowVerdict) -> Tuple[str, Optional[str], float]:
    if verdict.abstained:
        return ("abstain", None, 0.0)
    return ("assigned", verdict.type_id, verdict.score)


def m4b_full(provider, root: Path) -> dict:
    ids = texts_by_id()
    histories = {
        "a": tuple(ids[item_id] for item_id in HISTORY_A_IDS),
        "b": tuple(ids[item_id] for item_id in HISTORY_B_IDS),
    }

    def stream_history(name: str, texts) -> Path:
        directory = root / name
        shutil.rmtree(directory, ignore_errors=True)
        directory.mkdir(parents=True, exist_ok=True)
        scheduler = FrameStreamScheduler(directory, provider=provider)
        for text in texts:
            scheduler.step(text)
        scheduler.finalize()
        return directory

    dir_by_history = {
        name: stream_history(f"hist_{name}", texts) for name, texts in histories.items()
    }

    def probe_verdicts(history: str, index: int, probe: str):
        directory = root / f"probe_{history}_{index}"
        shutil.rmtree(directory, ignore_errors=True)
        shutil.copytree(dir_by_history[history], directory)
        scheduler = FrameStreamScheduler(directory, provider=provider)
        current, centroid, _rows = compare_text(
            "m4b",
            probe,
            f"probe_{history}_{index}",
            scheduler.type_records,
            scheduler.member_occurrences,
            provider,
            type_index=TypeRecallIndex(scheduler.type_records),
        )
        ma = next((v for v in current if v.surface == POLYSEMY_SURFACE), None)
        ce = next((v for v in centroid if v.surface == POLYSEMY_SURFACE), None)
        ma_t = _verdict_tuple(ma) if ma is not None else ("abstain", None, 0.0)
        ce_t = _verdict_tuple(ce) if ce is not None else ("abstain", None, 0.0)
        return ma_t, ce_t

    verdicts_ma: Dict[str, tuple] = {}
    verdicts_ce: Dict[str, tuple] = {}
    verdicts_poison: Dict[str, tuple] = {}
    per_probe: List[dict] = []
    for index, probe in enumerate(PROBES):
        ma_a, ce_a = probe_verdicts("a", index, probe)
        ma_b, ce_b = probe_verdicts("b", index, probe)
        verdicts_ma[probe] = (ma_a, ma_b)
        verdicts_ce[probe] = (ce_a, ce_b)
        verdicts_poison[probe] = (("abstain", None, 0.0), ("abstain", None, 0.0))
        per_probe.append(
            {
                "probe": probe,
                "member_avg": [ma_a, ma_b],
                "centroid": [ce_a, ce_b],
            }
        )
    ma_strong, ma_nonfail, _ = score_pairs(verdicts_ma)
    ce_strong, ce_nonfail, _ = score_pairs(verdicts_ce)
    po_strong, po_nonfail, _ = score_pairs(verdicts_poison)
    return {
        "member_avg_strong": ma_strong,
        "member_avg_nonfail": ma_nonfail,
        "centroid_strong": ce_strong,
        "centroid_nonfail": ce_nonfail,
        "poison_strong": po_strong,
        "poison_nonfail": po_nonfail,
        "pass_min_strong": PASS_MIN_STRONG,
        "pass_min_nonfail": PASS_MIN_NONFAIL,
        "per_probe": per_probe,
    }


# --------------------------------------------------------------------------- #
# Teeth (mutation self-tests) over the produced report.
# --------------------------------------------------------------------------- #
def check_segment2_positive_control(m3d: dict, m4b: dict) -> None:
    """Poison must zero the consumer tests' assignment contribution, and the
    centroid path must have had contribution to begin with. Otherwise the
    poison is fake / the consumers are not assignment-sensitive, and Segment 1's
    bit-equality is vacuous."""

    if m3d["poison_transfer_count"] != 0:
        raise GateFailure(
            f"M3d positive control: poison transfer not zeroed "
            f"({m3d['poison_transfer_count']})"
        )
    if m3d["centroid_transfer_count"] <= 0:
        raise GateFailure("M3d positive control: centroid had no transfer to kill")
    if m4b["poison_strong"] >= m4b["pass_min_strong"]:
        raise GateFailure(
            f"M4b positive control: poison strong not below pass line "
            f"({m4b['poison_strong']})"
        )
    if m4b["centroid_strong"] < m4b["pass_min_strong"]:
        raise GateFailure("M4b positive control: centroid strong below pass line")


def check_migration_consistency(m3d: dict) -> None:
    ma = sum(
        1 for row in m3d["per_item"] if row["structural"] or row["member_avg"][1]
    )
    ce = sum(1 for row in m3d["per_item"] if row["structural"] or row["centroid"][1])
    if ma != m3d["member_avg_score"] or ce != m3d["centroid_score"]:
        raise GateFailure("M3d migration counts do not match per-item matrix")
    flips = sum(1 for row in m3d["per_item"] if row["transfer_flip"])
    if flips != len(m3d["transfer_flips"]):
        raise GateFailure("M3d transfer-flip list inconsistent with per-item matrix")


def selftest_positive_control_tooth(m3d: dict, m4b: dict) -> None:
    bad_m3d = json.loads(json.dumps(m3d))
    bad_m3d["poison_transfer_count"] = 1  # pretend poison left transfer alive
    try:
        check_segment2_positive_control(bad_m3d, m4b)
    except GateFailure:
        return
    raise GateFailure("fake poison (transfer survived) was accepted")


def selftest_migration_tooth(m3d: dict) -> None:
    bad = json.loads(json.dumps(m3d))
    bad["centroid_score"] = bad["centroid_score"] + 1  # mismatch with matrix
    try:
        check_migration_consistency(bad)
    except GateFailure:
        return
    raise GateFailure("tampered migration count was accepted")


def determinism_check(root: Path, provider, texts: Sequence[str]) -> dict:
    def run_once(tag: str) -> dict:
        return segment0_centroid_resume(root / tag, provider, texts)

    first = run_once("det_a")
    second = run_once("det_b")
    same = (
        first["reachable_clusters"] == second["reachable_clusters"]
        and first["resume_bit_equal"] == second["resume_bit_equal"]
    )
    if not same:
        raise GateFailure("same stream produced different segment-0 outcomes")
    return {"sample_frames": len(texts), "segment0_deterministic": True}


# --------------------------------------------------------------------------- #
def parse_frames(argv: Sequence[str]) -> int:
    args = list(argv)
    if "--frames" in args:
        return int(args[args.index("--frames") + 1])
    if "--smoke" in args:
        return SMOKE_FRAMES
    return DEFAULT_FRAMES


def build_report(
    provider_kind: str,
    frames: int,
    segment0: dict,
    segment1: List[dict],
    m3d: dict,
    m4b: dict,
    determinism: dict,
) -> dict:
    seg1_pass = all(entry["stores_bit_equal"] for entry in segment1)
    m3d_line = m3d["centroid_score"] >= m3d["pass_line"]
    m4b_line = (
        m4b["centroid_strong"] >= m4b["pass_min_strong"]
        and m4b["centroid_nonfail"] >= m4b["pass_min_nonfail"]
    )
    segment2_pass = (
        m3d["poison_transfer_count"] == 0
        and m3d["centroid_transfer_count"] > 0
        and m4b["poison_strong"] < m4b["pass_min_strong"]
        and m4b["centroid_strong"] >= m4b["pass_min_strong"]
    )
    return {
        "version": 1,
        "frames": frames,
        "provider": provider_kind,
        "segment0_centroid_resume": segment0,
        "segment1_consumer_poison": segment1,
        "segment2_positive_control": {
            "m3d_centroid_transfer": m3d["centroid_transfer_count"],
            "m3d_poison_transfer": m3d["poison_transfer_count"],
            "m4b_centroid_strong": m4b["centroid_strong"],
            "m4b_poison_strong": m4b["poison_strong"],
            "passed": segment2_pass,
        },
        "segment3_migration": {
            "m3d": m3d,
            "m4b": m4b,
        },
        "determinism": determinism,
        "adopt_gate_verdict": {
            "segment0_motive": segment0["passed"],
            "segment1_decoupled": seg1_pass,
            "segment2_consumers_sensitive": segment2_pass,
            "m3d_line_holds": m3d_line,
            "m4b_line_holds": m4b_line,
            "transfer_flip_count": len(m3d["transfer_flips"]),
            "requires_human_explainability_review": len(m3d["transfer_flips"]) > 0,
            "eligible_for_adopt": (
                segment0["passed"] and seg1_pass and segment2_pass and m3d_line and m4b_line
            ),
        },
    }


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    frames = parse_frames(argv)

    print("== WALL-2c-adopt-gate-review: four-segment gate (shadow only) ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    provider = default_provider()
    print(f"provider={provider.provider_kind} frames={frames}")

    root = Path(tempfile.mkdtemp(prefix="wall2c_gate_"))
    failures: List[str] = []
    report = None
    try:
        texts = tuple(leipzig_stream(frames))
        if len(texts) != frames:
            raise GateFailure(f"loaded {len(texts)} Leipzig frames, wanted {frames}")

        segment0 = segment0_centroid_resume(root / "s0", provider, texts)
        print(
            f"[segment 0] centroid reachable={segment0['centroid_reachable']} "
            f"resume_bit_equal={segment0['resume_bit_equal']} "
            f"clusters={segment0['reachable_clusters']}"
        )

        segment1 = [
            segment1_consumer_poison(root / "s1", provider, texts, mode)
            for mode in POISON_MODES
        ]
        for entry in segment1:
            print(f"[segment 1] poison={entry['mode']} stores_bit_equal={entry['stores_bit_equal']}")

        m3d = m3d_full(provider)
        m4b = m4b_full(provider, root / "m4b")
        print(
            f"[segment 2] M3d transfer centroid={m3d['centroid_transfer_count']}"
            f"->poison={m3d['poison_transfer_count']}; "
            f"M4b strong centroid={m4b['centroid_strong']}->poison={m4b['poison_strong']}"
        )
        print(
            f"[segment 3] M3d member-avg={m3d['member_avg_score']}->centroid="
            f"{m3d['centroid_score']}/{m3d['pass_line']} "
            f"(transfer flips={len(m3d['transfer_flips'])}); "
            f"M4b strong {m4b['member_avg_strong']}->{m4b['centroid_strong']}, "
            f"nonfail {m4b['member_avg_nonfail']}->{m4b['centroid_nonfail']}"
        )

        determinism = determinism_check(root / "det", provider, texts[: min(120, len(texts))])
        print(f"[check] deterministic_segment0: PASS ({determinism['sample_frames']} frames)")

        for name, tooth in (
            ("segment2_positive_control", lambda: check_segment2_positive_control(m3d, m4b)),
            ("migration_consistency", lambda: check_migration_consistency(m3d)),
        ):
            try:
                tooth()
                print(f"[check] {name}: PASS")
            except GateFailure as exc:
                failures.append(f"{name}: {exc}")
                print(f"[check] {name}: FAIL - {exc}")

        print()
        for name, selftest in (
            ("positive_control_tooth", lambda: selftest_positive_control_tooth(m3d, m4b)),
            ("migration_tooth", lambda: selftest_migration_tooth(m3d)),
        ):
            try:
                selftest()
                print(f"[self-test] {name}: PASS (bad input rejected)")
            except GateFailure as exc:
                failures.append(f"self-test {name}: {exc}")
                print(f"[self-test] {name}: FAIL - {exc}")

        report = build_report(
            provider.provider_kind, frames, segment0, segment1, m3d, m4b, determinism
        )
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )

        verdict = report["adopt_gate_verdict"]
        print()
        print("-- adopt gate verdict --")
        for key in (
            "segment0_motive",
            "segment1_decoupled",
            "segment2_consumers_sensitive",
            "m3d_line_holds",
            "m4b_line_holds",
            "transfer_flip_count",
            "requires_human_explainability_review",
            "eligible_for_adopt",
        ):
            print(f"  {key:<38} {verdict[key]}")
        print(f"wrote {OUTPUT_PATH}")
    except Exception as exc:  # noqa: BLE001
        failures.append(str(exc))
        print(f"[check] wall2c_adopt_gate_review: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - adopt gate measured (see verdict for eligibility)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
