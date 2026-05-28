import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Any


CURRENT_VERSION = "CORE-SPINE-INTEGRATION-close"
CURRENT_STAGE = "core_spine_integration_close"
CURRENT_STAGE_CN = "核心脊柱接入收口"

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
    source_family_key: Tuple[Any, ...] = ()
    source_quality: str = ""
    first_seen_cycle: int = 0
    last_seen_cycle: int = 0


@dataclass
class AttractorPrestateItem:
    prestate_key: Tuple[Any, ...] = ()
    source_layer: str = ""
    trace_signature: Tuple[int, ...] = ()
    evidence_count: int = 0
    cycle_hits: int = 0
    source_quality_set: Tuple[str, ...] = ()
    source_event_set: Tuple[str, ...] = ()
    source_slow_keys: Tuple[Tuple[Any, ...], ...] = ()
    first_seen_cycle: int = 0
    last_seen_cycle: int = 0


@dataclass
class SemanticBindingItem:
    semantic_key: Tuple[Any, ...] = ()
    prestate_key: Tuple[Any, ...] = ()
    semantic_signature: Tuple[int, ...] = ()
    evidence_count: int = 0
    semantic_label: str = ""
    frame_hit_count: int = 0
    flow_hit_count: int = 0
    activation_match_count: int = 0
    binding_strength: float = 0.0
    first_seen_step: int = 0
    last_seen_step: int = 0
    source_quality: str = ""
    persistence_span: int = 0
    flow_support_ratio: float = 0.0
    activation_density: float = 0.0
    semantic_stability_score: float = 0.0
    semantic_stability_level: str = ""


@dataclass
class LanguageSemanticBindingCandidate:
    candidate_key: Tuple[Any, ...] = ()
    fine_prestate_key: Tuple[Any, ...] = ()
    fine_trace_signature: Tuple[int, ...] = ()
    stable_key: Tuple[Any, ...] = ()
    stable_language_key: Tuple[Any, ...] = ()
    source_candidate_signature: Tuple[int, ...] = ()
    candidate_type: str = ""
    source_bundle_type: str = ""
    parent_frame_type: str = ""
    child_frame_type_set: Tuple[str, ...] = ()
    child_count_bucket: str = ""
    source_tags: Tuple[str, ...] = ()
    source_sample_count: int = 0
    evidence_count: int = 0
    binding_signature: Tuple[int, ...] = ()
    binding_strength: float = 0.0


@dataclass
class SemanticAttractorItem:
    semantic_attractor_key: Tuple[Any, ...] = ()
    source_semantic_keys: Tuple[Tuple[Any, ...], ...] = ()
    attractor_signature: Tuple[int, ...] = ()
    binding_count: int = 0
    source_prestate_keys: Tuple[Tuple[Any, ...], ...] = ()
    total_binding_strength: float = 0.0
    total_stability_score: float = 0.0
    flow_support_count: int = 0
    activation_support_count: int = 0
    persistence_span_max: int = 0
    attractor_strength: float = 0.0
    first_seen_step: int = 0
    last_seen_step: int = 0
    attractor_level: str = ""


@dataclass
class SemanticExportItem:
    export_key: Tuple[Any, ...] = ()
    source_attractor_key: Tuple[Any, ...] = ()
    export_signature: Tuple[int, ...] = ()
    evidence_count: int = 0
    semantic_attractor_key: Tuple[Any, ...] = ()
    source_semantic_keys: Tuple[Tuple[Any, ...], ...] = ()
    source_prestate_keys: Tuple[Tuple[Any, ...], ...] = ()
    export_strength: float = 0.0
    export_readiness_score: float = 0.0
    binding_count: int = 0
    flow_support_count: int = 0
    activation_support_count: int = 0
    persistence_span_max: int = 0
    source_quality: str = ""
    last_seen_step: int = 0


@dataclass
class LanguagePipelineStage:
    stage_name: str
    source_file: str = CORE_SOURCE_FILE
    source_layer: str = ""
    input_object: str = ""
    output_object: str = ""
    real_execution_enabled: bool = False
    registered: bool = True


@dataclass
class LanguagePipelineShell:
    stages: List[LanguagePipelineStage] = field(default_factory=list)
    corpus_read_enabled: bool = False
    memory_write_enabled: bool = False
    real_execution_enabled: bool = False

    def stage_names(self) -> List[str]:
        return [stage.stage_name for stage in self.stages]


