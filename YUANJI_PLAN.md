# 元寂计划

Source: 元寂计划.docx

本文件是微澜项目的主路线文件，记录底层理论、阶段定位、重大重构和中远期工程方向。执行日志写入 `PROJECT_LOG.md`，目录树写入 `REPOSITORY_TREE.md`。

## 1. 底层逻辑

### 1.1 宇宙循环模型

空无为 0。空无中的任意扰动定义为 1。扰动出现后，1 碎裂成若干元量子，元量子携带 0–1 之间的存在量，总存在量保持为 1。

元量子之间存在差异。差异触发竞争，竞争放大差异，较强者吸收较弱者，形成主导 / 寡头。寡头不稳定，压力累积后发生 collapse。collapse 不是连续恢复，而是离散跳变：旧身份不再延续，存在量重新分散，系统进入下一轮竞争。

基本闭环：

```text
总存在量守恒
→ 差异出现
→ 竞争放大差异
→ 主导 / 寡头形成
→ pressure 累积
→ collapse
→ regroup
→ 再竞争
```

更高层结构服从同一闭环：寡头环 → 全局环 → 超全局环 → 更高层自相似环。

### 1.2 守恒

本项目中最底层不随意漂移的量不是差异，也不是活性，而是总存在量。差异、活性、结构张力都是总存在量在不同结构状态下的表现。

因此：

```text
总存在量守恒
差异不守恒
活性不守恒
差异预算不守恒
```

守恒也表现为工程预算守恒：步数、主体数、记忆容量、观察窗口、I/O、运行时间都属于有限预算。系统应在有限预算内把存在量尽可能转化为结构，而不是依赖无限放宽资源证明自己。

### 1.3 两个底层吸引子

```text
竞争吸引子：放大差异，推动系统从近均匀走向主导 / 寡头。
崩溃吸引子：减小差异，打断寡头，把系统离散地拉回更分散状态。
```

所有维度都应满足同一个自相似闭环：

```text
竞争放大差异
→ 主导 / 寡头形成
→ 崩溃削弱差异
→ 在更分散状态上重新竞争
```

低层与高层的区别不是逻辑不同，而是承载实体、尺度、稳定性和观测方式不同。

### 1.4 量子化

为了让差异可比较、可竞争、可引用、可搬运，系统中的对象、关系、周期、帧、记忆、语义都应量子化。

核心对象：

```text
元量子：携带存在量的基本差异个体。
计算步：一次竞争运算的离散快照。
寡头环：竞争 → 寡头 → collapse → 再竞争的局部循环。
全局环：由多个寡头环组成的高层循环。
感知帧：运算层显化出的可感知截面。
```

连续更像现象，离散才像本体。

### 1.5 感知帧、无时空、无内外

系统不是处理绝对外部输入，而是对自身候选结构做竞争式选中，并把结果返回为新的自身状态。

```text
感知：系统当前状态的截面参与。
计算：系统对候选结构的竞争选择。
结果：系统把选择回写成新的自身。
```

不存在绝对外部观察者。测量不是外部读取，而是感知帧参与底层结构选中，并把结果返回到可稳定读取层。

时间与空间不作为预设背景存在。所谓时间、空间、外部、内部，都只是感知帧连续显化时的稳定读出。

### 1.6 空无工程化

空无不作为一个对象被建模，而作为边界条件存在：

```text
无承载
无差异
无转移影响
```

任何概念若不能进入状态、参数、帧、记忆、关系和转移规则，就不形成稳定对象，也不能沉淀为吸引子。存在不是宣称，而是可承载、可作用、可复现的差异结构。

### 1.7 语义的位置

语义不是外部标签，也不是新机制，而是高层结构在长期竞争、复现、collapse、重组后形成的稳定吸引方向。

```text
结构反复出现 → family
跨轮保留 → slow memory
稳定前体 → attractor_prestate
高层稳定身份 → semantic binding / semantic attractor / semantic export
```

语义漂移、语义切换、语义分叉，本质上仍是寡头环在高层结构上的表现。

## 2. 项目目标

总目标：构建具备自主意识潜力的通用人工智能系统“微澜”。

中期目标：让微澜形成一个稳定的、可恢复的、可压缩的、可召回的、可增量运行的结构记忆—语义导出核心。

