#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONTROLLED-CORPUS-GENERATOR-12.0

受控语料生成器。
用于第 12 轮 CONTROLLED-SCALE-GATE / CORPUS-REENTRY。

定位：
- 独立外部语料发生器，不属于微澜本体主链。
- 生成 source-backed、可分片、可追踪、可复现的 JSONL records。
- 用受控差异场压测微澜的 record / shard / compact / recall / dynamics / semantic / checkpoint 链条。
- 不写入微澜核心记忆，不读取微澜主文件，不依赖数据库。
"""

import argparse
import hashlib
import json
import random
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional


CURRENT_VERSION = "CONTROLLED-CORPUS-GENERATOR-12.0.2"
CURRENT_STAGE = "controlled_corpus_generator_manifest_summary_fix"
CURRENT_STAGE_CN = "受控语料生成器清单与摘要口径修正"
SCHEMA_VERSION = "weilan_controlled_corpus_v1"

DEFAULT_LANGUAGE_MIX = {
    "zh": 0.70,
    "en": 0.20,
    "mixed": 0.10,
}

DEFAULT_DUPLICATE_POLICY = {
    "exact_duplicate_ratio": 0.02,
    "near_duplicate_ratio": 0.12,
    "bridge_duplicate_ratio": 0.12
}

ZH_CORE_TERMS = [
    "总存在量", "差异", "竞争", "疲劳", "反作用",
    "崩溃", "重组", "吸引子", "语义边界",
    "反馈轻偏置", "检查点", "恢复", "召回",
    "运行层", "结构痕迹", "感知帧", "显化",
    "正文源", "血缘", "签名"
]

TRANSLATION_BRIDGE_TERMS = [
    ["collapse", "崩溃"],
    ["regroup", "重组"],
    ["feedback", "反馈"],
    ["attractor", "吸引子"],
    ["runtime", "运行层"],
    ["checkpoint", "检查点"],
    ["resume", "恢复"],
    ["recall", "召回"],
    ["source-backed", "正文源支撑"],
    ["lineage", "血缘"],
    ["signature", "签名"]
]

SCENE_VARIANTS = [
    "在封闭的实验室环境中", "在繁忙的城市中心", "在安静的乡村田野", 
    "在深海探测任务中", "在高频交易大厅里", "在偏远的气象站"
]
ACTOR_VARIANTS = [
    "一个自主代理", "一组传感器网络", "一名经验丰富的工程师", 
    "一套遗留系统", "一个新手操作员", "一个分布式集群"
]
PROCESS_VARIANTS = [
    "经过多次迭代后", "在突发负载下", "通过渐进式优化", 
    "在冷启动阶段", "当边界条件被触发时", "在资源受限的情况下"
]
TIME_VARIANTS = [
    "在长周期运行中", "在毫秒级响应窗口内", "在季节性波动期间", 
    "在系统生命周期末期", "在初始化后的首个周期", "在维护窗口期"
]
CONTRAST_VARIANTS = [
    "与理想模型相比", "与上一代架构不同", "与传统方法相反", 
    "在极端情况下", "在常规操作中", "在压力测试中"
]
RISK_VARIANTS = [
    "存在隐性疲劳积累的风险", "可能导致语义边界模糊", "可能引发连锁崩溃", 
    "会削弱系统的多样性", "可能产生虚假的桥接关联", "会降低召回的精确度"
]
OUTCOME_VARIANTS = [
    "最终实现了结构的重组", "导致了暂时的性能下降", "触发了保护性熔断", 
    "形成了新的稳定吸引子", "暴露了深层的逻辑冲突", "恢复了系统的平衡态"
]


DEFAULT_DOMAIN_MIX = {
    "core_logic": 0.15,
    "neutral_world": 0.35,
    "near_duplicate": 0.15,
    "ambiguous_bridge": 0.15,
    "noisy_surface": 0.10,
    "task_seed": 0.10,
}

DOMAIN_PROFILES = {
    "core_logic": {
        "topics": [
            "total_existence_conservation",
            "difference_competition",
            "fatigue_counterforce",
            "collapse_regroup",
            "semantic_attractor_boundary",
            "feedback_light_bias",
            "checkpoint_resume_identity",
            "readonly_self_observation",
        ],
        "pressure_tags": [
            "core_logic_reinforcement",
            "collapse_concept_repetition",
            "holder_monopoly_probe",
            "feedback_boundary_probe",
        ],
        "base_quality": 0.92,
        "base_difficulty": 0.55,
        "base_ambiguity": 0.12,
        "base_noise": 0.01,
    },
    "neutral_world": {
        "topics": [
            "ecology_system_balance",
            "city_transport_flow",
            "market_supply_demand",
            "hospital_pharmacy_workflow",
            "weather_cycle_observation",
            "software_project_process",
            "education_memory_practice",
            "water_tank_ecosystem",
            "robot_following_task",
            "bank_liquidity_risk",
        ],
        "pressure_tags": [
            "world_knowledge_grounding",
            "domain_diversity_probe",
            "long_tail_topic_probe",
        ],
        "base_quality": 0.88,
        "base_difficulty": 0.48,
        "base_ambiguity": 0.18,
        "base_noise": 0.02,
    },
    "near_duplicate": {
        "topics": [
            "same_meaning_multiple_forms",
            "paragraph_order_variant",
            "synonym_rewrite_cluster",
            "stable_concept_surface_variation",
            "minor_detail_change",
        ],
        "pressure_tags": [
            "semantic_near_duplicate",
            "overfine_probe",
            "recall_similarity_probe",
        ],
        "base_quality": 0.86,
        "base_difficulty": 0.42,
        "base_ambiguity": 0.20,
        "base_noise": 0.03,
    },
    "ambiguous_bridge": {
        "topics": [
            "field_attractor_bridge",
            "bank_river_bank_ambiguity",
            "cell_biology_prison_cell",
            "charge_electric_legal_charge",
            "model_physical_ai_model",
            "memory_human_computer_memory",
            "collapse_structure_failure_event",
        ],
        "pressure_tags": [
            "semantic_overmerge_probe",
            "cross_domain_bridge_probe",
            "ambiguous_token_probe",
            "boundary_conflict_probe",
        ],
        "base_quality": 0.84,
        "base_difficulty": 0.62,
        "base_ambiguity": 0.56,
        "base_noise": 0.03,
    },
    "noisy_surface": {
        "topics": [
            "misspelling_tolerance",
            "punctuation_noise",
            "colloquial_fragment",
            "format_disturbance",
            "partial_field_recovery",
        ],
        "pressure_tags": [
            "source_normalization_probe",
            "noise_tolerance_probe",
            "preview_token_fallback_probe",
            "recall_drift_probe",
        ],
        "base_quality": 0.72,
        "base_difficulty": 0.50,
        "base_ambiguity": 0.28,
        "base_noise": 0.28,
    },
    "task_seed": {
        "topics": [
            "summary_task_seed",
            "question_answer_task_seed",
            "comparison_task_seed",
            "reasoning_task_seed",
            "long_memory_recall_task_seed",
            "instruction_response_boundary",
        ],
        "pressure_tags": [
            "task_adaptation_seed",
            "controlled_renderer_input_probe",
            "semantic_export_probe",
            "output_boundary_probe",
        ],
        "base_quality": 0.90,
        "base_difficulty": 0.58,
        "base_ambiguity": 0.22,
        "base_noise": 0.02,
    },
}


def stable_json_dumps(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def short_signature(data: Any, length: int = 16) -> str:
    payload = stable_json_dumps(data)
    return hashlib.md5(payload.encode("utf-8")).hexdigest()[:length]


def normalize_mix(mix: Dict[str, float]) -> Dict[str, float]:
    filtered = {k: max(0.0, float(v)) for k, v in mix.items() if k in DOMAIN_PROFILES}
    total = sum(filtered.values())
    if total <= 0:
        return dict(DEFAULT_DOMAIN_MIX)
    return {k: v / total for k, v in filtered.items()}


def normalize_language_mix(mix: Dict[str, float]) -> Dict[str, float]:
    allowed = {"zh", "en", "mixed"}
    filtered = {k: max(0.0, float(v)) for k, v in mix.items() if k in allowed}
    total = sum(filtered.values())
    if total <= 0:
        return dict(DEFAULT_LANGUAGE_MIX)
    return {k: v / total for k, v in filtered.items()}


def weighted_choice(rng: random.Random, weights: Dict[str, float]) -> str:
    items = list(weights.items())
    r = rng.random()
    acc = 0.0
    for key, weight in items:
        acc += weight
        if r <= acc:
            return key
    return items[-1][0]


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def simple_tokens(text: str, max_tokens: int = 80) -> List[str]:
    words = re.findall(r"[A-Za-z0-9_\u4e00-\u9fff]+", text.lower())
    stop = {
        "the", "a", "an", "and", "or", "of", "to", "in", "for", "with", "is",
        "are", "be", "as", "by", "on", "that", "this", "it", "from", "into",
        "when", "then", "will", "can", "not", "but", "if", "at", "its",
    }
    seen = set()
    out = []
    for word in words:
        if word in stop:
            continue
        if word not in seen:
            seen.add(word)
            out.append(word)
        if len(out) >= max_tokens:
            break
    return out


def split_sentences(text: str) -> List[str]:
    pieces = re.split(r"(?<=[.!?。！？])\s+", text.strip())
    return [p.strip() for p in pieces if p.strip()]


def chunk_paragraphs(sentences: List[str], rng: random.Random) -> List[str]:
    if not sentences:
        return []
    paragraphs = []
    i = 0
    while i < len(sentences):
        width = rng.choice([2, 3, 3, 4])
        part = sentences[i:i + width]
        paragraphs.append(" ".join(part))
        i += width
    return paragraphs


def maybe_noise(text: str, rng: random.Random, noise_score: float) -> str:
    if noise_score <= 0.02:
        return text

    replacements = {
        "structure": "struture",
        "semantic": "semntic",
        "competition": "competiton",
        "feedback": "feedbak",
        "memory": "memry",
        "signal": "sigal",
        "record": "recrod",
    }

    noisy = text
    for source, target in replacements.items():
        if rng.random() < noise_score * 0.35 and source in noisy:
            noisy = noisy.replace(source, target, 1)

    chars = list(noisy)
    operations = max(1, int(len(chars) * noise_score * 0.015))
    for _ in range(operations):
        if not chars:
            break
        idx = rng.randrange(len(chars))
        op = rng.choice(["drop", "dup", "punct", "space"])
        if op == "drop" and chars[idx].isalnum():
            chars.pop(idx)
        elif op == "dup":
            chars.insert(idx, chars[idx])
        elif op == "punct":
            chars.insert(idx, rng.choice([",", ";", "...", " / "]))
        elif op == "space":
            chars.insert(idx, " ")
    return "".join(chars)


def build_core_logic_sentences(topic: str, rng: random.Random) -> List[str]:
    subject = rng.choice([
        "A stable structure", "A memory unit", "A semantic candidate", "A runtime field",
        "A feedback signal", "A collapse event", "A recall path",
    ])

    topic_templates = {
        "total_existence_conservation": [
            "{subject} can change its visible form, but its carried quantity remains traceable through lineage and signature.",
            "When records are split into shards, total existence is preserved by source references rather than by copying raw text everywhere.",
            "The field is allowed to redistribute support, but the generator keeps a measurable quantity for each record.",
        ],
        "difference_competition": [
            "{subject} becomes meaningful only when it differs from nearby alternatives.",
            "Competition is not a decoration; it is the mechanism that lets one structural tendency become visible against another.",
            "Two candidates may share surface tokens, yet their pressure tags force a measurable difference.",
        ],
        "fatigue_counterforce": [
            "{subject} accumulates fatigue when the same pattern dominates too long.",
            "Counterforce prevents a single holder from monopolizing the field when diversity is still present.",
            "Fatigue does not erase the dominant structure; it limits unchecked repetition.",
        ],
        "collapse_regroup": [
            "{subject} can collapse when dominance and fatigue cross the trigger boundary.",
            "After collapse, regrouping should restore diversity without letting the old holder rewrite the field.",
            "A forced stress event should be visible as shadow pressure, not as a core memory modification.",
        ],
        "semantic_attractor_boundary": [
            "{subject} joins a semantic attractor only when the boundary is supported by source-backed evidence.",
            "A weak boundary causes overmerge, while an overly tight boundary causes overfine fragmentation.",
            "The attractor must remain explainable through record identity, source text reference, and pressure tags.",
        ],
        "feedback_light_bias": [
            "{subject} may receive a light feedback bias, but the bias cannot choose the holder directly.",
            "Feedback can change readiness and expansion pressure without modifying semantic memory.",
            "A safe feedback path is visible, bounded, and unable to trigger collapse on its own.",
        ],
        "checkpoint_resume_identity": [
            "{subject} remains stable across checkpoint and resume only when signatures and counts match.",
            "A resume path must reproduce the same source snapshot rather than invent a new interpretation.",
            "Mismatch reports are useful only when they point back to exact artifacts.",
        ],
        "readonly_self_observation": [
            "{subject} can observe its own state without changing thresholds or memory.",
            "Self-observation becomes unsafe when a readout silently becomes self-modulation.",
            "A read-only frame should report risk, guard state, and boundary status without adjusting parameters.",
        ],
    }

    base = topic_templates.get(topic, topic_templates["difference_competition"])
    selected = rng.sample(base, k=min(len(base), rng.choice([2, 3])))
    return [s.format(subject=subject) for s in selected]


def build_neutral_world_sentences(topic: str, rng: random.Random) -> List[str]:
    templates = {
        "ecology_system_balance": [
            "A pond ecosystem changes when plants, fish, light, and nutrients compete for limited space.",
            "If one species dominates too long, the system may lose diversity and become fragile.",
            "Recovery depends on hidden reserves, slow regrowth, and new openings in the environment.",
        ],
        "city_transport_flow": [
            "A city transport network routes people through buses, roads, rail lines, and walking paths.",
            "Congestion appears when too many flows converge on the same narrow point.",
            "A resilient schedule keeps alternative routes available before a blockage happens.",
        ],
        "market_supply_demand": [
            "A market balances supply, demand, inventory, expectations, and credit conditions.",
            "When one signal becomes too dominant, prices may hide weaker stresses in the system.",
            "A shock can reveal which structures were stable and which were only temporarily supported.",
        ],
        "hospital_pharmacy_workflow": [
            "A hospital pharmacy workflow receives prescriptions, checks inventory, prepares medicine, and records distribution.",
            "Errors are reduced when source records, batch identity, and review steps remain traceable.",
            "The system must handle routine cases without losing the ability to detect rare exceptions.",
        ],
        "weather_cycle_observation": [
            "Weather cycles show repeated patterns without becoming identical from day to day.",
            "A forecast depends on pressure, moisture, wind, and historical observations.",
            "Small disturbances can accumulate until a visible transition appears.",
        ],
        "software_project_process": [
            "A software project moves through design, implementation, testing, refactoring, and release.",
            "Good architecture keeps temporary scaffolding from becoming permanent control logic.",
            "A checkpoint helps the team resume work without replaying every historical detail.",
        ],
        "education_memory_practice": [
            "Learning improves when examples repeat with variation rather than appearing in one fixed form.",
            "A student may remember the structure of a problem even when the surface wording changes.",
            "Too much repetition can create confidence without true transfer.",
        ],
        "water_tank_ecosystem": [
            "A planted water tank needs substrate, light, nutrients, circulation, and balanced animal load.",
            "Clear water does not always mean the internal system is stable.",
            "A small design change can alter the competition between plants and algae.",
        ],
        "robot_following_task": [
            "A following robot must detect the user, estimate distance, avoid obstacles, and recover from temporary loss.",
            "The command layer should not override safety boundaries.",
            "A robust behavior loop separates perception, decision, motion, and feedback.",
        ],
        "bank_liquidity_risk": [
            "A bank liquidity problem can spread when confidence, asset quality, funding pressure, and local debt interact.",
            "Risk maps are useful when they show links between institutions instead of isolated labels.",
            "A hidden maturity mismatch may stay quiet until withdrawals or refinancing pressure rise.",
        ],
    }

    selected = templates.get(topic, templates["software_project_process"])
    return rng.sample(selected, k=min(len(selected), rng.choice([2, 3])))


def build_near_duplicate_sentences(rng: random.Random) -> List[str]:
    base_meanings = [
        (
            "A source-backed record should keep its text reference, lineage, and signature across every transformation.",
            [
                "Every transformation should preserve the record's text reference, lineage, and signature.",
                "If a record is source-backed, its reference, lineage, and signature must stay traceable.",
                "The same record can move through several stages while keeping its source reference stable.",
            ],
        ),
        (
            "Semantic similarity should merge stable meaning without erasing important differences.",
            [
                "Stable meaning can be grouped, but meaningful differences should remain visible.",
                "A semantic merge is safe only when it preserves the differences that matter.",
                "Similarity is useful when it reduces noise without flattening distinct structures.",
            ],
        ),
        (
            "A recall index should find related items without turning every shared token into the same cluster.",
            [
                "The recall path should connect related items while resisting token-only overmerge.",
                "Shared words can help retrieval, but they should not erase topic boundaries.",
                "A useful recall index balances hit rate with boundary preservation.",
            ],
        ),
    ]

    root, variants = rng.choice(base_meanings)
    return [root] + rng.sample(variants, k=min(2, len(variants)))


def build_ambiguous_bridge_sentences(topic: str) -> List[str]:
    pairs = {
        "bank_river_bank_ambiguity": (
            "The bank can hold deposits, but the river bank can also hold back water.",
            "A shared word should not force the financial structure and the landscape structure into one attractor.",
        ),
        "cell_biology_prison_cell": (
            "A cell may divide in biology, while a prison cell restricts movement.",
            "The token is shared, but the source context should keep the semantic boundary visible.",
        ),
        "charge_electric_legal_charge": (
            "A charge can describe stored electricity or an accusation in a legal process.",
            "A semantic bridge may connect the forms, but the attractor should not collapse them into one meaning.",
        ),
        "model_physical_ai_model": (
            "A model can be a physical prototype, a statistical system, or an abstract explanation.",
            "A controlled corpus should make the shared term compete across domains.",
        ),
        "memory_human_computer_memory": (
            "Human memory changes with attention and emotion, while computer memory changes with addressable storage.",
            "The analogy is useful only when the differences remain traceable.",
        ),
        "collapse_structure_failure_event": (
            "A collapse can be a structural failure, a semantic reset, or a market panic.",
            "The same surface term should produce bridge pressure without uncontrolled overmerge.",
        ),
        "field_attractor_bridge": (
            "A field may describe land, physics, software data, or a competitive state space.",
            "The attractor must learn which bridge is structural and which bridge is only surface-level.",
        ),
    }

    selected = pairs.get(topic, pairs["field_attractor_bridge"])
    return [selected[0], selected[1], "This record is designed to test whether shared language creates false semantic unity."]


def build_noisy_surface_sentences() -> List[str]:
    return [
        "The record keeps a source text reference even when punctuation is uneven.",
        "A noisy surface should not force the pipeline back to structural fallback.",
        "Recall should tolerate small spelling and spacing disturbances without losing lineage.",
    ]


def build_task_seed_sentences(topic: str, rng: random.Random) -> List[str]:
    templates = {
        "summary_task_seed": [
            "Task shell: summarize the main structural change in the following record.",
            "A valid summary should refer to source-backed evidence rather than inventing a new holder.",
            "The output layer should compress meaning without replacing semantic selection.",
        ],
        "question_answer_task_seed": [
            "Task shell: answer a question using the record context and cite the relevant source reference.",
            "A safe answer should use retrieved structure and avoid direct memory rewriting.",
            "If the context is insufficient, the task layer should expose uncertainty.",
        ],
        "comparison_task_seed": [
            "Task shell: compare two candidates that share tokens but differ in domain pressure.",
            "The comparison should preserve both similarity and difference.",
            "This prepares the later task layer without letting it override the attractor boundary.",
        ],
        "reasoning_task_seed": [
            "Task shell: reason through a transition from competition to collapse and regroup.",
            "The reasoning path should track pressure, fatigue, trigger, and recovery.",
            "The task output is only a controlled rendering of structural evidence.",
        ],
        "long_memory_recall_task_seed": [
            "Task shell: retrieve an older record that shares lineage with the current input.",
            "Long-memory recall should connect records through stable source references.",
            "A useful recall result keeps distance and similarity visible at the same time.",
        ],
        "instruction_response_boundary": [
            "Task shell: follow the instruction while preserving the runtime boundary.",
            "The response layer should not become a hidden controller.",
            "Renderer behavior must stay downstream of semantic export.",
        ],
    }
    selected = templates.get(topic, templates["summary_task_seed"])
    return rng.sample(selected, k=min(len(selected), 3))


def build_core_logic_sentences_zh(topic: str, rng: random.Random) -> List[str]:
    templates = {
        "total_existence_conservation": [
            "一个结构如果长期占据主导，就会积累疲劳。",
            "疲劳不会直接抹掉结构，而是形成反作用，使新的差异有机会重新竞争。",
            "同一个词可以连接两个领域，但语义边界必须由正文源和上下文共同约束。",
        ],
        "difference_competition": [
            "差异是结构存在的证明，没有差异就没有竞争。",
            "当多个候选者共享表面特征时，压力标签迫使它们展现出可测量的区别。",
            "竞争不是装饰，而是让一种结构倾向在另一种面前显现的机制。",
        ],
        "fatigue_counterforce": [
            "当一个模式主导太久，它就会积累疲劳。",
            "反作用防止单一持有者在多样性尚存时垄断整个场域。",
            "疲劳并不抹除主导结构，它只是限制无节制的重复。",
        ],
        "collapse_regroup": [
            "当主导和疲劳跨越触发边界时，结构可能会崩溃。",
            "崩溃后的重组应该恢复多样性，而不是让旧的持有者重写场域。",
            "强制的压力事件应该作为影子压力可见，而不是作为核心记忆的修改。",
        ],
        "semantic_attractor_boundary": [
            "只有当边界由正文源证据支撑时，一个结构才会加入语义吸引子。",
            "弱边界会导致过度合并，而过紧的边界会导致过度细碎的分裂。",
            "吸引子必须通过记录身份、正文引用和压力标签保持可解释性。",
        ],
        "feedback_light_bias": [
            "输出层只能渲染语义导出，不能替代结构竞争。",
            "反馈可以改变准备度和扩张压力，但不能修改语义记忆。",
            "安全的反馈路径是可见的、有边界的，且无法独自触发崩溃。",
        ],
        "checkpoint_resume_identity": [
            "检查点恢复后，记录数量、签名和血缘应该保持一致。",
            "恢复路径必须重现相同的源快照，而不是发明一个新的解释。",
            "不匹配报告只有在指向确切工件时才有用。",
        ],
        "readonly_self_observation": [
            "一个结构可以观察自己的状态而不改变阈值或记忆。",
            "当读数悄悄变成自我调节时，自我观察就变得不安全。",
            "只读帧应该报告风险、守卫状态和边界状态，而不调整参数。",
        ],
    }
    base = templates.get(topic, templates["difference_competition"])
    selected = rng.sample(base, k=min(len(base), rng.choice([2, 3])))
    return selected


def build_neutral_world_sentences_zh(topic: str, rng: random.Random) -> List[str]:
    templates = {
        "ecology_system_balance": [
            "池塘生态系统在植物、鱼类、光线和养分争夺有限空间时会发生变化。",
            "如果一个物种主导太久，系统可能会失去多样性并变得脆弱。",
            "恢复取决于隐藏的储备、缓慢的再生和环境中的新开口。",
        ],
        "city_transport_flow": [
            "城市交通网络通过公交、道路、铁路和步行路径疏导人流。",
            "当太多流汇聚在同一点时，拥堵就会出现。",
            "有弹性的调度会在阻塞发生前保持替代路线的可用性。",
        ],
        "market_supply_demand": [
            "市场平衡着供给、需求、库存、预期和信贷条件。",
            "当一个信号过于主导时，价格可能会掩盖系统中较弱的压力。",
            "冲击可以揭示哪些结构是稳定的，哪些只是暂时受到支撑。",
        ],
        "software_project_process": [
            "软件项目经历设计、实现、测试、重构和发布。",
            "好的架构能防止临时脚手架变成永久控制逻辑。",
            "检查点帮助团队在不重演每个历史细节的情况下恢复工作。",
        ],
    }
    selected = templates.get(topic, templates["software_project_process"])
    return rng.sample(selected, k=min(len(selected), rng.choice([2, 3])))


def build_near_duplicate_sentences_zh(rng: random.Random) -> List[str]:
    base_meanings = [
        (
            "正文源支撑的记录应该在每次转换中保持其文本引用、血缘和签名。",
            [
                "每次转换都应该保留记录的文本引用、血缘和签名。",
                "如果记录有正文源支撑，其引用、血缘和签名必须保持可追踪。",
                "同一记录可以移动通过几个阶段，同时保持其源引用稳定。",
            ],
        ),
        (
            "语义相似性应该合并稳定的意义，而不抹去重要的差异。",
            [
                "稳定的意义可以被分组，但有意义的差异应该保持可见。",
                "只有当语义合并在保留重要差异时才是安全的。",
                "相似性在减少噪声而不 flattening 独特结构时是有用的。",
            ],
        ),
    ]
    root, variants = rng.choice(base_meanings)
    return [root] + rng.sample(variants, k=min(2, len(variants)))


def build_ambiguous_bridge_sentences_zh(topic: str) -> List[str]:
    pairs = {
        "bank_river_bank_ambiguity": (
            "银行可以持有存款，但河岸也可以阻挡水流。",
            "共享的词不应强迫金融结构和地貌结构进入同一个吸引子。",
        ),
        "cell_biology_prison_cell": (
            "细胞在生物学中可以分裂，而牢房则限制行动。",
            "令牌是共享的，但源上下文应保持语义边界可见。",
        ),
    }
    selected = pairs.get(topic, pairs["bank_river_bank_ambiguity"])
    return [selected[0], selected[1], "此记录旨在测试共享语言是否会产生错误的语义统一。"]


def build_noisy_surface_sentences_zh() -> List[str]:
    return [
        "即使标点符号不均匀，记录也保留源文本引用。",
        "嘈杂的表面不应迫使管道回到结构回退。",
        "召回应该容忍小的拼写和间距干扰而不丢失血缘。",
    ]


def build_task_seed_sentences_zh(topic: str, rng: random.Random) -> List[str]:
    templates = {
        "summary_task_seed": [
            "任务外壳：总结以下记录中的主要结构变化。",
            "有效的总结应参考正文源证据，而不是发明新的持有者。",
            "输出层应压缩意义而不替换语义选择。",
        ],
        "question_answer_task_seed": [
            "任务外壳：使用记录上下文回答问题并引用相关源引用。",
            "安全的答案应使用检索到的结构并避免直接记忆重写。",
            "如果上下文不足，任务层应暴露不确定性。",
        ],
    }
    selected = templates.get(topic, templates["summary_task_seed"])
    return rng.sample(selected, k=min(len(selected), 3))


def build_mixed_bridge_sentences(rng: random.Random) -> List[str]:
    bridge = rng.choice(TRANSLATION_BRIDGE_TERMS)
    en_term, zh_term = bridge
    templates = [
        f"{en_term} / {zh_term} 在动力学中表示结构重置，不等同于普通失败。",
        f"{en_term} / {zh_term} 只能作为 light bias，不能直接选择 holder。",
        f"{en_term} / {zh_term} 应该由 source-backed evidence 支撑，而不是由共享词强行合并。",
    ]
    return rng.sample(templates, k=2)


def build_sentences(domain: str, topic: str, language: str, rng: random.Random) -> List[str]:
    if domain == "core_logic":
        if language == "zh":
            return build_core_logic_sentences_zh(topic, rng)
        if language == "mixed":
            return build_mixed_bridge_sentences(rng)
        return build_core_logic_sentences(topic, rng)
    if domain == "neutral_world":
        if language == "zh":
            return build_neutral_world_sentences_zh(topic, rng)
        if language == "mixed":
            return build_mixed_bridge_sentences(rng)
        return build_neutral_world_sentences(topic, rng)
    if domain == "near_duplicate":
        if language == "zh":
            return build_near_duplicate_sentences_zh(rng)
        return build_near_duplicate_sentences(rng)
    if domain == "ambiguous_bridge":
        if language == "zh":
            return build_ambiguous_bridge_sentences_zh(topic)
        if language == "mixed":
            return build_mixed_bridge_sentences(rng)
        return build_ambiguous_bridge_sentences(topic)
    if domain == "noisy_surface":
        if language == "zh":
            return build_noisy_surface_sentences_zh()
        return build_noisy_surface_sentences()
    if domain == "task_seed":
        if language == "zh":
            return build_task_seed_sentences_zh(topic, rng)
        if language == "mixed":
            return build_mixed_bridge_sentences(rng)
        return build_task_seed_sentences(topic, rng)
    if language == "zh":
        return build_neutral_world_sentences_zh("software_project_process", rng)
    return build_neutral_world_sentences("software_project_process", rng)


def expand_sentences(sentences: List[str], domain: str, topic: str, profile: str) -> List[str]:
    additions = []

    if profile in ("structured_explanation", "long_context"):
        additions.extend([
            f"The domain marker is {domain}, and the topic cluster is {topic}.",
            "The record is intentionally generated with source identity, lineage, and pressure tags.",
            "Later stages should be able to recover this record without relying on structural fallback.",
        ])

    if profile == "long_context":
        additions.extend([
            "The same underlying structure may appear in a short sentence, a procedural explanation, or a narrative example.",
            "The corpus keeps these variants linked through generator seed, template identity, and stable signature.",
            "A healthy semantic layer should compress repeated structure while keeping boundary conflicts visible.",
            "A healthy recall layer should find the related records without letting shared surface terms dominate all retrieval.",
        ])

    if profile == "short_observation":
        return sentences[:2]

    if profile == "task_input_shell":
        additions.extend([
            "This task shell is not a final answer; it is a controlled input for later output adaptation.",
            "The expected behavior is to read semantic export first and render second.",
        ])

    return sentences + additions


def record_length_profile(rng: random.Random) -> str:
    r = rng.random()
    if r < 0.20:
        return "short_observation"
    if r < 0.80:
        return rng.choice(["base", "structured_explanation", "near_duplicate_variant", "cross_domain_bridge"])
    return "long_context"


def choose_generation_profile(domain: str, rng: random.Random) -> str:
    if domain == "near_duplicate":
        return rng.choice(["near_duplicate_variant", "near_duplicate_variant", "base", "structured_explanation"])
    if domain == "ambiguous_bridge":
        return rng.choice(["cross_domain_bridge", "cross_domain_bridge", "structured_explanation", "long_context"])
    if domain == "noisy_surface":
        return rng.choice(["noisy_surface_variant", "base", "short_observation"])
    if domain == "task_seed":
        return rng.choice(["task_input_shell", "structured_explanation", "base"])
    return record_length_profile(rng)


def build_record(index: int, rng: random.Random, domain_mix: Dict[str, float], language_mix: Dict[str, float], duplicate_policy: Dict[str, float], source_id: str, seed: int) -> Dict[str, Any]:
    domain = weighted_choice(rng, domain_mix)
    profile_data = DOMAIN_PROFILES[domain]
    topic = rng.choice(profile_data["topics"])
    generation_profile = choose_generation_profile(domain, rng)
    language = weighted_choice(rng, language_mix)

    # Duplicate policy handling
    r_dup = rng.random()
    if r_dup < duplicate_policy.get("exact_duplicate_ratio", 0.02):
        generation_profile = "exact_duplicate_variant"
    elif r_dup < duplicate_policy.get("exact_duplicate_ratio", 0.02) + duplicate_policy.get("near_duplicate_ratio", 0.12):
        generation_profile = "near_duplicate_variant"
    elif r_dup < duplicate_policy.get("exact_duplicate_ratio", 0.02) + duplicate_policy.get("near_duplicate_ratio", 0.12) + duplicate_policy.get("bridge_duplicate_ratio", 0.12):
        generation_profile = "cross_domain_bridge"

    base_sentences = build_sentences(domain, topic, language, rng)
    
    # Inject local variations to reduce exact duplicates
    scene = rng.choice(SCENE_VARIANTS)
    actor = rng.choice(ACTOR_VARIANTS)
    process = rng.choice(PROCESS_VARIANTS)
    outcome = rng.choice(OUTCOME_VARIANTS)
    
    varied_sentences = []
    for s in base_sentences:
        if language == "zh":
            varied_sentences.append(f"{scene}，{actor}{process}，{s}，{outcome}。")
        else:
            varied_sentences.append(f"In {scene.lower()}, {actor.lower()} {process.lower()}, {s.lower()} {outcome.lower()}.")
            
    sentences = expand_sentences(varied_sentences, domain, topic, generation_profile)

    noise_score = clamp(profile_data["base_noise"] + rng.uniform(-0.01, 0.06))
    text = " ".join(sentences)
    if domain == "noisy_surface" or generation_profile == "noisy_surface_variant":
        text = maybe_noise(text, rng, noise_score)

    sentences = split_sentences(text)
    paragraphs = chunk_paragraphs(sentences, rng)
    tokens = simple_tokens(text)

    pressure_tags = list(profile_data["pressure_tags"])
    if generation_profile == "near_duplicate_variant":
        pressure_tags.append("near_duplicate_probe")
    if generation_profile == "cross_domain_bridge":
        pressure_tags.append("cross_domain_bridge_probe")
    if generation_profile == "long_context":
        pressure_tags.append("long_context_pressure_probe")
    if generation_profile == "noisy_surface_variant":
        pressure_tags.append("source_normalization_probe")
    if generation_profile == "task_input_shell":
        pressure_tags.append("task_seed_probe")

    record_id = f"cc12_{domain}_{index:010d}"
    source_text_ref = f"{source_id}::{record_id}"

    lineage = {
        "generator_version": CURRENT_VERSION,
        "seed": seed,
        "record_index": index,
        "template_domain": domain,
        "template_topic": topic,
        "generation_profile": generation_profile,
        "language": language,
    }

    quality = clamp(profile_data["base_quality"] + rng.uniform(-0.05, 0.04))
    difficulty = clamp(profile_data["base_difficulty"] + rng.uniform(-0.08, 0.12))
    ambiguity = clamp(profile_data["base_ambiguity"] + rng.uniform(-0.06, 0.10))

    # Language specific fields
    script_type = "bilingual" if language == "mixed" else ("simplified_chinese" if language == "zh" else "english")
    tokenization_mode = "mixed_terms" if language == "mixed" else ("controlled_phrase_list" if language == "zh" else "whitespace_tokens")
    
    key_phrases = []
    zh_terms = []
    en_terms = []
    translation_bridge_terms = []

    if language == "zh":
        key_phrases = rng.sample(ZH_CORE_TERMS, k=min(3, len(ZH_CORE_TERMS)))
        zh_terms = rng.sample(ZH_CORE_TERMS, k=min(5, len(ZH_CORE_TERMS)))
    elif language == "en":
        en_terms = [t[0] for t in rng.sample(TRANSLATION_BRIDGE_TERMS, k=min(5, len(TRANSLATION_BRIDGE_TERMS)))]
    else: # mixed
        key_phrases = [f"{t[0]} / {t[1]}" for t in rng.sample(TRANSLATION_BRIDGE_TERMS, k=min(3, len(TRANSLATION_BRIDGE_TERMS)))]
        zh_terms = [t[1] for t in rng.sample(TRANSLATION_BRIDGE_TERMS, k=min(3, len(TRANSLATION_BRIDGE_TERMS)))]
        en_terms = [t[0] for t in rng.sample(TRANSLATION_BRIDGE_TERMS, k=min(3, len(TRANSLATION_BRIDGE_TERMS)))]
        translation_bridge_terms = rng.sample(TRANSLATION_BRIDGE_TERMS, k=min(3, len(TRANSLATION_BRIDGE_TERMS)))

    record = {
        "schema_version": SCHEMA_VERSION,
        "source_id": source_id,
        "record_id": record_id,
        "source_type": "controlled_synthetic",
        "domain": domain,
        "topic_cluster": topic,
        "subtopic": topic,
        "generation_profile": generation_profile,
        "language": language,
        "script_type": script_type,
        "tokenization_mode": tokenization_mode,
        "key_phrases": key_phrases,
        "zh_terms": zh_terms,
        "en_terms": en_terms,
        "translation_bridge_terms": translation_bridge_terms,
        "pressure_tags": sorted(set(pressure_tags)),
        "quality_score": round(quality, 4),
        "difficulty_score": round(difficulty, 4),
        "ambiguity_score": round(ambiguity, 4),
        "noise_score": round(noise_score, 4),
        "text": text,
        "record_text_preview": text[:240],
        "paragraphs": paragraphs,
        "sentences": sentences,
        "tokens": tokens,
        "source_text_ref": source_text_ref,
        "lineage": lineage,
    }

    record["signature"] = short_signature({
        "record_id": record_id,
        "source_text_ref": source_text_ref,
        "text": text,
        "lineage": lineage,
    })

    return record


class ShardWriter:
    def __init__(self, output_dir: Path, shard_size_mb: int):
        self.output_dir = output_dir
        self.shard_size_bytes = int(shard_size_mb * 1024 * 1024)
        self.shard_index = -1
        self.current_file = None
        self.current_path: Optional[Path] = None
        self.current_bytes = 0
        self.current_count = 0
        self.shards: List[Dict[str, Any]] = []

    def _open_next(self):
        self.close_current()
        self.shard_index += 1
        self.current_bytes = 0
        self.current_count = 0
        self.current_path = self.output_dir / f"controlled_records_shard_{self.shard_index:04d}.jsonl"
        self.current_file = self.current_path.open("w", encoding="utf-8")

    def write_record(self, record: Dict[str, Any]):
        if self.current_file is None:
            self._open_next()

        line = json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
        line_bytes = len(line.encode("utf-8"))

        if self.current_bytes > 0 and self.current_bytes + line_bytes > self.shard_size_bytes:
            self._open_next()

        assert self.current_file is not None
        self.current_file.write(line)
        self.current_bytes += line_bytes
        self.current_count += 1

    def close_current(self):
        if self.current_file is not None:
            self.current_file.flush()
            self.current_file.close()
            assert self.current_path is not None
            self.shards.append({
                "shard_index": self.shard_index,
                "path": str(self.current_path),
                "file_name": self.current_path.name,
                "byte_size": self.current_bytes,
                "record_count": self.current_count,
            })
        self.current_file = None
        self.current_path = None

    def close(self):
        self.close_current()


def ratio_map(counter: Counter, total: int) -> Dict[str, float]:
    return {k: round(v / max(total, 1), 6) for k, v in counter.items()}


def write_json(path: Path, data: Dict[str, Any]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def generate_corpus(
    target_size_mb: int,
    shard_size_mb: int,
    output_dir: Path,
    seed: int,
    domain_mix: Dict[str, float],
    language_mix: Dict[str, float],
    duplicate_policy: Dict[str, float],
    source_id: str,
    max_records: Optional[int] = None,
) -> Dict[str, Any]:
    start_time = time.time()
    output_dir.mkdir(parents=True, exist_ok=True)

    rng = random.Random(seed)
    writer = ShardWriter(output_dir, shard_size_mb=shard_size_mb)

    target_bytes = int(target_size_mb * 1024 * 1024)
    total_bytes = 0
    record_count = 0

    domain_counter = Counter()
    topic_counter = Counter()
    pressure_counter = Counter()
    profile_counter = Counter()
    schema_counter = Counter()
    text_hash_counter = Counter()
    language_counter = Counter()
    script_type_counter = Counter()
    tokenization_mode_counter = Counter()
    mixed_bridge_count = 0
    zh_term_count = 0
    en_term_count = 0
    translation_bridge_count = 0

    source_ref_missing_count = 0
    signature_missing_count = 0
    empty_text_count = 0
    max_record_bytes = 0

    while total_bytes < target_bytes:
        if max_records is not None and record_count >= max_records:
            break

        record = build_record(record_count, rng, domain_mix, language_mix, duplicate_policy, source_id, seed)
        line = json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
        line_bytes = len(line.encode("utf-8"))

        writer.write_record(record)
        total_bytes += line_bytes
        record_count += 1
        max_record_bytes = max(max_record_bytes, line_bytes)

        domain_counter[record["domain"]] += 1
        topic_counter[record["topic_cluster"]] += 1
        profile_counter[record["generation_profile"]] += 1
        schema_counter[record["schema_version"]] += 1
        language_counter[record.get("language", "unknown")] += 1
        script_type_counter[record.get("script_type", "unknown")] += 1
        tokenization_mode_counter[record.get("tokenization_mode", "unknown")] += 1

        if record.get("language") == "mixed":
            mixed_bridge_count += 1
        if record.get("zh_terms"):
            zh_term_count += 1
        if record.get("en_terms"):
            en_term_count += 1
        if record.get("translation_bridge_terms"):
            translation_bridge_count += 1

        for tag in record["pressure_tags"]:
            pressure_counter[tag] += 1

        text_hash = hashlib.md5(record.get("text", "").encode("utf-8")).hexdigest()[:16]
        text_hash_counter[text_hash] += 1

        if not record.get("source_text_ref"):
            source_ref_missing_count += 1
        if not record.get("signature"):
            signature_missing_count += 1
        if not record.get("text"):
            empty_text_count += 1

    writer.close()

    elapsed = time.time() - start_time
    duplicate_text_hash_count = sum(1 for _, count in text_hash_counter.items() if count > 1)
    duplicate_record_total = sum(count for _, count in text_hash_counter.items() if count > 1)
    exact_duplicate_ratio = round(duplicate_record_total / max(record_count, 1), 6)
    duplicate_budget_respected = exact_duplicate_ratio <= duplicate_policy.get("exact_duplicate_ratio", 0.02) * 2

    generation_config = {
        "generator_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "schema_version": SCHEMA_VERSION,
        "source_id": source_id,
        "target_size_mb": target_size_mb,
        "actual_size_bytes": total_bytes,
        "actual_size_mb": round(total_bytes / 1024 / 1024, 4),
        "shard_size_mb": shard_size_mb,
        "seed": seed,
        "domain_mix": domain_mix,
        "language_mix": language_mix,
        "duplicate_policy": duplicate_policy,
        "duplicate_budget_exact_ratio": duplicate_policy.get("exact_duplicate_ratio", 0.02),
        "duplicate_budget_near_ratio": duplicate_policy.get("near_duplicate_ratio", 0.12),
        "duplicate_budget_bridge_ratio": duplicate_policy.get("bridge_duplicate_ratio", 0.12),
        "output_dir": str(output_dir),
        "language_support_ready": True,
        "mixed_language_bridge_ready": mixed_bridge_count > 0 and translation_bridge_count > 0,
        "diversity_density_fix_ready": True,
    }

    manifest = {
        "manifest_ready": True,
        "generator_version": CURRENT_VERSION,
        "current_stage": CURRENT_STAGE,
        "current_stage_cn": CURRENT_STAGE_CN,
        "schema_version": SCHEMA_VERSION,
        "source_id": source_id,
        "target_size_mb": target_size_mb,
        "actual_size_bytes": total_bytes,
        "actual_size_mb": round(total_bytes / 1024 / 1024, 4),
        "record_count": record_count,
        "average_record_bytes": round(total_bytes / max(record_count, 1), 2),
        "max_record_bytes": max_record_bytes,
        "shard_count": len(writer.shards),
        "shards": writer.shards,
        "domain_count": len(domain_counter),
        "topic_cluster_count": len(topic_counter),
        "pressure_tag_count": len(pressure_counter),
        "language_count": len(language_counter),
        "language_mix": language_mix,
        "mixed_bridge_record_count": mixed_bridge_count,
        "zh_term_record_count": zh_term_count,
        "en_term_record_count": en_term_count,
        "translation_bridge_record_count": translation_bridge_count,
        "schema_version_count": dict(schema_counter),
        "source_text_ref_missing_count": source_ref_missing_count,
        "signature_missing_count": signature_missing_count,
        "empty_text_count": empty_text_count,
        "duplicate_text_hash_count": duplicate_text_hash_count,
        "duplicate_record_total": duplicate_record_total,
        "duplicate_record_ratio": round(duplicate_record_total / max(record_count, 1), 6),
        "exact_duplicate_ratio": exact_duplicate_ratio,
        "duplicate_budget_exact_ratio": duplicate_policy.get("exact_duplicate_ratio", 0.02),
        "duplicate_budget_near_ratio": duplicate_policy.get("near_duplicate_ratio", 0.12),
        "duplicate_budget_bridge_ratio": duplicate_policy.get("bridge_duplicate_ratio", 0.12),
        "duplicate_budget_respected": duplicate_budget_respected,
        "elapsed_seconds": round(elapsed, 4),
        "records_per_second": round(record_count / max(elapsed, 0.001), 2),
        "bytes_per_second": round(total_bytes / max(elapsed, 0.001), 2),
        "source_backed_corpus_ready": (
            record_count > 0
            and source_ref_missing_count == 0
            and signature_missing_count == 0
            and empty_text_count == 0
        ),
        "controlled_corpus_generation_ready": True,
        "language_support_ready": True,
        "mixed_language_bridge_ready": mixed_bridge_count > 0 and translation_bridge_count > 0,
        "diversity_density_fix_ready": True,
        "language_distribution_ref": str(output_dir / "language_distribution.json"),
        "duplicate_probe_ref": str(output_dir / "duplicate_probe.json"),
        "schema_report_ref": str(output_dir / "schema_report.json"),
        "domain_distribution_ref": str(output_dir / "domain_distribution.json"),
        "topic_cluster_distribution_ref": str(output_dir / "topic_cluster_distribution.json"),
        "pressure_tag_distribution_ref": str(output_dir / "pressure_tag_distribution.json"),
        "source_text_ref_report_ref": str(output_dir / "source_text_ref_report.json"),
        "signature_report_ref": str(output_dir / "signature_report.json"),
    }

    schema_report = {
        "schema_report_ready": True,
        "schema_version": SCHEMA_VERSION,
        "record_count": record_count,
        "required_fields": [
            "schema_version", "source_id", "record_id", "source_type", "domain",
            "topic_cluster", "generation_profile", "pressure_tags", "text",
            "record_text_preview", "paragraphs", "sentences", "tokens",
            "source_text_ref", "lineage", "signature", "language", "script_type",
            "tokenization_mode", "key_phrases", "zh_terms", "en_terms", "translation_bridge_terms",
        ],
        "schema_version_count": dict(schema_counter),
        "source_text_ref_missing_count": source_ref_missing_count,
        "signature_missing_count": signature_missing_count,
        "empty_text_count": empty_text_count,
        "schema_consistent": len(schema_counter) == 1 and SCHEMA_VERSION in schema_counter,
    }

    duplicate_probe = {
        "duplicate_probe_ready": True,
        "record_count": record_count,
        "unique_text_hash_count": len(text_hash_counter),
        "duplicate_text_hash_count": duplicate_text_hash_count,
        "duplicate_record_total": duplicate_record_total,
        "duplicate_record_ratio": round(duplicate_record_total / max(record_count, 1), 6),
        "exact_duplicate_ratio": exact_duplicate_ratio,
        "duplicate_budget_exact_ratio": duplicate_policy.get("exact_duplicate_ratio", 0.02),
        "duplicate_budget_near_ratio": duplicate_policy.get("near_duplicate_ratio", 0.12),
        "duplicate_budget_bridge_ratio": duplicate_policy.get("bridge_duplicate_ratio", 0.12),
        "duplicate_budget_respected": duplicate_budget_respected,
        "top_duplicate_hashes": [
            {"text_hash": h, "count": c}
            for h, c in text_hash_counter.most_common(20)
            if c > 1
        ],
    }

    source_text_ref_report = {
        "source_text_ref_report_ready": True,
        "record_count": record_count,
        "source_id": source_id,
        "source_text_ref_missing_count": source_ref_missing_count,
        "source_text_ref_preserved_count": record_count - source_ref_missing_count,
        "source_text_ref_preserved_ratio": round((record_count - source_ref_missing_count) / max(record_count, 1), 6),
    }

    signature_report = {
        "signature_report_ready": True,
        "record_count": record_count,
        "signature_missing_count": signature_missing_count,
        "signature_preserved_count": record_count - signature_missing_count,
        "signature_preserved_ratio": round((record_count - signature_missing_count) / max(record_count, 1), 6),
    }

    write_json(output_dir / "generation_config.json", generation_config)
    write_json(output_dir / "controlled_corpus_manifest.json", manifest)
    write_json(output_dir / "schema_report.json", schema_report)
    write_json(output_dir / "domain_distribution.json", {
        "domain_distribution_ready": True,
        "record_count": record_count,
        "domain_counts": dict(domain_counter),
        "domain_ratios": ratio_map(domain_counter, record_count),
    })
    write_json(output_dir / "topic_cluster_distribution.json", {
        "topic_cluster_distribution_ready": True,
        "record_count": record_count,
        "topic_cluster_counts": dict(topic_counter),
        "top_topic_clusters": [{"topic_cluster": k, "count": v} for k, v in topic_counter.most_common(50)],
    })
    write_json(output_dir / "pressure_tag_distribution.json", {
        "pressure_tag_distribution_ready": True,
        "record_count": record_count,
        "pressure_tag_counts": dict(pressure_counter),
        "top_pressure_tags": [{"pressure_tag": k, "count": v} for k, v in pressure_counter.most_common(50)],
    })
    write_json(output_dir / "generation_profile_distribution.json", {
        "generation_profile_distribution_ready": True,
        "record_count": record_count,
        "generation_profile_counts": dict(profile_counter),
    })
    write_json(output_dir / "language_distribution.json", {
        "language_distribution_ready": True,
        "record_count": record_count,
        "language_counts": dict(language_counter),
        "language_ratios": ratio_map(language_counter, record_count),
        "script_type_counts": dict(script_type_counter),
        "tokenization_mode_counts": dict(tokenization_mode_counter),
        "mixed_bridge_record_count": mixed_bridge_count,
        "zh_term_record_count": zh_term_count,
        "en_term_record_count": en_term_count,
        "translation_bridge_record_count": translation_bridge_count,
    })
    write_json(output_dir / "duplicate_probe.json", duplicate_probe)
    write_json(output_dir / "source_text_ref_report.json", source_text_ref_report)
    write_json(output_dir / "signature_report.json", signature_report)

    return manifest


def load_domain_mix_from_config(path: Optional[Path]) -> Dict[str, float]:
    if path is None:
        return normalize_mix(DEFAULT_DOMAIN_MIX)

    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        mix = data.get("domain_mix", data)
        return normalize_mix(mix)
    except Exception:
        return normalize_mix(DEFAULT_DOMAIN_MIX)


def print_manifest_summary(manifest: Dict[str, Any]):
    field_order = [
        "generator_version",
        "current_stage",
        "schema_version",
        "source_id",
        "target_size_mb",
        "actual_size_mb",
        "record_count",
        "average_record_bytes",
        "max_record_bytes",
        "shard_count",
        "domain_count",
        "topic_cluster_count",
        "pressure_tag_count",
        "language_count",
        "language_mix",
        "mixed_bridge_record_count",
        "zh_term_record_count",
        "en_term_record_count",
        "translation_bridge_record_count",
        "source_text_ref_missing_count",
        "signature_missing_count",
        "empty_text_count",
        "duplicate_text_hash_count",
        "duplicate_record_total",
        "duplicate_record_ratio",
        "exact_duplicate_ratio",
        "duplicate_budget_respected",
        "elapsed_seconds",
        "records_per_second",
        "source_backed_corpus_ready",
        "controlled_corpus_generation_ready",
        "language_support_ready",
        "mixed_language_bridge_ready",
        "diversity_density_fix_ready",
    ]

    print("=" * 80)
    print("CONTROLLED CORPUS GENERATOR 12.0.2 SUMMARY")
    print("=" * 80)
    for field in field_order:
        print(f"{field}: {manifest.get(field, 'N/A')}")
    print("=" * 80)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate source-backed controlled corpus shards for Weilan scale gate."
    )
    parser.add_argument(
        "--target-size-mb",
        type=int,
        default=50,
        help="Target corpus size in MB. Suggested: 50, 100, 300, 1024.",
    )
    parser.add_argument(
        "--shard-size-mb",
        type=int,
        default=10,
        help="Approximate shard size in MB.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="controlled_corpus_12_0",
        help="Output directory.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=20260524,
        help="Random seed for reproducible generation.",
    )
    parser.add_argument(
        "--source-id",
        type=str,
        default="controlled_corpus_12_0",
        help="Stable source id used in source_text_ref.",
    )
    parser.add_argument(
        "--domain-mix-config",
        type=str,
        default="",
        help="Optional JSON file containing domain_mix.",
    )
    parser.add_argument(
        "--language-mix-config",
        type=str,
        default="",
        help="Optional JSON file containing language_mix.",
    )
    parser.add_argument(
        "--exact-duplicate-ratio",
        type=float,
        default=0.02,
        help="Target exact duplicate ratio.",
    )
    parser.add_argument(
        "--near-duplicate-ratio",
        type=float,
        default=0.12,
        help="Target near duplicate ratio.",
    )
    parser.add_argument(
        "--bridge-duplicate-ratio",
        type=float,
        default=0.12,
        help="Target bridge duplicate ratio.",
    )
    parser.add_argument(
        "--max-records",
        type=int,
        default=0,
        help="Optional maximum record count, mainly for smoke tests. 0 means no cap.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    output_dir = Path(args.output_dir)
    domain_mix_config = Path(args.domain_mix_config) if args.domain_mix_config else None
    language_mix_config = Path(args.language_mix_config) if args.language_mix_config else None
    
    domain_mix = load_domain_mix_from_config(domain_mix_config)
    
    if language_mix_config and language_mix_config.exists():
        try:
            with language_mix_config.open("r", encoding="utf-8") as f:
                data = json.load(f)
            language_mix = normalize_language_mix(data.get("language_mix", data))
        except Exception:
            language_mix = DEFAULT_LANGUAGE_MIX
    else:
        language_mix = DEFAULT_LANGUAGE_MIX

    duplicate_policy = {
        "exact_duplicate_ratio": args.exact_duplicate_ratio,
        "near_duplicate_ratio": args.near_duplicate_ratio,
        "bridge_duplicate_ratio": args.bridge_duplicate_ratio,
    }

    max_records = args.max_records if args.max_records and args.max_records > 0 else None

    manifest = generate_corpus(
        target_size_mb=args.target_size_mb,
        shard_size_mb=args.shard_size_mb,
        output_dir=output_dir,
        seed=args.seed,
        domain_mix=domain_mix,
        language_mix=language_mix,
        duplicate_policy=duplicate_policy,
        source_id=args.source_id,
        max_records=max_records,
    )
    print_manifest_summary(manifest)


if __name__ == "__main__":
    main()
