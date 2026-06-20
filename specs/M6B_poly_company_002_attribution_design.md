# M6B-POLY-COMPANY-002-ATTRIBUTION 设计

状态：**已实现并完成裁决（2026-06-20）**。
归属：M6B-FAILURE-ATTRIBUTION-0 的窄补证，不另算路线站点。
性质：诊断，不修复；不调参；不动信号侧；不扩大到 attribute 修复或
OVERMERGE 实验。

数据前置修订（2026-06-20）：本工单不再自行执行一次 002/003 专用 30k 重放；
统一消费 `specs/M6B_30k_forensic_snapshot_design.md` 产出的可复用快照。真实
30k 只在 FORENSIC-SNAPSHOT-1 中运行；本工单 A/B/C/D 必须离线完成。

证据输入：

- `memory_store/m6b_failure_attribution_0_trace.json`
- `memory_store/m6b_failure_attribution_0.json`
- `memory_store/m6b_entry1_floor_breakdown_30k.json`
- `specs/M6B_failure_attribution_0_design.md`

## 1. 唯一目标

解除 `poly_company_002`（“苹果股价上涨”，期望
`type_of:apple_company`）的 inconclusive，严格裁定为：

- 层 3：type topology / assignment（类型拓扑/指派）错误；
- 层 4：正确 type/recall evidence（类型/召回证据）已存在，但没有兑现进
  winner（胜者）；
- 层 6：系统已完成正确 winner 闭合，仅 scorer coverage（评分覆盖）失真；
- inconclusive：任何单层因果链不能干净成立。

本站同时用同一 harness（实验框架）复核 `poly_company_003` 的承重层 3结论。
003 不是新增归因对象，只用于确认第 0 站 `merged` 所依赖的既有层 3证据达到
30k 同案反事实强度。

本站不讨论如何修题，不修改第 0 站其余七项归因。

## 2. 冻结现场与红线

默认读取既有 30k trace，不完整复跑 30k。只有发现本工单所需字段缺失时，才可
路由到 `M6B-30K-FORENSIC-SNAPSHOT-1` 补齐，不得在本工单私自再开专用重放。
快照必须与第 0 站同案：

- floor=`27/36`；
- 同 9 个失败项；
- `AVG_LINK_THRESHOLD=0.46`；
- `SPLIT_DELTA=0.125`；
- 同语料、同 scorer map、同 provider。

禁止：

- 修改 `role_rules.py`、`slot_competition.py`、`type_clusters.py`、
  `working_frame.py`、`online_type.py`、`eval_20_8d.py`；
- 搜索或调整阈值；
- 给主链注入 `apple_company` 标签；
- 先修 attribute；
- 启动 FLOOR-REPAIR、CROSSDOMAIN-CORPUS 或 OVERMERGE；
- 用“让题过了”代替单层因果证明。

## 3. 共同 diagnostic projection readout（诊断投影读出）

层 3与层 4对照必须复用**同一个纯 lab-side 函数**：

```text
current occurrence
+ selected type assignment
+ eligible type/recalled evidence
→ diagnostic winner candidate
→ 既有 canonical scorer
```

约束：

1. A/B/C 各臂调用同一函数、同一参数、同一 scorer；
2. 函数不得读取 `expected_role`、`type_anchor`、validation label 来选择义项；
3. 函数只能消费系统已有 assignment、cluster member lineage、recall relation、
   deposition lineage；
4. 没有足够 evidence 时必须 abstain（弃权），不得猜 company；
5. 输出只在 lab verdict 副本中存在，不进入 records、type store、recurrence 或
   下一帧；
6. 层 3干预不得增强 projection；层 4干预不得改变 topology/assignment。

该函数本身不是修复器官，只是让“已有类型证据是否足以闭合成 scorer 可读 winner”
可被同一把尺测量。

## 4. 合法 topology intervention（拓扑干预）来源

层 3干预按证据强度分级，只允许前两级定罪：

### T1：existing-cluster reassignment（既有簇重指派）

在 30k 已有 `苹果` clusters 中寻找 company-bearing cluster：

- company evidence 必须来自系统 lineage，例如 cluster members、eligible
  `type_of:苹果:公司` recall/deposition records 或与该 cluster 绑定的关系；
- `company-bearing` 的判定必须来自系统自身 lineage/relation/evidence，
  不得读取 `validation_group`、`expected_role` 或 `type_anchor`；
- 不得由 lab label 指定“这个簇就是 company”；
- 只把当前 occurrence 重新走原 assignment 算法，或隔离被怀疑错误吞并的
  fruit-majority cluster 后重新指派；
- 不手工指定最终 type_id。

### T2：frozen-criterion topology rebuild（冻结判据拓扑重构）

仅对 surface `苹果` 的既有 30k occurrences 构造副本，在原判据
`0.46/0.125` 下做合法重构或隔离消融：

- occurrence、embedding、symbolic context 全部保持；
- 允许冻结/隔离一个嫌疑 cluster 或 lineage 后重新构造；
- 不允许使用标签切分成员；
- 不允许手工捏造 company cluster；
- 新 topology 只存在于 lab 副本。

