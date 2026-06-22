"""M6B-OVERMERGE-LABEL-AUDIT-0 runner (审卷资格站 / admissibility derivation).

Derive COUNTERFACTUAL-1 admissibility for OBSERVATION-1's sealed overmerge
suspects from a committed, whole-sentence ``judged_sense`` ledger — per
``specs/M6B_overmerge_label_audit_0_design.md``.

Two hard lines this module obeys (spec §1/§2/§9, 方法宪法第 3 条):

1. **It never reads ``matched`` / ``domain`` to decide a sentence's sense.**
   Sense truth comes ONLY from the committed ``judged_sense`` ledger (a
   whole-sentence human/agent reading). This module reads the ledger; it does
   not classify text.
2. **No verdict count is hardcoded.** ``MIN_SIDE`` is imported from the frozen
   production constant; the 19→(triable/contaminated) split FALLS OUT of the
   per-sentence judgments via §3, it is not written in.

Scope (spec §3): this validates each SEALED suspect's labeled physical island —
"are ≥ MIN_SIDE of its physical-labeled members genuinely physical?". Refuting
that island refutes the sealed suspect. It deliberately does NOT hunt for new
overmerge inside the abstract-labeled pool (that is OBSERVATION's job, not an
audit's), so a dissolved suspect needs only its physical-labeled members judged.

Read-only: consumes OBSERVATION artifacts + the judged ledger, writes only
lab-side audit artifacts under the committed audit dir. ``judged_sense`` never
enters any scheduler / former / recall / deposition / cluster_snapshot.

Run:

    python -m weilan.lab.m6b_overmerge_label_audit_0
"""

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from weilan.memory.type_clusters import MIN_SIDE

ROOT = Path(__file__).resolve().parents[2]
OBS_FILE = ROOT / "memory_store" / "m6b_overmerge_observation_1" / "order_sensitivity.json"
AUDIT_DIR = ROOT / "corpus" / "crossdomain_m6b_1" / "label_audit_0"
JUDGED_FILE = AUDIT_DIR / "judged_sense.jsonl"

# The two clusters seen as candidate survivors in the only-read pass; kept ONLY
# to assert the derivation is stable (the runner derives the set independently —
# this is a tripwire, not the source of truth).
PRELIM_TRIABLE = {("压力", "b_then_a", "online:压力:2"), ("力", "interleaved", "online:力:0")}


def load_judged(path: Path = JUDGED_FILE) -> Dict[str, dict]:
    judged: Dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        judged[row["sentence_id"]] = row
    return judged


