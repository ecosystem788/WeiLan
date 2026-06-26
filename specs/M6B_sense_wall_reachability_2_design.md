# M6B-SENSE-WALL-REACHABILITY-2 设计（第二个、且最后一个预注册 label-free 结构信号的可达性反事实）

状态：**考前申报；只读 lab-side 可达性反事实，未实现、未运行（2026-06-25）**。

归属：

```text
M6B-SENSE-WALL-REACHABILITY-1（completed：exit C，primary = label_free_recurrence_neighborhood
  ——role 计数桶 + char 上下文字袋 + source；首个预注册 label-free 信号不足以聚而不混）
→ M6B-SENSE-WALL-REACHABILITY-2（本站：第二个、且按 §9 最后一个预注册 primary）
→ 据出口终结 SENSE-WALL：A/B 设计 family/alias（经内核裁）；C 收束并移交上游表示 / 回 M6b 尺度
```

性质：本站是 REACHABILITY-1 的**唯一一次加发**。它用一个**真正更强、且按理论预注册**的 label-free
**结构/分布**信号(真句法角色 + 分布生态位 + 谓词-论元关系)重做同一套四折"聚而不混"可达性测试，
以判定 R1 的 exit C 是"单一弱 primary 的局限"还是"当前信号里该区分确实不存在"。只读、不建器官、
零标签泄露(含选择层 / 阈值层)。**§9 写死:R2 任何结果都终结 M6B-SENSE-WALL,不开 R3/R4。**

证据指针：

- 前站：`specs/M6B_sense_wall_reachability_1_design.md`（§13/§14：exit C、整流记录）
- 裁决：`DECISIONS.md`（2026-06-25 REACHABILITY-1 完成条）
- 结构信号来源：`weilan/language_ingress/role_rules.py`（`generate_role_candidates` / `RoleCandidate`）、
  `weilan/language_ingress/distribution_profile.py`（`WordDistributionProfile` / `build_profiles`）
- 冻结现场：`memory_store/m6b_overmerge_preflight_1/`；当前行动路由：`PROJECT_CONTROL.json`

## 1. 一句话目标

在 OBSERVATION-2 同一冻结现场、同一 700×4 occurrence 流上，把 baseline 簇按**一个预注册的 label-free
结构/分布 primary**(真句法角色分布 + distributional 生态位 + 谓词-论元关系)聚 family，用 leave-one-
order-out 四折验证能否让同义岛聚起来、`mixed` 不升、四折一致；label 只当考官评分，不进构造 / 选择 /
阈值。本站只产出四类出口之一并**终结 SENSE-WALL 线**。

## 2. 本站回答什么 / 不回答什么

只回答：R2 的结构/分布 primary 能否在四折 held-out 上 family 层聚而不混(family oversplit ↓ /
`family_mixed` 不升 / probe 不恶化 / 四折一致)；落 A/B/C/D 哪个出口。

不回答：append-only 是否有罪(出口 C **不**给它定罪)；该建什么 family/alias 器官；embedding/tokenizer
该怎么改(C 只**打开**上游门)。`signal_insufficient` 措辞同 R1，仅表"当前预注册 primary + 当前语料 /
embedding / 表示 + 四折下未达",不证此类信号原理上不存在。

## 3. R1/R2 primary 字段级差异（证明 R2 不是 R1 换皮）

| 通道 | R1 `PrimarySignalProfile`（已 exit C） | R2 `PrimarySignalProfileV2`（本站） |
|---|---|---|
| 角色 | `_role_token`：按 `len(context_tokens)` 分 `isolated/sparse/dense` —— **计数桶,非角色** | `role_type_signature`：`generate_role_candidates` 产出的真 `ROLE_TYPES` 句法角色(SVO/被动/把字/谓词规则)分布 |
| 上下文 | 原始 char `context_token` Counter —— **字袋** | `distribution_niche_signature`：`WordDistributionProfile` 的 `property_score` / `entity_score` 生态位 |
| 关系 | 无 | `predicate_argument_signature`：surface 参与的 `(role_type, target_term)` 对 —— **新增关系邻域** |
| source | 源句 id 集合(分义主信号之一) | 仅作次要复现核对，不当分义信号 |
| 相似度 | `mean(role, context, source)` | `mean(role_type, distribution_niche, predicate_argument)`（等权预注册，不调） |

R1 的"角色"= 数 token 个数的桶、"上下文"= 原始字袋；**R2 = 真句法角色 + 分布生态位 + 谓词-论元
关系**。机制层、字段层都不同,非改名重跑。理论理由(§4)。

