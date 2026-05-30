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

## 当前主线状态

当前已完成到 `SEMANTIC-DYNAMICS-1.8`。

当前主线已经从 architecture reset 和 WIR-KERNEL 进入 semantic dynamics overlay 阶段。

当前已经建立：

```text
kernel object
→ WIR projection / dump
→ memory schema
→ semantic attractor projection
→ semantic dynamics overlay
→ competition readout
→ collapse readiness / candidate / shadow
→ gated overlay collapse
→ regroup candidate
→ next competition readout
→ effective delta yield gate
```

## 一级目录职责

`kernel/`：底层动力学契约层。包括存在量守恒、carrier、competition field、holder / oligarch、pressure、collapse gate、collapse event、trace、regroup、next competition、VoidGuard、ConservationGuard。

`wir/`：WeiLan Intermediate Representation，微澜中间表示。负责把 kernel 对象、关系、事件、operator、guard 表达为微澜结构语言，并支持 dump / verifier。

`memory/`：结构记忆与语义记忆 schema。定义 ShortMemoryItem、FamilyMemoryItem、SlowMemoryItem、AttractorPrestateItem、SemanticBindingItem、SemanticAttractorItem、SemanticExportItem。

`semantic_dynamics/`：语义动力学 overlay 层。负责把 stable semantic memory 投影为 SemanticCarrier，并在 overlay 层执行 kernel dynamics 的语义层投影：competition / collapse / regroup / next competition / yield gate。

`receipts/`：阶段 receipt 生成器。负责运行当前模块链条并打印关键状态，证明当前版本是否跑通、是否越界。

## 当前边界

当前不读取真实语料，不接 checkpoint，不接 compact / recall / vector，不启动 runtime，不写回 semantic memory。

`semantic_dynamics` 当前只在 overlay 层工作。它可以改变 overlay carrier q，但不能修改 stable semantic memory。

`semantic_dynamics_yield_allowed` 不是最终语言帧输出完成条件，只表示语义动力学层在无有效差异时可以让出控制权。

## 接续方式

换窗口或交给其他 AI 时，先读：

1. 根目录 `PROJECT_LOG.md`
2. 本文件
3. 当前工作目录 README，例如 `semantic_dynamics/README.md`
4. `receipts/README.md`
5. `REPOSITORY_TREE.md`

目录树只确认文件位置；项目阶段和判断以 `PROJECT_LOG.md` 为准；目录契约以各目录 README 为准。
