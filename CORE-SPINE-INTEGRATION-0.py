from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Any


CURRENT_VERSION = "CORE-SPINE-INTEGRATION-0"
CURRENT_STAGE = "core_spine_integration_shell"
CURRENT_STAGE_CN = "核心脊柱接入骨架"

CORE_SOURCE_FILE = "微澜过程代码文件备份/CARE6.48.py"
PORT_SOURCE_FILE = "微澜过程代码文件备份/SCALE-EXPANSION-1.1.2.py"
EVIDENCE_SOURCE = "ARTIFACT-HANDOFF-RUNTIME"


@dataclass
class ShortMemoryItem:
    source_type: str = ""
    source_layer: str = ""
    trace_signature: Tuple[int, ...] = ()
    evidence_count: int = 0


@dataclass
class FamilyMemoryItem:
    family_key: Tuple[Any, ...] = ()
    source_layer: str = ""
    trace_signature: Tuple[int, ...] = ()
    evidence_count: int = 0


@dataclass
class SlowMemoryItem:
    slow_key: Tuple[Any, ...] = ()
    source_layer: str = ""
    trace_signature: Tuple[int, ...] = ()
    evidence_count: int = 0
    cycle_hits: int = 0


@dataclass
class AttractorPrestateItem:
    prestate_key: Tuple[Any, ...] = ()
    source_layer: str = ""
    trace_signature: Tuple[int, ...] = ()
    evidence_count: int = 0
    cycle_hits: int = 0


@dataclass
class SemanticBindingItem:
    semantic_key: Tuple[Any, ...] = ()
    prestate_key: Tuple[Any, ...] = ()
    semantic_signature: Tuple[int, ...] = ()
    evidence_count: int = 0
    semantic_label: str = ""


@dataclass
class SemanticAttractorItem:
    semantic_attractor_key: Tuple[Any, ...] = ()
    source_semantic_keys: Tuple[Tuple[Any, ...], ...] = ()
    attractor_signature: Tuple[int, ...] = ()
    binding_count: int = 0


@dataclass
class SemanticExportItem:
    export_key: Tuple[Any, ...] = ()
    source_attractor_key: Tuple[Any, ...] = ()
    export_signature: Tuple[int, ...] = ()
    evidence_count: int = 0


@dataclass
class LanguageFrameItem:
    frame_uid: str = ""
    frame_type: str = ""
    frame_signature: Tuple[int, ...] = ()


@dataclass
class LanguageFrameOccurrence:
    occurrence_index: int = 0
    language_frame_uid: str = ""
    frame_type: str = ""


@dataclass
class LanguageTraceItem:
    trace_index: int = 0
    language_frame_uid: str = ""
    frame_type: str = ""
    language_trace_signature: Tuple[int, ...] = ()


@dataclass
class LanguageContextBundleItem:
    bundle_index: int = 0
    bundle_type: str = ""
    bundle_signature: Tuple[int, ...] = ()


@dataclass
class LanguagePrestateCandidate:
    candidate_index: int = 0
    candidate_type: str = ""
    candidate_signature: Tuple[int, ...] = ()


@dataclass
class StableLanguageStructureItem:
    stable_key: Tuple[Any, ...] = ()
    candidate_type: str = ""
    member_count: int = 0


@dataclass
class StructureMemoryState:
    short_memory_registry: Dict[Tuple[Any, ...], ShortMemoryItem] = field(default_factory=dict)
    family_memory_registry: Dict[Tuple[Any, ...], FamilyMemoryItem] = field(default_factory=dict)
    slow_memory_registry: Dict[Tuple[Any, ...], SlowMemoryItem] = field(default_factory=dict)
    attractor_prestate_registry: Dict[Tuple[Any, ...], AttractorPrestateItem] = field(default_factory=dict)


@dataclass
class SemanticMemoryState:
    semantic_binding_registry: Dict[Tuple[Any, ...], SemanticBindingItem] = field(default_factory=dict)
    semantic_attractor_registry: Dict[Tuple[Any, ...], SemanticAttractorItem] = field(default_factory=dict)
    semantic_export_registry: Dict[Tuple[Any, ...], SemanticExportItem] = field(default_factory=dict)


