# M6B-SENSE-WALL-REACHABILITY-1 设计（label-free 分义信号的可达性反事实）

状态：**考前申报；只读 lab-side 可达性反事实，未实现、未运行（2026-06-25）**。

归属：

```text
M6B-OVERMERGE-OBSERVATION-2（completed：suspect_overmerge=0、16 oversplit + 7 order-sensitivity）
→ M6B-OVERSPLIT-ATTRIBUTION-0（completed：strongest_attribution_hint = symbolic_is_sense_wall；
   无单一标量权重兼得“同义聚得起”与“异义不混”）
→ M6B-SENSE-WALL-REACHABILITY-1（本站：审“有没有可达的 label-free 分义信号”，不建器官）
→ 据出口分叉：A/B 设计聚而不混 family/alias（投影内核裁）；C 上游表示债（感觉器官门）；D 补证据
```

本站继承 ATTRIBUTION 的归因，把 M6B 主线问题正式从“append-only 要不要 collapse”改写为：

```text
在不偷看标签（既不从特征层、也不从选择层 / 阈值层泄露）的前提下，
系统内部有没有足够的分义信号，能让同义岛聚起来、同时让异义岛不混，
并跨喂料顺序稳定复现？
```

性质：本站是**只读、lab-side 的可达性反事实（reachability counterfactual，不是 repair
counterfactual）**。它只在 OBSERVATION-2 冻结现场上**模拟**“聚而不混”，验证一个**预注册的 label-free
primary 信号**能否在 held-out 上做到；不建 sense-family 器官、不改 tokenizer / online_type / CORPUS、
不在真实库 collapse/merge、不投影内核、不输出最终 verdict、不推荐修复动作。KERNEL 第 11 条（类型层禁
自建 collapse）在本站自然满足——本站只判“可不可达”，真器官留待后续站经内核裁。

证据指针：

- 前站归因：`specs/M6B_oversplit_attribution_0_design.md`（§13 交付记录）
- 前站观察：`specs/M6B_overmerge_observation_2_design.md`（§7.3 / §18）
- 裁决：`DECISIONS.md`（2026-06-24 ATTRIBUTION 完成条）
- 冻结现场：`memory_store/m6b_overmerge_preflight_1/`
- 在线类型器：`weilan/memory/online_type.py`；校准常量 `weilan/memory/type_clusters.py`
- 当前行动路由：`PROJECT_CONTROL.json`

## 1. 一句话目标

在 OBSERVATION-2 同一冻结现场、同一 700×4 occurrence 流上，**只用一个预注册的 label-free
`recurrence_neighborhood` primary 信号（固定 feature 向量 + 无标签 family 规则）**构造“同义岛家族”，
在 **leave-one-order-out 四折 held-out** 上验证 family 层能否让 oversplit 下降、`mixed_island` 不升、
probe 不恶化、且四折一致；lab sense 标签**只许当考官评分，不许进入构造 / 选择 / 阈值**。本站只产出
family-level 可达性证据与四类预注册出口之一，不建器官、不裁路线。

## 2. 本站回答什么 / 不回答什么

本站只回答：

1. 预注册 primary 信号能否在四折 held-out 上让 **family 层**把同义岛**聚**起来
   （`family_oversplit_like` 较 cluster 下降 / `mean_family_member_count` 上升）；
2. 聚的同时是否**不混**（`family_mixed_island_count` 不上升）；
3. 该聚合是否**四折一致**（跨喂料顺序复现，非某一顺序的路径噪声）；
4. probe 行为是否未恶化（不新增 wrong/mixed）；
5. 落入 A/B/C/D 哪个预注册出口。

本站不回答：

- append-only 机制最终有罪 / 无罪（**“无信号”≠“机制无罪”**，见 §8 出口 C）；
- 该建什么样的 sense-family / alias 器官、参数如何（留待后续站经内核裁）；
- tokenizer / embedding / CORPUS 该怎么升级（C 出口只**指出并打开**上游门，不在本站修）；
- 任何 repair / merge / collapse 动作或最终 verdict。

`signal_insufficient_under_preregistered_primary_heldout` 只表示“在当前预注册 primary、当前语料 /
embedding / 分词 / 表示条件、当前四折留出验证下未达”，**不证明此类信号在原理上不存在**。

## 3. 红线（写死，任一越界即 blocked）

