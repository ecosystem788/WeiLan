"""Closed-class marker lexicon for the 20.8b rule layer.

This table is the red line of 20.8b: the rule layer may reference these words
and nothing else. Every entry must be a closed-class grammatical or logical
item (negation, degree, voice, aspect, connectives, determiners, pronouns).
Content words — nouns, verbs, adjectives that carry world knowledge — must
never appear here. The 20.8b verifier scans the rule layer's source and fails
if any Chinese string literal outside this table is found.

Adding a marker is grammar curation and must be justifiable for arbitrary
sentences; adding a content word is answer injection.
"""

from typing import Dict, FrozenSet

MARKER_LEXICON_VERSION = "zh_markers_20_8b.v1"

CATEGORIES: Dict[str, FrozenSet[str]] = {
    "negation": frozenset({"不"}),
    "degree": frozenset({"很"}),
    "inchoative": frozenset({"发", "变"}),
    "copula": frozenset({"是"}),
    "appearance": frozenset({"看起来"}),
    "attributive": frozenset({"的"}),
    "aspect": frozenset({"了", "过"}),
    "passive": frozenset({"被"}),
    "disposal": frozenset({"把"}),
    "causative": frozenset({"让"}),
    "causal": frozenset({"因为", "导致"}),
    "evidential": frozenset({"说明", "推测", "判断"}),
    "modal": frozenset({"可能"}),
    "determiner": frozenset({"一个", "这个", "那个", "一只", "这种"}),
    "pronoun": frozenset({"他们"}),
    "locative": frozenset({"在", "里"}),
    "existential": frozenset({"有"}),
    "temporal": frozenset({"刚"}),
    # M5b: interrogatives are a finite closed grammatical class; the
    # question organ substitutes them with a placeholder before parsing.
    "interrogative": frozenset({"谁", "什么", "哪个", "吗"}),
    # M4c: punctuation is a finite closed grammatical class carrying no
    # world knowledge; without it, real-corpus 。/, would enter candidate
    # pools and contexts as "content words".
    "punctuation": frozenset({
        ",", "。", "、", ";", ":", "?", "!", """, """, "'", "'",
        "《", "》", "〈", "〉", "(", ")", "(", ")", "【", "】",
        "—", "——", "–", "…", "……", "·", "~", "~", "-",
        ",", ".", ";", ":", "?", "!", '"', "'", "[", "]", "/", "%",
    }),
}

MARKER_CATEGORY: Dict[str, str] = {
    word: category for category, words in CATEGORIES.items() for word in words
}

ALL_MARKER_WORDS: FrozenSet[str] = frozenset(MARKER_CATEGORY)

# Marker groups used by the rules.
PREDICATIVE_CHAIN: FrozenSet[str] = (
    CATEGORIES["negation"]
    | CATEGORIES["degree"]
    | CATEGORIES["inchoative"]
    | CATEGORIES["copula"]
    | CATEGORIES["appearance"]
)
NOMINAL_INTRO: FrozenSet[str] = (
    CATEGORIES["determiner"]
    | CATEGORIES["passive"]
    | CATEGORIES["disposal"]
    | CATEGORIES["causative"]
)
CLAUSE_CAUSAL: FrozenSet[str] = CATEGORIES["causal"]
CLAUSE_EVIDENTIAL: FrozenSet[str] = CATEGORIES["evidential"]


def is_marker(word: str) -> bool:
    return word in ALL_MARKER_WORDS


__all__ = [
    "ALL_MARKER_WORDS",
    "CATEGORIES",
    "CLAUSE_CAUSAL",
    "CLAUSE_EVIDENTIAL",
    "MARKER_CATEGORY",
    "MARKER_LEXICON_VERSION",
    "NOMINAL_INTRO",
    "PREDICATIVE_CHAIN",
    "is_marker",
]