@dataclass
class SystemState:
    structure_memory: StructureMemoryState = field(default_factory=StructureMemoryState)
    semantic_memory: SemanticMemoryState = field(default_factory=SemanticMemoryState)
    step_index: int = 0


@dataclass
class CoreState:
    system_state: SystemState = field(default_factory=SystemState)
    core_source_file: str = CORE_SOURCE_FILE
    language_pipeline_shell_ready: bool = True


@dataclass
class PortShell:
    name: str
    source_file: str
    real_write_enabled: bool = False
    registered: bool = True


@dataclass
class PortRegistry:
    checkpoint_port: PortShell = field(default_factory=lambda: PortShell("CheckpointPort", PORT_SOURCE_FILE))
    compact_port: PortShell = field(default_factory=lambda: PortShell("CompactPort", PORT_SOURCE_FILE))
    recall_port: PortShell = field(default_factory=lambda: PortShell("RecallPort", PORT_SOURCE_FILE))
    vector_recall_adapter: PortShell = field(default_factory=lambda: PortShell("VectorRecallAdapter", PORT_SOURCE_FILE))
    runtime_direct_port: PortShell = field(default_factory=lambda: PortShell("RuntimeDirectPort", PORT_SOURCE_FILE))
    scale_gate_port: PortShell = field(default_factory=lambda: PortShell("ScaleGatePort", PORT_SOURCE_FILE))
    evidence_port: PortShell = field(default_factory=lambda: PortShell("EvidencePort", EVIDENCE_SOURCE))


@dataclass
class CoreGuardSummary:
    raw_text_leak_count: int = 0
    semantic_label_nonempty_count: int = 0
    handoff_evidence_only: bool = True
    external_port_real_write: bool = False
    core_source_file: str = CORE_SOURCE_FILE
    port_source_file: str = PORT_SOURCE_FILE


@dataclass
class CoreSpineRuntime:
    core_state: CoreState = field(default_factory=CoreState)
    port_registry: PortRegistry = field(default_factory=PortRegistry)
    guard_summary: CoreGuardSummary = field(default_factory=CoreGuardSummary)


def build_core_spine_runtime() -> CoreSpineRuntime:
    return CoreSpineRuntime()


def build_summary(runtime: CoreSpineRuntime) -> dict:
    ports = runtime.port_registry
    guard = runtime.guard_summary

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "core_state_ready": runtime.core_state is not None,
        "structure_memory_ready": runtime.core_state.system_state.structure_memory is not None,
        "semantic_memory_ready": runtime.core_state.system_state.semantic_memory is not None,
        "language_pipeline_shell_ready": runtime.core_state.language_pipeline_shell_ready,
        "port_registry_ready": ports is not None,
        "checkpoint_port_registered": ports.checkpoint_port.registered,
        "compact_port_registered": ports.compact_port.registered,
        "recall_port_registered": ports.recall_port.registered,
        "vector_adapter_registered": ports.vector_recall_adapter.registered,
        "runtime_direct_port_registered": ports.runtime_direct_port.registered,
        "scale_gate_port_registered": ports.scale_gate_port.registered,
        "evidence_port_registered": ports.evidence_port.registered,
        "raw_text_leak_count": guard.raw_text_leak_count,
        "semantic_label_nonempty_count": guard.semantic_label_nonempty_count,
        "handoff_evidence_only": guard.handoff_evidence_only,
        "external_port_real_write": guard.external_port_real_write,
        "core_source_file": guard.core_source_file,
        "port_source_file": guard.port_source_file,
        "next_step": "CORE-SPINE-INTEGRATION-1: connect CARE6.48 language pipeline in small slices",
    }


def print_summary(summary: dict) -> None:
    print("=" * 80)
    print("CORE SPINE INTEGRATION 0 SUMMARY")
    print("=" * 80)
    for key, value in summary.items():
        print(f"{key}: {value}")


def main() -> dict:
    runtime = build_core_spine_runtime()
    summary = build_summary(runtime)
    print_summary(summary)
    return summary


if __name__ == "__main__":
    main()
