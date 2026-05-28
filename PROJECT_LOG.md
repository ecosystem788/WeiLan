# WeiLan Project Log

## 维护规则

本文件是微澜项目唯一说明类文档。

所有说明、计划、规划、总结、审计日志、阶段边界、路线判断、下一步方案和重要决策，后续都写入本文档。

REPOSITORY_TREE.md 只保存目录树和文件清单，不承载项目判断。

## 20260528

CORE-SPINE-INTEGRATION-4：接通 FamilyMemoryItem → SlowMemoryItem。  
本版只接 slow builder，不接 collect gate，不读取语料，不触发 attractor / semantic。

CORE-SPINE-INTEGRATION-5：接通 SlowMemoryItem → AttractorPrestateItem。  
本版只接 attractor prestate builder，不接 collect gate，不读取语料，不触发 semantic。

CORE-SPINE-INTEGRATION-6：接通 StableLanguageStructureItem / AttractorPrestateItem → LanguageSemanticBindingCandidate → SemanticBindingItem。  
本版只接 semantic binding builder，不接 semantic attractor / export，不读取语料，semantic_label 保持为空，raw_text 不进入 semantic memory。

CORE-SPINE-INTEGRATION-7：接通 SemanticBindingItem → SemanticAttractorItem → SemanticExportItem。  
本版只做 semantic memory 最小闭合，不读取语料，不做真实多样本聚合，不启用外部 port 写入。

CORE-SPINE-INTEGRATION-close：完成核心脊柱接入收口。  
结构记忆链闭合：LanguagePrestateCandidate → ShortMemoryItem → FamilyMemoryItem → SlowMemoryItem → AttractorPrestateItem。  
语义记忆链闭合：SemanticBindingItem → SemanticAttractorItem → SemanticExportItem。  
本阶段不读取语料，不启用外部 port 写入，handoff 只作为 evidence。

完成根目录整理：当前不用的根目录文件统一归档到 _archive_unused/；CORE-SPINE-INTEGRATION-0 到 7 已归档到 _archive_unused/core_spine_integration_steps/；根目录保留 CORE-SPINE-INTEGRATION-close.py 作为当前主链文件。

WIR-SPINE-MAP-0 完成 CORE 只读映射。通过 importlib 加载 CORE-SPINE-INTEGRATION-close.py，创建 runtime 实例并运行 core probes，构建 CoreObject / CoreRelation / CoreTransition / CoreGuard / CorePortContract / CoreRuntimeSnapshot 映射体系。保持 wir_read_only=True、core_modified_by_wir=False、runtime_created_by_wir=True、port_real_apply_allowed=False。

WIR-SPINE-MAP-1-close 完成 source signature / source anchor 映射并收口。为 CoreObject、CoreTransition、CorePortContract 增加 source_file、source_layer、source_anchor、source_signature 字段，使用 hashlib.sha256 生成稳定签名。source_anchor 从 registry 名、probe 函数名、port name 等生成。summary 增加 source_signature_mapped、core_object_signature_count、core_transition_signature_count、core_port_contract_signature_count、source_anchor_ready、wir_spine_map_close_ready 字段。next_step 指向 CORE-PORT-INTEGRATION-0。

WIR readout layer 到此停止扩展，下一步进入 CORE-PORT-INTEGRATION-0。

### 目录树维护规则

REPOSITORY_TREE.md 由 generate_repo_tree.py 自动生成，不再手写维护。generate_repo_tree.py 从仓库根目录扫描，忽略 .git / __pycache__ / .pyc 等无关内容，对 corpus、_archive_unused、checkpoints、微澜过程代码文件备份 等大目录只做浅展开。

REPOSITORY_TREE.md 只保存当前目录结构，不写项目判断、路线说明和阶段解释。项目判断写入 PROJECT_LOG.md；目录说明写入各目录 README。

corpus/ 作为语料与受控规模工具区，保存语料、manifest、语料生成/审计工具、受控规模语料接入工具、compact / recall / dynamics semantic / stress 工具，以及对应运行产物。语料保留，后续 CORE-RUNTIME-REENTRY / CORE-SCALE-REENTRY 按需要选用。

### 中远期规划与判定标准

中期目标：让微澜形成一个稳定的、可恢复的、可压缩的、可召回的、可增量运行的结构记忆—语义导出核心。

长期目标：微澜成为一个以结构差异、竞争、collapse、重组为底层动力学的通用世界建模内核。