## 4. 为何是理论预注册，而非 label-score 挑赢家

**R1 从未把 role_rules / 分布画像算进 exploratory**——R1 primary 只有 role(桶)/context(字袋)/source,
从没跑过 `generate_role_candidates` 或 `WordDistributionProfile`。故这套信号**不存在任何 label-score
历史**,谈不上"看了分数挑赢家"(§3.2 multiplicity 红线不被触犯)。选它的唯一理由是**理论**:它是微澜
本体的结构/分布吸引子机制(句法角色 + distributional 生态位 + 谓词-论元),比 char 字袋更接近"以结构
而非权重承载经验";且角色由 marker(被/把/是,单字可测)驱动,在 char 级现场仍可成立,与字袋正交。
这是一个**事前理论假设**:结构信号也许能分开 embedding 与字袋分不开的 力 两义。事前可证伪、事后
不改判据。

## 5. 预注册 primary（固定的尺子）

```text
primary_signal = label_free_structural_role_distribution
```

固定为 `PrimarySignalProfileV2`，三个 label-free signature(feature 组成与等权运行前写死、运行后不调)：

```text
1. role_type_signature        surface 在各成员句中的 ROLE_TYPES 分布
                              （generate_role_candidates；profiles 由 CORPUS-3 文本无监督 build_profiles）
2. distribution_niche_signature  surface 上下文的 property_score / entity_score 生态位（WordDistributionProfile）
3. predicate_argument_signature  surface 参与的 (role_type, target_term) 关系对
```

进 profile 的 RoleCandidate 字段仅 `role_type`、`target_term`；**禁入**：`candidate_id` / `sentence_ref`
(id 噪声)、`prior` / `pattern_evidence` / `profile_fit`(role-rules 自置信,不作分义)。**绝不使用**：
`sense` / `domain` / `subdomain_hint` / `sealed_kind` / probe `expected_sense`；绝不用 label 分数选择 /
调整 feature 权重；绝不运行后改权重。`role_rules.py` 与 `distribution_profile.py` 实测零标签字段。

**profile 构造范围（钉子1，写死）**：`WordDistributionProfile` 由**冻结现场全 700 句**一次性无监督
`build_profiles` 得到，报告记 `profile_source = frozen_unsupervised_corpus_profile`、
`heldout_label_not_used = true`。**关键事实**：本现场四 order 是同一 700 句集合的不同排列
（OBSERVATION-2 已验四 order 消费同一句集），distribution profile 是 order-无关的句袋统计，故“全 700
build”与“每折仅 development build”**数值恒等**（held-out order 不贡献任何新句），报告记
`profile_equals_per_fold_dev_because_shared_sentence_set = true`。held-out 严格性由 family 规则**只学于
development 的 clustering** 保证，与 profile 无关。

**predicate_argument provenance（钉子2，写死）**：`predicate_argument_signature` 的
`(role_type, target_term)` **只许来自 `generate_role_candidates` 的 `role_type` / `source_term` /
`target_term`**，绝不从 ledger label / `sealed_kind` / `subdomain_hint` / probe `expected_sense` 派生。
报告须记录每表层 **top predicate_argument terms**，供人工审“是否只是局部词表捷径”——允许用关系词，但要
记录在案（不让这只小狐狸躲进谷仓）。

**无标签 family 规则(继承 R1，固定不调)**：`mutual_nearest(k=1) + development_median_gate`——held-out
内同表层两 cluster 互为最近邻且相似度 ≥ development 各 order 互近相似度中位数,方聚一 family;门为
label-free 分布中位数,不调阈值。

## 6. 四折留出与 family-level 指标（继承 R1 §6，固定）

leave-one-order-out 四折(全预注册全运行、不挑最好折);cluster/family **双层**指标
(`cluster_/family_oversplit_like_count`、`cluster_/family_mixed_island_count`、`effective_family_count`、
`mean_family_member_count`);held-out 上须同时满足 family oversplit ↓ / `family_mixed` 不升 / probe 不
新增 wrong·mixed / 四折一致。四折汇总判定同 R1。

## 7. 出口判定（预注册四类，同 R1，措辞克制）

```text
A. primary_label_free_signal_found            四折 family 聚而不混且 order-stable
B. primary_signal_needs_guard                 能聚但 family_mixed 风险，需 guard
C. signal_insufficient_under_preregistered_primary_heldout
   = append_only_not_convicted + counterfactual_not_ready + upstream_representation_debt_opened
D. inconclusive                               四折冲突 / 证物不足 / order 不稳
```

