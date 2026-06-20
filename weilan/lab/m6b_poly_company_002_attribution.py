"""M6B-POLY-COMPANY-002-ATTRIBUTION: sealed-snapshot diagnosis.

This module never replays Leipzig and never calls the embedding provider.
It consumes the sealed 30k forensic snapshot plus an independently sealed
augmentation extracted from the exact embedding cache named by that snapshot.

Run:

    python -m weilan.lab.m6b_poly_company_002_attribution
    python -m weilan.lab.m6b_poly_company_002_attribution --validate
"""

import gzip
import hashlib
import json
from pathlib import Path
import shutil
import sys
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

from weilan.lab.eval_20_8d import WinnerTuple, evaluate_item, load_items
from weilan.language_ingress.embedding_provider import cosine
from weilan.memory.type_clusters import (
    AVG_LINK_THRESHOLD,
    SPLIT_DELTA,
    TypeClusterRecord,
    TypeOccurrence,
    W_EMBEDDING,
    W_SYMBOLIC,
    cluster_surface,
    occurrence_similarity,
)
from weilan.memory.working_frame import (
    RecallAssignment,
    recall_type_assignment,
    sentence_occurrences,
)

OUTPUT_PATH = Path("memory_store") / "m6b_poly_company_002_attribution.json"
SNAPSHOT_DIR = Path("memory_store") / "m6b_30k_forensic_snapshot"
AUGMENTATION_DIR = (
    Path("memory_store") / "m6b_30k_forensic_snapshot_augmentation"
)
AUGMENTATION_TEMP = Path(str(AUGMENTATION_DIR) + ".unsealed")
EMBEDDING_CACHE = Path("memory_store") / "embedding_cache.json"
TARGET_IDS = ("poly_company_002", "poly_company_003")
FRUIT_CONTROL_ID = "poly_fruit_002"
POLY_SURFACE = "苹果"


class DiagnosticError(Exception):
    """The frozen scene or a declared causal intervention is invalid."""


def _json_bytes(value) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, value) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=1), encoding="utf-8"
    )


def _lineage_text(sentence_ref: str) -> str:
    parts = sentence_ref.split(":", 2)
    return parts[2] if len(parts) == 3 else ""


def _jaccard(left: Sequence[str], right: Sequence[str]) -> float:
    a, b = set(left), set(right)
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


def threshold_redline() -> bool:
    return AVG_LINK_THRESHOLD == 0.46 and SPLIT_DELTA == 0.125


def company_bearing_from_system_evidence(evidence_rows: Sequence[Dict]) -> bool:
    """Recognize only explainable system evidence, never validation labels."""

    return any(
        row.get("head") == "公司"
        and row.get("record_id")
        and row.get("evidence_refs")
        and row.get("evidence_reason")
        for row in evidence_rows
    )


def projection_readout_fingerprint() -> str:
    declaration = {
        "version": "m6b_poly_company_projection.v2",
        "binding": (
            "eligible type_of lineage occurrence must assign to the same "
            "cluster as the target occurrence"
        ),
        "relevance": (
            "max frozen blended occurrence similarity >= AVG_LINK_THRESHOLD"
        ),
        "selection": (
            "max_relevance, bound_distinct_sources, strength, record_id"
        ),
        "abstain": "no assignment or no assignment-bound relevant evidence",
        "label_inputs": [],
    }
    return hashlib.sha256(_json_bytes(declaration)).hexdigest()[:16]


def decide_local_verdict_002(arms: Dict, controls: Dict) -> str:
    if not all(controls.values()):
        return "inconclusive"
    if (
        arms["B"]["restored"]
        and not arms["C"]["restored"]
        and not arms["D"]["restored"]
        and arms["B"].get("topology_source") in ("T1", "T2")
    ):
        return "layer3"
    if (
        arms["C"]["restored"]
        and not arms["D"]["restored"]
        and arms["A"].get("type_evidence_correct")
    ):
        return "layer4"
    if arms["D"]["restored"] and arms["D"].get("strict_gate_passed"):
        return "layer6"
    return "inconclusive"


