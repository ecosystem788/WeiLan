"""M3f learning-corpus generator: 276 curated controlled sentences.

Declared in specs/M3f_corpus_expansion_design.md before any run. This is a
LEARNING corpus: raw text only, zero annotation fields — by constitution,
generating original text is legal, generating labels for learning material
is label laundering and forbidden.

Sentences are explicitly curated (not template-stamped): family A keeps
every proposition unique; family F is the only designed repetition
(active/passive/disposal triads feeding the recurrence gate). The generator
asserts, against the real tokenizer: zero out-of-lexicon tokens, no text
collision with the exam corpus or the M1 probe corpus, and family counts
exactly as declared.

Run (from repo root):

    python corpus/learning_276_m3f/generator.py
"""

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from weilan.language_ingress.tokenizer import tokenize  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent
EXAM_CORPUS = REPO_ROOT / "corpus" / "controlled_small_semantic_corpus_20_6" / "corpus.json"
PROBE_CORPUS = REPO_ROOT / "corpus" / "generalization_probe_m1"

GENERATOR_VERSION = "learning_corpus_m3f.v1"

# --- Family A: agent/patient variants, every proposition unique (84) -------

FAMILY_A = (
    # active SVO (28)
    "猫追鸟", "狗追猫", "马吃草", "牛喝水", "羊吃草",
    "农夫种树", "工人修桥", "司机推货车", "医生检查小孩", "邮递员送来新包裹",
    "小孩拿起一个杯子", "工人搬石头", "农夫洗锅", "风吹开了门", "猫抓鱼",
    "鸟吃鱼", "雨水淹没地面", "雨水淹没草", "货车撞伤路人", "火车撞伤了一只羊",
    "老师拿起作业", "工人修窗", "医生洗锅", "小孩追狗", "马追羊",
    "司机关上了窗", "牛吃叶子", "灯光照亮柜子",
    # passive (28)
    "鸟被猫咬了", "叶子被羊咬了", "草被货车压坏了", "水被小孩喝了", "花被风刮倒了",
    "房子被地震压坏了", "桥被雨水淹没了", "花被马吃了", "信被邮递员送来了", "锅被工人打翻了",
    "杯子被鸟打翻了", "门被风关上了", "窗被石头压坏了", "货车被工人修了", "船被农夫洗了",
    "绳子被马咬了", "包裹被司机搬了", "作业被老师检查了", "路人被狗追了", "路人被马撞伤了",
    "牛被货车撞伤了", "鼠被猫抓了", "信被老师看到了", "船被雨水淹没了", "锅被农夫装满了",
    "杯子被小孩放进柜子", "门被路人关上了", "石头被农夫搬了",
    # disposal 把 (28)
    "猫把杯子打翻了", "小孩把门关上了", "工人把货车洗了", "农夫把绳子修了", "医生把窗关上了",
    "老师把包裹拿起了", "司机把货车修了", "马把叶子吃了", "牛把草吃了", "羊把水喝了",
    "风把树刮倒了", "雨水把路面淹没了", "石头把锅打翻了", "地震把桥压坏了", "猫把鱼吃了",
    "狗把包裹咬了", "路人把石头搬了", "老师把信拿起了", "小孩把花拿起了", "农夫把船修了",
    "工人把树种了", "医生把杯子洗了", "司机把门关上了", "狗把鸟追了", "牛把锅打翻了",
    "羊把花吃了", "火车把路人撞伤了", "工人把包裹送来了",
)

# --- Family B: causal direction and evidential traps (36) ------------------

FAMILY_B = (
    # 因为 (12)
    "因为下雨草很湿", "因为下雪桥很白", "因为地震房子倒了", "因为下雨路人湿了",
    "因为下雪树很白", "因为地震桥倒了", "因为下雨叶子湿了", "因为下雪货车很白",
    "因为地震柜子倒了", "因为下雨窗很湿", "因为下雪石头很白", "因为地震杯子倒了",
    # 导致 (12)
    "下雪导致路面白", "地震导致树倒", "下雨导致草湿", "下雪导致船白",
    "地震导致门倒", "下雨导致绳子湿", "下雪导致草白", "地震导致锅倒了",
    "下雨导致花湿", "下雪导致地面白", "地震导致窗倒了", "下雨导致信湿了",
    # evidential / 推测陷阱 (12)
    "草湿说明刚下过雨", "路面白说明可能下雪", "看到桥倒他们判断有地震", "房子倒让人推测刚有地震",
    "叶子湿说明可能下雨", "树白说明刚下过雪", "看到花湿他们判断下过雨", "船白让人推测刚下过雪",
    "窗湿说明可能刚下雨", "地面白说明可能下过雪", "看到锅倒他们推测有地震", "石头湿说明刚下过雨",
)

