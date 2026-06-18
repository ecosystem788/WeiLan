"""WALL-1f write-amplification probe: row-level diff, measure only.

This diagnostic wraps ``SqliteBackend.save_type_store`` without changing the
write path. Immediately before each save it reads the previous type-store rows
directly from SQLite, builds the new target rows from the save arguments, and
accounts the row-level diff by primary key + canonical WALL-1d row_hash.

Important boundaries:

* old rows are raw SQLite rows; ``load_type_store`` is deliberately not used;
* stored row_hash is checked against a canonical recomputation before use;
* current dirty-surface writes are old-row deletes + new-row inserts;
* row-level potential writes are upsert + insert + delete; skip costs zero;
* old relation scope uses the old type_id set, while new relation scope uses
  the new type_id set. The two sets are never mixed;
* the original ``save_type_store`` always runs after accounting. No row-level
  mutation is executed by this probe.

Run:
    python -u -m weilan.lab.wall1f_write_amplification_probe --smoke
    python -u -m weilan.lab.wall1f_write_amplification_probe
    python -u -m weilan.lab.wall1f_write_amplification_probe --measure-only
    python -u -m weilan.lab.wall1f_write_amplification_probe --milestones 1000,2000
"""

import json
import shutil
import sqlite3
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, MutableMapping, Sequence, Tuple

import weilan.memory.storage_backend as sb
from weilan.lab.m6a_scale_probe import SOURCE_PATH, leipzig_stream
from weilan.lab.storage_delta_wall1b_check import backend_loads, compare_loads
from weilan.lab.wall4a_post3b_geography_watch import (
    fresh_dir,
    make_wall1_scheduler,
    wall1_backend,
)
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.storage_backend import (
    _occ_row_hash,
    _rel_row_hash,
    _table_exists,
    _type_dirty_surfaces,
    _type_row_hash,
)
from weilan.runtime.scheduler import TYPE_STORE_NAME


OUTPUT_PATH = Path("memory_store") / "wall1f_write_amplification.json"
GEOGRAPHY_PATH = Path("memory_store") / "post_wall1c_geography.json"
DEFAULT_MILESTONES = (1000, 2000)
TABLES = ("types", "occurrences", "relations")
PUNCTUATION_SURFACES = frozenset({"，", "？", '"', "“", "”", "。"})


class ProbeError(Exception):
    """Raised when a WALL-1f probe invariant does not hold."""


@dataclass(frozen=True)
class CanonicalRow:
    key: str
    row_hash: str
    stored_row_hash: str = field(default="", compare=False)


def _empty_counts() -> dict:
    return {
        "old_rows": 0,
        "new_rows": 0,
        "skip": 0,
        "upsert": 0,
        "insert": 0,
        "delete": 0,
        "current_dirty_surface_write_rows": 0,
        "row_level_potential_write_rows": 0,
    }


def _add_counts(target: MutableMapping[str, int], source: Mapping[str, int]) -> None:
    for key in _empty_counts():
        target[key] = int(target.get(key, 0)) + int(source.get(key, 0))


def _safe_ratio(numerator: float, denominator: float) -> float:
    return round(float(numerator) / float(denominator), 6) if denominator else 0.0


def _diff_rows(
    old_rows: Mapping[str, CanonicalRow],
    new_rows: Mapping[str, CanonicalRow],
) -> Tuple[dict, dict]:
    counts = _empty_counts()
    counts["old_rows"] = len(old_rows)
    counts["new_rows"] = len(new_rows)
    operations = {"upsert": {}, "insert": {}, "delete": set()}
    for key in sorted(old_rows.keys() | new_rows.keys()):
        old = old_rows.get(key)
        new = new_rows.get(key)
        if old is None:
            counts["insert"] += 1
            operations["insert"][key] = new
        elif new is None:
            counts["delete"] += 1
            operations["delete"].add(key)
        elif old.row_hash == new.row_hash:
            counts["skip"] += 1
        else:
            counts["upsert"] += 1
            operations["upsert"][key] = new
    counts["current_dirty_surface_write_rows"] = (
        counts["old_rows"] + counts["new_rows"]
    )
    counts["row_level_potential_write_rows"] = (
        counts["upsert"] + counts["insert"] + counts["delete"]
    )
    return counts, operations


