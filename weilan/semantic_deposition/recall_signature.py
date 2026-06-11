"""Recall signature for 20.4d semantic role candidates."""

from dataclasses import dataclass
from hashlib import sha256
from typing import Tuple


@dataclass(frozen=True)
class RecallSignatureV1:
    """Retrieval key for semantic candidates, not semantic truth."""

    signature_id: str
    signature_version: str
    surface_form: str
    active_type_ref: str
    winner_role_candidate_key: str
    dynamic_edge_type: str
    context_feature_hash: str
    trajectory_snapshot_ref: str
    source_lineage_ref: str
    source_lineage_ref_audit_only: bool


def build_context_feature_hash(context_carrier_keys: Tuple[str, ...]) -> str:
    payload = "|".join(sorted(context_carrier_keys))
    return sha256(payload.encode("utf-8")).hexdigest()


def build_recall_signature_v1(
    *,
    signature_id: str,
    surface_form: str,
    active_type_ref: str,
    winner_role_candidate_key: str,
    dynamic_edge_type: str,
    context_carrier_keys: Tuple[str, ...],
    trajectory_snapshot_ref: str,
    source_lineage_ref: str,
) -> RecallSignatureV1:
    return RecallSignatureV1(
        signature_id=signature_id,
        signature_version="20.4d.v1",
        surface_form=surface_form,
        active_type_ref=active_type_ref,
        winner_role_candidate_key=winner_role_candidate_key,
        dynamic_edge_type=dynamic_edge_type,
        context_feature_hash=build_context_feature_hash(context_carrier_keys),
        trajectory_snapshot_ref=trajectory_snapshot_ref,
        source_lineage_ref=source_lineage_ref,
        source_lineage_ref_audit_only=True,
    )


__all__ = [
    "RecallSignatureV1",
    "build_context_feature_hash",
    "build_recall_signature_v1",
]
