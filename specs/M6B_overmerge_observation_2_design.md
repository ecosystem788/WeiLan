# M6B-OVERMERGE-OBSERVATION-2 设计（干净双审语料上的证物观察与嫌疑封存）

状态：**正式 Observation 已完成（2026-06-23）**。clean HEAD（`ac559c6`）重冻 PREFLIGHT-1 后四 order × 700 帧跑通，production validator 复验通过，`observation_complete`，封 23 条 sealed suspects（`suspect_overmerge=0`）。交付记录见 §18。

归属：

```text
M6B-CROSSDOMAIN-CORPUS-3（final，已完成）
→ M6B-OVERMERGE-PREFLIGHT-1（preflight_ready，已完成）
→ M6B-OVERMERGE-OBSERVATION-2（本站）
→ M6B-OVERMERGE-COUNTERFACTUAL-1（只消费本站新封存嫌疑）
```

性质：本站是新 scene 下的**证物观察与嫌疑封存站**。只观察现有 append-only online
type former（仅追加在线类型形成器）在 CORPUS-3 干净双审语料上的结构与后果；不修改系统，
不执行 freeze / split / lineage isolation（冻结 / 拆分 / 血统隔离），不输出最终 verdict
（裁决），不推荐反事实动作，不建 collapse / regroup。

证据指针：

- 路线总纲：`specs/M6B_failure_attribution_and_overmerge_falsification_design.md`
- 前置冻结：`specs/M6B_overmerge_preflight_1_design.md`
- 跨域语料：`specs/M6B_crossdomain_corpus_3_design.md`
- 冻结现场：`memory_store/m6b_overmerge_preflight_1/`
- 当前行动路由：`PROJECT_CONTROL.json`

## 1. 一句话目标

在同一 PREFLIGHT-1 冻结现场下，让四个 order（顺序）各自从空状态消费相同的 700 条
learning corpus（学习语料），于 `140 / 280 / 420 / 560 / 700` 固定里程碑封存增长、
簇结构、只读 held-out probe（留出探针）、完整 floor（地板）和顺序差异证物；只输出
预注册嫌疑类别与可复核嫌疑对象，交给后续 COUNTERFACTUAL-1 独立定罪。

## 2. 本站回答什么，不回答什么

本站只回答：

1. 同一 surface（表层词）下，physical / abstract 两个 sense（义项）是否被吸入同簇；
2. 同一 surface + sense 的成员是否形成两个或以上均有支持的 island（岛）；
3. held-out probe 被正确岛、错误岛、混合岛吸收，还是诚实弃权；
4. 四种学习顺序在消费完相同 700 个成员后，是否产生精确可复核的结构或 probe 差异；
5. 哪些新现场簇应被封存为 COUNTERFACTUAL-1 候选证物。

本站不回答：

- append-only 机制最终有罪或无罪；
- 系统属于 `healthy_convergence / false_convergence / divergent_expansion /
  inconclusive` 中哪一类最终 verdict；
- oversplit（过拆）嫌疑是否只是正常 subdomain（子域）细粒度；
- 某个嫌疑应采用 freeze、split 还是 lineage isolation；
- 是否应建 semantic collapse / regroup；
- CORPUS-3 是否“改善了能力”；
- 如何提高 floor、probe 或任何能力分数。

`no_obvious_pathology` 只表示本站没有观察到预注册结构嫌疑，不等于
`healthy_convergence`，也不构成 append-only 机制无罪判决。

## 3. 新旧现场边界

### 3.1 允许复用的是机制，不是身份或证物

OBSERVATION-1 中以下机制可作为实现参考：

- 四 order 独立空 namespace；
- 固定里程碑快照；
- 稳定 `cluster_tracking_key` 与 `snapshot_digest`；
- 系统快照冻结后再做 lab-side evidence join；
- probe 走只读 working-frame / recall assignment；
- floor 在 namespace 临时副本运行；
- production validator、tiny fixture 与 mutation teeth（变异牙）；
- Observation / Counterfactual phase boundary（相位边界）。

不得继承：

- PREFLIGHT-0 scene fingerprint 或 floor baseline；
- OBSERVATION-1 的 runner 输出、states、snapshot、sidecar、probe、floor；
- OBSERVATION-1 的 137 个 sealed suspects（封存嫌疑）；
- 旧的 1000 endpoint 与 `100/250/500/750/1000` 里程碑；
- 压力 / 波动 surface；
- `(surface, sense, domain)` quota 或 oversplit 边界；
- OBSERVATION-1 的历史 artifact repair（工件修补）路径。

