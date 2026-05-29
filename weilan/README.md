# weilan

本目录是微澜工程化新主线的代码根目录。

这里承载 kernel、WIR、memory、semantic_dynamics 和 receipts 的新骨架。

旧单文件主链和旧过程文件只作为历史参考、机制词典和后续 port 来源，不作为本目录基底。

## 当前主线状态

当前已完成到 `SEMANTIC-DYNAMICS-1.8`。

当前主链已经从 architecture reset 和 WIR-KERNEL 进入 semantic dynamics overlay 阶段。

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

`kernel/`：底层动力学对象。包括存在量守恒、carrier、competition field、collapse event、regroup event、VoidGuard、ConservationGuard。

`wir/`：WeiLan Intermediate Representation，微澜中间表示。负责把 kernel 对象、关系、事件、operator、guard 表达为微澜结构语言，并支持 dump / verifier。

`memory/`：结构记忆与语义记忆 schema。定义 ShortMemoryItem、FamilyMemoryItem、SlowMemoryItem、AttractorPrestateItem、SemanticBindingItem、SemanticAttractorItem、SemanticExportItem。

`semantic_dynamics/`：语义动力学 overlay 层。负责把 stable semantic memory 投影为可竞争 carrier，并在 overlay 层执行 competition / collapse / regroup / next competition / yield gate。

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
