# WeiLan Project Log

## 维护规则

本文件是微澜项目的跨阶段日志与状态入口。

本文件负责记录：当前阶段、已完成版本、关键工程判断、阶段边界、下一步路线。目录职责与接口契约写入各目录 README。`REPOSITORY_TREE.md` 只保存目录树和文件清单，不承载项目判断。receipt 负责生成可运行的事实证明。

日志采用一日一志。每天新增当日记录；如果前期规划、判断或路线需要修正，在当天日志中说明，不倒回改写旧日志。

换窗口接续时，建议阅读顺序：

1. `PROJECT_LOG.md`
2. `weilan/README.md`
3. 当前工作目录 README，例如 `weilan/semantic_dynamics/README.md`
4. `weilan/receipts/README.md`
5. `REPOSITORY_TREE.md`

窗口小结只补充下一窗口的临时接续信息，不重复本日志和 README 已经固定的内容。

## 20260530 日志

### 当日维护规则确认

从今天开始，`PROJECT_LOG.md` 按一日一志维护。

旧日志保持原样。前一日规划若在今天被完成、修正或废止，在今天日志中记录，不倒回修改昨天的判断段。

### 当日路线修正

昨天日志中的 `ARCH-POLISH-3` 和 `ARCH-POLISH-4` 原本处于后续路线状态。今天已经执行并通过 receipt。

当前判断：暂缓直接推进 `SEMANTIC-DYNAMICS-1.9` 是正确的。先把 kernel schema、WIR kernel 词表和 architecture receipt 补齐后，再推进 regroup perturbation / difference injection。

### 当日完成

完成 kernel schema 回填：

```text
HolderState
PressureState
OligarchState
CompetitionTransition
CollapseGateDecision
TraceState
RegroupTransition
```

完成 kernel event 扩展：

```text
CollapseEvent
RegroupEvent
```

已补入 identity reset、trace、regroup、next competition 相关字段。

完成 VoidGuard 三条件边界：

```text
has_carrier
has_difference
has_transfer_effect
```

完成 `weilan/kernel/__init__.py` 核心 schema 导出。

完成 WIR kernel 词表扩展：

```text
normalize
compete
detect_oligarch
collapse_gate
collapse
emit_trace
regroup
readout
```

完成 architecture receipt 更新，receipt 运行结果全 True：

```text
current_version: ARCH-POLISH-4
kernel_core_chain_declared: True
holder_state_schema_ready: True
pressure_state_schema_ready: True
oligarch_state_schema_ready: True
trace_state_schema_ready: True
competition_transition_schema_ready: True
collapse_gate_decision_schema_ready: True
regroup_transition_schema_ready: True
competition_operator_schema_ready: True
oligarch_detector_schema_ready: True
collapse_gate_schema_ready: True
regroup_operator_schema_ready: True
wir_kernel_core_vocab_ready: True
semantic_dynamics_overlay_boundary_ready: True
```

### 1.8 前代码审计

已做接口级审计，不做大规模重构。

判断：`semantic_dynamics` 1.0–1.8 主链整体健康，仍作为已跑通的 overlay 证据保留。当前不删除、不重写 collapse / regroup / yield gate 主链。

已做一处小对齐：

`weilan/semantic_dynamics/next_competition.py` 中的有效差异基线从固定 `0.5` 改为按候选数量计算：

```text
uniform_baseline = 1.0 / next_candidate_count
next_effective_delta = max(next_dominance - uniform_baseline, 0.0) + next_pressure
```

原因：kernel 已经转为通用 carrier 竞争契约，next competition 不应默认只有两个 regroup candidate。

本地确认已通过：

```text
python -m weilan.receipts.semantic_dynamics
```

结论：1.8 主链保持通过。1.8 固定为局部 yield / 防空转门，不作为最终终止条件。

### SEMANTIC-DYNAMICS-1.9 完成

新增：

```text
weilan/semantic_dynamics/perturbation.py
weilan/receipts/semantic_dynamics_1_9.py
```

1.9 只做 regroup perturbation / difference injection，不做真实竞争、不选择 holder、不输出、不写回 semantic memory、不启动 runtime。

