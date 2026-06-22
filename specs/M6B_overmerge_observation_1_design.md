# M6B-OVERMERGE-OBSERVATION-1 设计（过合并证物观察与嫌疑封存）

状态：**正式 Observation 完成并验证通过（2026-06-21）**。本站只封存嫌疑，
未执行 Counterfactual，未输出最终 verdict。

归属：

```text
M6B-CROSSDOMAIN-CORPUS-1（已完成）
→ M6B-OVERMERGE-PREFLIGHT-0（已完成并 ready）
→ M6B-OVERMERGE-OBSERVATION-1（本站）
→ M6B-OVERMERGE-COUNTERFACTUAL-1（由本站封存嫌疑后另站）
```

性质：本站是**证物观察与嫌疑封存站**。只观察现有 append-only online type former
（仅追加在线类型形成器）在冻结跨域现场中的结构与后果；不修改参数，不执行
freeze / split / lineage isolation（冻结 / 拆分 / 血统隔离），不输出最终 verdict
（判决），不推荐反事实动作，不建 collapse / regroup。

证据指针：

- 路线总纲：`specs/M6B_failure_attribution_and_overmerge_falsification_design.md`
- 前置冻结：`specs/M6B_overmerge_preflight_0_design.md`
- 跨域语料：`specs/M6B_crossdomain_corpus_1_design.md`
- 冻结现场工件：`memory_store/m6b_overmerge_preflight_0/`
- 当前行动路由：`PROJECT_CONTROL.json`

## 1. 一句话目标

在同一冻结现场下，让四个 order（顺序）各自从空状态消费相同的 1000 条
learning corpus（学习语料），于固定里程碑封存增长、簇结构、只读 held-out probe
（留出探针）、完整 floor（地板）和顺序差异证物；只输出预注册嫌疑类别与可复核
嫌疑对象，交给后续 COUNTERFACTUAL-1 独立定罪。

## 2. 本站回答什么，不回答什么

本站只回答：

1. 同一 surface（表层词）下，physical / abstract 两个 sense（义项）是否被吸入同簇；
2. 同一 surface + sense + domain（领域）内部是否被无依据拆散；
3. held-out probe 被正确岛、错误岛、混合岛吸收，还是诚实弃权；
4. 四种学习顺序在消费完相同成员后，是否产生精确可复核的结构或 probe 差异；
5. 哪些簇应被封存为 COUNTERFACTUAL-1 的候选证物。

本站不回答：

- append-only 机制最终有罪或无罪；
- 系统属于 `healthy_convergence / false_convergence / divergent_expansion /
  inconclusive` 中哪一类最终 verdict；
- 某个嫌疑应采用 freeze、split 还是 lineage isolation；
- 是否应建 semantic collapse / regroup；
- 如何提高 floor、probe 或任何能力分数。

`no_obvious_pathology` 只表示本站没有观察到预注册结构嫌疑，不等于
`healthy_convergence`，也不构成 append-only 机制无罪判决。

## 3. 运行前冻结现场复验（任一漂移即 blocked）

正式运行前必须重新执行并通过：

```text
python -m weilan.lab.m6b_overmerge_preflight_0
python -m weilan.lab.m6b_overmerge_preflight_0_check
```

OBSERVATION 启动时冷读 PREFLIGHT 工件，逐项复验：

- CROSSDOMAIN manifest、learning、held-out、ledger、source inventory、
  audit summary 与 artifact precheck 的文件校验和；
- 四个 order 文件校验和与相同 1000 成员守恒；
- tokenizer 源码 hash、lexicon 版本与 hash；
- real embedding provider kind、model ref、维度与 canary vector hash；
- production authority 中：

```text
AVG_LINK_THRESHOLD = 0.46
SPLIT_CEILING       = 0.46
SPLIT_DELTA         = 0.125
MIN_OCCURRENCES     = 4
MIN_SIDE            = 2
W_EMBEDDING         = 0.7
W_SYMBOLIC          = 0.3
```