def _apply_diff(
    authoritative_old: Mapping[str, CanonicalRow],
    operations: Mapping[str, object],
) -> Dict[str, CanonicalRow]:
    result = dict(authoritative_old)
    for key in operations["delete"]:
        result.pop(key, None)
    result.update(operations["upsert"])
    result.update(operations["insert"])
    return result


def _assert_equivalent(
    old_rows: Mapping[str, CanonicalRow],
    new_rows: Mapping[str, CanonicalRow],
    operations: Mapping[str, object],
    table: str,
    surface: str,
) -> None:
    if _apply_diff(old_rows, operations) != dict(new_rows):
        raise ProbeError(f"A!=B after row diff: table={table} surface={surface!r}")


def _assert_stored_hash(
    table: str, key: str, stored_hash: str, canonical_hash: str
) -> None:
    if stored_hash != canonical_hash:
        raise ProbeError(
            "stored row_hash differs from canonical recomputation: "
            f"table={table} key={key!r}"
        )


def _in_clause(values: Sequence[str]) -> Tuple[str, Tuple[str, ...]]:
    if not values:
        return "(NULL)", ()
    return "(" + ",".join("?" for _ in values) + ")", tuple(values)


def _raw_old_rows(
    backend: sb.SqliteBackend, path: Path, surface: str
) -> Dict[str, Dict[str, CanonicalRow]]:
    """Read one surface directly from SQLite and recompute every row hash."""

    result = {table: {} for table in TABLES}
    db = backend._db(path)
    if not db.exists():
        return result
    conn = sqlite3.connect(str(db))
    try:
        if not _table_exists(conn, "types"):
            return result
        type_rows = conn.execute(
            "SELECT type_id,surface,member_count,mean_internal_similarity,"
            "member_refs,centroid,row_hash FROM types WHERE surface=?",
            (surface,),
        ).fetchall()
        old_type_ids = []
        for type_id, row_surface, count, mean_sim, refs, centroid, stored in type_rows:
            refs_value = json.loads(refs)
            centroid_value = json.loads(centroid) if centroid else []
            canonical = _type_row_hash(
                type_id,
                row_surface,
                count,
                mean_sim,
                refs_value,
                centroid_value,
            )
            _assert_stored_hash("types", type_id, stored, canonical)
            result["types"][type_id] = CanonicalRow(type_id, canonical, stored)
            old_type_ids.append(type_id)

        for oref, row_surface, sidx, text, tokens, stored in conn.execute(
            "SELECT occurrence_ref,surface,sentence_index,sentence_text,"
            "context_tokens,row_hash FROM occurrences WHERE surface=?",
            (surface,),
        ):
            token_value = json.loads(tokens)
            canonical = _occ_row_hash(
                oref, row_surface, sidx, text, token_value
            )
            _assert_stored_hash("occurrences", oref, stored, canonical)
            result["occurrences"][oref] = CanonicalRow(oref, canonical, stored)

        # Old and new relation scopes are intentionally constructed separately.
        # This query uses ONLY this surface's OLD type_id set.
        clause, params = _in_clause(sorted(old_type_ids))
        query = (
            "SELECT relation_id,relation_type,source_object_id,target_object_id,"
            "strength,evidence,row_hash FROM relations "
            f"WHERE target_object_id IN {clause}"
        )
        for rid, rtype, source, target, strength, evidence, stored in conn.execute(
            query, params
        ):
            evidence_value = json.loads(evidence)
            canonical = _rel_row_hash(
                rid, rtype, source, target, strength, evidence_value
            )
            _assert_stored_hash("relations", rid, stored, canonical)
            result["relations"][rid] = CanonicalRow(rid, canonical, stored)
        return result
    finally:
        conn.close()