核心证明：1.8 的 yield 不是死停机。regroup candidate 在局部均衡后，如果注入新差异，语义动力学 overlay 可以重新打开循环。

Receipt 结果：

```text
source_1_8_yield_allowed: True
source_1_8_cycle_continue_required: False
source_1_8_next_holder_candidate_ready: False
source_1_8_effective_delta_score: 5.551115123125783e-17

perturbation_ready: True
perturbation_applied: True
perturbation_strength: 0.05
applied_perturbation_strength: 0.05
pre_perturbation_total_q: 1.0
post_perturbation_total_q: 1.0
perturbation_q_conserved: True
difference_injected: True
source_regroup_candidates_not_mutated: True

pre_q_distribution: 0.5 / 0.49999999999999994
post_q_distribution: 0.55 / 0.44999999999999996

pre_effective_delta_below_output_relevance: True
post_effective_delta_below_output_relevance: False
post_effective_delta_score: 0.15000000000000013
post_cycle_continue_required: True
post_semantic_dynamics_yield_allowed: False
post_next_holder_candidate_ready: True

real_holder_not_selected: True
real_competition_not_committed: True
real_competition_not_started: True
new_holder_not_selected: True
next_holder_not_committed: True
semantic_memory_not_mutated: True
runtime_not_started: True
corpus_not_loaded: True
output_not_created: True
stable_semantic_memory_preserved: True
old_holder_active_identity_continues: False
q_conserved_through_chain: True
```

当前结论：

```text
SEMANTIC-DYNAMICS-1.8 = 局部 yield / 防空转
SEMANTIC-DYNAMICS-1.9 = 新差异可重新激活循环
```

### 当前下一步

1. 讨论并推进 `SEMANTIC-DYNAMICS-1.10 cycle closure`。
2. 1.10 只把 1.9 后的 perturbed next competition 接回 collapse readiness / collapse candidate / collapse apply / regroup 的下一轮 readout，不启动 runtime，不写 memory，不输出。
3. `REPOSITORY_TREE.md` 由 Copilot 运行 `generate_repo_tree.py` 更新。

## 当前状态（20260529）

当前主线从旧单文件连续验证转为 `weilan/` 目录化工程结构。

当前阶段：`SEMANTIC-DYNAMICS-1.8` 已跑通。

当前完成链条：

```text
SemanticAttractorItem
→ SemanticCarrier
→ q normalization
→ competition / pressure / entropy readout
→ collapse readiness
→ collapse candidate
→ collapse shadow transition
→ gated real overlay collapse
→ regroup candidate schema
→ next competition readout
→ effective delta yield gate
```

当前重要判断：

- `SEMANTIC-DYNAMICS-1.8` 的 yield gate 不是最终语言帧输出终止条件。
- 当前还没有真实输出对象、真实 next language frame、真实 holder commit。
- `semantic_dynamics_yield_allowed` 只表示语义动力学层在无有效差异时可以让出控制权，避免空转。
- 后续仍按多轮动力学路线推进，不因 1.8 出现 yield gate 而提前收口。
- 当前暂缓直接推进 `SEMANTIC-DYNAMICS-1.9`，先做 `ARCH-POLISH` 架构口径回填。

## 当前工程主线

`weilan/` 是当前工程主线入口。

目录职责：

- `weilan/kernel/`：底层动力学契约层，包括存在量守恒、carrier、competition field、holder / oligarch、pressure、collapse gate、collapse event、trace、regroup、next competition、VoidGuard、ConservationGuard。
- `weilan/wir/`：WIR，WeiLan Intermediate Representation，微澜中间表示，用于表达 object / relation / operator / event / guard / state / dump / verifier。
- `weilan/memory/`：结构记忆与语义记忆 schema，包括 ShortMemoryItem、FamilyMemoryItem、SlowMemoryItem、AttractorPrestateItem、SemanticBindingItem、SemanticAttractorItem、SemanticExportItem。
- `weilan/semantic_dynamics/`：语义动力学 overlay 层，负责把 stable semantic memory 投影为 SemanticCarrier，并运行 kernel dynamics 在语义层的 overlay 投影。
- `weilan/receipts/`：阶段 receipt 生成器，用于运行当前模块链条并打印事实证明。

