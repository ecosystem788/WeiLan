"""Honest forward maximum-match tokenizer for 20.8a.

Input is raw sentence text only. The tokenizer never sees corpus annotations.
Out-of-lexicon characters become single-character tokens marked
``in_lexicon=False`` so coverage gaps are observable instead of silent.
"""

from dataclasses import dataclass
from typing import FrozenSet, Optional, Tuple

from weilan.language_ingress.lexicon_zh import MAX_WORD_LENGTH, WORDS


@dataclass(frozen=True)
class Token:
    """One surface token with character offsets into the source text."""

    text: str
    start: int
    end: int
    in_lexicon: bool


def tokenize(
    text: str,
    words: Optional[FrozenSet[str]] = None,
    max_word_length: Optional[int] = None,
) -> Tuple[Token, ...]:
    """Segment ``text`` by forward greedy maximum match over the lexicon."""

    lexicon = WORDS if words is None else words
    longest = MAX_WORD_LENGTH if max_word_length is None else max_word_length
    tokens = []
    position = 0
    length = len(text)
    while position < length:
        match = None
        for size in range(min(longest, length - position), 1, -1):
            candidate = text[position:position + size]
            if candidate in lexicon:
                match = candidate
                break
        if match is None:
            single = text[position]
            tokens.append(
                Token(
                    text=single,
                    start=position,
                    end=position + 1,
                    in_lexicon=single in lexicon,
                )
            )
            position += 1
        else:
            tokens.append(
                Token(
                    text=match,
                    start=position,
                    end=position + len(match),
                    in_lexicon=True,
                )
            )
            position += len(match)
    return tuple(tokens)


__all__ = ["Token", "tokenize"]
