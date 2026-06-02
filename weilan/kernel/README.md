# kernel

本目录保存微澜底层动力学契约。

kernel 不是某个旧模拟的复刻，也不是语义层专用工具。它保存的是从旧元量子竞争层抽象出来的通用发动机原理。

长期原理契约见：`KERNEL-PRINCIPLE-CONTRACT.md`。

## 核心链条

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

## 四个一级算子

`CompetitionOperator`：在总存在量守恒前提下放大可承载差异。竞争不是任意加权，而是 q / 结构支撑 / 记忆复现 / 当前场匹配 / pressure 共同作用下的守恒式选择。

`OligarchDetector`：识别持续超额持有并压缩多样性的主导结构。寡头不是单纯 q 最大，而是强、持续强、压制其他 carrier、降低后续生成多样性。

`CollapseGate`：判断主导结构是否从生成结构转为压制结构。当继续持有不再产生结构，而开始制造垄断、重复、空转时，collapse 吸引子接管。

`RegroupOperator`：执行 collapse 后的分散重组。旧 active identity 断裂，trace 弱保留，新 carrier 重新进入竞争。trace 只能作为 lineage / weak seed / constraint，不能直接复活旧 holder。

## 当前主线状态

当前 kernel 主线已经完成到：

```text
KERNEL-SPINE-READINESS-1.8.close
```

闭合链条：

```text
KERNEL-DYNAMICS-CORE-3.close
→ KERNEL-AUTHORITY-1.1.close
→ KERNEL-STATE-MACHINE-1.2.close
→ KERNEL-COLLAPSE-REGROUP-PATH-1.3.close
→ KERNEL-TRANSITION-OBSERVATION-1.4.close
→ KERNEL-OBSERVATION-WIR-PROJECTION-1.5.close
→ KERNEL-OBSERVATION-WIR-VERIFIER-1.6.close
→ KERNEL-VERIFIED-WIR-HANDOFF-1.7.close
→ KERNEL-SPINE-READINESS-1.8.close
```

## 当前对象与入口

当前已有对象和入口包括：

```text
ExistenceBudget
Carrier
CompetitionField
HolderState
PressureState
OligarchState
DynamicsState
CompetitionTransition
CollapseGateDecision
CollapseEvent
TraceState
RegroupTransition
RegroupEvent
VoidGuard
ConservationGuard
CompetitionOperator
OligarchDetector
CollapseGate
RegroupContractReader
KernelState
KernelStepInput
KernelStepResult
run_kernel_step
apply_kernel_collapse_regroup_path
observe_kernel_step_transition
project_kernel_observation_to_wir
verify_kernel_observation_wir_projection
build_kernel_verified_wir_handoff
run_kernel_smoke
```

## 阶段职责

`KERNEL-DYNAMICS-CORE-3.close` 收口 kernel dynamics core 第一段：cycle contract、primary operators、competition / pressure dry run、collapse / trace / regroup / next competition、semantic adapter alignment、kernel dynamics WIR projection。

`KERNEL-AUTHORITY-1.1.close` 确认 kernel cycle 使用 `CompetitionOperator / OligarchDetector / CollapseGate / RegroupContractReader` 作为 operator authority，旧 threshold gate 不再作为 primary path。

`KERNEL-STATE-MACHINE-1.2.close` 确认 kernel 不再只是 readout / dry-run helper，而是有 `KernelState → run_kernel_step → KernelStepResult → post KernelState` 的连续状态机入口。

`KERNEL-COLLAPSE-REGROUP-PATH-1.3.close` 确认 collapse / regroup 已从 `step.py` 内部 helper 硬化为 kernel 主路径，且 `run_kernel_step` 的 collapse 分支实际调用该路径。

`KERNEL-TRANSITION-OBSERVATION-1.4.close` 确认 kernel step transition 可以生成只读、payload-ref-only 的观察摘要，不复制完整 state，不参与动力学裁决。

`KERNEL-OBSERVATION-WIR-PROJECTION-1.5.close` 确认 transition observation 可投影为 WIR object / relation / event / guard。