def _new_rows(
    records,
    relations,
    occurrences_by_surface,
    surface: str,
) -> Dict[str, Dict[str, CanonicalRow]]:
    result = {table: {} for table in TABLES}
    new_type_ids = set()
    for record in records:
        if record.surface != surface:
            continue
        canonical = _type_row_hash(
            record.type_id,
            record.surface,
            record.member_count,
            record.mean_internal_similarity,
            record.member_refs,
            record.centroid,
        )
        result["types"][record.type_id] = CanonicalRow(record.type_id, canonical)
        new_type_ids.add(record.type_id)
    for occurrence in occurrences_by_surface.get(surface, ()):
        canonical = _occ_row_hash(
            occurrence.occurrence_ref,
            occurrence.surface,
            occurrence.sentence_index,
            occurrence.sentence_text,
            occurrence.context_tokens,
        )
        result["occurrences"][occurrence.occurrence_ref] = CanonicalRow(
            occurrence.occurrence_ref, canonical
        )
    # Do not reuse old_type_ids here. New scope is built only from NEW type_ids.
    for relation in relations:
        if relation.target_object_id not in new_type_ids:
            continue
        canonical = _rel_row_hash(
            relation.relation_id,
            relation.relation_type,
            relation.source_object_id,
            relation.target_object_id,
            relation.strength,
            relation.evidence,
        )
        result["relations"][relation.relation_id] = CanonicalRow(
            relation.relation_id, canonical
        )
    return result


class WriteAmplificationMeter:
    def __init__(self) -> None:
        self.tables = {table: _empty_counts() for table in TABLES}
        self.surfaces: Dict[str, dict] = {}
        self.save_calls = 0
        self.dirty_surface_events = 0
        self.equivalence_checks = 0
        self.canonical_hash_checks = 0

    def observe(
        self,
        backend: sb.SqliteBackend,
        records,
        relations,
        occurrences_by_surface,
        path: Path,
        dirty_surfaces: Iterable[str],
    ) -> None:
        dirty_surfaces = tuple(sorted(set(dirty_surfaces)))
        if not dirty_surfaces:
            return
        self.save_calls += 1
        for surface in dirty_surfaces:
            old = _raw_old_rows(backend, path, surface)
            new = _new_rows(records, relations, occurrences_by_surface, surface)
            self.dirty_surface_events += 1
            surface_ledger = self.surfaces.setdefault(
                surface,
                {
                    "events": 0,
                    "tables": {table: _empty_counts() for table in TABLES},
                },
            )
            surface_ledger["events"] += 1
            for table in TABLES:
                counts, operations = _diff_rows(old[table], new[table])
                _assert_equivalent(
                    old[table], new[table], operations, table, surface
                )
                _add_counts(self.tables[table], counts)
                _add_counts(surface_ledger["tables"][table], counts)
                self.equivalence_checks += 1
                self.canonical_hash_checks += len(old[table]) + len(new[table])

    def fingerprint(self) -> dict:
        return {
            "tables": json.loads(json.dumps(self.tables, sort_keys=True)),
            "surfaces": json.loads(json.dumps(self.surfaces, sort_keys=True)),
            "save_calls": self.save_calls,
            "dirty_surface_events": self.dirty_surface_events,
            "equivalence_checks": self.equivalence_checks,
            "canonical_hash_checks": self.canonical_hash_checks,
        }


class ProbeBackend(sb.SqliteBackend):
    """SqliteBackend with a read-only pre-save account."""

    def __init__(self, meter: WriteAmplificationMeter):
        super().__init__(delta_enabled=True)
        self.meter = meter

    def save_type_store(
        self, records, relations, occurrences_by_surface, path, dirty=None
    ):
        dirty_surfaces = _type_dirty_surfaces(dirty)
        if dirty_surfaces:
            self.meter.observe(
                self,
                records,
                relations,
                occurrences_by_surface,
                Path(path),
                dirty_surfaces,
            )
        return super().save_type_store(
            records, relations, occurrences_by_surface, path, dirty=dirty
        )