# --- Family C: attribute, negation, bare attributive (54) ------------------

FAMILY_C = (
    # 断言 很 (12)
    "鱼很大", "桥很高", "绳子很长", "草很干", "锅很黑", "这种水很苦",
    "船很新", "树很高", "信很重", "花很红", "窗很亮", "货车很重",
    # 否定 (12)
    "船不大", "树不绿", "信不长", "水不甜", "房间不亮", "窗不黑",
    "桥不长", "草不白", "锅不新", "鱼不重", "花不大", "绳子不干",
    # 是…的 (8)
    "花是红的", "船是黑的", "草是绿的", "锅是新的", "信是重的", "水是苦的",
    "树是高的", "鱼是大的",
    # 看起来 (8)
    "桥看起来很新", "鱼看起来很大", "草看起来很干", "船看起来很黑",
    "窗看起来很亮", "绳子看起来很长", "花看起来很白", "锅看起来很重",
    # 存在 (8)
    "桌上有一个黑杯子", "果园里有大树", "房间里有一条长绳子", "柜子里有信",
    "锅里有水", "桥下有船", "树下有草", "窗下有花",
    # 裸定语 (6)
    "大鱼在锅里", "绿叶子在树下", "黑猫在房间里", "长绳子在柜子里",
    "白花在果园里", "干草在货车里",
)

# --- Family D: new polysemy surfaces 米 and 光 (32) -------------------------

FAMILY_D = (
    # 米 as grain (8)
    "锅里有米", "小孩吃米", "米很白", "农夫洗米", "鸟吃米", "牛不吃米",
    "米看起来很甜", "米被小孩吃了",
    # 米 as unit (8)
    "绳子长三米", "桥长十米", "树高三米", "船长十米", "货车长三米",
    "房子高十米", "那个门高三米", "这个桥长三米",
    # 光 as light (8)
    "光照亮房间", "光很亮", "房间里有光", "光照亮路面", "光很白",
    "光照亮柜子", "看到光他们判断天亮了", "柜子里有光",
    # 光 as used-up (verb complement, surfaces as bare 光 after 吃/喝) (8)
    "水被路人喝光了", "草被鼠吃光了", "汁水被小孩喝光了", "马把水喝光了",
    "羊把草吃光了", "叶子被牛吃光了", "工人把水喝光了", "鸟把米吃光了",
)

# --- Family E: new monosemous controls, 8 varied occurrences each (40) -----

FAMILY_E = (
    # 鱼 (8)
    "猫看到鱼", "鱼在水里", "一条鱼很重", "农夫拿起鱼", "锅里有鱼",
    "鱼不大", "医生吃鱼", "一条大鱼在桥下",
    # 鸟 (8)
    "鸟在树里", "一只鸟很小", "小孩看到鸟", "鸟吃草", "树下有鸟",
    "鸟不重", "鸟被风吹开了", "那个鸟看起来很新",
    # 树 (8)
    "树在果园里", "一个树很高", "农夫看到树", "树下有石头", "风吹开树",
    "树不倒", "工人洗树", "果园里的树成熟了",
    # 桥 (8)
    "桥在水里", "这个桥很新", "司机看到桥", "桥下有水", "工人种树在桥下",
    "桥不倒", "路人推桥", "火车过桥了",
    # 船 (8)
    "船在水里", "这个船很大", "路人看到船", "船下有鱼", "农夫修船了",
    "船不新", "工人推船", "马在船里",
)

# --- Family F: designed recurrence, 10 propositions x 3 voices (30) --------

F_PROPOSITIONS = (
    ("工人", "修", "船"),
    ("农夫", "搬", "锅"),
    ("司机", "洗", "货车"),
    ("马", "喝", "水"),
    ("羊", "吃", "叶子"),
    ("医生", "拿起", "信"),
    ("风", "吹开", "窗"),
    ("石头", "压坏", "花"),
    ("猫", "追", "鼠"),
    ("老师", "检查", "信"),
)


def family_f():
    sentences = []
    for agent, verb, patient in F_PROPOSITIONS:
        sentences.append(f"{agent}{verb}{patient}")
        sentences.append(f"{patient}被{agent}{verb}了")
        sentences.append(f"{agent}把{patient}{verb}了")
    return tuple(sentences)


DECLARED_COUNTS = {"A": 84, "B": 36, "C": 54, "D": 32, "E": 40, "F": 30}

