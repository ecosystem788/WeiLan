"""WIR-SEMANTIC-SPINE-2.0 mapping plan.

This module maps the closed semantic-dynamics first segment into WIR categories.
It does not build a WIR state, dump, verifier, runtime, memory write, output, or
corpus bridge.
"""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple


CURRENT_VERSION = "WIR-SEMANTIC-SPINE-2.0"
SOURCE_VERSION = "SEMANTIC-DYNAMICS-1.close"


@dataclass(frozen=True)
class WirSemanticMapping:
    """One semantic-dynamics element mapped into a WIR category."""

    source_key: str
    wir_kind: str
    wir_type: str
    role: str
    source_stage: str


SEMANTIC_WIR_OBJECT_MAP: Tuple[WirSemanticMapping, ...] = (
    WirSemanticMapping("semantic_carrier", "object", "semantic_carrier", "semantic attractor projected as carrier", "1.8"),
    WirSemanticMapping("semantic_overlay", "object", "semantic_overlay", "active semantic dynamics overlay", "1.8"),
    WirSemanticMapping("competition_readout", "object", "competition_readout", "read-only competition field readout", "1.8"),
    WirSemanticMapping("collapse_readiness", "object", "collapse_readiness", "collapse gate readiness readout", "1.8"),
    WirSemanticMapping("collapse_candidate", "object", "collapse_candidate", "discrete jump candidate schema", "1.8"),
    WirSemanticMapping("collapse_shadow_transition", "object", "collapse_shadow_transition", "collapse preview without stable mutation", "1.8"),
    WirSemanticMapping("gated_collapse_apply", "object", "gated_collapse_apply", "gated overlay collapse result", "1.8"),
    WirSemanticMapping("regroup_candidate", "object", "regroup_candidate", "new regroup candidate slot", "1.8"),
    WirSemanticMapping("next_competition_readout", "object", "next_competition_readout", "next competition field readout", "1.8"),
    WirSemanticMapping("yield_gate", "object", "yield_gate", "effective delta yield gate", "1.8"),
    WirSemanticMapping("perturbation", "object", "perturbation", "difference reentry candidate", "1.9"),
    WirSemanticMapping("cycle_closure", "object", "cycle_closure", "single-cycle transient closure", "1.10"),
    WirSemanticMapping("multi_cycle_dry_run", "object", "multi_cycle_dry_run", "multi-cycle dry run summary", "1.11"),
    WirSemanticMapping("cycle_control_summary", "object", "cycle_control_summary", "control semantics summary", "1.12"),
    WirSemanticMapping("semantic_dynamics_close", "object", "semantic_dynamics_close", "first segment close receipt", "1.close"),
)


SEMANTIC_WIR_RELATION_MAP: Tuple[WirSemanticMapping, ...] = (
    WirSemanticMapping("semantic_attractor_to_carrier", "relation", "projects_to", "semantic attractor projects to carrier", "1.8"),
    WirSemanticMapping("carrier_q_normalization", "relation", "normalized_by", "carrier q normalized by existence budget", "1.8"),
    WirSemanticMapping("carrier_competition", "relation", "competes_with", "semantic carriers enter competition field", "1.8"),
    WirSemanticMapping("competition_to_readout", "relation", "readout_of", "competition readout derived from overlay", "1.8"),
    WirSemanticMapping("readiness_gate", "relation", "gated_by", "collapse candidate gated by readiness", "1.8"),
    WirSemanticMapping("collapse_lineage", "relation", "collapses_from", "collapsed overlay lineage", "1.8"),
    WirSemanticMapping("regroup_lineage", "relation", "regroups_from", "regroup candidates from collapsed overlay", "1.8"),
    WirSemanticMapping("next_competition_lineage", "relation", "opens_next_competition", "regroup opens next competition", "1.8"),
    WirSemanticMapping("yield_handoff", "relation", "yields_to", "effective delta may yield control", "1.8"),
    WirSemanticMapping("perturbation_reentry", "relation", "reactivated_by", "new difference reactivates cycle", "1.9"),
    WirSemanticMapping("cycle_continuity", "relation", "continues_as", "perturbed candidate continues into closure", "1.10"),
    WirSemanticMapping("guard_attachment", "relation", "guarded_by", "semantic spine guarded by invariants", "1.close"),
)


