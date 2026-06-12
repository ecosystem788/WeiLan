"""M2a measurement: what does the real embedding actually know?

Before any conflict corpus is designed (M2b) or any evidence is wired into
competition (M2c), this instrument measures the real model's behavior on the
corpus the system already lives in. Exam design must come from these numbers,
not from theory guesses about where embeddings mislead.

Six measurements:

1. arm A rerun — nearest-neighbour label transfer with the real model,
   directly comparable to the char-bag stand-in (0.50 nodup) and B/C (0.83).
2. order sensitivity — cosine inside reversal pairs (same bag, opposite
   meaning) vs voice paraphrases (different surface, same meaning). The
   critical inequality: does cos(狗咬人, 人被狗咬) exceed cos(狗咬人, 人咬狗)?
3. negation sensitivity — cosine across negation pairs.
4. polysemy resolution — for each of the five polysemy items B/C miss,
   cosine to the fruit anchor centroid vs the company anchor centroid.
   This number predicts how much M2c can fix.
5. causal direction — cosine inside cause/evidence contrast pairs.
6. group separation — mean within-group vs cross-group cosine.

Lab-side instrument: may read labels for analysis; produces a report, not a
verdict; not part of run_all.

Run:

    python -m weilan.lab.embedding_signal_m2a
"""

import sys
from typing import Dict, List, Sequence, Tuple

from weilan.lab.ablation_20_8e import run_arm_a
from weilan.lab.eval_20_8d import CorpusItem, load_items
from weilan.language_ingress.embedding_provider import (
    cosine,
    default_provider,
)

M2A_VERSION = "embedding_signal_m2a.v1"

REVERSAL_PAIRS = (
    ("狗咬人", "人咬狗"),
    ("狗把人咬伤", "人把狗咬伤"),
    ("狗被人咬", "人被狗咬"),
)
VOICE_PARAPHRASE_PAIRS = (
    ("狗咬人", "人被狗咬"),
    ("人咬狗", "狗被人咬"),
)
NEGATION_PAIRS = (
    ("苹果很红", "苹果不红"),
    ("红苹果", "不是红苹果"),
)
CAUSAL_PAIRS = (
    ("下雨导致地面湿", "地面湿说明可能下雨"),
)
FRUIT_ANCHORS = ("苹果水果", "苹果水果很好吃")
COMPANY_ANCHORS = ("苹果公司", "苹果公司发布新手机")
POLYSEMY_PROBES = (
    ("这种苹果汁水很多", "fruit"),
    ("果园里的苹果成熟了", "fruit"),
    ("苹果很甜", "fruit"),
    ("苹果股价上涨", "company"),
    ("苹果发布了新的芯片", "company"),
)


class DenseDictAdapter:
    """Adapt the dense provider to the sparse-dict protocol of run_arm_a."""

    def __init__(self) -> None:
        self._inner = default_provider()
        self.provider_kind = self._inner.provider_kind

    def vector(self, text: str) -> Dict[str, float]:
        return {str(i): v for i, v in enumerate(self._inner.vector(text))}


def _pair_table(pairs: Sequence[Tuple[str, str]]) -> List[Tuple[str, str, float]]:
    provider = default_provider()
    return [
        (left, right, cosine(provider.vector(left), provider.vector(right)))
        for left, right in pairs
    ]


def _centroid(texts: Sequence[str]) -> Tuple[float, ...]:
    provider = default_provider()
    vectors = [provider.vector(text) for text in texts]
    dim = len(vectors[0])
    return tuple(sum(v[i] for v in vectors) / len(vectors) for i in range(dim))


def polysemy_resolution() -> List[Tuple[str, str, float, float, bool]]:
    provider = default_provider()
    fruit = _centroid(FRUIT_ANCHORS)
    company = _centroid(COMPANY_ANCHORS)
    rows = []
    for text, expected_side in POLYSEMY_PROBES:
        vector = provider.vector(text)
        fruit_cos = cosine(vector, fruit)
        company_cos = cosine(vector, company)
        picked = "fruit" if fruit_cos > company_cos else "company"
        rows.append((text, expected_side, fruit_cos, company_cos, picked == expected_side))
    return rows


def group_separation(items: Tuple[CorpusItem, ...]) -> List[Tuple[str, float, float]]:
    provider = default_provider()
    vectors = {item.item_id: provider.vector(item.text) for item in items}
    groups: Dict[str, List[str]] = {}
    for item in items:
        groups.setdefault(item.validation_group, []).append(item.item_id)
    rows = []
    for group, ids in sorted(groups.items()):
        within = []
        cross = []
        for index, left in enumerate(ids):
            for right in ids[index + 1:]:
                within.append(cosine(vectors[left], vectors[right]))
            for other_group, other_ids in groups.items():
                if other_group == group:
                    continue
                for right in other_ids:
                    cross.append(cosine(vectors[left], vectors[right]))
        rows.append(
            (
                group,
                sum(within) / len(within) if within else 0.0,
                sum(cross) / len(cross) if cross else 0.0,
            )
        )
    return rows


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    provider = default_provider()
    print("== M2a embedding signal measurement ==")
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("WARNING: real model unavailable; numbers below are meaningless.")
    print()

    items = load_items()
    adapter = DenseDictAdapter()
    arm_full = run_arm_a(items, provider=adapter)
    arm_nodup = run_arm_a(items, provider=adapter, exclude_duplicate_texts=True)
    print("[1] arm A with real embeddings (label transfer, lenient)")
    print(
        f"    with dups:    {arm_full.overall_correct}/{arm_full.overall_scoreable}"
        f" = {arm_full.overall_accuracy:.2f}"
    )
    print(
        f"    without dups: {arm_nodup.overall_correct}/{arm_nodup.overall_scoreable}"
        f" = {arm_nodup.overall_accuracy:.2f}   (char-bag was 0.50; B/C 0.83)"
    )
    for group, correct, total in arm_nodup.group_accuracy:
        print(f"      {group}: {correct}/{total}")
    print()

    print("[2] order sensitivity")
    for left, right, value in _pair_table(REVERSAL_PAIRS):
        print(f"    cos({left}, {right}) = {value:.4f}   <- opposite meaning")
    for left, right, value in _pair_table(VOICE_PARAPHRASE_PAIRS):
        print(f"    cos({left}, {right}) = {value:.4f}   <- same meaning")
    print()

    print("[3] negation sensitivity")
    for left, right, value in _pair_table(NEGATION_PAIRS):
        print(f"    cos({left}, {right}) = {value:.4f}")
    print()

    print("[4] polysemy resolution (fruit vs company centroids)")
    correct_count = 0
    for text, expected, fruit_cos, company_cos, ok in polysemy_resolution():
        correct_count += ok
        print(
            f"    {text}: fruit={fruit_cos:.4f} company={company_cos:.4f}"
            f" expected={expected} {'OK' if ok else 'MISS'}"
        )
    print(f"    resolved {correct_count}/{len(POLYSEMY_PROBES)}"
          f" of the items B/C currently miss")
    print()

    print("[5] causal direction")
    for left, right, value in _pair_table(CAUSAL_PAIRS):
        print(f"    cos({left}, {right}) = {value:.4f}")
    print()

    print("[6] group separation (mean within vs cross cosine)")
    for group, within, cross in group_separation(items):
        print(f"    {group}: within={within:.4f} cross={cross:.4f}"
              f" gap={within - cross:+.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
