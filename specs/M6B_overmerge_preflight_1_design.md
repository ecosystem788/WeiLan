# M6B-OVERMERGE-PREFLIGHT-1 设计（CORPUS-3 力/流现场重冻）

状态：**CORPUS-3 重冻已实现并通过专站检查；`preflight_ready`（2026-06-23）**。

归属：

```text
M6B-CROSSDOMAIN-CORPUS-3（final double-reviewed）
→ M6B-OVERMERGE-PREFLIGHT-1（本站）
→ M6B-OVERMERGE-OBSERVATION-2（新现场观察）
→ M6B-OVERMERGE-COUNTERFACTUAL-1（仅消费新观察封存嫌疑）
```

性质：本站只冻结并验证 CORPUS-3 的输入身份、production scene（生产现场）、四顺序 runner、
完整 36 题 floor（地板）、exposure matrix（暴露矩阵）与后续输出 contract（契约）。
本站不运行正式 Observation（观察），不挑 suspect（嫌疑），不执行 Counterfactual（反事实干预），
不输出任何 overmerge verdict（过合并判决），不修改信号侧、本体、tokenizer、阈值或语料。

证据指针：

- 新语料设计与 final 交付：`specs/M6B_crossdomain_corpus_3_design.md`
- 新语料工件：`corpus/crossdomain_m6b_3/`
- 旧冻结机制参考：`specs/M6B_overmerge_preflight_0_design.md`
- 旧观察机制与病理定义参考：`specs/M6B_overmerge_observation_1_design.md`
- 旧现场与 137 suspects（嫌疑）仅作诊断历史，不是本站输入。

## 0. 为什么必须重开 PREFLIGHT

CORPUS-3 不是旧 CORPUS-2 scene 的原地修补，而是新的考试身份：

- surface（表层词）从 **力 / 结构** 改为 **力 / 流**；
- learning 从 1000 改为 **700**，held-out probe（留出探针）从 200 改为 **100**；
- 配额主轴从 `(surface, sense, domain)` 改为 **surface×sense**；
- domain（领域）降为 lab-side `subdomain_hint（子域提示）`，不再承载配额或主定罪；
- 压力 / 波动为 `source_supply_blocked / deferred`，不在本现场；
- CORPUS-3 已完成双审，manifest 为
  `final_clean_corpus / final_double_reviewed_passed`。
- `结构` 已退役；CORPUS-3 专站 check 已用当前 tokenizer/provider/online former 从空状态
  实际证成 `力` 与 `流` 都能形成系统簇。

因此旧 PREFLIGHT-1（CORPUS-2 / 力+结构）的 scene、exposure matrix、floor baseline 与
schema contract 均不能继承。
OBSERVATION-1 的正式工件、137 条 sealed suspects（封存嫌疑）和旧 scene fingerprint
只能解释 CORPUS-1 历史，不得接入新观察或后续反事实。

## 1. 一句话目标

在 append-only online type former（仅追加在线类型形成器）重新受审前，证明 CORPUS-3 的四种真实顺序
可在同一个全新冻结现场下从空状态消费；700 条 learning 的真实前缀暴露、100 条 held-out probe、
完整 36 题 floor、production 常量与 provider（嵌入提供器）均可复核；后续 OBSERVATION-2 所需 schema
已按 **2 surface + surface×sense + subdomain_hint 审计降级**预注册。

## 2. 相位隔离铁律

- PREFLIGHT-1：只证明卷子、现场和仪器可工作，只输出 `preflight_ready / preflight_blocked`。
- OBSERVATION-2：只观察并封存新嫌疑，不干预、不输出最终 verdict。
- COUNTERFACTUAL-1：只能消费 OBSERVATION-2 在新 scene 下封存的嫌疑。

禁止：

- 从 OBSERVATION-1 的 137 条旧嫌疑中挑对象；
- 将旧 scene fingerprint、旧 floor baseline 或旧 path receipt 当新现场输入；
- 根据 smoke（烟测）中看见的簇修改病理规则、阈值、里程碑或后续干预；
- 让 verification bucket、sense 或 `subdomain_hint` 进入 scheduler/type former/recall/deposition 信号路径。

## 3. 输入身份与 corpus 冷读

### 3.1 唯一正式语料身份

必须从 fresh process（新进程）冷读：