当前不接真实语料、不接 checkpoint、不接 compact / recall / vector、不启动 runtime、不写回 semantic memory。

`微澜过程代码文件备份/` 中的旧文件只作为机制参考和 port 来源，不作为当前 `weilan/` 新主线基底。

## ARCH-POLISH 阶段判断

当前决定：先做 `ARCH-POLISH`，不继续直接推进 `SEMANTIC-DYNAMICS-1.9`。

原因：这两天形成的 `weilan/` 骨架方向正确，但 kernel 层仍偏薄；`semantic_dynamics` 已经在 overlay 层跑出 competition / pressure / collapse / regroup / next competition 的链条。现在需要把旧元量子竞争层的抽象原则回填为 kernel 一级动力学契约，再继续推进语义层多轮循环。

当前判断不是恢复旧 4000 步模拟代码，而是恢复旧元量子竞争层的发动机原理。

核心运行架构固定为：

```text
Carrier / 可承载差异个体
→ ExistenceBudget / 总存在量守恒
→ CompetitionOperator / 守恒竞争
→ Holder / OligarchState / 主导持有
→ PressureState / 压力积累
→ CollapseGate / 崩溃判定
→ CollapseEvent / 离散跳变
→ TraceState / 断裂痕迹
→ RegroupOperator / 分散重组
→ NextCompetition / 下一轮竞争
→ Readout / 高层读出
```

本阶段的“极致抽象”不是哲学备注，而是后续 schema、operator、function 和 receipt 的生成依据。

抽象落地顺序：

```text
先定抽象边界
→ 再定 schema
→ 再定 operator 接口
→ 再写最小函数
→ 再用 receipt 验证守恒、差异、collapse、regroup 是否符合底层逻辑
```

ARCH-POLISH 优先顺序：

1. 更新 `weilan/README.md`，写入核心运行架构总锚点。
2. 更新 `weilan/kernel/README.md`，固定 competition / oligarch / collapse / regroup 四个一级算子。
3. 补 kernel schema：HolderState、PressureState、OligarchState、TraceState、CollapseGateDecision、RegroupTransition、CompetitionTransition。
4. 更新 `weilan/wir/README.md`，使 WIR 首先表达 kernel 闭环。
5. 更新 `weilan/semantic_dynamics/README.md`，明确它只是 kernel dynamics 在 SemanticCarrier 上的 overlay 投影。
6. 更新 `weilan/receipts/architecture.py`，增加架构字段证明。

当前已完成文档口径回填：

- `weilan/README.md`
- `weilan/kernel/README.md`
- `weilan/wir/README.md`
- `weilan/semantic_dynamics/README.md`

## ARCH-RESET 阶段记录

### ARCH-RESET-1.1（已完成）

完成工程骨架与 schema 纠偏。

关键结果：

- `kernel_ready = True`
- `wir_language_ready = True`
- `memory_schema_ready = True`
- `semantic_carrier_schema_ready = True`
- `schema_corrected = True`
- `placeholder_names_removed = True`
- `meaning_field_removed = True`
- `core_runtime_not_started = True`
- `corpus_not_loaded = True`
- `port_not_connected = True`

完成内容：

1. 修正 kernel schema。`ExistenceBudget` 负责 total_q、normalize、check_conserved。`Carrier` 使用 carrier_key、carrier_type、q、signature、source_ref、relations、active。`CollapseEvent` / `RegroupEvent` 明确离散 collapse 与重组事件。`VoidGuard` / `ConservationGuard` 固定空无与守恒边界。
2. 修正 WIR schema。WIR 是微澜结构中间语言，已定义 WirObject、WirRelation、WirOperator、WirEvent、WirState、WirGuard、WirDump、WirVerifier。
3. 修正 memory schema。语义记忆使用 binding / attractor / export 表达稳定结构，不使用外部 meaning 字段，`semantic_label` 保持为空字段。
4. 建立 semantic_dynamics carrier schema。`SemanticCarrier` 用于把 semantic_attractor 投影为可竞争、可疲劳、可 collapse 的 carrier。