def build_language_pipeline_shell() -> LanguagePipelineShell:
    stages = [
        LanguagePipelineStage(
            stage_name="record_input",
            source_layer="record_input",
            input_object="CorpusParsedRecord",
            output_object="CorpusParsedRecord",
        ),
        LanguagePipelineStage(
            stage_name="language_frame",
            source_layer="language_frame",
            input_object="CorpusParsedRecord",
            output_object="LanguageFrameItem",
        ),
        LanguagePipelineStage(
            stage_name="language_occurrence",
            source_layer="language_occurrence",
            input_object="LanguageFrameItem",
            output_object="LanguageFrameOccurrence",
        ),
        LanguagePipelineStage(
            stage_name="language_exposure",
            source_layer="language_exposure",
            input_object="LanguageFrameOccurrence",
            output_object="LanguageExposureItem",
        ),
        LanguagePipelineStage(
            stage_name="language_trace",
            source_layer="language_trace",
            input_object="LanguageExposureItem",
            output_object="LanguageTraceItem",
        ),
        LanguagePipelineStage(
            stage_name="language_context_bundle",
            source_layer="language_context_bundle",
            input_object="LanguageTraceItem",
            output_object="LanguageContextBundleItem",
        ),
        LanguagePipelineStage(
            stage_name="language_prestate_candidate",
            source_layer="language_prestate_candidate",
            input_object="LanguageContextBundleItem",
            output_object="LanguagePrestateCandidate",
        ),
        LanguagePipelineStage(
            stage_name="stable_language_structure",
            source_layer="stable_language_structure",
            input_object="LanguagePrestateCandidate",
            output_object="StableLanguageStructureItem",
        ),
        LanguagePipelineStage(
            stage_name="semantic_binding_candidate",
            source_layer="semantic_binding_candidate",
            input_object="StableLanguageStructureItem",
            output_object="LanguageSemanticBindingCandidate",
        ),
    ]
    return LanguagePipelineShell(stages=stages)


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
    language_pipeline_shell: LanguagePipelineShell = field(default_factory=build_language_pipeline_shell)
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
class ShortMemoryBuilderProbeSummary:
    short_memory_builder_ready: bool = False
    mock_prestate_candidate_count: int = 0
    short_memory_write_count: int = 0
    short_memory_registry_count: int = 0
    candidate_signature_preserved: bool = False
    family_memory_write_count: int = 0
    slow_memory_write_count: int = 0
    attractor_prestate_write_count: int = 0
    semantic_write_count: int = 0


@dataclass
class FamilyMemoryBuilderProbeSummary:
    family_memory_builder_ready: bool = False
    mock_short_memory_count: int = 0
    family_memory_write_count: int = 0
    family_memory_registry_count: int = 0
    short_to_family_signature_preserved: bool = False
    slow_memory_write_count: int = 0
    attractor_prestate_write_count: int = 0
    semantic_write_count: int = 0


@dataclass
class SlowMemoryBuilderProbeSummary:
    slow_memory_builder_ready: bool = False
    mock_family_memory_count: int = 0
    slow_memory_write_count: int = 0
    slow_memory_registry_count: int = 0
    family_to_slow_signature_preserved: bool = False
    slow_cycle_hits: int = 0
    attractor_prestate_write_count: int = 0
    semantic_write_count: int = 0


@dataclass
class AttractorPrestateBuilderProbeSummary:
    attractor_prestate_builder_ready: bool = False
    mock_slow_memory_count: int = 0
    attractor_prestate_write_count: int = 0
    attractor_prestate_registry_count: int = 0
    slow_to_attractor_signature_preserved: bool = False
    attractor_cycle_hits: int = 0
    semantic_write_count: int = 0


@dataclass
class SemanticBindingBuilderProbeSummary:
    semantic_binding_builder_ready: bool = False
    mock_stable_structure_count: int = 0
    mock_attractor_prestate_count: int = 0
    semantic_binding_candidate_count: int = 0
    semantic_binding_write_count: int = 0
    semantic_binding_registry_count: int = 0
    semantic_binding_signature_ready: bool = False
    semantic_raw_text_leak_count: int = 0
    semantic_label_nonempty_count: int = 0
    semantic_attractor_write_count: int = 0
    semantic_export_write_count: int = 0


@dataclass
class SemanticAttractorExportProbeSummary:
    semantic_attractor_builder_ready: bool = False
    semantic_export_builder_ready: bool = False
    semantic_binding_group_count: int = 0
    semantic_attractor_write_count: int = 0
    semantic_attractor_registry_count: int = 0
    semantic_export_write_count: int = 0
    semantic_export_registry_count: int = 0
    semantic_attractor_signature_ready: bool = False
    semantic_export_signature_preserved: bool = False
    semantic_attractor_raw_text_leak_count: int = 0
    semantic_export_raw_text_leak_count: int = 0
    semantic_label_nonempty_count: int = 0


@dataclass
class CoreSpineIntegrationCloseSummary:
    core_spine_integration_closed: bool = False
    core_structure_chain_ready: bool = False
    core_semantic_chain_ready: bool = False
    core_guard_ready: bool = False
    core_port_boundary_ready: bool = False
    core_pipeline_boundary_ready: bool = False
    structure_chain_item_count: int = 0
    semantic_chain_item_count: int = 0
    total_raw_text_leak_count: int = 0
    total_semantic_label_nonempty_count: int = 0


@dataclass
class CoreSpineRuntime:
    core_state: CoreState = field(default_factory=CoreState)
    port_registry: PortRegistry = field(default_factory=PortRegistry)
    guard_summary: CoreGuardSummary = field(default_factory=CoreGuardSummary)
    short_memory_builder_probe_summary: ShortMemoryBuilderProbeSummary = field(default_factory=ShortMemoryBuilderProbeSummary)
    family_memory_builder_probe_summary: FamilyMemoryBuilderProbeSummary = field(default_factory=FamilyMemoryBuilderProbeSummary)
    slow_memory_builder_probe_summary: SlowMemoryBuilderProbeSummary = field(default_factory=SlowMemoryBuilderProbeSummary)
    attractor_prestate_builder_probe_summary: AttractorPrestateBuilderProbeSummary = field(default_factory=AttractorPrestateBuilderProbeSummary)
    semantic_binding_builder_probe_summary: SemanticBindingBuilderProbeSummary = field(default_factory=SemanticBindingBuilderProbeSummary)
    semantic_attractor_export_probe_summary: SemanticAttractorExportProbeSummary = field(default_factory=SemanticAttractorExportProbeSummary)
    core_spine_close_summary: CoreSpineIntegrationCloseSummary = field(default_factory=CoreSpineIntegrationCloseSummary)