```text
corpus/crossdomain_m6b_3/manifest.json
corpus/crossdomain_m6b_3/audit_summary.json
corpus/crossdomain_m6b_3/artifact_precheck.json
corpus/crossdomain_m6b_3/interrater_audit.jsonl
corpus/crossdomain_m6b_3/interrater_summary.json
corpus/crossdomain_m6b_3/learning_corpus.json
corpus/crossdomain_m6b_3/heldout_probes.json
corpus/crossdomain_m6b_3/lab_ledger.jsonl
corpus/crossdomain_m6b_3/provenance.json
corpus/crossdomain_m6b_3/orders/a_then_b.json
corpus/crossdomain_m6b_3/orders/b_then_a.json
corpus/crossdomain_m6b_3/orders/interleaved.json
corpus/crossdomain_m6b_3/orders/original_source_order.json
```

不得从 builder 进程内存、CORPUS-1 文件或旧 PREFLIGHT 工件补字段。

### 3.2 corpus 硬门

必须同时成立：

```text
manifest.status = final_clean_corpus / final_double_reviewed_passed
learning = 700
heldout_probe = 100
all = 800
scope_surfaces = [力, 流]
retired_surfaces = [结构]
deferred_surfaces = [压力, 波动]
interrater_current_rows = 280
interrater_status_set = {double_reviewed_passed}
unresolved_conflicts = 0
```

四个 surface×sense 桶各固定：

```text
力:physical   = 75 learning + 25 heldout
力:abstract   = 75 learning + 25 heldout
流:physical   = 75 learning + 25 heldout
流:abstract   = 75 learning + 25 heldout
background    = 400 learning
```

还必须复验：

- 四个 order 各 700 条，sentence_id 集合与 learning 完全一致，仅顺序不同；
- held-out 100 条不进入任何 order；
- learning/order/probe 公共行只含 `sentence_id/text/source_ref`；
- ledger 的 `verification_bucket` 只允许上述 4 个 surface×sense 桶及 background；
- `target_surface` 不得出现压力 / 波动；
- `subdomain_hint` 只在 ledger/provenance/interrater 等 lab-side 工件出现；
- 全 800 条 sentence_id 唯一、文本精确去重；
- ledger checksum、公共文本和 source_ref 逐条重算一致；
- 所有正式输入文件 SHA-256 在 scene 中逐文件冻结，不依赖 manifest 预先提供 checksum 字段。

任一不满足即：

```text
status = preflight_blocked
reason = corpus_identity_or_finality_failure
```

## 4. production scene（生产现场）冻结

复用 PREFLIGHT-0 已证明有牙的 authority（权威来源）解析，不复制常量、不按值猜来源：

```text
AVG_LINK_THRESHOLD = 0.46
SPLIT_CEILING       = 0.46
SPLIT_DELTA         = 0.125
MIN_OCCURRENCES     = 4
MIN_SIDE            = 2
W_EMBEDDING         = 0.7
W_SYMBOLIC          = 0.3
```

每个常量必须保存：

```text
authority_module
authority_path
source_definition_count = 1
source_value
runtime_value
declared_expected
source_sha256
alias_guessing = false
```

名称缺失、多定义、源码值/运行值/expected 不同、production 消费路径不明，均 blocked。

同时冻结：

- tokenizer authority、源码 hash；
- lexicon version、源码 hash；
- real embedding provider kind/model ref/version/dimension；
- 固定 canary 文本及 vector hash；
- scheduler authority、源码 hash、storage backend、recall 开关；
- controlled 42 items、scorer map 与 role rule hash；
- Git commit、branch、dirty paths、Python、platform；
- CORPUS-3 全文件 hash、四 order hash、interrater final receipt hash。
- fresh namespace 中每个目标 surface 各取 4 条 learning，实际 ingest 后 `力` / `流`
  都须进入 online clusters；`结构` 不得出现。

真实站禁止 `hash_fallback_64d`。real provider 不可用即
`blocked_provider_unavailable`，不得降级继续。

## 5. 四顺序 runner smoke（烟测）

固定 order：

```text
a_then_b
b_then_a
interleaved
original_source_order
```

每个 order 使用同一 runner 入口，在独立 throwaway namespace（一次性命名空间）消费该文件真实前 4 条，
并重放两次。必须证明：