## WIR-KERNEL 阶段记录

### WIR-KERNEL-1.0（已完成）

建立 kernel 到 WIR 的最小投影计划。

映射关系：

- Carrier -> WirObject
- CollapseEvent -> WirEvent
- RegroupEvent -> WirEvent
- VoidGuard -> WirGuard
- ConservationGuard -> WirGuard

定义操作符类型：normalize, compete, collapse, regroup。

定义关系类型：carried_by, competes_with, collapses_from, regroups_into, guarded_by。

当前状态：`projection_plan_ready = True`，`real_projection_implemented = False`。

### WIR-KERNEL-1.1（已完成）

实现真实 kernel 到 WIR 投影，构建最小 WIR state。

包含：

- 1 个 WirObject（来自 Carrier）
- 2 个 WirEvent（来自 CollapseEvent 和 RegroupEvent）
- 4 个 WirOperator（normalize, compete, collapse, regroup）
- 2 个 WirGuard（VoidGuard, ConservationGuard）
- 3 个 WirRelation

当前状态：`real_projection_implemented = True`，`minimal_wir_state_built = True`，`minimal_wir_state_verified = True`。

### WIR-KERNEL-1.2（已完成）

在 WIR state 基础上增加 WIR dump 功能。

实现：

- `wir_state_to_dump`
- `dump_verifier`

Dump 统计与 state 一致：

- `dump_object_count = 1`
- `dump_relation_count = 3`
- `dump_event_count = 2`
- `dump_operator_count = 4`
- `dump_guard_count = 2`

当前状态：`minimal_wir_dump_built = True`，`minimal_wir_dump_verified = True`。

### WIR-KERNEL-1.close（已完成）

WIR-KERNEL 阶段已收口。kernel 对象可以投影为 WIR 结构语言，并能稳定导出为 dump 格式。

## SEMANTIC-DYNAMICS 阶段记录

### SEMANTIC-DYNAMICS-1.0（已完成）

完成 `SemanticAttractorItem → SemanticCarrier → SemanticDynamicsOverlay` 的初始投影。q 暂为 0，不归一、不竞争、不 collapse。

### SEMANTIC-DYNAMICS-1.1（已完成）

完成 q 守恒归一。语义 carrier q 总量守恒为 1.0。

### SEMANTIC-DYNAMICS-1.2（已完成）

完成 competition / pressure / entropy readout。只读出，不 mutation，不 collapse，不写回 semantic memory。

### SEMANTIC-DYNAMICS-1.3（已完成）

完成 collapse readiness readout。

语义层 collapse 边界：

- 不重置 stable semantic memory。
- 未来真实 collapse 只重置 active holder slot。
- collapse 后必须进入 regroup / 再竞争。

### SEMANTIC-DYNAMICS-1.4（已完成）

完成 collapse candidate schema。

关键定义：

- `collapse_mode = discrete_jump_candidate_only`
- `identity_reset_scope = active_holder_slot`
- `stable_semantic_memory_preserved = True`
- `old_holder_active_identity_continues = False`
- `regroup_candidate_generation_required = True`

### SEMANTIC-DYNAMICS-1.5（已完成）

完成 collapse shadow transition。

作用：预览 q 如何离散重分布，不修改真实 overlay，不释放真实 q，不创建 CollapseEvent，不 regroup，不写 semantic memory。

### SEMANTIC-DYNAMICS-1.6（已完成）

完成 gated real overlay collapse。

关键判断：

- normal sample：readiness 不足，真实 collapse 被 gate 拦住，overlay q 不变。
- triggered sample：readiness 充足，overlay q 真实从 0.95 / 0.05 collapse 到约 0.5 / 0.5。
- 总 q 守恒。
- 只改 overlay，不写回 stable semantic memory。

### SEMANTIC-DYNAMICS-1.7（已完成）

完成 regroup candidate schema。

作用：从 collapsed overlay 生成 regroup candidates。source carrier 只作为 lineage，不作为 active identity 延续。

关键边界：