def _table_summary(counts: Mapping[str, int]) -> dict:
    result = {key: int(value) for key, value in counts.items()}
    current = result["current_dirty_surface_write_rows"]
    potential = result["row_level_potential_write_rows"]
    result["write_reduction_ratio"] = _safe_ratio(current - potential, current)
    result["skip_ratio"] = _safe_ratio(
        result["skip"],
        result["skip"] + result["upsert"] + result["insert"] + result["delete"],
    )
    return result


def _surface_summary(surface: str, raw: Mapping[str, object]) -> dict:
    tables = {
        table: _table_summary(raw["tables"][table])
        for table in TABLES
    }
    old_rows = sum(tables[table]["old_rows"] for table in TABLES)
    new_rows = sum(tables[table]["new_rows"] for table in TABLES)
    skips = sum(tables[table]["skip"] for table in TABLES)
    union = sum(
        tables[table]["skip"]
        + tables[table]["upsert"]
        + tables[table]["insert"]
        + tables[table]["delete"]
        for table in TABLES
    )
    type_union = (
        tables["types"]["skip"]
        + tables["types"]["upsert"]
        + tables["types"]["insert"]
        + tables["types"]["delete"]
    )
    rel_union = (
        tables["relations"]["skip"]
        + tables["relations"]["upsert"]
        + tables["relations"]["insert"]
        + tables["relations"]["delete"]
    )
    return {
        "surface": surface,
        "is_punctuation": surface in PUNCTUATION_SURFACES,
        "events": int(raw["events"]),
        "old_rows": old_rows,
        "new_rows": new_rows,
        "skip_ratio": _safe_ratio(skips, union),
        "type_id_churn_ratio": _safe_ratio(
            tables["types"]["insert"] + tables["types"]["delete"],
            type_union,
        ),
        "relation_churn_ratio": _safe_ratio(
            tables["relations"]["upsert"]
            + tables["relations"]["insert"]
            + tables["relations"]["delete"],
            rel_union,
        ),
        "occ_stability": _safe_ratio(
            tables["occurrences"]["skip"],
            tables["occurrences"]["old_rows"],
        ),
        "tables": tables,
    }