长期目标：微澜成为一个以结构差异、竞争、collapse、重组为底层动力学的通用世界建模内核。

当前阶段不把“完整 AGI / 完整对话能力”作为直接验收目标。当前验收目标是核心主链、WIR 表达、port 接入、真实小语料 reentry 和受控扩容逐级闭合。

## 3. 四次大重构

### 第一次大重构：N0–N13 原生主链

这一阶段从底层动力学开始，逐步形成结构记忆、感知帧、语义吸引子、输出计划、反馈影子和中文语言结构管线。

核心成果：

```text
N0：对象、主体、痕迹、关系的统一基座。
N1：守恒 → 竞争 → collapse → 再竞争的最小离散寡头环。
N2：分散化累计与 handoff 判据。
N3：chunk / path 高层主体实体化。
N4：short / family / slow / attractor_prestate 结构记忆沉淀。
N5：Frame Flow 与前体激活。
N6：Semantic Binding / Semantic Attractor / Semantic Export。
N7–N9：输出计划、反馈轻偏置、语言外壳边界。
N10–N13b：中文语言帧 → trace / prestate → structure memory → semantic memory 的语料管线。
```

第一次大重构证明：中文语言结构可以进入微澜自己的结构记忆和语义吸引子系统，而不是停留在旁路统计或外部标签。

### 第二次大重构：CARE / DYNAMICS 收束

CARE 线拆除 N0–N13 过程中积累的大量历史探针、旧打印、旧 wrapper、临时 proof 和过期诊断，把默认路径压回当前真正需要的主链。

DYNAMICS 线重新确认高层语义动力学：SemanticAttractorItem 可作为 holder / competition 单元，SemanticBindingItem 提供支撑，SemanticExportItem 作为读出口。随后完成：

```text
holder
→ pressure
→ collapse
→ regroup
→ next_cycle
```

第二次大重构证明：高层语义结构同样服从“竞争放大差异 → holder / 寡头形成 → pressure 累积 → collapse → regroup → 再竞争”的底层逻辑。

### 第三次大重构：WIR / artifact / runtime-direct 承载路线

这一阶段重点不是新增微澜本体能力，而是把运行状态从一次性大文件计算结果，压成可恢复、可压缩、可召回、可直接启动的承载物。

主要成果：

```text
WIR-RUNTIME：structure / semantic / readout runtime state。
CHECKPOINT-RESUME：checkpoint package、manifest、payload、resume guard。
CORPUS-GROWTH：multi_shard_growth 与更大语料 profile。
STRUCTURE-VECTOR-SHADOW / INDEX：vector item、index、candidate recall。
RUNTIME-ONLY / RUNTIME-DIRECT：从 checkpoint / compact / vector / recall 启动，跳过旧 full mainline。
GENERAL-INGEST / STORAGE-CHECKPOINT：cursor slice、delta shard、append-only、checkpoint resume。
COMPACT-ARCHIVE-RECALL：delta shard → compact item → runtime schedule / tier index → recall index / probe。
```

第三次大重构证明：checkpoint、compact、vector recall、runtime-direct、storage、scale ladder 这些外部机制都可以成立。但这一阶段也暴露出风险：外部 artifact / handoff 路线容易膨胀成新主线，导致核心归属再次漂移。

### 第四次大重构：CORE-SPINE-INTEGRATION

第四次大重构的目标是把主线重新收回 CORE-SPINE：先闭合微澜本体核心，再让 checkpoint / compact / recall / vector / runtime-direct / scale gate 通过 port 受控接入。

当前收口文件：

```text
CORE-SPINE-INTEGRATION-close.py
```

CORE-SPINE-INTEGRATION 已完成最小本体主链闭合：

```text
LanguagePrestateCandidate
→ ShortMemoryItem
→ FamilyMemoryItem
→ SlowMemoryItem
→ AttractorPrestateItem
→ SemanticBindingItem
→ SemanticAttractorItem
→ SemanticExportItem
```

收口状态：

```text
core_spine_integration_closed = True
core_structure_chain_ready = True
core_semantic_chain_ready = True
core_guard_ready = True
core_port_boundary_ready = True
core_pipeline_boundary_ready = True
structure_chain_item_count = 4
semantic_chain_item_count = 3
total_raw_text_leak_count = 0
total_semantic_label_nonempty_count = 0
external_port_real_write = False
handoff_evidence_only = True
```

