# WeiLan Project Log

## 维护规则

本文件是微澜项目唯一说明类文档。

所有说明、计划、规划、总结、审计日志、阶段边界、路线判断、下一步方案和重要决策，后续都写入本文档。

REPOSITORY_TREE.md 只保存目录树和文件清单，不承载项目判断。

目录边界写入各目录 README。

日志和说明类文档保持简洁但信息量完整，确保换窗口后只读取本文件、目录 README 和 REPOSITORY_TREE.md，也能理解当前架构、阶段边界和下一步。

## 20260529

### 当前判断

微澜项目进入工程化开发阶段。

当前主线从单文件连续验证转为 `weilan/` 目录化工程结构。

当前重点不是继续扩展验证脚本，而是建立稳定的底层动力学、WIR 结构语言、记忆 schema、语义动力学承载层和阶段 receipt。

### 换窗口接续说明

新窗口接续时，先读本文件，再读 `weilan/README.md` 与各一级目录 README，最后看 `REPOSITORY_TREE.md` 确认文件位置。

当前应把 `weilan/` 作为新工程主线入口。

当前主线不是继续堆叠单文件，也不是继续扩展旧读出脚本，而是按 `kernel → WIR → memory → semantic_dynamics → ingest / ports / runtime / scale` 的顺序推进。

ARCH-RESET-1.1 已完成工程骨架与 schema 纠偏；下一步进入 WIR-KERNEL-1。

接续时不要先接语料、port、vector、checkpoint 或 runtime，先完成 kernel object 到 WIR object / relation / operator / event / guard 的最小转换。

### 当前工程主线

当前阶段：ARCH-RESET-1.1。

已建立新目录：

- `weilan/kernel/`
- `weilan/wir/`
- `weilan/memory/`
- `weilan/semantic_dynamics/`
- `weilan/receipts/`

各目录已有 README，用于固定目录边界，降低后续 AI / Copilot 接续漂移。

### 目录职责

`weilan/kernel/`：保存底层动力学对象。当前包括存在量守恒、carrier、competition field、collapse event、regroup event、VoidGuard、ConservationGuard。

`weilan/wir/`：保存 WIR，WeiLan Intermediate Representation，微澜中间表示。WIR 是微澜自己的结构中间语言，用来表达 object / relation / operator / event / guard / state / dump / verifier。

`weilan/memory/`：保存结构记忆与语义记忆 schema。当前包括 ShortMemoryItem、FamilyMemoryItem、SlowMemoryItem、AttractorPrestateItem、SemanticBindingItem、SemanticAttractorItem、SemanticExportItem。

`weilan/semantic_dynamics/`：保存语义动力学承载层。当前包括 SemanticCarrier、SemanticCarrierProjection、SemanticDynamicsOverlay。

`weilan/receipts/`：保存阶段收据。当前使用 architecture.py 输出 ARCH-RESET 架构边界。

### ARCH-RESET-1.1 已完成

1. 修正 kernel schema。  
   `ExistenceBudget` 负责 total_q、normalize、check_conserved。  
   `Carrier` 使用 carrier_key、carrier_type、q、signature、source_ref、relations、active。  
   `DynamicsState` / `CompetitionField` 明确 competition field 边界。  
   `CollapseEvent` / `RegroupEvent` 明确离散 collapse 与重组事件。  
   `VoidGuard` / `ConservationGuard` 固定空无与守恒边界。

2. 修正 WIR schema。  
   WIR 不作为普通 Python 对象读出层，而作为微澜结构中间语言。  
   已定义 WirObject、WirRelation、WirOperator、WirEvent、WirState、WirGuard、WirDump、WirVerifier。

3. 修正 memory schema。  
   移除泛化的 meaning / value / name 占位。  
   语义记忆使用 binding / attractor / export 表达稳定结构，不使用外部 meaning 字段。  
   `semantic_label` 保持为空字段。

4. 建立 semantic_dynamics carrier schema。  
   `SemanticCarrier` 用于把 semantic_attractor 投影为可竞争、可疲劳、可 collapse 的 carrier。  
   `SemanticDynamicsOverlay` 当前不真实写回 semantic memory。

