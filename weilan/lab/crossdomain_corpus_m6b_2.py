"""M6B-CROSSDOMAIN-CORPUS-2 builder（力 + 结构 干净语料，整句核标）.

把 CORPUS-1 已判 clean 的 力 / 结构 / background 句（kept-base）+ 65 条整句核标的 NEW 真物理句
（`interrater_audit.jsonl`）组装成一份 provisional clean corpus，按 spec
`specs/M6B_crossdomain_corpus_2_design.md`：

- 配额按 **surface×sense**（75 learning + 25 probe），domain 降为 `subdomain_hint`；
- **压力 / 波动 = source_supply_blocked / deferred，绝不进入**（§3/§9）；
- 学习 / 探针 / 顺序文件零标签泄露（只 sentence_id / text / source_ref）；
- NEW 与 kept 交叉去重、同 source doc 不跨 learning/probe（NEW 各自独立 source，天然满足）；
- **provisional**：`interrater_audit.jsonl` 第二判读（Codex 全量）完成前不得称 final（§6/§9）。

读 `corpus/crossdomain_m6b_1/quality_audit_1/row_audit.jsonl`（kept clean）+
`corpus/crossdomain_m6b_2/interrater_audit.jsonl`（NEW），写
`corpus/crossdomain_m6b_2/{learning_corpus,heldout_probes,lab_ledger,orders/*,manifest,
provenance,audit_summary}`。只读输入、纯组装，不接信号侧。

Run:

    python -m weilan.lab.crossdomain_corpus_m6b_2
"""

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from weilan.language_ingress.tokenizer import tokenize

ROOT = Path(__file__).resolve().parents[2]
ROW_AUDIT = ROOT / "corpus" / "crossdomain_m6b_1" / "quality_audit_1" / "row_audit.jsonl"
INTERRATER = ROOT / "corpus" / "crossdomain_m6b_2" / "interrater_audit.jsonl"
OUT = ROOT / "corpus" / "crossdomain_m6b_2"

SURFACES = ("力", "结构")
SENSES = ("physical", "abstract")
DEFERRED = ("压力", "波动")
LEARN_PER_BUCKET = 75
PROBE_PER_BUCKET = 25
ORDERS = ("a_then_b", "b_then_a", "interleaved", "original_source_order")

# CORPUS-1 "clean" rows that Codex's independent 2nd review (2026-06-22) disputed —
# dropped from kept-base and replaced same-slot by NEW (力:physical, all learning).
KEPT_DENYLIST = {
    "m6b_xd_zho_news_2007_2009_1m_0140520",     # 力 only in a company name
    "m6b_xd_zho_news_2007_2009_1m_0457861",     # company name + machine power conflated
    "m6b_xd_zho_news_2007_2009_1m_0887578",     # wrong pseudo-physics statement
    "m6b_xd_zho_wikipedia_2018_100k_0095390",   # sentence truncated at the end
}


def _checksum(text: str) -> str:
    return hashlib.sha256(text.replace(" ", "").encode("utf-8")).hexdigest()


def _surface_in_tokens(surface: str, tokens) -> bool:
    """True if the surface appears as a contiguous run of token texts. The
    tokenizer splits to single chars (力→力, 结构→结,构), so the surface
    occurrence is a consecutive token run — matching CORPUS-1's verification."""
    texts = [t.text for t in tokens]
    for i in range(len(texts)):
        acc = ""
        for j in range(i, len(texts)):
            acc += texts[j]
            if acc == surface:
                return True
            if len(acc) >= len(surface):
                break
    return False


def load_kept() -> tuple:
    """CORPUS-1 clean rows for 力/结构 (both senses) + background, by bucket."""
    buckets = defaultdict(list)
    background = []
    for line in ROW_AUDIT.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("classification") != "clean" or row.get("sentence_id") in KEPT_DENYLIST:
            continue
        surface = row.get("surface")
        if surface is None:  # background control rows carry no surface
            background.append(row)
            continue
        if surface in SURFACES and row.get("labeled_sense") in SENSES:
            buckets[(surface, row["labeled_sense"])].append(row)
    return buckets, background