实现必须是独立模块，禁止把 OBSERVATION-1 工件目录作为输入或候选池。

### 3.2 CORPUS-3 新口径

```text
target surfaces = [力, 流]
retired surfaces = [结构]
deferred surfaces = [压力, 波动]
learning = 700
heldout probes = 100
quota axis = surface_x_sense
domain role = lab_side_subdomain_hint_only
```

ledger 的目标桶只允许：

```text
力:physical
力:abstract
流:physical
流:abstract
background
```

`subdomain_hint` 只作来源与细粒度解释审计，不是语义真值、系统输入、配额轴或主判定边界。

## 4. 运行前冻结现场复验（任一漂移即 blocked）

正式运行前必须通过：

```text
python -m weilan.lab.m6b_overmerge_preflight_1_check
```

OBSERVATION-2 启动时必须冷读 PREFLIGHT-1 六件工件并逐项复验：

```text
scene.json
exposure_matrix.json
path_receipts.json
full_36_baseline.json
schema_contract.json
preflight_summary.json
```

必须确认：

- `preflight_summary.status = preflight_ready`；
- scene program、CORPUS-3 final manifest、280 条 interrater finality 与 8 条替换回执未漂移；
- target / deferred surface、700 / 100 数量、四 order、五里程碑未漂移；
- production constants authority 与 runtime 值未漂移；
- tokenizer、lexicon、scheduler、role rules / live gate、scorer 当前源码 hash 未漂移；
- real embedding provider kind、model ref、维度、canary vector hash 未漂移且无 fallback；
- CORPUS-3 正式输入与 order 文件 checksum 未漂移；
- PREFLIGHT fresh-namespace observability receipt 仍证明 `力` / `流` 成簇且 `结构` 不出现；
- `schema_contract.json` 与当前 OBSERVATION-2 validator 的 contract 一致；
- scene 明确拒绝 predecessor scene / suspects reuse。

正式 Observation 只能在实现完成后的**干净提交**上重新生成 PREFLIGHT-1 scene 后运行。
若 OBSERVATION-2 代码、spec 或任一冻结 authority 文件在 scene 生成后再次改变，必须重新
生成 PREFLIGHT-1，不得静默沿用旧 fingerprint。

任何字段不一致、provider 不可用、工件缺失、checksum 不符或 worktree 不满足正式运行条件：

```text
status = observation_blocked
```

立即停止，不生成正式嫌疑，不写六类正式证物。blocked 不是 `inconclusive`。

## 5. 四条独立生命线

固定四个 order：

```text
a_then_b
b_then_a
interleaved
original_source_order
```

每个 order 在独立 namespace 中从空状态启动：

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

不得互相继承 store、cluster、profile、recurrence、working frame 或 scheduler 状态。允许共享的
只有只读冻结资源和不承载 order-specific 写状态的 embedding cache（嵌入缓存）。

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

任一 order 非空启动或读取其他 order 的 namespace，整站 blocked。

## 6. 里程碑与暴露守恒

固定里程碑：

```text
140 / 280 / 420 / 560 / 700 learning frames
```

每个里程碑只能按对应 order 文件真实前缀到达，不得按 bucket、sense 或 subdomain 重采样、
补齐或重排。实际消费历史必须逐点复验：

```text
consumed_learning
exposure_profile
subdomain_audit_profile
consumed_sentence_ids_sha256
```

并与 PREFLIGHT-1 `exposure_matrix.json` 完全一致。

其中：

- `exposure_profile` 只允许 background 与四个 surface×sense 桶；
- `subdomain_audit_profile` 只作描述性核对；
- OBSERVATION-2 读取字段名固定为 `consumed_sentence_ids_sha256`；
- 禁止兼容或回退到旧名 `prefix_sentence_ids_sha256`。

140 / 280 / 420 / 560 的跨 order 差异只记录为 trajectory（轨迹）。只有 700 endpoint、
四 order 已消费相同 700 sentence IDs 后，才允许触发 `suspect_order_sensitivity`。

## 7. 正式输出与数量

正式目录：

```text
memory_store/m6b_overmerge_observation_2/
```

六类正式证物：

```text
growth.jsonl
cluster_snapshot.jsonl
probe_confusion.jsonl
floor.json
order_sensitivity.json
sealed_suspects.jsonl
```

另允许运行回执：

```text
scene_receipt.json
observation_summary.json
```

固定数量：