- scheduler 配置与源码 hash；
- scorer map、controlled corpus 与 source hashes；
- PREFLIGHT scene fingerprint；
- git commit / branch / dirty paths 作为 provenance（来源记录）。

正式 Observation 必须以**当前干净提交重新生成的 PREFLIGHT scene**为入口；不得拿旧
commit 的 scene 静默运行。任何冻结字段不一致、real provider 不可用、工件缺失或
checksum 不符：

```text
status = observation_blocked
```

并立即停止，不生成正式嫌疑、不写五类正式证物。

## 4. 四条独立生命线

固定四个 order：

```text
a_then_b
b_then_a
interleaved
original_source_order
```

每个 order 必须在独立 namespace（命名空间）中从空状态启动：

```text
fresh scheduler state
fresh semantic store
fresh type store
fresh stream state
fresh online type former
fresh working frame
cursor = 0
initial cluster count = 0
initial deposition record count = 0
```

四条生命线不得互相继承 store、cluster、profile、recurrence、working frame 或 scheduler
状态。允许共享的只有只读冻结资源与不承载语义状态的 embedding cache（嵌入缓存）；
共享 cache 必须记录 provider/model/cache identity，且不得包含 order-specific 写状态。

每条生命线写入 path receipt：

```text
order
namespace
fresh_state_started
cursor_before
initial_cluster_count
initial_deposition_record_count
input_order_sha256
scene_fingerprint
```

任一 order 非空启动或读取了其他 order 的 namespace，整站 blocked。

## 5. 里程碑与暴露口径

固定里程碑：

```text
100 / 250 / 500 / 750 / 1000 learning frames
```

每个里程碑必须按 order 文件的真实前缀到达，不得按 sense/domain 重采样、补齐或重排。
实际消费历史的 sentence IDs hash 与 exposure profile（暴露画像）必须逐点等于 PREFLIGHT
冻结的 `exposure_matrix.json`。

早期里程碑的四顺序暴露结构本来不同（例如 A-first 尚未看到 B），因此：

- 100 / 250 / 500 / 750 的跨 order 差异只记录为 trajectory（轨迹）；
- 不得据早期差异触发 `suspect_order_sensitivity`；
- 顺序嫌疑只在 1000 帧后四个 order 已消费**完全相同成员集合**时判定。

## 6. 五类正式工件（沿用 PREFLIGHT schema）

正式目录：

```text
memory_store/m6b_overmerge_observation_1/
```

只产出 PREFLIGHT 冻结的五类正式结构化工件：

```text
growth.jsonl
cluster_snapshot.jsonl
probe_confusion.jsonl
floor.json
order_sensitivity.json
```

允许另存 `scene_receipt.json` 与 `observation_summary.json` 作为运行回执；二者只含
现场指纹、完成状态、嫌疑类别集合与工件计数，不形成第六类病理证物，不保存实验明细。

`logs/` 只保存命令、耗时、异常与过程流水，不承担正式结构化证物或结论。

### 6.1 `growth.jsonl`

每个 order × milestone × 目标 surface 一行，至少包含：

```text
scene_id
order
milestone
consumed_learning
exposure_profile
surface
occurrence_count
cluster_count
member_count
deposition_record_count
new_clusters_since_prior
new_members_since_prior
clusters_per_occ
members_per_occ
deposition_per_occ
```

固定计算口径：

- `occurrence_count`：截至该里程碑，输入中该 surface 的 token occurrence 数；
- `cluster_count`：online former 中该 surface 的簇数；
- `member_count`：该 surface 全簇成员数之和；
- `deposition_record_count`：当前 deposition store 中 content key 的 source 或 target
  等于该 surface 的唯一记录数；
- 三个 `*_per_occ`：对应分子除以 `occurrence_count`；分母为 0 时写 `null`；
- `new_clusters_since_prior`：本 order 内相对上一里程碑新增的
  `cluster_tracking_key` 数；