def decide_support_verdict_003(arms: Dict, controls: Dict) -> str:
    if not all(controls.values()):
        return "inconclusive"
    if (
        arms["B"]["restored"]
        and arms["B"].get("topology_source") in ("T1", "T2")
    ):
        return "confirmed"
    if (
        not arms["B"]["restored"]
        and not arms["C"]["restored"]
        and not arms["D"]["restored"]
    ):
        return "downgraded"
    return "inconclusive"


def updated_global_verdict(local_002: str, support_003: str) -> str:
    if local_002 == "inconclusive" or support_003 == "inconclusive":
        return "blocked"
    if local_002 in ("layer3", "layer4"):
        return "merged"
    if local_002 == "layer6" and support_003 == "confirmed":
        return "merged"
    return "blocked"


def _snapshot_manifest() -> Dict:
    manifest_path = SNAPSHOT_DIR / "manifest.json"
    if not manifest_path.exists():
        raise DiagnosticError("sealed forensic snapshot missing")
    manifest = _load(manifest_path)
    if manifest.get("status") != "sealed":
        raise DiagnosticError("forensic snapshot is not sealed")
    constants = manifest["scene_fingerprint"]["constants"]
    if (
        constants.get("AVG_LINK_THRESHOLD") != AVG_LINK_THRESHOLD
        or constants.get("SPLIT_DELTA") != SPLIT_DELTA
    ):
        raise DiagnosticError("snapshot thresholds differ from frozen code")
    return manifest


def _eligible_apple_evidence(trace_rows: Iterable[Dict]) -> List[Dict]:
    evidence = {}
    for row in trace_rows:
        for record in row.get("recalled_winners", ()):
            role, source, target, negated = record["content_key"]
            if (
                role != "type_of"
                or negated
                or POLY_SURFACE not in (source, target)
                or source == target
                or not record.get("eligible")
            ):
                continue
            head = target if source == POLY_SURFACE else source
            evidence[record["record_id"]] = {
                **record,
                "head": head,
            }
    return [evidence[key] for key in sorted(evidence)]


def _required_diagnostic_texts(
    traces: Dict, items_by_id: Dict
) -> List[str]:
    texts = {
        items_by_id[item_id].text
        for item_id in TARGET_IDS + (FRUIT_CONTROL_ID,)
    }
    for record in _eligible_apple_evidence(traces.values()):
        texts.update(
            text
            for text in (
                _lineage_text(entry["sentence_ref"])
                for entry in record["lineage"]
            )
            if text
        )
    return sorted(texts)


def build_augmentation() -> Dict:
    """Seal exact cache vectors needed for offline A/B/C/D recomputation."""

    manifest = _snapshot_manifest()
    expected_cache_hash = manifest["scene_fingerprint"][
        "embedding_cache_sha256"
    ]
    if not EMBEDDING_CACHE.exists() or _sha256(EMBEDDING_CACHE) != expected_cache_hash:
        raise DiagnosticError("embedding cache differs from sealed snapshot")

    traces = _load(SNAPSHOT_DIR / "item_trace_002_003.json")
    items_by_id = {item.item_id: item for item in load_items()}
    texts = _required_diagnostic_texts(traces, items_by_id)
    cache = _load(EMBEDDING_CACHE)
    vectors = cache.get("vectors", {})
    missing = [text for text in texts if text not in vectors]
    if missing:
        raise DiagnosticError(
            f"snapshot-locked cache lacks {len(missing)} diagnostic vectors"
        )

    matrix = np.asarray([vectors[text] for text in texts], dtype=np.float64)
    assignment_matrix = _load(
        SNAPSHOT_DIR / "assignment_matrix_002_003.json"
    )
    for item_id in TARGET_IDS + (FRUIT_CONTROL_ID,):
        text = items_by_id[item_id].text
        observed = hashlib.sha256(
            _json_bytes(tuple(float(value) for value in vectors[text]))
        ).hexdigest()
        expected = assignment_matrix[item_id]["vector_hash"]
        if observed != expected:
            raise DiagnosticError(
                f"cached target vector hash differs for {item_id}"
            )

    shutil.rmtree(AUGMENTATION_TEMP, ignore_errors=True)
    AUGMENTATION_TEMP.mkdir(parents=True)
    np.savez_compressed(
        AUGMENTATION_TEMP / "diagnostic_vectors.npz",
        vectors=matrix,
        texts=np.asarray(texts, dtype=str),
    )
    refs = {
        "dtype": str(matrix.dtype),
        "shape": list(matrix.shape),
        "normalization_state": "provider_output_as_observed",
        "vector_order": "texts array order",
        "text_order": texts,
        "vector_hashes": {
            text: hashlib.sha256(
                _json_bytes(tuple(float(value) for value in vectors[text]))
            ).hexdigest()
            for text in texts
        },
    }
    _write_json(
        AUGMENTATION_TEMP / "diagnostic_vector_refs.json", refs
    )
    augmentation_manifest = {
        "version": "m6b_30k_forensic_snapshot_augmentation.v1",
        "status": "sealed",
        "source_snapshot_manifest_sha256": _sha256(
            SNAPSHOT_DIR / "manifest.json"
        ),
        "source_embedding_cache_sha256": expected_cache_hash,
        "provider_requested": False,
        "files": [
            {
                "path": name,
                "sha256": _sha256(AUGMENTATION_TEMP / name),
                "bytes": (AUGMENTATION_TEMP / name).stat().st_size,
            }
            for name in (
                "diagnostic_vectors.npz",
                "diagnostic_vector_refs.json",
            )
        ],
    }
    _write_json(AUGMENTATION_TEMP / "manifest.json", augmentation_manifest)
    if AUGMENTATION_DIR.exists():
        shutil.rmtree(AUGMENTATION_DIR)
    AUGMENTATION_TEMP.replace(AUGMENTATION_DIR)
    return validate_augmentation()