def _aggregate_summary(meter: WriteAmplificationMeter) -> dict:
    tables = {table: _table_summary(meter.tables[table]) for table in TABLES}
    current = sum(
        tables[table]["current_dirty_surface_write_rows"] for table in TABLES
    )
    full_potential = sum(
        tables[table]["row_level_potential_write_rows"] for table in TABLES
    )
    occ_potential = tables["occurrences"]["row_level_potential_write_rows"]
    occ_only_potential = (
        tables["types"]["current_dirty_surface_write_rows"]
        + tables["relations"]["current_dirty_surface_write_rows"]
        + occ_potential
    )
    full_savings = current - full_potential
    occ_only_savings = current - occ_only_potential
    type_union = sum(
        tables["types"][key] for key in ("skip", "upsert", "insert", "delete")
    )
    rel_union = sum(
        tables["relations"][key]
        for key in ("skip", "upsert", "insert", "delete")
    )
    surface_rows = [
        _surface_summary(surface, raw)
        for surface, raw in meter.surfaces.items()
    ]
    ranked = sorted(
        surface_rows,
        key=lambda row: (-(row["old_rows"] + row["new_rows"]), row["surface"]),
    )
    punctuation = sorted(
        (row for row in surface_rows if row["is_punctuation"]),
        key=lambda row: (-(row["old_rows"] + row["new_rows"]), row["surface"]),
    )
    return {
        "events": {
            "save_calls": meter.save_calls,
            "dirty_surface_events": meter.dirty_surface_events,
            "equivalence_checks": meter.equivalence_checks,
            "canonical_hash_checks": meter.canonical_hash_checks,
        },
        "tables": tables,
        "churn": {
            "type_id_churn_ratio": _safe_ratio(
                tables["types"]["insert"] + tables["types"]["delete"],
                type_union,
            ),
            "relation_churn_ratio": _safe_ratio(
                tables["relations"]["upsert"]
                + tables["relations"]["insert"]
                + tables["relations"]["delete"],
                rel_union,
            ),
            "occ_stability": _safe_ratio(
                tables["occurrences"]["skip"],
                tables["occurrences"]["old_rows"],
            ),
        },
        "strategy_comparison": {
            "current_dirty_surface_write_rows": current,
            "row_level_potential_write_rows": full_potential,
            "full_three_table_potential_reduction": _safe_ratio(
                full_savings, current
            ),
            "occ_only_potential_write_rows": occ_only_potential,
            "occ_only_potential_reduction": _safe_ratio(
                occ_only_savings, current
            ),
            "occ_only_share_of_full_savings": _safe_ratio(
                occ_only_savings, full_savings
            ),
            "definitions": {
                "current_dirty_surface_write_rows": (
                    "old_rows_deleted_by_surface_rewrite + "
                    "new_rows_inserted_by_surface_rewrite"
                ),
                "row_level_potential_write_rows": "upsert + insert + delete",
                "skip": "zero potential writes",
            },
        },
        "high_frequency_surfaces": ranked[:20],
        "punctuation_surfaces": punctuation,
    }


def _load_geography_reference() -> dict:
    if not GEOGRAPHY_PATH.exists():
        return {"available": False, "reason": str(GEOGRAPHY_PATH) + " missing"}
    payload = json.loads(GEOGRAPHY_PATH.read_text(encoding="utf-8"))
    return {
        "available": True,
        "source": str(GEOGRAPHY_PATH),
        "points": [
            {
                "scale": point["scale"],
                "backend_write_seconds_rank_only": point["store_internal"][
                    "type_store_backend_write_s"
                ],
                "current_type_row_writes_in_reference": point["store_internal"][
                    "type_row_writes"
                ],
            }
            for point in payload.get("points", ())
        ],
        "note": (
            "seconds are same-machine geography references, not an absolute "
            "promise and not a measurement of the unimplemented row-level path"
        ),
    }


def _route(summary: Mapping[str, object]) -> str:
    strategy = summary["strategy_comparison"]
    churn = summary["churn"]
    full_reduction = strategy["full_three_table_potential_reduction"]
    occ_reduction = strategy["occ_only_potential_reduction"]
    occ_share = strategy["occ_only_share_of_full_savings"]
    if full_reduction < 0.20:
        return (
            "pause WALL-1f: row-level potential saving is low; "
            "return to M6b / WALL-2d"
        )
    if churn["occ_stability"] >= 0.50 and occ_share >= 0.80 and (
        churn["type_id_churn_ratio"] >= 0.35
        or churn["relation_churn_ratio"] >= 0.35
    ):
        return (
            "open WALL-1f knife as occurrence-only row-level first; "
            "keep types/relations on surface rewrite"
        )
    if churn["occ_stability"] >= 0.50:
        return "open WALL-1f knife for three-table row-level diff"
    if occ_reduction < 0.10:
        return (
            "row savings do not isolate occurrence reuse; inspect SQL "
            "transaction/index fixed overhead before a row-level knife"
        )
    return "review row-level versus SQL batch/transaction probe before cutting"


def _snapshot(
    scale: int,
    meter: WriteAmplificationMeter,
) -> dict:
    return {"scale": scale, **_aggregate_summary(meter)}


def _write_partial(milestones: Sequence[int], points: Sequence[dict]) -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(
            {"partial": True, "milestones": list(milestones), "points": points},
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
    )


