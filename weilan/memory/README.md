# weilan.memory

`memory` 保存微澜记忆层。

当前版本：`MEMORY-COMMIT-GATE-5.0`。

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

5.0 边界：

- persistent memory store not written
- memory overwrite blocked
- memory recall not started
- memory consolidation not started
- output not created
- corpus not loaded
- vector not connected
- frontend not started

后续 5.1 再进入 append-only `MemoryStore`。
