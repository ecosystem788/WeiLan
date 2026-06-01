"""WeiLan WIR public exports.

The package-level exports are lazy so importing light WIR schema modules such as
weilan.wir.event does not eagerly load kernel/semantic projection modules.
"""

from importlib import import_module
from typing import Any, Dict, Tuple

_LAZY_EXPORTS: Dict[str, Tuple[str, str]] = {
    "BOUNDARY_CLOSE_KEYS": ("weilan.wir.semantic_spine_plan", "BOUNDARY_CLOSE_KEYS"),
    "DUMP_SCHEMA_VERSION": ("weilan.wir.semantic_spine_dump", "DUMP_SCHEMA_VERSION"),
    "EXPECTED_KIND_COUNTS": ("weilan.wir.semantic_spine_verifier", "EXPECTED_KIND_COUNTS"),
    "EXPECTED_MAPPING_VERSION": ("weilan.wir.semantic_spine_verifier", "EXPECTED_MAPPING_VERSION"),
    "EXPECTED_SEMANTIC_DYNAMICS_VERSION": ("weilan.wir.semantic_spine_verifier", "EXPECTED_SEMANTIC_DYNAMICS_VERSION"),
    "EXPECTED_STATE_VERSION": ("weilan.wir.semantic_spine_verifier", "EXPECTED_STATE_VERSION"),
    "EXPECTED_TOTAL_ITEM_COUNT": ("weilan.wir.semantic_spine_verifier", "EXPECTED_TOTAL_ITEM_COUNT"),
    "KERNEL_DYNAMICS_WIR_DUMP_VERSION": ("weilan.wir.kernel_dynamics_projection", "DUMP_VERSION"),
    "KERNEL_DYNAMICS_WIR_SOURCE_VERSION": ("weilan.wir.kernel_dynamics_projection", "SOURCE_VERSION"),
    "KERNEL_DYNAMICS_WIR_VERSION": ("weilan.wir.kernel_dynamics_projection", "CURRENT_VERSION"),
    "KernelDynamicsWirProjectionResult": ("weilan.wir.kernel_dynamics_projection", "KernelDynamicsWirProjectionResult"),
    "REQUIRED_ITEM_FIELDS": ("weilan.wir.semantic_spine_verifier", "REQUIRED_ITEM_FIELDS"),
    "REQUIRED_SEMANTIC_CLOSE_KEYS": ("weilan.wir.semantic_spine_plan", "REQUIRED_SEMANTIC_CLOSE_KEYS"),
    "SEMANTIC_SPINE_DUMP_SOURCE_VERSION": ("weilan.wir.semantic_spine_dump", "SOURCE_VERSION"),
    "SEMANTIC_SPINE_DUMP_VERSION": ("weilan.wir.semantic_spine_dump", "CURRENT_VERSION"),
    "SEMANTIC_SPINE_PLAN_SOURCE_VERSION": ("weilan.wir.semantic_spine_plan", "SOURCE_VERSION"),
    "SEMANTIC_SPINE_PLAN_VERSION": ("weilan.wir.semantic_spine_plan", "CURRENT_VERSION"),
    "SEMANTIC_SPINE_STATE_SOURCE_VERSION": ("weilan.wir.semantic_spine_state", "SOURCE_VERSION"),
    "SEMANTIC_SPINE_STATE_VERSION": ("weilan.wir.semantic_spine_state", "CURRENT_VERSION"),
    "SEMANTIC_SPINE_VERIFIER_SOURCE_VERSION": ("weilan.wir.semantic_spine_verifier", "SOURCE_VERSION"),
    "SEMANTIC_SPINE_VERIFIER_VERSION": ("weilan.wir.semantic_spine_verifier", "CURRENT_VERSION"),
    "SEMANTIC_WIR_EVENT_MAP": ("weilan.wir.semantic_spine_plan", "SEMANTIC_WIR_EVENT_MAP"),
    "SEMANTIC_WIR_GUARD_MAP": ("weilan.wir.semantic_spine_plan", "SEMANTIC_WIR_GUARD_MAP"),
    "SEMANTIC_WIR_MAPS": ("weilan.wir.semantic_spine_plan", "SEMANTIC_WIR_MAPS"),
    "SEMANTIC_WIR_OBJECT_MAP": ("weilan.wir.semantic_spine_plan", "SEMANTIC_WIR_OBJECT_MAP"),
    "SEMANTIC_WIR_OPERATOR_MAP": ("weilan.wir.semantic_spine_plan", "SEMANTIC_WIR_OPERATOR_MAP"),
    "SEMANTIC_WIR_RELATION_MAP": ("weilan.wir.semantic_spine_plan", "SEMANTIC_WIR_RELATION_MAP"),
    "STATE_KIND_ORDER": ("weilan.wir.semantic_spine_state", "STATE_KIND_ORDER"),
    "VALID_WIR_KINDS": ("weilan.wir.semantic_spine_verifier", "VALID_WIR_KINDS"),
    "WirSemanticDump": ("weilan.wir.semantic_spine_dump", "WirSemanticDump"),
    "WirSemanticDumpBoundary": ("weilan.wir.semantic_spine_dump", "WirSemanticDumpBoundary"),
    "WirSemanticDumpVerification": ("weilan.wir.semantic_spine_verifier", "WirSemanticDumpVerification"),
    "WirSemanticMapping": ("weilan.wir.semantic_spine_plan", "WirSemanticMapping"),
    "WirSemanticState": ("weilan.wir.semantic_spine_state", "WirSemanticState"),
    "WirSemanticStateItem": ("weilan.wir.semantic_spine_state", "WirSemanticStateItem"),
    "all_mapping_items_loaded_into_state": ("weilan.wir.semantic_spine_state", "all_mapping_items_loaded_into_state"),
    "all_mapping_kinds_ready": ("weilan.wir.semantic_spine_plan", "all_mapping_kinds_ready"),
    "build_kernel_dynamics_wir_state": ("weilan.wir.kernel_dynamics_projection", "build_kernel_dynamics_wir_state"),
    "build_semantic_spine_dump": ("weilan.wir.semantic_spine_dump", "build_semantic_spine_dump"),
    "build_semantic_spine_state": ("weilan.wir.semantic_spine_state", "build_semantic_spine_state"),
    "dump_count_by_kind": ("weilan.wir.semantic_spine_dump", "dump_count_by_kind"),
    "dump_counts_match_state_counts": ("weilan.wir.semantic_spine_dump", "dump_counts_match_state_counts"),
    "dump_is_serializable": ("weilan.wir.semantic_spine_dump", "dump_is_serializable"),
    "dump_items_match_state_items": ("weilan.wir.semantic_spine_dump", "dump_items_match_state_items"),
    "mapping_count_by_kind": ("weilan.wir.semantic_spine_plan", "mapping_count_by_kind"),
    "mapping_records_by_kind": ("weilan.wir.semantic_spine_plan", "mapping_records_by_kind"),
    "project_kernel_dynamics_to_wir": ("weilan.wir.kernel_dynamics_projection", "project_kernel_dynamics_to_wir"),
    "state_count_by_kind": ("weilan.wir.semantic_spine_state", "state_count_by_kind"),
    "state_counts_match_mapping_counts": ("weilan.wir.semantic_spine_state", "state_counts_match_mapping_counts"),
    "verify_semantic_spine_dump": ("weilan.wir.semantic_spine_verifier", "verify_semantic_spine_dump"),
    "void_boundary_is_guard_only": ("weilan.wir.semantic_spine_plan", "void_boundary_is_guard_only"),
}

__all__ = list(_LAZY_EXPORTS.keys())


def __getattr__(name: str) -> Any:
    if name not in _LAZY_EXPORTS:
        raise AttributeError(f"module 'weilan.wir' has no attribute {name!r}")
    module_name, attr_name = _LAZY_EXPORTS[name]
    value = getattr(import_module(module_name), attr_name)
    globals()[name] = value
    return value
