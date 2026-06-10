"""Semantic pressure decision baseline candidate for 20.1."""

from dataclasses import dataclass

from weilan.runtime.semantic_pressure_decision_merge import (
    VERSION as SEMANTIC_PRESSURE_DECISION_MERGE_BOUNDARY_20_0_VERSION,
    SemanticPressureDecisionMergeBoundaryContract,
    SemanticPressureDecisionMergeBoundaryView,
)
from weilan.wir.dump import wir_state_to_dump
from weilan.wir.event import WirEvent
from weilan.wir.guard import WirGuard
from weilan.wir.object import WirObject
from weilan.wir.operator import Wir