def build_core_spine_runtime() -> CoreSpineRuntime:
    return CoreSpineRuntime()


def build_language_short_memory_key(candidate: LanguagePrestateCandidate) -> Tuple[Any, ...]:
    return (
        "language_prestate_candidate",
        candidate.candidate_type,
        candidate.candidate_signature,
    )


def build_language_short_memory_item(candidate: LanguagePrestateCandidate) -> ShortMemoryItem:
    return ShortMemoryItem(
        source_type="language_prestate_candidate",
        source_layer="language_prestate_to_short_memory",
        trace_signature=candidate.candidate_signature,
        evidence_count=1,
    )


def build_mock_language_prestate_candidate() -> LanguagePrestateCandidate:
    return LanguagePrestateCandidate(
        candidate_index=1,
        candidate_type="mock_language_prestate",
        candidate_signature=(101, 203, 307),
    )


def run_language_prestate_to_short_memory_probe(runtime: CoreSpineRuntime) -> None:
    candidate = build_mock_language_prestate_candidate()
    key = build_language_short_memory_key(candidate)
    item = build_language_short_memory_item(candidate)

    memory = runtime.core_state.system_state.structure_memory
    memory.short_memory_registry[key] = item

    summary = runtime.short_memory_builder_probe_summary
    summary.short_memory_builder_ready = True
    summary.mock_prestate_candidate_count = 1
    summary.short_memory_write_count = 1
    summary.short_memory_registry_count = len(memory.short_memory_registry)
    summary.candidate_signature_preserved = item.trace_signature == candidate.candidate_signature
    summary.family_memory_write_count = len(memory.family_memory_registry)
    summary.slow_memory_write_count = len(memory.slow_memory_registry)
    summary.attractor_prestate_write_count = len(memory.attractor_prestate_registry)

    semantic_memory = runtime.core_state.system_state.semantic_memory
    summary.semantic_write_count = (
        len(semantic_memory.semantic_binding_registry)
        + len(semantic_memory.semantic_attractor_registry)
        + len(semantic_memory.semantic_export_registry)
    )


def build_language_family_key(short_item: ShortMemoryItem) -> Tuple[Any, ...]:
    return (
        "language_short_memory",
        short_item.source_type,
        short_item.source_layer,
        short_item.trace_signature,
    )


def build_language_family_item_from_short_memory_item(short_item: ShortMemoryItem) -> FamilyMemoryItem:
    return FamilyMemoryItem(
        family_key=build_language_family_key(short_item),
        source_layer="short_memory_to_family_memory",
        trace_signature=short_item.trace_signature,
        evidence_count=short_item.evidence_count,
    )


def run_short_memory_to_family_memory_probe(runtime: CoreSpineRuntime) -> None:
    memory = runtime.core_state.system_state.structure_memory
    short_registry = memory.short_memory_registry

    if not short_registry:
        return

    # 取第一个 short memory item
    short_key = next(iter(short_registry))
    short_item = short_registry[short_key]

    family_key = build_language_family_key(short_item)
    family_item = build_language_family_item_from_short_memory_item(short_item)

    memory.family_memory_registry[family_key] = family_item

    summary = runtime.family_memory_builder_probe_summary
    summary.family_memory_builder_ready = True
    summary.mock_short_memory_count = len(short_registry)
    summary.family_memory_write_count = 1
    summary.family_memory_registry_count = len(memory.family_memory_registry)
    summary.short_to_family_signature_preserved = family_item.trace_signature == short_item.trace_signature
    summary.slow_memory_write_count = len(memory.slow_memory_registry)
    summary.attractor_prestate_write_count = len(memory.attractor_prestate_registry)

    semantic_memory = runtime.core_state.system_state.semantic_memory
    summary.semantic_write_count = (
        len(semantic_memory.semantic_binding_registry)
        + len(semantic_memory.semantic_attractor_registry)
        + len(semantic_memory.semantic_export_registry)
    )


def build_language_slow_key(family_item: FamilyMemoryItem) -> Tuple[Any, ...]:
    return (
        "language_family_memory",
        family_item.family_key,
        family_item.trace_signature,
    )


def build_language_slow_memory_item_from_family_item(
    family_item: FamilyMemoryItem,
    cycle_index: int = 1,
) -> SlowMemoryItem:
    slow_key = build_language_slow_key(family_item)
    return SlowMemoryItem(
        slow_key=slow_key,
        source_layer="family_memory_to_slow_memory",
        trace_signature=family_item.trace_signature,
        evidence_count=family_item.evidence_count,
        cycle_hits=1,
        source_family_key=family_item.family_key,
        source_quality="language_repeated",
        first_seen_cycle=cycle_index,
        last_seen_cycle=cycle_index,
    )


