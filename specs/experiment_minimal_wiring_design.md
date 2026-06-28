# Minimal Wiring Experiment — 最小接线实验

## 目标

把微澜已有的 kernel（守恒竞争-崩溃-重组环）和 memory（online_type 聚类）
**接起来**，在最小规模（~1k occurrence）上验证：kernel 的代谢机制能否
真正管理语义概念的生、死、分裂。

**不造新器官，只接线。**

## 现状

- kernel 环已建：`run_kernel_step(KernelStepInput) -> KernelStepResult`
  - CompetitionOperator：守恒竞争，放大差异
  - OligarchDetector：多因子寡头检测
  - CollapseGate：吸引子切换判定
  - RegroupOperator：带 trace 的分散重组
  - 强制不变式：max_q↓, entropy↑, q 守恒, trace 弱保留

- online_type 已建：append-only 在线聚类
  - `OnlineCluster`：cluster_id, surface, centroid, member_refs
  - 按 blended(embedding 0.7 + symbolic 0.3) 相似度分配
  - 新 occurrence 不匹配就免费开簇——**无守恒、无崩溃**

- **缺口**：两者之间没有接线。online_type 的 cluster 不进入 kernel 竞争，
  kernel 的崩溃/重组不影响 online_type 的结构。

## 接线设计

### 1. Occurrence 量子化

把原始文本流切成 kernel 可消费的 occurrence 事件：

```python
@dataclass
class SemanticOccurrence:
    occurrence_id: str
    surface: str           # 词/surface 形式
    context_tokens: tuple  # 上下文 token
    source_sentence: str   # 来源句
    frame_index: int       # 帧序号
```

不做嵌入、不做 LLM——先用最简单的 context token 集合。
后续可换成 blended 表示。

### 2. Cluster → Carrier 映射

每个 surface 的 online cluster 映射为一个 kernel Carrier：

```python
def cluster_to_carrier(cluster: OnlineCluster, all_clusters: list) -> Carrier:
    q = len(cluster.member_refs) / sum(len(c.member_refs) for c in all_clusters)
    return Carrier(
        carrier_key=f"{cluster.surface}#{cluster.cluster_id}",
        carrier_type="semantic_cluster",
        q=q,
        signature=(cluster.surface,),
        source_ref=cluster.cluster_id,
    )
```

**q = 该 cluster 的成员数占同 surface 全部 cluster 成员总数的比例。**
朴素、守恒、无参数。

### 3. 竞争-崩溃-重组闭环

每个新 occurrence 到达时：
1. online_type 分配 cluster（可能新开或归入已有）
2. 重新计算该 surface 所有 cluster → carrier 映射
3. 调用 `run_kernel_step`，传入 carrier_delta
4. kernel 决定：竞争转移 / 寡头检测 / 崩溃重组
5. 若发生崩溃：kernel 产出新 carrier（带 trace），回写到 cluster 表

### 4. 自我读出

```python
def read_self(kernel_state: KernelState) -> SelfSnapshot:
    return SelfSnapshot(
        dominant_carriers=top_carriers_by_q(kernel_state, k=5),
        suppressed=carriers_with_negative_advantage(kernel_state),
        near_collapse=carriers_with_high_oligarch_score(kernel_state),
        recent_collapses=kernel_state.collapse_events[-5:],
        lineage_chains=trace_lineage_depth(kernel_state, depth=3),
    )
```

## 验证标准（1k occurrence）

1. **崩溃产出真东西**：MDL 该裂的分裂（多义 surface），自由竞争后
   子簇不回弹合并（§7 反复活不变式）
2. **概念有代谢**：随新经验流入，旧概念被正确削弱/崩溃，新概念被正确沉淀，
   不是只增不减
3. **活着不冻住**：有事件驱动的重组（分散），同时自读出在收敛（趋同）；
   不是 append-only 的尸僵，也不是 thrashing

## 对照基线

- **null-1**：append-only（当前 online_type，无 kernel）
- **null-2**：kernel 无 trace（去掉 trace 的纯竞争-崩溃）

只有"带 trace > 不带 trace"在自读出稳定性上成立，trace 才算兑现。

## 不做的事

- 不接 LLM
- 不上规模（>1k）
- 不建 SMD 独立模块
- 不碰 λ/预算自调节（M7）
- 不改现有 kernel 或 online_type 代码（只写接线层）

## 实验结果（2026-06-28）

### 已建成
- `weilan/experiment/__init__.py`：接线引擎（occurrence 量子化 + 上下文聚类 + cluster→carrier 映射 + kernel 闭环 + 自我读出）
- `weilan/experiment/run_minimal_wiring.py`：合成语料实验脚本（“苹果”水果/公司双义，120 句三阶段流）

### 实测结果（123 step，120 句，seed=42）

| 指标 | 值 | 判定 |
|------|-----|------|
| q 守恒 | 123/123 | **PASS** |
| 崩溃事件 | 0 | 未触发 |
| 簇数 | 16 | 过拆（理论值应为 2）|
| 最大 carrier q | 0.297 | 远低于寡头阈值 |
| 寡头分 | 0.473 | 低于 0.55 阈值 |
| 熵趋势 | 2.385→3.261 | 持续增长（未收敛）|

### 诊断

**接线成功，但诊断出一个结构性死锁：**

append-only 聚类在稀疏上下文下天然过拆（16 簇 vs 理论 2 簇），导致：
1. 没有 carrier 能积累足够的 dominance（最高 0.297）
2. 寡头检测的乘积因子 dominance×persistence×pressure×stagnation×diversity_loss 趋近零
3. kernel 的崩溃环永远不触发——不是它建错了，而是**上游过拆让它没活干**

这和 M6B 全线的经验完全一致：append-only + 稀疏上下文 = 过拆 = 治理机制闲置。

### 下一步方向

1. **修上游表示**（嵌入或结构编码改善聚类质量）——让 fruit/company 在聚类层就分开
2. **或者改聚类策略**：从“不匹配就开”改为“守恒竞争 + 崩溃才开”——这是理论层早就指出的方向，但需要先建 MDL 崩溃门
3. **或者降低 kernel 的寡头阈值**——但这只是参数调节，不解决根问题

### 实验的净价值

这次接线实验证明了：
- **kernel 的守恒竞争-崩溃-重组环是可以接线的**（代码跑通，q 严格守恒）
- **自我读出函数可以工作**（dominant/suppressed/entropy 都有意义）
- **但 append-only 聚类是瓶颈**——它把 kernel 的治理机制困死了，跟“让一个好医生面对一堆误诊”一样

结论：**接线本身没问题，问题在聚类的 append-only 出生机制。** 这和 theory/转向.md 的预测完全吻合。
