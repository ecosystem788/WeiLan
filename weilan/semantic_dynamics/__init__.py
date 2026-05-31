"""WeiLan semantic dynamics package.

Current public exports keep semantic dynamics on the projection / adapter /
readout path. Legacy semantic collapse / regroup / next-competition modules are
kept in the package as historical overlay references, but they are not exported
as primary package interfaces.
"""

from weilan.semantic_dynamics.carrier import (
    SemanticCarrier,
    SemanticCarrierProjection,
    SemanticDynamicsOverlay,
)
from weilan.semantic_dynamics.kernel_adapter import (
    SemanticKernelAdapterConfig,
    SemanticKernelAdapterResult,
    SemanticKernelCarrierProjection,
    project_semantic_carriers_to_kernel_carriers,
    run_semantic_kernel_adapter_alignment,
    semantic_carrier_to_kernel_carrier,
)
from weilan.semantic_dynamics.projection import (
    CURRENT_VERSION,
    build_semantic_dynamics_overlay,
    normalize_semantic_carrier_q,
    project_semantic_attractors_to_carriers,
    semantic_attractor_support_value,
    semantic_attractor_to_carrier,
    stable_semantic_key,
)
from weilan.semantic_dynamics.readout import (
    build_semantic_competition_field,
    semantic_dominance_distribution,
    semantic_dominant_carrier_key,
    semantic_pressure_score,
    semantic_q_distribution,
)

LEGACY_SEMANTIC_DYNAMICS_NOT_EXPORTED_AS_PRIMARY = True
LEGACY_SEMANTIC_OVERLAY_REFERENCE_ONLY = True

__all__ = [
    "CURRENT_VERSION",
    "LEGACY_SEMANTIC_DYNAMICS_NOT_EXPORTED_AS_PRIMARY",
    "LEGACY_SEMANTIC_OVERLAY_REFERENCE_ONLY",
    "SemanticCarrier",
    "SemanticCarrierProjection",
    "SemanticDynamicsOverlay",
    "SemanticKernelAdapterConfig",
    "SemanticKernelAdapterResult",
    "SemanticKernelCarrierProjection",
    "build_semantic_competition_field",
    "build_semantic_dynamics_overlay",
    "normalize_semantic_carrier_q",
    "project_semantic_attractors_to_carriers",
    "project_semantic_carriers_to_kernel_carriers",
    "run_semantic_kernel_adapter_alignment",
    "semantic_attractor_support_value",
    "semantic_attractor_to_carrier",
    "semantic_carrier_to_kernel_carrier",
    "semantic_dominance_distribution",
    "semantic_dominant_carrier_key",
    "semantic_pressure_score",
    "semantic_q_distribution",
    "stable_semantic_key",
]
