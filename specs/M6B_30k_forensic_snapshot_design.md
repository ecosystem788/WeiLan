# M6B-30K-FORENSIC-SNAPSHOT-1 设计（一次性规模取证快照）

状态：**已实现、正式 seal 并通过消费验证（2026-06-20）**。
归属：`M6B-POLY-COMPANY-002-ATTRIBUTION` 的数据前置，不另增科学裁决范围。
性质：30k lab-only（实验室侧）重放与可复用案卷采集；不修复、不调参、
不改变信号侧。

## 1. 一句话目标

只再完整重放一次 Leipzig 30k，把 `poly_company_002` 定罪与
`poly_company_003` 承重复核所需的**可重算现场**一次取全，同时保存九个失败项
关键 surface 的轻量 baseline watchlist（基线观察清单），使后续修改 attribution
logic（归因逻辑）或 projection readout（投影读出）不再需要重跑 30k。

## 2. 裁决边界

**多采数据，不扩大裁决。**

本次唯一允许的科学输出：

```text
local_verdict_002 =
  layer3 | layer4 | layer6 | inconclusive
support_verdict_003 =
  confirmed | downgraded | inconclusive
updated_failure_attribution_0_verdict =
  merged | blocked
```

其余 surface、题目和 watchlist 只形成 baseline trace（基线追踪）与未来案卷：

- 不重裁 attribute；
- 不审 overmerge；
- 不审跨域同形；
- 不产生 collapse/regroup 主张；
- 不产生 serial；
- 不把观察摘要写入本轮 verdict。

## 3. 全规模重放沉淀规则

从本站起采用工程规则：

> 凡完整规模重放，必须产出足以离线重算其声明用途的 trace；只保存结论、不保存
> 因果输入的运行，不得作为正式站点规模重放交付。

本站交付后，002/003 的 A/B/C/D 重算、projection 调整、T1/T2 topology
intervention（拓扑干预）均必须首先读取快照，不得再次默认重放 30k。

只有满足以下任一条件才能另行申请规模补跑：

1. scene fingerprint（现场指纹）改变；
2. 本工单预注册字段实际无法从运行时取得；
3. 快照完整性检查失败；
4. 用户明确批准新的科学问题和新 trace schema（追踪模式）。

**正式 seal 成功的完整 30k 快照只允许作为本站基准一次。**失败、中断、
scene mismatch 或 integrity check 未通过的运行不算正式快照，可在相同预注册
schema 下重试；其临时目录必须保持 unsealed，默认消费者不得读取。禁止为了
改变 verdict 而在已有 sealed 基准后重复运行。

## 4. 输入与冻结现场

重放输入：

- Leipzig 真实语料固定前 30k；
- controlled 42-item corpus（受控 42 题）；
- 第 0 站现有 artifacts 与失败项集合；
- 当前真实 embedding provider（嵌入提供器）。

冻结：

- `AVG_LINK_THRESHOLD=0.46`
- `SPLIT_DELTA=0.125`
- 语料内容与顺序
- controlled scorer map
- provider/model
- 主链配置

禁止：

- 参数 sweep（扫描）；
- 修改语料；
- 修改 scorer map；
- 修改 cohort；
- 修改 role rules、competition、type formation、recall 或 deposition；
- 将 validation label（验证标签）写入 signal snapshot（信号快照）。

## 5. 第一档：本轮必须采的数据

### 5.1 Scene fingerprint（现场指纹）

至少记录：

- Git commit、branch；
- dirty paths 与 diff hash（不在大工件中嵌入完整 diff）；
- 实际运行命令与 launcher mechanism（启动机制）；
- Python/platform；
- corpus manifest、文件 hash、实际 30k record 范围与 prefix hash；
- provider kind、model identity、embedding dimension；
- embedding cache identity/hash；
- 关键常量与配置；
- scorer map hash；
- controlled corpus hash；
- 源第 0 站 artifact hashes；
- 采集器版本与 schema version。

