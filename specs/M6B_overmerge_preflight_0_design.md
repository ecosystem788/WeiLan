# M6B-OVERMERGE-PREFLIGHT-0 设计（过合并审判前置检查）

状态：**考前申报（2026-06-21）；先于任何 OVERMERGE observation/counterfactual 运行**

归属：

```text
M6B-CROSSDOMAIN-CORPUS-1
→ M6B-OVERMERGE-PREFLIGHT-0
→ M6B-OVERMERGE-OBSERVATION-1
→ M6B-OVERMERGE-COUNTERFACTUAL-1
```

性质：只确认输入、现场、runner、完整 floor（地板）和输出 schema 可用。本站不做正式
观察，不执行反事实干预，不输出四类 verdict（判决），不修改信号侧。

## 1. 一句话目标

在现有 append-only former（仅追加类型形成器）被正式审判前，证明四种真实跨域顺序
能够在同一冻结现场下被消费，完整 36 题 floor 能被逐题重跑和保存，且后续
growth / cluster / probe / floor / order sensitivity 五类证据具有预注册、可复算、
不向信号侧泄漏 verification bucket（验证桶）的 schema。

## 2. 为什么必须独立成站

该路线最危险的偏差是：先看见一个混簇，再围绕该簇设计必然恢复的干预。故三层严格
隔离：

- PREFLIGHT：只证明案卷和仪器可工作；
- OBSERVATION：只观察并产生嫌疑，不干预；
- COUNTERFACTUAL：只对观察站预先封存的嫌疑对象做定罪实验。

PREFLIGHT 不得提前挑选 suspect cluster（嫌疑簇），不得根据预跑结果修改 observation
指标或 counterfactual 干预。

## 3. 输入与身份冻结

### 3.1 CROSSDOMAIN 工件

必须读取并逐项核验：

- `corpus/crossdomain_m6b_1/manifest.json`
- `learning_corpus.json`
- `heldout_probes.json`
- `lab_ledger.jsonl`
- `orders/a_then_b.json`
- `orders/b_then_a.json`
- `orders/interleaved.json`
- `orders/original_source_order.json`
- `source_inventory.json`
- `audit_summary.json`
- `artifact_precheck.json`

硬线：

- manifest 状态为 `corpus_only_no_signal_integration`；
- 1200 条总量 = 1000 learning + 200 held-out；
- 四个 order 文件各含相同的 1000 个 sentence_id，只有顺序不同；
- 8 个主义项桶各 75 learning + 25 held-out；
- held-out 不进入任一 order；
- learning/order/probe 只有 `sentence_id/text/source_ref`；
- ledger checksum 与 manifest content checksum 全部重算一致；
- `corpus/external/` 不进入正式输出或 Git 依赖。

### 3.2 现场常量

以下值在 PREFLIGHT report 中逐项记录源码位置、值与文件 SHA-256，并在
OBSERVATION/COUNTERFACTUAL 启动时复验：

```text
AVG_LINK_THRESHOLD = 0.46
SPLIT_CEILING       = 0.46
SPLIT_DELTA         = 0.125
MIN_OCCURRENCES     = 4
MIN_SIDE            = 2
W_EMBEDDING         = 0.7
W_SYMBOLIC          = 0.3
```

冻结范围还包括：

- tokenizer 版本、lexicon 版本与源码 hash；
- embedding provider kind、model ref、维度与固定 canary vector hash；
- scheduler 配置、storage backend、recall 开关；
- controlled 42 题文件 hash、scorer map hash；
- CROSSDOMAIN manifest 与四 order checksum；
- Git commit、branch、dirty paths、Python/platform。

真实站禁止 `hash_fallback_64d`。若 real provider 不可用，PREFLIGHT 必须
`blocked_provider_unavailable`，不得降级后继续。

## 4. 五组前置检查

### A. Artifact readability（工件可读性）

调用 CROSSDOMAIN 独立检查器，且 PREFLIGHT 自己冷读全部正式工件，不依赖构建进程内对象。

通过线：

```text
total=1200
learning=1000
heldout=200
orders=4
membership_equal=true
label_leakage=false
checksums_valid=true
```

### B. Frozen scene（冻结现场）

从 production 模块读取常量和 provider，不复制硬编码值作为“实测”。report 同时保存
declared expected 与 live actual；两者不同即停止。常量来源采用显式 production authority
（生产权威路径）清单，并对源文件做 AST 唯一定义检查：

- 名称缺失 → `preflight_blocked`；
- 同一名称存在多个候选定义 → `preflight_blocked`；
- 源文件值与运行时导入值不一致 → `preflight_blocked`；
- 无法确认该模块是 production 消费路径 → `preflight_blocked`；
- 禁止跨模块搜索近似名称、兼容别名或按值猜测来源。

