"""Natural-language questions (M5b): the wh-word is a placeholder.

A question is parsed by the SAME innate rule layer that parses
statements: the interrogative token is substituted with an out-of-lexicon
placeholder (the rule layer treats unknown content words syntactically —
measured at M4c), the substituted sentence is parsed, and the candidate
carrying the placeholder names the wh-slot. The strongest non-placeholder
candidate from the very same parse becomes the same-sentence join
condition — "谁咬人" naturally yields ask(agent_of, ?, 咬) joined on
(patient_of, 人, 咬): the join grows out of the question's own structure,
not out of handwritten question rules.

Non-questions are explicitly refused: the mouth does not invent questions
for statements. This module sees raw text and the organism's stores only.
"""

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from weilan.language_ingress.marker_lexicon import CATEGORIES
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize
from weilan.speech.readout import Readout, ask

QUESTION_VERSION = "speech_question_m5b.v1"

PLACEHOLDER = "某"
_INTERROGATIVES = CATEGORIES["interrogative"]
_WH_WORDS = _INTERROGATIVES - {"吗"}


class NotAQuestion(Exception):
    """Raised when the text carries no wh-interrogative."""


@dataclass(frozen=True)
class MappedQuery:
    role_type: str
    source_term: Optional[str]
    target_term: Optional[str]
    negated: bool
    same_sentence_as: Optional[Tuple[str, str, str, bool]]
    substituted_text: str


def parse_question(text: str, profiles: Dict) -> MappedQuery:
    """Map a wh-question to a structured query via the innate rule layer."""

    tokens = [token.text for token in tokenize(text)]
    wh_positions = [i for i, t in enumerate(tokens) if t in _WH_WORDS]
    if not wh_positions:
        raise NotAQuestion(f"no wh-interrogative in {text!r}")
    substituted_tokens = [
        PLACEHOLDER if t in _WH_WORDS else t for t in tokens
    ]
    substituted = "".join(t for t in substituted_tokens if t != "吗")

    candidates = generate_role_candidates(
        sentence_index=0, text=substituted, profiles=profiles
    )
    placeholder_bearing = [
        c for c in candidates
        if c.role_type != "unknown_or_defer"
        and PLACEHOLDER in (c.source_term, c.target_term)
    ]
    if not placeholder_bearing:
        raise NotAQuestion(
            f"rule layer found no role for the wh-slot in {text!r}"
        )
    placeholder_bearing.sort(key=lambda c: (-c.pattern_evidence, c.role_type))
    wh_candidate = placeholder_bearing[0]

    others = [
        c for c in candidates
        if c.role_type != "unknown_or_defer"
        and PLACEHOLDER not in (c.source_term, c.target_term)
    ]
    join: Optional[Tuple[str, str, str, bool]] = None
    if others:
        others.sort(key=lambda c: (-c.pattern_evidence, c.role_type))
        strongest = others[0]
        join = (
            strongest.role_type,
            strongest.source_term,
            strongest.target_term,
            strongest.negated,
        )

    return MappedQuery(
        role_type=wh_candidate.role_type,
        source_term=(
            None if wh_candidate.source_term == PLACEHOLDER
            else wh_candidate.source_term
        ),
        target_term=(
            None if wh_candidate.target_term == PLACEHOLDER
            else wh_candidate.target_term
        ),
        negated=wh_candidate.negated,
        same_sentence_as=join,
        substituted_text=substituted,
    )


def answer_question(records: Dict, text: str, profiles: Dict) -> Readout:
    """Question in, lineage-bearing readout out — retrieval, never
    generation."""

    query = parse_question(text, profiles)
    return ask(
        records,
        role_type=query.role_type,
        source_term=query.source_term,
        target_term=query.target_term,
        negated=query.negated,
        same_sentence_as=query.same_sentence_as,
    )


__all__ = [
    "PLACEHOLDER",
    "QUESTION_VERSION",
    "MappedQuery",
    "NotAQuestion",
    "answer_question",
    "parse_question",
]
