# weilan.memory

`memory` 保存微澜记忆层。

当前版本：`MEMORY-RECALL-LINK-5.3`。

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

5.0 只允许创建 append-only commit record，不写长期 memory store。

对象：

- `MemoryCommitProposal`
- `MemoryCommitGuard`
- `MemoryCommitRecord`

5.0 确认：

- source runtime control 4.close ready
- source runtime decision loaded
- proposal created
- guard created and passed
- record created
- source decision preserved
- source proposal preserved
- source refs preserved
- record append-only
- record payload-ref-only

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

5.1 确认：

- source memory commit gate 5.0 ready
- source memory commit record loaded
- store guard created and passed
- store entry created
- store created
- store entry appended
- entry source record preserved
- entry source decision preserved
- entry source refs preserved
- store entry count = 1
- store append-only
- store payload-ref-only

5.1 边界：

- internal memory store written
- persistent external store not written
- memory overwrite blocked
- memory recall not started
- memory consolidation not started
- output not created
- corpus not loaded
- vector not connected
- frontend not started

后续 5.2 再进入 `MemoryIndex`。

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

5.2 生成索引表：

- `by_entry_id`
- `by_record_id`
- `by_decision_type`
- `by_reason_code`
- `by_commit_kind`

5.2 确认：

- source memory store 5.1 ready
- source memory store loaded
- index guard created and passed
- index entry created
- index created
- index entry appended
- entry source store preserved
- entry source record preserved
- entry source decision preserved
- entry source refs preserved
- index entry count = 1
- index append-only
- index payload-ref-only
- by_entry_id index built
- by_record_id index built
- by_decision_type index built
- by_reason_code index built
- by_commit_kind index built

5.2 边界：

- internal memory store written
- internal memory index written
- persistent external store not written
- memory overwrite blocked
- memory recall not started
- memory consolidation not started
- output not created
- corpus not loaded
- vector not connected
- frontend not started

后续 5.3 再进入 MEMORY-RECALL-LINK。

## 5.3

MEMORY-RECALL-LINK-5.3 建立：

```text
RuntimeDecision + MemoryIndex
→ MemoryRecallQuery
→ MemoryRecallGuard
→ MemoryRecallCandidate
→ MemoryRecallLink
```

5.3 只生成 index-only memory candidate link。
不把 candidate 返回 runtime。
不修改 runtime decision。
不写 memory。
不做 consolidation。
不创建 output。
不加载 corpus。
不接 vector。
不启动 frontend。

5.3 确认：

- source memory index 5.2 ready
- source memory index loaded
- recall query created
- recall guard created and passed
- recall candidate created
- recall link created
- link source index preserved
- link source query preserved
- link append-only
- link payload-ref-only
- candidate not returned to runtime
- runtime decision not modified
- memory not written
- consolidation not started
- output not created
- corpus not loaded
- vector not connected
- frontend not started