```text
orders = 4
milestones = 5
target surfaces = 2
heldout probes = 100
growth rows = 4 × 5 × 2 = 40
probe rows = 4 × 5 × 100 = 2000
post-observation floor rows = 4 × 36 = 144
```

snapshot 数和 sealed suspect 数由真实结构决定，不预设配额，不为凑数修改判据。

### 7.1 `growth.jsonl`

每个 order×milestone×surface 一行，至少包含：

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

`*_per_occ` 分母为 0 时写 `null`。增长曲线只作 Observation 证物，不直接产生最终 verdict。

### 7.2 `cluster_snapshot.jsonl`

每个 order×milestone×target surface cluster 一行。系统侧至少保存：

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

系统快照禁止出现：

```text
verification_bucket
sense
domain
subdomain_hint
lab_sidecar
```

稳定跟踪键：

```text
cluster_tracking_key =
sha256(canonical_json({
  "order": order,
  "surface": surface,
  "origin_member_ref": origin_member_ref
}))
```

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

`persisted_type_id` 只作当次显示，不能作为跨里程碑稳定身份。`origin_member_ref` 必须在 cluster
首次出现时登记到独立 `origin_registry`，后续只读复验。

### 7.3 lab-side evidence join（实验室侧证据连接）

系统快照冻结后，才允许按：

```text
member_ref
→ frame index
→ order input sentence_id
→ CORPUS-3 lab ledger
```

生成 `order_sensitivity.json#lab_evidence_index`。每个成员至少保存：

```text
member_ref
scheduler_sentence_ref
input_sentence_id
source_ref
target_surface
sense
subdomain_hint
verification_bucket
label_applicable_to_surface
incidental_cross_surface_occurrence
```

目标桶 parser（解析器）必须原生接受 `surface:sense`，不得要求第三段 domain。background 单独标记，
不得伪造 sense 或 subdomain。

若同一句同时含两个 target surface，ledger 的 `surface:sense` 只标注该句主目标表层，不得迁移为
另一表层 occurrence 的标签。此类成员保留原 `verification_bucket` 供追溯，并写
`label_applicable_to_surface=false`、`incidental_cross_surface_occurrence=true`；它不进入另一
表层的 physical / abstract 计数。该规则只修正 lab-side label applicability（标签适用性），
不删除系统成员、不改变 cluster，也不新增病理阈值。

### 7.4 `probe_confusion.jsonl`

100 条 held-out probe 在每个 order×milestone 只读评估，共 2000 行。每行至少保存：

```text
probe_id
surface
expected_sense
subdomain_hint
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

`subdomain_hint` 只作审计展示，不得传入 assignment 或分类函数。

probe 只允许调用 read-only working-frame / recall assignment 路径，禁止调用
`scheduler.step()`。每批 probe 前后必须逐位核对：

```text
cursor
namespace digest
type count
cluster/member count
deposition count
```

固定分类：

```text
mixed:
  physical_member_count >= MIN_SIDE
  AND abstract_member_count >= MIN_SIDE

correct:
  expected_sense_member_count >= MIN_SIDE
  AND opposite_sense_member_count < MIN_SIDE

wrong:
  opposite_sense_member_count >= MIN_SIDE
  AND expected_sense_member_count < MIN_SIDE

abstain:
  system assignment abstained
  OR 两侧 lab evidence 均不足以达到 MIN_SIDE