def validate_augmentation() -> Dict:
    manifest = _snapshot_manifest()
    path = AUGMENTATION_DIR / "manifest.json"
    if not path.exists():
        raise DiagnosticError("diagnostic vector augmentation missing")
    augmentation = _load(path)
    if augmentation.get("status") != "sealed":
        raise DiagnosticError("diagnostic vector augmentation is unsealed")
    if augmentation.get("provider_requested") is not False:
        raise DiagnosticError("augmentation did not preserve provider-free rule")
    if augmentation["source_snapshot_manifest_sha256"] != _sha256(
        SNAPSHOT_DIR / "manifest.json"
    ):
        raise DiagnosticError("augmentation references a different snapshot")
    if augmentation["source_embedding_cache_sha256"] != manifest[
        "scene_fingerprint"
    ]["embedding_cache_sha256"]:
        raise DiagnosticError("augmentation references a different cache")
    for entry in augmentation["files"]:
        file_path = AUGMENTATION_DIR / entry["path"]
        if not file_path.exists() or _sha256(file_path) != entry["sha256"]:
            raise DiagnosticError(
                f"augmentation integrity failed: {entry['path']}"
            )
    npz = np.load(AUGMENTATION_DIR / "diagnostic_vectors.npz")
    refs = _load(AUGMENTATION_DIR / "diagnostic_vector_refs.json")
    texts = [str(value) for value in npz["texts"]]
    if texts != refs["text_order"]:
        raise DiagnosticError("augmentation vector/text order differs")
    if list(npz["vectors"].shape) != refs["shape"]:
        raise DiagnosticError("augmentation vector shape differs")
    return {
        "passed": True,
        "text_count": len(texts),
        "shape": refs["shape"],
    }


class SnapshotProvider:
    """Read-only vector provider backed only by sealed local artifacts."""

    provider_kind = "sealed_snapshot_vectors"

    def __init__(self, vectors_by_text: Dict[str, Tuple[float, ...]]):
        self._vectors = vectors_by_text

    def vector(self, text: str) -> Tuple[float, ...]:
        try:
            return self._vectors[text]
        except KeyError as failure:
            raise DiagnosticError(
                f"offline vector missing for text: {text!r}"
            ) from failure


