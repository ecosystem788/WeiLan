# kernel

本目录保存微澜底层动力学对象。

核心边界：存在量守恒、carrier、competition field、collapse、regroup、guard。

这里不处理语料、不处理语义标签、不处理 checkpoint / vector / runtime-direct。

高层对象进入动力学前，必须先能投影为 carrier。

后续真实竞争、压力、collapse、重组规则从这里接出。