```

`abstain_reason` 必须区分 `system_abstained` 与 `lab_evidence_below_min_side`。
同 sense 跨 subdomain 命中不能判 wrong 或 mixed。

### 7.5 `floor.json`

PREFLIGHT-1 baseline 固定：

```text
purpose = scene_baseline_only
participates_in_overmerge_verdict = false
capability_interpretation_forbidden = true
```

每个 order 只在完成 700 learning 后运行一次完整 36 题 floor：

1. 复制该 order 的 700 帧 namespace 到临时副本；
2. 按 PREFLIGHT-1 冻结 policy 运行；
3. 保存全部 36 个 scoreable item 的 expected / winner / verdict / reason / policy；
4. 保存逐项与本 scene baseline 的精确差异；
5. 删除临时副本；
6. 复验主 namespace cursor、hash 与结构计数逐位不变。

禁止把 PREFLIGHT-0、OBSERVATION-1 或 CORPUS-1 floor 用作能力比较。floor 不参与 overmerge verdict。

### 7.6 `order_sensitivity.json`

保存：

- 四 order×五里程碑 exposure-conditioned trajectory；
- 700 endpoint 的结构嫌疑集合；
- 700 endpoint 的逐 probe 分类；
- 每个 surface 的 sense-island count vector；
- target clusters 的完整 member-set overlap matrix；
- `lab_evidence_index` 与各 island 的 `subdomain_hint` 组成；
- 本站允许的嫌疑类别；
- 对独立 `sealed_suspects.jsonl` 的文件名、行数与 SHA-256 引用。

不得保存 candidate action 或最终 verdict。

### 7.7 `sealed_suspects.jsonl`

每行保存一条 §9 sealed suspect record，作为 COUNTERFACTUAL-1 唯一允许消费的本站嫌疑输入。
该文件必须与 `order_sensitivity.json` 中的文件名、行数与 SHA-256 引用一致；禁止把 records
再次内嵌到 `order_sensitivity.json`。不得保存 candidate action 或最终 verdict。

## 8. 病理边界（运行前冻结，不加新魔数）

唯一支持下限复用 production：

```text
MIN_SIDE = 2
```

不新增比例、纯度、Jaccard、严重度或 subdomain 数量阈值。

### 8.1 `suspect_overmerge`

同一 surface 的同一 cluster 内：

```text
physical_member_count >= MIN_SIDE
AND abstract_member_count >= MIN_SIDE
```

即 sense-mixed island（跨义项混合岛）。`subdomain_hint` 不参与触发或豁免。

### 8.2 `suspect_oversplit`

同一：

```text
surface + sense
```

的成员分布到两个或以上不同 cluster，且每个参与 cluster 内该 sense 成员数均
`>= MIN_SIDE`，则封存 oversplit 嫌疑。

每个参与 island 必须附带 `subdomain_hint` 组成，但：

- islands 与 subdomain 完全对应，仍只称嫌疑，不在 Observation 自动定罪；
- 不得因跨 subdomain 而自动豁免；
- 不得据 subdomain 触发系统 split；
- 是否属于正常细粒度只能由 COUNTERFACTUAL-1 判断。

### 8.3 后果证据

probe 的 `wrong / mixed / abstain` 均保存为后果证据，但不单独定罪 overmerge 或 oversplit。

### 8.4 `suspect_order_sensitivity`

仅在四 order 完成 700 learning 且成员集合完全相同后，出现以下任一精确差异时触发：

1. 同一 surface 是否存在 sense-mixed island 不一致；
2. 同一 probe 的 `correct / wrong / mixed / abstain` 分类不一致；
3. 同一 surface 的 sense-island count vector 不一致。

固定 count vector：

```text
physical_island_count =
  physical_member_count >= MIN_SIDE 的 cluster 数

abstract_island_count =
  abstract_member_count >= MIN_SIDE 的 cluster 数

mixed_island_count =
  physical_member_count >= MIN_SIDE
  且 abstract_member_count >= MIN_SIDE 的 cluster 数
```

早期四个里程碑差异只记 trajectory，不触发顺序嫌疑。

### 8.5 允许输出

```text
suspect_overmerge
suspect_oversplit
suspect_order_sensitivity
no_obvious_pathology
inconclusive
```

多个 suspect 可共存；`no_obvious_pathology` 与任一 suspect 互斥。

scene/hash/provider 漂移属于 blocked。只有工件完整但 lab-side provenance 无法完整连接、
不足以执行预注册分类时，才可输出 `inconclusive`，并列出缺失证据。

## 9. sealed suspect record

每个封存对象至少包含：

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
subdomain_audit
order_occurrences
evidence_artifact_refs
```

`surface` 必须非空且属于 `{力, 流}`。probe-classification 型顺序嫌疑的 surface 必须由
`affected_probe_ids → probe_confusion.jsonl` 唯一连接并完全一致，禁止事后补空。

`suspect_id` 使用 canonical JSON 计算 SHA-256。组成必须包含足以避免不同 kind / surface /
order / final evidence 冲突的稳定字段。不得包含：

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

COUNTERFACTUAL-1 只能消费本站 sealed suspects，不得读取 OBSERVATION-1 的 137 条，也不得事后
从原始快照另挑“更容易恢复”的对象。

## 10. 实现入口与复用边界

拟新增：

```text
weilan/lab/m6b_overmerge_observation_2.py
weilan/lab/m6b_overmerge_observation_2_check.py
```

正式命令：

```text
python -m weilan.lab.m6b_overmerge_observation_2
python -m weilan.lab.m6b_overmerge_observation_2_check
```