def run_family_memory_to_slow_memory_probe(runtime: CoreSpineRuntime) -> None:
    memory = runtime.core_state.system_state.structure_memory
    family_registry = memory.family_memory_registry

    if not family_registry:
        return

    # 取第一个 family memory item
    family_key = next(iter(family_registry))
    family_item = family_registry[family_key]

    slow_key = build_language_slow_key(family_item)
    slow_item = build_language_slow_memory_item_from_family_item(family_item, cycle_index=1)

    memory.slow_memory_registry[slow_key] = slow_item

    summary = runtime.slow_memory_builder_probe_summary
    summary.slow_memory_builder_ready = True
    summary.mock_family_memory_count = len(family_registry)
    summary.slow_memory_write_count = 1
    summary.slow_memory_registry_count = len(memory.slow_memory_registry)
    summary.family_to_slow_signature_preserved = slow_item.trace_signature == family_item.trace_signature
    summary.slow_cycle_hits = slow_item.cycle_hits
    summary.attractor_prestate_write_count = len(memory.attractor_prestate_registry)

    semantic_memory = runtime.core_state.system_state.semantic_memory
    summary.semantic_write_count = (
        len(semantic_memory.semantic_binding_registry)
        + len(semantic_memory.semantic_attractor_registry)
        + len(semantic_memory.semantic_export_registry)
    )


def build_language_attractor_prestate_key(slow_item: SlowMemoryItem) -> Tuple[Any, ...]:
    return (
        "language",
        slow_item.trace_signature,
    )


def build_language_attractor_prestate_item_from_slow_memory_item(
    slow_item: SlowMemoryItem,
) -> AttractorPrestateItem:
    prestate_key = build_language_attractor_prestate_key(slow_item)
    return AttractorPrestateItem(
        prestate_key=prestate_key,
        source_layer="language",
        trace_signature=slow_item.trace_signature,
        evidence_count=slow_item.evidence_count,
        cycle_hits=slow_item.cycle_hits,
        source_quality_set=(slow_item.source_quality,),
        source_event_set=("language_repeated",),
        source_slow_keys=(slow_item.slow_key,),
        first_seen_cycle=slow_item.first_seen_cycle,
        last_seen_cycle=slow_item.last_seen_cycle,
    )


def run_slow_memory_to_attractor_prestate_probe(runtime: CoreSpineRuntime) -> None:
    memory = runtime.core_state.system_state.structure_memory
    slow_registry = memory.slow_memory_registry

    if not slow_registry:
        return

    # 取第一个 slow memory item
    slow_key = next(iter(slow_registry))
    slow_item = slow_registry[slow_key]

    prestate_key = build_language_attractor_prestate_key(slow_item)
    attractor_item = build_language_attractor_prestate_item_from_slow_memory_item(slow_item)

    memory.attractor_prestate_registry[prestate_key] = attractor_item

    summary = runtime.attractor_prestate_builder_probe_summary
    summary.attractor_prestate_builder_ready = True
    summary.mock_slow_memory_count = len(slow_registry)
    summary.attractor_prestate_write_count = 1
    summary.attractor_prestate_registry_count = len(memory.attractor_prestate_registry)
    summary.slow_to_attractor_signature_preserved = attractor_item.trace_signature == slow_item.trace_signature
    summary.attractor_cycle_hits = attractor_item.cycle_hits

    semantic_memory = runtime.core_state.system_state.semantic_memory
    summary.semantic_write_count = (
        len(semantic_memory.semantic_binding_registry)
        + len(semantic_memory.semantic_attractor_registry)
        + len(semantic_memory.semantic_export_registry)
    )


def build_mock_stable_language_structure_item() -> StableLanguageStructureItem:
    return StableLanguageStructureItem(
        stable_key=(
            "language_stable",
            "mock_language_prestate",
            "mock_context_bundle",
            "sentence",
            ("word", "char"),
            "small",
        ),
        candidate_type="mock_language_prestate",
        member_count=1,
    )


def build_language_semantic_binding_signature(
    fine_prestate_key: Tuple[Any, ...],
    fine_trace_signature: Tuple[int, ...],
    stable_key: Tuple[Any, ...],
) -> Tuple[int, ...]:
    content = str((fine_prestate_key, fine_trace_signature, stable_key)).encode("utf-8")
    digest = hashlib.sha256(content).digest()
    return tuple(int.from_bytes(digest[i:i+4], "big") for i in range(0, 16, 4))


def build_language_semantic_binding_candidate(
    stable_item: StableLanguageStructureItem,
    attractor_item: AttractorPrestateItem,
) -> LanguageSemanticBindingCandidate:
    binding_signature = build_language_semantic_binding_signature(
        attractor_item.prestate_key,
        attractor_item.trace_signature,
        stable_item.stable_key,
    )
    return LanguageSemanticBindingCandidate(
        candidate_key=("language_semantic_candidate", binding_signature),
        fine_prestate_key=attractor_item.prestate_key,
        fine_trace_signature=attractor_item.trace_signature,
        stable_key=stable_item.stable_key,
        stable_language_key=stable_item.stable_key,
        source_candidate_signature=attractor_item.trace_signature,
        candidate_type=stable_item.candidate_type,
        source_bundle_type="mock_context_bundle",
        parent_frame_type="sentence",
        child_frame_type_set=("word", "char"),
        child_count_bucket="small",
        source_tags=("core_spine_mock",),
        source_sample_count=1,
        evidence_count=1,
        binding_signature=binding_signature,
        binding_strength=1.0,
    )