### 3.1 零特征层泄露

lab `sense` / `domain` / `subdomain_hint` / `sealed_kind` / probe 的 `expected_sense` **不得进入 primary
信号构造**。probe 只用于 held-out 评分，**不进入 primary family 构造**（probe expected_sense 是隐形标签）。

### 3.2 零选择层泄露（multiplicity 红线）

**任何“跑多个候选信号 → 按 label-score 挑赢家 → 把该赢家作为正式 reachability 证据”的行为，视为
label-selection leakage，本站 blocked。** 正式出口 A/B/C **只能**由**预注册的单一 primary 信号**在四折
held-out 上的表现决定。其余候选只进 `exploratory_findings`，永不支撑正式 verdict；若 exploratory 亮眼，
须在**后续站**把它预注册为新 primary 再复验——杜绝“试到中为止”。

### 3.3 零阈值层泄露

即便 primary 信号 label-free，**用 development 的 label 分数去调 family 阈值 / k / 稳定性门（试若干值取
标签分数最好）同样是选择层泄露，blocked**。family 构造阈值**必须预注册，或只能由无标签信号分布确定**；
不得用 lab label / probe expected answer 优化任何阈值。本站采无标签规则
`mutual_nearest + stability_gate`（见 §5），其 k 与稳定性门**运行前固定写入**，运行后不调。

### 3.4 development / held-out 四折留出

family / alias 规则只能在 **development 划分**上构造；正式 reachability 只看 primary 在 **held-out**
上的表现，且为 **leave-one-order-out 四折**（§6），四折全部预注册全部运行，**不得挑最好的一折**。label
用于 held-out 评分（考官），不得用于构造 family（老师）。

### 3.5 order-invariance 必要条件

信号若不能四折一致复现，**不得**判为 `primary_label_free_signal_found`。order-stability 是 primary 可达
的必要条件，不另开独立轴；7 条 sealed order-sensitivity 由此收编为“候选信号须 order-stable 才算数”。

### 3.6 sealed_suspects 使用边界

`sealed_suspects` **只用于限定 audit population 与 crossref**，**不得**用于构造 family、选择 pair、
设置阈值或决定 primary 信号；尤禁 `suspect_kind` / `surface` 从旁门进入信号构造。

### 3.7 不建器官 / 不动本体

不建 sense-family / alias / collapse / regroup 器官；不改 tokenizer / online_type / CORPUS-3 /
PREFLIGHT-1；不在真实库 collapse/merge；不触发 OBSERVATION-2 §4 重冻；只读冻结现场 + 内存模拟 +
本站独立报告目录。

## 4. 现场与输入

- 启动冷读 PREFLIGHT-1 scene 并复验 `scene_fingerprint == 787813b1...`；漂移即 blocked。
- 真实 embedding provider 与缓存，无 fallback。
- 输入：OBSERVATION-2 同一四 order × 700 occurrence 流 + sealed suspects（仅限定 population /
  crossref，§3.6）+ ATTRIBUTION `attribution_report`（按已登记摘要复核；gitignored 原始证物缺失只记
  `evidence_unavailable`，不阻断）。

## 5. 预注册 primary 信号（固定的尺子，不可边量边改刻度）

```text
primary_signal = label_free_recurrence_neighborhood
```

固定为 5 个 label-free feature signature 组成的可计算画像，feature 组成与权重**运行前写入、运行后不调**：

```text
1. role_pattern_signature             surface 周边角色模式（ingress 角色规则，非 lab 桶）
2. non_label_context_token_signature  surface 周边非标签 token 画像
3. source_cooccurrence_signature      同源 / 共现画像
4. cross_order_neighborhood_stability  跨四 order 邻域稳定性
5. recurrence_path_overlap            复现路径重叠
```

绝不使用：`sense` / `domain` / `subdomain_hint` / `sealed_kind` / probe `expected_sense`；绝不用 label
分数选择或调整 feature 权重；绝不运行后改权重。

要义：primary 不是“句向量更像”，也不是“标签更像”，而是**两个 cluster 是否在不同输入顺序下反复落入
相似的上下文生态位**——一次相似不算，**复现相似**才算。这正对微澜本体“语义=跨语料反复胜出而沉淀的
吸引子”。

**无标签 family 规则（不调阈值）**：

