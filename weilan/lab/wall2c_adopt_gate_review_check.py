"""WALL-2c-adopt-gate-review: four-segment gate, shadow only.

Decides ONE question: is centroid V1 recall eligible to enter WALL-2c-adopt
(cut into the main path)? It does NOT answer V2 / hybrid / cost curves — those
are V1's autopsy tools, built only if V1 dies here.

Four segments (three tests + one verdict), one check, internal four-part output:

  Segment 0  centroid O(1) / resume kill — every recall type_record maps O(1) to
             a former centroid (vector_sum/count, no member re-embed); that
             centroid is bit-equal across finalize -> cold resume. No reachable
             centroid, an unmapped type_record, or resume drift => V1 has no
             cashable performance motive, out. Cheapest kill, runs first.
  Segment 1  consumer poison — poison the assignment at the SHARED recall point
             (working_frame.recall_type_assignment); deposition/type/stream loads
             must stay bit-equal. Turns the decoupling claim from a code-audit
             into a poison proof.
  Segment 2  M3d/M4b positive control — the SAME instrument_poison, on the SAME
             channel, run through the NATIVE M3d/M4b consumers (recall_loo_scoring
             via build_working_frame; probe_verdict via scheduler.step), must turn
             them red (M3d transfer -> 0, M4b strong -> 0). Proves the poison is
             real AND the consumers are the ones being poisoned. If it cannot turn
             them red, the poison is fake / not same-channel => check FAILS.
  Segment 3  M3d/M4b migration matrix — per-item member-avg -> centroid, so the
             net 8->9 is explained (pure gain vs save-one/break-one), not just
             counted. The gate's fourth criterion reads "explainable", not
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
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import weilan.memory.storage_backend as sb
import weilan.memory.working_frame as wf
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
    build_type_clusters,
    flatten_members,
    load_payload,
    recall_loo_scoring,
    transfer_verdict,
)
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.lab.wall2c_shadow_check import (
    ShadowVerdict,
    compare_text,
    run_wall1_stream,
)
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.working_frame import RecallAssignment, TypeRecallIndex
from weilan.runtime.scheduler import FrameStreamScheduler, PERSIST_INTERVAL

DEFAULT_FRAMES = 500
SMOKE_FRAMES = 120
OUTPUT_PATH = Path("memory_store") / "wall2c_adopt_gate_review.json"
POISON_MODES = ("abstain", "scramble")
_SCRAMBLE_TYPE = "poison:nonexistent_type"
_FAKE_MEMBER_REF = "occ:s99:__fake__"


class GateFailure(Exception):
    """Raised when a required gate invariant (tooth) does not hold."""


# --------------------------------------------------------------------------- #
# poison: one break semantics (recall type-assignment destroyed), injected at
# the SHARED recall point working_frame.recall_type_assignment — so the exact
# same poison reaches the stream (Segment 1) AND the native M3d/M4b consumers
# (Segment 2), which all route through it (build_working_frame / scheduler.step).
# --------------------------------------------------------------------------- #
def poison_one(assignment: RecallAssignment, mode: str) -> RecallAssignment:
    if mode == "abstain":
        return replace(
            assignment,
            type_id=None,
            similarity=0.0,
            abstained=True,
            reason="poisoned_abstain",
            relation=None,
        )
    if mode == "scramble":
        return replace(
            assignment,
            type_id=f"{_SCRAMBLE_TYPE}:{assignment.surface}",
            similarity=1.0,
            abstained=False,
            reason="poisoned_scramble",
            relation=None,
        )
    raise GateFailure(f"unknown poison mode: {mode}")


@contextmanager
def instrument_poison(mode: str):
    original = wf.recall_type_assignment

    def wrapped(*args, **kwargs):
        return poison_one(original(*args, **kwargs), mode)

    wf.recall_type_assignment = wrapped
    try:
        yield
    finally:
        wf.recall_type_assignment = original


# --------------------------------------------------------------------------- #
# Segment 0: centroid O(1) reachability + type_record mapping + resume.
# --------------------------------------------------------------------------- #
def former_centroid_index(
    scheduler: FrameStreamScheduler,
) -> Dict[str, Tuple[float, ...]]:
    """member_refs[0] -> centroid, taken from the former's (vector_sum/count).
    centroid() is O(dim); it never re-embeds members. This is the O(1) lookup
    recall would use after adopt, keyed the way recluster keys type_records."""

    index: Dict[str, Tuple[float, ...]] = {}
    for surface in sorted(scheduler._online.clusters):
        for cluster in scheduler._online.clusters[surface]:
            index[cluster.member_refs[0]] = cluster.centroid()
    return index


def cluster_centroids(
    scheduler: FrameStreamScheduler,
) -> Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]]:
    out: Dict[Tuple[str, Tuple[str, ...]], Tuple[float, ...]] = {}
    for surface in sorted(scheduler._online.clusters):
        for cluster in scheduler._online.clusters[surface]:
            out[(surface, tuple(cluster.member_refs))] = cluster.centroid()
    return out


def centroids_equal(left: Dict, right: Dict) -> bool:
    if set(left) != set(right):
        return False
    return all(left[key] == right[key] for key in left)


def _run_active(directory: Path, provider, texts: Sequence[str]) -> FrameStreamScheduler:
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
        live = _run_active(directory, provider, texts)
        live_centroids = cluster_centroids(live)
        centroid_index = former_centroid_index(live)
        # every recall type_record must map O(1) to a former centroid.
        missing = sum(
            1 for record in live.type_records if record.member_refs[0] not in centroid_index
        )
        # mapping tooth: a fabricated first-member must be counted missing.
        fake_missing = 0 if _FAKE_MEMBER_REF in centroid_index else 1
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
    mapping_ok = len(live.type_records) > 0 and missing == 0

    resume_kill_caught = True
    if resumed_centroids:
        key = sorted(resumed_centroids)[0]
        vec = resumed_centroids[key]
        tampered = dict(resumed_centroids)
        tampered[key] = (vec[0] + 1e-6,) + tuple(vec[1:]) if vec else (1.0,)
        resume_kill_caught = not centroids_equal(live_centroids, tampered)

    return {
        "reachable_clusters": len(live_centroids),
        "type_records": len(live.type_records),
        "missing_centroid": missing,
        "fake_missing_detected": fake_missing,
        "centroid_reachable": reachable,
        "type_record_mapping_ok": mapping_ok,
        "resume_bit_equal": bit_equal,
        "resume_kill_caught": resume_kill_caught,
        "mapping_kill_caught": fake_missing == 1,
        "passed": (
            reachable and mapping_ok and bit_equal
            and resume_kill_caught and fake_missing == 1
        ),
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
# Segment 2: positive control — SAME poison, NATIVE consumers, must go red.
# --------------------------------------------------------------------------- #
def _transfer_count(detail: Dict[str, str]) -> int:
    return sum(1 for flags in detail.values() if "T" in flags)


def segment2_m3d_positive_control(provider) -> dict:
    payload = load_payload()
    _clean_score, clean_detail = recall_loo_scoring(payload, provider)
    with instrument_poison("scramble"):
        _poison_score, poison_detail = recall_loo_scoring(payload, provider)
    return {
        "transfer_clean": _transfer_count(clean_detail),
        "transfer_poison": _transfer_count(poison_detail),
    }


def _m4b_native_strong(provider, root: Path, poison_mode: Optional[str]) -> int:
    ids = texts_by_id()
    histories = {
        "a": tuple(ids[item_id] for item_id in HISTORY_A_IDS),
        "b": tuple(ids[item_id] for item_id in HISTORY_B_IDS),
    }

    def stream(name: str, texts) -> Path:
        directory = root / name
        shutil.rmtree(directory, ignore_errors=True)
        directory.mkdir(parents=True, exist_ok=True)
        scheduler = FrameStreamScheduler(directory, provider=provider)
        for text in texts:
            scheduler.step(text)
        scheduler.finalize()
        return directory

    dir_by_history = {name: stream(f"hist_{name}", texts) for name, texts in histories.items()}

    def probe(history: str, index: int, probe_text: str):
        directory = root / f"probe_{history}_{index}"
        shutil.rmtree(directory, ignore_errors=True)
        shutil.copytree(dir_by_history[history], directory)
        scheduler = FrameStreamScheduler(directory, provider=provider)
        result = scheduler.step(probe_text)
        assignment = next(
            (a for a in result.assignments if a.surface == POLYSEMY_SURFACE), None
        )
        if assignment is None or assignment.abstained:
            return ("abstain", None, 0.0)
        return ("assigned", assignment.type_id, assignment.similarity)

    context = instrument_poison(poison_mode) if poison_mode else nullcontext()
    with context:
        verdicts = {
            probe_text: (probe("a", index, probe_text), probe("b", index, probe_text))
            for index, probe_text in enumerate(PROBES)
        }
    strong, _nonfail, _detail = score_pairs(verdicts)
    return strong


def segment2_m4b_positive_control(provider, root: Path) -> dict:
    return {
        "strong_clean": _m4b_native_strong(provider, root / "clean", None),
        "strong_poison": _m4b_native_strong(provider, root / "poison", "abstain"),
    }


# --------------------------------------------------------------------------- #
# Segment 3: migration matrix — member-avg vs centroid V1 (shadow recompute).
# --------------------------------------------------------------------------- #
def _pick(verdicts: Sequence[ShadowVerdict], surface: str) -> ShadowVerdict:
    return next(verdict for verdict in verdicts if verdict.surface == surface)


def m3d_migration(provider) -> dict:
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
        ma_score += 1 if (s_ok or ma_t) else 0
        ce_score += 1 if (s_ok or ce_t) else 0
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
        "per_item": per_item,
        "transfer_flips": transfer_flips,
    }


def m4b_migration(provider, root: Path) -> dict:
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

    dir_by_history = {name: stream_history(f"hist_{name}", texts) for name, texts in histories.items()}

    def verdicts_for(use_centroid: bool) -> Dict[str, tuple]:
        out: Dict[str, tuple] = {}
        for index, probe in enumerate(PROBES):
            pair = []
            for history in ("a", "b"):
                directory = root / f"probe_{history}_{index}"
                shutil.rmtree(directory, ignore_errors=True)
                shutil.copytree(dir_by_history[history], directory)
                scheduler = FrameStreamScheduler(directory, provider=provider)
                current, centroid, _ = compare_text(
                    "m4b",
                    probe,
                    f"probe_{history}_{index}",
                    scheduler.type_records,
                    scheduler.member_occurrences,
                    provider,
                    type_index=TypeRecallIndex(scheduler.type_records),
                )
                chosen = centroid if use_centroid else current
                verdict = next((v for v in chosen if v.surface == POLYSEMY_SURFACE), None)
                if verdict is None or verdict.abstained:
                    pair.append(("abstain", None, 0.0))
                else:
                    pair.append(("assigned", verdict.type_id, verdict.score))
            out[probe] = tuple(pair)
        return out

    ma_strong, ma_nonfail, _ = score_pairs(verdicts_for(use_centroid=False))
    ce_strong, ce_nonfail, _ = score_pairs(verdicts_for(use_centroid=True))
    return {
        "member_avg_strong": ma_strong,
        "member_avg_nonfail": ma_nonfail,
        "centroid_strong": ce_strong,
        "centroid_nonfail": ce_nonfail,
        "pass_min_strong": PASS_MIN_STRONG,
        "pass_min_nonfail": PASS_MIN_NONFAIL,
    }


# --------------------------------------------------------------------------- #
# Teeth.
# --------------------------------------------------------------------------- #
def check_segment2_positive_control(seg2: dict) -> None:
    m3d = seg2["m3d"]
    m4b = seg2["m4b"]
    if m3d["transfer_clean"] <= 0:
        raise GateFailure("M3d positive control: native member-avg had no transfer to kill")
    if m3d["transfer_poison"] != 0:
        raise GateFailure(
            f"M3d positive control: same-channel poison left transfer alive "
            f"({m3d['transfer_poison']})"
        )
    if m4b["strong_clean"] < PASS_MIN_STRONG:
        raise GateFailure("M4b positive control: native strong below pass line")
    if m4b["strong_poison"] != 0:
        raise GateFailure(
            f"M4b positive control: same-channel poison left strong alive "
            f"({m4b['strong_poison']})"
        )


def check_migration_consistency(m3d: dict) -> None:
    ma = sum(1 for row in m3d["per_item"] if row["structural"] or row["member_avg"][1])
    ce = sum(1 for row in m3d["per_item"] if row["structural"] or row["centroid"][1])
    if ma != m3d["member_avg_score"] or ce != m3d["centroid_score"]:
        raise GateFailure("M3d migration counts do not match per-item matrix")
    flips = sum(1 for row in m3d["per_item"] if row["transfer_flip"])
    if flips != len(m3d["transfer_flips"]):
        raise GateFailure("M3d transfer-flip list inconsistent with per-item matrix")


def selftest_positive_control_tooth(seg2: dict) -> None:
    bad = json.loads(json.dumps(seg2))
    bad["m3d"]["transfer_poison"] = 1  # pretend same-channel poison spared transfer
    try:
        check_segment2_positive_control(bad)
    except GateFailure:
        return
    raise GateFailure("fake poison (transfer survived) was accepted")


def selftest_migration_tooth(m3d: dict) -> None:
    bad = json.loads(json.dumps(m3d))
    bad["centroid_score"] = bad["centroid_score"] + 1
    try:
        check_migration_consistency(bad)
    except GateFailure:
        return
    raise GateFailure("tampered migration count was accepted")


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
    segment2: dict,
    m3d: dict,
    m4b: dict,
) -> dict:
    seg1_pass = all(entry["stores_bit_equal"] for entry in segment1)
    seg2_pass = (
        segment2["m3d"]["transfer_clean"] > 0
        and segment2["m3d"]["transfer_poison"] == 0
        and segment2["m4b"]["strong_clean"] >= PASS_MIN_STRONG
        and segment2["m4b"]["strong_poison"] == 0
    )
    m3d_line = m3d["centroid_score"] >= m3d["pass_line"]
    m4b_line = (
        m4b["centroid_strong"] >= m4b["pass_min_strong"]
        and m4b["centroid_nonfail"] >= m4b["pass_min_nonfail"]
    )
    machine_gate_passed = (
        segment0["passed"] and seg1_pass and seg2_pass and m3d_line and m4b_line
    )
    explainability_required = len(m3d["transfer_flips"]) > 0
    return {
        "version": 2,
        "frames": frames,
        "provider": provider_kind,
        "segment0_centroid_resume": segment0,
        "segment1_consumer_poison": segment1,
        "segment2_positive_control": {**segment2, "passed": seg2_pass},
        "segment3_migration": {"m3d": m3d, "m4b": m4b},
        "adopt_gate_verdict": {
            "segment0_motive": segment0["passed"],
            "segment1_decoupled": seg1_pass,
            "segment2_consumers_sensitive": seg2_pass,
            "m3d_line_holds": m3d_line,
            "m4b_line_holds": m4b_line,
            "transfer_flip_count": len(m3d["transfer_flips"]),
            "machine_gate_passed": machine_gate_passed,
            "explainability_required": explainability_required,
            "eligible_after_review": machine_gate_passed and not explainability_required,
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
            f"[segment 0] reachable={segment0['centroid_reachable']} "
            f"type_record_mapping_ok={segment0['type_record_mapping_ok']} "
            f"(missing={segment0['missing_centroid']}/{segment0['type_records']}) "
            f"resume_bit_equal={segment0['resume_bit_equal']}"
        )

        segment1 = [
            segment1_consumer_poison(root / "s1", provider, texts, mode)
            for mode in POISON_MODES
        ]
        for entry in segment1:
            print(f"[segment 1] poison={entry['mode']} stores_bit_equal={entry['stores_bit_equal']}")

        segment2 = {
            "m3d": segment2_m3d_positive_control(provider),
            "m4b": segment2_m4b_positive_control(provider, root / "s2_m4b"),
        }
        print(
            f"[segment 2] same-channel poison: M3d transfer "
            f"{segment2['m3d']['transfer_clean']}->{segment2['m3d']['transfer_poison']}; "
            f"M4b strong {segment2['m4b']['strong_clean']}->{segment2['m4b']['strong_poison']}"
        )

        m3d = m3d_migration(provider)
        m4b = m4b_migration(provider, root / "s3_m4b")
        print(
            f"[segment 3] M3d member-avg={m3d['member_avg_score']}->centroid="
            f"{m3d['centroid_score']}/{m3d['pass_line']} "
            f"(transfer flips={len(m3d['transfer_flips'])}); "
            f"M4b strong {m4b['member_avg_strong']}->{m4b['centroid_strong']}, "
            f"nonfail {m4b['member_avg_nonfail']}->{m4b['centroid_nonfail']}"
        )

        report = build_report(provider.provider_kind, frames, segment0, segment1, segment2, m3d, m4b)

        if not segment0["passed"]:
            failures.append(f"segment0 motive: {segment0}")
            print(f"[check] segment0_motive: FAIL - {segment0}")
        else:
            print("[check] segment0_motive: PASS")

        for name, tooth in (
            ("segment2_positive_control", lambda: check_segment2_positive_control(segment2)),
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
            ("positive_control_tooth", lambda: selftest_positive_control_tooth(segment2)),
            ("migration_tooth", lambda: selftest_migration_tooth(m3d)),
        ):
            try:
                selftest()
                print(f"[self-test] {name}: PASS (bad input rejected)")
            except GateFailure as exc:
                failures.append(f"self-test {name}: {exc}")
                print(f"[self-test] {name}: FAIL - {exc}")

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
            "machine_gate_passed",
            "explainability_required",
            "eligible_after_review",
        ):
            print(f"  {key:<34} {verdict[key]}")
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