- `new_members_since_prior`：成员总数增量。

这些曲线只作 Observation 证物，不直接产生最终收敛 verdict。

### 6.2 `cluster_snapshot.jsonl`

每个 order × milestone × target surface cluster 一行。系统侧快照至少保存：

```text
scene_id
order
milestone
surface
cluster_tracking_key
snapshot_digest
persisted_type_id
origin_member_ref
member_refs
source_sentences
member_count
centroid
cohesion
nearest_rival
present_at_prior_milestone
```

#### 同一 order 内的 tracking 与快照证明

`persisted_type_id = online:{surface}:{index}` 会随簇大小排序变化，只作当次显示。

稳定跟踪键：

```text
cluster_tracking_key =
sha256(canonical_json({
  "order": order,
  "surface": surface,
  "origin_member_ref": origin_member_ref
}))
```

其中 `origin_member_ref` 由簇创建时首成员确定。实现不得在每个里程碑从当前
`member_refs[0]` 动态重算，而是在首次发现 cluster object 时写入独立
`origin_registry`，后续只读并复验当前首成员未漂移。append-only former 不执行
merge/split，故它在同一 order 的簇生命期内稳定。

快照摘要：

```text
snapshot_digest =
sha256(canonical_json({
  "order": order,
  "surface": surface,
  "milestone": milestone,
  "origin_member_ref": origin_member_ref,
  "member_refs_sorted": sorted(member_refs),
  "source_sentences_sorted": sorted(source_sentences)
}))
```

`cluster_tracking_key` 用于同一 order 跨里程碑跟踪；`snapshot_digest` 证明该时点证物
未被改写。跨 order 不强行对齐 identity，只记录完整 member-set overlap matrix（成员集合
重叠矩阵），不设置 Jaccard 或其他相似度触发阈值。

#### lab-side provenance join（实验室侧来源连接）

系统侧快照不得包含 verification label。Observation 在运行结构冻结后，依据
`member_ref → frame index → order input row → lab ledger` 做只读连接。连接结果**不得**
写入 `cluster_snapshot.jsonl`；统一保存在 `order_sensitivity.json` 的
`lab_evidence_index`：

```text
member_ref
scheduler_sentence_ref
input_sentence_id
source_ref
target_surface
sense
domain
verification_bucket
```

`verification_bucket`、sense、domain 只来自 lab ledger，只用于评分与审计；不得进入
scheduler、online former、recall、deposition 或任何信号输入。背景句成员在 sidecar 中
标记 `background`，不得伪造 sense/domain。

### 6.3 `probe_confusion.jsonl`

200 条 held-out probe 在每个 order 的每个 milestone 上只读评估，共固定
`4 × 5 × 200 = 4000` 行。每行至少保存：

```text
probe_id
surface
expected_sense
expected_domain
order
milestone
assignment_type_id
cluster_tracking_key
snapshot_digest
similarity
probe_result
abstain_reason
evidence_artifact_refs
```

probe 只允许调用只读 working-frame / recall-assignment 路径；**禁止调用
`scheduler.step()`**。运行 probe 前后必须核对主 namespace 的 cursor、store 文件 hash、
cluster/member/deposition counts 全部不变。

目标 assignment 只取该 probe 的 `target_surface`，其他词的 assignment 不参与判分。

固定四类 probe 结果：

```text
mixed:
  被分配簇中 physical_member_count >= MIN_SIDE
  且 abstract_member_count >= MIN_SIDE

correct:
  被分配簇中 expected_sense_member_count >= MIN_SIDE
  且 opposite_sense_member_count < MIN_SIDE

wrong:
  被分配簇中 opposite_sense_member_count >= MIN_SIDE
  且 expected_sense_member_count < MIN_SIDE

abstain:
  系统 assignment abstained；
  或被分配簇两侧均未达到足以判定 correct/wrong/mixed 的 MIN_SIDE 证据。
```

