# memory

本目录保存结构记忆与语义记忆的干净 schema。

structure.py 承载 short / family / slow / attractor_prestate。

semantic.py 承载 semantic_binding / semantic_attractor / semantic_export。

这里不保存 raw_text identity，不使用外部 meaning 字段，不接小模型标签。

后续语料、动力学和 WIR 都通过这些稳定记忆对象接线。