### 5.2 Baseline floor replay（基线地板复现）

必须精确复现：

- overall `27/36`；
- attribute `6/10`；
- reversal `10/10`；
- causal `6/6`；
- polysemy `5/10`；
- 原 9 个失败 ID，顺序一致。

任一不一致：

- 快照标记 `scene_mismatch`；
- 禁止进入 A/B/C/D；
- 禁止更新第 0 站 verdict。

### 5.3 `苹果` surface full topology snapshot（完整类型拓扑快照）

保存全部 `苹果` occurrences：

- occurrence ref / stable record ref；
- sentence index / sentence ref；
- 原句；
- tokenized sentence；
- symbolic context；
- embedding vector（可精确离线重算优先）；
- vector hash；
- 当前 online cluster anchor/id；
- 当前 persisted type id（若存在）；
- 当前 assignment 信息（若该 occurrence 被探测）；
- lineage/source refs。

`苹果` occurrence 的定义只以系统运行时 tokenizer / occurrence formation
（分词器/观察形成）结果为准，不以后验 substring 搜索补造。若原句包含“苹果”
子串但运行时未产生该 occurrence，只能在 ingress fact（入口事实）中记录，
不得补写进 signal snapshot。

保存全部 `苹果` online clusters：

- stable anchor（首 member ref）；
- export type id；
- member refs；
- member count；
- member contexts；
- vector sum；
- centroid；
- centroid hash；
- mean/internal cohesion 指标；
- nearest rival cluster；
- nearest-rival similarity；
- inter-cluster average/centroid similarity；
- provisional/stable 状态；
- 系统自身 type/relation/deposition evidence refs。

`company-bearing` / `fruit-bearing` 不作为 signal 字段写入。lab sidecar 可通过系统
lineage/relation/evidence 计算“evidence-bearing”，但不得读取
`validation_group`、`expected_role` 或 `type_anchor` 来指定 cluster 身份。
任何 evidence-bearing 都只能是 explainable derived field（可解释派生字段）：
必须输出 `*_evidence_refs` 与 `*_evidence_reason`；禁止只保存
`company_bearing: true` 一类无来源布尔值。

### 5.4 002/003 assignment matrix（指派矩阵）

对 `poly_company_002`、`poly_company_003` 的 `苹果` occurrence 保存：

- 对每个 `苹果` cluster 的 embedding component；
- symbolic component；
- blended score；
- threshold gap；
- rank；
- tie 状态；
- 最终 assignment / abstain；
- abstain reason；
- winning cluster 与 nearest rival 的差值；
- scorer 所需但当前缺失的闭合点。

只保存“assignment=cluster_x”不合格；必须保存全部逐簇可重算分量。

### 5.5 002/003 item full trace（逐题完整追踪）

每题保存：

- candidate list；
- slot groups；
- candidate evidence components；
- recurrence table 的相关条目；
- recall supports；
- step/q/advantage/margin/defer/winner；
- type assignment；
- recalled types；
- recalled winners；
- eligible deposition records；
- eligibility reason / distinct source count；
- relation/deposition lineage；
- relevance 命中的具体 term、具体 lineage sentence；
- canonical scorer 输入、输出和 reason；
- 共同 diagnostic projection readout 的输入、输出与 fingerprint。

该 trace 必须足以离线区分：

- topology/assignment 本身错；
- 正确 evidence 已存在但没有进入 winner；
- winner 已闭合但 scorer coverage 不认。

## 6. 第二档：顺手保存的 watchlist 案卷

固定 watchlist：

```text
苹果
红
红色
股价
发布
芯片
水果
公司
汁水
成熟
果园
甜
```

该列表由当前九个失败项的关键 surface 预注册，不在运行后追加。

每个 surface 仅保存轻量 baseline summary：