```text
mutual_nearest + development_median_gate：
  在 held-out order 内，同表层两 cluster 须互为最近邻（mutual nearest，k 预注册 = 1）
  且相似度 ≥ development 各 order 互近相似度的中位数（label-free 分布门，非 label 调阈值），
  方临时归为一个 family。
  ——"规则"即此 development 派生的 label-free 相似度门，应用于 held-out；不跨 order 匹配 cluster
  身份（cluster 是 order-specific 的，其身份跨 order 不可传递）。
```

> 实现修订（2026-06-25）：v1 曾把"规则"实现成跨 order 的 mutual-nearest 边列表 + 全 dev-order 交集，
> 但 cluster 身份含 order-specific 的 source 签名、跨 order 不可匹配，导致边交集恒空（0 规则）= 伪
> "signal_insufficient"。已纠正为上述 development-median 相似度门（dev 派生、held-out 应用，label-free、
> 不调阈值），与 §6 "dev 生成规则、held-out 评分"本意一致。详 DECISIONS 2026-06-25。

其余候选（distributional neighborhood 变体、context role pattern、temporal/order stability、
probe behavior similarity、centroid+symbolic residual 组合等）**只能**进 `exploratory_findings`，
不支撑正式出口。

## 6. 四折留出与 family-level 指标

```text
leave-one-order-out 四折（全部预注册、全部运行、不得挑最好的一折）：
  fold_i（i=1..4）：四 order 取 3 个为 development 构造 family 规则，剩 1 个为 held-out 评分。
```

**family-level 指标（与 cluster-level 并列；本站真正关心 family 层，否则 readout-alias 不改 cluster
数会被误判“无效”）**：

```text
cluster_oversplit_like_count   /  family_oversplit_like_count
cluster_mixed_island_count     /  family_mixed_island_count
effective_family_count            mean_family_member_count
```

- `family` = mutual_nearest+stability_gate 临时聚出的 cluster 集合；
- `family_mixed_island_count` = 某 family 内（按 label-filtered 计数，仅评分用）physical≥MIN_SIDE 且
  abstract≥MIN_SIDE 的 family 数；
- `family_oversplit_like_count` = 同 surface+sense 仍分散在 ≥2 个各 ≥2 成员 family 的 (surface,sense) 数。

held-out 上 primary 须同时满足（聚而不混）：

```text
- family_oversplit_like_count 较 cluster_oversplit_like_count 下降（同义岛被 family 聚起来）；
- family_mixed_island_count 不高于 cluster_mixed_island_count（family 没跨物理/抽象混）；
- probe 不新增 wrong / mixed；
- 四折一致（order-invariance）。
```

**四折汇总判定（预注册，避免“汇总”本身成自由度）**：

```text
四折全部满足            → A
能聚但 ≥1 折出现 family_mixed 风险（多数仍聚而不混）→ B
四折多数不满足（聚不起 / 必混）→ C
折间冲突 / 不可复现 / order 不稳 → D
```

held-out 的折划分在实现前固定写入 spec / 报告，不得运行后挑对自己有利的划分。

## 7. 三类 lab 侧模拟（不建真器官）

1. **readout_alias_simulation（正向候选）**：不改 cluster；只在**读出**时用 label-free primary 相似度把
   多个小岛临时视为一个 family，量 `family_oversplit_like` 是否降、`family_mixed` 是否仍不升。
2. **sense_family_simulation（正向候选）**：在 cluster **上方**临时生成 family 层，不重写 occurrence、
   不改 type、不 collapse，量 family 是否稳定承载 recurrence。
3. **guarded_merge_simulation（仅风险探针）**：只在**副本**里试合并、检验风险边界——**不得作为
   `primary_label_free_signal_found`（A）的唯一或主要依据**，最多支撑 B 或风险说明；若连副本合并都
   必然 mixed → 证明不能往 merge 方向走。

三类均只读真实库、只写本站报告。正向候选只有前两类。

## 8. 出口判定（预注册四类，措辞克制）

