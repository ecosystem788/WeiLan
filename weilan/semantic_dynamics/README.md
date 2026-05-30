# semantic_dynamics

本目录保存语义动力学 overlay 层。

它负责把 stable semantic memory 中的 `SemanticAttractorItem` 投影为可竞争的 `SemanticCarrier`，并在不写回 stable semantic memory 的前提下，运行语义层的 competition / collapse / regroup / next competition readout。

## 架构定位

`semantic_dynamics` 是 kernel dynamics 在 `SemanticCarrier` 上的 overlay 投影。

它验证语义层是否服从同一套底层闭环：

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

它不能定义独立于 kernel 的 competition / collapse / regroup 逻辑。

当前语义层的 collapse / regroup / next competition 都应理解为 kernel 原理在 SemanticCarrier 上的受控投影，而不是第二套底层动力学。

## 当前状态

`SEMANTIC-DYNAMICS` 第一段已完成到 `SEMANTIC-DYNAMICS-1.close`。

第一段完成链条：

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

当前阶段只在 overlay 层运行，不写 stable semantic memory，不启动 runtime，不创建 output。

## 文件职责

`carrier.py`：定义语义动力学 carrier 与 overlay schema。核心对象包括 `SemanticCarrier`、`SemanticCarrierProjection`、`SemanticDynamicsOverlay`。

`projection.py`：把 `SemanticAttractorItem` 投影为 `SemanticCarrier`，并用 `ExistenceBudget` 做 q 归一守恒。

`readout.py`：从 normalized semantic carriers 读出 dominance、pressure、entropy 和 q distribution，不修改 carrier。

`collapse_readout.py`：根据 competition field 读出 collapse readiness。只判断是否接近 collapse，不创建 collapse candidate，不执行 collapse。

`collapse_candidate.py`：生成 semantic collapse candidate schema。candidate 是离散跳变候选，不是真实事件。

`collapse_shadow.py`：生成 collapse shadow transition，预览 collapse 后 q 如何重分布。不修改真实 overlay。

`collapse_apply.py`：执行 gated real overlay collapse。只有 candidate ready 时才返回 collapsed overlay。它只改变新的 overlay carrier q，不写回 stable semantic memory。

`regroup_candidate.py`：从 collapsed overlay 生成 regroup candidates。source carrier 只作为 lineage，不作为 active identity 延续。

`next_competition.py`：从 regroup candidates 读出下一轮 competition field，并计算 effective delta yield gate。

`perturbation.py`：对 yield 后的 regroup candidates 做受控差异重入，用于验证循环可被重新打开。

`cycle_closure.py`：把 perturbed regroup candidates 投影到 transient overlay，并完成一轮 closure readout。

`multi_cycle.py`：连续运行多轮 overlay dry run，验证 q 守恒、distribution 稳定、collapse gate 不误触发。

`cycle_control.py`：整理 yield / cycle_continue / collapse gate / perturbation / multi-cycle 的控制口径。

## 当前关键边界

本目录当前不读取真实语料，不连接 runtime，不接 checkpoint / compact / recall / vector。

本目录当前不修改 `SemanticAttractorItem`，不写回 semantic memory，不提交真实 holder，不提交真实 competition。

collapse 的语义层边界：

```text
stable semantic memory preserved
active_holder_slot reset required
old_holder_active_identity_continues = False
```

regroup 的语义层边界：

```text
candidate_identity_mode = new_regroup_candidate_slot
source_carrier_lineage_only = True
next_competition_required = True
new_holder_not_selected = True
```

next competition 的语义层边界：

```text
next_holder_not_committed = True
real_holder_not_selected = True
real_competition_not_committed = True
semantic_memory_not_mutated = True
```

## cycle control 口径

`semantic_dynamics_yield_allowed` 不是最终语言帧输出完成条件，也不是系统停止条件。

当前还没有真实 output candidate，也没有真实 next language frame。因此 `effective_delta_below_output_relevance` 只表示：在当前 overlay / regroup candidate 层，剩余有效差异不足以继续推动语义动力学空转，可以让出控制权。

后续如果加入新的差异输入或 perturbation，yield gate 可以被重新打开为 continue：

```text
before perturbation:
semantic_dynamics_yield_allowed = True
cycle_continue_required = False

after perturbation:
effective_delta_below_output_relevance = False
cycle_continue_required = True
```

第一段固定的控制口径：

```text
yield is not final termination
cycle_continue is local signal
collapse gate controls only collapse
collapse blocked is valid cycle state
perturbation is difference reentry only
transient overlay is not stable memory
multi-cycle is dry run only
```

## 第一段 receipt

第一段收口 receipt：

```bash
python -m weilan.receipts.semantic_dynamics_1_close
```

可按需复现各子段：

```bash
python -m weilan.receipts.semantic_dynamics
python -m weilan.receipts.semantic_dynamics_1_9
python -m weilan.receipts.semantic_dynamics_1_10
python -m weilan.receipts.semantic_dynamics_1_11
python -m weilan.receipts.semantic_dynamics_1_12
```