- occurrence count；
- cluster count；
- stable/provisional cluster count；
- top clusters by member count；
- cluster member-count distribution；
- cohesion summary；
- assignment count / abstain count / abstain reasons；
- top recalled type/deposition heads（来自系统 evidence）；
- 10k 与 30k 摘要对照（如运行时可无额外成本取得）。

watchlist：

- 不做 topology intervention；
- 不做标签分岛判断；
- 不更新本轮局部或全局 verdict；
- 不替代后续 attribute 或 crossdomain 工单。

## 7. 第三档：明确不采

本次不采、不判：

- 新跨域同形语料；
- 物理光/文学光、场/气场、力/意志力等 domain labels；
- crossdomain bridge pressure（跨域桥压）；
- overmerge verdict；
- collapse/regroup evidence；
- near-zero readout；
- 阈值 sweep；
- 全词表完整 topology；
- 全语料所有 occurrence embedding；
- 与本轮声明用途无关的全量 kernel trace。

跨域路线必须在 `M6B-CROSSDOMAIN-CORPUS-1` 用真实新语料另立站，但应复用本站
trace schema 与“可重算输入优先”规则。

## 8. 信号快照与 lab sidecar 隔离

必须物理分离：

### Signal snapshot（无标签）

只能包含运行时真实状态：

- occurrences；
- tokens/context；
- embeddings；
- clusters；
- assignments/scores；
- candidates/competition；
- type/relation/deposition/recall lineage。

禁止字段：

- `validation_group`
- `expected_role`
- `type_anchor`
- `contrast_key`
- `semantic_family`
- `company_like`
- `fruit_like`

### Lab sidecar（只读验证）

只包含：

- item ID；
- expected scorer mapping；
- validation metadata；
- signal refs；
- 评分与反事实结果。

检查器必须演示：把 lab sidecar 删除后，signal snapshot 内容和 hash 不变。

## 9. Artifact 布局

主裁决工件：

```text
memory_store/m6b_poly_company_002_attribution.json
```

仅放：

- scene fingerprint；
- frozen constants；
- baseline replay；
- projection fingerprint；
- 002/003 A/B/C/D；
- negative controls；
- 三层 verdict；
- redline checks；
- 对大 trace 的 refs/hashes。

大案卷不放进单个主 JSON，建议目录：

```text
memory_store/m6b_30k_forensic_snapshot/
  manifest.json
  baseline_floor.json
  apple_occurrences.jsonl.gz
  apple_clusters.json
  apple_vectors.npz
  assignment_matrix_002_003.json
  item_trace_002_003.json
  watchlist_surface_summary.json
  lab_sidecar.json
  integrity.json
```

若 seal 后的离线验收发现“已保存 hash、但缺少当次实际向量”的字段，可从
manifest 锁定 hash 的 embedding cache 中生成一次只读 augmentation（补充包）：

```text
memory_store/m6b_30k_forensic_snapshot_augmentation/
  manifest.json
  diagnostic_vectors.npz
  diagnostic_vector_refs.json
```

augmentation 必须：

- 引用 sealed snapshot manifest hash；
- 验证当前 embedding cache hash 与 scene fingerprint 完全一致；
- 只抽取 seal 时已经存在的实际向量，不请求 provider、不重新计算；
- 不修改原 sealed 目录；
- 不增加新的语料、标签或 verdict；
- 自身带 sha256、dtype、shape、text/ref order。

取舍：

- `苹果` vectors 用 NPZ，保留可精确重算的 float 数据；
- NPZ manifest 必须记录 dtype、shape、normalization state、vector order 与
  occurrence-ref order；
- 离线重算优先且默认使用 snapshot 内向量；不得重新请求 provider 后覆盖或替换
  snapshot vector；
- occurrences 用 gzip JSONL，避免巨型单 JSON；
- cluster/member refs 使用稳定 occurrence ref；
- 其他 watchlist 只存摘要，不存全量 vectors；
- manifest 记录每个文件的 size、row count、sha256。