```text
A. primary_label_free_signal_found
   primary 信号在四折 held-out 上 family 层聚而不混，且四折一致（order-stable）；
   不得仅靠 guarded_merge 支撑。
   → 下一站可设计聚而不混 family/alias（经内核裁，KERNEL §11）。

B. primary_signal_needs_guard
   primary 能聚，但出现 family_mixed 风险，需 guard，不得直接 merge。
   → 下一站设计 guarded family。

C. signal_insufficient_under_preregistered_primary_heldout
   primary 信号在四折 held-out 下未能稳定聚而不混。
   = append_only_not_convicted + counterfactual_not_ready + upstream_representation_debt_opened。
   **不等于 append-only 无罪**：它可能仍因不回头重估 / 无 family 层 / 无 readout alias /
   order-sensitivity 等别的缺陷有问题，本站不审这些。C 打开的是**感觉器官的门**（当前 embedding 是否
   分不开硬多义？char-symbolic 是否太钝？是否需更好分词 / role / 分布？），不是死路、不是定罪。

D. inconclusive
   四折冲突、证物不足、order 不稳定或检查无法复现 → 不建器官，继续补证据。
```

`exploratory_findings` 与 A/B/C/D 严格分离：可记录，但**不得**改变正式出口。

## 9. 通过线

以下全部满足方可输出 `reachability_complete`：

1. PREFLIGHT-1 scene 复验一致、provider 无 fallback；
2. primary 信号构造**可证 label-free**（构造路径不触任何 lab 标签字段，含 sealed_kind / probe 答案）；
3. 四折 LOO 划分预先固定，family 规则只建于 development、verdict 只评于 held-out，**未挑最好折**；
4. family 阈值 / k / 稳定性门预注册或由无标签分布定，**未经 label 优化**；
5. 正式出口只由 primary 在四折 held-out 上的 family-level 四项判据 + 汇总规则决定，**未经多候选
   label-score 选择**；
6. order-invariance（四折一致）作为 `found` 的必要条件被实际检验；
7. cluster-level 与 family-level 指标并列产出（不只 cluster 版）；
8. 三类模拟只读真实库、未建器官、未改本体、未触 §4 重冻，guarded_merge 未单独支撑 A；
9. mutation self-tests 抓住 §10 全部坏路；
10. 报告只含可达性证据与四出口之一，无 repair 动作、无最终 verdict、无 append-only 定罪，C 出口未被
    写成“原理上无信号”。

## 10. 杀死测试

- lab sense/domain/subdomain/sealed_kind/probe 答案进入信号**构造** → label-construction check 必红；
- 跑多候选、按 label-score 选赢家当正式证据 → **selection-leakage check 必红（multiplicity 牙）**；
- 用 label 分数调 family 阈值 / k / 稳定性门 → **threshold-leakage check 必红**；
- 只做单折、或四折里挑最好的一折当 verdict → loo-fold check 必红；
- 只产 cluster-level 指标、缺 family-level → family-metric check 必红；
- order 不稳的信号被判 `found` → order-invariance check 必红；
- `sealed_kind` / `surface` 从 sealed_suspects 钻进信号构造 → sealed-boundary check 必红；
- `guarded_merge_simulation` 单独支撑 A → guarded-merge-isolation check 必红；
- exploratory 信号被用来支撑 A/B/C → exploratory-isolation check 必红；
- 任何真实器官 / tokenizer / online_type / collapse 变更 → no-organ check 必红；
- C 出口写成“无 label-free 信号存在”（全称）而非“预注册 primary + 四折 held-out 下未达”
  → overclaim check 必红；
- 报告出现 candidate_action / merge / collapse / final verdict / append-only 定罪
  → phase-boundary check 必红；
- scene / provider / 输入 hash 漂移 → scene gate 必 blocked。

## 11. 不做清单

- 不建 sense-family / alias / collapse / regroup 器官；
- 不改 tokenizer / online_type 主参数 / CORPUS-3 / PREFLIGHT-1；
- 不在真实库 collapse / merge，不触发 OBSERVATION-2 §4 重冻；
- 不把 lab 标签用于信号**构造 / 选择 / 阈值 / 解释**（只许 held-out 评分）；
- 不以多候选 label-score 选赢家、不用 label 调阈值、不挑最好折；
- 不让 `guarded_merge` 单独支撑 A；不让 exploratory 支撑正式出口；
- 不把 C 出口夸成“原理上无信号”，不据 C 给 append-only 定罪或无罪；
- 不推荐 Counterfactual / repair 动作，不输出最终 verdict；
- 不据本站结果反向改 OBSERVATION-2 / ATTRIBUTION 的病理定义或通过线。

## 12. 实现入口与边界

拟新增（本次申报不实现、不运行）：