阶段顺序：
1. CORE-SPINE-INTEGRATION：已完成。闭合本体主链，形成 structure memory 与 semantic memory 的最小闭环。
2. WIR-SPINE-MAP：把 CORE-SPINE 的对象、关系、阶段、guard、port contract 映射成 WIR 表示。WIR 只读核心，不改核心，不形成旁路主线。
3. CORE-PORT-INTEGRATION：checkpoint / compact / recall / vector / runtime-direct / scale gate 只能通过 port 接入。顺序为 port shell → port contract → read-only probe → guarded apply → limited real write。
4. CORE-RUNTIME-REENTRY：用小规模真实语料重新进入 CORE-SPINE，验证真实输入能走完 record / frame / trace / prestate → short / family / slow / attractor → semantic binding / attractor / export。
5. CORE-SCALE-REENTRY：受控扩容，从 120 / 240 / 480 / 1MB 逐级放大，不直接跳大规模。

闭环判定：真实语料输入 → core 生成结构记忆 → semantic memory 形成导出 → checkpoint 可恢复 → compact 可压缩 → recall / vector 可加速候选搜索 → runtime-direct 可跳过旧主链 → scale gate 控制扩容。全过程保持 raw_text_leak=0、semantic_label_nonempty=0，外部机制由 port 受控进入。

### GitHub 文件架构结论

文件架构只服务微澜实现，不服务形式化模块化。后续拆分以运行链路为准：语料进入 → frame / trace / prestate → structure memory → semantic memory → WIR readout → port contract → checkpoint / compact / recall / vector / runtime-direct → scale gate → evidence summary。

当前原则是核心集中、外围分层。CORE-SPINE-INTEGRATION-close.py 是当前唯一 CORE 主链文件，承载 CoreState / SystemState / StructureMemoryState / SemanticMemoryState / language prestate / short / family / slow / attractor_prestate / semantic binding / semantic attractor / semantic export / guard summary / port registry shell。short、family、slow、attractor、semantic binding、semantic attractor、semantic export 暂时不拆成多个核心文件，避免核心归属重新分叉。

WIR-SPINE-MAP-*.py 是独立读出层，只读 CORE，不复制 CORE，不修改 CORE。WIR 映射 CoreObject / CoreRelation / CoreTransition / CoreGuard / CorePortContract / CoreRuntimeSnapshot。WIR 的作用是让后续 port、runtime、scale 不靠全文搜索和字符串猜测接线，而是通过稳定对象、关系、transition、guard、signature、snapshot 读取核心。

CORE-PORT-INTEGRATION-*.py 只处理外部机制接入：checkpoint / compact / recall / vector / runtime-direct / scale gate / evidence。port 只能通过 contract 接触 CORE，不能直接污染 CoreState、StructureMemoryState、SemanticMemoryState。vector / recall 只作为候选召回和加速工具，不替代核心判断。

CORE-RUNTIME-REENTRY-*.py 负责真实语料重新进入核心。大语料进入时优先修改 ingest / runtime / scale 相关入口，不把语料读取、cursor、shard、profile、resume 逻辑塞回 CORE 主链。

CORE-SCALE-REENTRY-*.py 负责扩容门禁。120 / 240 / 480 / 1MB / 更大规模的扩容由 scale gate 控制；扩容失败时优先检查 runtime profile、scale config、guard contract、port contract，而不是直接改核心判断链。

后续若进入稳定工程结构，可再收敛为目录：weilan/core、weilan/wir、weilan/ports、weilan/runtime、weilan/scale、weilan/evidence。当前阶段不急于拆包，先用 WIR-SPINE-MAP 验证“一个核心文件 + 一个独立只读层 + port contract”的新协作方式。

### 后续扩展边界

交互前端属于显化层 / interface 层，不直接读写 CORE。前端只通过 runtime runner、WIR readout、evidence summary、port contract 触发运行、展示结构和读取结果。

自进化属于 self proposal / sandbox / guard review 层，不直接修改 CORE。自进化先读取 WIR、runtime profile、guard summary、scale report，生成 proposal，再经过 guard contract、branch / sandbox、summary 对照后决定是否沉淀。

空无工程化属于 guard 边界，不作为稳定对象本身。无承载、无差异、无转移影响的候选不生成 CoreObject，不写入 structure memory / semantic memory。VoidGuard 后续应进入 CORE object creation、WIR readout、PORT / RUNTIME 输入守门三个位置。

前端、自进化、空无工程化都服务 CORE，但不替代 CORE。CORE 保持最终裁决权。

调试定位规则：语料进入问题看 runtime / ingest；结构链问题看 CORE；语义过合并 / 过细分看 semantic chain 与 guard contract；checkpoint / compact 问题看 ports 与 snapshot；vector / recall 问题看 ports 与 WIR signature；扩容问题看 scale gate 与 profile；summary / manifest / receipt 问题看 evidence。

