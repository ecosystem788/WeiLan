"""Data-derived word distribution profiles for 20.8b.

For every word type, count its positions relative to closed-class markers
across all sentences. The induced scores are unsupervised corpus statistics:

- property_score: how often the word appears right after a predicative marker
  (degree / negation / copula / inchoative / appearance). High for words used
  as predicated properties.
- entity_score: how often the word appears right after a nominal-introducing
  marker (determiner / passive / disposal / causative). High for words used
  as noun-phrase heads.

These profiles are the honest replacement for hand-assigned scores: they are
computed from the text the system actually observed, never from annotations.
The module receives plain token sequences; it must not read files or labels.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

from weilan.language_ingress.marker_lexicon import (
    NOMINAL_INTRO,
    PREDICATIVE_CHAIN,
    is_marker,
)

DISTRIBUTION_PROFILE_VERSION = "distribution_profile_20_8b.v1"


@dataclass(frozen=True)
class WordDistributionProfile:
    """Marker-relative distribution of one word type."""

    word: str
    occurrence_count: int
    after_predicative_count: int
    after_nominal_intro_count: int

    @property
    def property_score(self) -> float:
        if self.occurrence_count == 0:
            return 0.0
        return self.after_predicative_count / self.occurrence_count

    @property
    def entity_score(self) -> float:
        if self.occurrence_count == 0:
            return 0.0
        return self.after_nominal_intro_count / self.occurrence_count


def build_profiles(
    token_layers: Tuple[Tuple[str, ...], ...],
) -> Dict[str, WordDistributionProfile]:
    """Build distribution profiles from plain token sequences."""

    occurrence_counts: Dict[str, int] = {}
    after_predicative: Dict[str, int] = {}
    after_nominal: Dict[str, int] = {}
    for tokens in token_layers:
        for position, word in enumerate(tokens):
            if is_marker(word):
                continue
            occurrence_counts[word] = occurrence_counts.get(word, 0) + 1
            if position == 0:
                continue
            previous = tokens[position - 1]
            if previous in PREDICATIVE_CHAIN:
                after_predicative[word] = after_predicative.get(word, 0) + 1
            if previous in NOMINAL_INTRO:
                after_nominal[word] = after_nominal.get(word, 0) + 1
    return {
        word: WordDistributionProfile(
            word=word,
            occurrence_count=count,
            after_predicative_count=after_predicative.get(word, 0),
            after_nominal_intro_count=after_nominal.get(word, 0),
        )
        for word, count in occurrence_counts.items()
    }


def property_score(profiles: Dict[str, WordDistributionProfile], word: str) -> float:
    profile = profiles.get(word)
    return profile.property_score if profile else 0.0


def entity_score(profiles: Dict[str, WordDistributionProfile], word: str) -> float:
    profile = profiles.get(word)
    return profile.entity_score if profile else 0.0


__all__ = [
    "DISTRIBUTION_PROFILE_VERSION",
    "WordDistributionProfile",
    "build_profiles",
    "entity_score",
    "property_score",
]
