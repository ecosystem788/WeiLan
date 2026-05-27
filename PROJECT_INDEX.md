# WeiLan Project Index

## Root folders

- checkpoints/multi_shard_growth_1：多分片增长检查点，存储运行时状态和增量/紧凑数据
- controlled_corpus_12_0：第12轮受控语料生成结果，包含分片数据和分布统计
- controlled_corpus_audit_12_1：第12轮受控语料审计报告，包含语言、模式、重复性等审计结果
- controlled_scale_ingestion_12_2：第12轮规模化注入阶段，处理语料批量摄入和索引
- controlled_scale_compact_recall_12_3：第12轮紧凑召回阶段，执行紧凑项召回和探测
- controlled_scale_dynamics_semantic_12_4：第12轮动力学语义消费阶段，处理语义单元和邻域分析
- controlled_scale_stress_12_5：第12轮压力测试阶段，评估桥接风险和邻居诊断
- weilan_growth_2_shards_9600：微澜第二轮增长语料分片，包含9个领域的1200条记录
- 微澜过程代码文件备份：历史版本关键脚本备份，包含各轮次核心算法实现

## Key root files

### Python scripts (current round)
- CONTINUOUS-LEARNING-CYCLE-11.close.1.py：第11轮持续学习循环收口脚本
- CONTROLLED-CORPUS-AUDIT-12.1.1.py：第12.1轮受控语料审计脚本
- CONTROLLED-CORPUS-GENERATOR-12.0.2.py：第12.0轮受控语料生成器
- CONTROLLED-SCALE-COMPACT-RECALL-12.3.py：第12.3轮紧凑召回主脚本
- CONTROLLED-SCALE-COMPACT-RECALL-12.3.1.py：第12.3.1轮紧凑召回变体
- CONTROLLED-SCALE-COMPACT-RECALL-12.3.2.py：第12.3.2轮紧凑召回变体
- CONTROLLED-SCALE-DYNAMICS-SEMANTIC-12.4.py：第12.4轮动力学语义消费脚本
- CONTROLLED-SCALE-INGESTION-12.2.py：第12.2轮规模化注入脚本
- CONTROLLED-SCALE-STRESS-12.5.py：第12.5轮压力测试脚本

### Data files
- large_corpus_input.jsonl：大规模语料输入文件（约10MB）
- weilan_core_principle_shard_1_220.jsonl：微澜核心原则分片
- weilan_corpus_growth_1_1200.jsonl：微澜第一轮增长语料
- weilan_growth_2_manifest.json：第二轮增长语料清单
- weilan_literary_prose_shard_1_6.jsonl：文学散文分片
- weilan_literary_prose_shard_1_6_raw.txt：文学散文原始文本

### Documentation
- 260523大规模语料：轮次版.txt：大规模语料轮次说明文档
- 260523微澜大规模语料通用化注入—消化—表达闭环.txt：语料处理闭环说明
- 260524微澜大规模语料通用化注入—消化—表达闭环【修订版】.txt：修订版说明文档
- 第十二轮大规模语料压测260525.txt：第12轮压测说明
- 超长运行结果=== CURRENT COMPACT SUMMARY ===超长运行结果.txt：紧凑摘要运行结果
- 元寂计划.docx：项目规划文档

## Historical backup key files

位于 `微澜过程代码文件备份/` 目录的关键历史脚本：