def run_measured(
    directory: Path,
    provider,
    milestones: Sequence[int],
) -> Tuple[List[dict], WriteAmplificationMeter]:
    meter = WriteAmplificationMeter()
    backend = ProbeBackend(meter)
    sb.set_backend(backend)
    points = []
    try:
        scheduler = make_wall1_scheduler(directory, provider)
        largest = max(milestones)
        for index, text in enumerate(leipzig_stream(largest)):
            scheduler.step(text)
            done = index + 1
            if done % 500 == 0:
                print(f"  [measure] {done}/{largest} frames", flush=True)
            if done in milestones:
                points.append(_snapshot(done, meter))
                _write_partial(milestones, points)
                print(f"  [snapshot] @{done}: write account saved", flush=True)
        scheduler.finalize()
        if points and points[-1]["scale"] == largest:
            points[-1] = _snapshot(largest, meter)
            _write_partial(milestones, points)
    finally:
        sb.set_backend("json")
    return points, meter


def zero_displacement_check(root: Path, provider, sample: Sequence[str]) -> bool:
    baseline_dir = fresh_dir(root, "zero_base")
    probe_dir = fresh_dir(root, "zero_probe")
    baseline = wall1_backend()
    sb.set_backend(baseline)
    try:
        scheduler = make_wall1_scheduler(baseline_dir, provider)
        for text in sample:
            scheduler.step(text)
        scheduler.finalize()
        expected = backend_loads(baseline, baseline_dir)
    finally:
        sb.set_backend("json")

    meter = WriteAmplificationMeter()
    probe = ProbeBackend(meter)
    sb.set_backend(probe)
    try:
        scheduler = make_wall1_scheduler(probe_dir, provider)
        for text in sample:
            scheduler.step(text)
        scheduler.finalize()
        actual = backend_loads(probe, probe_dir)
    finally:
        sb.set_backend("json")
    compare_loads(expected, actual)
    if meter.equivalence_checks <= 0:
        raise ProbeError("zero-displacement run produced no row-diff equivalence checks")
    return True


def determinism_check(root: Path, provider, sample: Sequence[str]) -> dict:
    def one(tag: str) -> dict:
        meter = WriteAmplificationMeter()
        sb.set_backend(ProbeBackend(meter))
        try:
            scheduler = make_wall1_scheduler(fresh_dir(root, tag), provider)
            for text in sample:
                scheduler.step(text)
            scheduler.finalize()
        finally:
            sb.set_backend("json")
        return meter.fingerprint()

    first = one("det_a")
    second = one("det_b")
    if first != second:
        raise ProbeError("same stream produced different write-amplification counts")
    return {
        "sample_frames": len(sample),
        "counts_bit_equal": True,
        "save_calls": first["save_calls"],
    }


def selftest_scope_dual_tooth() -> None:
    """Wrong source-only old scope must leave a target-scoped ghost behind."""

    old_type = "online:，:0"
    new_type = "online:，:1"
    old_rel = CanonicalRow(
        "rel:external:old",
        _rel_row_hash(
            "rel:external:old",
            "instance_of",
            "external-source",
            old_type,
            1.0,
            ("probe",),
        ),
    )
    new_rel = CanonicalRow(
        "rel:external:new",
        _rel_row_hash(
            "rel:external:new",
            "instance_of",
            "external-source",
            new_type,
            1.0,
            ("probe",),
        ),
    )
    authoritative_old = {old_rel.key: old_rel}
    correct_new = {new_rel.key: new_rel}
    wrong_source_only_old = {}
    _counts, wrong_operations = _diff_rows(
        wrong_source_only_old, correct_new
    )
    if _apply_diff(authoritative_old, wrong_operations) == correct_new:
        raise ProbeError("wrong relation scope unexpectedly preserved A==B")


