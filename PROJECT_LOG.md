# WeiLan Project Log

## 维护规则

本文件是微澜项目唯一说明类文档。

所有说明、计划、规划、总结、审计日志、阶段边界、路线判断、下一步方案和重要决策，后续都写入本文档。

REPOSITORY_TREE.md 只保存目录树和文件清单，不承载项目判断。

## 20260527

### 当前判断

微澜项目后续回到核心主干收束路线。

当前不再继续扩展 ARTIFACT-HANDOFF-RUNTIME 产物接力路线。handoff 阶段产物只作为机制验证证据，不作为新内核基底。

CARE6.48.py 是 CORE-SPINE-INTEGRATION 的首选核心来源。

AI.N13b.8b-a.py 用于回看 N0-N13 原始主干机制。

SCALE-EXPANSION-1.1.2.py 用于回收 checkpoint、compact、vector recall、runtime-direct、scale gate 等外挂机制。

第 12 轮 controlled scale gate 已完成门禁验证，但仍属于 shadow / guard / stress 层，不是真实核心写入层。

### 阶段边界

微澜代码备份分为三个阶段：

1. N0-N13 / WIR-PERF 阶段  
代表文件：AI.N13b.8b-a.py、WIR-PERF-R2b-3.py。  
性质：原始主干机制完整，但大文件庞杂，不再作为继续开发基底。

2. CARE / SCALE-EXPANSION 阶段  
代表文件：CARE6.48.py、SCALE-EXPANSION-1.1.2.py。  
性质：CARE6.48 是清理后的干净微澜内核；SCALE-EXPANSION-1.1.2 是在干净内核上继续叠加 runtime / vector / checkpoint / scale gate 的扩展综合版。

3. ARTIFACT-HANDOFF-RUNTIME 阶段  
起点：RUNTIME-DIRECT-DEEPENING-0。  
性质：产物接力运行化阶段，用于机制验证和工程协同。

### 下一步

进入 CORE-SPINE-INTEGRATION。

第一版只建立核心主干和接口壳：

- 从 CARE6.48.py 抽核心对象、状态和 pipeline。
- 从 SCALE-EXPANSION-1.1.2.py 抽 checkpoint / compact / vector / runtime-direct / scale gate 的 port / adapter 候选。
- handoff 产物只作为 evidence 读取。

CORE-SPINE-INTEGRATION-0 用于建立薄骨架：核心状态、结构记忆、语义记忆、语言 pipeline shell、port registry、guard summary。第一版不迁移旧大函数，不读取大语料，不写入 checkpoint。

### CORE-SPINE-INTEGRATION-1

登记 CARE6.48 的语言主链阶段到 CORE-SPINE pipeline shell。

本版只登记阶段顺序和输入输出对象，不读取语料，不执行旧大函数，不写入记忆。

### CORE-SPINE-INTEGRATION-2

接入 CARE6.48 主链中的最小真实结构函数：LanguagePrestateCandidate → ShortMemoryItem。

本版只使用一条内置 mock candidate 验证 short memory builder，不读取语料，不接 family / slow / attractor / semantic，不启用外部 port 写入。

### 关键文件

- YUANJI_PLAN.md：主项目路线文件。
- 说明.txt：备份目录阶段说明。
- CARE6.48.py：干净核心来源。
- AI.N13b.8b-a.py：N0-N13 原始主干参考。
- SCALE-EXPANSION-1.1.2.py：外挂机制回收来源。
- REPOSITORY_TREE.md：仓库目录树。