## 10. Snapshot 一致性与可重算检查

机器检查至少包括：

1. scene fingerprint 完整且与第 0 站同案；
2. floor/breakdown 精确复现；
3. manifest 中每个文件 hash/row count 可验证；
4. `苹果` occurrence 数 = cluster members + pending（按在线器官真实状态守恒）；
   并分别输出 `clustered_member_count`、`pending_or_unassigned_count`、
   `duplicate_or_replayed_ref_count`、`total_occurrence_count`；
5. centroid 可由 vector sum/count 精确重算；
6. member refs 均能解析到 occurrence；
7. assignment score 可从保存的 vector/context/cluster state 重算；
8. 002/003 baseline assignment 与在线运行一致；
9. candidate/winner/scorer replay 与在线运行一致；
10. 删除 lab sidecar 不改变 signal hashes；
11. 主裁决工件只允许引用 watchlist 文件 hash，不得读取或引用其统计字段参与
    002/003 verdict；
12. 任一 threshold/config 位移报红；
13. 截断 occurrence、篡改 vector、交换 member ref 均被 integrity check 抓住。

## 11. 本轮离线反事实能力

快照验收后，离线诊断必须能完成：

- A：原 topology/assignment + 共同 projection；
- B/T1：隔离现有嫌疑 cluster 后由冻结 assignment 重算；
- B/T2：用保存的 `苹果` occurrences/vectors/context 在冻结
  `0.46/0.125` 下重构 topology 并重算 assignment；
- C：原 topology/assignment 下，仅让 assignment-bound eligible evidence
  进入共同 projection；
- D：原 winner 下，仅 scorer coverage replay；
- fruit 负对照；
- topology changed / assignment held 对照；
- 003 30k 同案承重复核。

若这些操作仍需读取 Leipzig 原始 30k 并重建 scheduler，快照验收失败。

## 12. 运行与资源边界

- 真实采集脚本手动运行，不进入 fast tier；
- 必须 WMI 脱离会话；
- 每 1k 仅写进度，不把不完整快照冒充正式 artifact；
- 允许临时 checkpoint 以防进程回收，但最终 snapshot 必须由完成态 seal；
- 完成前写临时目录，全部 integrity check 通过后原子 rename；
- 失败或中断保留日志，临时目录不得被默认消费者读取。

fast tier 只加入小型检查：

- schema/manifest validator；
- label isolation；
- hash/tamper teeth；
- verdict routing；
- projection fingerprint；
- synthetic assignment-score replay。

## 13. 本站裁决流程

1. 写快照采集器与纯检查器；
2. 小型 synthetic/smoke（合成/冒烟）证明 schema 可重算；
3. WMI 完整重放一次 30k；
4. seal snapshot；
5. 离线运行 `M6B-POLY-COMPANY-002-ATTRIBUTION`；
6. 只更新：
   - `local_verdict_002`
   - `support_verdict_003`
   - `updated_failure_attribution_0_verdict`
7. watchlist 不进入裁决；
8. 更新第 0 站 artifact、spec、DECISIONS、STATE、logs。

## 14. 合法出口

### `merged`

仅当：

- 002 定罪层 3/4；或
- 002 层 6且 003 严格确认层 3/4；
- 所有承重负对照通过。

### `blocked`

任一：

- 002 inconclusive；
- 003 support inconclusive；
- 003 原层 3被降级且无其他严格层 3/4；
- scene mismatch；
- snapshot 不可重算；
- label isolation 失败；
- 反事实更换超过一层。

本站不产生 serial。

## 15. 杀死测试

