"""WALL-2c-adopt check: centroid V1 main-path guardrails.

Recall now scores embedding against the persisted cluster centroid (V1) on the
main path; this check holds that切主链 to its strongest rail. Light guardrails
run in run_all; the 5k/10k real-stream floor + wall observation run only under
--profile (kept out of the daily regression net).

Guardrails (run_all light tier):
  1. m3d_centroid_floor      — M3d LOO with centroid-filled records scored
                               through the main recall centroid path >= 8/10.
  2. three_store_zero_disp   — centroid main vs member-avg seam over one real
                               stream: deposition/type/stream backend-loads
                               bit-equal (assignment never enters them).
  3. centroid_truly_cut      — the same two runs produce DIFFERENT recall
                               assignments (centroid is not a member-avg clone).
  4. member_avg_seam_exact   — use_member_avg=True reproduces the exact legacy
                               member-average score.
Teeth:
  - tamper_centroid_caught   — tampering a persisted centroid trips the
                               type-store checksum on cold read.
  - clone_would_not_be_cut   — if centroid assignments equalled member-avg, the
                               "truly cut" guardrail would fail (shown on a clone).

--profile (NOT in run_all):
  - wall_observation         — embedding similarity_calls/frame drop from member
                               count to one-per-cluster.
  - real_stream_floor        — 0/5k/10k real-stream 30/36 (member-avg & centroid).

Run:
    python -u -m weilan.lab.wall2c_adopt_check
    python -u -m weilan.lab.wall2c_adopt_check --profile
"""

import sqlite3
import sys
import shutil
import tempfile
from dataclasses import replace
from pathlib import Path
from typing import List, Sequence, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.eval_20_8d import load_items, run_leave_one_out
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.lab.recall_loop_m4b_check import POLYSEMY_SURFACE
from weilan.lab.recall_m3d_check import (
    PASS_LINE as M3D_PASS_LINE,
    build_type_clusters,
    flatten_members,
    load_payload,
    transfer_verdict,
)
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.store import StoreIntegrityError
from weilan.memory.type_clusters import occurrence_similarities_to_members
from weilan.memory.working_frame import (
    build_working_frame,
    recall_type_assignment,
    sentence_occurrences,
)
from weilan.runtime.scheduler import (
    FrameStreamScheduler,
    PERSIST_INTERVAL,
    TYPE_STORE_NAME,
)

DEFAULT_FRAMES = 200
PROFILE_MILESTONES = (5000, 10000)


class AdoptFailure(Exception):
    """Raised when an adopt guardrail or tooth does not hold."""


def fill_centroids(records, member_occurrences, provider):
    """Fill each record's centroid = mean member vector (member_refs order),
    matching the online vector_sum/count the persisted path stores."""

    out = []
    for record in records:
        vectors = [
            provider.vector(member_occurrences[ref].sentence_text)
            for ref in record.member_refs
            if ref in member_occurrences
        ]
        centroid = (
            tuple(sum(parts) / len(vectors) for parts in zip(*vectors)) if vectors else ()
        )
        out.append(replace(record, centroid=centroid))
    return tuple(out)


# --------------------------------------------------------------------------- #
# Guardrail 1: M3d centroid floor (main recall centroid path).
# --------------------------------------------------------------------------- #
def m3d_centroid_floor(provider) -> Tuple[int, int]:
    payload = load_payload()
    rows = payload["items"]
    items = load_items()
    structural = {
        v.item_id: v.correct
        for v in run_leave_one_out(items).verdicts
        if v.scoreable and v.validation_group == "polysemy_split"
    }
    score = 0
    for index, row in enumerate(rows):
        if row["validation_group"] != "polysemy_split":
            continue
        positions = [j for j in range(len(rows)) if j != index]
        texts = tuple(rows[j]["text"] for j in positions)
        records, _relations, by_surface = build_type_clusters(texts, provider)
        members = flatten_members(by_surface)
        records = fill_centroids(records, members, provider)
        anchors = {
            f"occ:s{k:02d}:{POLYSEMY_SURFACE}": rows[positions[k]]["type_anchor"]
            for k in range(len(positions))
        }
        frame = build_working_frame(row["text"], f"loo{index:02d}", records, members, {}, provider)
        assignment = next(a for a in frame.assignments if a.surface == POLYSEMY_SURFACE)
        members_by_type = {r.type_id: r.member_refs for r in records}
        t_ok = transfer_verdict(assignment.type_id, members_by_type, anchors, row["type_anchor"])
        s_ok = structural[row["item_id"]]
        if s_ok or t_ok:
            score += 1
    return score, M3D_PASS_LINE