def build_language_semantic_binding_key(candidate: LanguageSemanticBindingCandidate) -> Tuple[Any, ...]:
    return (
        "language_semantic",
        ("fine_stable", candidate.binding_signature),
    )


def build_language_semantic_binding_item_from_candidate(
    candidate: LanguageSemanticBindingCandidate,
    step_index: int = 1,
) -> SemanticBindingItem:
    semantic_key = build_language_semantic_binding_key(candidate)
    return SemanticBindingItem(
        semantic_key=semantic_key,
        prestate_key=candidate.fine_prestate_key,
        semantic_signature=candidate.binding_signature,
        evidence_count=candidate.evidence_count,
        frame_hit_count=candidate.source_sample_count,
        flow_hit_count=0,
        activation_match_count=1,
        binding_strength=candidate.binding_strength,
        first_seen_step=step_index,
        last_seen_step=step_index,
        source_quality="language_semantic_candidate",
        semantic_label="",
        persistence_span=0,
        flow_support_ratio=0.0,
        activation_density=0.0,
        semantic_stability_score=0.0,
        semantic_stability_level="",
    )


def count_semantic_binding_raw_text_leak(semantic_binding_registry: dict) -> int:
    count = 0
    for item in semantic_binding_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            count += 1
    return count


def count_semantic_label_nonempty(semantic_binding_registry: dict) -> int:
    count = 0
    for item in semantic_binding_registry.values():
        if item.semantic_label:
            count += 1
    return count


def run_semantic_binding_probe(runtime: CoreSpineRuntime) -> None:
    structure_memory = runtime.core_state.system_state.structure_memory
    semantic_memory = runtime.core_state.system_state.semantic_memory
    
    attractor_registry = structure_memory.attractor_prestate_registry
    if not attractor_registry:
        return

    # 取其中一个 attractor_item
    attractor_key = next(iter(attractor_registry))
    attractor_item = attractor_registry[attractor_key]

    # 创建 mock stable_item
    stable_item = build_mock_stable_language_structure_item()

    # 生成 LanguageSemanticBindingCandidate
    candidate = build_language_semantic_binding_candidate(stable_item, attractor_item)

    # 生成 SemanticBindingItem
    semantic_item = build_language_semantic_binding_item_from_candidate(candidate, step_index=1)

    # 写入 semantic_binding_registry
    semantic_key = semantic_item.semantic_key
    semantic_memory.semantic_binding_registry[semantic_key] = semantic_item

    # 更新 probe summary
    summary = runtime.semantic_binding_builder_probe_summary
    summary.semantic_binding_builder_ready = True
    summary.mock_stable_structure_count = 1
    summary.mock_attractor_prestate_count = len(attractor_registry)
    summary.semantic_binding_candidate_count = 1
    summary.semantic_binding_write_count = 1
    summary.semantic_binding_registry_count = len(semantic_memory.semantic_binding_registry)
    summary.semantic_binding_signature_ready = len(candidate.binding_signature) == 4
    summary.semantic_raw_text_leak_count = count_semantic_binding_raw_text_leak(semantic_memory.semantic_binding_registry)
    summary.semantic_label_nonempty_count = count_semantic_label_nonempty(semantic_memory.semantic_binding_registry)
    summary.semantic_attractor_write_count = len(semantic_memory.semantic_attractor_registry)
    summary.semantic_export_write_count = len(semantic_memory.semantic_export_registry)


def build_language_semantic_attractor_signature(stable_key: Tuple[Any, ...]) -> Tuple[int, ...]:
    content = str(stable_key).encode("utf-8")
    digest = hashlib.sha256(content).digest()
    return tuple(int.from_bytes(digest[i:i+4], "big") for i in range(0, 16, 4))


def build_language_semantic_attractor_key(stable_key: Tuple[Any, ...]) -> Tuple[Any, ...]:
    return (
        "language_semantic_attractor",
        build_language_semantic_attractor_signature(stable_key),
    )


def build_mock_semantic_binding_groups(runtime: CoreSpineRuntime) -> Dict[Tuple[Any, ...], List[SemanticBindingItem]]:
    stable_item = build_mock_stable_language_structure_item()
    semantic_binding_registry = runtime.core_state.system_state.semantic_memory.semantic_binding_registry
    return {stable_item.stable_key: list(semantic_binding_registry.values())}


def build_language_semantic_attractor_item_from_group(
    stable_key: Tuple[Any, ...],
    bindings: List[SemanticBindingItem],
) -> SemanticAttractorItem:
    semantic_attractor_key = build_language_semantic_attractor_key(stable_key)
    source_semantic_keys = tuple(sorted(set(b.semantic_key for b in bindings)))
    source_prestate_keys = tuple(sorted(set(b.prestate_key for b in bindings)))
    attractor_signature = build_language_semantic_attractor_signature(stable_key)
    binding_count = len(bindings)
    total_binding_strength = sum(b.binding_strength for b in bindings)
    total_stability_score = sum(b.semantic_stability_score for b in bindings)
    flow_support_count = 0
    activation_support_count = len(bindings)
    persistence_span_max = max(b.persistence_span for b in bindings)
    attractor_strength = sum(b.binding_strength for b in bindings)
    first_seen_step = min(b.first_seen_step for b in bindings)
    last_seen_step = max(b.last_seen_step for b in bindings)
    attractor_level = "language_stable_structure"
    
    return SemanticAttractorItem(
        semantic_attractor_key=semantic_attractor_key,
        source_semantic_keys=source_semantic_keys,
        attractor_signature=attractor_signature,
        binding_count=binding_count,
        source_prestate_keys=source_prestate_keys,
        total_binding_strength=total_binding_strength,
        total_stability_score=total_stability_score,
        flow_support_count=flow_support_count,
        activation_support_count=activation_support_count,
        persistence_span_max=persistence_span_max,
        attractor_strength=attractor_strength,
        first_seen_step=first_seen_step,
        last_seen_step=last_seen_step,
        attractor_level=attractor_level,
    )