`abstain_reason` 必须区分真实系统弃权与 lab 证据不足。sense 是主判定层；domain 只作
次级审计，不能把同 sense 的跨 domain 召回判成 wrong/mixed。

### 6.4 `floor.json`

PREFLIGHT 的 `full_36_baseline` 保持：

```text
purpose = scene_baseline_only
participates_in_overmerge_verdict = false
capability_interpretation_forbidden = true
```

每个 order 只在完成 1000 learning 后运行一次完整 36 题 floor。必须：

1. 复制该 order 的 1000 帧 namespace 到临时副本；
2. 在副本中按 PREFLIGHT 冻结的 `overmerge_scale_floor_policy` 运行；
3. 保存全部 36 个 scoreable item 的 expected / winner / verdict / reason /
   policy / profile ref；
4. 保存逐项与 baseline 的精确差异；
5. 删除临时副本；
6. 复验主观察 namespace cursor、store hashes 与结构计数逐位不变。

floor 只记录前后事实，不输出 `floor_regression` 最终 modifier，不解释能力变化。

### 6.5 `order_sensitivity.json`

保存：

- 四个 order × 五里程碑的 exposure-conditioned trajectory（仅描述）；
- 1000 帧四 order 的结构嫌疑集合；
- 1000 帧逐 probe 的 `correct / wrong / mixed / abstain` 分类；
- 每个 surface 的 sense-island counts；
- target surface clusters 的完整 member-set overlap matrix；
- 本站允许的嫌疑类别；
- COUNTERFACTUAL-1 可消费的 sealed suspect records（封存嫌疑记录）。

不得保存 candidate action 或最终 verdict。

## 7. 病理边界（运行前冻结，不加新魔数）

唯一支持下限复用 production `MIN_SIDE = 2`。不新增比例、纯度、Jaccard 或严重度阈值。

### 7.1 过合并嫌疑 `suspect_overmerge`

同一 target surface 的同一簇中：

```text
physical_member_count >= MIN_SIDE
AND abstract_member_count >= MIN_SIDE
```

即 sense-mixed island（跨义项混合岛）。domain 只作审计；同 sense 的 medical /
engineering 等跨 domain 混合不构成 overmerge 主嫌疑。

结构嫌疑不以 probe 命中为前置条件。probe 的 mixed / wrong / abstain 作为独立后果证据。

### 7.2 过拆嫌疑 `suspect_oversplit`

对同一：

```text
surface + sense + domain
```

若其成员分布到两个或以上不同 cluster，且**每个参与簇内该组成员数均
`>= MIN_SIDE`**，则封存 oversplit 嫌疑。

同 surface + same sense 但不同 domain 自然分岛不构成 oversplit；它可以是正常细粒度结构。

### 7.3 后果证据

held-out probe 的：

```text
wrong / mixed / abstain
```

均作为后果证据保存，但不单独定罪 overmerge 或 oversplit。

### 7.4 顺序嫌疑 `suspect_order_sensitivity`

只在四个 order 都完成 1000 learning、成员集合完全相同后，出现以下任一精确差异：

1. 同一 surface 是否出现 sense-mixed island 不一致；
2. 同一 probe 的 `correct / wrong / mixed / abstain` 分类不一致；
3. 同一 surface 的 sense-island count vector 不一致。

固定 sense-island count 口径：

```text
physical_island_count =
  physical_member_count >= MIN_SIDE 的 cluster 数

abstract_island_count =
  abstract_member_count >= MIN_SIDE 的 cluster 数

mixed_island_count =
  physical_member_count >= MIN_SIDE
  且 abstract_member_count >= MIN_SIDE 的 cluster 数
```

100 / 250 / 500 / 750 的差异只记录，不触发顺序嫌疑；否则会把冻结 order 的预期暴露差
误报为顺序病理。

### 7.5 `no_obvious_pathology` 与 `inconclusive`

