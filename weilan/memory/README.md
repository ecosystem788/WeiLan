# weilan.memory

`memory` 保存微澜记忆层。

当前版本：`MEMORY-STORE-5.1`。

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