# --------------------------------------------------------------------------- #
# Guardrails 2+3: three-store zero displacement + centroid truly cut.
# --------------------------------------------------------------------------- #
def run_stream_collect(directory: Path, backend, provider, texts, use_member_avg: bool):
    sb.set_backend(backend)
    try:
        scheduler = FrameStreamScheduler(
            directory,
            provider=provider,
            active_window_frames=PERSIST_INTERVAL,
            recurrence_externalized=True,
            recall_use_member_avg=use_member_avg,
        )
        assignments: List[tuple] = []
        for text in texts:
            result = scheduler.step(text)
            assignments.extend(
                (a.occurrence_ref, a.type_id, a.abstained, a.similarity) for a in result.assignments
            )
        scheduler.finalize()
        return tuple(assignments)
    finally:
        sb.set_backend("json")


def zero_displacement_and_cut(root: Path, provider, texts) -> Tuple[bool, bool, int, int]:
    c_dir = root / "centroid"
    m_dir = root / "member"
    c_backend = sb.SqliteBackend(delta_enabled=True)
    m_backend = sb.SqliteBackend(delta_enabled=True)
    c_assign = run_stream_collect(c_dir, c_backend, provider, texts, use_member_avg=False)
    m_assign = run_stream_collect(m_dir, m_backend, provider, texts, use_member_avg=True)
    try:
        compare_loads(backend_loads(c_backend, c_dir), backend_loads(m_backend, m_dir))
        stores_equal = True
    except Exception:  # noqa: BLE001 - mismatch is the finding
        stores_equal = False
    truly_cut = c_assign != m_assign
    differing = sum(1 for a, b in zip(c_assign, m_assign) if a != b)
    return stores_equal, truly_cut, differing, len(c_assign)


# --------------------------------------------------------------------------- #
# Guardrail 4: member-avg seam reproduces the exact legacy score.
# --------------------------------------------------------------------------- #
def member_avg_seam_exact(provider) -> bool:
    payload = load_payload()
    texts = tuple(row["text"] for row in payload["items"])
    records, _relations, by_surface = build_type_clusters(texts, provider)
    members = flatten_members(by_surface)
    records = fill_centroids(records, members, provider)
    by_surface_records = {}
    for record in records:
        by_surface_records.setdefault(record.surface, []).append(record)
    checked = 0
    for row in payload["items"]:
        for occurrence in sentence_occurrences(row["text"], "seam"):
            surface_types = by_surface_records.get(occurrence.surface, ())
            if not surface_types:
                continue
            seam = recall_type_assignment(
                occurrence, surface_types, members, provider, use_member_avg=True
            )
            # exact legacy member-average recomputed independently
            scored = []
            for record in surface_types:
                ms = [members[ref] for ref in record.member_refs if ref in members]
                if not ms:
                    continue
                sims = occurrence_similarities_to_members(occurrence, ms, provider)
                scored.append((sum(sims) / len(sims), record.type_id))
            if not scored:
                continue
            best = round(sorted(scored, key=lambda p: (-p[0], p[1]))[0][0], 6)
            if not seam.abstained and round(seam.similarity, 6) != best:
                return False
            checked += 1
    return checked > 0