禁止：

- 修改 `AVG_LINK_THRESHOLD/SPLIT_DELTA` 后再测；
- provider fallback；
- observation 前重建或改写语料成员；
-为了跑通而修改 tokenizer/lexicon/scorer map。

### C. Four-order runner smoke（四顺序 runner 烟测）

四个 order 都必须被同一个 runner 入口消费。PREFLIGHT 只运行**有界前缀烟测**，不运行
完整 1000 条 observation，不生成正式病理指标。

每个 order 的烟测必须证明：

- runner 实际消费文件中的前缀，而非重排后的内存副本；
- sentence_id、text、source_ref 逐条一致；
- scheduler cursor 前进；
- online type former、deposition、recall 通路可达；
- 同一 order 同一前缀重放确定；
- 四个 order 使用同一 provider、常量和 runner 配置。

烟测输出只允许 `runnable/not_runnable` 与 path receipt（路径回执），不得保存或解释混簇结果。
每次烟测必须在独立 throwaway namespace（一次性命名空间）中运行；该命名空间在回执落盘前
删除。临时 cluster/type/deposition 状态不得复制、序列化或链接到正式 artifact 目录，也不得
成为 OBSERVATION 的启动输入。回执只允许保存 order、输入前缀校验和、cursor 前后值、
通路调用计数、重放一致性与 `namespace_deleted=true`。

### D. Full-36 floor capability（完整 36 题地板能力）

前一站的 `32/36 under non-regression` 只证明 failed-set repair gain，**不得**作为本路线
正式 floor。

PREFLIGHT 必须建立一个可重复的完整 36 题评分入口：

1. 读取全部 42 controlled items；
2. 在 throwaway scheduler clone（一次性调度器副本）中先冷跑 42 题；
3. 第二遍逐题重放并保存全部 36 个 scoreable item 的：
   `item_id/expected/winner/verdict/reason/policy/profile_ref`；
4. 明确 floor policy（地板策略）并在前后比较中保持不变；
5. 输出 `overall_correct/36` 与四组分数；
6. 重复运行结果逐题一致。

必须同时区分两个世界：

- `controlled_default_reference`：`accept_context_cues=False`，只作旧受控基线 sanity；
- `overmerge_scale_floor_policy`：用于跨域摄入前后比较的正式 policy。其
  `accept_context_cues`、live gate、recall 配置必须在 PREFLIGHT 运行前声明并冻结。

PREFLIGHT 的任务是产出精确 baseline 与 36 行案卷，不预设它必等于此前任何数字。
若只能得到汇总分、缺任一 scoreable item winner，检查失败。

`full_36_baseline` 的身份必须固定为 `scene_baseline_only`：它只供后续同一冻结现场下的
floor 前后比较，不参与 overmerge verdict（过合并判决），不作为能力评估，也不得解释为
能力提升、能力下降或系统质量结论。schema 必须包含：

```text
purpose = scene_baseline_only
participates_in_overmerge_verdict = false
capability_interpretation_forbidden = true
```

### E. Output schema freeze（输出模式冻结）

OBSERVATION 开工前固定五类输出：

#### `growth.jsonl`