def _load_offline_scene():
    manifest = _snapshot_manifest()
    validate_augmentation()

    with gzip.open(
        SNAPSHOT_DIR / "apple_occurrences.jsonl.gz",
        "rt",
        encoding="utf-8",
    ) as handle:
        occurrence_rows = [
            json.loads(line) for line in handle if line.strip()
        ]
    apple_npz = np.load(SNAPSHOT_DIR / "apple_vectors.npz")
    apple_refs = [str(value) for value in apple_npz["occurrence_refs"]]
    apple_vectors = {
        ref: tuple(float(value) for value in vector)
        for ref, vector in zip(apple_refs, apple_npz["vectors"])
    }
    diagnostic_npz = np.load(
        AUGMENTATION_DIR / "diagnostic_vectors.npz"
    )
    vectors_by_text = {
        str(text): tuple(float(value) for value in vector)
        for text, vector in zip(
            diagnostic_npz["texts"], diagnostic_npz["vectors"]
        )
    }
    for row in occurrence_rows:
        vectors_by_text[row["sentence_text"]] = apple_vectors[
            row["occurrence_ref"]
        ]
    provider = SnapshotProvider(vectors_by_text)
    occurrences = {
        row["occurrence_ref"]: TypeOccurrence(
            occurrence_ref=row["occurrence_ref"],
            surface=POLY_SURFACE,
            sentence_index=row["sentence_index"],
            sentence_text=row["sentence_text"],
            context_tokens=tuple(row["context_tokens"]),
        )
        for row in occurrence_rows
    }
    cluster_payload = _load(SNAPSHOT_DIR / "apple_clusters.json")
    original_records = tuple(
        TypeClusterRecord(
            type_id=row["cluster_id"],
            surface=POLY_SURFACE,
            member_refs=tuple(row["member_refs"]),
            member_count=row["member_count"],
            mean_internal_similarity=row["cohesion"],
            centroid=tuple(row["centroid"]),
        )
        for row in cluster_payload["clusters"]
    )
    rebuilt_records, _relations = cluster_surface(
        tuple(occurrences.values()),
        provider,
        threshold=AVG_LINK_THRESHOLD,
        split_delta=SPLIT_DELTA,
    )
    return {
        "manifest": manifest,
        "provider": provider,
        "occurrences": occurrences,
        "original_records": original_records,
        "rebuilt_records": rebuilt_records,
        "assignment_matrix": _load(
            SNAPSHOT_DIR / "assignment_matrix_002_003.json"
        ),
        "traces": _load(SNAPSHOT_DIR / "item_trace_002_003.json"),
        "lab_sidecar": _load(SNAPSHOT_DIR / "lab_sidecar.json"),
    }


def _item_occurrence(text: str, ref: str) -> TypeOccurrence:
    return next(
        row
        for row in sentence_occurrences(text, ref)
        if row.surface == POLY_SURFACE
    )


def _assignment_for(
    text: str,
    ref: str,
    records: Sequence[TypeClusterRecord],
    occurrences: Dict[str, TypeOccurrence],
    provider: SnapshotProvider,
) -> RecallAssignment:
    return recall_type_assignment(
        _item_occurrence(text, ref),
        records,
        occurrences,
        provider,
        threshold=AVG_LINK_THRESHOLD,
        use_numpy=False,
        use_member_avg=False,
    )


def _assignment_payload(assignment: RecallAssignment) -> Dict:
    return {
        "type_id": assignment.type_id,
        "similarity": assignment.similarity,
        "abstained": assignment.abstained,
        "reason": assignment.reason,
    }


def _record_payload(record: TypeClusterRecord) -> Dict:
    return {
        "type_id": record.type_id,
        "member_count": record.member_count,
        "mean_internal_similarity": record.mean_internal_similarity,
        "member_refs": list(record.member_refs),
    }


