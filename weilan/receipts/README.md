# receipts

本目录保存阶段 receipt 生成器。

receipt 是可运行的事实证明，不是核心机制本身，也不替代项目日志或目录 README。

## receipt 的作用

receipt 用来运行当前模块链条，并打印关键状态，回答这些问题：

```text
当前版本是否跑通？
q 是否守恒？
是否误写 semantic memory？
是否误启动 runtime / corpus / port？
是否误选 holder 或提交 competition？
当前阶段边界是否仍然成立？
```

## 文件职责

`architecture.py`：ARCH-RESET 阶段 receipt，确认 kernel / WIR / memory / semantic carrier schema 是否就绪。

`wir_kernel.py`：WIR-KERNEL 阶段 receipt，确认 kernel 对象能否投影为 WIR state，并能否导出 dump。

`semantic_dynamics.py`：SEMANTIC-DYNAMICS 阶段 receipt，确认 semantic attractor 到 overlay dynamics 的链条是否跑通。

`semantic_dynamics_1_close.py`：SEMANTIC-DYNAMICS 第一段收口 receipt。

`wir_semantic_spine_2_0.py`：semantic dynamics 第一段到 WIR 的 mapping plan receipt。

`wir_semantic_spine_2_1.py`：mapping plan 到 in-memory WIR state 的 receipt。

`wir_semantic_spine_2_2.py`：WIR state 到 serializable WIR dump 的 receipt。

`wir_semantic_spine_2_3.py`：WIR dump read-only verifier receipt。

`wir_semantic_spine_2_close.py`：WIR-SEMANTIC-SPINE-2 收口 receipt，组合 2.0 / 2.1 / 2.2 / 2.3。

`kernel_dynamics_core_3_0.py`：KERNEL-DYNAMICS-CORE-3.0 receipt，确认纯 Carrier 能进入 kernel cycle contract，并生成 competition field / holder readout / collapse gate readout / next cycle decision。

`kernel_dynamics_core_3_1.py`：KERNEL-DYNAMICS-CORE-3.1 receipt，确认 CompetitionOperator / OligarchDetector / CollapseGate / RegroupContractReader 四个一级算子契约成立。

`kernel_dynamics_core_3_2.py`：KERNEL-DYNAMICS-CORE-3.2 receipt，确认纯 Carrier 多步 competition / oligarch / pressure dry run 跑通。

`kernel_dynamics_core_3_3.py`：KERNEL-DYNAMICS-CORE-3.3 receipt，确认 collapse / trace / regroup / next competition dry run 跑通。

`kernel_dynamics_core_3_4.py`：KERNEL-DYNAMICS-CORE-3.4 receipt，确认 semantic_dynamics 可以通过 kernel adapter 进入 kernel dynamics。

`kernel_dynamics_core_3_5.py`：KERNEL-DYNAMICS-CORE-3.5 receipt，确认 kernel dynamics core 可以投影为 WIR state / dump / verifier。

`kernel_dynamics_core_3_6.py`：KERNEL-DYNAMICS-CORE-3.6 receipt，确认 kernel / semantic_dynamics / WIR 三层职责归位，legacy semantic overlay 已标注，当前导出与 README 已对齐。

`kernel_dynamics_core_3_close.py`：KERNEL-DYNAMICS-CORE-3.close receipt，确认 KERNEL-DYNAMICS-CORE-3.0–3.6 第一段完整闭合，kernel / semantic_dynamics / WIR 三层职责一致，legacy semantic overlay 已标注。

`kernel_authority_1_1.py`：KERNEL-AUTHORITY-1.1 receipt，确认 kernel cycle 使用 CompetitionOperator / OligarchDetector / CollapseGate / RegroupContractReader 作为唯一 operator authority，legacy threshold gate 不再作为 primary path，semantic_dynamics 包级导出已收窄。

`kernel_authority_1_1_close.py`：KERNEL-AUTHORITY-1.1.close receipt，组合 KERNEL-AUTHORITY-1.1 与 KERNEL-DYNAMICS-CORE-3.close，确认 operator authority 已收口，semantic_dynamics 仍为 adapter 层，runtime / memory / output / corpus / vector / frontend 均未启动。

`kernel_state_machine_1_2.py`：KERNEL-STATE-MACHINE-1.2 receipt，确认 KernelState / KernelStepInput / KernelStepResult / run_kernel_step 已形成连续状态机，competition step 可提交，gate-ready collapse / regroup 可进入 post state，q 守恒，operator authority 全程使用，runtime / memory / output / corpus / vector / frontend 均未启动。

`kernel_state_machine_1_2_close.py`：KERNEL-STATE-MACHINE-1.2.close receipt，用于确认 Kernel 1.2 状态机第一段收口，不新增动力学逻辑。

`kernel_collapse_regroup_path_1_3.py`：KERNEL-COLLAPSE-REGROUP-PATH-1.3 receipt，确认 collapse / regroup 已从 step 内部 helper 硬化为 kernel 主路径，并被 run_kernel_step 的 collapse 分支实际调用。

