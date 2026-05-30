# PROJECT LOG 20260530 NEXT PLAN

本文件是 20260530 的接续日志，记录今天讨论后形成的大规划、下一窗口入口和关键边界。

`PROJECT_LOG.md` 仍是主日志。本文件只补充下一阶段计划，避免把长规划和目录职责重复写入 README。

## 当前完成状态

当前已完成：

```text
SEMANTIC-DYNAMICS-1.close
```

已闭合内容：

```text
SemanticAttractorItem
→ SemanticCarrier
→ SemanticDynamicsOverlay
→ q normalization
→ competition / pressure / entropy readout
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

第一段结论：语义动力学 overlay 第一段已收口，可复现命令为：

```bash
python -m weilan.receipts.semantic_dynamics_1_close
```

第一段仍保持边界：

```text
semantic_memory_not_mutated = True
runtime_not_started = True
corpus_not_loaded = True
output_not_created = True
real_holder_not_selected = True
real_competition_not_committed = True
memory_write_control_not_started = True
output_control_not_started = True
```

## 今日关键路线判断

今天讨论后，大路线从：

```text
SEMANTIC-DYNAMICS-1.close
→ RUNTIME-CONTROL
```

修正为：

```text
SEMANTIC-DYNAMICS-1.close
→ WIR-SEMANTIC-SPINE-2.close
→ RUNTIME-CONTROL-3.close
→ MEMORY-WRITE-GATE-4.close
→ OUTPUT-CANDIDATE-5.close
→ FEEDBACK-REENTRY-6.close
→ CORPUS-RECALL-7.close
→ FRONTEND-API-8.close
→ SCALE-STABILITY-9.close
```

原因：WIR 是微澜自己的结构中间语言。runtime 后续不应直接绑定 semantic_dynamics 的 Python 内部对象，而应读取 WIR state / WIR dump / WIR verifier。

## WIR 的当前定位

WIR = WeiLan Intermediate Representation / 微澜中间表示。

WIR 不是自然语言总结，也不是普通 Python 代码。它负责把微澜中的对象、关系、演化、约束、验证和运行契约从 Python 中抽出来，成为未来 runtime、memory、output、feedback、frontend 和自修改的共同结构语言。

当前 `WIR-KERNEL` 已完成最小 kernel → WIR 投影和 dump。

下一步要做的是：

```text
WIR-SEMANTIC-SPINE-2
```

它不是重做旧 WIR-0.1～0.7，也不是恢复旧单文件主链。旧 WIR 文档和旧过程文件只作为概念参考和机制来源。当前工程基底仍是 `weilan/` 目录化新主线。

## WIR-SEMANTIC-SPINE-2 任务边界

这一段只做结构转写、dump 和 verifier。

它要把 `SEMANTIC-DYNAMICS-1.close` 的闭合链条转写为 WIR：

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
VoidGuard
ConservationGuard
```

它应输出：

```text
WIR semantic object mapping
WIR semantic relation mapping
WIR semantic operator mapping
WIR semantic event mapping
WIR semantic guard mapping
semantic dynamics WIR state
semantic dynamics WIR dump
semantic dynamics WIR verifier
WIR-SEMANTIC-SPINE-2 receipt
```

这一段不启动 runtime，不写 memory，不创建 output，不接 corpus，不接 vector，不做 frontend。

## 空无工程化的固定口径

根目录《元寂计划》中的定义要保持：

```text
空无不作为一个对象被建模，而作为“无承载、无差异、无转移影响”的边界条件存在。
```

因此：

```text
空无不能成为 WirObject
空无只能作为 WirGuard / boundary condition
void_blocked 是 guard，不是 object
```

`VoidGuard` 的职责不是阻止微澜表达。

微澜可以表达、试探性表达、自说自话、谈“空无”、产生临时语言扰动。

`VoidGuard` 只判断一个候选能不能：

```text
稳定化
写入 memory
成为 committed structure
长期影响 feedback tendency
```

准确边界：

```text
表达层：允许
稳定化：需要 VoidGuard
记忆写入：需要 VoidGuard
结构提交：需要 VoidGuard
反馈改变长期倾向：需要 VoidGuard
```

## 后续阶段概览

### WIR-SEMANTIC-SPINE-2

把 semantic dynamics 第一段转写为 WIR state / dump / verifier。

### RUNTIME-CONTROL-3

建立 RuntimeState / RuntimeTick / RuntimeDecision，让系统知道 continue、yield、wait_for_difference、ready_for_memory_gate、ready_for_output_gate。

### MEMORY-WRITE-GATE-4

建立 MemoryWriteCandidate 和写入准入。这里是空无工程化真正落地的核心位置：has_carrier、has_difference、has_transfer_effect、source_trace_ready、q_conserved、runtime_decision_allowed。

### OUTPUT-CANDIDATE-5

先生成 output candidate，不直接做自然语言大输出。输出必须来自 runtime state / WIR state / memory support，不由外部 renderer 替微澜判断。

### FEEDBACK-REENTRY-6

反馈不直接改 stable memory，而是作为差异重入，影响 bias、readiness、recall priority 或 perturbation candidate。

### CORPUS-RECALL-7

受控接回语料、compact、recall、vector。vector 只作为 recall acceleration port，不作为语义判断者。

### FRONTEND-API-8

前端先做观察面板，不直接控制核心。前端读取 WIR dump、runtime summary、memory overview、semantic cycle status、receipt dashboard。

### SCALE-STABILITY-9

做 checkpoint / resume、中等规模 corpus、长时间运行、异常恢复、drift guard。目标不是盲目跑大，而是跑大后不漂移、不乱写、不乱输出、不丢 source trace。

## 下一窗口建议入口

下一窗口优先讨论：

```text
WIR-SEMANTIC-SPINE-2.0
```

建议第一步：

```text
新建 semantic dynamics → WIR 的 projection plan / mapping receipt
```

不要直接开始 runtime，不要直接扩容，不要直接前端。

下一窗口先读：

```text
PROJECT_LOG.md
PROJECT_LOG_20260530_NEXT_PLAN.md
weilan/README.md
weilan/wir/README.md
weilan/semantic_dynamics/README.md
```