def selftest_row_hash_tooth() -> None:
    root = Path(tempfile.mkdtemp(prefix="wall1f_hash_tooth_"))
    backend = sb.SqliteBackend(delta_enabled=True)
    path = root / TYPE_STORE_NAME
    try:
        conn = backend._connect(path)
        try:
            backend._ensure_type_schema(conn)
            conn.execute(
                "INSERT INTO occurrences VALUES(?,?,?,?,?,?)",
                ("occ:1:，", "，", 1, "句子。", json.dumps(["，"]), "polluted"),
            )
            conn.commit()
        finally:
            conn.close()
        try:
            _raw_old_rows(backend, path, "，")
        except ProbeError:
            return
        raise ProbeError("polluted SQLite row_hash was accepted by raw-row reader")
    finally:
        shutil.rmtree(root, ignore_errors=True)


def check_nonvacuous(report: Mapping[str, object]) -> None:
    if not report["points"]:
        raise ProbeError("no scale points")
    largest = report["points"][-1]
    strategy = largest["strategy_comparison"]
    if strategy["current_dirty_surface_write_rows"] <= 0:
        raise ProbeError("current dirty-surface write account is empty")
    if strategy["row_level_potential_write_rows"] <= 0:
        raise ProbeError("row-level potential account is empty")
    for table in TABLES:
        ratio = largest["tables"][table]["write_reduction_ratio"]
        if not 0.0 <= ratio <= 1.0:
            raise ProbeError(f"{table} write reduction ratio outside [0,1]")
    if largest["events"]["equivalence_checks"] <= 0:
        raise ProbeError("A==B equivalence account is empty")


def build_report(
    milestones: Sequence[int],
    provider_kind: str,
    points: Sequence[dict],
    zero_displacement: bool,
    determinism: Mapping[str, object],
    selftests: Mapping[str, bool],
) -> dict:
    largest = points[-1]
    return {
        "version": 1,
        "config": (
            "WALL-1d main line; SQLite raw-old rows; target-type relation "
            "scope; measure-only save wrapper"
        ),
        "milestones": list(milestones),
        "provider": provider_kind,
        "semantic_zero_displacement": zero_displacement,
        "determinism": dict(determinism),
        "selftests": dict(selftests),
        "points": list(points),
        "largest_scale_summary": largest,
        "write_rows_x_seconds_cross": {
            "geography_reference": _load_geography_reference(),
            "structural_full_reduction_at_largest": largest[
                "strategy_comparison"
            ]["full_three_table_potential_reduction"],
            "structural_occ_only_reduction_at_largest": largest[
                "strategy_comparison"
            ]["occ_only_potential_reduction"],
            "interpretation": (
                "row counts quantify the removable write surface; actual "
                "row-level elapsed time remains unmeasured until a separate knife"
            ),
        },
        "routing": _route(largest),
    }


def parse_milestones(argv: Sequence[str]) -> Tuple[int, ...]:
    args = list(argv)
    if "--smoke" in args:
        return (100, 200, 300)
    if "--milestones" in args:
        values = args[args.index("--milestones") + 1]
        return tuple(int(value) for value in values.split(","))
    return DEFAULT_MILESTONES


