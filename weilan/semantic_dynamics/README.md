# semantic_dynamics

本目录保存语义动力学投影层。

`semantic_dynamics` 的当前主线职责，是把 stable semantic memory 中的 `SemanticAttractorItem` 投影为 `SemanticCarrier`，再通过 `kernel_adapter.py` 转成 kernel `Carrier`，交给 `weilan.kernel` 的 competition / collapse / regroup / next competition dry run。

## 架构定位

`semantic_dynamics` 是 kernel dynamics 在 `SemanticCarrier` 上的 projection / adapter / readout 层。

当前主线：

```text
SemanticAttractorItem
→ SemanticCarrier
→ kernel Carrier
→ kernel competition / collapse / regroup
→ semantic readout
```

它不能定义独立于 kernel 的底层 competition / collapse / regroup 逻辑。

旧 semantic collapse / regroup / next competition 文件保留为 legacy semantic overlay reference，用于对照前期验证口径；当前主线不把它们作为底层动力学入口。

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

`KERNEL-DYNAMICS-CORE-3.4` 已增加 kernel adapter alignment：

```text
SemanticCarrier
→ kernel Carrier
→ kernel collapse / trace / regroup / next competition dry run
```

## 文件职责

`carrier.py`：定义语义动力学 carrier 与 overlay schema。核心对象包括 `SemanticCarrier`、`SemanticCarrierProjection`、`SemanticDynamicsOverlay`。

`projection.py`：把 `SemanticAttractorItem` 投影为 `SemanticCarrier`，并用 `ExistenceBudget` 做 q 归一守恒。

`kernel_adapter.py`：把 `SemanticCarrier` 投影为 kernel `Carrier`，并调用 kernel 的 competition / collapse / regroup dry run。当前主线使用这个文件作为语义层进入 kernel 的入口。

`readout.py`：从 normalized semantic carriers 读出 dominance、pressure、entropy 和 q distribution，不修改 carrier。

以下文件保留为 legacy semantic overlay reference：

```text
collapse_readout.py
collapse_candidate.py
collapse_shadow.py
collapse_apply.py
regroup_candidate.py
next_competition.py
perturbation.py
cycle_closure.py
multi_cycle.py
cycle_control.py
```

这些文件证明过语义层也服从 holder / pressure / collapse / regroup / next_cycle 闭环，但当前不再作为底层动力学主线入口。

## 当前关键边界

本目录当前不读取真实语料，不连接 runtime，不接 checkpoint / compact / recall / vector。

本目录当前不修改 `SemanticAttractorItem`，不写回 semantic memory，不提交真实 holder，不提交真实 competition。

3.4 后的语义层边界：

```text
semantic carrier 可投影到 kernel carrier
kernel 执行 competition / collapse / regroup
active semantic holder identity 不延续
semantic lineage 通过 trace 弱保留
trace 不能直接复活旧 semantic holder
legacy semantic collapse / regroup 不作为 primary path
stable semantic memory preserved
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

## 当前 receipt

KERNEL-DYNAMICS-CORE-3.4：

```bash
python -m weilan.receipts.kernel_dynamics_core_3_4
```

KERNEL-DYNAMICS-CORE-3.6（structure alignment cleanup）：

```bash
python -m weilan.receipts.kernel_dynamics_core_3_6
```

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