实现可复制并审计 OBSERVATION-1 的通用机制，但 OBSERVATION-2 必须拥有独立常量、scene 验证、
bucket parser、oversplit 分类、输出目录与 validator。当前不抽取共享 observation engine，
避免旧 domain/1000-frame 口径经公共层静默进入新现场。

正式 4×700 长跑不进入日常 `run_all`。`m6b_overmerge_observation_2_check` 必须提供不依赖
gitignored 正式工件的 tiny sealed fixture，并把 production validator、分类牙、只读隔离、
身份与 phase boundary 检查加入 FAST。正式 runner 结束前必须调用同一 production validator；
验证失败则命令非零退出。

输出目录若已存在，runner 必须拒绝覆盖。保留证物或显式移走由项目方另行决定。

## 11. 通过线

以下全部满足，本站才可输出 `observation_complete`：

1. 当前干净提交上重生成 PREFLIGHT-1，专站 check 通过，scene 逐项复验一致；
2. CORPUS-3 仍为 final double-reviewed，retired/deferred surface 零进入；
3. 四 order 全部独立空状态启动并消费正确 700 条；
4. 20 个 milestone 前缀的 `consumed_sentence_ids_sha256`、exposure 与 subdomain audit
   均等于 PREFLIGHT-1；
5. 六类正式工件 schema 完整、hash 可复算、重复 validator 结果一致；
6. `growth.jsonl` 精确 40 行；
7. `probe_confusion.jsonl` 精确 2000 行且 probe 全程只读；
8. `floor.json` 精确 144 个 scoreable rows，全部在临时副本运行且主状态不变；
9. system snapshot 零 lab label，sidecar join 完整可追溯；
10. overmerge / oversplit / order-sensitivity 只使用 §8 冻结规则；
11. sealed suspects 引用均存在、surface 非空、无旧 scene / old suspect 身份；
12. mutation self-tests 全部抓住对应坏路径；
13. `counterfactual_executed=false`、`final_verdict_emitted=false`；
14. 本站只输出允许嫌疑集合，不输出四类最终 verdict。

本站通过只表示 COUNTERFACTUAL-1 获得了一张新现场、未被观察站污染的案卷。

## 12. 杀死测试

### 12.1 现场与输入

- PREFLIGHT-1 scene、design、tokenizer、lexicon、scheduler、role rules、scorer、provider 或
  production constant 任一 hash 漂移 → scene gate 必 blocked；
- manifest 降回 provisional、任一 interrater 非 `double_reviewed_passed`、8 条替换回执漂移
  → corpus finality 必 blocked；
- 使用 PREFLIGHT-0 / OBSERVATION-1 fingerprint、baseline、state 或 suspect → predecessor
  isolation 必红；
- 强制 provider fallback → provider gate 必红；
- order 不从空 namespace 启动或继承其他 order → fresh-state check 必红；
- 实际输入不是指定 order 文件 → input order hash 必红。

### 12.2 700-frame 与 exposure

- 使用旧 `100/250/500/750/1000` 或把 700 以外端点当 final → milestone check 必红；
- 读取旧字段 `prefix_sentence_ids_sha256` → contract check 必红；
- 实际前缀 hash、exposure 或 subdomain audit 与 PREFLIGHT-1 不同 → exposure check 必红；
- exposure 含压力/波动、缺少任一 surface×sense 桶或重新引入 domain 配额 → scope check 必红。

### 12.3 标签隔离与 parser

- parser 要求 `surface:sense:domain` 才能工作 → CORPUS-3 fixture 必红；
- 把 verification bucket / sense / subdomain_hint 注入 scheduler、former、recall、
  deposition 或 system snapshot → label-isolation check 必红；
- 同 sense 跨 subdomain 命中被判 wrong/mixed → probe classifier 必红；
- 删除 member→sentence→ledger 任一连接 → provenance completeness 必红。

### 12.4 身份、只读与证物

- 把 persisted type ID 当稳定身份 → tracking check 必红；
- 篡改 origin、member refs 或 source sentences 而不更新 digest → snapshot check 必红；
- 同一 order×milestone×tracking key 出现两个 snapshot → uniqueness check 必红；
- probe 调用 `scheduler.step()` 或改变 cursor/store/count → probe isolation 必红；
- floor 在主 namespace 运行、缺 36 行或改变主状态 → floor isolation 必红；
- sealed suspect 引用不存在的 digest/member/probe、surface 为空或与 affected probe 不一致
  → evidence-reference check 必红。

### 12.5 病理分类

