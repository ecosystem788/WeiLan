"""Receipt for SEMANTIC-PRESSURE-RUNTIME-INFLUENCE-19.7."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.semantic_pressure_runtime_read_19_6 import (
    build_semantic_pressure_runtime_read_19_6_sample,
)
from weilan.runtime.semantic_pressure_influence import (
    SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_SOURCE_VERSION,
    SEMANTIC_PRESSURE_RUNTIME_INFLUENCE_19_7_VERSION,
    build_semantic_pressure_runtime_influence_boundary,
    build_semantic_pressure_runtime_influence_candidate,
    build_semantic_pressure_runtime_influence_guard,
    build_semantic_pressure_runtime_influence_view,
    project_semantic_pressure_runtime_influence_to_wir,
)


@dataclass(frozen=True)
class SemanticPressureRuntimeInfluence197Receipt:
    current_version: str
    source_version: str
    source_semantic_pressure_runtime_read_19_6_ready: bool
    source_runtime_read_record_id: str
    source_pressure_candidate_id: str
    source_recall_candidate_id: str
    source_strengthening_record_id: str
    source_evidence_signature_key: str
    semantic_pressure_runtime_influence_19_7_ready: bool
    source_runtime_read_record_ready: bool
    source_pressure_candidate_value: float
    source_read_pressure_value: float
    source_pressure_read_within_cap: bool
    source_runtime_read_only