C 措辞克制:仅表"**当前 embedding + 当前上下文/结构表示** + 四折下未达",**不写"embedding 单独有罪"**,
不据 C 给 append-only 定罪。

## 8. 红线（继承 R1 §3，全部适用）

零特征层泄露(§3.1)、零选择层泄露 / multiplicity(§3.2:不跑多候选挑赢家;**R2 自身即"换 primary 另立
站重新预注册"的合法形式,但 primary 只此一个,出口只由它定**)、零阈值层泄露(§3.3)、四折留出(§3.4)、
order-invariance 必要条件(§3.5)、sealed_suspects 仅限 population/crossref(§3.6)、不建器官 / 不动本体
(§3.7)。scene gate、provider 无 fallback、同 700 occurrence 流——同 R1 §4。

## 9. 终止规则（写死：R2 是 SENSE-WALL 的最后一发）

**R2 的结果无论 A/B/C/D，都终结 M6B-SENSE-WALL 当前线，不再开 R3/R4 继续换 primary。**

- **A / B（信号可达）**：微澜的结构信号确能补 embedding 不足；SENSE-WALL 线达成正面结论，转入"聚而不混"
  family/alias 器官设计(经内核裁,KERNEL §11),那是新线、新申报。
- **C（仍不足）**：正式记账——

  ```text
  sense_wall_line_exhausted_under_two_preregistered_primaries
  upstream_representation_debt_confirmed_for_engineering_routing
  append_only_still_not_convicted
  do_not_build_family_or_collapse_here
  ```

  即在当前 CORPUS-3 / 当前 embedding / 当前 char 级输入 / 当前角色·分布信号下,力 两义无足够承载;
  **不在 力 上继续挖地道**,转向上一层二选一(项目方裁):
  - **A 上游感觉器官**:embedding / tokenizer / role representation / 局部上下文构造;
  - **B 回 M6b 大目标**:scale / 性能 / 死刑线,不再为 力 补洞。
- **D（inconclusive）**：补证据或现场修复后,至多在**同一 R2 口径**复跑一次,仍不决即按 C 收束;不借 D
  无限延长。

## 10. 通过线（继承 R1 §9 + R2 专属）

R1 §9 全部(scene、label-free 可证、四折未挑折、阈值未 label 优化、出口未经多候选选择、order-invariance
实检、双层指标、不建器官、变异牙、报告克制)外，R2 另须：

1. primary **真调** `generate_role_candidates` 且 profiles 由 CORPUS-3 无监督 build；
2. R1/R2 字段级 diff(§3)非空且 §4 理论理由在;**construction 不触任何 label 字段**(含 RoleCandidate 的
   id/置信字段按 §5 禁入);
3. §9 终止规则落实:报告显式标 `terminates_sense_wall_line=true`、`successor_primary_allowed=false`。

## 11. 杀死测试（继承 R1 §10 + R2 专属）

R1 §10 全部(label-construction / selection-leakage / threshold-leakage / loo-fold / family-metric /
order-invariance / sealed-boundary / phase-boundary / scene gate)外，R2 另须：

- R2 primary 退化成 R1 的 role 桶 / 字袋(未真调 role_rules / 未用 distribution_niche)→ same-as-R1 check 必红;
- 把 `prior`/`pattern_evidence`/`profile_fit`/`candidate_id` 等禁入字段塞进 profile → field-allowlist check 必红;
- 报告标 `successor_primary_allowed=true` 或 `terminates_sense_wall_line=false` → termination check 必红;
- C 出口写成"embedding 单独有罪"或"label-free 信号原理上不存在" → overclaim check 必红;
- `predicate_argument_signature` 从 ledger label / `sealed_kind` / `subdomain_hint` / probe `expected_sense`
  派生(非 role_rules 的 `role_type`/`source_term`/`target_term`)→ predicate-arg-provenance check 必红;
- 报告缺 `profile_source` / `heldout_label_not_used` 披露,或缺每表层 top predicate_argument terms
  → disclosure check 必红。

## 12. 不做清单（继承 R1 §11 + R2 专属）

R1 §11 全部外:不因 R2=C 给 append-only 定罪;不据 R2 开 R3/R4 继续换 primary;不把 RoleCandidate 的 id /
置信字段当分义信号;不把 R2 primary 退化成 R1 信号换名。

## 13. 实现入口与边界

拟新增(本次申报不实现、不运行):

```text
weilan/lab/m6b_sense_wall_reachability_2.py
weilan/lab/m6b_sense_wall_reachability_2_check.py
```

实现复用 R1 的只读重放 / capture-once / LOO 四折 / family gate / 断点续跑 / 双层指标 / 泄露牙,**只换
`PrimarySignalProfileV2` 的构造**(接 `role_rules` + `distribution_profile`,profiles 由 CORPUS-3 文本无监督
build)；`_check` 含上述 R2 专属牙,入 FAST。报告写 `memory_store/m6b_sense_wall_reachability_2/`(含 raw)。

## 14. 考前申报结论（2026-06-25）

R2 的实验问题、与 R1 的字段级差异、理论(非 label-score)预注册理由、label-free 来源、四折留出 + 固定
gate/k、双层指标、四出口、**终止规则(R2 为最后一发)**、通过线与杀死测试均已预注册。当前状态：

```text
design_frozen
not_implemented
not_run
no_verdict
reachability_not_repair
last_preregistered_primary_for_sense_wall
```

本站只审"换一个真正更强、理论预注册的结构/分布信号后,力 两义是否可达聚而不混";打这一发,无论赢输都
收束 SENSE-WALL,不在 力 上继续挖。任何需改本体器官 / tokenizer / CORPUS / 前站判据的问题,停下记未决。

## 15. 交付记录（正式运行完成，2026-06-25）

### 改动清单

- `weilan/lab/m6b_sense_wall_reachability_2.py`：只读探针。`PrimarySignalProfileV2`（role_rules 真句法角色 +
  distribution_profile 生态位 + 谓词-论元关系，零标签入口）+ `mutual_nearest(k=1)+development_median_gate` +
  LOO 四折 + cluster/family 双层指标 + 终止+披露 + 按 order 断点续跑（重用 ATTRIBUTION capture-once 与 R1 的
  metrics/LOO/exit）。profiles 全 700 句一次无监督 build（钉子1）。
- `weilan/lab/m6b_sense_wall_reachability_2_check.py`：9 颗变异牙，入 FAST（回归网 42/7/49）。

### 运行与验证

- scene gate 通过、provider 无 fallback、只读不建器官；`profile_source = frozen_unsupervised_corpus_profile`、
  `heldout_label_not_used = true`、`profile_equals_per_fold_dev = true`（钉子1 披露）。
- `exit = signal_insufficient_under_preregistered_primary_heldout`：四折全 `cluster_os 4 → family_os 4`、
  `mixed 0 → 0`、`folds_clean=0`，gate ≈ 0.857–0.859。报告 SHA-256
  `a5d49080f1df24c162983cd4494799b63b6350384576d735b5a09962bbeb9f55`（gitignored）。

### 变异输出

`m6b_sense_wall_reachability_2_check` 9 牙 PASS：V2 注入 label 不变、V2 非 R1 换皮（role 真为 `ROLE_TYPES`）、
谓词-论元 provenance、**cross-surface cache isolation**、similarity label-blind、family gate 预注册、family
双层指标 + LOO、order-invariance 必要、report 相位边界 + 终止 + 披露。

### 运行整流

runner 初版 `role_cache` 仅按 `sentence_index` 缓存，但 `_role_features` 是 surface-specific——同句含 力/流
时复用错 surface（污染并伪造 `mixed 0→1`）。reviewer / ChatGPT 复核捕获；已修 key 为
`(sentence_index, surface)` + 加 `cross_surface_cache_isolation` 牙；受污染 exit + checkpoint 作废，clean
重跑得 `mixed 0→0` 的真 C（verdict 不因 bug 改变，但污染版的 mixed 计数是伪造的）。

### 未决问题

- **char-degradation caveat（钉子2 top predicate-argument 审计揭出）**：结构信号在 char 级 CORPUS-3 上退化为
  噪声（top 关系指向标点/单字碎片 `modifies/type_of -> ，/通/和/量`，真句法角色稀疏）。故 exit C 的含义是
  "char 级分词把结构信号喂废"，**上游债锁定到分词**，非"结构原理上不行"、非给 append-only 定罪。
- §9 终止：R2 是最后一发，**M6B-SENSE-WALL 线终结，不开 R3/R4**。下一步（项目方裁，已非 SENSE-WALL）：上游
  分词 / 分段升级（修了既让结构信号变真、也能重做干净 OBSERVATION），或回 M6b 尺度大目标。

裁决归 DECISIONS、事实归 STATE、raw dump 归 `memory_store/.../raw`；本节只留策展摘要与证据指针。