def build_language_semantic_export_key(attractor: SemanticAttractorItem) -> Tuple[Any, ...]:
    return (
        "language_semantic_export",
        attractor.attractor_signature,
    )


def build_language_semantic_export_item_from_attractor(
    attractor: SemanticAttractorItem,
    step_index: int = 1,
) -> SemanticExportItem:
    export_key = build_language_semantic_export_key(attractor)
    return SemanticExportItem(
        export_key=export_key,
        source_attractor_key=attractor.semantic_attractor_key,
        semantic_attractor_key=attractor.semantic_attractor_key,
        source_semantic_keys=attractor.source_semantic_keys,
        source_prestate_keys=attractor.source_prestate_keys,
        export_signature=attractor.attractor_signature,
        export_strength=attractor.attractor_strength,
        export_readiness_score=attractor.attractor_strength,
        binding_count=attractor.binding_count,
        flow_support_count=0,
        activation_support_count=attractor.activation_support_count,
        persistence_span_max=attractor.persistence_span_max,
        source_quality="language_semantic_attractor",
        last_seen_step=step_index,
    )


def count_semantic_attractor_raw_text_leak(semantic_attractor_registry: dict) -> int:
    count = 0
    for item in semantic_attractor_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            count += 1
    return count


def count_semantic_export_raw_text_leak(semantic_export_registry: dict) -> int:
    count = 0
    for item in semantic_export_registry.values():
        if hasattr(item, 'raw_text') or hasattr(item, 'normalized_text'):
            count += 1
    return count


def run_semantic_attractor_export_probe(runtime: CoreSpineRuntime) -> None:
    semantic_memory = runtime.core_state.system_state.semantic_memory
    
    # 用 build_mock_semantic_binding_groups(runtime) 生成 groups
    groups = build_mock_semantic_binding_groups(runtime)
    
    if not groups:
        return
    
    # 取 groups 中的 stable_key 和 bindings
    stable_key = next(iter(groups))
    bindings = groups[stable_key]
    
    # 用 build_language_semantic_attractor_item_from_group 生成 attractor_item
    attractor_item = build_language_semantic_attractor_item_from_group(stable_key, bindings)
    
    # 写入 semantic_attractor_registry
    attractor_key = attractor_item.semantic_attractor_key
    semantic_memory.semantic_attractor_registry[attractor_key] = attractor_item
    
    # 用 build_language_semantic_export_item_from_attractor 生成 export_item
    export_item = build_language_semantic_export_item_from_attractor(attractor_item, step_index=1)
    
    # 写入 semantic_export_registry
    export_key = export_item.export_key
    semantic_memory.semantic_export_registry[export_key] = export_item
    
    # 更新 runtime.semantic_attractor_export_probe_summary
    summary = runtime.semantic_attractor_export_probe_summary
    summary.semantic_attractor_builder_ready = True
    summary.semantic_export_builder_ready = True
    summary.semantic_binding_group_count = len(groups)
    summary.semantic_attractor_write_count = 1
    summary.semantic_attractor_registry_count = len(semantic_memory.semantic_attractor_registry)
    summary.semantic_export_write_count = 1
    summary.semantic_export_registry_count = len(semantic_memory.semantic_export_registry)
    summary.semantic_attractor_signature_ready = len(attractor_item.attractor_signature) == 4
    summary.semantic_export_signature_preserved = export_item.export_signature == attractor_item.attractor_signature
    summary.semantic_attractor_raw_text_leak_count = count_semantic_attractor_raw_text_leak(semantic_memory.semantic_attractor_registry)
    summary.semantic_export_raw_text_leak_count = count_semantic_export_raw_text_leak(semantic_memory.semantic_export_registry)
    summary.semantic_label_nonempty_count = count_semantic_label_nonempty(semantic_memory.semantic_binding_registry)