- AI.N13b.8b-a.py：AI N13b 8b-a 版本实现
- CARE6.48.py：CARE 6.48 版本核心逻辑
- COMPACT-ARCHIVE-RECALL-close.py：紧凑档案召回收口脚本
- CONTINUOUS-LEARNING-CYCLE-10.close.py：第10轮持续学习循环收口
- CONTINUOUS-LEARNING-CYCLE-11.close.py：第11轮持续学习循环收口
- DYNAMICS-SEMANTIC-CONSUMPTION-6.close.py：第6轮动力学语义消费收口
- GENERAL-STORAGE-CHECKPOINT-close.py：通用存储检查点收口
- INCREMENTAL-RUNTIME-DIRECT-8.py：第8轮增量运行时直接深化
- INCREMENTAL-RUNTIME-DIRECT-close-2.py：增量运行时直接深化收口变体2
- LARGE-CORPUS-GENERALIZATION-7.close.py：第7轮大规模语料通用化收口
- OUTPUT-FEEDBACK-RUNTIME-9.1.2.py：第9.1.2轮输出反馈运行时
- OUTPUT-FEEDBACK-RUNTIME-9.close.py：第9轮输出反馈运行时收口
- OUTPUT-FEEDBACK-SHADOW-8.close.py：第8轮输出反馈影子收口
- RUNTIME-DIRECT-DEEPENING-0.py：运行时直接深化第0轮
- SCALE-EXPANSION-1.1.2.py：规模扩展 1.1.2 版本
- VECTOR-DEFAULT-RECALL-1.py：向量默认召回第1轮
- WIR-PERF-R2b-3.py：WIR 性能 R2b-3 版本
- WIR-RUNTIME-SPINE-close.py：WIR 运行时主干收口

## Current likely chain

按演进阶段组织的核心链路：

### Foundation layers
- **N0-N13 / CARE**：基础认知架构层，包含 AI.N13b 和 CARE6.48 核心实现
- **WIR-RUNTIME / CHECKPOINT**：工作记忆集成运行时和检查点机制

### Scale expansion
- **SCALE-EXPANSION**：规模扩展层（SCALE-EXPANSION-1.1.2）

### Artifact management
- **ARTIFACT-HANDOFF-RUNTIME**：工件交接运行时（GENERAL-STORAGE-CHECKPOINT-close）

### Round 6: Dynamics semantic consumption
- 动力学语义消费阶段（DYNAMICS-SEMANTIC-CONSUMPTION-6.close）

### Round 7: Large corpus generalization
- 大规模语料通用化注入（LARGE-CORPUS-GENERALIZATION-7.close）

### Round 8: Output feedback shadow
- 输出反馈影子链路（OUTPUT-FEEDBACK-SHADOW-8.close, INCREMENTAL-RUNTIME-DIRECT-8）

### Round 9: Output feedback runtime
- 输出反馈运行时（OUTPUT-FEEDBACK-RUNTIME-9.close, OUTPUT-FEEDBACK-RUNTIME-9.1.2）

### Round 10: Continuous learning cycle
- 持续学习循环（CONTINUOUS-LEARNING-CYCLE-10.close）

### Round 11: Long run stability
- 长期运行稳定性（CONTINUOUS-LEARNING-CYCLE-11.close, CONTINUOUS-LEARNING-CYCLE-11.close.1）

### Round 12: Controlled scale gate
- 受控规模化门禁（当前活跃轮次）
  - 12.0: 受控语料生成（CONTROLLED-CORPUS-GENERATOR-12.0.2）
  - 12.1: 受控语料审计（CONTROLLED-CORPUS-AUDIT-12.1.1）
  - 12.2: 规模化注入（CONTROLLED-SCALE-INGESTION-12.2）
  - 12.3: 紧凑召回（CONTROLLED-SCALE-COMPACT-RECALL-12.3/12.3.1/12.3.2）
  - 12.4: 动力学语义消费（CONTROLLED-SCALE-DYNAMICS-SEMANTIC-12.4）
  - 12.5: 压力测试（CONTROLLED-SCALE-STRESS-12.5）

## Large files / ignored files

以下大文件已被 `.gitignore` 排除，未上传到仓库：

- `checkpoints/multi_shard_growth_1/multi_11026/incremental/corpus_incremental_1/weilan_runtime_checkpoint_payload.pkl` (约 204 MB)
- `checkpoints/multi_shard_growth_1/multi_11026/weilan_runtime_checkpoint_payload.pkl` (约 204 MB)

这些文件是运行时检查点的 payload 数据，体积较大。如需使用，请从本地环境获取或通过其他途径传输。

---

*Generated on: 2026-05-27*
*Repository: https://github.com/ecosystem788/WeiLan*