- 同簇 physical=2、abstract=2 → overmerge 必亮；
- 同簇 physical=1、abstract=N → overmerge 必不亮；
- 同 surface+sense 分入两个各有 2 成员簇 → oversplit 必亮；
- 上述两个岛恰好对应不同 subdomain → 仍亮嫌疑，但不得自动定罪；
- 只有一个簇达到 2、另一簇只有 1 → oversplit 必不亮；
- probe 路由到 expected 单义簇 / opposite 单义簇 / mixed 簇 / 无足够证据
  → 分别为 correct / wrong / mixed / abstain。

### 12.6 相位边界

- 仅 140/280/420/560 因 exposure 不同而结构不同 → order-sensitivity 必不亮；
- 700 endpoint 逐 probe 分类或 sense-island vector 精确不同 → order-sensitivity 必亮；
- 输出 candidate action、执行 freeze/split/isolation、输出最终 verdict 或
  `counterfactual_guilty` → phase-boundary check 必红；
- 有任一 suspect 却同时输出 `no_obvious_pathology` → summary consistency 必红。

## 13. 不做清单

- 不修改 corpus、order、ledger、interrater 或 PREFLIGHT-1 冻结值；
- 不调 `AVG_LINK_THRESHOLD / SPLIT_DELTA / MIN_SIDE` 或 scorer/cue/attribute gate；
- 不修改本体、信号侧、tokenizer、lexicon、scheduler、recall 或 deposition；
- 不收压力 / 波动；
- 不把 `subdomain_hint` 当语义真值、系统标签、配额轴或主判定轴；
- 不为减少嫌疑而按 subdomain 自动豁免 oversplit；
- 不执行 freeze、split、lineage isolation；
- 不建 semantic collapse / regroup；
- 不推荐 Counterfactual 动作；
- 不输出最终 verdict；
- 不把 CORPUS-3 final 推导成系统健康；
- 不比较旧新 floor 并解释能力变化；
- 不因正式运行结果修改 §8 病理定义或 §11 通过线；
- 不复用、迁移或修补 OBSERVATION-1 的 137 个嫌疑。

## 14. 执行顺序与本次交付边界

本次考前申报只新增本 spec，并同步项目路由；**不实现、不运行正式 Observation、不生成嫌疑**。

后续实现站按以下顺序推进：

1. 实现 OBSERVATION-2 runner、production validator 与 tiny fixture；
2. 运行静态检查、fixture mutation teeth 和 FAST，不运行正式四 order；
3. 提交 PREFLIGHT-1 补丁与 OBSERVATION-2 实现，使 tracked worktree 干净；
4. 清理或明确任何无关临时文件；
5. 在该 clean commit 上重新生成并检查 PREFLIGHT-1 scene；
6. scene 冻结后不再修改 tracked authority / spec / runner；
7. 正式运行四 order×700 OBSERVATION-2；
8. 用同一 production validator 复验正式工件；
9. 更新本 spec 交付记录、STATE、DECISIONS、日志与路由；
10. 仅在 Observation 完整通过后，将路线交给 COUNTERFACTUAL-1。

后续允许新增：

```text
weilan/lab/m6b_overmerge_observation_2.py
weilan/lab/m6b_overmerge_observation_2_check.py
```

任何需要修改系统器官、阈值、CORPUS-3 或 PREFLIGHT-1 判据的问题，必须停止并记录为
`observation_blocked` 或未决问题，不得在本站自行扩站。

## 15. 考前申报结论（2026-06-22）

OBSERVATION-2 的实验问题、现场身份、四条生命线、700-frame exposure、六类正式证物、
surface×sense 病理边界、subdomain 审计降级、只读 probe、namespace 副本 floor、sealed suspect
schema、通过线与杀死测试均已预注册。

申报时状态（2026-06-22 考前申报；正式运行完成后状态见 §18）：

```text
design_frozen
formal_runner_implemented
formal_observation_not_run
counterfactual_not_run
final_verdict_not_emitted
```

实现不得把 OBSERVATION-1 的 1000-frame/domain 口径或 137 条嫌疑带入本站。

## 16. 实现记录（2026-06-22 至 2026-06-23）

已新增：

```text
weilan/lab/m6b_overmerge_observation_2.py
weilan/lab/m6b_overmerge_observation_2_check.py
```

第一阶段已落：

- PREFLIGHT-1 六件工件冷读与 live scene gate；
- OBSERVATION-2 production artifact validator；
- CORPUS-3 原生 `surface:sense` bucket parser；
- 4 order×5 milestone 的 tiny sealed fixture（40 growth / 60 snapshot / 20 probe /
  144 floor，fixture suspects 不属于正式案卷）；