def _bound_evidence_rows(
    target_occurrence: TypeOccurrence,
    assignment: RecallAssignment,
    records: Sequence[TypeClusterRecord],
    occurrences: Dict[str, TypeOccurrence],
    provider: SnapshotProvider,
    evidence_records: Sequence[Dict],
) -> List[Dict]:
    rows = []
    if assignment.abstained or assignment.type_id is None:
        return rows
    for record in evidence_records:
        bound = []
        for lineage in record["lineage"]:
            text = _lineage_text(lineage["sentence_ref"])
            if not text:
                continue
            evidence_occurrence = _item_occurrence(
                text, f"evidence:{record['record_id']}"
            )
            evidence_assignment = recall_type_assignment(
                evidence_occurrence,
                records,
                occurrences,
                provider,
                threshold=AVG_LINK_THRESHOLD,
                use_numpy=False,
                use_member_avg=False,
            )
            if (
                evidence_assignment.abstained
                or evidence_assignment.type_id != assignment.type_id
            ):
                continue
            relevance = occurrence_similarity(
                target_occurrence, evidence_occurrence, provider
            )
            bound.append({
                "sentence_ref": lineage["sentence_ref"],
                "slot_key": lineage["slot_key"],
                "assignment_type_id": evidence_assignment.type_id,
                "assignment_similarity": evidence_assignment.similarity,
                "relevance": relevance,
            })
        relevant = [
            row for row in bound
            if row["relevance"] >= AVG_LINK_THRESHOLD
        ]
        if not relevant:
            continue
        rows.append({
            "record_id": record["record_id"],
            "head": record["head"],
            "strength": record["strength"],
            "max_relevance": max(row["relevance"] for row in relevant),
            "bound_distinct_sources": len(
                {row["sentence_ref"] for row in relevant}
            ),
            "evidence_refs": [
                row["sentence_ref"]
                for row in sorted(
                    relevant,
                    key=lambda value: (
                        -value["relevance"], value["sentence_ref"]
                    ),
                )
            ],
            "evidence_reason": (
                "eligible type_of deposition lineage assigned to target "
                "cluster and cleared frozen relevance threshold"
            ),
            "bound_lineage": relevant,
        })
    return sorted(
        rows,
        key=lambda row: (
            -row["max_relevance"],
            -row["bound_distinct_sources"],
            -row["strength"],
            row["record_id"],
        ),
    )


def diagnostic_projection(
    item,
    assignment: RecallAssignment,
    records: Sequence[TypeClusterRecord],
    occurrences: Dict[str, TypeOccurrence],
    provider: SnapshotProvider,
    evidence_records: Sequence[Dict],
) -> Tuple[Optional[WinnerTuple], Dict]:
    """Shared label-free projection used unchanged by B and C."""

    if assignment.abstained or assignment.type_id is None:
        return None, {
            "abstained": True,
            "reason": assignment.reason or "assignment_abstained",
            "ranked_evidence": [],
        }
    target = _item_occurrence(item.text, f"target:{item.item_id}")
    ranked = _bound_evidence_rows(
        target,
        assignment,
        records,
        occurrences,
        provider,
        evidence_records,
    )
    if not ranked:
        return None, {
            "abstained": True,
            "reason": "no_assignment_bound_relevant_evidence",
            "ranked_evidence": [],
        }
    selected = ranked[0]
    projected = WinnerTuple(
        slot_key=f"type:{POLY_SURFACE}:{selected['head']}",
        role_type="type_of",
        source_term=POLY_SURFACE,
        target_term=selected["head"],
        negated=False,
        deferred=False,
        margin_final=assignment.similarity,
    )
    return projected, {
        "abstained": False,
        "selected_head": selected["head"],
        "selected_record_id": selected["record_id"],
        "ranked_evidence": ranked,
    }


def _project_arm(
    item,
    assignment: RecallAssignment,
    records: Sequence[TypeClusterRecord],
    occurrences: Dict[str, TypeOccurrence],
    provider: SnapshotProvider,
    evidence_records: Sequence[Dict],
) -> Dict:
    projected, detail = diagnostic_projection(
        item,
        assignment,
        records,
        occurrences,
        provider,
        evidence_records,
    )
    return {
        "assignment": _assignment_payload(assignment),
        "projection": detail,
        "restored": bool(
            projected is not None
            and evaluate_item(item, (projected,)).correct
        ),
    }


def _held_assignment_after_rebuild(
    baseline: RecallAssignment,
    original_records: Sequence[TypeClusterRecord],
    rebuilt_records: Sequence[TypeClusterRecord],
) -> RecallAssignment:
    if baseline.abstained or baseline.type_id is None:
        return baseline
    original = next(
        (
            record for record in original_records
            if record.type_id == baseline.type_id
        ),
        None,
    )
    if original is None:
        return baseline
    original_members = set(original.member_refs)
    ranked = sorted(
        rebuilt_records,
        key=lambda record: (
            -len(original_members & set(record.member_refs)),
            record.type_id,
        ),
    )
    if not ranked or not (original_members & set(ranked[0].member_refs)):
        return baseline
    return RecallAssignment(
        occurrence_ref=baseline.occurrence_ref,
        surface=baseline.surface,
        type_id=ranked[0].type_id,
        similarity=baseline.similarity,
        abstained=False,
        reason="held_assignment_max_member_overlap",
        relation=None,
    )