def build_core_spine_integration_close_summary(runtime: CoreSpineRuntime) -> CoreSpineIntegrationCloseSummary:
    structure_memory = runtime.core_state.system_state.structure_memory
    semantic_memory = runtime.core_state.system_state.semantic_memory
    guard = runtime.guard_summary
    pipeline = runtime.core_state.language_pipeline_shell
    ports = runtime.port_registry
    
    short_probe = runtime.short_memory_builder_probe_summary
    family_probe = runtime.family_memory_builder_probe_summary
    slow_probe = runtime.slow_memory_builder_probe_summary
    attractor_probe = runtime.attractor_prestate_builder_probe_summary
    semantic_probe = runtime.semantic_binding_builder_probe_summary
    semantic_attractor_export_probe = runtime.semantic_attractor_export_probe_summary
    
    # 计算结构链和语义链的 item 数量
    structure_chain_item_count = (
        len(structure_memory.short_memory_registry)
        + len(structure_memory.family_memory_registry)
        + len(structure_memory.slow_memory_registry)
        + len(structure_memory.attractor_prestate_registry)
    )
    
    semantic_chain_item_count = (
        len(semantic_memory.semantic_binding_registry)
        + len(semantic_memory.semantic_attractor_registry)
        + len(semantic_memory.semantic_export_registry)
    )
    
    # 检查核心结构链是否就绪
    core_structure_chain_ready = (
        len(structure_memory.short_memory_registry) == 1
        and len(structure_memory.family_memory_registry) == 1
        and len(structure_memory.slow_memory_registry) == 1
        and len(structure_memory.attractor_prestate_registry) == 1
        and short_probe.candidate_signature_preserved
        and family_probe.short_to_family_signature_preserved
        and slow_probe.family_to_slow_signature_preserved
        and attractor_probe.slow_to_attractor_signature_preserved
    )
    
    # 检查核心语义链是否就绪
    core_semantic_chain_ready = (
        len(semantic_memory.semantic_binding_registry) == 1
        and len(semantic_memory.semantic_attractor_registry) == 1
        and len(semantic_memory.semantic_export_registry) == 1
        and semantic_probe.semantic_binding_signature_ready
        and semantic_attractor_export_probe.semantic_attractor_signature_ready
        and semantic_attractor_export_probe.semantic_export_signature_preserved
    )
    
    # 计算总的 raw text leak 数量
    total_raw_text_leak_count = (
        guard.raw_text_leak_count
        + semantic_probe.semantic_raw_text_leak_count
        + semantic_attractor_export_probe.semantic_attractor_raw_text_leak_count
        + semantic_attractor_export_probe.semantic_export_raw_text_leak_count
    )
    
    total_semantic_label_nonempty_count = semantic_probe.semantic_label_nonempty_count
    
    # 检查核心守卫是否就绪
    core_guard_ready = (
        total_raw_text_leak_count == 0
        and total_semantic_label_nonempty_count == 0
    )
    
    # 检查核心端口边界是否就绪
    core_port_boundary_ready = (
        guard.external_port_real_write == False
        and guard.handoff_evidence_only == True
        and ports is not None
    )
    
    # 检查核心流水线边界是否就绪
    core_pipeline_boundary_ready = (
        pipeline.corpus_read_enabled == False
        and pipeline.real_execution_enabled == False
        and pipeline.memory_write_enabled == False
    )
    
    # 检查核心脊柱集成是否关闭
    core_spine_integration_closed = (
        core_structure_chain_ready
        and core_semantic_chain_ready
        and core_guard_ready
        and core_port_boundary_ready
        and core_pipeline_boundary_ready
    )
    
    return CoreSpineIntegrationCloseSummary(
        core_spine_integration_closed=core_spine_integration_closed,
        core_structure_chain_ready=core_structure_chain_ready,
        core_semantic_chain_ready=core_semantic_chain_ready,
        core_guard_ready=core_guard_ready,
        core_port_boundary_ready=core_port_boundary_ready,
        core_pipeline_boundary_ready=core_pipeline_boundary_ready,
        structure_chain_item_count=structure_chain_item_count,
        semantic_chain_item_count=semantic_chain_item_count,
        total_raw_text_leak_count=total_raw_text_leak_count,
        total_semantic_label_nonempty_count=total_semantic_label_nonempty_count,
    )


def run_core_spine_integration_close(runtime: CoreSpineRuntime) -> None:
    runtime.core_spine_close_summary = build_core_spine_integration_close_summary(runtime)


