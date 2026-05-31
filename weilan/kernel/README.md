# kernel

本目录保存微澜底层动力学契约。

kernel 不是某个旧模拟的复刻，也不是语义层专用工具。它保存的是从旧元量子竞争层抽象出来的通用发动机原理。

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

## 当前对象

当前已有对象：

- `ExistenceBudget`
- `Carrier`
- `CompetitionField`
- `HolderState`
- `PressureState`
- `OligarchState`
- `DynamicsState`
- `CompetitionTransition`
- `CollapseGateDecision`
- `CollapseEvent`
- `TraceState`
- `RegroupTransition`
- `RegroupEvent`
- `VoidGuard`
- `ConservationGuard`

## KERNEL-DYNAMICS-CORE-3.0

`KERNEL-DYNAMICS-CORE-3.0` 已新增最小 kernel cycle contract。

新增文件：

```text
cycle.py
```

新增对象：

```text
KernelCycleInput
KernelCycleState
KernelCycleDecision
KernelCycleResult
```

新增最小 operator：

```text
build_kernel_competition_field
read_kernel_holder_state
read_kernel_collapse_gate
build_kernel_next_cycle_decision
run_kernel_cycle_contract
```

3.0 的闭环是：

```text
pure Carrier input
→ ExistenceBudget normalization
→ CompetitionField readout
→ HolderState readout
→ CollapseGateDecision readout
→ KernelCycleDecision
```

这一段只提取 kernel cycle contract，不启动 runtime，不写 memory，不创建 output，不接 corpus / vector / frontend。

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

## 当前 receipt

运行：

```bash
python -m weilan.receipts.kernel_dynamics_core_3_0
```

关键字段：

```text
kernel_cycle_contract_ready
q_conserved
void_boundary_valid
competition_field_built
holder_state_readable
collapse_gate_readable
next_cycle_decision_ready
semantic_specific_logic_not_required
kernel_dynamics_core_3_0_ready
```
