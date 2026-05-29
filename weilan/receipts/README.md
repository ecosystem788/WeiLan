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

## semantic_dynamics receipt 当前覆盖范围

当前 `semantic_dynamics.py` 覆盖到 `SEMANTIC-DYNAMICS-1.8`：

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
```

当前关键 receipt 字段包括：

```text
semantic_q_conserved
semantic_competition_readout_ready
semantic_collapse_readiness_ready
semantic_collapse_candidate_schema_ready
semantic_collapse_shadow_ready
semantic_real_overlay_collapse_ready
semantic_regroup_candidate_schema_ready
semantic_next_competition_readout_ready
next_q_conserved
effective_delta_below_output_relevance
cycle_continue_required
semantic_dynamics_yield_allowed
real_holder_not_selected
real_competition_not_committed
semantic_memory_not_mutated
runtime_not_started
corpus_not_loaded
```

## 与 PROJECT_LOG 和 README 的分工

`PROJECT_LOG.md` 记录阶段时间线、当前状态和下一步。

各目录 README 记录目录职责、核心文件、接口边界和禁止越界的契约。

本目录 receipt 只生成和展示运行事实。不要把长期规划、理论展开或目录说明写进 receipt 输出。

## 使用方式

运行 semantic dynamics receipt：

```bash
python -m weilan.receipts.semantic_dynamics
```

关键版本可以把完整输出另存为 evidence，但默认只需要把关键字段摘要写入 `PROJECT_LOG.md`。
