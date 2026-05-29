# receipts

本目录保存阶段收据与最小运行边界输出。

receipt 用来告诉后续 AI 当前阶段完成了什么、没有接入什么、哪些旧基底没有被使用。

这里不承载核心机制，不替代 verifier，不保存语料结果。

ARCH-RESET 阶段主要使用 architecture.py 输出架构边界收据。

后续 runtime、scale、port 的 receipt 可按阶段加入本目录或 evidence 层。