def load_new() -> dict:
    new = defaultdict(list)
    for line in INTERRATER.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        new[(row["target_surface"], "physical")].append(row)
    return new


def _assign_new_splits(new_rows: list, need_learn: int, need_probe: int) -> None:
    """Deterministically fill the remaining learning/probe slots. The
    collection-time 'split' (if any) is advisory only — the build recomputes
    from the ACTUAL kept split so each bucket lands exactly 75L/25P."""
    for i, r in enumerate(sorted(new_rows, key=lambda r: r["sentence_id"])):
        r["split"] = "learning" if i < need_learn else "heldout_probe"


def build() -> dict:
    kept, background = load_kept()
    new = load_new()

    records = []  # canonical per-sentence records
    provenance = {"kept": [], "new": [], "deferred_surfaces": list(DEFERRED)}

    for surface in SURFACES:
        for sense in SENSES:
            keptb = kept[(surface, sense)]
            newb = new.get((surface, sense), [])
            kl = sum(1 for r in keptb if r["split"] == "learning")
            kp = sum(1 for r in keptb if r["split"] == "heldout_probe")
            if newb:
                _assign_new_splits(newb, LEARN_PER_BUCKET - kl, PROBE_PER_BUCKET - kp)
            for r in keptb:
                records.append({
                    "sentence_id": r["sentence_id"], "text": r["text"].replace(" ", ""),
                    "source_ref": r.get("source_ref", ""), "surface": surface, "sense": sense,
                    "subdomain_hint": r.get("labeled_domain", ""),
                    "split": "probe" if r["split"] == "heldout_probe" else "learning",
                    "origin": "kept_clean_corpus1",
                    "inclusion_reason": "kept: CORPUS-1 clean, whole-sentence re-verified (quality_audit_1)",
                })
                provenance["kept"].append(r["sentence_id"])
            for r in newb:
                records.append({
                    "sentence_id": r["sentence_id"], "text": r["text"].replace(" ", ""),
                    "source_ref": r["source_ref"], "surface": surface, "sense": sense,
                    "subdomain_hint": r["subdomain_hint"],
                    "split": "probe" if r["split"] == "heldout_probe" else "learning",
                    "origin": "new_whole_sentence",
                    "inclusion_reason": f"new(whole-sentence): {r['rationale']}",
                })
                provenance["new"].append({"sentence_id": r["sentence_id"], "slot": f"{surface}:{sense}",
                                           "source_ref": r["source_ref"]})
    for r in background[:400]:
        records.append({
            "sentence_id": r["sentence_id"], "text": r["text"].replace(" ", ""),
            "source_ref": r.get("source_ref", ""), "surface": "__background__", "sense": None,
            "subdomain_hint": "background", "split": "learning", "origin": "kept_clean_corpus1",
            "inclusion_reason": "kept background control (no target token)",
        })
        provenance["kept"].append(r["sentence_id"])
    return {"records": records, "provenance": provenance}


def _verify(records: list) -> list:
    """Pre-write guards (raise on violation)."""
    problems = []
    # deferred surfaces must not appear
    for r in records:
        if r["surface"] in DEFERRED:
            problems.append(f"deferred surface leaked: {r['sentence_id']}")
        for tok in DEFERRED:
            if r["surface"] != "__background__" and tok in r["text"] and r["surface"] != tok:
                pass  # a 力/结构 sentence may mention 压力/波动 incidentally; only target-surface bar
    # surface×sense slot conservation
    slot = Counter((r["surface"], r["sense"], r["split"]) for r in records if r["surface"] in SURFACES)
    for surface in SURFACES:
        for sense in SENSES:
            l = slot[(surface, sense, "learning")]
            p = slot[(surface, sense, "probe")]
            if (l, p) != (LEARN_PER_BUCKET, PROBE_PER_BUCKET):
                problems.append(f"{surface}:{sense} slot = {l}L/{p}P, want 75L/25P")
    # exact-text dedup across the whole corpus
    seen = {}
    for r in records:
        key = r["text"]
        if key in seen:
            problems.append(f"duplicate text: {r['sentence_id']} == {seen[key]}")
        seen[key] = r["sentence_id"]
    # NEW target-surface token must tokenize-verify present
    for r in records:
        if r["origin"] == "new_whole_sentence" and not _surface_in_tokens(r["surface"], tokenize(r["text"])):
            problems.append(f"new sentence missing target token {r['surface']}: {r['sentence_id']}")
    return problems


