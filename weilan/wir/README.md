# wir

本目录保存 WIR：WeiLan Intermediate Representation，微澜中间表示。

WIR 不是旧 WIR-SPINE-MAP 的 Python readout，也不是自然语言总结。

WIR 是微澜自己的结构中间语言，用来表达 object / relation / operator / event / guard / state / dump / verifier。

## 核心定位

WIR 首先表达 kernel 闭环，不首先表达语言管线。

语言、语义、记忆、输出、反馈都可以转写为 WIR，但它们必须先能落到 kernel 的通用运行语法：

```text
Carrier
→ ExistenceBudget
→ CompetitionOperator
→ Holder / OligarchState
→ PressureState
→ CollapseGate
→ CollapseEvent
→ TraceState
→ RegroupOperator
→ NextCompetition
→ Readout
```

Python 是当前工程载体；WIR 是微澜未来可读、可验证、可运行、可自修改的结构载体。

## 当前判断

`WIR-KERNEL` 已完成最小 kernel → WIR 投影和 dump。

`SEMANTIC-DYNAMICS-1.close` 已完成语义动力学 overlay 第一段。

`WIR-SEMANTIC-SPINE-2.close` 已完成：

```text
SEMANTIC-DYNAMICS-1.close
→ WIR-SEMANTIC-SPINE-2.0 mapping plan
→ WIR-SEMANTIC-SPINE-2.1 in-memory WIR state
→ WIR-SEMANTIC-SPINE-2.2 serializable WIR dump
→ WIR-SEMANTIC-SPINE-2.3 read-only dump verifier
→ WIR-SEMANTIC-SPINE-2.close
```

`KERNEL-DYNAMICS-CORE-3.5` 已把当前 kernel dynamics core 投影为 WIR state / dump / verifier。

`KERNEL-DYNAMICS-CORE-3.6` 已完成 kernel / semantic_dynamics / WIR 三层职责归位。

`KERNEL-DYNAMICS-CORE-3.close` 已收口 kernel dynamics core 第一段。

## KERNEL-DYNAMICS-CORE-3.5 当前文件

```text
kernel_dynamics_projection.py  # 3.5 kernel dynamics core → WIR state / dump / verifier
```

3.5 覆盖：

```text
KernelCompetitionDryRunResult
→ KernelCollapseRegroupResult
→ SemanticKernelAdapterResult
→ WirState
→ WirDump
→ WirVerifier
```

3.5 表达：

```text
kernel competition dry run
kernel collapse / trace / regroup
kernel next competition
semantic kernel adapter projection
semantic lineage weak trace
legacy semantic collapse / regroup boundary
runtime / memory / output boundary
```

## KERNEL-DYNAMICS-CORE-3.6 当前文件

```text
kernel_dynamics_projection.py  # 3.5/3.6 kernel dynamics core → WIR state / dump / verifier
```

3.6 是 structure alignment cleanup，不新增动力学机制。

## WIR-SEMANTIC-SPINE-2 当前文件

```text
semantic_spine_plan.py      # 2.0 semantic dynamics → WIR mapping plan
semantic_spine_state.py     # 2.1 mapping plan → in-memory WIR state
semantic_spine_dump.py      # 2.2 WIR state → serializable WIR dump
semantic_spine_verifier.py  # 2.3 read-only WIR dump verifier
```

## 当前 semantic WIR 统计

```text
total: 65
object: 15
relation: 12
operator: 13
event: 13
guard: 12
```

## 核心词表

`WirObject` 优先表达：

```text
carrier
existence_budget
holder
oligarch_state
pressure_state
trace
readout
semantic_carrier
semantic_overlay
competition_field_snapshot
semantic_projected_kernel_carrier
semantic_kernel_adapter_projection
collapse_candidate
regroup_candidate
next_competition_readout
cycle_control_summary
```

`WirRelation` 优先表达：

```text
carried_by
competes_with
holds
suppresses
accumulates_pressure
collapses_from
leaves_trace
regroups_from
regroups_into
opens_next_competition
projects_to
semantic_lineage_preserved_by
guarded_by
yields_to
reactivated_by
continues_as
```

`WirOperator` 优先表达：

```text
normalize
compete
detect_oligarch
collapse_gate
collapse
emit_trace
regroup
next_competition
semantic_project_to_kernel
readout
yield_gate
perturb
close_cycle
run_dry_cycle
```

`WirEvent` 优先表达：

```text
semantic_projected_to_kernel
competition_step
holder_formed
holder_persisted
pressure_accumulated
collapse_ready_observed
collapse_triggered
trace_emitted
regroup_created
next_competition_opened
yield_allowed
difference_reentered
cycle_closed
multi_cycle_completed
```

`WirGuard` 优先表达：

```text
total_q_conserved
void_blocked
collapse_is_discrete_jump
old_identity_not_continued
old_active_holder_identity_not_continued
trace_not_direct_holder
semantic_lineage_ref_preserved
legacy_semantic_collapse_not_used_as_primary
legacy_semantic_regroup_not_used_as_primary
semantic_memory_not_mutated
semantic_memory_not_written
runtime_not_started
corpus_not_loaded
output_not_created
real_holder_not_selected
real_competition_not_committed
memory_write_control_not_started
output_control_not_started
```

## 空无工程化在 WIR 中的位置

空无不能成为 `WirObject`。

空无只作为 `WirGuard` / boundary condition 表达：

```text
void_blocked
has_carrier
has_difference
has_transfer_effect
```

它不阻止微澜表达、试探性语言或自说自话；它只决定某个候选能否稳定化、写入 memory 或成为 committed structure。

## WIR-SEMANTIC-SPINE-2 边界

这一段只做结构转写、state、dump 和 verifier。

它覆盖：

```text
SemanticCarrier
SemanticDynamicsOverlay
CompetitionReadout
CollapseReadiness
CollapseCandidate
GatedCollapseApply
RegroupCandidate
NextCompetitionReadout
YieldGate
Perturbation
CycleClosure
MultiCycleDryRun
CycleControlSummary
```

它不启动 runtime，不写 memory，不创建 output，不接 corpus，不接 vector，不接 frontend。

## KERNEL-DYNAMICS-CORE-3.5 边界

这一段只做 kernel dynamics core 的 WIR 表达、dump 和 verifier。

它覆盖：

```text
3.2 competition / pressure dry run
3.3 collapse / trace / regroup / next competition
3.4 semantic kernel adapter alignment
```

它不新增动力学，不启动 runtime，不写 memory，不创建 output，不接 corpus，不接 vector，不接 frontend。

## 当前边界

这里不负责读取语料，也不直接修改 core memory。

后续 kernel、memory、semantic_dynamics、runtime、output、feedback 的运行对象都应能被转写为 WIR 结构。

WIR 的价值不是多一层 schema，而是把对象、关系、演化、约束、验证和运行契约从 Python 里抽出来，降低漂移风险，并为后续 WIR-runtime 和自修改准备结构语言。

## 下一主干

下一主干是：

```text
KERNEL-DYNAMICS-CORE-3.close
```

下一步收口 kernel dynamics core 第一段，不启动 runtime。
