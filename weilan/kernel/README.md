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
- `KernelCycleInput`
- `KernelCycleState`
- `KernelCycleDecision`
- `KernelCycleResult`
- `AdvantageReadout`
- `CompetitionOperatorReadout`
- `OligarchReadout`
- `AttractorStrengthReadout`
- `RegroupContract`
- `KernelCompetitionDryRunConfig`
- `KernelCompetitionDryRunStep`
- `KernelCompetitionDryRunResult`
- `KernelCollapseRegroupConfig`
- `KernelCollapseRegroupResult`

## KERNEL-DYNAMICS-CORE-3.0

`KERNEL-DYNAMICS-CORE-3.0` 新增最小 kernel cycle contract。

新增文件：

```text
cycle.py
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

## KERNEL-DYNAMICS-CORE-3.1

`KERNEL-DYNAMICS-CORE-3.1` 新增 primary operator contract。

新增文件：

```text
operators.py
```

3.1 把四个一级算子正式放入 kernel：

```text
CompetitionOperator
OligarchDetector
CollapseGate
RegroupContractReader
```

3.1 的核心不是多步 dry run，而是把竞争、寡头、崩溃、分散的抽象边界先立稳。

`CompetitionOperator` 不只读取 q，而是读取 advantage：

```text
q_advantage
structural_support
recurrence_support
field_match
pressure_penalty
void_penalty
```

`OligarchDetector` 不使用单一 q 阈值，而是读取：

```text
dominance
persistence
suppression
diversity_loss
pressure
stagnation
```

`CollapseGate` 不使用直接阈值，而是读取两个吸引子：

```text
competition_attractor_strength
collapse_attractor_strength
```

`RegroupContractReader` 先定义分散重组契约，不执行 regroup：

```text
old_identity_not_continued
trace_weakly_preserved
trace_not_direct_holder
regroup_required_after_collapse
next_competition_required
old_holder_reuse_blocked
```

3.1 不执行 collapse apply，不执行 regroup，不启动 runtime，不写 memory，不创建 output，不接 corpus / vector / frontend。

## KERNEL-DYNAMICS-CORE-3.2

`KERNEL-DYNAMICS-CORE-3.2` 新增 competition / oligarch / pressure dry run。

新增文件：

```text
dry_run.py
```

3.2 的纯 carrier 多步链条是：

```text
Carrier field
→ ExistenceBudget normalization
→ CompetitionField readout
→ HolderState readout
→ CompetitionOperator advantage readout
→ advantage-based conserved q transfer
→ holder persistence update
→ pressure accumulation
→ pressure feedback into advantage
→ OligarchDetector readout
→ CollapseGate attractor readout
```

3.2 只推进竞争、持有、压力、寡头读出和 collapse gate 读出。

3.2 不执行 collapse apply，不发出 trace，不执行 regroup，不接 semantic_dynamics，不启动 runtime。

## KERNEL-DYNAMICS-CORE-3.3

`KERNEL-DYNAMICS-CORE-3.3` 新增 collapse / trace / regroup / next competition dry run。

新增文件：

```text
regroup_run.py
```

3.3 的 kernel-only 链条是：

```text
3.2 competition-pressure dry run
→ collapse_ready step
→ CollapseEvent discrete jump
→ active holder identity break
→ TraceState weak lineage
→ RegroupEvent
→ more dispersed carrier field
→ next CompetitionField
→ next HolderState readout
```

3.3 的身份边界：

```text
active holder identity 断裂
semantic / structural lineage 通过 trace_ref 弱保留
trace 可作为 regroup 材料
trace 不能直接复活旧 holder
```

3.3 可以在 dry run 中执行 collapse / regroup，但不接 semantic_dynamics，不启动 runtime，不写 memory，不创建 output。

## KERNEL-DYNAMICS-CORE-3.4

`KERNEL-DYNAMICS-CORE-3.4` 完成 semantic_dynamics adapter alignment。

3.4 的主线不是新增 kernel 算子，而是确认语义层可以通过 adapter 进入 kernel：

```text
SemanticCarrier
→ kernel Carrier
→ kernel competition / collapse / regroup dry run
→ semantic lineage weak trace readout
```

3.4 的边界：

```text
semantic_dynamics/kernel_adapter.py 是当前语义层进入 kernel 的入口
旧 semantic collapse / regroup 文件保留为 legacy reference
legacy semantic collapse / regroup 不作为 primary path
semantic memory 不写入
runtime 不启动
output 不创建
```

3.4 证明的是：语义层不再独立拥有底层 competition / collapse / regroup 主权，而是作为 kernel dynamics 的 projection / adapter / readout 层。

## KERNEL-DYNAMICS-CORE-3.5

`KERNEL-DYNAMICS-CORE-3.5` 完成 kernel dynamics WIR alignment。

3.5 的主线不是新增动力学，而是把 3.2 / 3.3 / 3.4 已跑通结果表达为 WIR：

```text
KernelCompetitionDryRunResult
→ KernelCollapseRegroupResult
→ SemanticKernelAdapterResult
→ WirState
→ WirDump
→ WirVerifier
```

3.5 的边界：

```text
weilan/wir/kernel_dynamics_projection.py 表达当前 kernel dynamics core
WIR 记录 object / relation / event / operator / guard
WIR dump 可序列化
WIR verifier 可读出 state / dump 计数
不新增 competition / collapse / regroup 动力学
runtime 不启动
memory 不写入
output 不创建
```

3.5 证明的是：kernel dynamics core 已可被 WIR 表达、dump 和 verify。

## KERNEL-DYNAMICS-CORE-3.close

`KERNEL-DYNAMICS-CORE-3.close` 是 kernel dynamics core 第一段收口。

3.close 确认 3.0–3.6 的完整链条已闭合：

```text
3.0 kernel cycle contract
3.1 primary operators
3.2 competition / pressure dry run
3.3 collapse / trace / regroup / next competition
3.4 semantic adapter alignment
3.5 WIR projection / dump / verifier
3.6 structure alignment cleanup
3.close first segment close
```

当前三层职责：

```text
kernel: 底层动力学主权层（dynamics authority）
semantic_dynamics: projection / adapter / readout 层
WIR: structure expression / dump / verifier 层
```

3.close 的处理原则：

```text
不新增动力学机制
不删除旧 semantic_dynamics 文件
kernel 是底层动力学主权层
semantic_dynamics 是 projection / adapter / readout 层
WIR 是 structure expression / dump / verifier 层
legacy semantic overlay 已标注
第一段完整闭合
```

3.close 证明的是：KERNEL-DYNAMICS-CORE-3.0–3.6 第一段已完整闭合，kernel / semantic_dynamics / WIR 三层职责一致。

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
python -m weilan.receipts.kernel_dynamics_core_3_close
```

关键字段：

```text
kernel_dynamics_core_3_chain_complete
kernel_cycle_contract_ready
primary_operator_contract_ready
competition_pressure_dry_run_ready
collapse_trace_regroup_next_competition_ready
semantic_kernel_adapter_ready
kernel_dynamics_wir_projection_ready
structure_alignment_cleanup_ready
kernel_layer_is_dynamics_authority
semantic_dynamics_is_adapter_layer
wir_is_structure_expression_layer
legacy_semantic_overlay_marked
runtime_not_started
memory_not_written
output_not_created
corpus_not_loaded
vector_not_connected
frontend_not_started
kernel_dynamics_core_3_close_ready
```