## 20260527

### 当前判断

微澜项目后续回到核心主干收束路线。

当前不再继续扩展 ARTIFACT-HANDOFF-RUNTIME 产物接力路线。handoff 阶段产物只作为机制验证证据，不作为新内核基底。

CARE6.48.py 是 CORE-SPINE-INTEGRATION 的首选核心来源。

AI.N13b.8b-a.py 用于回看 N0-N13 原始主干机制。

SCALE-EXPANSION-1.1.2.py 用于回收 checkpoint、compact、vector recall、runtime-direct、scale gate 等外挂机制。

第 12 轮 controlled scale gate 已完成门禁验证，但仍属于 shadow / guard / stress 层，不是真实核心写入层。

### 阶段边界

1. N0-N13 / WIR-PERF：代表文件 AI.N13b.8b-a.py、WIR-PERF-R2b-3.py。原始主干机制完整，但大文件庞杂，不再作为继续开发基底。

2. CARE / SCALE-EXPANSION：代表文件 CARE6.48.py、SCALE-EXPANSION-1.1.2.py。CARE6.48 是清理后的干净微澜内核；SCALE-EXPANSION-1.1.2 是叠加 runtime / vector / checkpoint / scale gate 的扩展综合版。

3. ARTIFACT-HANDOFF-RUNTIME：起点 RUNTIME-DIRECT-DEEPENING-0。产物接力运行化阶段，用于机制验证和工程协同。

### CORE-SPINE-INTEGRATION 路线

阶段目标：把 CARE6.48.py 中的微澜本体主链重新收束到 CORE-SPINE 文件；外部机制只通过 port / adapter 接入；handoff 产物只保留为 evidence。

当前已完成：
- 0：建立核心脊柱薄骨架，含 CoreState / SystemState / StructureMemoryState / SemanticMemoryState / PortRegistry / GuardSummary。
- 1：登记 CARE6.48 语言主链阶段，含 record_input → language_frame → occurrence → exposure → trace → context_bundle → prestate → stable_structure → semantic_binding_candidate。
- 2：接通 LanguagePrestateCandidate → ShortMemoryItem；只用 mock candidate，不读语料，不触发 family / slow / attractor / semantic。
- 3：接通 ShortMemoryItem → FamilyMemoryItem。
- 4：接通 FamilyMemoryItem → SlowMemoryItem。
- 5：接通 SlowMemoryItem → AttractorPrestateItem，完成 structure memory 四层沉淀链。
- 6：接通 StableLanguageStructureItem / AttractorPrestateItem → SemanticBindingItem，保持 semantic_label 为空。
- 7：接通 SemanticBindingItem → SemanticAttractorItem → SemanticExportItem，完成 semantic memory 最小闭合。
- close：收口 CORE-SPINE-INTEGRATION，确认 core_structure_chain_ready、core_semantic_chain_ready、external_port_real_write=False、handoff_evidence_only=True、raw_text_leak_count=0、semantic_label_nonempty_count=0。

### CORE-PORT-INTEGRATION 路线

阶段目标：从 SCALE-EXPANSION-1.1.2.py 回收 checkpoint / compact / vector recall / runtime-direct / scale gate，只以 port / adapter 方式进入 CORE-SPINE。

规划：
- 0：确认 port registry。
- 1：CheckpointPort 只读接入。
- 2：CompactPort 只读接入。
- 3：RecallPort / VectorRecallAdapter 接入候选召回，不接管核心判断。
- 4：RuntimeDirectPort 接入启动路径。
- 5：ScaleGatePort 接入规模门禁。
- close：确认外部机制只能通过 port 进入，不污染核心状态。

### 后续大阶段占位

CORE-RUNTIME-REENTRY：让 CORE-SPINE 读取小规模真实语料，验证核心主链真实运行。

CORE-SCALE-REENTRY：把第 12 轮 controlled scale gate 的成果作为门禁重新接入，不作为内核基底。

### CORE-SPINE-INTEGRATION-3

接通 ShortMemoryItem → FamilyMemoryItem；继续使用 mock short memory，不读语料，不触发 slow / attractor / semantic。

### 关键文件

- YUANJI_PLAN.md：主项目路线文件。
- 说明.txt：备份目录阶段说明。
- CARE6.48.py：干净核心来源。
- AI.N13b.8b-a.py：N0-N13 原始主干参考。
- SCALE-EXPANSION-1.1.2.py：外挂机制回收来源。
- REPOSITORY_TREE.md：仓库目录树。