def load_observation(path: Path = OBS_FILE) -> Tuple[List[dict], List[dict]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["sealed_suspects"], data["lab_evidence_index"]


def _cluster_members(
    evidence: List[dict], order: str, surface: str, tracking_key: str
) -> List[dict]:
    """All milestone-1000 members of one suspect cluster, with their LABELED
    sense (the system-side label). De-duplicated by member_ref."""

    seen: Dict[str, dict] = {}
    for row in evidence:
        if row["milestone"] != 1000:
            continue
        if row["order"] != order or row["surface"] != surface:
            continue
        if row["cluster_tracking_key"] != tracking_key:
            continue
        for member in row["members"]:
            seen[member["member_ref"]] = member
    return list(seen.values())


def _judged_sense(member: dict, judged: Dict[str, dict]) -> Optional[str]:
    row = judged.get(member["input_sentence_id"])
    return row["judged_sense"] if row else None


def classify_suspect(members: List[dict], judged: Dict[str, dict]) -> dict:
    """Apply spec §3 to one sealed overmerge suspect. Sense truth is read from
    ``judged`` only — never from ``matched`` / ``domain`` / cluster identity."""

    physical_labeled = [m for m in members if m.get("sense") == "physical"]
    abstract_labeled = [m for m in members if m.get("sense") == "abstract"]

    phys_unjudged = [m for m in physical_labeled if _judged_sense(m, judged) is None]
    genuine_physical = [m for m in physical_labeled if _judged_sense(m, judged) == "physical"]

    detail = {
        "physical_labeled": len(physical_labeled),
        "abstract_labeled": len(abstract_labeled),
        "genuine_physical": len(genuine_physical),
        "physical_census_complete": not phys_unjudged,
    }

    # The physical island must be fully judged before it can be certified.
    if phys_unjudged:
        detail["reason"] = f"{len(phys_unjudged)} physical-labeled member(s) unjudged"
        return {"classification": "needs_more_judgment", **detail}

    # Physical island refuted ⇒ sealed overmerge refuted (abstract pool not needed).
    if len(genuine_physical) < MIN_SIDE:
        detail["reason"] = (
            f"physical island refuted: genuine physical {len(genuine_physical)} < MIN_SIDE {MIN_SIDE}"
        )
        return {"classification": "label_contaminated_suspect", **detail}

    # Physical island holds ⇒ confirm the abstract island for a triable overmerge.
    abst_unjudged = [m for m in abstract_labeled if _judged_sense(m, judged) is None]
    genuine_abstract = [m for m in abstract_labeled if _judged_sense(m, judged) == "abstract"]
    detail["genuine_abstract"] = len(genuine_abstract)
    detail["abstract_census_complete"] = not abst_unjudged
    if abst_unjudged:
        detail["reason"] = f"{len(abst_unjudged)} abstract-labeled member(s) unjudged"
        return {"classification": "needs_more_judgment", **detail}
    if len(genuine_abstract) < MIN_SIDE:
        detail["reason"] = (
            f"abstract island refuted: genuine abstract {len(genuine_abstract)} < MIN_SIDE {MIN_SIDE}"
        )
        return {"classification": "label_contaminated_suspect", **detail}

    detail["reason"] = (
        f"both islands genuine: physical {len(genuine_physical)} >= {MIN_SIDE},"
        f" abstract {len(genuine_abstract)} >= {MIN_SIDE}"
    )
    return {"classification": "triable", **detail}


def audit(judged: Dict[str, dict], suspects: List[dict], evidence: List[dict]) -> dict:
    rows: List[dict] = []
    counts: Dict[str, int] = defaultdict(int)
    triable: List[Tuple[str, str, str]] = []
    for suspect in suspects:
        if suspect["suspect_kind"] != "suspect_overmerge":
            continue
        order, surface = suspect["order"], suspect["surface"]
        type_id = suspect["persisted_type_ids"][0]
        members = _cluster_members(
            evidence, order, surface, suspect["cluster_tracking_keys"][0]
        )
        verdict = classify_suspect(members, judged)
        counts[verdict["classification"]] += 1
        if verdict["classification"] == "triable":
            triable.append((surface, order, type_id))
        rows.append(
            {
                "suspect_id": suspect["suspect_id"],
                "surface": surface,
                "order": order,
                "persisted_type_id": type_id,
                **verdict,
            }
        )
    return {"rows": rows, "counts": dict(counts), "triable": triable}


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if not OBS_FILE.exists():
        print(f"[blocked] OBSERVATION artifact missing: {OBS_FILE}")
        return 1
    judged = load_judged()
    suspects, evidence = load_observation()
    result = audit(judged, suspects, evidence)

    total = sum(result["counts"].values())
    print("== M6B-OVERMERGE-LABEL-AUDIT-0 (suspect side) ==")
    print(f"judged_sense rows: {len(judged)}  |  overmerge suspects: {total}")
    print(f"MIN_SIDE (frozen): {MIN_SIDE}")
    for kind in ("triable", "label_contaminated_suspect", "needs_more_judgment"):
        print(f"  {kind}: {result['counts'].get(kind, 0)}")
    print("triable (admissible-by-§3) suspects:")
    for surface, order, type_id in result["triable"]:
        print(f"    {surface} / {order} / {type_id}")

    # Tripwire: the derived triable set must match the only-read preliminary
    # (this asserts the rule reproduces the finding; it is NOT how the set is
    # computed — the set is derived above purely from judged_sense + §3).
    derived = {(s, o, t) for s, o, t in result["triable"]}
    if derived != PRELIM_TRIABLE:
        print(f"[warn] derived triable set {derived} != preliminary {PRELIM_TRIABLE}")

    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    (AUDIT_DIR / "suspect_label_audit.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in result["rows"]),
        encoding="utf-8",
    )
    summary = {
        "schema_version": "m6b_label_audit_0_summary_v1",
        "station": "M6B-OVERMERGE-LABEL-AUDIT-0",
        "min_side": MIN_SIDE,
        "overmerge_suspects": total,
        "counts": result["counts"],
        "triable_suspects": [
            {"surface": s, "order": o, "persisted_type_id": t} for s, o, t in result["triable"]
        ],
        "probe_admissibility": "pending (increment 2: probe + learning-census judged_sense)",
        "judged_by": "agent:claude-opus-4-8;2026-06-22;whole-sentence",
    }
    (AUDIT_DIR / "suspect_admissibility.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"wrote suspect_label_audit.jsonl + suspect_admissibility.json -> {AUDIT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
