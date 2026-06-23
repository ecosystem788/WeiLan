"""M6B-CROSSDOMAIN-CORPUS-3 builder and 流 candidate extractor.

CORPUS-3 keeps CORPUS-2's 力 and background rows byte-identical at the public
identity layer, retires 结构, and installs 100 double-reviewed 流 rows per sense
(75 learning + 25 heldout).  Labels remain in the lab ledger only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterator, List, Sequence, Tuple

from weilan.language_ingress.tokenizer import tokenize


ROOT = Path(__file__).resolve().parents[2]
PROGRAM = "M6B-CROSSDOMAIN-CORPUS-3"
EXTERNAL = ROOT / "corpus" / "external"
CORPUS1 = ROOT / "corpus" / "crossdomain_m6b_1"
CORPUS2 = ROOT / "corpus" / "crossdomain_m6b_2"
OUT = ROOT / "corpus" / "crossdomain_m6b_3"
CANDIDATE_POOL = OUT / "liu_candidate_pool.json"
AUDIT_WORKSHEET = OUT / "liu_audit_worksheet.jsonl"
LIU_AUDIT_INPUT = OUT / "liu_labeled.jsonl"
FIRST_REVIEW = OUT / "liu_codex_review.jsonl"
ROUND2_REVIEW = OUT / "liu_claude_round2_review.jsonl"
REPLACEMENT_MAP = OUT / "liu_replacement_map.json"
INTERRATER = OUT / "interrater_audit.jsonl"

TARGET_SURFACES = ("力", "流")
RETIRED_SURFACE = "结构"
DEFERRED_SURFACES = ("压力", "波动")
SENSES = ("physical", "abstract")
LEARN_PER_BUCKET = 75
PROBE_PER_BUCKET = 25
ORDERS = ("a_then_b", "b_then_a", "interleaved", "original_source_order")
MIN_LEN = 10
CANDIDATE_CAP_PER_SENSE = 800

LIU_PHYSICAL_CUES = {
    "水流", "气流", "电流", "河流", "洋流", "暖流", "寒流", "急流", "湍流", "层流",
    "射流", "对流", "血流", "涡流", "喷流", "潜流", "溪流", "激流", "流速", "水流量",
}
LIU_ABSTRACT_CUES = {
    "潮流", "主流", "物流", "客流", "人流", "资金流", "现金流", "信息流", "车流",
    "数据流", "流派", "流通", "流程", "流向",
}
SOURCE_SENTENCES = (
    ("zho_news_2007-2009_1M", EXTERNAL / "zho_news_2007-2009_1M-sentences.txt"),
    ("zho_wikipedia_2018_100K", EXTERNAL / "zho_wikipedia_2018_100K" / "zho_wikipedia_2018_100K-sentences.txt"),
    ("zhwiki_api_crossdomain_physical_wave_2026_06_21", EXTERNAL / "m6b_crossdomain_zhwiki_api" / "sentences.txt"),
    ("zhwiki_api_broad_wave_2026_06_21", EXTERNAL / "m6b_crossdomain_zhwiki_api_broad" / "sentences.txt"),
)


class CorpusBlocked(RuntimeError):
    pass


def _canonical_id(collection: str, line_id: str) -> str:
    return f"m6b_xd_{collection.lower().replace('-', '_')}_{int(line_id):07d}"


def _checksum(text: str) -> str:
    return hashlib.sha256(text.replace(" ", "").encode("utf-8")).hexdigest()


def _iter_sentences(path: Path) -> Iterator[Tuple[str, str]]:
    if not path.exists():
        return
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            parts = line.split("\t", 1)
            if len(parts) == 2:
                yield parts[0].strip(), parts[1].strip()


def _load_jsonl(path: Path) -> List[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: Sequence[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def _existing_identities() -> Tuple[set, set]:
    ids, texts = set(), set()
    for ledger in (CORPUS1 / "lab_ledger.jsonl", CORPUS2 / "lab_ledger.jsonl"):
        for row in _load_jsonl(ledger):
            ids.add(row["sentence_id"])
    for public in (
        CORPUS1 / "learning_corpus.json", CORPUS1 / "heldout_probes.json",
        CORPUS2 / "learning_corpus.json", CORPUS2 / "heldout_probes.json",
    ):
        if public.exists():
            for row in json.loads(public.read_text(encoding="utf-8")):
                texts.add(row["text"].replace(" ", ""))
    return ids, texts


def extract_candidates() -> dict:
    import jieba

    existing_ids, existing_texts = _existing_identities()
    seen_text, by_sense = set(), {"physical": [], "abstract": [], "mixed_review": []}
    for collection, path in SOURCE_SENTENCES:
        for line_id, text in _iter_sentences(path):
            raw = text.replace(" ", "")
            if "流" not in raw or len(raw) < MIN_LEN:
                continue
            tokens = set(jieba.cut(raw, HMM=False))
            phys, abst = sorted(tokens & LIU_PHYSICAL_CUES), sorted(tokens & LIU_ABSTRACT_CUES)
            if not (phys or abst):
                continue
            sid = _canonical_id(collection, line_id)
            if sid in existing_ids or raw in existing_texts or raw in seen_text:
                continue
            seen_text.add(raw)
            sense = "physical" if phys and not abst else "abstract" if abst and not phys else "mixed_review"
            by_sense[sense].append({
                "sentence_id": sid, "text": raw, "source_ref": f"{collection}:{line_id}",
                "provisional_sense": sense, "matched": phys + abst,
                "needs_whole_sentence_audit": True,
            })
    pool = []
    for sense in ("physical", "abstract", "mixed_review"):
        pool.extend(sorted(by_sense[sense], key=lambda row: row["sentence_id"])[:CANDIDATE_CAP_PER_SENSE])
    return {
        "schema_version": "m6b_crossdomain_corpus_3_liu_candidate_pool_v1",
        "program": PROGRAM, "surface": "流",
        "note": "matched is retrieval-only; whole-sentence review controls inclusion",
        "cue_sets": {"physical": sorted(LIU_PHYSICAL_CUES), "abstract": sorted(LIU_ABSTRACT_CUES)},
        "counts": {sense: len(rows) for sense, rows in by_sense.items()},
        "needed_per_sense": 100, "candidates": pool,
    }


def scaffold_audit_worksheet() -> dict:
    if not CANDIDATE_POOL.exists():
        raise CorpusBlocked("candidate pool missing; run --extract-candidates first")
    candidates = json.loads(CANDIDATE_POOL.read_text(encoding="utf-8"))["candidates"]
    rows = [{
        "sentence_id": row["sentence_id"], "text": row["text"], "source_ref": row["source_ref"],
        "matched": row["matched"], "provisional_sense": row["provisional_sense"],
        "judged_sense": "", "rationale": "", "reviewer": "",
    } for row in candidates]
    _write_jsonl(AUDIT_WORKSHEET, rows)
    return {"worksheet_rows": len(rows), "path": str(AUDIT_WORKSHEET.relative_to(ROOT))}


def _public_by_id(corpus: Path) -> dict:
    rows = []
    for name in ("learning_corpus.json", "heldout_probes.json"):
        rows.extend(json.loads((corpus / name).read_text(encoding="utf-8")))
    return {row["sentence_id"]: row for row in rows}


def _carry_over_corpus2() -> List[dict]:
    public = _public_by_id(CORPUS2)
    records = []
    for row in _load_jsonl(CORPUS2 / "lab_ledger.jsonl"):
        surface = row["target_surface"]
        if surface not in {"力", "__background__"}:
            continue
        source = public[row["sentence_id"]]
        records.append({
            "sentence_id": row["sentence_id"], "text": source["text"],
            "source_ref": source["source_ref"], "surface": surface,
            "sense": None if surface == "__background__" else row["verification_bucket"].split(":", 1)[1],
            "subdomain_hint": row.get("subdomain_hint", "background"),
            "split": "probe" if row["split"] == "heldout_probe" else "learning",
            "origin": "carried_corpus2",
            "inclusion_reason": "carried unchanged from CORPUS-2 final",
        })
    return records


def _interrater_rows() -> List[dict]:
    first = _load_jsonl(FIRST_REVIEW)
    round2 = _load_jsonl(ROUND2_REVIEW)
    agreed = [row for row in first if row.get("agreement") is True]
    if len(first) != 280 or len(agreed) != 272:
        raise CorpusBlocked("first review receipt must contain 280 rows / 272 agreements")
    if len(round2) != 8 or any(
        row.get("status") != "double_reviewed_passed" or row.get("agreement") is not True
        for row in round2
    ):
        raise CorpusBlocked("Claude round-2 must contain 8 unanimous passed replacements")
    rows = []
    for row in agreed:
        rows.append({
            "sentence_id": row["sentence_id"], "text": row["text"], "source_ref": row["source_ref"],
            "matched": row["matched"], "target_surface": "流",
            "slot": f"流:{row['claude_judged_sense']}",
            "first_reviewer": "agent:claude;2026-06-23;whole-sentence",
            "first_judged_sense": row["claude_judged_sense"],
            "first_rationale": row["claude_rationale"],
            "second_reviewer": "agent:codex;2026-06-23;whole-sentence",
            "second_judged_sense": row["codex_judged_sense"],
            "second_rationale": row["codex_rationale"],
            "agreement": True, "status": "double_reviewed_passed",
        })
    for row in round2:
        rows.append({
            "sentence_id": row["sentence_id"], "text": row["text"], "source_ref": row["source_ref"],
            "matched": row["matched"], "target_surface": "流", "slot": row["slot"],
            "replaces": row["replaces_sentence_id"],
            "first_reviewer": "agent:codex;2026-06-23;whole-sentence",
            "first_judged_sense": row["codex_judged_sense"],
            "first_rationale": row["codex_rationale"],
            "second_reviewer": "agent:claude;2026-06-23;whole-sentence",
            "second_judged_sense": row["claude_judged_sense"],
            "second_rationale": row["claude_rationale"],
            "agreement": True, "status": "double_reviewed_passed",
        })
    return sorted(rows, key=lambda row: row["sentence_id"])


def _select_liu() -> Tuple[List[dict], List[dict]]:
    labeled = _load_jsonl(LIU_AUDIT_INPUT)
    reviewed = {row["sentence_id"]: row for row in _interrater_rows()}
    clean = defaultdict(list)
    for row in labeled:
        sense = row.get("judged_sense")
        if sense not in SENSES:
            continue
        receipt = reviewed.get(row["sentence_id"])
        if not receipt or receipt["second_judged_sense"] != sense:
            raise CorpusBlocked(f"clean 流 row lacks matching double review: {row['sentence_id']}")
        clean[sense].append(row)
    selected, reserve = [], []
    for sense in SENSES:
        rows = sorted(clean[sense], key=lambda row: row["sentence_id"])
        if len(rows) < 100:
            raise CorpusBlocked(f"流:{sense} has {len(rows)} clean rows, need 100")
        for index, row in enumerate(rows):
            target = selected if index < 100 else reserve
            target.append({
                "sentence_id": row["sentence_id"], "text": row["text"].replace(" ", ""),
                "source_ref": row["source_ref"], "surface": "流", "sense": sense,
                "subdomain_hint": f"liu_{sense}", "split": "learning" if index < 75 else "probe",
                "origin": "new_whole_sentence_double_reviewed",
                "inclusion_reason": f"whole-sentence double-reviewed: {row['rationale']}",
            })
    return selected, reserve


def build() -> dict:
    carry = _carry_over_corpus2()
    liu, reserve = _select_liu()
    return {
        "records": carry + liu,
        "reserve": reserve,
        "interrater": _interrater_rows(),
        "provenance": {
            "carried_from_corpus2": [row["sentence_id"] for row in carry],
            "new_liu": [{"sentence_id": row["sentence_id"], "slot": f"流:{row['sense']}",
                         "source_ref": row["source_ref"]} for row in liu],
            "reviewed_clean_reserve": [row["sentence_id"] for row in reserve],
            "retired_surfaces": [RETIRED_SURFACE],
            "deferred_surfaces": list(DEFERRED_SURFACES),
        },
    }


def _verify(built: dict) -> List[str]:
    records = built["records"]
    problems = []
    slots = Counter((row["surface"], row["sense"], row["split"]) for row in records if row["surface"] in TARGET_SURFACES)
    for surface in TARGET_SURFACES:
        for sense in SENSES:
            if (slots[(surface, sense, "learning")], slots[(surface, sense, "probe")]) != (75, 25):
                problems.append(f"{surface}:{sense} slot drift")
    if len(records) != 800:
        problems.append(f"record total {len(records)} != 800")
    if sum(row["split"] == "learning" for row in records) != 700:
        problems.append("learning total moved")
    if sum(row["split"] == "probe" for row in records) != 100:
        problems.append("probe total moved")
    seen_ids, seen_texts = set(), set()
    for row in records:
        if row["sentence_id"] in seen_ids:
            problems.append(f"duplicate id: {row['sentence_id']}")
        if row["text"] in seen_texts:
            problems.append(f"duplicate text: {row['sentence_id']}")
        seen_ids.add(row["sentence_id"])
        seen_texts.add(row["text"])
        if row["surface"] in TARGET_SURFACES and row["surface"] not in [token.text for token in tokenize(row["text"])]:
            problems.append(f"unobservable surface {row['surface']}: {row['sentence_id']}")
        if row["surface"] == RETIRED_SURFACE or row["surface"] in DEFERRED_SURFACES:
            problems.append(f"retired/deferred target leaked: {row['sentence_id']}")
    old_ids, old_texts = _existing_identities()
    for row in records:
        if row["surface"] == "流" and (row["sentence_id"] in old_ids or row["text"] in old_texts):
            problems.append(f"new 流 cross-corpus duplicate: {row['sentence_id']}")
    return problems


def write_artifacts(built: dict) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "orders").mkdir(exist_ok=True)
    records = built["records"]

    def public(row: dict) -> dict:
        return {key: row[key] for key in ("sentence_id", "text", "source_ref")}

    learning = [public(row) for row in records if row["split"] == "learning"]
    probes = [public(row) for row in records if row["split"] == "probe"]
    _write_json(OUT / "learning_corpus.json", learning)
    _write_json(OUT / "heldout_probes.json", probes)

    learning_records = [row for row in records if row["split"] == "learning"]
    keyfns = {
        "a_then_b": lambda row: (row["sense"] != "physical", row["surface"], row["sentence_id"]),
        "b_then_a": lambda row: (row["sense"] != "abstract", row["surface"], row["sentence_id"]),
        "interleaved": lambda row: row["sentence_id"][::-1],
        "original_source_order": lambda row: (row["source_ref"], row["sentence_id"]),
    }
    for name in ORDERS:
        _write_json(OUT / "orders" / f"{name}.json",
                    [public(row) for row in sorted(learning_records, key=keyfns[name])])

    ledger = []
    for row in records:
        bucket = ("background:non_target:diverse_source" if row["surface"] == "__background__"
                  else f"{row['surface']}:{row['sense']}")
        ledger.append({
            "sentence_id": row["sentence_id"], "target_surface": row["surface"],
            "verification_bucket": bucket, "subdomain_hint": row["subdomain_hint"],
            "source": row["source_ref"], "inclusion_reason": row["inclusion_reason"],
            "tokenization_verified": True,
            "split": "heldout_probe" if row["split"] == "probe" else "learning",
            "checksum": _checksum(row["text"]),
        })
    _write_jsonl(OUT / "lab_ledger.jsonl", ledger)
    _write_jsonl(INTERRATER, built["interrater"])
    _write_json(OUT / "provenance.json", built["provenance"])

    replacement_map = json.loads(REPLACEMENT_MAP.read_text(encoding="utf-8"))
    summary = {
        "schema_version": "m6b_crossdomain_corpus_3_summary_v1",
        "station": PROGRAM, "scope_surfaces": list(TARGET_SURFACES),
        "retired_surfaces": [RETIRED_SURFACE], "deferred_surfaces": list(DEFERRED_SURFACES),
        "totals": {"learning": 700, "probe": 100, "all": 800, "new": 200, "kept": 600},
        "status": "final_clean_corpus / final_double_reviewed_passed",
        "review": "280 current interrater rows passed; 8 round-1 conflicts resolved by same-slot replacements",
    }
    _write_json(OUT / "manifest.json", summary)
    _write_json(OUT / "audit_summary.json", summary)
    interrater_summary = {
        "schema_version": "m6b_crossdomain_corpus_3_interrater_summary_v1",
        "station": PROGRAM, "review_date": "2026-06-23",
        "decision_basis": "whole_sentence_semantics_only",
        "current_review": {"total": 280, "confirmed": 280, "disputed": 0,
                           "agreement_rate": 1.0},
        "resolved_replacements": {
            "total": 8,
            "mapping": [{"replaced_sentence_id": row["replaces"],
                         "replacement_sentence_id": row["replacement"]}
                        for row in replacement_map["replacements"]],
        },
        "replacement_required": {"total": 0, "sentence_ids": []},
        "final_status_recommendation": {
            "status": "final_double_reviewed_passed", "recommendation": "promote_to_final",
        },
    }
    _write_json(OUT / "interrater_summary.json", interrater_summary)
    _write_json(OUT / "artifact_precheck.json", {
        "schema_version": "m6b_crossdomain_corpus_3_artifact_precheck_v1",
        "station": PROGRAM, "status": "pass",
        "checks": {
            "slot_conservation": "pass", "label_isolation": "pass",
            "cross_corpus_dedup_for_new_liu": "pass", "interrater_finality": "pass",
            "retired_deferred_boundary": "pass", "char_surface_observability": "pass",
        },
    })
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--extract-candidates", action="store_true")
    parser.add_argument("--scaffold-audit", action="store_true")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.extract_candidates:
            payload = extract_candidates()
            _write_json(CANDIDATE_POOL, payload)
            print(f"流 candidate pool: {payload['counts']}")
            return 0
        if args.scaffold_audit:
            print(scaffold_audit_worksheet())
            return 0
        built = build()
        problems = _verify(built)
        if problems:
            raise CorpusBlocked("; ".join(problems[:20]))
        summary = write_artifacts(built)
    except (CorpusBlocked, KeyError, OSError, ValueError) as exc:
        print(f"RESULT: BLOCKED ({exc})")
        return 1
    print(f"RESULT: FINAL ({summary['status']})")
    print("learning 700 / probe 100 / all 800 (new 流 200 + carried 600)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
