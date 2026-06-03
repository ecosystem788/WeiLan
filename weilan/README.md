# weilan

本目录是微澜工程化新主线的代码根目录。

这里承载 kernel、WIR、memory、semantic_dynamics 和 receipts 的新骨架。

旧单文件主链和旧过程文件只作为历史参考、机制词典和后续 port 来源，不作为本目录基底。

## 核心运行架构

微澜当前新架构以 kernel 闭环为中心，而不是以某一条旧 Python pipeline 或某一个高层语义模块为中心。

核心链条固定为：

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

这条链来自旧元量子竞争层的抽象原则，不恢复旧 4000 步模拟代码作为主链。

旧 unit / q / fatigue / collapse / rebirth 的意义，是证明底层逻辑能跑；现在要把它提升为通用 kernel 契约：任何高层对象进入微澜动力学前，都必须先能投影为 carrier，并服从同一套守恒、竞争、持有、压力、collapse、trace、regroup、再竞争规则。

kernel 长期原理契约见：`kernel/KERNEL-PRINCIPLE-CONTRACT.md`。

## 当前主线状态

当前已完成到：

```text
RUNTIME-BIAS-7.close
```

当前已闭合链条：
```
text
kernel schema / guard
→ WIR kernel projection / dump
→ memory schema
→ semantic attractor projection
→ SEMANTIC-DYNAMICS-1.close
→ WIR-SEMANTIC-SPINE-2.close
→ KERNEL-DYNAMICS-CORE-3.close
→ KERNEL-AUTHORITY-1.1.close
→ KERNEL-STATE-MACHINE-1.2.close
→ KERNEL-COLLAPSE-REGROUP-PATH-1.3.close
→ KERNEL-TRANSITION-OBSERVATION-1.4.close
→ KERNEL-OBSERVATION-WIR-PROJECTION-1.5.close
→ KERNEL-OBSERVATION-WIR-VERIFIER-1.6.close
→ KERNEL-VERIFIED-WIR-HANDOFF-1.7.close
→ KERNEL-SPINE-READINESS-1.8.close
→ RUNTIME-CONTROL-4.close
→ MEMORY-5.close
→ RUNTIME-BIAS-6.close
→ RUNTIME-BIAS-HANDOFF-CONTINUITY-7.0
→ RUNTIME-BIAS-SELECTOR-WEAK-ADOPTION-7.1
→ RUNTIME-BIAS-ADOPTION-TRACE-7.2
→ RUNTIME-BIAS-ANTI-MONOPOLY-GUARD-7.3
→ RUNTIME-BIAS-PRESSURE-CANDIDATE-7.4
→ RUNTIME-BIAS-MULTI-CYCLE-DRY-RUN-7.5
→ RUNTIME-BIAS-7.close
```

`WIR-SEMANTIC-SPINE-2.close` 的作用是把已闭合的 semantic dynamics 第一段转写为 WIR 主干。当前 semantic WIR item 统计为 total=65，其中 object=15、relation=12、operator=13、event=13、guard=12。

`KERNEL-DYNAMICS-CORE-3.close` 收口 kernel dynamics core 第一段，确认 3.0–3.6 的完整链条已闭合，kernel / semantic_dynamics / WIR 三层职责一致。

`KERNEL-SPINE-READINESS-1.8.close` 收口 Kernel 主链第一段，确认 authority、state machine、collapse/regroup 主路径、transition observation、observation WIR projection、WIR verifier、verified handoff envelope 全链闭合。

Runtime 4 建立 verified handoff → read view → control-only decision。
Memory 5 建立 append-only memory / recall / runtime bias handoff。
Runtime Bias 6 建立 memory bias side channel → weak prior → decision trace → priority hint → ranking view → selector preview。
Runtime Bias 7.x 已收口：7.0 real continuity、7.1 weak adoption、7.2 influence trace、7.3 anti-monopoly guard、7.4 pressure candidate、7.5 multi-cycle dry run、7.close。7.x 证明 pressure candidate 可进入下一轮 dry read context，但仍不允许影响 next decision。

当前边界保留：

- `next_decision_influence_allowed = False`
- `next_decision_changed = False`
- `real_cycle_started = False`
- `runtime_execution_started = False`
- `memory_write_performed = False`
- `output_created = False`