SEMANTIC_WIR_OPERATOR_MAP: Tuple[WirSemanticMapping, ...] = (
    WirSemanticMapping("project_semantic_carrier", "operator", "project_semantic_carrier", "project semantic memory item to carrier", "1.8"),
    WirSemanticMapping("normalize_q", "operator", "normalize_q", "normalize semantic carrier q", "1.8"),
    WirSemanticMapping("read_competition", "operator", "read_competition", "read dominance pressure entropy", "1.8"),
    WirSemanticMapping("read_collapse_readiness", "operator", "read_collapse_readiness", "read collapse readiness", "1.8"),
    WirSemanticMapping("build_collapse_candidate", "operator", "build_collapse_candidate", "build discrete jump candidate", "1.8"),
    WirSemanticMapping("apply_gated_collapse", "operator", "apply_gated_collapse", "apply collapse only when gate passes", "1.8"),
    WirSemanticMapping("build_regroup_candidate", "operator", "build_regroup_candidate", "build regroup candidate", "1.8"),
    WirSemanticMapping("read_next_competition", "operator", "read_next_competition", "read next competition field", "1.8"),
    WirSemanticMapping("apply_yield_gate", "operator", "apply_yield_gate", "decide local yield", "1.8"),
    WirSemanticMapping("apply_perturbation", "operator", "apply_perturbation", "inject controlled difference", "1.9"),
    WirSemanticMapping("close_single_cycle", "operator", "close_single_cycle", "close one transient semantic cycle", "1.10"),
    WirSemanticMapping("run_multi_cycle_dry", "operator", "run_multi_cycle_dry", "run dry multi-cycle loop", "1.11"),
    WirSemanticMapping("summarize_cycle_control", "operator", "summarize_cycle_control", "summarize control semantics", "1.12"),
)


SEMANTIC_WIR_EVENT_MAP: Tuple[WirSemanticMapping, ...] = (
    WirSemanticMapping("semantic_projected", "event", "semantic_projected", "semantic carrier projection occurred", "1.8"),
    WirSemanticMapping("q_normalized", "event", "q_normalized", "q normalization occurred", "1.8"),
    WirSemanticMapping("competition_read", "event", "competition_read", "competition field read", "1.8"),
    WirSemanticMapping("collapse_candidate_built", "event", "collapse_candidate_built", "collapse candidate built", "1.8"),
    WirSemanticMapping("collapse_apply_blocked", "event", "collapse_apply_blocked", "collapse application blocked by gate", "1.8"),
    WirSemanticMapping("collapse_apply_allowed", "event", "collapse_apply_allowed", "collapse application allowed in gated sample", "1.8"),
    WirSemanticMapping("regroup_candidate_created", "event", "regroup_candidate_created", "regroup candidate created", "1.8"),
    WirSemanticMapping("next_competition_opened", "event", "next_competition_opened", "next competition readout opened", "1.8"),
    WirSemanticMapping("yield_allowed", "event", "yield_allowed", "local yield allowed", "1.8"),
    WirSemanticMapping("difference_reentered", "event", "difference_reentered", "controlled difference reentered", "1.9"),
    WirSemanticMapping("cycle_closed", "event", "cycle_closed", "single transient cycle closed", "1.10"),
    WirSemanticMapping("multi_cycle_completed", "event", "multi_cycle_completed", "multi-cycle dry run completed", "1.11"),
    WirSemanticMapping("first_segment_closed", "event", "first_segment_closed", "semantic dynamics first segment closed", "1.close"),
)