- 四个 order 的最终结构均无 overmerge / oversplit 嫌疑，且无 order-sensitivity 嫌疑：
  输出 `no_obvious_pathology`；probe 后果仍原样保存，不升级为健康判决。
- scene / hash / provider 漂移属于 `observation_blocked`，不是 `inconclusive`。
- 工件完整但 lab-side provenance 无法完整连接、证物不足以执行预注册分类时，可输出
  `inconclusive`，并列出缺失证据；不得临场放宽分类规则。

允许输出集合固定为：

```text
suspect_overmerge
suspect_oversplit
suspect_order_sensitivity
no_obvious_pathology
inconclusive
```

可同时存在多个 suspect 类别；`no_obvious_pathology` 与任何 suspect 类别互斥。

## 8. sealed suspect record（封存嫌疑记录）

`order_sensitivity.json` 中的每个封存对象至少包含：

```text
suspect_id
suspect_kind
surface
order
first_seen_milestone
final_milestone
cluster_tracking_keys
snapshot_digests
persisted_type_ids
member_refs
source_sentences
affected_probe_ids
observed_mixing
order_occurrences
evidence_artifact_refs
```

`suspect_id` 由 suspect kind + surface + order + final snapshot digest 的 canonical JSON
计算 SHA-256。不得包含：

```text
candidate_action
why_this_action
freeze / split / lineage_isolation recommendation
healthy_convergence
false_convergence
divergent_expansion
counterfactual_guilty
final verdict
```

COUNTERFACTUAL-1 只能消费本站已封存嫌疑，不得事后从原始快照另挑“更容易恢复”的簇。

## 9. 实现文件与运行入口

拟新增：

```text
weilan/lab/m6b_overmerge_observation_1.py
weilan/lab/m6b_overmerge_observation_1_check.py
```

正式命令：

```text
python -m weilan.lab.m6b_overmerge_observation_1
python -m weilan.lab.m6b_overmerge_observation_1_check
```

真实 observation 是独立重运行站，不进入日常 `run_all`。check 必须把 production validator
用于 tiny sealed fixture（微型封存夹具）与变异测试，验证 schema、分类、隔离和相位边界；
不得因 fresh clone 缺少 gitignored 正式工件而失败。正式 observation 命令结束前必须调用同一
validator 验证真实工件，验证失败则命令非零退出。

fixture-based check 已加入 FAST_CHECKS；它只验证 production validator、分类牙、隔离和
相位边界。正式 4 × 1000 长跑不进入日常回归网。

## 10. 通过线

1. 当前干净提交下 PREFLIGHT 重跑 ready，OBSERVATION scene 逐项复验通过；
2. 四个 order 全部独立空状态启动并消费正确前缀；
3. 20 个 milestone snapshot 均与 exposure matrix 一致；
4. 五类正式工件 schema 完整、hash 可复算、重复验证一致；
5. 4000 条 held-out probe 全部走只读路径，主状态前后逐位不变；
6. 四个 1000 帧 floor 全在临时副本运行，主状态前后逐位不变；
7. overmerge / oversplit / order-sensitivity 分类只使用 §7 冻结规则；
8. sealed suspects 只含证物，不含反事实动作或最终 verdict；
9. mutation self-tests 全部能抓住对应坏路径；
10. 本站只输出允许嫌疑集合，不输出四类最终 verdict。

本站通过不等于 append-only 机制通过，只表示 Counterfactual 可在未被观察站污染的案卷上继续。

## 11. 杀死测试（每项必须演示会失败）

### 11.1 现场与输入

- 篡改 CROSSDOMAIN / order / tokenizer / provider / threshold / scheduler / scorer 任一 hash
  → scene verification 必 blocked；
- 强制 hash fallback → provider gate 必 blocked；
- order 实际读取 `learning_corpus.json` 而非指定 order 文件 → prefix hash 必红；
- 让一个 order 继承另一 order store 或非零 cursor → fresh-state check 必红；
- exposure profile 与 PREFLIGHT matrix 不同 → milestone check 必红。