- probe state before/after 逐位只读回执；
- surface+sense oversplit 重算，跨 subdomain 不得豁免；
- phase boundary 与 predecessor suspect isolation。

独立变异牙已证明以下坏路必红：

```text
旧 1000 milestone
prefix_sentence_ids_sha256
surface:sense:domain parser
subdomain_hint 参与 oversplit 豁免
probe 写状态
final verdict / counterfactual action
读取 OBSERVATION-1 suspect
```

真实入口：

```text
python -m weilan.lab.m6b_overmerge_observation_2 --verify-preflight-only
```

第一阶段的 CORPUS-3 PREFLIGHT-1 六件工件 gate 曾实测通过。其 runtime scene 位于 gitignored
`memory_store/`，不属于 master 权威档案；runner 与 schema 更新后该旧 scene 已过期，正式开跑前
必须在当前 clean HEAD 重新生成并复验。fixture check 已加入 FAST。

第二阶段已实现：

- 四个 fresh namespace 的 4 order×700 正式运行；
- 140 / 280 / 420 / 560 / 700 五里程碑 growth、snapshot、lab-side join 与只读 probe；
- endpoint namespace 副本上的完整 36 题 floor；
- endpoint overmerge / oversplit / order sensitivity 重算；
- 独立 `sealed_suspects.jsonl` 与 production validator 全包复验；
- path receipt、独立 namespace、sealed SHA / ID / evidence reference 加固。

正式运行尚未执行。实现与 spec 提交后，必须在 clean HEAD 重冻 PREFLIGHT-1，再运行正式四顺序
Observation；dirty scene 不得进入 master 权威档案。

2026-06-23 首次正式尝试在四顺序与全部工件写完后的 production validator 阶段 blocked：
语料中有 209 个跨里程碑 member 证据属于“同句同时含力与流，ledger 只标主目标表层”的情形，
旧 validator 将另一表层 occurrence 误判为 `member surface moved`。该次 blocked 工件保留为
非权威现场，不修补为正式结果。实现随后加入上述 label applicability 口径与 mutation tooth；
代码提交后必须重新 clean-HEAD 重冻并从空 namespace 重跑。

正式运行完成后状态（2026-06-23，详见 §18 交付记录）：

```text
formal_four_order_runner_implemented
implementation_fixture_green
clean_head_preflight_refreeze_done
formal_observation_complete
formal_suspects_sealed=23
counterfactual_not_run
final_verdict_not_emitted
```

## 17. 补强落实记录（reviewer 复核，2026-06-22）

两条均已在正式四 order×700 runner 实现轮落实；同轮必须重冻 PREFLIGHT-1，spec/code
改动后旧 fingerprint 不可静默沿用。

### 17.1 sealed suspects 升为独立证物文件

- 落实：`OBSERVATION_FILES` 已新增独立 `sealed_suspects.jsonl`（每行一条 §9 record），
  `order_sensitivity.json` 只留 trajectory / 索引 / sensitivity 证据与对该文件的引用；
  §7 正式证物清单与 production validator 行数/引用断言同步更新。
- 理由：COUNTERFACTUAL-1 只读单一独立证物即可消费，不必从 sensitivity 工件拆字段。
- 边界：不改 §8 病理定义、§9 record 字段或 `suspect_id` 组成。

### 17.2 mutation teeth 收窄为关键词断言

- 落实：`_expect_failure` 已增 `expect_substr`，捕获后断言 `expect_substr in str(exc)`，否则报
  wrong-failure-reason；KeyError 已移出接受集。每颗牙传目标关键词，并使
  validator 对应错误消息与之对齐：legacy `1000` / `prefix` / 三段 `domain` parser /
  `subdomain` 豁免 / probe 写状态 / `final verdict` 与 `candidate_action` / `OBSERVATION-1`。
- 理由：撞墙不算赢，牙更像牙。
- 边界：纯 check 侧加固，不改 production validator 实质判据。

## 18. 交付记录（正式运行完成，2026-06-23）

### 改动清单

- `weilan/lab/m6b_overmerge_observation_2.py`：四 order × 700 帧正式 runner 与 production
  artifact validator（§4 scene gate、§6 exposure 复验、§7 六类证物、§7.3 lab-side join、
  §8 病理重算、§9 sealed record）。