1. scene hash 位移必须拒绝接第 0 站；
2. floor 27/36 之外必须 scene mismatch；
3. 删除一个 `苹果` occurrence 必须守恒失败；
4. 篡改 vector 必须 hash 或 assignment replay 失败；
5. 交换 cluster member ref 必须 centroid/cohesion/replay 失败；
6. 只存最终 assignment、不存逐簇 score 的伪快照必须 schema 失败；
7. signal snapshot 出现 validation 字段必须 label isolation 失败；
8. lab sidecar 删除后 signal hash 变化必须失败；
9. watchlist 被写入 verdict 输入必须失败；
10. T3 oracle 不得定罪层 3；
11. 无 closed winner 不得定罪层 6；
12. threshold 0.46/0.125 位移必须失败。

## 16. 验收线

- 完整重放只执行一次并成功 seal；
- 正式 sealed 30k 基准唯一；失败/中断/unsealed 运行允许同 schema 重试但不被
  默认消费者读取；
- baseline 精确同案；
- 第一档字段齐全且可离线重算；
- watchlist 摘要齐全但未进入裁决；
- signal/lab 物理隔离；
- 002/003 离线 A/B/C/D 不访问 Leipzig 30k；
- 主工件与大案卷分离；
- 所有 integrity 与杀死测试通过；
- 无信号侧 diff；
- 真实脚本不进 fast tier；
- 小型检查进入 fast tier；
- fast/full 回归全绿；
- 交付记录写回本 spec。

## 17. 不做清单

- 不修 attribute；
- 不修 polysemy；
- 不开 FLOOR-REPAIR；
- 不开 OVERMERGE；
- 不采跨域语料；
- 不建 collapse/regroup；
- 不改 scorer map；
- 不进行阈值探索；
- 不因采集更多数据而扩大本轮结论。

## 交付记录

### 改动清单

- 新增 `weilan/lab/m6b_30k_forensic_snapshot.py`，支持 `--capture`、
  `--validate`、`--smoke`。
- 新增 `weilan/lab/m6b_30k_forensic_snapshot_check.py`，只覆盖 schema、
  integrity（完整性）、label isolation（标签隔离）和坏路径，不执行规模重放。
- 正式工件封存于 `memory_store/m6b_30k_forensic_snapshot/`，signal snapshot
  与 `lab_sidecar.json` 物理分离。
- attribution 所需但主快照未内嵌的目标/lineage 向量，按本 spec 允许路径从
  manifest 锁定的既有 cache 精确提取到独立 augmentation；未调用 provider，
  未覆盖主快照向量。

### 规模运行

- WMI 脱离进程 PID 5848 完成正式 30k capture，stderr 空。
- 每千条进度完整到 `30000/30000`。
- floor 精确复现 `27/36` 与原四组分数、同 9 个失败 ID。
- 正式输出：14 个 runtime-tokenized `苹果` occurrences、6 个 online clusters。

### 快照完整性

- capture 结束自动 seal 成功。
- 独立 `python -m weilan.lab.m6b_30k_forensic_snapshot --validate`：
  `PASS`，10 个文件、14 occurrences、6 clusters。
- occurrence/member/pending 守恒、centroid replay、逐簇 assignment components、
  signal label isolation、sidecar-free signal hashes 均通过。
- augmentation 校验：12 个文本、shape `[12, 384]`，snapshot/cache hash 闭合。

### run_all 尾部

- snapshot `--validate`、augmentation validate、归因 artifact validate 均 PASS。
- fast tier：31/31 PASS，472.3s，jobs=4。
- full tier：38/38 PASS（31 fast + 7 perf），493.4s，jobs=4。

### 变异输出

- sealed 30k 已存在时拒绝重复正式 capture。
- unsealed/缺 manifest、文件 hash 位移、守恒失败、centroid replay 失败、
  signal label contamination、assignment components 缺失均拒绝消费。
- watchlist 统计不进入 attribution verdict，只允许保留其文件 hash。

### 未决问题

- 本快照已完成“完整规模重放必须沉淀可复用 trace”的目标。
- crossdomain（跨域）证据仍未采集；不得从本 30k 案卷提前输出 overmerge verdict。
