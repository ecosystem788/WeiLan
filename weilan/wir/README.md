# wir

本目录保存 WIR：WeiLan Intermediate Representation，微澜中间表示。

WIR 不是旧 WIR-SPINE-MAP 的 Python readout。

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
projects_to
guarded_by
```

`WirOperator` 优先表达：

```text
normalize
compete
detect_oligarch
collapse_gate
collapse
regroup
readout
```

`WirEvent` 优先表达：

```text
competition_step
holder_formed
pressure_accumulated
collapse_triggered
trace_emitted
regroup_created
next_cycle_opened
```

`WirGuard` 优先表达：

```text
total_q_conserved
void_blocked
old_identity_not_continued
trace_not_direct_holder
semantic_memory_not_mutated
runtime_not_started
corpus_not_loaded
```

## 当前边界

这里不负责读取语料，也不直接修改 core memory。

后续 kernel、memory、semantic_dynamics 的运行对象都应能被转写为 WIR 结构。

WIR 的价值不是多一层 schema，而是把对象、关系、演化、约束、验证和运行契约从 Python 里抽出来，降低漂移风险，并为后续 WIR-runtime 和自修改准备结构语言。
