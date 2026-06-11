"""Occurrence carriers for 20.4a.

20.4a creates token-level occurrence carriers and immutable raw trajectory
signatures. These are identity-chain records only: they do not run kernel
dynamics, create semantic roles, use embedding, or write stable memory.
"""

from dataclasses import dataclass, field
from typing import Tuple

OCCURRENCE_TYPE_IDENTITY_CHAIN_20_4A_VERSION = "OCCURRENCE-TYPE-IDENTITY-CHAIN-20.4a"
OCCURRENCE_TYPE_IDENTITY_CHAIN_20_4A_SOURCE_VERSION = "SEMANTIC-PRESSURE-DECISION-MERGE-CLOSE-20"

TRAJECTORY_SIGNATURE_VERSION_20_4A = "trajectory_signature_20_4a.v1"
LANGUAGE_OCCURRENCE_CARRIER_TYPE = "language_occurrence_carrier"


@dataclass(frozen=True)
class RawContextFeatures:
    """Symbolic context anchors written by 20.4a."""

    context_carrier_keys: Tuple[str, ...]
    offset_pattern: Tuple[str, ...]
    adjacency_pattern: Tuple[str, ...]
    source_span_refs: Tuple[str, ...]


@dataclass(frozen=True)
class TrajectorySignature:
    """Four-layer trajectory signature contract.

    20.4a writes only raw_context_features. Later stages append dynamic refs or
    role outcomes without mutating the raw layers.
    """

    signature_id: str
    signature_version: str
    raw_context_features: RawContextFeatures
    raw_dynamic_refs: Tuple[str, ...] = ()
    role_outcome_refs: Tuple[str, ...] = ()
    derived_extensions: Tuple[str, ...] = ()
    raw_layers_immutable: bool = True


@dataclass(frozen=True)
class LanguageOccurrenceCarrier:
    """One observed surface occurrence with a provisional type assignment."""

    occurrence_id: str
    carrier_type: str
    surface_form: str
    sentence_ref: str
    sentence_context_refs: Tuple[str, ...]
    source_span_refs: Tuple[str, ...]
    provisional_type_ref: str
    raw_trajectory_signature: TrajectorySignature
    trajectory_bundle_refs: Tuple[str, ...] = ()
    embedding_used: bool = False
    semantic_role_competition_created: bool = False
    stable_semantic_memory_created: bool = False
    multi_step_kernel_run_started: bool = False


def build_raw_context_features(
    *,
    surface_form: str,
    left_context: Tuple[str, ...],
    right_context: Tuple[str, ...],
    sentence_ref: str,
    span_ref: str,
) -> RawContextFeatures:
    """Create explicit symbolic context anchors for one occurrence."""

    context_carrier_keys = tuple(
        sorted(
            f"surface:{surface_form}:{token}"
            for token in left_context + right_context
            if token
        )
    )
    offset_pattern = tuple(
        [f"L{index + 1}:{token}" for index, token in enumerate(reversed(left_context))]
        + [f"R{index + 1}:{token}" for index, token in enumerate(right_context)]
    )
    adjacency_pattern = tuple(
        item
        for item in (
            f"left:{left_context[-1]}" if left_context else "",
            f"right:{right_context[0]}" if right_context else "",
        )
        if item
    )
    return RawContextFeatures(
        context_carrier_keys=context_carrier_keys,
        offset_pattern=offset_pattern,
        adjacency_pattern=adjacency_pattern,
        source_span_refs=(sentence_ref, span_ref),
    )


def build_trajectory_signature(
    *,
    signature_id: str,
    raw_context_features: RawContextFeatures,
) -> TrajectorySignature:
    """Build the 20.4a raw-only trajectory signature."""

    return TrajectorySignature(
        signature_id=signature_id,
        signature_version=TRAJECTORY_SIGNATURE_VERSION_20_4A,
        raw_context_features=raw_context_features,
    )


def build_language_occurrence_carrier(
    *,
    occurrence_id: str,
    surface_form: str,
    sentence_ref: str,
    left_context: Tuple[str, ...],
    right_context: Tuple[str, ...],
    span_ref: str,
    provisional_type_ref: str,
) -> LanguageOccurrenceCarrier:
    """Build one 20.4a occurrence carrier from symbolic context only."""

    raw_context = build_raw_context_features(
        surface_form=surface_form,
        left_context=left_context,
        right_context=right_context,
        sentence_ref=sentence_ref,
        span_ref=span_ref,
    )
    signature = build_trajectory_signature(
        signature_id=f"{occurrence_id}:trajectory_signature",
        raw_context_features=raw_context,
    )
    return LanguageOccurrenceCarrier(
        occurrence_id=occurrence_id,
        carrier_type=LANGUAGE_OCCURRENCE_CARRIER_TYPE,
        surface_form=surface_form,
        sentence_ref=sentence_ref,
        sentence_context_refs=tuple(sorted(left_context + right_context)),
        source_span_refs=(span_ref,),
        provisional_type_ref=provisional_type_ref,
        raw_trajectory_signature=signature,
    )


__all__ = [
    "LANGUAGE_OCCURRENCE_CARRIER_TYPE",
    "OCCURRENCE_TYPE_IDENTITY_CHAIN_20_4A_SOURCE_VERSION",
    "OCCURRENCE_TYPE_IDENTITY_CHAIN_20_4A_VERSION",
    "RawContextFeatures",
    "TRAJECTORY_SIGNATURE_VERSION_20_4A",
    "TrajectorySignature",
    "LanguageOccurrenceCarrier",
    "build_language_occurrence_carrier",
    "build_raw_context_features",
    "build_trajectory_signature",
]