- 输入行与 order 文件前缀逐字段一致；
- cursor 前进；
- scheduler.step、online type ingest、recall assignment、deposition 路径均真实可达；
- 两次重放 execution digest 与调用计数一致；
- 四路使用同一 provider、常量与 runner 配置；
- namespace 在 receipt 落盘前已删除；
- 临时 cluster/type/deposition 状态未序列化；
- `observation_inputs=[]`。

持久化只允许 path receipt（路径回执），不得保存或解释 smoke 簇。

## 6. 新里程碑与 exposure matrix

CORPUS-3 learning 总量为 700，旧里程碑 `100/250/500/750/1000` 不可复用。
PREFLIGHT-1 预注册 corpus-relative quintiles（语料相对五等分）：

```text
140 / 280 / 420 / 560 / 700 learning frames
```

理由：

- 五个点分别对应 20% / 40% / 60% / 80% / 100%；
- 最终点等于真实 corpus endpoint；
- 不为迁就 CORPUS-1 历史制造不可达的 750/1000 点；
- 新旧 scene 身份不同，不做里程碑数值上的伪连续比较。

每个 order×milestone 只能取 order 文件真实前缀，不按 bucket 补齐、重排或重采样。

`exposure_profile` 固定只有：

```text
background
力:physical
力:abstract
流:physical
流:abstract
```

每行还保存：

```text
order
milestone
consumed_sentence_ids_sha256
exposure_profile
subdomain_audit_profile
```

其中 `subdomain_audit_profile`：

- 由 ledger 事后 join 计算；
- 仅按 `surface:sense:subdomain_hint` 提供描述计数；
- `lab_sidecar_only=true`；
- `signal_input=false`；
- 不参与配额、overmerge 主判定、probe correct/wrong/mixed 或 order-sensitivity 触发。

PREFLIGHT-1 提前冻结四 order×五里程碑共 20 行 exposure matrix，供 OBSERVATION-2 逐点精确复验。

## 7. full-36 floor（完整地板）

复用 PREFLIGHT-0 的完整 36 题机制，但必须在新 scene 下重新运行并生成新 baseline：

1. 冷读 42 controlled items；
2. throwaway scheduler clone 先跑一遍；
3. 第二遍保存全部 36 个 scoreable item 的
   `item_id/expected/winners/verdict/reason/policy/profile_ref`；
4. 分别运行：
   - `controlled_default_reference`：`accept_context_cues=false`；
   - `overmerge_scale_floor_policy`：`accept_context_cues=true`；
5. 两次完整重放逐行一致；
6. 保存 overall、四组分数、36 行与 rows SHA-256；
7. 删除 throwaway namespace。

身份铁律保持：

```text
purpose = scene_baseline_only
participates_in_overmerge_verdict = false
capability_interpretation_forbidden = true
```

baseline 只允许在同一 PREFLIGHT-1 scene 下与 OBSERVATION-2 后置 floor 比较，不得与 PREFLIGHT-0 /
OBSERVATION-1 分数直接解释为能力变化或语料改善。

## 8. OBSERVATION-2 schema contract

正式输出仍为五类：

```text
growth.jsonl
cluster_snapshot.jsonl
probe_confusion.jsonl
floor.json
order_sensitivity.json
```

另允许：

```text
scene_receipt.json
observation_summary.json
```

### 8.1 数量与主轴

预期结构数量：

```text
orders = 4
milestones = 5
target_surfaces = 2
heldout_probes = 100
growth rows = 4 × 5 × 2 = 40
probe rows = 4 × 5 × 100 = 2000
post-observation floor rows = 4 × 36 = 144
```

病理主轴：

```text
surface ∈ {力, 流}
sense ∈ {physical, abstract}
MIN_SIDE = 2
```

`subdomain_hint` 是次级审计字段，不能成为系统输入或主定罪边界。

### 8.2 `growth.jsonl`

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

### 8.3 `cluster_snapshot.jsonl`

系统侧只保存 cluster/type identity、成员、lineage、centroid/cohesion、nearest rival 与 milestone。
禁止出现：

```text
verification_bucket
sense
domain
subdomain_hint
lab_sidecar
```

lab-side evidence 只能在快照冻结后，以 member lineage→input sentence→ledger 的只读 join 生成。

### 8.4 `probe_confusion.jsonl`

100 条 held-out probe 在每个 order×milestone 只读评估，共 2000 行。
probe 只允许走 working-frame/recall assignment 路径，不调用 `scheduler.step()`，前后 namespace digest、
cursor、cluster/member/deposition counts 必须不变。

