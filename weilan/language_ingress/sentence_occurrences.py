"""Per-token occurrence carriers built from raw sentence text (20.8a).

This replaces the 20.6 practice of filling occurrence context with corpus
annotation labels. Here every context anchor is a real neighboring token of
the sentence itself.

Honesty contract: functions in this module accept only a sentence index and
the sentence text. They must never receive or read corpus annotation fields.
The provisional type of a token is its own surface form; type structure beyond
that must be earned later by the split machinery, not assigned here.
"""

from dataclasses import dataclass
from typing import Optional, Tuple

from weilan.language_ingress.occurrence_carrier import (
    LanguageOccurrenceCarrier,
    build_language_occurrence_carrier,
)
from weilan.language_ingress.tokenizer import Token, tokenize

SENTENCE_OCCURRENCES_VERSION = "SENTENCE-OCCURRENCES-20.8a"


@dataclass(frozen=True)
class SentenceOccurrenceBundle:
    """All occurrence carriers of one sentence, with their token layer."""

    sentence_index: int
    sentence_ref: str
    text: str
    tokens: Tuple[Token, ...]
    occurrences: Tuple[LanguageOccurrenceCarrier, ...]


def build_sentence_occurrences(
    *,
    sentence_index: int,
    text: str,
    tokens: Optional[Tuple[Token, ...]] = None,
) -> SentenceOccurrenceBundle:
    """Tokenize one sentence and build one occurrence carrier per token."""

    token_layer = tokenize(text) if tokens is None else tokens
    sentence_id = f"s{sentence_index:02d}"
    sentence_ref = f"sentence:{sentence_id}:{text}"
    token_texts = tuple(token.text for token in token_layer)
    occurrences = tuple(
        build_language_occurrence_carrier(
            occurrence_id=f"occ:{sentence_id}:t{position:02d}:{token.text}",
            surface_form=token.text,
            sentence_ref=sentence_ref,
            left_context=token_texts[:position],
            right_context=token_texts[position + 1:],
            span_ref=f"span:{sentence_id}:{token.start}-{token.end}",
            provisional_type_ref=f"provisional_type:surface:{token.text}",
        )
        for position, token in enumerate(token_layer)
    )
    return SentenceOccurrenceBundle(
        sentence_index=sentence_index,
        sentence_ref=sentence_ref,
        text=text,
        tokens=token_layer,
        occurrences=occurrences,
    )


__all__ = [
    "SENTENCE_OCCURRENCES_VERSION",
    "SentenceOccurrenceBundle",
    "build_sentence_occurrences",
]