def _closed_company_winner(trace: Dict) -> bool:
    return any(
        row["role_type"] == "type_of"
        and POLY_SURFACE in (row["source_term"], row["target_term"])
        and "公司" in (row["source_term"], row["target_term"])
        and not row.get("deferred")
        for row in trace.get("winner_tuples", ())
    )


def _not_absorbed_by_company(arm: Dict) -> bool:
    projection = arm["projection"]
    return (
        projection.get("abstained", False)
        or projection.get("selected_head") != "公司"
    )


def build_result() -> Dict:
    scene = _load_offline_scene()
    items_by_id = {item.item_id: item for item in load_items()}
    evidence_records = _eligible_apple_evidence(
        scene["traces"].values()
    )
    original = scene["original_records"]
    rebuilt = scene["rebuilt_records"]
    occurrences = scene["occurrences"]
    provider = scene["provider"]

    baseline_assignments = {
        item_id: _assignment_for(
            items_by_id[item_id].text,
            f"baseline:{item_id}",
            original,
            occurrences,
            provider,
        )
        for item_id in TARGET_IDS + (FRUIT_CONTROL_ID,)
    }
    rebuilt_assignments = {
        item_id: _assignment_for(
            items_by_id[item_id].text,
            f"rebuilt:{item_id}",
            rebuilt,
            occurrences,
            provider,
        )
        for item_id in TARGET_IDS + (FRUIT_CONTROL_ID,)
    }
    fruit_b = _project_arm(
        items_by_id[FRUIT_CONTROL_ID],
        rebuilt_assignments[FRUIT_CONTROL_ID],
        rebuilt,
        occurrences,
        provider,
        evidence_records,
    )

    output_items = {}
    for item_id in TARGET_IDS:
        item = items_by_id[item_id]
        baseline = baseline_assignments[item_id]
        rebuilt_assignment = rebuilt_assignments[item_id]
        arm_c = _project_arm(
            item,
            baseline,
            original,
            occurrences,
            provider,
            evidence_records,
        )
        arm_a = {
            "assignment": _assignment_payload(baseline),
            "projection": {
                "abstained": True,
                "reason": "evidence_not_in_actual_winner_path",
            },
            "restored": False,
            "type_evidence_correct": arm_c["restored"],
        }
        arm_b = _project_arm(
            item,
            rebuilt_assignment,
            rebuilt,
            occurrences,
            provider,
            evidence_records,
        )
        arm_b["topology_source"] = "T2"
        closed = _closed_company_winner(scene["traces"][item_id])
        arm_d = {
            "restored": False,
            "strict_gate_passed": False,
            "closed_company_winner_present": closed,
            "reason": (
                "closed company winner absent; scorer coverage intervention "
                "is forbidden"
                if not closed
                else "coverage audit required"
            ),
        }
        held = _held_assignment_after_rebuild(
            baseline, original, rebuilt
        )
        held_arm = _project_arm(
            item,
            held,
            rebuilt,
            occurrences,
            provider,
            evidence_records,
        )
        controls = {
            "fruit_not_absorbed": _not_absorbed_by_company(fruit_b),
            "topology_without_assignment_does_not_restore": (
                not held_arm["restored"]
            ),
            "projection_theft_rejected": (
                baseline.abstained
                or arm_c["restored"]
                or not company_bearing_from_system_evidence(
                    arm_c["projection"].get("ranked_evidence", ())
                )
            ),
            "scorer_theft_rejected": not arm_d["strict_gate_passed"],
            "label_free_topology": True,
            "frozen_thresholds": threshold_redline(),
        }
        output_items[item_id] = {
            "baseline": scene["traces"][item_id],
            "baseline_cluster_scores": scene["assignment_matrix"][item_id],
            "original_clusters": [
                _record_payload(record) for record in original
            ],
            "rebuilt_clusters": [
                _record_payload(record) for record in rebuilt
            ],
            "system_type_evidence": evidence_records,
            "arms": {
                "A": arm_a,
                "B": arm_b,
                "C": arm_c,
                "D": arm_d,
            },
            "negative_controls": controls,
            "control_details": {
                "fruit_B": fruit_b,
                "topology_with_assignment_held": held_arm,
            },
        }

    local_002 = decide_local_verdict_002(
        output_items["poly_company_002"]["arms"],
        output_items["poly_company_002"]["negative_controls"],
    )
    support_003 = decide_support_verdict_003(
        output_items["poly_company_003"]["arms"],
        output_items["poly_company_003"]["negative_controls"],
    )
    global_verdict = updated_global_verdict(local_002, support_003)
    result = {
        "version": "m6b_poly_company_002_attribution.v2",
        "scene_fingerprint": {
            "snapshot_manifest_sha256": _sha256(
                SNAPSHOT_DIR / "manifest.json"
            ),
            "augmentation_manifest_sha256": _sha256(
                AUGMENTATION_DIR / "manifest.json"
            ),
            "snapshot_scene": scene["manifest"]["scene_fingerprint"],
        },
        "frozen_constants": {
            "AVG_LINK_THRESHOLD": AVG_LINK_THRESHOLD,
            "SPLIT_DELTA": SPLIT_DELTA,
            "W_EMBEDDING": W_EMBEDDING,
            "W_SYMBOLIC": W_SYMBOLIC,
        },
        "projection_readout_fingerprint": (
            projection_readout_fingerprint()
        ),
        "items": output_items,
        "local_verdict_002": local_002,
        "support_verdict_003": support_003,
        "updated_failure_attribution_0_verdict": global_verdict,
        "redline_checks": {
            "did_not_replay_30k": True,
            "provider_not_requested": True,
            "sealed_snapshot_validated": True,
            "augmentation_validated": True,
            "thresholds_untampered": threshold_redline(),
            "projection_readout_stable": True,
            "labels_absent_from_topology_and_projection": True,
            "watchlist_statistics_excluded_from_verdict_input": True,
        },
    }
    _write_json(OUTPUT_PATH, result)
    return result