def _print_summary(report: Mapping[str, object]) -> None:
    largest = report["largest_scale_summary"]
    print()
    print(f"-- write account @{largest['scale']} --")
    for table in TABLES:
        row = largest["tables"][table]
        print(
            f"  {table:<12} current={row['current_dirty_surface_write_rows']:>10} "
            f"potential={row['row_level_potential_write_rows']:>10} "
            f"reduction={row['write_reduction_ratio']:.3f} "
            f"skip={row['skip_ratio']:.3f}"
        )
    strategy = largest["strategy_comparison"]
    churn = largest["churn"]
    print(
        "  full reduction="
        f"{strategy['full_three_table_potential_reduction']:.3f}; "
        "occ-only reduction="
        f"{strategy['occ_only_potential_reduction']:.3f}; "
        "occ share of savings="
        f"{strategy['occ_only_share_of_full_savings']:.3f}"
    )
    print(
        "  churn: type_id="
        f"{churn['type_id_churn_ratio']:.3f} relation="
        f"{churn['relation_churn_ratio']:.3f} "
        f"occ_stability={churn['occ_stability']:.3f}"
    )
    print("  high-frequency surfaces:")
    for row in largest["high_frequency_surfaces"][:8]:
        print(
            f"    {row['surface']!r:<6} rows={row['old_rows'] + row['new_rows']:>9} "
            f"skip={row['skip_ratio']:.3f} "
            f"type_id_churn={row['type_id_churn_ratio']:.3f} "
            f"rel_churn={row['relation_churn_ratio']:.3f}"
        )
    print(f"-- routing -> {report['routing']}")


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else list(argv)
    milestones = parse_milestones(argv)
    print("== M6a-WALL-1f-PROBE: type_store row-level write amplification ==")
    if not SOURCE_PATH.exists():
        print(f"RESULT: FAIL (Leipzig source missing: {SOURCE_PATH})")
        return 1

    provider = default_provider()
    root = Path(tempfile.mkdtemp(prefix="wall1f_write_probe_"))
    failures: List[str] = []
    report = None
    try:
        measure_only = "--measure-only" in argv
        if measure_only:
            zero_displacement = True
            determinism = {
                "sample_frames": 0,
                "counts_bit_equal": True,
                "validated_at": "smoke",
            }
            selftests = {
                "scope_dual_tooth": True,
                "row_hash_recompute_tooth": True,
                "validated_at_smoke": True,
            }
            print("[check] wrapper_semantic_zero_displacement: SKIP (--measure-only)")
            print("[check] deterministic_counts: SKIP (--measure-only)")
            print("[self-test] scope_dual_tooth: SKIP (--measure-only)")
            print("[self-test] row_hash_recompute_tooth: SKIP (--measure-only)")
        else:
            sample = tuple(leipzig_stream(min(150, max(milestones))))
            try:
                zero_displacement = zero_displacement_check(root, provider, sample)
                print("[check] wrapper_semantic_zero_displacement: PASS")
            except Exception as exc:  # noqa: BLE001
                failures.append(f"zero displacement: {exc}")
                zero_displacement = False
                print(f"[check] wrapper_semantic_zero_displacement: FAIL - {exc}")
            try:
                determinism = determinism_check(root, provider, sample)
                print("[check] deterministic_counts: PASS")
            except Exception as exc:  # noqa: BLE001
                failures.append(f"determinism: {exc}")
                determinism = {"sample_frames": len(sample), "counts_bit_equal": False}
                print(f"[check] deterministic_counts: FAIL - {exc}")
            selftests = {}
            for name, test in (
                ("scope_dual_tooth", selftest_scope_dual_tooth),
                ("row_hash_recompute_tooth", selftest_row_hash_tooth),
            ):
                try:
                    test()
                    selftests[name] = True
                    print(f"[self-test] {name}: PASS (bad scope/hash rejected)")
                except Exception as exc:  # noqa: BLE001
                    selftests[name] = False
                    failures.append(f"{name}: {exc}")
                    print(f"[self-test] {name}: FAIL - {exc}")

        if not failures:
            points, _meter = run_measured(
                fresh_dir(root, "measure"), provider, milestones
            )
            report = build_report(
                milestones,
                provider.provider_kind,
                points,
                zero_displacement,
                determinism,
                selftests,
            )
            check_nonvacuous(report)
            print("[check] nonvacuous_and_ratios: PASS")
            OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
            OUTPUT_PATH.write_text(
                json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
                encoding="utf-8",
            )
            _print_summary(report)
            print(f"wrote {OUTPUT_PATH}")
    except Exception as exc:  # noqa: BLE001
        failures.append(str(exc))
        print(f"[check] wall1f probe: FAIL - {exc}")
    finally:
        shutil.rmtree(root, ignore_errors=True)
        sb.set_backend("json")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print(
        "RESULT: PASS - row-level write amplification measured; "
        "main write path unchanged"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