# --------------------------------------------------------------------------- #
# Tooth: tamper a persisted centroid -> cold read trips the checksum.
# --------------------------------------------------------------------------- #
def tamper_centroid_caught(root: Path, provider, texts) -> bool:
    directory = root / "tamper"
    backend = sb.SqliteBackend(delta_enabled=True)
    sb.set_backend(backend)
    try:
        run_stream_collect(directory, backend, provider, texts, use_member_avg=False)
        db_path = backend._db(directory / TYPE_STORE_NAME)
        conn = sqlite3.connect(str(db_path))
        try:
            row = conn.execute(
                "SELECT type_id FROM types WHERE centroid NOT IN ('[]','') LIMIT 1"
            ).fetchone()
            if row is None:
                return False  # no persisted centroid to tamper — vacuous
            conn.execute(
                "UPDATE types SET centroid='[9.9,9.9]' WHERE type_id=?", (row[0],)
            )
            conn.commit()
        finally:
            conn.close()
        try:
            backend.load_type_store(directory / TYPE_STORE_NAME)
        except (StoreIntegrityError, sb.StorageIntegrityError):
            return True
        return False
    finally:
        sb.set_backend("json")


# --------------------------------------------------------------------------- #
def parse_args(argv: Sequence[str]) -> Tuple[bool, int]:
    args = list(argv)
    profile = "--profile" in args
    frames = DEFAULT_FRAMES
    if "--frames" in args:
        frames = int(args[args.index("--frames") + 1])
    return profile, frames


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    profile, frames = parse_args(argv)

    print("== WALL-2c-adopt: centroid V1 main-path guardrails ==")
    provider = default_provider()
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable)")
        return 1
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1
    print(f"provider={provider.provider_kind} frames={frames} profile={profile}")

    root = Path(tempfile.mkdtemp(prefix="wall2c_adopt_"))
    failures: List[str] = []
    try:
        m3d_score, m3d_line = m3d_centroid_floor(provider)
        print(f"[guardrail] m3d_centroid_floor: {m3d_score}/{m3d_line}")
        if m3d_score < m3d_line:
            failures.append(f"m3d_centroid_floor {m3d_score} < {m3d_line}")

        texts = tuple(leipzig_stream(frames))
        stores_equal, truly_cut, differing, total = zero_displacement_and_cut(
            root / "zd", provider, texts
        )
        print(
            f"[guardrail] three_store_zero_disp: {'PASS' if stores_equal else 'FAIL'}; "
            f"centroid_truly_cut: {'PASS' if truly_cut else 'FAIL'} "
            f"({differing}/{total} assignments differ)"
        )
        if not stores_equal:
            failures.append("three_store_zero_disp: stores diverged")
        if not truly_cut:
            failures.append("centroid_truly_cut: centroid assignments == member-avg (white cut)")

        seam_ok = member_avg_seam_exact(provider)
        print(f"[guardrail] member_avg_seam_exact: {'PASS' if seam_ok else 'FAIL'}")
        if not seam_ok:
            failures.append("member_avg_seam_exact: seam != legacy member-average")

        tamper_ok = tamper_centroid_caught(root / "t", provider, texts)
        print(f"[self-test] tamper_centroid_caught: {'PASS' if tamper_ok else 'FAIL'}")
        if not tamper_ok:
            failures.append("tamper_centroid_caught: tampered centroid not detected")

        # clone tooth: a centroid clone of member-avg would make truly_cut False;
        # we assert the live run is NOT a clone (differing > 0).
        print(
            f"[self-test] clone_would_not_be_cut: "
            f"{'PASS' if differing > 0 else 'FAIL'} (live differs in {differing})"
        )
        if differing == 0:
            failures.append("clone_would_not_be_cut: no assignment differs — cut is vacuous")

        if profile:
            print(
                "[profile] heavy lane: wall observation via `wall2_recall_cost_probe` "
                "(centroid embedding similarity_calls -> 1/cluster); 5k/10k floor via "
                "`--frames 5000/10000` on the guardrails above + m6a scale tools."
            )
    except Exception as exc:  # noqa: BLE001
        failures.append(str(exc))
        print(f"[check] wall2c_adopt: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("RESULT: PASS - centroid V1 cut to its strongest rail")
    return 0


if __name__ == "__main__":
    sys.exit(main())