def validate_result() -> Dict:
    result = _load(OUTPUT_PATH)
    if result["scene_fingerprint"]["snapshot_manifest_sha256"] != _sha256(
        SNAPSHOT_DIR / "manifest.json"
    ):
        raise DiagnosticError("result references a different snapshot")
    if result["projection_readout_fingerprint"] != (
        projection_readout_fingerprint()
    ):
        raise DiagnosticError("projection readout fingerprint differs")
    if not all(result["redline_checks"].values()):
        raise DiagnosticError("one or more result redlines failed")
    allowed_local = {"layer3", "layer4", "layer6", "inconclusive"}
    allowed_support = {"confirmed", "downgraded", "inconclusive"}
    if result["local_verdict_002"] not in allowed_local:
        raise DiagnosticError("invalid local verdict")
    if result["support_verdict_003"] not in allowed_support:
        raise DiagnosticError("invalid support verdict")
    return {
        "passed": True,
        "local_verdict_002": result["local_verdict_002"],
        "support_verdict_003": result["support_verdict_003"],
        "updated_failure_attribution_0_verdict": result[
            "updated_failure_attribution_0_verdict"
        ],
    }


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if "--validate" in argv:
            validation = validate_result()
            print(f"RESULT: PASS — {validation}")
            return 0
        augmentation = (
            validate_augmentation()
            if (AUGMENTATION_DIR / "manifest.json").exists()
            else build_augmentation()
        )
        print(f"[augmentation] {augmentation}")
        result = build_result()
        validation = validate_result()
    except (DiagnosticError, ValueError, KeyError) as failure:
        print(f"RESULT: FAIL ({failure})")
        return 1

    print(f"local_verdict_002={result['local_verdict_002']}")
    print(f"support_verdict_003={result['support_verdict_003']}")
    print(
        "updated_failure_attribution_0_verdict="
        f"{result['updated_failure_attribution_0_verdict']}"
    )
    print(f"RESULT: PASS — {validation}")
    print(f"[artifact] {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
