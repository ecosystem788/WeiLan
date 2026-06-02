# weilan.memory

`memory` 保存微澜记忆层。

当前版本：`MEMORY-5.close`。

## 既有记忆 schema

本目录已有结构记忆与语义记忆 schema：

- `structure.py` 承载 short / family / slow / attractor_prestate。
- `semantic.py` 承载 semantic_binding / semantic_attractor / semantic_export。

这里不保存 raw_text identity，不使用外部 meaning 字段，不接小模型标签。

## 5.0

5.0 建立第一条受控记忆提交链：

```text
RuntimeDecision
→ MemoryCommitProposal
→ MemoryCommitGuard
→ MemoryCommitRecord
```

对象：

- `MemoryCommitProposal`
- `MemoryCommitGuard`
- `MemoryCommitRecord`

## 5.1

5.1 把 5.0 的 commit record 放入内部 append-only store：

```text
MemoryCommitRecord
→ MemoryStoreGuard
→ MemoryStoreEntry
→ MemoryStore
```

对象：

- `MemoryStoreGuard`
- `MemoryStoreEntry`
- `MemoryStore`

## 5.2

5.2 给内部 memory store 建立最小结构索引：

```text
MemoryStore
→ MemoryIndexGuard
→ MemoryIndexEntry
→ MemoryIndex
```

对象：

- `MemoryIndexGuard`
- `MemoryIndexEntry`
- `MemoryIndex`

索引表：

- `by_entry_id`
- `by_record_id`
- `by_decision_type`
- `by_reason_code`
- `by_commit_kind`

## 5.3

5.3 建立 index-only memory candidate link：

```text
RuntimeDecision + MemoryIndex
→ MemoryRecallQuery
→ MemoryRecallGuard
→ MemoryRecallCandidate
→ MemoryRecallLink
```

对象：

- `MemoryRecallQuery`
- `MemoryRecallGuard`
- `MemoryRecallCandidate`
- `MemoryRecallLink`

## 5.4

5.4 把 recall candidate 转成 runtime-side context / light bias：

```text
MemoryRecallLink + MemoryRecallCandidate
→ MemoryRecallConsumptionGuard
→ MemoryRecallContext
→ MemoryRecallBias
→ MemoryRecallConsumptionRecord
```

对象：

- `MemoryRecallConsumptionGuard`
- `MemoryRecallContext`
- `MemoryRecallBias`
- `MemoryRecallConsumptionRecord`

5.4 默认 bias_strength = 0.1，bias_cap = 0.3。

## 5.5

5.5 把 recall bias 打包成下一轮 runtime 可读 envelope：

```text
MemoryRecallContext + MemoryRecallBias + MemoryRecallConsumptionRecord
→ MemoryRuntimeBiasHandoffGuard
→ MemoryRuntimeBiasHandoffItem
→ MemoryRuntimeBiasHandoffEnvelope
```

对象：

- `MemoryRuntimeBiasHandoffGuard`
- `MemoryRuntimeBiasHandoffItem`
- `MemoryRuntimeBiasHandoffEnvelope`

## 5.close

Memory 第一段已收口：

```text
runtime decision trace
→ internal memory record
→ append-only store
→ structural index
→ recall candidate
→ light bias
→ next runtime readable handoff
```

验证入口：

```bash
python -m weilan.receipts.memory_5_close
```

下一步进入 `RUNTIME-BIAS-READ-6.0`。