Kernel 原理补强后，已新增 `kernel/kernel_smoke.py` 作为旁路 smoke。它只验证普通 competition 分支与 collapse/regroup 分支，不启动 runtime，不写 memory，不创建 output，不接 corpus / vector / frontend。当前本地结果为 `competition_smoke_ok=True`、`collapse_regroup_smoke_ok=True`、`q_conserved=True`、`regroup_distribution_valid=True`、`nan_or_inf_found=False`。

下一主干进入 Runtime / WIR runtime 接入线，从 `KernelVerifiedWirHandoffEnvelope` 开始做受控读取和 runtime decision。

## 未来路线

10.x Language Percept Frame：把当前语言输入、memory activation、semantic state、runtime state、output residue 合成同一语言帧，避免 output / feedback 从分散模块外挂读取。

## 一级目录职责

`kernel/`：底层动力学主权层（dynamics authority）。包括存在量守恒、carrier、competition field、holder / oligarch、pressure、collapse gate、collapse event、trace、regroup、next competition、VoidGuard、ConservationGuard。kernel 是底层动力学契约的唯一主权来源。

`wir/`：structure expression / dump / verifier 层。WeiLan Intermediate Representation，微澜中间表示。负责把 kernel、semantic_dynamics、memory、runtime、output、feedback 中的对象、关系、事件、operator、guard 转写为微澜结构语言，并支持 state / dump / verifier。WIR 是结构表达的主干。

`memory/`：结构记忆与语义记忆 schema。定义 ShortMemoryItem、FamilyMemoryItem、SlowMemoryItem、AttractorPrestateItem、SemanticBindingItem、SemanticAttractorItem、SemanticExportItem。真实写入需等待后续 memory write gate。

`semantic_dynamics/`：projection / adapter / readout 层。负责把 stable semantic memory 投影为 SemanticCarrier，再通过 kernel_adapter 转成 kernel Carrier，交给 kernel 执行 competition / collapse / regroup。第一段已 close。它作为 kernel cycle 的 adapter / projection / readout，不长期持有独立底层动力学。

`receipts/`：阶段 receipt 生成器。负责运行当前模块链条并打印关键状态，证明当前版本是否跑通、是否越界。

## 当前边界

当前 runtime 仍为 control / preview 层，不执行副作用。
不启动真实 execution，不写真实 memory，不创建 output，不接 frontend。
Runtime Bias 6 只让 selector 预览 ranking，不采用 ranking。

`semantic_dynamics` 第一段只在 overlay 层工作。它可以改变 overlay carrier q，但不能修改 stable semantic memory。

`WIR-SEMANTIC-SPINE-2` 只做结构转写、state、dump 和 verifier；不启动 runtime，不写 memory，不创建 output，不接 corpus / vector / frontend。

`RUNTIME-BIAS-6.close` 只确认 Memory → Runtime bias 回流已接到 selector preview 层，不启动 runtime execution，不让 bias 改变 RuntimeDecision，不写 memory，不创建 output，不接 corpus / vector / frontend。

`RUNTIME-BIAS-HANDOFF-CONTINUITY-7.0` 证明 Runtime 读取的是 Memory 5.5 真实生成的 handoff envelope，minimal_sample_used = False，selector_adopted_ranking = False，decision_override_allowed = False，guard_override_allowed = False，runtime_execution_started = False，output_created = False，corpus_loaded = False，vector_connected = False，frontend_started = False。

`kernel/kernel_smoke.py` 只做 kernel 旁路空跑，不接 runtime / memory / semantic / frame / corpus / vector / frontend。

`VoidGuard` 不阻止微澜表达、试探性语言或自说自话；它只阻止无承载、无差异、无转移影响的内容稳定化、写入记忆或成为 committed structure。

`semantic_dynamics_yield_allowed` 不是最终语言帧输出完成条件，只表示语义动力学层在无有效差异时可以让出控制权。

## 接续方式

换窗口或交给其他 AI 时，先读：

1. `logs/README.md`
2. 最新日期日志（例如 `logs/20260601.md`）
3. 本文件
4. 当前工作目录 README，例如 `kernel/README.md`、`wir/README.md` 或 `semantic_dynamics/README.md`
5. `receipts/README.md`
6. `REPOSITORY_TREE.md`

目录树只确认文件位置；项目阶段和判断以 `logs/` 当日阶段记录为准；目录契约以各目录 README 为准。