- `candidate_identity_mode = new_regroup_candidate_slot`
- `old_holder_active_identity_continues = False`
- `source_carrier_lineage_only = True`
- `next_competition_required = True`
- `real_competition_not_started = True`
- `new_holder_not_selected = True`
- `semantic_memory_not_mutated = True`

### SEMANTIC-DYNAMICS-1.8（已完成）

完成 next competition readout + effective delta yield gate。

作用：从 regroup candidates 读出下一轮竞争场，并判断当前有效差异是否足以继续推动语义动力学循环。

关键 receipt 结果：

- `semantic_next_competition_readout_ready = True`
- `next_candidate_count = 2`
- `next_competition_total_q = 1.0`
- `next_q_conserved = True`
- `next_dominance_score = 0.5`
- `next_pressure_score ≈ 0`
- `next_entropy_score = 1.0`
- `next_effective_delta_score ≈ 0`
- `effective_delta_below_output_relevance = True`
- `cycle_continue_required = False`
- `semantic_dynamics_yield_allowed = True`
- `next_holder_candidate_ready = False`
- `real_holder_not_selected = True`
- `real_competition_not_committed = True`
- `semantic_memory_not_mutated = True`

当前解释：

1.8 的 yield gate 是语义动力学层的临时让出条件，不是最终语言帧输出终止条件。当前尚未创建真实 output candidate，也未生成真实 next language frame。

## 当前边界

当前阶段不读取真实语料，不连接 runtime，不接 checkpoint / compact / recall / vector，不做真实 memory write。

`semantic_dynamics` 当前只在 overlay 层运行，允许生成 carrier、readout、collapse candidate、shadow transition、gated overlay collapse、regroup candidate、next competition readout 和 yield gate。

任何 stable semantic memory 的真实写回，都必须等后续 memory write gate / runtime 阶段处理。

## 后续路线

### ARCH-POLISH-3

补 kernel schema，不写复杂算法。

建议对象：

- `HolderState`
- `PressureState`
- `OligarchState`
- `TraceState`
- `CompetitionTransition`
- `CollapseGateDecision`
- `RegroupTransition`

### ARCH-POLISH-4

更新 `weilan/receipts/architecture.py`，增加架构字段证明。

建议字段：

- `kernel_core_chain_declared`
- `competition_operator_schema_ready`
- `oligarch_detector_schema_ready`
- `collapse_gate_schema_ready`
- `regroup_operator_schema_ready`
- `wir_kernel_core_vocab_ready`
- `semantic_dynamics_overlay_boundary_ready`

### SEMANTIC-DYNAMICS-1.9

完成 ARCH-POLISH 后，再做 regroup perturbation / difference injection。

作用：证明 1.8 的 yield 状态在加入新差异后可以被重新激活。

预期对照：

```text
before perturbation:
semantic_dynamics_yield_allowed = True
cycle_continue_required = False

after perturbation:
effective_delta_below_output_relevance = False
cycle_continue_required = True
```

### SEMANTIC-DYNAMICS-1.10

做 cycle closure。

作用：把 next competition 重新接回 collapse readiness / collapse candidate / collapse apply / regroup 的链条，形成单轮完整闭环。

### SEMANTIC-DYNAMICS-1.11

做 multi-cycle dry run。

作用：在 overlay 层跑多轮，确认 q 不漂移、holder 不垄断、collapse 不乱触发、yield gate 能正常阻止空转。

### SEMANTIC-DYNAMICS-1.close

收口 semantic dynamics 第一段。

确认：

- q conserved
- overlay cycle ready
- collapse / regroup / next competition chain closed
- semantic memory not mutated
- runtime not started
- corpus not loaded

## 当前判定标准

工程化不是拆文件数量，而是：

- 底层动力学对象清楚。
- WIR 能表达对象、关系、operator、event、guard。
- memory schema 不依赖外部 meaning label。
- semantic attractor 能投影为 dynamics carrier。
- semantic dynamics 能在 overlay 层完成 competition / collapse / regroup / next competition / yield gate。
- receipt 能说明当前阶段边界。
- 语料、port、runtime、scale 通过后续阶段受控接入。