每行至少包含：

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
new_clusters_since_prior
new_members_since_prior
clusters_per_occ
members_per_occ
deposition_per_occ
```

`exposure_profile` 必须记录里程碑时每个 verification bucket 实际暴露数。A-first/B-first
前缀允许不平衡；禁止为“公平”重排或补齐。

#### `cluster_snapshot.jsonl`

保存系统侧 cluster/type identity、member refs、lineage refs、centroid/cohesion、nearest rival、
稳定性与来源里程碑。verification bucket 不进入 signal snapshot；lab sidecar 只能事后按
member lineage 与 ledger join（连接）计算组成。

#### `probe_confusion.jsonl`

保存 200 条 held-out probe 的 recall/assignment、候选簇、score、abstain reason。probe 的
verification bucket 只在评分阶段读取，不进入 runner/type formation/recall 输入。

#### `floor.json`

保存摄入前 baseline 和每个 order 完成 1000 learning 后的完整 36 行逐题结果、policy 与
scene fingerprint。不得只保存总分。

#### `order_sensitivity.json`

保存四个 order 的 pairwise（两两）差异：

- cluster/member/growth 差异；
- probe confusion 差异；
- full-36 floor 差异；
- stable suspect identity 是否跨顺序复现。

## 5. 里程碑与 exposure profile

OBSERVATION 固定里程碑：

```text
100 / 250 / 500 / 750 / 1000 learning
```

每个里程碑按 order 文件的真实前缀取样，不按 bucket 重采样。必须记录：

```text
background
压力:physical / 压力:abstract
波动:physical / 波动:abstract
结构:physical / 结构:abstract
力:physical / 力:abstract
```

PREFLIGHT 必须提前从 ledger 计算并封存四顺序 × 五里程碑 exposure matrix（暴露矩阵），
供 OBSERVATION 校验实际消费历史，不作为信号输入。

## 6. 后续判决合同（本站只冻结，不执行）

主 verdict 只允许：

```text
healthy_convergence
false_convergence
divergent_expansion
inconclusive
```

modifier（修饰标签）独立：

```text
order_sensitive
floor_regression
probe_confusion
counterfactual_guilty
```

OBSERVATION 只允许输出嫌疑：

```text
suspect_overmerge
suspect_oversplit
suspect_order_sensitivity
no_obvious_pathology
inconclusive
```

`counterfactual_guilty` 只能由 COUNTERFACTUAL 站产生。一个 cluster 混有两个
verification bucket 只构成嫌疑，不构成定罪。

COUNTERFACTUAL 定罪硬线预注册为：

> 干预必须同时改善 held-out probe，不能伤害同义项不同领域控制，且不能牺牲
> full-36 floor；三者缺一不得定罪 overmerge。

## 7. PREFLIGHT 通过线

五组全部通过：

1. CROSSDOMAIN 全工件冷读、checksum、schema、成员守恒通过；
2. tokenizer/provider/常量/runner 现场冻结，real provider 可用；
3. 四 order 同入口有界烟测可运行且重放确定；
4. 完整 36 题 baseline 可逐题重跑、保存并复现；
5. 五类输出 schema 与 exposure matrix 冻结。

输出只能是：

```text
preflight_ready
preflight_blocked
```

不得输出任何收敛、过合并、过拆、顺序病理或器官需求结论。

## 8. 杀死测试

- 删掉一个 held-out probe 或把它塞进 learning/order → artifact check 必红；
- 让四 order 成员集合不同 → membership check 必红；
- 篡改 `AVG_LINK_THRESHOLD` 或 `SPLIT_DELTA` → scene freeze 必红；
- 强制 hash fallback → provider check 必红；
- runner 实际读取 `learning_corpus.json` 而不是指定 order 文件 → order sentinel 必红；
- 伪造 cursor 前进但不调用 online type/deposition/recall → path reachability 必红；
- floor 只保存总分、不保存 36 行 → floor schema 必红；
- floor 第二次逐题不一致 → determinism 必红；
- floor artifact 允许参与 verdict 或解释能力变化 → phase-boundary check 必红；
- production 常量名称缺失、多定义或来源不确定但仍用别名补齐 → scene freeze 必红；
- smoke 临时 cluster/type/deposition 状态残留或被列为 OBSERVATION 输入 → namespace isolation 必红；
- 把 verification bucket 注入 scheduler/type/recall 输入 → label isolation 必红；
- exposure profile 与 ledger 前缀重算不一致 → exposure check 必红；
- PREFLIGHT 输出 `suspect_overmerge` 或四类 verdict → phase-boundary check 必红。

## 9. 不做清单

- 不运行四个 order 的完整 1000 条正式 observation；
- 不选择 suspect cluster；
- 不执行 freeze absorption、temporary split、lineage isolation；
- 不修改 type former、recall、scheduler、scorer map 或任何阈值；
- 不建 collapse/regroup；
- 不输出健康收敛/假收敛/发散膨胀/不可判定；
- 不因烟测结果调整后续通过线；
- 不把 verification bucket 当作系统语义真值。

## 10. 交付记录（2026-06-21）

已新增：

- `weilan/lab/m6b_overmerge_preflight_0.py`
- `weilan/lab/m6b_overmerge_preflight_0_check.py`
- `memory_store/m6b_overmerge_preflight_0/scene.json`
- `memory_store/m6b_overmerge_preflight_0/exposure_matrix.json`
- `memory_store/m6b_overmerge_preflight_0/full_36_baseline.json`
- `memory_store/m6b_overmerge_preflight_0/schema_contract.json`
- `memory_store/m6b_overmerge_preflight_0/path_receipts.json`
- `memory_store/m6b_overmerge_preflight_0/preflight_summary.json`

运行结果：

```text
python -m weilan.lab.m6b_overmerge_preflight_0
RESULT: READY (preflight_ready)

python -m weilan.lab.m6b_overmerge_preflight_0_check
RESULT: PASS (4 orders, full-36, 3 mutation checks)
```

运行工件位于 gitignored `memory_store/`，不进入 Git；代码、规格、STATE、DECISIONS 与目录树进入版本库。
本站没有运行 OBSERVATION/COUNTERFACTUAL，也没有输出任何 overmerge verdict。