### 11.2 标签隔离与只读性

- 把 verification bucket / sense / domain 注入 scheduler、former、recall 或 deposition 输入
  → label-isolation check 必红；
- probe 调用 `scheduler.step()`、cursor 增长或任一主 store hash 改变 → probe isolation 必红；
- floor 直接跑主 namespace 或回写主 store → floor isolation 必红；
- 删除 member → input sentence → source / ledger 映射任一环 → provenance completeness 必红。

### 11.3 身份与证物

- 把 persisted type ID 当跨 milestone identity，制造排序重排 → tracking check 必红；
- 篡改 origin member、member refs 或 source sentences 而不更新 digest → snapshot validation 必红；
- 同一 tracking key 在同 milestone 对应两个不同 snapshot → identity uniqueness 必红；
- sealed suspect 引用不存在的 digest / member / probe → evidence-reference check 必红。

### 11.4 病理分类

- 同簇 physical=2、abstract=2 → overmerge 嫌疑必须亮；
- 同簇 physical=1、abstract=N → overmerge 嫌疑必须不亮；
- 同 sense、不同 domain 各自成簇 → oversplit 嫌疑必须不亮；
- 同 surface+sense+domain 被拆成两个各 2 成员簇 → oversplit 嫌疑必须亮；
- probe 路由到 expected sense 单义簇 / opposite sense 单义簇 / mixed 簇 / 无可判证据
  → 分别为 correct / wrong / mixed / abstain；
- 把 domain 差异误判为 sense wrong/mixed → probe classifier 必红。

### 11.5 相位边界

- 仅早期里程碑因 exposure 不同而结构不同 → order-sensitivity 必须不亮；
- 1000 帧逐 probe 分类或 mixed-island 状态存在精确差异 → order-sensitivity 必须亮；
- 输出 candidate action、执行 freeze/split/isolation、输出最终 verdict 或
  `counterfactual_guilty` → phase-boundary check 必红；
- 有任一 suspect 却同时输出 `no_obvious_pathology` → summary consistency 必红。

## 12. 不做清单

- 不修改 corpus、order、verification ledger 或 PREFLIGHT 冻结值；
- 不调 `AVG_LINK_THRESHOLD / SPLIT_DELTA / MIN_SIDE` 或 scorer/cue/attribute gate；
- 不修改本体器官或信号通路；
- 不执行 freeze、split、lineage isolation；
- 不建 semantic collapse / regroup；
- 不推荐 Counterfactual 动作；
- 不输出最终 verdict；
- 不把 domain 多样性当 overmerge；
- 不把同 sense 跨 domain 分岛自动当 oversplit；
- 不使用 persisted type ID 作为稳定身份；
- 不让 probe、floor、受控 42 句或 verification label 污染观察生命线；
- 不因运行结果修改 §7 病理定义或通过线。

## 13. 执行边界

设计站本次只新增：

```text
specs/M6B_overmerge_observation_1_design.md
```

后续实现站允许新增：

```text
weilan/lab/m6b_overmerge_observation_1.py
weilan/lab/m6b_overmerge_observation_1_check.py
```

并按每站工作法更新本 spec 交付记录、STATE、DECISIONS、当日日志与目录树。任何需要修改
本体器官、信号常量、现有实验逻辑或其他 specs 的问题，必须停止并写入本 spec 未决问题，
不得自行扩站。

## 14. 交付记录（2026-06-21）

### 改动清单

- 新增 `weilan/lab/m6b_overmerge_observation_1.py`：四顺序独立空状态 runner、固定里程碑、
  系统快照、lab-side evidence join、只读 probe、namespace 副本 floor、嫌疑封存与
  production artifact validator。
