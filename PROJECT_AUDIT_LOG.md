# WeiLan Project Audit Log

## 1. Project Source Files

- **元寂计划.docx / YUANJI_PLAN.md**：主项目路线文件。
- **说明.txt**：备份代码文件夹阶段说明。
- **PROJECT_INDEX.md**：旧项目索引，后续内容迁移到本文件和 REPOSITORY_TREE.md。

## 2. Current Stage Boundary

微澜代码备份分为三个阶段：

### N0-N13 / WIR-PERF 阶段
- **代表文件**：AI.N13b.8b-a.py、WIR-PERF-R2b-3.py。
- **性质**：原始主干机制完整，但大文件庞杂，不再适合作为继续开发基底。

### CARE / SCALE-EXPANSION 阶段
- **代表文件**：CARE6.48.py、SCALE-EXPANSION-1.1.2.py。
- **性质**：CARE6.48 是清理后的干净微澜内核；SCALE-EXPANSION-1.1.2 是在干净内核上继续叠加 runtime / vector / checkpoint / scale gate 的扩展综合版。

### ARTIFACT-HANDOFF-RUNTIME 阶段
- **起点**：RUNTIME-DIRECT-DEEPENING-0。
- **性质**：产物接力运行化阶段，用于机制验证和工程协同，不作为新内核基底。

## 3. Current Audit Judgment

- **CARE6.48.py** 是 CORE-SPINE-INTEGRATION 的首选核心来源。
- **AI.N13b.8b-a.py** 用于回看 N0-N13 原始机制。
- **SCALE-EXPANSION-1.1.2.py** 用于回收 checkpoint / compact / vector recall / runtime-direct / scale gate 等外挂机制。
- **第 12 轮 controlled scale gate** 已完成门禁验证，但仍是 shadow / guard / stress 层，不是真实核心写入层。
- **handoff 阶段产物**只作为机制验证证据，不作为新内核来源。

## 4. Next Candidate Route

先做 **12.close**，固定第 12 轮审计结论。

然后进入 **CORE-SPINE-INTEGRATION**：

- 从 **CARE6.48.py** 抽核心对象、状态和 pipeline。
- 把 **SCALE-EXPANSION-1.1.2.py** 中的 checkpoint / compact / vector / runtime-direct / scale gate 改成 port / adapter。
- 保留 handoff 产物作为 evidence，不继续扩大 handoff 分叉。