probe 主判定只使用 expected sense：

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
  system abstained
  OR 两侧证据均不足
```

`subdomain_hint` 不参与 correct/wrong/mixed；同 sense 跨 subdomain 命中不能判 wrong。

### 8.5 pathology（病理）边界

`suspect_overmerge` 保持：

```text
同一 surface 的同一 cluster 内：
physical_member_count >= MIN_SIDE
AND abstract_member_count >= MIN_SIDE
```

`suspect_oversplit` 适配 domain 降级后改为：

```text
同一 surface + sense 的成员分布到两个或以上 cluster，
且每个参与 cluster 内该 sense 成员数均 >= MIN_SIDE。
```

同时必须记录每个参与 island（岛）的 `subdomain_hint` 组成，作为解释性审计：

- 若 islands 与 subdomain 完全对应，仍只称 `suspect_oversplit`，不得在 Observation 站自动定罪；
- 不得用 `subdomain_hint` 自动豁免，也不得据它触发系统拆分；
- 是否为正常细粒度分岛只能由后续证据与 Counterfactual 判断。

`suspect_order_sensitivity` 只在 700 endpoint、四 order 已消费完全相同成员集合后触发。早期四点差异只记 trajectory。

OBSERVATION-2 允许输出：

```text
suspect_overmerge
suspect_oversplit
suspect_order_sensitivity
no_obvious_pathology
inconclusive
```

不得输出最终四类 verdict 或 candidate action。

## 9. scene identity 与旧现场隔离

新 `scene.json` 必须显式包含：

```text
program = M6B-OVERMERGE-PREFLIGHT-1
corpus_station = M6B-CROSSDOMAIN-CORPUS-3
corpus_manifest_status = final_clean_corpus / final_double_reviewed_passed
scope_surfaces = [力, 流]
deferred_surfaces = [压力, 波动]
learning_count = 700
probe_count = 100
quota_axis = surface_x_sense
domain_role = lab_side_subdomain_hint_only
predecessor_scene_reusable = false
predecessor_suspects_reusable = false
```

scene fingerprint 由以下 canonical payload 计算：

```text
production constants receipts
provider receipt
tokenizer/lexicon/scorer/scheduler hashes
CORPUS-3 formal input hashes
interrater final receipt hash
orders and milestones
floor policy
schema contract hash
environment receipt
```

禁止只改 program 名称而复用 PREFLIGHT-0 fingerprint。

## 10. 输出工件

实现后写入 gitignored：

```text
memory_store/m6b_overmerge_preflight_1/
  scene.json
  exposure_matrix.json
  path_receipts.json
  full_36_baseline.json
  schema_contract.json
  preflight_summary.json