_VERBS = (
    "撞伤|咬伤|检查|拿起|送来|刮倒|淹没|压坏|打翻|装满|关上|吹开|看到|照亮"
    "|咬|吃|喝|追|推|修|洗|搬|种|抓"
)


def _proposition(text):
    """Crude (agent, verb, patient) extraction for the uniqueness assert.

    Quantifiers/aspect/attributes are stripped so that voice variants of the
    same proposition collide. Family A declared every proposition unique;
    this is the machine check that holds it to that (it caught three
    voice-duplicates on first run)."""

    import re

    def clean(term):
        for junk in ("一只", "一个", "一条", "新", "了"):
            term = term.replace(junk, "")
        return term

    m = re.match(rf"^(.+?)被(.+?)({_VERBS})了?$", text)
    if m:
        return (clean(m.group(2)), m.group(3), clean(m.group(1)))
    m = re.match(rf"^(.+?)把(.+?)({_VERBS})了$", text)
    if m:
        return (clean(m.group(1)), m.group(3), clean(m.group(2)))
    m = re.match(rf"^(.+?)({_VERBS})了?(.+)$", text)
    if m:
        return (clean(m.group(1)), m.group(2), clean(m.group(3)))
    return None


def assert_family_a_propositions_unique():
    seen = {}
    for text in FAMILY_A:
        prop = _proposition(text)
        if prop is None:
            continue
        assert prop not in seen, (
            f"family A proposition duplicated: {prop} in"
            f" {seen[prop]!r} and {text!r}"
        )
        assert prop not in F_PROPOSITIONS, (
            f"family A reuses a family-F recurrence proposition: {prop}"
        )
        seen[prop] = text


def existing_texts():
    texts = set()
    payload = json.loads(EXAM_CORPUS.read_text(encoding="utf-8"))
    texts.update(row["text"] for row in payload["items"])
    for probe_file in sorted(PROBE_CORPUS.glob("*.json")):
        probe = json.loads(probe_file.read_text(encoding="utf-8"))
        rows = probe.get("items", probe if isinstance(probe, list) else [])
        for row in rows:
            if isinstance(row, dict) and "text" in row:
                texts.add(row["text"])
    return texts


def build():
    assert_family_a_propositions_unique()
    families = {
        "A": FAMILY_A, "B": FAMILY_B, "C": FAMILY_C,
        "D": FAMILY_D, "E": FAMILY_E, "F": family_f(),
    }
    for name, sentences in families.items():
        assert len(sentences) == DECLARED_COUNTS[name], (
            f"family {name}: {len(sentences)} != declared {DECLARED_COUNTS[name]}"
        )

    all_rows = []
    seen = set()
    reserved = existing_texts()
    oov_failures = []
    for name in "ABCDEF":
        for index, text in enumerate(families[name]):
            assert text not in seen, f"duplicate text in corpus: {text}"
            assert text not in reserved, f"collides with exam/probe corpus: {text}"
            seen.add(text)
            tokens = tokenize(text)
            bad = [t.text for t in tokens if not t.in_lexicon]
            if bad:
                oov_failures.append((text, bad))
            all_rows.append(
                {"sentence_id": f"m3f_{name.lower()}_{index:03d}", "text": text}
            )
    assert not oov_failures, f"OOV tokens: {oov_failures[:5]}"

    corpus = {
        "version": GENERATOR_VERSION,
        "purpose": "learning corpus, raw text only, no annotation fields",
        "items": all_rows,
    }
    (OUT_DIR / "corpus.json").write_text(
        json.dumps(corpus, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    manifest = {
        "version": GENERATOR_VERSION,
        "declared_in": "specs/M3f_corpus_expansion_design.md",
        "total_sentences": len(all_rows),
        "families": {
            "A_agent_patient_unique": DECLARED_COUNTS["A"],
            "B_causal_evidential": DECLARED_COUNTS["B"],
            "C_attribute_negation": DECLARED_COUNTS["C"],
            "D_polysemy_mi_guang": DECLARED_COUNTS["D"],
            "E_monosemy_controls": DECLARED_COUNTS["E"],
            "F_designed_recurrence_triads": DECLARED_COUNTS["F"],
        },
        "polysemy_surfaces": ["米", "光"],
        "monosemy_controls": ["鱼", "鸟", "树", "桥", "船"],
        "known_limitation": (
            "controlled recurrence and clusters are design artifacts;"
            " not evidence for M6 emergence"
        ),
        "provenance": "curated by Claude (Fable 5), 2026-06-12, raw text only",
    }
    (OUT_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"wrote {len(all_rows)} sentences, zero OOV, no collisions")


if __name__ == "__main__":
    build()