```text
weilan/lab/m6b_sense_wall_reachability_1.py
weilan/lab/m6b_sense_wall_reachability_1_check.py
```

正式命令：

```text
python -m weilan.lab.m6b_sense_wall_reachability_1
python -m weilan.lab.m6b_sense_wall_reachability_1_check
```

`_check` 提供不依赖 gitignored 报告的 tiny fixture 与 §10 变异牙（尤含 selection-leakage /
threshold-leakage / loo-fold / family-metric / guarded-merge-isolation 牙），加入 FAST；正式可达性长跑
若有规模则不入日常 run_all。实现复用 ATTRIBUTION 的只读重放 / capture-once / 断点续跑机制，但信号构造、
四折留出、family 模拟与 validator 独立，绝不改器官全局常量。报告写入独立目录
`memory_store/m6b_sense_wall_reachability_1/`（含 `raw/`），logs 只记命令 / 摘要 / hash / 结论。

## 13. 考前申报结论（2026-06-25）

实验问题、reachability 性质、零标签泄露（特征层 / 选择层 / 阈值层）、预注册 label-free primary 固定
feature 向量 + 无标签 family 规则、leave-one-order-out 四折留出 + 预注册汇总规则、order-invariance 必要
条件、cluster/family 双层指标、三类只读模拟（guarded_merge 仅风险探针）、四类预注册出口、通过线与杀死
测试均已预注册。当前状态：

```text
design_frozen
not_implemented
not_run
no_verdict
reachability_not_repair
```

本站只审“有没有可达的 label-free 分义信号”，先证明世界里有没有可用的差异，再决定微澜该不该长出新的
器官；不审 append-only 是否有罪，不建 collapse，不偷标签（含选择层 / 阈值层）。任何需要改本体器官、
tokenizer、CORPUS 或前站判据的问题，必须停下记为未决，不在本站扩站。

## 14. 交付记录（正式运行完成，2026-06-25）

### 改动清单

- `weilan/lab/m6b_sense_wall_reachability_1.py`：只读可达性探针。`PrimarySignalProfile` label-free 特征
  契约（role / context / source 签名，零标签入口）+ recurrence-neighborhood 相似度 +
  `mutual_nearest(k=1) + development_median_gate` 无标签门 + LOO 四折 + cluster/family 双层指标 + 四出口 +
  按 order 断点续跑（重用 ATTRIBUTION capture-once）。
- `weilan/lab/m6b_sense_wall_reachability_1_check.py`：9 颗变异牙，入 FAST（回归网 41/7/48）。

### 运行与验证

- scene gate 通过（`787813b1...`）、provider 无 fallback、只读不触 OBSERVATION-2 / frozen scene、不建器官。
- `exit = signal_insufficient_under_preregistered_primary_heldout`：四折全 `cluster_os 4 → family_os 4`、
  `mixed 0 → 1`、`folds_clean=0 / folds_aggregated=0 / folds_with_new_mixed=4`，order 一致；门 gate ≈
  0.496–0.499。报告 SHA-256 `6eaf6d8d40b11978e0e8bf497235f5625efb1aa0e993bc6b36c3a7019924e84a`（gitignored）。

### 变异输出

`m6b_sense_wall_reachability_1_check` 9 颗牙 PASS：**注入 label 字段 profile 不变**（无 label 入口）、
similarity label-blind、family gate 预注册 label-free、LOO 四折、family 双层指标、family 跨义项检出、
**3/4 折不算 found**（order-invariance 必要）、family 不跨表层、report 相位边界 + moved-primary / organ-built 拒收。

### 未决问题

- exit C 非终点：开上游表示债之门（嵌入 / 分词分不开硬多义）；append-only 未定罪。下一步（项目方裁）：
  上游表示升级，或把 exploratory 信号预注册为新 primary 复验（§3.2 红线下不挑赢家）。
- 运行整流：首跑跨-order 边匹配缺陷致 0 规则伪 C，已改 development-median 门（§5 注），DECISIONS 2026-06-25 记。
- §7 三模拟：v1 实现 family-overlay（正向主测，足以达 C）；readout_alias 同框、guarded_merge 风险探针
  deferred——signal 既不足，guarded_merge 不影响 C；后续若进 A/B 方向再补。

裁决归 DECISIONS、事实归 STATE、raw dump 归 `memory_store/.../raw`；本节只留策展摘要与证据指针。
