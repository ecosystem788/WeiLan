# wir

本目录保存 WIR：WeiLan Intermediate Representation，微澜中间表示。

WIR 不是旧 WIR-SPINE-MAP 的 Python readout。

WIR 是微澜自己的结构中间语言，用来表达 object / relation / operator / event / guard / state / dump / verifier。

这里不负责读取语料，也不直接修改 core memory。

后续 kernel、memory、semantic_dynamics 的运行对象都应能被转写为 WIR 结构。
