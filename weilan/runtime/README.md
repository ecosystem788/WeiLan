# weilan.runtime

`runtime` 保存微澜运行控制层。

当前版本：`RUNTIME-BIAS-7.close`。

## 4.0

4.0 只定义 runtime 最小对象层：

- `RuntimeBoundary`
- `RuntimeReadView`
- `RuntimeControlContext`
- `RuntimeDecision`
- `RuntimeControlReceipt`

4.0 是 schema-only：

- 不读取 `KernelVerifiedWirHandoffEnvelope`
- 不启动 runtime execution
- 不写 memory
- 不创建 output
- 不加载 corpus
- 不连接 vector
- 不启动 frontend
- 不直接修改 kernel / semantic state

## 4.1

4.1 建立第一条真实 runtime 读取路径：

```text
KernelVerifiedWirHandoffEnvelope
→ RuntimeReadView
```

4.1 只读取 verified handoff 并生成 read-only view：

- 保留 `handoff_id`
- 保留 `projection_ref`
- 保留 `verification_ref`
- 统计 object / relation / event / guard refs
- 读取 verified WIR ready
- 读取 kernel authority ready
- 读取 q conservation
- 读取 collapse / trace / regroup chain ready
- 继承 payload-ref-only / kernel-state-not-copied / observation-not-mutated 边界

4.1 仍然不执行 runtime decision，不写 memory，不创建 output，不加载 corpus，不连接 vector，不启动 frontend。

## 4.2

4.2 建立第一条 runtime 决策选择路径：

```text
RuntimeReadView
→ RuntimeControlContext
→ RuntimeDecision
```

4.2 根据 read view 的 verified WIR、kernel authority、q conservation、payload boundary、collapse/regroup/next-competition 状态选择 decision type。

当前 decision 仍然是 side-effect-free：

- 不启动 runtime execution
- 不调用 kernel step
- 不写 memory
- 不创建 output
- 不加载 corpus
- 不连接 vector
- 不启动 frontend

正常 verified handoff read path 下，4.2 会选择 `continue_competition`，reason 为 `next_competition_ready_after_verified_collapse_regroup`。

## 4.close

4.close 只收口 4.0 / 4.1 / 4.2，不新增 runtime 机制。

收口链条：

```text
RUNTIME-CONTROL-4.0
→ RUNTIME-CONTROL-4.1
→ RUNTIME-CONTROL-4.2
→ RUNTIME-CONTROL-4.close
```

4.close 确认：

- runtime schema ready
- handoff → read view chain closed
- read view → context chain closed
- context → decision chain closed
- selected decision is control-only
- kernel authority / verified WIR / q conservation preserved
- payload-ref-only / kernel-state-not-copied / observation-not-mutated preserved
- runtime execution / memory / output / corpus / vector / frontend still not started

## 6.0

6.0 建立 memory bias 到 runtime 的只读旁路：

```text
MemoryRuntimeBiasHandoffEnvelope
→ RuntimeBiasReadGuard
→ RuntimeMemoryBiasView
→ RuntimeBiasReadView
```

新增文件：

- `bias_read.py`

对象：

- `RuntimeBiasReadGuard`
- `RuntimeMemoryBiasView`
- `RuntimeBiasReadView`

6.0 只证明 runtime 能读取 Memory 5 形成的 bias handoff。bias 作为 side channel 进入 runtime 可见范围，不改 `RuntimeDecision`，不执行输出，不加载 corpus，不连接 vector，不启动 frontend。

## 6.1

6.1 consume：memory bias 被消费成 RuntimeBiasPrior，但不改变 RuntimeDecision。

## 6.2

6.2 trace：RuntimeDecision 旁边形成 RuntimeBiasDecisionTrace，decision_type / reason_code 保持不变。

## 6.3

6.3 priority：bias trace 生成 weak priority hint，不 override guard。

## 6.4

6.4 ranking：priority hint 进入 RuntimeBiasRankingView，形成 top candidate，但不进入最终 selector。

## 6.5

6.5 selector-preview：selector 可以预览 ranking view，但 selector_adopted_ranking = False。

## 6.close

6.close：收口 Runtime Bias 6，确认 Memory → Runtime bias 回流已接到 selector preview 层。
Runtime 6 不启动 execution，不改 decision，不写 memory，不创建 output。

## 7.0