def build_summary(runtime: CoreSpineRuntime) -> dict:
    ports = runtime.port_registry
    guard = runtime.guard_summary
    pipeline = runtime.core_state.language_pipeline_shell
    probe = runtime.short_memory_builder_probe_summary
    family_probe = runtime.family_memory_builder_probe_summary
    slow_probe = runtime.slow_memory_builder_probe_summary
    attractor_probe = runtime.attractor_prestate_builder_probe_summary
    semantic_probe = runtime.semantic_binding_builder_probe_summary
    semantic_attractor_export_probe = runtime.semantic_attractor_export_probe_summary
    close_summary = runtime.core_spine_close_summary

    return {
        "current_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "core_state_ready": runtime.core_state is not None,
        "structure_memory_ready": runtime.core_state.system_state.structure_memory is not None,
        "semantic_memory_ready": runtime.core_state.system_state.semantic_memory is not None,
        "language_pipeline_shell_ready": runtime.core_state.language_pipeline_shell_ready,
        "language_pipeline_stage_count": len(pipeline.stages),
        "language_pipeline_stage_order_ready": len(pipeline.stages) == 9,
        "language_pipeline_real_execution_enabled": pipeline.real_execution_enabled,
        "corpus_read_enabled": pipeline.corpus_read_enabled,
        "memory_write_enabled": pipeline.memory_write_enabled,
        "registered_stage_names": pipeline.stage_names(),
        "short_memory_builder_ready": probe.short_memory_builder_ready,
        "mock_prestate_candidate_count": probe.mock_prestate_candidate_count,
        "short_memory_write_count": probe.short_memory_write_count,
        "short_memory_registry_count": probe.short_memory_registry_count,
        "candidate_signature_preserved": probe.candidate_signature_preserved,
        "family_memory_builder_ready": family_probe.family_memory_builder_ready,
        "mock_short_memory_count": family_probe.mock_short_memory_count,
        "family_memory_write_count": family_probe.family_memory_write_count,
        "family_memory_registry_count": family_probe.family_memory_registry_count,
        "short_to_family_signature_preserved": family_probe.short_to_family_signature_preserved,
        "slow_memory_builder_ready": slow_probe.slow_memory_builder_ready,
        "mock_family_memory_count": slow_probe.mock_family_memory_count,
        "slow_memory_write_count": slow_probe.slow_memory_write_count,
        "slow_memory_registry_count": slow_probe.slow_memory_registry_count,
        "family_to_slow_signature_preserved": slow_probe.family_to_slow_signature_preserved,
        "slow_cycle_hits": slow_probe.slow_cycle_hits,
        "attractor_prestate_builder_ready": attractor_probe.attractor_prestate_builder_ready,
        "mock_slow_memory_count": attractor_probe.mock_slow_memory_count,
        "attractor_prestate_write_count": attractor_probe.attractor_prestate_write_count,
        "attractor_prestate_registry_count": attractor_probe.attractor_prestate_registry_count,
        "slow_to_attractor_signature_preserved": attractor_probe.slow_to_attractor_signature_preserved,
        "attractor_cycle_hits": attractor_probe.attractor_cycle_hits,
        "semantic_binding_builder_ready": semantic_probe.semantic_binding_builder_ready,
        "mock_stable_structure_count": semantic_probe.mock_stable_structure_count,
        "mock_attractor_prestate_count": semantic_probe.mock_attractor_prestate_count,
        "semantic_binding_candidate_count": semantic_probe.semantic_binding_candidate_count,
        "semantic_binding_write_count": semantic_probe.semantic_binding_write_count,
        "semantic_binding_registry_count": semantic_probe.semantic_binding_registry_count,
        "semantic_binding_signature_ready": semantic_probe.semantic_binding_signature_ready,
        "semantic_raw_text_leak_count": semantic_probe.semantic_raw_text_leak_count,
        "semantic_label_nonempty_count": semantic_probe.semantic_label_nonempty_count,
        "semantic_attractor_write_count": semantic_probe.semantic_attractor_write_count,
        "semantic_export_write_count": semantic_probe.semantic_export_write_count,
        "semantic_attractor_builder_ready": semantic_attractor_export_probe.semantic_attractor_builder_ready,
        "semantic_export_builder_ready": semantic_attractor_export_probe.semantic_export_builder_ready,
        "semantic_binding_group_count": semantic_attractor_export_probe.semantic_binding_group_count,
        "semantic_attractor_write_count": semantic_attractor_export_probe.semantic_attractor_write_count,
        "semantic_attractor_registry_count": semantic_attractor_export_probe.semantic_attractor_registry_count,
        "semantic_export_write_count": semantic_attractor_export_probe.semantic_export_write_count,
        "semantic_export_registry_count": semantic_attractor_export_probe.semantic_export_registry_count,
        "semantic_attractor_signature_ready": semantic_attractor_export_probe.semantic_attractor_signature_ready,
        "semantic_export_signature_preserved": semantic_attractor_export_probe.semantic_export_signature_preserved,
        "semantic_attractor_raw_text_leak_count": semantic_attractor_export_probe.semantic_attractor_raw_text_leak_count,
        "semantic_export_raw_text_leak_count": semantic_attractor_export_probe.semantic_export_raw_text_leak_count,
        "core_spine_integration_closed": close_summary.core_spine_integration_closed,
        "core_structure_chain_ready": close_summary.core_structure_chain_ready,
        "core_semantic_chain_ready": close_summary.core_semantic_chain_ready,
        "core_guard_ready": close_summary.core_guard_ready,
        "core_port_boundary_ready": close_summary.core_port_boundary_ready,
        "core_pipeline_boundary_ready": close_summary.core_pipeline_boundary_ready,
        "structure_chain_item_count": close_summary.structure_chain_item_count,
        "semantic_chain_item_count": close_summary.semantic_chain_item_count,
        "total_raw_text_leak_count": close_summary.total_raw_text_leak_count,
        "total_semantic_label_nonempty_count": close_summary.total_semantic_label_nonempty_count,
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
        "next_step": "CORE-PORT-INTEGRATION-0: prepare checkpoint, compact, recall, vector, runtime direct and scale gate ports",
    }


def print_summary(summary: dict) -> None:
    print("=" * 80)
    print("CORE SPINE INTEGRATION CLOSE SUMMARY")
    print("=" * 80)
    for key, value in summary.items():
        print(f"{key}: {value}")


def main() -> dict:
    runtime = build_core_spine_runtime()
    run_language_prestate_to_short_memory_probe(runtime)
    run_short_memory_to_family_memory_probe(runtime)
    run_family_memory_to_slow_memory_probe(runtime)
    run_slow_memory_to_attractor_prestate_probe(runtime)
    run_semantic_binding_probe(runtime)
    run_semantic_attractor_export_probe(runtime)
    run_core_spine_integration_close(runtime)
    summary = build_summary(runtime)
    print_summary(summary)
    return summary


if __name__ == "__main__":
    main()