`KERNEL-OBSERVATION-WIR-VERIFIER-1.6.close` 确认 observation WIR projection 可被 verifier 读取和校验。

`KERNEL-VERIFIED-WIR-HANDOFF-1.7.close` 确认已形成 verified WIR handoff envelope，可作为后续 Runtime / WIR runtime 接入入口。

`KERNEL-SPINE-READINESS-1.8.close` 汇总 1.1.close 到 1.7.close，确认 kernel 主链第一段收口。

## Kernel smoke

`kernel_smoke.py` 是 kernel 旁路空跑验证入口，不属于 runtime 主链。

运行：

```bash
python -m weilan.kernel.kernel_smoke
```

验证范围：

```text
1. 普通 competition 分支：
   - run_kernel_step 可执行 competition_step。
   - CompetitionTransition 存在。
   - q_conserved = True。
   - transfer_mode = conserved_advantage_field_transfer。
   - pre_difference_score / post_difference_score 可读。
   - positive_advantage_keys / negative_advantage_keys / advantage_spread 可读。

2. collapse/regroup 分支：
   - collapse_ready 可触发。
   - CollapseEvent / TraceState / RegroupEvent 可生成。
   - 旧 holder identity 不继续。
   - trace 不直接成为 holder。
   - regroup_distribution_valid = True。
   - max_q_reduced / effective_count_not_decreased / entropy_not_decreased 可读。
```

当前本地空跑结果：

```text
kernel_import_ok = True
competition_smoke_ok = True
collapse_regroup_smoke_ok = True
q_conserved = True
transition_fields_present = True
regroup_distribution_fields_present = True
regroup_distribution_valid = True
runtime_not_started = True
memory_not_written = True
output_not_created = True
corpus_not_loaded = True
vector_not_connected = True
frontend_not_started = True
nan_or_inf_found = False
```

该 smoke 不启动 runtime，不读 corpus，不写 memory，不创建 output，不接 vector，不碰 semantic/frame/frontend。

## 守恒与空无边界

总存在量必须守恒。差异、活性、pressure、支撑关系可以变化，但 q 只能重分配，不能任意漂移。

空无不作为对象建模。一个候选要进入稳定结构，至少需要：

```text
has_carrier
has_difference
has_transfer_effect
```

没有承载、没有差异、没有转移影响的内容，不形成稳定对象，不沉淀为吸引子。

## 当前边界

这里不处理语料，不处理语义标签，不处理 checkpoint / vector / runtime-direct。

高层对象进入动力学前，必须先能投影为 carrier。

`semantic_dynamics`、memory、language、output、feedback 等后续层，都应是 kernel 闭环在不同 carrier 上的投影，不应定义独立于 kernel 的底层竞争 / collapse / regroup 逻辑。

当前 kernel 主链已收口，后续不继续在 kernel 层扩张新机制。下一步从 verified WIR handoff envelope 接入 Runtime / WIR runtime。

## 当前 receipt

运行：

```bash
python -m weilan.receipts.kernel_spine_readiness_1_8_close
```

关键字段：

```text
source_kernel_authority_1_1_close_ready
source_kernel_state_machine_1_2_close_ready
source_kernel_collapse_regroup_path_1_3_close_ready
source_kernel_transition_observation_1_4_close_ready
source_kernel_observation_wir_projection_1_5_close_ready
source_kernel_observation_wir_verifier_1_6_close_ready
source_kernel_verified_wir_handoff_1_7_close_ready
kernel_authority_ready
kernel_state_machine_ready
kernel_collapse_regroup_ready
kernel_transition_observation_ready
kernel_wir_projection_ready
kernel_wir_verifier_ready
kernel_verified_handoff_ready
q_conservation_preserved
operator_authority_preserved
payload_ref_only_preserved
runtime_not_started
memory_not_written
output_not_created
corpus_not_loaded
vector_not_connected
frontend_not_started
kernel_spine_readiness_1_8_close_ready
```