SEMANTIC_WIR_GUARD_MAP: Tuple[WirSemanticMapping, ...] = (
    WirSemanticMapping("total_q_conserved", "guard", "total_q_conserved", "existence budget conserved", "1.close"),
    WirSemanticMapping("void_boundary", "guard", "void_blocked", "void is boundary not object", "kernel"),
    WirSemanticMapping("old_identity_not_continued", "guard", "old_identity_not_continued", "collapsed holder identity does not continue", "1.7"),
    WirSemanticMapping("source_lineage_only", "guard", "source_lineage_only", "source carrier is lineage only", "1.7"),
    WirSemanticMapping("semantic_memory_not_mutated", "guard", "semantic_memory_not_mutated", "stable semantic memory not mutated", "1.close"),
    WirSemanticMapping("runtime_not_started", "guard", "runtime_not_started", "runtime not started", "1.close"),
    WirSemanticMapping("corpus_not_loaded", "guard", "corpus_not_loaded", "corpus not loaded", "1.close"),
    WirSemanticMapping("output_not_created", "guard", "output_not_created", "output not created", "1.close"),
    WirSemanticMapping("real_holder_not_selected", "guard", "real_holder_not_selected", "real holder not selected", "1.close"),
    WirSemanticMapping("real_competition_not_committed", "guard", "real_competition_not_committed", "real competition not committed", "1.close"),
    WirSemanticMapping("memory_write_control_not_started", "guard", "memory_write_control_not_started", "memory write control not started", "1.close"),
    WirSemanticMapping("output_control_not_started", "guard", "output_control_not_started", "output control not started", "1.close"),
)


SEMANTIC_WIR_MAPS: Dict[str, Tuple[WirSemanticMapping, ...]] = {
    "object": SEMANTIC_WIR_OBJECT_MAP,
    "relation": SEMANTIC_WIR_RELATION_MAP,
    "operator": SEMANTIC_WIR_OPERATOR_MAP,
    "event": SEMANTIC_WIR_EVENT_MAP,
    "guard": SEMANTIC_WIR_GUARD_MAP,
}


REQUIRED_SEMANTIC_CLOSE_KEYS: Tuple[str, ...] = (
    "semantic_projection_ready",
    "q_normalization_ready",
    "competition_readout_ready",
    "collapse_readiness_ready",
    "collapse_candidate_ready",
    "gated_overlay_collapse_ready",
    "regroup_candidate_ready",
    "next_competition_ready",
    "yield_gate_ready",
    "perturbation_reactivation_ready",
    "single_cycle_closure_ready",
    "multi_cycle_dry_run_ready",
    "cycle_control_summary_ready",
)


BOUNDARY_CLOSE_KEYS: Tuple[str, ...] = (
    "semantic_memory_not_mutated",
    "runtime_not_started",
    "corpus_not_loaded",
    "output_not_created",
    "real_holder_not_selected",
    "real_competition_not_committed",
    "memory_write_control_not_started",
    "output_control_not_started",
)


def mapping_count_by_kind() -> Dict[str, int]:
    """Return mapping counts by WIR kind."""

    return {kind: len(items) for kind, items in SEMANTIC_WIR_MAPS.items()}


def mapping_records_by_kind() -> Dict[str, Tuple[Dict[str, str], ...]]:
    """Return serializable mapping records by WIR kind."""

    return {
        kind: tuple(asdict(item) for item in items)
        for kind, items in SEMANTIC_WIR_MAPS.items()
    }


def all_mapping_kinds_ready() -> bool:
    """Return whether every required mapping kind has at least one item."""

    return all(len(items) > 0 for items in SEMANTIC_WIR_MAPS.values())


def void_boundary_is_guard_only() -> bool:
    """Return whether void is represented only as guard mapping."""

    object_types = {item.wir_type for item in SEMANTIC_WIR_OBJECT_MAP}
    guard_types = {item.wir_type for item in SEMANTIC_WIR_GUARD_MAP}
    return "void" not in object_types and "void_blocked" in guard_types


__all__ = [
    "BOUNDARY_CLOSE_KEYS",
    "CURRENT_VERSION",
    "REQUIRED_SEMANTIC_CLOSE_KEYS",
    "SEMANTIC_WIR_EVENT_MAP",
    "SEMANTIC_WIR_GUARD_MAP",
    "SEMANTIC_WIR_MAPS",
    "SEMANTIC_WIR_OBJECT_MAP",
    "SEMANTIC_WIR_OPERATOR_MAP",
    "SEMANTIC_WIR_RELATION_MAP",
    "SOURCE_VERSION",
    "WirSemanticMapping",
    "all_mapping_kinds_ready",
    "mapping_count_by_kind",
    "mapping_records_by_kind",
    "void_boundary_is_guard_only",
]