- 新增 `weilan/lab/m6b_overmerge_observation_1_check.py`：tiny sealed fixture 走同一
  production validator，并验证 sense/domain 病理边界、只读 probe、身份/标签/相位变异。
- `origin_member_ref` 在 cluster 首次出现时写入独立 `origin_registry`；里程碑快照只读该值，
  不把动态排序后的 type ID 或成员列表位置当稳定身份。
- verification bucket / sense / domain 只保存在
  `order_sensitivity.json#lab_evidence_index`；`cluster_snapshot.jsonl` 保持系统侧干净。
- probe 直接调用 `build_working_frame()` 只读路径；未复用 `scheduler.step()` 后回滚。
- fixture check 加入 FAST 回归层；正式 observation runner 不入 `run_all`。

### 正式运行与验证

- `python -m weilan.lab.m6b_overmerge_observation_1_check`：通过。
- `python -m weilan.lab.run_all --jobs 4`：36/36 快层通过（437.6s）。
- `python -m weilan.lab.run_all --all --jobs 4`：43/43 全网通过
  （36 fast + 7 perf，509.5s）。
- 干净提交 `9d0b93e` 上重新生成 PREFLIGHT，专站检查通过。
- 正式 `python -m weilan.lab.m6b_overmerge_observation_1`：完成，耗时约 2329.9s。
- production validator 复验：4 orders、5 milestones、80 growth rows、4580 snapshot rows、
  4000 probe rows、144 floor rows、137 sealed suspects，全部通过。
- scene fingerprint：
  `8f145ec65a67f9e8f74613efd863447f1dac81cdc14e76134dd53c728c30c5d0`。
- 封存结果：19 `suspect_overmerge`、80 `suspect_oversplit`、
  38 `suspect_order_sensitivity`。四 order floor 均为 33/36 且主 namespace 未改变。
- `counterfactual_executed=false`、`final_verdict_emitted=false`。

### 变异输出

- production validator fixture 可被正式 schema/hash/reference 规则验收；
- physical/abstract 2+2 混簇会亮 overmerge，1+N 不亮；
- 同 sense、不同 domain 分岛不报 oversplit；同 surface+sense+domain 的 2+2 分裂会亮；
- probe 路径前后 cursor、namespace digest、type/member/deposition counts 必须不变；
- snapshot digest、lab label isolation、早期 order 差异和禁止 verdict/action 的相位边界均有坏路。

### 未决问题

- 下一步是否开 `M6B-OVERMERGE-COUNTERFACTUAL-1` 由项目方裁定；若开，只能消费本站
  137 个已封存嫌疑，不得重新挑选更容易恢复的对象。
- 当前仍无最终 overmerge verdict；Observation 的 suspect 数量不得直接解释为定罪数量。

### 运行后勘误（2026-06-22）

- 发现 31 条 `probe_classification` 型 `suspect_order_sensitivity` sealed record 的
  `surface=null`。证据未丢失：每条均有唯一 `affected_probe_id`，可从
  `probe_confusion.jsonl` 唯一连接到 surface。
- 生成器现按 `affected_probe_ids → probe_confusion` 回填 surface；validator 新增强制规则：
  sealed suspect surface 必须非空且属于目标 surface，逐 probe 顺序嫌疑的 surface 必须与
  affected probes 完全一致。fixture 增加缺失和错配两条坏路。
- 正式 `order_sensitivity.json` 显式回填 31 条；修复前 SHA-256
  `31fa2d91fa1e5583e815fbf630edcce120ab8fecdb323f45ec3e28fce3ef0c3d`，
  修复后 `0f039ead8a9bd06cd578886646c3d87c967846fd09de359650e8a31e4b815698`。
  加强后的 production validator 仍通过 137 sealed suspects；probe、嫌疑分类、suspect_id、
  counterfactual/final-verdict 状态均未改变。

裁决归 DECISIONS、事实归 STATE、raw dump 归 logs；本节只留策展摘要与证据指针，
不得在运行后反向改写病理定义或通过线。