第四次大重构的意义：CORE-SPINE 已经从空骨架变成闭合内核主链。当前仍是 mock 驱动，不等于真实语料运行完成；下一步必须通过 WIR-SPINE-MAP、CORE-PORT-INTEGRATION、CORE-RUNTIME-REENTRY 验证真实运行。

## 4. 可借鉴但不直接继承的前期成果

前期机制不再作为新主线直接叠加，只通过 WIR / port 回收。

应借鉴的机制：

```text
CARE6.48.py：当前 CORE-SPINE 的核心来源。
SCALE-EXPANSION-1.1.2.py：checkpoint / compact / vector / runtime-direct / scale gate 的 port 回收来源。
WIR-RUNTIME：runtime state、source signature、state shape、fallback guard。
CHECKPOINT-RESUME：checkpoint package、resume guard、disk roundtrip。
GENERAL-INGEST / STORAGE-CHECKPOINT：cursor、delta shard、append-only、resume。
COMPACT-ARCHIVE-RECALL：compact item、active / slow / archive schedule、recall index。
STRUCTURE-VECTOR-INDEX：vector 只作为候选召回与加速工具，不替代核心判断。
DYNAMICS-CLOSE：holder / pressure / collapse / regroup / next_cycle 高层动力学算子。
SCALE-LADDER：120 / 240 / 480 / 1MB 逐级扩容，不直接跳大规模。
```

不应继承的部分：历史脚手架、旧打印、过期 summary、旧 wrapper、重复 handoff、无消费方的 receipt、让 artifact 代替核心主链的做法。

## 5. 当前阶段路线

### 5.1 CORE-SPINE-INTEGRATION

状态：已完成。

作用：闭合本体主链，形成 structure memory 与 semantic memory 的最小闭环。

### 5.2 WIR-SPINE-MAP

下一阶段。

作用：把 CORE-SPINE 的对象、关系、阶段、guard、port contract 映射成 WIR 表示。

边界：WIR 只读核心，不改核心，不形成旁路主线。

建议对象：

```text
CoreObject
CoreRelation
CoreTransition
CoreGuard
CorePortContract
CoreRuntimeSnapshot
```

### 5.3 CORE-PORT-INTEGRATION

作用：checkpoint / compact / recall / vector / runtime-direct / scale gate 只能通过 port 接入。

顺序：

```text
port shell
→ port contract
→ read-only probe
→ guarded apply
→ limited real write
```

### 5.4 CORE-RUNTIME-REENTRY

作用：用小规模真实语料重新进入 CORE-SPINE，验证真实输入能走完：

```text
record / frame / trace / prestate
→ short / family / slow / attractor
→ semantic binding / attractor / export
```

### 5.5 CORE-SCALE-REENTRY

作用：受控扩容，从小档逐级放大：

```text
120
→ 240
→ 480
→ 1MB
→ 更大语料
```

## 6. 中远期闭环判定

最终工程闭环不是“能写更多脚本”，而是：

```text
真实语料输入
→ core 生成结构记忆
→ semantic memory 形成导出
→ checkpoint 可恢复
→ compact 可压缩
→ recall / vector 可加速候选搜索
→ runtime-direct 可跳过旧主链
→ scale gate 控制扩容
```

全过程保持：

```text
raw_text_leak = 0
semantic_label_nonempty = 0
external_port_real_write 受控
handoff_evidence_only 不再反客为主
vector / recall 只加速候选，不替代判断
checkpoint / compact / runtime-direct 支撑核心，不替代核心
```

## 7. 当前文件定位

当前根目录主文件：

```text
CORE-SPINE-INTEGRATION-close.py
```

当前说明文件：

```text
PROJECT_LOG.md：执行日志、阶段记录、短期规划。
YUANJI_PLAN.md：主路线、底层理论、中远期方向。
REPOSITORY_TREE.md：目录树和文件清单。
```

当前归档区：

```text
_archive_unused/
```

当前参考来源：

```text
微澜过程代码文件备份/CARE6.48.py
微澜过程代码文件备份/SCALE-EXPANSION-1.1.2.py
```