### T3：oracle upper bound（预言机上界）

若 T1/T2 均无法形成可测 company assignment，可用 validation label 人工分簇，
但只能回答“如果 topology 完美，理论上能否恢复”，**不得定罪层 3**，输出必须
标记 `oracle_only`。

## 5. 实验矩阵

002 为主审，003 为承重复核。每题均跑：

| 臂 | Topology / assignment | Projection | 用途 |
|---|---|---|---|
| A baseline | 原 30k 状态 | 共同 readout | 基线 |
| B layer-3 | 仅 T1/T2 合法 topology/assignment 干预 | 与 A 完全相同 | 层 3 |
| C layer-4 | 原 topology/assignment | 只允许已有正确 evidence 进入共同 readout | 层 4 |
| D layer-6 | 原状态、原 winner | 仅扩 scorer coverage | 层 6 |

### A 臂

- 记录当前 `苹果` assignment、similarity、abstain reason；
- 记录六个 `苹果` cluster 的 member composition、cohesion、与当前 occurrence
  的逐簇 score；
- 记录与当前 sentence 相关的 recalled types、recalled winners、
  winner supports；
- 共同 readout 的输出必须保持当前失败。

### B 臂：层 3反事实

- 只替换 `苹果` topology/assignment 副本；
- candidates、slot competition、scorer、共同 readout 均冻结；
- 记录 assignment 是否自然转入 company-bearing cluster；
- 记录 canonical scorer 是否经同一 readout 恢复。

层 3定罪要求全部成立：

1. A 的 assignment 错误或弃权；
2. T1/T2（非 T3）使 assignment 自然变为 company-bearing；
3. A/B 使用同一 projection readout，只有 B 恢复；
4. topology 有变化但 assignment 保持原值的负对照不得恢复；
5. fruit 负对照不得被吸入 company；
6. 其他八个失败项及原正确题不位移。

### C 臂：层 4反事实

保持 A 的 topology/assignment，不改变 type_id。先证明已有正确 company
evidence 同时满足：

1. 与当前 occurrence 相关，而非仅与 surface `苹果` 泛相关；
2. 已达到现有 recall/deposition 资格门；
3. evidence 指向 company，不能来自 fruit-majority 的标签外推；
4. evidence 在 baseline 已存在，不由 C 臂新造；
5. 唯一断点是 evidence 没有闭合进 winner。

只允许将该 evidence 输入共同 projection readout。恢复才定罪层 4。

仅“recalled winner 列表里出现 `rec:type_of:苹果:公司`”不构成充分条件；必须
证明 relevance（相关性）、eligibility（资格）和 direction（方向）三者都成立。

### D 臂：层 6反事实

层 6继续执行第 0 站严格闸门：

- baseline 已有 closed winner；
- winner 已表达 `苹果 → company-like head`；
- M3c/M3d type evidence 正确；
- 只因 head 不在 scorer map 而失分；
- 扩 coverage 不改候选、winner、topology。

当前 trace 中 002/003 均无 closed company winner，因此 D 预期应拒绝。除非新
trace 推翻该事实，否则层 6不是现实候选。

## 6. 负对照与杀死测试

1. **fruit misassignment tooth**：将一个已正确 fruit item 送入 B 臂；
   若被 company topology 吸入或仍判正确，层 3干预无效。
2. **topology-without-assignment tooth**：topology 改变但强制保留 A assignment；
   必须不恢复。
3. **projection theft tooth**：A assignment 明确错误时，C 不得通过无关
   company evidence 冒充层 4。
4. **scorer theft tooth**：无 closed winner 时，D 必须拒绝层 6。
5. **label topology tooth**：若 topology 构造读取 `expected_role/type_anchor`，
   必须降级 `oracle_only`，禁止层 3定罪。
6. **003 proxy tooth**：仅 M3d LOO（留一法）代理恢复、30k B 臂不恢复时，
   003 原层 3结论必须降级，不得继续承重。
7. **frozen-threshold tooth**：检测 0.46/0.125 位移立即报红。

## 7. 输出工件

新增：

`memory_store/m6b_poly_company_002_attribution.json`

至少包含：

```text
scene_fingerprint
frozen_constants
projection_readout_fingerprint
items:
  poly_company_002:
    baseline
    cluster_scores
    relevant_evidence
    arms.A/B/C/D
    negative_controls
    convicted_layer | inconclusive
  poly_company_003:
    same fields
    prior_layer3_confirmed | prior_layer3_downgraded
global_verdict
redline_checks
```

`global_verdict` 必须拆成三个不混淆的字段：

```text
local_verdict_002 =
  layer3 | layer4 | layer6 | inconclusive
support_verdict_003 =
  confirmed | downgraded | inconclusive
updated_failure_attribution_0_verdict =
  merged | blocked
```

不得反向修改第 0 站 raw trace。完成后由归因器读取本工件，生成新版
`m6b_failure_attribution_0.json`。

本工件必须引用 forensic snapshot manifest/hash；若 A/B/C/D 仍需访问 Leipzig
原始 30k 或重建 scheduler，本工单验收失败。

## 8. 合法裁定

### 002 层 3