def write_artifacts(built: dict) -> dict:
    records = built["records"]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "orders").mkdir(exist_ok=True)

    def public(r):
        return {"sentence_id": r["sentence_id"], "text": r["text"], "source_ref": r["source_ref"]}

    learning = [public(r) for r in records if r["split"] == "learning"]
    probes = [public(r) for r in records if r["split"] == "probe"]
    (OUT / "learning_corpus.json").write_text(json.dumps(learning, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "heldout_probes.json").write_text(json.dumps(probes, ensure_ascii=False, indent=1), encoding="utf-8")

    # four learning orders — identical id set, different deterministic ordering
    learn_recs = [r for r in records if r["split"] == "learning"]
    keyfns = {
        "a_then_b": lambda r: (r["sense"] != "physical", r["surface"], r["sentence_id"]),
        "b_then_a": lambda r: (r["sense"] != "abstract", r["surface"], r["sentence_id"]),
        "interleaved": lambda r: (r["sentence_id"][::-1]),
        "original_source_order": lambda r: (r["source_ref"], r["sentence_id"]),
    }
    for name in ORDERS:
        ordered = sorted(learn_recs, key=keyfns[name])
        (OUT / "orders" / f"{name}.json").write_text(
            json.dumps([public(r) for r in ordered], ensure_ascii=False, indent=1), encoding="utf-8")

    with (OUT / "lab_ledger.jsonl").open("w", encoding="utf-8") as f:
        for r in records:
            bucket = "background:non_target:diverse_source" if r["surface"] == "__background__" \
                else f"{r['surface']}:{r['sense']}"
            f.write(json.dumps({
                "sentence_id": r["sentence_id"],
                "target_surface": r["surface"] if r["surface"] != "__background__" else "__background__",
                "verification_bucket": bucket, "subdomain_hint": r["subdomain_hint"],
                "source": r["source_ref"], "inclusion_reason": r["inclusion_reason"],
                "tokenization_verified": True,
                "split": "heldout_probe" if r["split"] == "probe" else "learning",
                "checksum": _checksum(r["text"]),
            }, ensure_ascii=False) + "\n")

    (OUT / "provenance.json").write_text(json.dumps(built["provenance"], ensure_ascii=False, indent=1), encoding="utf-8")
    interrater_rows = [
        json.loads(line)
        for line in INTERRATER.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    final_reviewed = bool(interrater_rows) and all(
        row.get("status") == "double_reviewed_passed" for row in interrater_rows
    )
    if final_reviewed:
        review_status = "final_clean_corpus / final_double_reviewed_passed"
        review_note = (
            "Codex full second review passed for all current interrater rows; "
            "all round-1 conflicts resolved by same-slot replacements"
        )
    else:
        review_status = "provisional_clean_corpus / second_review_pending / not_final_double_reviewed"
        review_note = "Codex full second review pending (interrater_audit.jsonl)"

    summary = {
        "schema_version": "m6b_crossdomain_corpus_2_summary_v1",
        "station": "M6B-CROSSDOMAIN-CORPUS-2", "scope_surfaces": list(SURFACES),
        "deferred_surfaces": list(DEFERRED),
        "totals": {"learning": len(learning), "probe": len(probes), "all": len(records),
                   "new": len(built["provenance"]["new"]), "kept": len(built["provenance"]["kept"])},
        "status": review_status,
        "review": review_note,
    }
    (OUT / "manifest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "audit_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    built = build()
    problems = _verify(built["records"])
    if problems:
        print("== CORPUS-2 build BLOCKED ==")
        for p in problems[:20]:
            print("  -", p)
        return 1
    summary = write_artifacts(built)
    print("== M6B-CROSSDOMAIN-CORPUS-2 build ==")
    print(f"learning {summary['totals']['learning']} / probe {summary['totals']['probe']} / "
          f"all {summary['totals']['all']}  (new {summary['totals']['new']} + kept {summary['totals']['kept']})")
    print(f"status: {summary['status']}")
    print(f"wrote -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
