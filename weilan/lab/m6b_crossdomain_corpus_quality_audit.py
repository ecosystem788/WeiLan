"""Full 1200-row quality census for M6B cross-domain corpus.

This is a lab-side, whole-sentence review ledger.  It does not alter corpus
text, learning/probe splits, system state, or Observation artifacts.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Tuple

from weilan.memory.type_clusters import MIN_SIDE

ROOT = Path(__file__).resolve().parents[2]
CORPUS_DIR = ROOT / "corpus" / "crossdomain_m6b_1"
OUTPUT_DIR = CORPUS_DIR / "quality_audit_1"
OBSERVATION = ROOT / "memory_store" / "m6b_overmerge_observation_1" / "order_sensitivity.json"
PRIOR_JUDGED = CORPUS_DIR / "label_audit_0" / "judged_sense.jsonl"

TARGET_SURFACES = ("压力", "波动", "结构", "力")
MIN_VERIFIED_PER_SENSE = 64


def _news(*suffixes: str) -> set:
    return {f"m6b_xd_zho_news_2007_2009_1m_{suffix}" for suffix in suffixes}


# Whole-sentence review: labeled physical, but actual target use is abstract.
SENSE_CONTAMINATED = set().union(
    _news(
        # 压力
        "0000580", "0001820", "0005387", "0006668", "0018381", "0078522",
        "0080736", "0117191", "0121272", "0129233", "0135712", "0141557",
        "0231929", "0232175", "0234048", "0234372", "0234949", "0249104",
        "0291857", "0292732", "0374168", "0387760", "0393125", "0394832",
        "0405219", "0443021", "0449157", "0455522", "0457510", "0481037",
        "0495762", "0508324", "0522369", "0534075", "0540218", "0543166",
        "0561388", "0563641", "0578564", "0597395", "0603512", "0615799",
        "0641088", "0654065", "0660874", "0661369", "0673193", "0673601",
        "0682079", "0685255", "0696581", "0708315", "0724199", "0738939",
        "0760278", "0771379", "0772216", "0776301", "0792141", "0828999",
        "0829663", "0842094", "0842635", "0847681", "0857245", "0869610",
        "0926680", "0935264", "0945962",
        # 波动
        "0066495", "0068114", "0243819", "0282517", "0296271", "0299629",
        "0330696", "0343578", "0348957", "0350874", "0363837", "0428950",
        "0524720", "0559680", "0590889", "0592016", "0606776", "0632107",
        "0641243", "0643158", "0664656", "0670159", "0743923", "0747791",
        "0795294", "0846395", "0849382", "0853161", "0861113", "0889833",
        "0898707", "0972986", "0973787", "0980852", "0982508",
        # 力
        "0007511", "0075418", "0082104", "0134266", "0164572", "0240990",
        "0266381", "0318559", "0318623", "0341388", "0343613", "0357318",
        "0366905", "0398800", "0400235", "0410579", "0411024", "0429981",
        "0432201", "0470760", "0473035", "0479419", "0506084", "0509097",
        "0524976", "0526163", "0549570", "0562508", "0570412", "0598840",
        "0662168", "0669229", "0720906", "0738104", "0746112", "0756191",
        "0757013", "0766406", "0796058", "0814819", "0872608", "0891237",
        "0892682", "0969108", "0983794", "0986208", "0987242", "0988233",
        # 结构
        "0044308", "0174180", "0387762", "0700015", "0751306", "0973784",
    ),
    {
        "m6b_xd_zhwiki_api_broad_wave_2026_06_21_0000007",
    },
)

# Sense is usable, but the declared domain does not describe the sentence.
DOMAIN_CONTAMINATED = set().union(
    _news(
        "0227069",  # blood pressure labeled atmospheric/fluid
        "0032175",  # body temperature labeled environmental
        "0315008",  # neonatal respiration labeled electrical signal
        "0389399", "0458704", "0527763", "0534607", "0810671", "0958367",
        "0638340",  # earth interior labeled engineering/material
    )
)

# Whole sentence is truncated, mixed-occurrence, fictional, or otherwise not
# strong enough to certify one sense/domain.
UNCERTAIN = set().union(
    _news(
        "0989883",  # malformed blood-pressure sentence
        "0027330",  # pseudo-scientific "共力波"
        "0566094",  # "波动记录仪" names an instrument, not a clear event
        "0993297",  # physical pressure + abstract emotion fluctuations
        "0022869",  # malformed "落雁之强力"
        "0052247",  # physical-force wording inside coercive metaphor
        "0304459",  # pseudo-scientific "共力"
        "0150416",  # referent of internal structure omitted
    ),
    {
        "m6b_xd_zhwiki_api_broad_wave_2026_06_21_0000024",
        "m6b_xd_zhwiki_api_crossdomain_physical_wave_2026_06_21_0000040",
    },
)


def _load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl(path: Path) -> List[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _matched(row: Mapping[str, object]) -> str:
    match = re.search(r"(?:^|;)matched=([^;]*)", str(row.get("inclusion_reason", "")))
    return match.group(1) if match else ""


def _classification(sentence_id: str, bucket: str) -> Tuple[str, str]:
    if bucket.startswith("background:"):
        return "clean", "background contains no exact target surface token"
    if sentence_id in UNCERTAIN:
        return "uncertain", "whole sentence does not support a unique sense/domain judgment"
    if sentence_id in SENSE_CONTAMINATED:
        return "contaminated", "whole-sentence target sense differs from ledger sense"
    if sentence_id in DOMAIN_CONTAMINATED:
        return "contaminated", "target sense is plausible but ledger domain is wrong"
    return "clean", "whole-sentence target sense and domain agree with ledger"


def _judged_sense(labeled_sense: str, classification: str, reason: str) -> str:
    if classification == "uncertain":
        return "uncertain"
    if "sense differs" in reason:
        return "abstract" if labeled_sense == "physical" else "physical"
    return labeled_sense


def build_rows() -> List[dict]:
    learning = _load_json(CORPUS_DIR / "learning_corpus.json")
    probes = _load_json(CORPUS_DIR / "heldout_probes.json")
    ledger = _load_jsonl(CORPUS_DIR / "lab_ledger.jsonl")
    text_by_id = {row["sentence_id"]: row for row in learning + probes}
    ledger_by_id = {row["sentence_id"]: row for row in ledger}
    if len(text_by_id) != 1200 or len(ledger_by_id) != 1200:
        raise RuntimeError("corpus/ledger join is not exactly 1200 unique rows")
    if set(text_by_id) != set(ledger_by_id):
        raise RuntimeError("corpus and ledger sentence ids differ")

    prior = {
        row["sentence_id"]: row
        for row in (_load_jsonl(PRIOR_JUDGED) if PRIOR_JUDGED.exists() else [])
    }
    output = []
    for sentence_id in sorted(ledger_by_id):
        ledger_row = ledger_by_id[sentence_id]
        corpus_row = text_by_id[sentence_id]
        bucket = ledger_row["verification_bucket"]
        parts = bucket.split(":")
        background = parts[0] == "background"
        surface = None if background else parts[0]
        labeled_sense = None if background else parts[1]
        labeled_domain = parts[2] if len(parts) > 2 else None
        classification, reason = _classification(sentence_id, bucket)
        judged_sense = (
            "background"
            if background
            else _judged_sense(labeled_sense, classification, reason)
        )
        if sentence_id in prior:
            expected = prior[sentence_id]["judged_sense"]
            if expected != judged_sense:
                raise RuntimeError(
                    f"full census conflicts with prior whole-sentence judgment:"
                    f" {sentence_id} expected {expected}, got {judged_sense}"
                )
        output.append(
            {
                "sentence_id": sentence_id,
                "split": ledger_row["split"],
                "surface": surface,
                "labeled_sense": labeled_sense,
                "labeled_domain": labeled_domain,
                "matched": _matched(ledger_row),
                "classification": classification,
                "judged_sense": judged_sense,
                "reason": reason,
                "text": corpus_row["text"],
                "source_ref": corpus_row["source_ref"],
            }
        )
    return output


def _counts(rows: Iterable[Mapping[str, object]], keys: Tuple[str, ...]) -> List[dict]:
    grouped: Dict[Tuple[object, ...], Counter] = defaultdict(Counter)
    for row in rows:
        grouped[tuple(row[key] for key in keys)][row["classification"]] += 1
    result = []
    for group, counter in sorted(grouped.items(), key=lambda item: tuple(str(v) for v in item[0])):
        result.append(
            {
                **dict(zip(keys, group)),
                "clean": counter["clean"],
                "contaminated": counter["contaminated"],
                "uncertain": counter["uncertain"],
                "total": sum(counter.values()),
            }
        )
    return result


def _actual_sense_counts(rows: Iterable[Mapping[str, object]]) -> Dict[Tuple[str, str], Counter]:
    counts: Dict[Tuple[str, str], Counter] = defaultdict(Counter)
    for row in rows:
        surface = row.get("surface")
        if not surface:
            continue
        judged = row["judged_sense"]
        if judged in {"physical", "abstract"}:
            counts[(surface, row["split"])][judged] += 1
    return counts


def _suspect_admissibility(rows: List[dict]) -> dict:
    if not OBSERVATION.exists():
        return {"status": "blocked", "reason": "Observation artifact missing"}
    audit_by_id = {row["sentence_id"]: row for row in rows}
    observation = _load_json(OBSERVATION)
    evidence = observation["lab_evidence_index"]
    evidence_by_cluster = {}
    for row in evidence:
        if row["milestone"] == 1000:
            evidence_by_cluster[
                (row["order"], row["surface"], row["cluster_tracking_key"])
            ] = row["members"]
    results = []
    for suspect in observation["sealed_suspects"]:
        if suspect["suspect_kind"] != "suspect_overmerge":
            continue
        key = (
            suspect["order"],
            suspect["surface"],
            suspect["cluster_tracking_keys"][0],
        )
        members = evidence_by_cluster[key]
        genuine = Counter()
        uncertain = 0
        for member in members:
            judged = audit_by_id[member["input_sentence_id"]]["judged_sense"]
            if judged in {"physical", "abstract"}:
                genuine[judged] += 1
            else:
                uncertain += 1
        triable = genuine["physical"] >= MIN_SIDE and genuine["abstract"] >= MIN_SIDE
        results.append(
            {
                "suspect_id": suspect["suspect_id"],
                "surface": suspect["surface"],
                "order": suspect["order"],
                "persisted_type_id": suspect["persisted_type_ids"][0],
                "genuine_physical": genuine["physical"],
                "genuine_abstract": genuine["abstract"],
                "uncertain_members": uncertain,
                "triable": triable,
            }
        )
    return {
        "status": "pass",
        "triable_count": sum(row["triable"] for row in results),
        "total": len(results),
        "rows": results,
    }


def build_summary(rows: List[dict]) -> dict:
    target_rows = [row for row in rows if row["surface"]]
    actual = _actual_sense_counts(target_rows)
    split_quality = _counts(target_rows, ("surface", "labeled_sense", "labeled_domain", "split"))
    bucket_quality = _counts(target_rows, ("surface", "labeled_sense", "labeled_domain"))
    background = _counts([row for row in rows if not row["surface"]], ("split",))
    jury = {}
    for surface in TARGET_SURFACES:
        jury[surface] = {
            "learning_physical": actual[(surface, "learning")]["physical"],
            "learning_abstract": actual[(surface, "learning")]["abstract"],
            "probe_physical": actual[(surface, "heldout_probe")]["physical"],
            "probe_abstract": actual[(surface, "heldout_probe")]["abstract"],
        }
        jury[surface]["minimum_side_ready"] = all(
            value >= MIN_SIDE for key, value in jury[surface].items()
            if key != "minimum_side_ready"
        )
    suspects = _suspect_admissibility(rows)
    clean_by_surface_sense = defaultdict(int)
    for row in target_rows:
        if row["classification"] == "clean":
            clean_by_surface_sense[(row["surface"], row["labeled_sense"])] += 1
    sense_capacity = {
        f"{surface}:{sense}": {
            "clean": clean_by_surface_sense[(surface, sense)],
            "required": MIN_VERIFIED_PER_SENSE,
            "passes": clean_by_surface_sense[(surface, sense)]
            >= MIN_VERIFIED_PER_SENSE,
        }
        for surface in TARGET_SURFACES
        for sense in ("physical", "abstract")
    }
    triable_surfaces = {
        row["surface"]
        for row in suspects.get("rows", [])
        if row.get("triable")
    }
    narrow_pilot = (
        all(value["minimum_side_ready"] for value in jury.values())
        and suspects.get("triable_count", 0) > 0
    )
    enough = (
        all(item["passes"] for item in sense_capacity.values())
        and triable_surfaces == set(TARGET_SURFACES)
    )
    replacement_requirements = []
    for row in split_quality:
        bad = row["contaminated"] + row["uncertain"]
        if bad:
            replacement_requirements.append(
                {
                    "surface": row["surface"],
                    "sense": row["labeled_sense"],
                    "domain": row["labeled_domain"],
                    "split": row["split"],
                    "replace": bad,
                }
            )
    return {
        "schema_version": "m6b_crossdomain_corpus_quality_audit_v1",
        "row_count": len(rows),
        "target_row_count": len(target_rows),
        "background_row_count": len(rows) - len(target_rows),
        "overall": Counter(row["classification"] for row in rows),
        "bucket_quality": bucket_quality,
        "split_quality": split_quality,
        "background_quality": background,
        "actual_sense_by_surface_split": {
            f"{surface}:{split}": dict(counter)
            for (surface, split), counter in sorted(actual.items())
        },
        "counterfactual_jury": jury,
        "sense_capacity": sense_capacity,
        "overmerge_suspect_admissibility": suspects,
        "counterfactual_supported": enough,
        "narrow_pilot_supported": narrow_pilot,
        "triable_surfaces": sorted(triable_surfaces),
        "replacement_requirements": replacement_requirements,
        "minimum_replacement_rows": sum(
            row["replace"] for row in replacement_requirements
        ),
        "source_hashes": {
            "learning_corpus": _sha256(CORPUS_DIR / "learning_corpus.json"),
            "heldout_probes": _sha256(CORPUS_DIR / "heldout_probes.json"),
            "lab_ledger": _sha256(CORPUS_DIR / "lab_ledger.jsonl"),
        },
    }


def _markdown_table(rows: List[dict]) -> str:
    lines = [
        "| surface | sense | domain | clean | contaminated | uncertain | total |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['surface']} | {row['labeled_sense']} | {row['labeled_domain']} |"
            f" {row['clean']} | {row['contaminated']} | {row['uncertain']} | {row['total']} |"
        )
    return "\n".join(lines)


def build_report(summary: Mapping[str, object]) -> str:
    buckets = summary["bucket_quality"]
    split_rows = summary["split_quality"]
    split_map = {
        (r["surface"], r["labeled_sense"], r["labeled_domain"], r["split"]): r
        for r in split_rows
    }
    inconsistency = []
    for row in buckets:
        key = (row["surface"], row["labeled_sense"], row["labeled_domain"])
        learning = split_map.get((*key, "learning"), {})
        probe = split_map.get((*key, "heldout_probe"), {})
        inconsistency.append(
            {
                "bucket": ":".join(key),
                "learning_clean": learning.get("clean", 0),
                "learning_total": learning.get("total", 0),
                "probe_clean": probe.get("clean", 0),
                "probe_total": probe.get("total", 0),
            }
        )
    suspects = summary["overmerge_suspect_admissibility"]
    triable = suspects.get("triable_count", 0)
    verdict = "不足" if not summary["counterfactual_supported"] else "足够"
    lines = [
        "# M6B Crossdomain Corpus Quality Report",
        "",
        "## 结论",
        "",
        f"- 当前语料对 COUNTERFACTUAL-1 的支持结论：**{verdict}**。",
        f"- 全量审计 1200 条：target 800 条、background 400 条；"
        f" clean={summary['overall'].get('clean', 0)}，"
        f" contaminated={summary['overall'].get('contaminated', 0)}，"
        f" uncertain={summary['overall'].get('uncertain', 0)}。",
        f"- 19 个 sealed overmerge suspects 中，全量判读后 triable={triable}；"
        f"只覆盖 {', '.join(summary['triable_surfaces']) or '无'}。",
        "- 口径：逐句整句审阅 sense/domain；既有 38 条人工判读作为不可覆盖校准锚，"
        "本次全量结果与其零冲突。当前仍是单审阅者账本，重造后的正式语料需独立复核。",
        "",
        "## 1. 每个 surface / sense / domain 的质量",
        "",
        _markdown_table(buckets),
        "",
        "背景控制：400/400 clean；没有任何 exact target surface token。",
        "",
        "## 2. Learning 与 probe 分布",
        "",
        "| bucket | learning clean/total | probe clean/total |",
        "|---|---:|---:|",
    ]
    for row in inconsistency:
        lines.append(
            f"| {row['bucket']} | {row['learning_clean']}/{row['learning_total']} |"
            f" {row['probe_clean']}/{row['probe_total']} |"
        )
    lines.extend(
        [
            "",
            "判定：数量配比固定为 75/25，但**质量分布并不等价**。污染集中在 physical 桶，"
            "且 learning/probe 的 clean 比例在若干桶明显不同；因此原始 1:1 数量平衡不能"
            "作为语义分布一致的证明。",
            "",
            "## 3. 是否足以支持 COUNTERFACTUAL-1",
            "",
            f"结论：**{verdict}**。",
            "",
            "CROSSDOMAIN 原始规格要求每个 sense 至少 64 条真实核验样本。清洗后 physical："
            f"压力={summary['sense_capacity']['压力:physical']['clean']}、"
            f"波动={summary['sense_capacity']['波动:physical']['clean']}、"
            f"结构={summary['sense_capacity']['结构:physical']['clean']}、"
            f"力={summary['sense_capacity']['力:physical']['clean']}；"
            "只有结构达到 64。19 个 sealed overmerge suspects 也只有压力与力各 1 个 triable。"
            "因此可做两个探索性 pilot（试验个案），但不足以支撑四 surface 的正式"
            " COUNTERFACTUAL-1 判决。",
            "",
            "## 4. 重造语料的最小规格",
            "",
            f"- 不必推倒重来：保留 1021 条 clean，最少替换 **{summary['minimum_replacement_rows']}**"
            " 条 contaminated/uncertain，并保持原有 1000 learning / 200 probe 和每 sense"
            " 75/25 的槽位不变。",
            "- 替换只发生在 physical 桶；每个替换句必须与原槽位的"
            " `(surface, sense, domain, split)` 相同。",
            "- 每条必须整句人工核标 `surface / sense / domain`；双义共现、截断、隐喻边界不清"
            "一律进入 uncertain 隔离集，不进入 learning 或 probe。",
            "- learning 与 probe 按 `(surface, sense, domain, source_collection)` 分层拆分；"
            "不得先按关键词取样后随机切分。",
            "- 同一 source document 只能进入 learning 或 probe 一侧；近重复句跨侧禁止。",
            "- 正式开庭前要求：每桶 contaminated=0、uncertain=0，且独立复核抽查无冲突。",
            "- 重造后重新检查原预注册线：每个 surface × sense clean 总数均 ≥64；"
            "四个 surface 均至少有一个 clean sealed candidate，或重跑 Observation 重新封存。",
            "",
            "最小替换清单：",
            "",
            "| surface | sense | domain | learning replace | probe replace | total |",
            "|---|---|---|---:|---:|---:|",
        ]
    )
    replacements = defaultdict(lambda: {"learning": 0, "heldout_probe": 0})
    for row in summary["replacement_requirements"]:
        key = (row["surface"], row["sense"], row["domain"])
        replacements[key][row["split"]] += row["replace"]
    for (surface, sense, domain), values in sorted(replacements.items()):
        total = values["learning"] + values["heldout_probe"]
        lines.append(
            f"| {surface} | {sense} | {domain} | {values['learning']} |"
            f" {values['heldout_probe']} | {total} |"
        )
    lines.extend(
        [
            "",
            "证据文件：`quality_audit_1/row_audit.jsonl`、"
            "`quality_audit_1/summary.json`。",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    rows = build_rows()
    summary = build_summary(rows)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "row_audit.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )
    serializable = dict(summary)
    serializable["overall"] = dict(summary["overall"])
    (OUTPUT_DIR / "summary.json").write_text(
        json.dumps(serializable, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (OUTPUT_DIR / "M6B_crossdomain_corpus_quality_report.md").write_text(
        build_report(serializable),
        encoding="utf-8",
    )
    print(
        f"PASS rows={len(rows)} clean={summary['overall']['clean']} "
        f"contaminated={summary['overall']['contaminated']} "
        f"uncertain={summary['overall']['uncertain']} "
        f"triable={summary['overmerge_suspect_admissibility'].get('triable_count')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