仅 B 满足全部层 3条件；C/D 不成立。

### 002 层 4

A assignment/type evidence 已正确且 C 单独恢复；B 非必要；D 不成立。

### 002 层 6

D 满足严格闸门；不能靠 C 生成 winner 后再声称 coverage。

### inconclusive

任何臂同时更换两层、只有 T3 oracle 恢复、负对照失败、或单层干预均不恢复。

## 9. 第 0 站全局 verdict 更新

- 002 或严格复核后的 003 定罪层 3/4 → `merged`；
- 002 层 6且 003 严格复核仍为层 3/4 → `merged`；
- 003 严格复核降级，且无其他严格层 3/4 → 不沿用旧 merged 依据，保持
  `blocked`；
- 002/003 任一承重项 inconclusive → `blocked`；
- 本补证不产生 `serial`：它只裁决当前 blocked 能否解除；serial 必须由完整
  第 0 站全部 polysemy 归因共同推出。

## 10. 验收线

- 默认运行不重放 30k；
- 只审 002，附带复核 003；
- A/B/C 共用同一 projection readout fingerprint；
- T1/T2 与 T3 明确区分；
- 层 3/4/6 每项均有单层必要且充分证据；
- 七个杀死测试均演示坏路径被拒；
- `AVG_LINK_THRESHOLD=0.46`、`SPLIT_DELTA=0.125` 未位移；
- 无信号侧 diff；
- 纯逻辑/小型坏路径检查进入 fast tier，回归网只增不减；
- 真实 002/003 诊断脚本手动运行，不进入 fast tier，避免日常门禁变胖；
- 定向检查、fast tier、提交前 full tier 全绿；
- 交付记录写回本 spec；裁决写 DECISIONS，事实写 STATE，raw 输出归 logs。

## 11. 不做清单

- 不实现 FLOOR-REPAIR；
- 不修改 attribute 候选通道；
- 不采集跨域语料；
- 不运行 OVERMERGE verdict；
- 不构建 collapse/regroup；
- 不修改 scorer map 作为产品修复；
- 不因直觉“大概率 merged”降低因果通过线。

## 交付记录

### 改动清单

- 新增 sealed snapshot（封存快照）离线消费者：
  `weilan/lab/m6b_poly_company_002_attribution.py`。
- attribution（归因）入口不访问 Leipzig，不重建 scheduler，不请求 provider；
  只读 30k sealed snapshot 与其 manifest-locked embedding cache 补件。
- 补件独立封存于
  `memory_store/m6b_30k_forensic_snapshot_augmentation/`，保存 12 个诊断文本
  的实际 384 维向量、顺序、dtype、逐向量 hash、源 snapshot/cache hash。
- fast tier 仅加入纯逻辑坏路径检查
  `weilan/lab/m6b_poly_company_002_attribution_check.py`；真实归因仍手动执行。

### run_all 尾部

- 定向三项检查、artifact validate、layout/doc 均 PASS。
- fast tier：`python -m weilan.lab.run_all --jobs 4`
  → `RESULT: PASS (31/31 fast-tier suites green, 472.3s, jobs=4)`。
- full tier：`python -m weilan.lab.run_all --all --jobs 4`
  → `RESULT: PASS (38/38 suites green [31 fast + 7 perf], 493.4s, jobs=4)`。

### 变异输出

- sealed snapshot、augmentation、projection fingerprint、0.46/0.125 任一位移均拒绝。
- 无 assignment 时 C 臂弃权；无 closed company winner 时 D 臂拒绝层 6。
- T2 将 14 个 30k `苹果` occurrences 合成单簇后，002/003/fruit control 均低于
  assignment threshold；因此 B 臂不构成层 3恢复。
- 002 原 assignment 保持不变时，eligible company lineage 对当前 occurrence
  的最高 frozen blended relevance（冻结混合相关度）为 `0.485071`，高于
  `0.46`；同一 readout 选择 company evidence 并由 canonical scorer 恢复。
- 003 原 assignment 与 T2 assignment 均 abstain，旧层 3代理结论降级。

### 未决问题

- `local_verdict_002=layer4`。
- `support_verdict_003=downgraded`。
- `updated_failure_attribution_0_verdict=merged`。
- 本站只完成诊断，不实现 projection 产品修复。
- **路线纠正（2026-06-20，见 DECISIONS）**：本文件 `merged` 仅表示第 0 站 blocked
  解除，**非** FLOOR-REPAIR 与 OVERMERGE 合并。下一站**不得**因 `merged` 直接启动
  under-split/overmerge 双向判据实验；后续按**串行**先处理 FLOOR-REPAIR 侧
  layer1/layer4/layer6，OVERMERGE 仍在 `M6B-CROSSDOMAIN-CORPUS-1` 后另审。
- attribute layer1 = `M6a-PROFILE-DRIFT-1` 老战场 30k 复发；FLOOR-REPAIR 前先核
  “候选未生成（前置门控）还是生成后竞争输”；若恢复必牺牲 M1 或硬压全局统计 →
  触发 PROFILE-DRIFT 死刑线、上交架构/自调节层，不在候选规则层修。