`kernel_collapse_regroup_path_1_3_close.py`：KERNEL-COLLAPSE-REGROUP-PATH-1.3.close receipt，用于确认 Kernel 1.3 collapse / regroup 主路径硬化收口，不新增动力学逻辑。

`kernel_transition_observation_1_4.py`：KERNEL-TRANSITION-OBSERVATION-1.4 receipt，确认 Kernel transition observation 第一版已实现，可将 KernelStepResult 转换为只读观察摘要。

`kernel_transition_observation_1_4_close.py`：KERNEL-TRANSITION-OBSERVATION-1.4.close receipt，用于确认 Kernel 1.4 transition observation 收口，不新增 observation 逻辑。

`kernel_observation_wir_projection_1_5.py`：KERNEL-OBSERVATION-WIR-PROJECTION-1.5 receipt，确认 kernel transition observation 可投影为 WIR projection。

`kernel_observation_wir_projection_1_5_close.py`：KERNEL-OBSERVATION-WIR-PROJECTION-1.5.close receipt，用于确认 Kernel 1.5 observation → WIR projection 收口，不新增 projection 逻辑。

`kernel_observation_wir_verifier_1_6.py`：KERNEL-OBSERVATION-WIR-VERIFIER-1.6 receipt，确认 kernel observation WIR projection verifier 已实现。

`kernel_observation_wir_verifier_1_6_close.py`：KERNEL-OBSERVATION-WIR-VERIFIER-1.6.close receipt，用于确认 Kernel 1.6 observation WIR projection verifier 收口，不新增 verifier 逻辑。

`kernel_verified_wir_handoff_1_7.py`：KERNEL-VERIFIED-WIR-HANDOFF-1.7 receipt，确认 kernel verified WIR handoff envelope 已实现。

`kernel_verified_wir_handoff_1_7_close.py`：KERNEL-VERIFIED-WIR-HANDOFF-1.7.close receipt，用于确认 Kernel 1.7 verified WIR handoff envelope 收口，不新增 handoff 逻辑。

`kernel_spine_readiness_1_8_close.py`：KERNEL-SPINE-READINESS-1.8.close receipt，用于确认 Kernel 主链总收口，后续 runtime / memory / WIR 接线从 verified handoff envelope 开始。

`runtime_control_4_close.py`：收口 RuntimeControl 4.0–4.2，确认 verified handoff read view → context → side-effect-free decision 链闭合。

`memory_5_close.py`：收口 Memory 5.0–5.5，确认 commit / store / index / recall / runtime bias handoff 链闭合。

`runtime_bias_read_6_0.py`：确认 runtime 能读取 MemoryRuntimeBiasHandoffEnvelope 作为只读 bias side channel。

`runtime_bias_consume_6_1.py`：确认 memory bias 被消费成 weak RuntimeBiasPrior。

`runtime_bias_trace_6_2.py`：确认 bias prior 进入 RuntimeDecision 旁路 trace，decision 不变。

`runtime_bias_priority_6_3.py`：确认 bias trace 生成 weak priority hint，guard 不被 override。

`runtime_bias_ranking_6_4.py`：确认 priority hint 形成 candidate ranking view，decision 不变。

`runtime_bias_selector_preview_6_5.py`：确认 selector 可预览 ranking view，但 selector_adopted_ranking = False。

`runtime_bias_6_close.py`：收口 Runtime Bias 6.0–6.5，确认 Memory → Runtime bias 回流链已经接到 selector preview 层。

`runtime_bias_handoff_continuity_7_0.py`：真实 Memory 5.5 handoff continuity，证明 Runtime 读取的是真实生成的 handoff envelope。

`runtime_bias_selector_weak_adoption_7_1.py`：selector weak adoption，让 selector 第一次采用 memory bias ranking，但仅限于 candidate ordering。

`runtime_bias_adoption_trace_7_2.py`：adoption influence trace，记录 7.1 weak adoption 的影响痕迹，为 anti-monopoly guard 提供输入。

`runtime_bias_anti_monopoly_guard_7_3.py`：anti-monopoly guard，判断 memory activation 是否仍在轻偏置范围内，防止旧吸引子垄断。

`runtime_bias_pressure_candidate_7_4.py`：验证 7.4 pressure candidate close，生成 memory_activation_light_pressure 候选。

`runtime_bias_multi_cycle_dry_run_7_5.py`：验证 7.4 pressure candidate 可从 cycle_0 携带到 cycle_1 dry read context，但不影响 next decision。

`runtime_bias_7_close.py`：收口 Runtime Bias 7.0–7.5，确认 7.x 链条完整，8.x 入口 ready，next decision influence 仍关闭。

## 当前主线 receipt

当前主线已经推进到：

```text
RUNTIME-BIAS-7.close
```

运行：

```bash
python -m weilan.receipts.runtime_bias_7_close
```

关键字段：