5. 更新 architecture receipt。  
   当前 receipt 字段包括：
   - current_version = ARCH-RESET-1.1
   - kernel_ready = True
   - wir_language_ready = True
   - memory_schema_ready = True
   - semantic_carrier_schema_ready = True
   - schema_corrected = True
   - placeholder_names_removed = True
   - meaning_field_removed = True
   - core_runtime_not_started = True
   - corpus_not_loaded = True
   - port_not_connected = True

### 当前边界

ARCH-RESET-1.1 只负责工程骨架与 schema 纠偏。

当前不读取语料，不接 checkpoint，不接 compact，不接 recall / vector，不启动 runtime，不运行真实 collapse。

语料保留在 `corpus/`，后续由 ingest / runtime 阶段按需接入。

checkpoint、compact、recall、vector、runtime-direct、scale gate 后续作为 port / runtime / scale 层接入。

### 后续路线

1. WIR-KERNEL-1  
   让 kernel 中的 carrier / collapse / regroup 能转写为 WIR object / relation / operator / event / guard。

2. SEMANTIC-DYNAMICS-1  
   把 SemanticAttractorItem 投影为 SemanticCarrier，建立 competition / pressure / fatigue / collapse / regroup 的 overlay 运行层。

3. CORE-RUNTIME-REENTRY  
   从小规模真实语料重新进入新工程主线，先 120 / 240 / 480，再扩大。

4. PORT-RUNTIME  
   接 checkpoint、compact、recall、vector、runtime-direct。

5. SCALE-ENGINEERING  
   接受控扩容、profile、scale gate 和长期运行 guard。

### 当前判定标准

工程化不是拆文件数量，而是：

- 底层动力学对象清楚。
- WIR 能表达对象、关系、operator、event、guard。
- memory schema 不依赖外部 meaning label。
- semantic attractor 能投影为 dynamics carrier。
- receipt 能说明当前阶段边界。
- 语料、port、runtime、scale 通过后续阶段受控接入。

### 下一步

进入 WIR-KERNEL-1。

先建立 kernel object 到 WIR object / relation / operator / event / guard 的最小转换，不接语料，不接 port，不做大规模运行。

### WIR-KERNEL 阶段完成记录

#### WIR-KERNEL-1.0（已完成）

建立了 kernel 到 WIR 的最小投影计划。声明了以下映射关系：
- Carrier -> WirObject
- CollapseEvent -> WirEvent
- RegroupEvent -> WirEvent
- VoidGuard -> WirGuard
- ConservationGuard -> WirGuard

定义了操作符类型：normalize, compete, collapse, regroup
定义了关系类型：carried_by, competes_with, collapses_from, regroups_into, guarded_by

当前状态：projection_plan_ready = True，但 real_projection_implemented = False

#### WIR-KERNEL-1.1（已完成）

实现了真实的 kernel 到 WIR 投影。构建了最小 WIR state，包含：
- 1 个 WirObject（来自 Carrier）
- 2 个 WirEvent（来自 CollapseEvent 和 RegroupEvent）
- 4 个 WirOperator（normalize, compete, collapse, regroup）
- 2 个 WirGuard（VoidGuard, ConservationGuard）
- 3 个 WirRelation

验证器确认所有注册表就绪：wir_state_ready = True

当前状态：real_projection_implemented = True, minimal_wir_state_built = True, minimal_wir_state_verified = True

#### WIR-KERNEL-1.2（已完成）

在 WIR state 基础上增加了 WIR dump 功能。实现了：
- wir_state_to_dump：将 WIR state 转换为可序列化的 dump 格式
- dump_verifier：验证 dump 的完整性和一致性

Dump 统计与 state 完全一致：
- dump_object_count: 1
- dump_relation_count: 3
- dump_event_count: 2
- dump_operator_count: 4
- dump_guard_count: 2

验证器确认 dump 就绪：wir_dump_ready = True

当前状态：minimal_wir_dump_built = True, minimal_wir_dump_verified = True

### WIR-KERNEL-1.close 判定

WIR-KERNEL 阶段已收口。kernel 对象可以完整投影为 WIR 结构语言，并能稳定导出为 dump 格式。

下一阶段应进入 SEMANTIC-DYNAMICS-1，将 SemanticAttractorItem 投影为 SemanticCarrier，建立 competition / pressure / fatigue / collapse / regroup 的 overlay 运行层。