7.0 建立真实 handoff continuity：

```
text
Memory 5.5 real handoff envelope
→ Runtime bias read
→ consume
→ trace
→ priority
→ ranking
→ selector preview
```

7.0 确认：

- source_context_id 保留
- source_bias_id 保留
- source_consumption_id 保留
- source_runtime_decision_id 保留
- envelope_id / handoff_item_id 保留
- bias_strength / bias_cap / payload_ref_only 保留
- minimal_sample_used = False
- selector_adopted_ranking = False
- decision_override_allowed = False
- guard_override_allowed = False
- runtime_execution_started = False

## 7.1

7.1 建立 selector weak adoption：

```
text
Memory 5.5 real handoff
→ Runtime 7.0 real continuity
→ selector candidate set
→ selector weak adoption
→ adopted ranking view
```

7.1 确认：

- selector_adopted_ranking = True
- adoption_scope = selector_candidate_order_only
- adoption_strength = 0.1
- adoption_cap = 0.3
- adoption_strength_within_cap = True
- baseline_candidate_ready = True
- memory_bias_candidate_ready = True
- candidate_set_ready = True
- candidate_count = 2
- adopted_candidate_id = runtime_bias_selector_weak_adoption_7_1:candidate:memory_bias
- adopted_ranking_view_ready = True
- memory_bias_participated_in_ordering = True
- decision_type_preserved = True
- reason_code_preserved = True
- runtime_decision_changed = False
- decision_override_allowed = False
- guard_override_allowed = False
- runtime_execution_started = False
- memory_write_performed = False
- output_created = False
- corpus_loaded = False
- vector_connected = False
- frontend_started = False

## 7.2

RUNTIME-BIAS-ADOPTION-TRACE-7.2

作用：

记录 7.1 weak adoption 的影响痕迹。

关键状态：

- influence_delta = 0.10000000000000009
- memory_bias_promoted = True
- anti_monopoly_trace_input_ready = True
- anti_monopoly_judgment_allowed = False
- runtime_decision_changed = False
- runtime_execution_started = False

## 7.3 RUNTIME-BIAS-ANTI-MONOPOLY-GUARD

7.3 从 7.2 adoption trace 读取输入，判断 memory activation 是否仍在轻偏置范围内。

关键边界：

- memory_activation_within_budget = True
- current_frame_participation_preserved = True
- competition_loop_preserved = True
- memory_bias_blocks_current_frame = False
- memory_bias_forces_next_frame = False
- monopoly_risk_detected = False
- suppression_applied = False
- collapse_candidate_created = False
- regroup_candidate_created = False
- runtime_decision_changed = False
- runtime_execution_started = False

## 7.4 RUNTIME-BIAS-PRESSURE-CANDIDATE

7.4 读取 7.3 anti-monopoly guard，生成 light pressure candidate。

关键边界：

- pressure_kind = memory_activation_light_pressure
- pressure_strength = 0.1
- pressure_cap = 0.3
- pressure_within_cap = True
- memory_bias_allowed_to_remain = True
- monopoly_risk_detected = False
- next_decision_influence_allowed = False
- collapse_candidate_created = False
- regroup_candidate_created = False
- runtime_decision_changed = False
- runtime_execution_started = False

## 7.5 RUNTIME-BIAS-MULTI-CYCLE-DRY-RUN

7.5 读取 7.4 pressure candidate，建立 cycle_0 → cycle_1 dry handoff / read view。pressure candidate 在 cycle_1 可读，但不影响 next decision。

关键边界：

- pressure_candidate_carried = True
- cycle_1_pressure_readable = True
- next_decision_influence_allowed = False
- next_decision_changed = False
- real_cycle_started = False
- runtime_execution_started = False
- memory_write_performed = False
- output_created = False

## 7.close RUNTIME-BIAS-7.close

7.close 只收口 7.0–7.5，不新增 runtime 机制。它确认 Runtime Bias 7.x 链条完整，并输出 8.x 入口。

关键结论：

- runtime_bias_7_chain_complete = True
- pressure_candidate_readable_for_next_decision_context = True
- runtime_bias_8_entry_ready = True
- controlled_next_decision_influence_still_closed = True

runtime 的职责是受控读取 verified WIR / kernel handoff，并生成 side-effect-free control decision。runtime 不拥有 kernel 主权，不绕过 WIR verifier。