```text
source_kernel_transition_observation_1_4_ready
source_kernel_collapse_regroup_path_1_3_close_ready
transition_observation_ready
step_observation_created
transition_observation_created
carrier_delta_observation_created
event_observation_created
guard_observation_created
observation_is_read_only
observation_payload_ref_only
q_conserved_observed
competition_observed
collapse_regroup_observed
operator_authority_observed
holder_transition_observed
no_full_state_payload_copied
runtime_not_started
memory_not_written
output_not_created
corpus_not_loaded
vector_not_connected
frontend_not_started
kernel_transition_observation_1_4_close_ready
```

## semantic_dynamics receipt 当前覆盖范围

`semantic_dynamics.py` 覆盖到 `SEMANTIC-DYNAMICS-1.8`。

`semantic_dynamics_1_close.py` 覆盖第一段完整收口：

```text
SemanticAttractorItem
→ SemanticCarrier
→ q normalization
→ competition readout
→ collapse readiness
→ collapse candidate
→ collapse shadow transition
→ gated real overlay collapse
→ regroup candidate schema
→ next competition readout
→ effective delta yield gate
→ perturbation reactivation
→ single-cycle closure
→ multi-cycle dry run
→ cycle control summary
→ first segment close
```

## WIR-SEMANTIC-SPINE receipt 当前覆盖范围

```text
SEMANTIC-DYNAMICS-1.close
→ WIR-SEMANTIC-SPINE-2.0 mapping plan
→ WIR-SEMANTIC-SPINE-2.1 in-memory WIR state
→ WIR-SEMANTIC-SPINE-2.2 serializable WIR dump
→ WIR-SEMANTIC-SPINE-2.3 read-only dump verifier
→ WIR-SEMANTIC-SPINE-2.close
```

## KERNEL-DYNAMICS-CORE receipt 当前覆盖范围

```text
KERNEL-DYNAMICS-CORE-3.0
pure Carrier input
→ ExistenceBudget normalization
→ CompetitionField readout
→ HolderState readout
→ CollapseGateDecision readout
→ KernelCycleDecision

KERNEL-DYNAMICS-CORE-3.1
primary operator contract
→ CompetitionOperator advantage readout
→ OligarchDetector multi-factor readout
→ CollapseGate attractor switch readout
→ RegroupContractReader identity-break trace contract

KERNEL-DYNAMICS-CORE-3.2
competition / oligarch / pressure dry run
→ advantage-based conserved q transfer
→ holder persistence
→ pressure accumulation
→ pressure feedback into advantage
→ collapse attractor readout

KERNEL-DYNAMICS-CORE-3.3
collapse / trace / regroup / next competition dry run
→ CollapseEvent discrete jump
→ active holder identity break
→ TraceState weak lineage
→ RegroupEvent
→ next CompetitionField

KERNEL-DYNAMICS-CORE-3.4
semantic_dynamics kernel adapter alignment
→ SemanticCarrier
→ kernel Carrier
→ kernel competition / collapse / regroup dry run
→ semantic lineage weak trace readout

KERNEL-DYNAMICS-CORE-3.5
kernel dynamics WIR projection
→ KernelCompetitionDryRunResult
→ KernelCollapseRegroupResult
→ SemanticKernelAdapterResult
→ WirState
→ WirDump
→ WirVerifier
```

当前边界：不启动 runtime，不写 memory，不创建 output，不读取 corpus，不连接 vector，不接 frontend。

## KERNEL-STATE-MACHINE receipt 当前覆盖范围

```text
KERNEL-AUTHORITY-1.1.close
→ KernelState
→ KernelStepInput
→ run_kernel_step
→ KernelStepResult
→ post KernelState
```

1.2 证明的是：kernel 不再只是一轮 readout / dry-run helper，而是具备可连续调用的状态机入口。dry_run / regroup_run 后续可继续作为 probe / receipt helper，但主状态推进入口应收敛到 `run_kernel_step`。

## KERNEL-COLLAPSE-REGROUP-PATH receipt 当前覆盖范围

```text
KERNEL-STATE-MACHINE-1.2.close
→ apply_kernel_collapse_regroup_path
→ run_kernel_step collapse branch
```

1.3 证明的是：collapse / regroup 已从 `step.py` 内部临时 helper 提升为 kernel 主路径，且 `run_kernel_step` 的 collapse 分支实际使用该路径。

## 与日志和 README 的分工

`logs/` 采用一日一志模式，记录阶段时间线、当前状态和下一步。

各目录 README 记录目录职责、核心文件、接口边界和禁止越界的契约。

本目录 receipt 只生成和展示运行事实。不要把长期规划、理论展开或目录说明写进 receipt 输出。

## 使用方式

运行当前 1.3 receipt：

```bash
python -m weilan.receipts.kernel_collapse_regroup_path_1_3
```

运行 1.2 close receipt：

```bash
python -m weilan.receipts.kernel_state_machine_1_2_close
```

运行 1.2 receipt：

```bash
python -m weilan.receipts.kernel_state_machine_1_2
```

运行 1.1.close receipt：

```bash
python -m weilan.receipts.kernel_authority_1_1_close
```

运行 3.close receipt：

```bash
python -m weilan.receipts.kernel_dynamics_core_3_close
```