- `weilan/lab/m6b_overmerge_observation_2_check.py`：tiny sealed fixture 与 11 颗变异牙，入 FAST。
- `weilan/lab/m6b_overmerge_preflight_1.py`：`schema_contract` 增
  `incidental_cross_surface_ledger_label` 的 trace-only 角色与独立 `sealed_suspects.jsonl` 契约
  （cross-surface label 修复配套）。

### 运行与验证

- clean HEAD `ac559c6` 重冻 PREFLIGHT-1（scene 先于运行生成），`m6b_overmerge_preflight_1_check` 通过。
- 正式 `python -m weilan.lab.m6b_overmerge_observation_2`：`observation_complete`，scene fingerprint
  `787813b1aca515205cee5ca0a86bd92a1996ebdb6b054b5479ecd9af1fb7f072`。
- production validator 复验：4 orders / 5 milestones / 40 growth / 3828 snapshot / 2000 probe /
  144 floor / 23 sealed，全部通过。
- 结构结果：`suspect_overmerge=0`，mixed_island_count 四 order × 二 surface 全 0；
  16 oversplit（每 surface×sense 桶全覆盖，每 sense 碎成 5–9 岛）+ 7 order-sensitivity
  （力 1 / 流 6，全为 sense-island-count 差异或 correct↔abstain 的 probe 翻转，endpoint probe 零
  wrong / 零 mixed）；四 order floor 均 33/36 且主 namespace 未变。
- 全网门禁见 STATE.md 顶部（2026-06-23 `run_all --all` 46/46）；正式 4×700 长跑不入 run_all（§10）。
- 证物 SHA-256、blocked cross-surface 现场归档（`..._blocked_20260623_member_surface`，非权威）
  与裁决见 `logs/20260623.md` 及 DECISIONS.md（2026-06-23 条）。

### 变异输出

`python -m weilan.lab.m6b_overmerge_observation_2_check` 全 11 颗牙 PASS：production validator
tiny fixture；CORPUS-3 `surface:sense` parser 拒三段 domain；legacy 1000 里程碑拒收；legacy
`prefix_sentence_ids_sha256` 拒收；subdomain 豁免 oversplit 拒收；probe 写状态拒收；final
verdict / candidate_action 拒收；OBSERVATION-1 suspect 输入拒收；sealed suspect 篡改拒收；
sealed 内嵌进 `order_sensitivity.json` 拒收；cross-surface label applicability 强制（旁路 surface
occurrence 不计入 sense counts）。

### 未决问题

- 本站无最终 overmerge verdict；23 条 suspect 数量不得读作定罪数量。
- 干净现场 `suspect_overmerge=0` 与极端 oversplit 是同一“聚得过细”行为的两面——0 overmerge 不构成
  append-only 抗合并的强证据；此现场连同 sense 成员都难成 ≥2 岛，COUNTERFACTUAL-1 须注意此点。
- COUNTERFACTUAL-1 是否开、靶子维持 overmerge 还是转向 oversplit / order-sensitivity，由项目方在
  ROADMAP / DECISIONS 裁定；若开只能消费本站 `sealed_suspects.jsonl`，不得继承 PREFLIGHT-0 /
  OBSERVATION-1 / blocked scene。
- **已知潜伏缺陷（2026-06-24 复核发现，裁决见 DECISIONS）**：`detect_oversplit`
  （`weilan/lab/m6b_overmerge_observation_2.py:277`）未按 `label_applicable_to_surface` 过滤，与 §7.3
  及同模块 `sense_counts`（`:233`，喂 overmerge / island_counts / probe）口径不一致——跨表层旁路成员的
  sense 会被误计入另一表层的 oversplit 桶。本次现场 68 个旁路成员未改变结果：过滤/不过滤两路独立重算
  oversplit 均 16、overmerge 均 0，**嫌疑集合与裁决不受影响（缺陷潜伏）**，仅个别 sealed 记录的
  `cluster_member_counts` 细节可能含少量旁路成员，无嫌疑之存在依赖之。更高跨表层重叠的语料下该缺陷会
  虚高 oversplit。validator 与 runner 同源共用 `detect_oversplit`，结构上抓不到此偏差，须独立重算方暴露。
  **不为此潜伏缺陷单独修复重跑**（§4 要求 runner 改动即须重冻 PREFLIGHT-1、从空重跑），裁定并入下次本就
  强制重跑的时机（oversplit 归因探针 / CORPUS 分词），届时给 `detect_oversplit` 补 label 过滤一并解决。

裁决归 DECISIONS、事实归 STATE、raw dump 归 logs；本节只留策展摘要与证据指针，不得在运行后
反向改写病理定义或通过线。
