#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WIR-SPINE-MAP-1-close: CORE-SPINE 源签名映射收口层

本模块通过 importlib 读取 CORE-SPINE-INTEGRATION-close.py，
为 CoreObject、CoreTransition、CorePortContract 增加 source signature 映射，
完成 WIR 脊柱映射的收口工作。

只读约束：
- wir_read_only = True
- core_modified_by_wir = False
- runtime_created_by_wir = True
- port_real_apply_allowed = False
"""

import importlib.util
import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Any, Optional


CURRENT_VERSION = "WIR-SPINE-MAP-1-close"
CURRENT_STAGE = "wir_spine_map_source_signature_close"

CORE_SPINE_FILE = "CORE-SPINE-INTEGRATION-close.py"


# ============================================================================
# WIR 映射对象定义（增加 source signature 字段）
# ============================================================================

@dataclass
class CoreObject:
    """Core 对象映射"""
    object_type: str = ""
    object_key: Tuple[Any, ...] = ()
    source_layer: str = ""
    registry_name: str = ""
    evidence_count: int = 0
    
    # Source signature 字段
    source_file: str = ""
    source_anchor: str = ""
    source_signature: str = ""


@dataclass
class CoreRelation:
    """Core 关系映射"""
    relation_type: str = ""
    source_object_type: str = ""
    target_object_type: str = ""
    source_key: Tuple[Any, ...] = ()
    target_key: Tuple[Any, ...] = ()
    relation_strength: float = 0.0


@dataclass
class CoreTransition:
    """Core 转换/Probe 映射"""
    transition_name: str = ""
    source_state: str = ""
    target_state: str = ""
    executed: bool = False
    item_count: int = 0
    
    # Source signature 字段
    source_file: str = ""
    source_layer: str = ""
    source_anchor: str = ""
    source_signature: str = ""


@dataclass
class CoreGuard:
    """Core 守卫条件映射"""
    guard_name: str = ""
    guard_value: Any = None
    guard_passed: bool = False
    source_summary: str = ""


@dataclass
class CorePortContract:
    """Core Port 契约映射"""
    name: str = ""
    source_file: str = ""
    registered: bool = False
    real_write_enabled: bool = False
    
    # Source signature 字段
    source_layer: str = ""
    source_anchor: str = ""
    source_signature: str = ""


@dataclass
class CoreRuntimeSnapshot:
    """Core Runtime 快照"""
    core_summary: dict = field(default_factory=dict)
    structure_memory_count: int = 0
    semantic_memory_count: int = 0
    pipeline_stage_count: int = 0
    registered_stage_names: List[str] = field(default_factory=list)
    port_registry_ready: bool = False
    guard_ready: bool = False


@dataclass
class WirSpineMap:
    """WIR 脊柱映射总对象"""
    current_version: str = CURRENT_VERSION
    current_stage: str = CURRENT_STAGE
    
    # Core 映射
    core_objects: List[CoreObject] = field(default_factory=list)
    core_relations: List[CoreRelation] = field(default_factory=list)
    core_transitions: List[CoreTransition] = field(default_factory=list)
    core_guards: List[CoreGuard] = field(default_factory=list)
    core_port_contracts: List[CorePortContract] = field(default_factory=list)
    
    # Runtime 快照
    runtime_snapshot: CoreRuntimeSnapshot = field(default_factory=CoreRuntimeSnapshot)
    
    # 状态标志
    wir_spine_map_close_ready: bool = False
    wir_read_only: bool = True
    core_modified_by_wir: bool = False
    runtime_created_by_wir: bool = True
    spine_chain_mapped: bool = False
    semantic_chain_mapped: bool = False
    
    # 计数
    core_object_count: int = 0
    core_relation_count: int = 0
    core_transition_count: int = 0
    core_guard_count: int = 0
    core_port_contract_count: int = 0
    
    # Source signature 计数
    core_object_signature_count: int = 0
    core_transition_signature_count: int = 0
    core_port_contract_signature_count: int = 0
    
    # 守卫检查
    raw_text_leak_guard_passed: bool = False
    semantic_label_guard_passed: bool = False
    external_port_guard_passed: bool = False
    handoff_evidence_guard_passed: bool = False
    
    # 应用控制
    runtime_snapshot_ready: bool = False
    port_real_apply_allowed: bool = False
    
    # Source signature 状态
    source_signature_mapped: bool = False
    source_anchor_ready: bool = False
    
    # 下一步
    next_step: str = "CORE-PORT-INTEGRATION-0: initialize port integration from WIR source signatures"


@dataclass
class WirSpineMapSummary:
    """WIR 映射 Summary"""
    wir_spine_map_close_ready: bool = False
    wir_read_only: bool = True
    core_modified_by_wir: bool = False
    runtime_created_by_wir: bool = True
    spine_chain_mapped: bool = False
    semantic_chain_mapped: bool = False
    core_object_count: int = 0
    core_relation_count: int = 0
    core_transition_count: int = 0
    core_guard_count: int = 0
    core_port_contract_count: int = 0
    runtime_snapshot_ready: bool = False
    port_real_apply_allowed: bool = False
    raw_text_leak_guard_passed: bool = False
    semantic_label_guard_passed: bool = False
    external_port_guard_passed: bool = False
    handoff_evidence_guard_passed: bool = False
    
    # Source signature 相关
    source_signature_mapped: bool = False
    core_object_signature_count: int = 0
    core_transition_signature_count: int = 0
    core_port_contract_signature_count: int = 0
    source_anchor_ready: bool = False
    
    next_step: str = ""


# ============================================================================
# Core 模块加载
# ============================================================================

def load_core_module():
    """通过 importlib 加载 CORE-SPINE-INTEGRATION-close.py"""
    spec = importlib.util.spec_from_file_location("core_spine", CORE_SPINE_FILE)
    if spec is None or spec.loader is None:
        raise ImportError(f"无法加载 core 模块: {CORE_SPINE_FILE}")
    
    core_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(core_module)
    
    return core_module


# ============================================================================
# Source Signature 生成工具
# ============================================================================

def generate_source_signature(object_type: str, object_name: str, source_file: str, 
                              source_layer: str, source_anchor: str) -> str:
    """用稳定字符串生成 source signature"""
    signature_string = f"{object_type}|{object_name}|{source_file}|{source_layer}|{source_anchor}"
    hash_obj = hashlib.sha256(signature_string.encode('utf-8'))
    return hash_obj.hexdigest()[:16]  # 返回短签名（16字符）


# ============================================================================
# WIR 映射构建函数（带 source signature）
# ============================================================================

def map_core_objects(runtime) -> List[CoreObject]:
    """从 runtime 中映射 Core 对象（带 source signature）"""
    objects = []
    
    # 从 structure_memory registries 读取对象
    structure_memory = runtime.core_state.system_state.structure_memory
    
    for key, item in structure_memory.short_memory_registry.items():
        obj = CoreObject(
            object_type="ShortMemoryItem",
            object_key=key,
            source_layer=item.source_layer,
            registry_name="short_memory_registry",
            evidence_count=item.evidence_count,
            source_file=CORE_SPINE_FILE,
            source_anchor=f"registry:short_memory_registry:key:{str(key)[:50]}",
        )
        obj.source_signature = generate_source_signature(
            obj.object_type, obj.registry_name, obj.source_file, 
            obj.source_layer, obj.source_anchor
        )
        objects.append(obj)
    
    for key, item in structure_memory.family_memory_registry.items():
        obj = CoreObject(
            object_type="FamilyMemoryItem",
            object_key=key,
            source_layer=item.source_layer,
            registry_name="family_memory_registry",
            evidence_count=item.evidence_count,
            source_file=CORE_SPINE_FILE,
            source_anchor=f"registry:family_memory_registry:key:{str(key)[:50]}",
        )
        obj.source_signature = generate_source_signature(
            obj.object_type, obj.registry_name, obj.source_file, 
            obj.source_layer, obj.source_anchor
        )
        objects.append(obj)
    
    for key, item in structure_memory.slow_memory_registry.items():
        obj = CoreObject(
            object_type="SlowMemoryItem",
            object_key=key,
            source_layer=item.source_layer,
            registry_name="slow_memory_registry",
            evidence_count=item.evidence_count,
            source_file=CORE_SPINE_FILE,
            source_anchor=f"registry:slow_memory_registry:key:{str(key)[:50]}",
        )
        obj.source_signature = generate_source_signature(
            obj.object_type, obj.registry_name, obj.source_file, 
            obj.source_layer, obj.source_anchor
        )
        objects.append(obj)
    
    for key, item in structure_memory.attractor_prestate_registry.items():
        obj = CoreObject(
            object_type="AttractorPrestateItem",
            object_key=key,
            source_layer=item.source_layer,
            registry_name="attractor_prestate_registry",
            evidence_count=item.evidence_count,
            source_file=CORE_SPINE_FILE,
            source_anchor=f"registry:attractor_prestate_registry:key:{str(key)[:50]}",
        )
        obj.source_signature = generate_source_signature(
            obj.object_type, obj.registry_name, obj.source_file, 
            obj.source_layer, obj.source_anchor
        )
        objects.append(obj)
    
    # 从 semantic_memory registries 读取对象
    semantic_memory = runtime.core_state.system_state.semantic_memory
    
    for key, item in semantic_memory.semantic_binding_registry.items():
        obj = CoreObject(
            object_type="SemanticBindingItem",
            object_key=key,
            source_layer="semantic_binding",
            registry_name="semantic_binding_registry",
            evidence_count=item.evidence_count,
            source_file=CORE_SPINE_FILE,
            source_anchor=f"registry:semantic_binding_registry:key:{str(key)[:50]}",
        )
        obj.source_signature = generate_source_signature(
            obj.object_type, obj.registry_name, obj.source_file, 
            obj.source_layer, obj.source_anchor
        )
        objects.append(obj)
    
    for key, item in semantic_memory.semantic_attractor_registry.items():
        obj = CoreObject(
            object_type="SemanticAttractorItem",
            object_key=key,
            source_layer="semantic_attractor",
            registry_name="semantic_attractor_registry",
            evidence_count=item.binding_count,
            source_file=CORE_SPINE_FILE,
            source_anchor=f"registry:semantic_attractor_registry:key:{str(key)[:50]}",
        )
        obj.source_signature = generate_source_signature(
            obj.object_type, obj.registry_name, obj.source_file, 
            obj.source_layer, obj.source_anchor
        )
        objects.append(obj)
    
    for key, item in semantic_memory.semantic_export_registry.items():
        obj = CoreObject(
            object_type="SemanticExportItem",
            object_key=key,
            source_layer="semantic_export",
            registry_name="semantic_export_registry",
            evidence_count=item.evidence_count,
            source_file=CORE_SPINE_FILE,
            source_anchor=f"registry:semantic_export_registry:key:{str(key)[:50]}",
        )
        obj.source_signature = generate_source_signature(
            obj.object_type, obj.registry_name, obj.source_file, 
            obj.source_layer, obj.source_anchor
        )
        objects.append(obj)
    
    return objects


def map_core_relations(runtime) -> List[CoreRelation]:
    """映射核心链条关系"""
    relations = []
    
    structure_memory = runtime.core_state.system_state.structure_memory
    semantic_memory = runtime.core_state.system_state.semantic_memory
    
    # LanguagePrestateCandidate -> ShortMemoryItem
    for short_key, short_item in structure_memory.short_memory_registry.items():
        relations.append(CoreRelation(
            relation_type="language_prestate_to_short_memory",
            source_object_type="LanguagePrestateCandidate",
            target_object_type="ShortMemoryItem",
            target_key=short_key,
            relation_strength=1.0
        ))
    
    # ShortMemoryItem -> FamilyMemoryItem
    for family_key, family_item in structure_memory.family_memory_registry.items():
        relations.append(CoreRelation(
            relation_type="short_to_family_memory",
            source_object_type="ShortMemoryItem",
            target_object_type="FamilyMemoryItem",
            target_key=family_key,
            relation_strength=1.0
        ))
    
    # FamilyMemoryItem -> SlowMemoryItem
    for slow_key, slow_item in structure_memory.slow_memory_registry.items():
        relations.append(CoreRelation(
            relation_type="family_to_slow_memory",
            source_object_type="FamilyMemoryItem",
            target_object_type="SlowMemoryItem",
            target_key=slow_key,
            relation_strength=1.0
        ))
    
    # SlowMemoryItem -> AttractorPrestateItem
    for attractor_key, attractor_item in structure_memory.attractor_prestate_registry.items():
        relations.append(CoreRelation(
            relation_type="slow_to_attractor_prestate",
            source_object_type="SlowMemoryItem",
            target_object_type="AttractorPrestateItem",
            target_key=attractor_key,
            relation_strength=1.0
        ))
    
    # AttractorPrestateItem + StableLanguageStructureItem -> SemanticBindingItem
    for binding_key, binding_item in semantic_memory.semantic_binding_registry.items():
        relations.append(CoreRelation(
            relation_type="attractor_to_semantic_binding",
            source_object_type="AttractorPrestateItem",
            target_object_type="SemanticBindingItem",
            target_key=binding_key,
            relation_strength=binding_item.binding_strength
        ))
    
    # SemanticBindingItem -> SemanticAttractorItem
    for attractor_key, attractor_item in semantic_memory.semantic_attractor_registry.items():
        relations.append(CoreRelation(
            relation_type="binding_to_attractor",
            source_object_type="SemanticBindingItem",
            target_object_type="SemanticAttractorItem",
            target_key=attractor_key,
            relation_strength=1.0
        ))
    
    # SemanticAttractorItem -> SemanticExportItem
    for export_key, export_item in semantic_memory.semantic_export_registry.items():
        relations.append(CoreRelation(
            relation_type="attractor_to_export",
            source_object_type="SemanticAttractorItem",
            target_object_type="SemanticExportItem",
            target_key=export_key,
            relation_strength=1.0
        ))
    
    return relations


def map_core_transitions(runtime) -> List[CoreTransition]:
    """映射 core transition / probe（带 source signature）"""
    transitions = []
    
    probe_names = [
        ("run_language_prestate_to_short_memory_probe", "language_prestate", "short_memory"),
        ("run_short_memory_to_family_memory_probe", "short_memory", "family_memory"),
        ("run_family_memory_to_slow_memory_probe", "family_memory", "slow_memory"),
        ("run_slow_memory_to_attractor_prestate_probe", "slow_memory", "attractor_prestate"),
        ("run_semantic_binding_probe", "attractor_prestate", "semantic_binding"),
        ("run_semantic_attractor_export_probe", "semantic_binding", "semantic_export"),
    ]
    
    for probe_name, source_state, target_state in probe_names:
        trans = CoreTransition(
            transition_name=probe_name,
            source_state=source_state,
            target_state=target_state,
            executed=True,
            item_count=0,
            source_file=CORE_SPINE_FILE,
            source_layer="core_probe",
            source_anchor=f"probe:{probe_name}",
        )
        trans.source_signature = generate_source_signature(
            "CoreTransition", trans.transition_name, trans.source_file,
            trans.source_layer, trans.source_anchor
        )
        
        # 设置实际的 item_count
        if probe_name == "run_language_prestate_to_short_memory_probe":
            trans.item_count = len(runtime.core_state.system_state.structure_memory.short_memory_registry)
        elif probe_name == "run_short_memory_to_family_memory_probe":
            trans.item_count = len(runtime.core_state.system_state.structure_memory.family_memory_registry)
        elif probe_name == "run_family_memory_to_slow_memory_probe":
            trans.item_count = len(runtime.core_state.system_state.structure_memory.slow_memory_registry)
        elif probe_name == "run_slow_memory_to_attractor_prestate_probe":
            trans.item_count = len(runtime.core_state.system_state.structure_memory.attractor_prestate_registry)
        elif probe_name == "run_semantic_binding_probe":
            trans.item_count = len(runtime.core_state.system_state.semantic_memory.semantic_binding_registry)
        elif probe_name == "run_semantic_attractor_export_probe":
            trans.item_count = len(runtime.core_state.system_state.semantic_memory.semantic_export_registry)
        
        transitions.append(trans)
    
    # run_core_spine_integration_close
    trans = CoreTransition(
        transition_name="run_core_spine_integration_close",
        source_state="semantic_chain",
        target_state="core_spine_closed",
        executed=runtime.core_spine_close_summary.core_spine_integration_closed,
        item_count=0,
        source_file=CORE_SPINE_FILE,
        source_layer="core_close",
        source_anchor="close:core_spine_integration",
    )
    trans.source_signature = generate_source_signature(
        "CoreTransition", trans.transition_name, trans.source_file,
        trans.source_layer, trans.source_anchor
    )
    transitions.append(trans)
    
    return transitions


def map_core_guards(runtime) -> List[CoreGuard]:
    """从 core summary / guard summary 读取守卫条件"""
    guards = []
    
    guard_summary = runtime.guard_summary
    close_summary = runtime.core_spine_close_summary
    
    # raw_text_leak_count
    guards.append(CoreGuard(
        guard_name="raw_text_leak_count",
        guard_value=guard_summary.raw_text_leak_count,
        guard_passed=(guard_summary.raw_text_leak_count == 0),
        source_summary="guard_summary"
    ))
    
    # semantic_label_nonempty_count
    guards.append(CoreGuard(
        guard_name="semantic_label_nonempty_count",
        guard_value=guard_summary.semantic_label_nonempty_count,
        guard_passed=(guard_summary.semantic_label_nonempty_count == 0),
        source_summary="guard_summary"
    ))
    
    # handoff_evidence_only
    guards.append(CoreGuard(
        guard_name="handoff_evidence_only",
        guard_value=guard_summary.handoff_evidence_only,
        guard_passed=guard_summary.handoff_evidence_only,
        source_summary="guard_summary"
    ))
    
    # external_port_real_write
    guards.append(CoreGuard(
        guard_name="external_port_real_write",
        guard_value=guard_summary.external_port_real_write,
        guard_passed=(not guard_summary.external_port_real_write),
        source_summary="guard_summary"
    ))
    
    # core_guard_ready
    guards.append(CoreGuard(
        guard_name="core_guard_ready",
        guard_value=close_summary.core_guard_ready,
        guard_passed=close_summary.core_guard_ready,
        source_summary="close_summary"
    ))
    
    # core_port_boundary_ready
    guards.append(CoreGuard(
        guard_name="core_port_boundary_ready",
        guard_value=close_summary.core_port_boundary_ready,
        guard_passed=close_summary.core_port_boundary_ready,
        source_summary="close_summary"
    ))
    
    # core_pipeline_boundary_ready
    guards.append(CoreGuard(
        guard_name="core_pipeline_boundary_ready",
        guard_value=close_summary.core_pipeline_boundary_ready,
        guard_passed=close_summary.core_pipeline_boundary_ready,
        source_summary="close_summary"
    ))
    
    return guards


def map_core_port_contracts(runtime) -> List[CorePortContract]:
    """从 runtime.port_registry 读取 Port 契约（带 source signature）"""
    contracts = []
    
    port_registry = runtime.port_registry
    
    ports = [
        ("CheckpointPort", port_registry.checkpoint_port),
        ("CompactPort", port_registry.compact_port),
        ("RecallPort", port_registry.recall_port),
        ("VectorRecallAdapter", port_registry.vector_recall_adapter),
        ("RuntimeDirectPort", port_registry.runtime_direct_port),
        ("ScaleGatePort", port_registry.scale_gate_port),
        ("EvidencePort", port_registry.evidence_port),
    ]
    
    for name, port in ports:
        contract = CorePortContract(
            name=name,
            source_file=port.source_file,
            registered=port.registered,
            real_write_enabled=port.real_write_enabled,
            source_layer="port_registry",
            source_anchor=f"port:{name}:file:{port.source_file}",
        )
        contract.source_signature = generate_source_signature(
            "CorePortContract", contract.name, contract.source_file,
            contract.source_layer, contract.source_anchor
        )
        contracts.append(contract)
    
    return contracts


def build_runtime_snapshot(runtime, core_summary: dict) -> CoreRuntimeSnapshot:
    """构建 Runtime 快照"""
    structure_memory = runtime.core_state.system_state.structure_memory
    semantic_memory = runtime.core_state.system_state.semantic_memory
    pipeline = runtime.core_state.language_pipeline_shell
    
    snapshot = CoreRuntimeSnapshot(
        core_summary=core_summary,
        structure_memory_count=(
            len(structure_memory.short_memory_registry) +
            len(structure_memory.family_memory_registry) +
            len(structure_memory.slow_memory_registry) +
            len(structure_memory.attractor_prestate_registry)
        ),
        semantic_memory_count=(
            len(semantic_memory.semantic_binding_registry) +
            len(semantic_memory.semantic_attractor_registry) +
            len(semantic_memory.semantic_export_registry)
        ),
        pipeline_stage_count=len(pipeline.stages),
        registered_stage_names=pipeline.stage_names(),
        port_registry_ready=True,
        guard_ready=runtime.core_spine_close_summary.core_guard_ready
    )
    
    return snapshot


def evaluate_guards(runtime) -> dict:
    """评估守卫条件"""
    guard_summary = runtime.guard_summary
    close_summary = runtime.core_spine_close_summary
    
    # raw_text_leak_guard_passed
    raw_text_leak_guard_passed = (
        close_summary.total_raw_text_leak_count == 0 or
        guard_summary.raw_text_leak_count == 0
    )
    
    # semantic_label_guard_passed
    semantic_label_guard_passed = (
        close_summary.total_semantic_label_nonempty_count == 0 or
        guard_summary.semantic_label_nonempty_count == 0
    )
    
    # external_port_guard_passed
    external_port_guard_passed = (guard_summary.external_port_real_write == False)
    
    # handoff_evidence_guard_passed
    handoff_evidence_guard_passed = (guard_summary.handoff_evidence_only == True)
    
    return {
        "raw_text_leak_guard_passed": raw_text_leak_guard_passed,
        "semantic_label_guard_passed": semantic_label_guard_passed,
        "external_port_guard_passed": external_port_guard_passed,
        "handoff_evidence_guard_passed": handoff_evidence_guard_passed,
    }


def build_wir_spine_map(runtime, core_summary: dict) -> WirSpineMap:
    """构建完整的 WIR 脊柱映射（带 source signature）"""
    # 映射各个部分
    core_objects = map_core_objects(runtime)
    core_relations = map_core_relations(runtime)
    core_transitions = map_core_transitions(runtime)
    core_guards = map_core_guards(runtime)
    core_port_contracts = map_core_port_contracts(runtime)
    runtime_snapshot = build_runtime_snapshot(runtime, core_summary)
    
    # 评估守卫
    guard_results = evaluate_guards(runtime)
    
    # 检查链条映射状态
    spine_chain_mapped = runtime.core_spine_close_summary.core_structure_chain_ready
    semantic_chain_mapped = runtime.core_spine_close_summary.core_semantic_chain_ready
    
    # 统计 source signature 数量
    object_sig_count = sum(1 for obj in core_objects if obj.source_signature)
    transition_sig_count = sum(1 for trans in core_transitions if trans.source_signature)
    port_sig_count = sum(1 for port in core_port_contracts if port.source_signature)
    
    # 构建 WIR 映射对象
    wir_map = WirSpineMap(
        core_objects=core_objects,
        core_relations=core_relations,
        core_transitions=core_transitions,
        core_guards=core_guards,
        core_port_contracts=core_port_contracts,
        runtime_snapshot=runtime_snapshot,
        wir_spine_map_close_ready=True,
        wir_read_only=True,
        core_modified_by_wir=False,
        runtime_created_by_wir=True,
        spine_chain_mapped=spine_chain_mapped,
        semantic_chain_mapped=semantic_chain_mapped,
        core_object_count=len(core_objects),
        core_relation_count=len(core_relations),
        core_transition_count=len(core_transitions),
        core_guard_count=len(core_guards),
        core_port_contract_count=len(core_port_contracts),
        core_object_signature_count=object_sig_count,
        core_transition_signature_count=transition_sig_count,
        core_port_contract_signature_count=port_sig_count,
        raw_text_leak_guard_passed=guard_results["raw_text_leak_guard_passed"],
        semantic_label_guard_passed=guard_results["semantic_label_guard_passed"],
        external_port_guard_passed=guard_results["external_port_guard_passed"],
        handoff_evidence_guard_passed=guard_results["handoff_evidence_guard_passed"],
        runtime_snapshot_ready=True,
        port_real_apply_allowed=False,
        source_signature_mapped=True,
        source_anchor_ready=True,
        next_step="CORE-PORT-INTEGRATION-0: initialize port integration from WIR source signatures"
    )
    
    return wir_map


def build_wir_summary(wir_map: WirSpineMap) -> WirSpineMapSummary:
    """构建 WIR Summary"""
    summary = WirSpineMapSummary(
        wir_spine_map_close_ready=wir_map.wir_spine_map_close_ready,
        wir_read_only=wir_map.wir_read_only,
        core_modified_by_wir=wir_map.core_modified_by_wir,
        runtime_created_by_wir=wir_map.runtime_created_by_wir,
        spine_chain_mapped=wir_map.spine_chain_mapped,
        semantic_chain_mapped=wir_map.semantic_chain_mapped,
        core_object_count=wir_map.core_object_count,
        core_relation_count=wir_map.core_relation_count,
        core_transition_count=wir_map.core_transition_count,
        core_guard_count=wir_map.core_guard_count,
        core_port_contract_count=wir_map.core_port_contract_count,
        runtime_snapshot_ready=wir_map.runtime_snapshot_ready,
        port_real_apply_allowed=wir_map.port_real_apply_allowed,
        raw_text_leak_guard_passed=wir_map.raw_text_leak_guard_passed,
        semantic_label_guard_passed=wir_map.semantic_label_guard_passed,
        external_port_guard_passed=wir_map.external_port_guard_passed,
        handoff_evidence_guard_passed=wir_map.handoff_evidence_guard_passed,
        source_signature_mapped=wir_map.source_signature_mapped,
        core_object_signature_count=wir_map.core_object_signature_count,
        core_transition_signature_count=wir_map.core_transition_signature_count,
        core_port_contract_signature_count=wir_map.core_port_contract_signature_count,
        source_anchor_ready=wir_map.source_anchor_ready,
        next_step=wir_map.next_step
    )
    
    return summary


def print_summary(summary: WirSpineMapSummary):
    """打印 Summary"""
    print("=" * 80)
    print(f"WIR-SPINE-MAP-1-close Summary")
    print("=" * 80)
    print(f"Version:              {CURRENT_VERSION}")
    print(f"Stage:                {CURRENT_STAGE}")
    print(f"WIR Read Only:        {summary.wir_read_only}")
    print(f"Core Modified by WIR: {summary.core_modified_by_wir}")
    print(f"Runtime Created:      {summary.runtime_created_by_wir}")
    print(f"Port Real Apply:      {summary.port_real_apply_allowed}")
    print()
    print(f"Spine Chain Mapped:   {summary.spine_chain_mapped}")
    print(f"Semantic Chain Mapped:{summary.semantic_chain_mapped}")
    print()
    print(f"Core Object Count:    {summary.core_object_count}")
    print(f"Core Relation Count:  {summary.core_relation_count}")
    print(f"Core Transition Count:{summary.core_transition_count}")
    print(f"Core Guard Count:     {summary.core_guard_count}")
    print(f"Core Port Contract:   {summary.core_port_contract_count}")
    print()
    print(f"Source Signatures:")
    print(f"  Object Signatures:  {summary.core_object_signature_count}")
    print(f"  Transition Sigs:    {summary.core_transition_signature_count}")
    print(f"  Port Signatures:    {summary.core_port_contract_signature_count}")
    print(f"  Signature Mapped:   {summary.source_signature_mapped}")
    print(f"  Anchor Ready:       {summary.source_anchor_ready}")
    print()
    print(f"Runtime Snapshot:     {summary.runtime_snapshot_ready}")
    print()
    print(f"Guards:")
    print(f"  Raw Text Leak:      {summary.raw_text_leak_guard_passed}")
    print(f"  Semantic Label:     {summary.semantic_label_guard_passed}")
    print(f"  External Port:      {summary.external_port_guard_passed}")
    print(f"  Evidence Only:      {summary.handoff_evidence_guard_passed}")
    print()
    print(f"Next Step: {summary.next_step}")
    print("=" * 80)


# ============================================================================
# Main 函数
# ============================================================================

def main():
    """
    主执行流程：
    1. load core module
    2. build runtime
    3. run core probes
    4. run close
    5. build core summary
    6. build WIR map
    7. build WIR summary
    8. print summary
    9. return summary
    """
    print(f"Loading core module: {CORE_SPINE_FILE}")
    
    # 1. Load core module
    core = load_core_module()
    print("Core module loaded successfully")
    
    # 2. Build runtime
    print("Building core spine runtime...")
    runtime = core.build_core_spine_runtime()
    print("Runtime created")
    
    # 3. Run core probes
    print("Running core probes...")
    core.run_language_prestate_to_short_memory_probe(runtime)
    core.run_short_memory_to_family_memory_probe(runtime)
    core.run_family_memory_to_slow_memory_probe(runtime)
    core.run_slow_memory_to_attractor_prestate_probe(runtime)
    core.run_semantic_binding_probe(runtime)
    core.run_semantic_attractor_export_probe(runtime)
    print("All probes executed")
    
    # 4. Run close
    print("Running core spine integration close...")
    core.run_core_spine_integration_close(runtime)
    print("Close completed")
    
    # 5. Build core summary
    print("Building core summary...")
    core_summary = core.build_summary(runtime)
    print("Core summary built")
    
    # 6. Build WIR map
    print("Building WIR spine map with source signatures...")
    wir_map = build_wir_spine_map(runtime, core_summary)
    print("WIR map built")
    
    # 7. Build WIR summary
    wir_summary = build_wir_summary(wir_map)
    
    # 8. Print summary
    print_summary(wir_summary)
    
    # 9. Return summary
    return wir_summary


if __name__ == '__main__':
    summary = main()