```

拟新增代码：

```text
weilan/lab/m6b_overmerge_preflight_1.py
weilan/lab/m6b_overmerge_preflight_1_check.py
```

PREFLIGHT-1 check 属一次性 scene gate：需要真实 gitignored 工件，不直接进入日常 FAST。
其中可复用且不依赖正式工件的 contract/validator mutation fixture，后续可由 OBSERVATION-2 check 入 FAST。

## 11. 通过线

以下全部通过才可输出 `preflight_ready`：

1. CORPUS-3 全工件冷读、final 双审状态、计数、schema、成员、checksum、retired/deferred 排除全通过；
2. production constants authority、tokenizer、provider、scheduler、scorer、环境全部冻结；
3. real provider 可用；
4. 四 order 前 4 条 smoke 各重放两次，path 可达、确定且 namespace 已删除；
5. 20 行新 exposure matrix 与 ledger 前缀重算一致；
6. 完整 36 题两 policy 均逐题可重放且确定；
7. OBSERVATION-2 schema 已冻结为 2 surface / 700 learning / 100 probe；
8. phase boundary 无 Observation 嫌疑、Counterfactual 动作或最终 verdict 泄露；
9. scene 明确拒绝继承旧 CORPUS-2 PREFLIGHT-1 / OBSERVATION-1 身份与嫌疑；
10. fresh namespace 实际 ingest 后 `力` / `流` 均形成系统簇，`结构` 不出现。

输出只能是：

```text
preflight_ready
preflight_blocked
```

## 12. 杀死测试

- manifest 改回 provisional，或任一 interrater 行不是 `double_reviewed_passed`
  → corpus finality check 必红；
- 恢复任一被替换的 8 条冲突句，或使 8 条 replacement 映射缺失
  → corpus identity/provenance check 必红；
- 将压力 / 波动放回 ledger target bucket
  → deferred check 必红；
- 把桶口径改回带 domain 的 verification bucket 或要求 per-domain quota
  → quota-axis check 必红；
- 将 `subdomain_hint` 注入 public row、scheduler、snapshot 或 probe assignment 输入
  → label isolation check 必红；
- 四 order 不是同一 700 id 集合，或 held-out 混入 order
  → membership check 必红；
- 使用旧 1000 endpoint 或含 750/1000 的不可达里程碑
  → milestone check 必红；
- exposure profile 含压力/波动或少一个 surface×sense 桶
  → exposure contract 必红；
- 强制 hash fallback
  → provider check 必红；
- 常量缺名、多定义、来源不明或 runtime 漂移
  → scene freeze 必红；
- smoke 保存 cluster/type/deposition 状态，或成为 Observation 输入
  → namespace isolation 必红；
- floor 只保存总分、缺 36 行、两次 replay 不同，或允许能力解释
  → floor check 必红；
- scene fingerprint 与 PREFLIGHT-0 相同，或声明旧 suspects 可复用
  → identity boundary 必红；
- probe correct/wrong/mixed 使用 `subdomain_hint`
  → pathology-axis check 必红；
- PREFLIGHT 输出 `suspect_*`、candidate action 或四类最终 verdict
  → phase-boundary check 必红。

## 13. 不做清单

- 不运行完整四 order×700 Observation；
- 不创建或迁移 suspect queue；
- 不读取 OBSERVATION-1 sealed suspects 作为候选；
- 不执行 freeze absorption / temporary split / lineage isolation；
- 不修改 type former、recall、scheduler、scorer、tokenizer、lexicon 或阈值；
- 不新增 collapse/regroup；
- 不把 `subdomain_hint` 当语义真值或系统标签；
- 不把 CORPUS-3 final 推导成系统健康；
- 不比较旧、新 floor 数字并解释能力变化；
- 不因 smoke 或 baseline 结果反向修改通过线。

## 14. 本次考前申报交付边界

已新增：

```text
weilan/lab/m6b_overmerge_preflight_1.py
weilan/lab/m6b_overmerge_preflight_1_check.py
memory_store/m6b_overmerge_preflight_1/  # gitignored 运行工件
```

运行结果：

```text
python -m weilan.lab.m6b_overmerge_preflight_1
RESULT: READY (preflight_ready)
scene fingerprint 仅是本次运行的 gitignored receipt，不进入 tracked 权威档案

python -m weilan.lab.m6b_overmerge_preflight_1_check
RESULT: PASS
```

CORPUS-3 重冻结果：

- master 只封存生成规则与 gate；runtime scene/fingerprint 位于 gitignored `memory_store/`，
  仅对其记录的 clean HEAD 有效，不作为 tracked 永久权威；
- CORPUS-3 final 身份、280 条当前 interrater 全通过、8 条替换回执通过；
- 四 order×五里程碑 exposure matrix 共 20 行，700 endpoint 为 background 400 + 四桶各 75；
- fresh namespace 各取 4 条目标 learning 实际 ingest，`力` / `流` 均形成 online cluster，
  `结构` 零出现；
- 四 order smoke 各双重放，path 可达、确定、namespace 删除；
- full-36：controlled reference 30/36，scene baseline 33/36；仅作同现场比较，禁止能力解释；
- OBSERVATION-2 contract 固定 40 growth / 2000 probe / 144 post-floor 行；
- exposure 行字段使用 `consumed_sentence_ids_sha256`，与本 spec 一致；
- 入口 check 会逐项重算 design/tokenizer/lexicon/scheduler/live-gate/scorer 源码 hash，
  防止冻结后 authority 文件漂移；
- 未运行 OBSERVATION-2，未生成任何新嫌疑或 overmerge verdict。

本站 `completed`；路由到 `M6B-OVERMERGE-OBSERVATION-2`。正式 Observation 仍须在当时的
tracked authority/spec/runner clean HEAD 上再次生成同口径 scene，并即时验证 commit 匹配与
`dirty_paths=[]`；任何旧 runtime scene 均不得作为 master 封存权威或最终开跑授权。
