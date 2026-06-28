# M6B-CROSS-SURFACE-BUDGET-PRECHECK-0 设计（跨 surface 全局预算可行性预检）

状态：**考前申报草案（design draft，未冻结、未实现）**。本文是动工前的预注册；实现、运行、裁决均在冻结之后。
本轮不自行冻结或改 `PROJECT_CONTROL.json` 的 status 进入实现；项目方下令冻结后才进入实现。

归属：

```text
M6B-PERF-STABLE-BASE-1（completed）
→ M6B-SENSE-COLLAPSE-PILOT-1（concluded，未入回归网；探索性）：J1 证 collapse 非空 + 可选择性触发；
  J3(i) controlled-vector 显示 single-surface full 未清除 deflation、局部 surplus 未兑现（详 DECISIONS 2026-06-27）。
→ M6B-CROSS-SURFACE-BUDGET-PRECHECK-0（本站）：只预检——所选词级多义 surface 的真嵌入可分性 +
  是否存在“单一全局阈值困境”；不建机制、不出机制裁决。
→（由本站 dilemma_present 授权）M6B-CROSS-SURFACE-BUDGET-PILOT-1：全局预算 arena + 影子价 λ + 耦合探针
  （真正的 deflation 正刀；append-only 必须用同一全局阈值）。
```

性质：**靶心校准。** J3(i) 已砍掉一个弱幻想——“单 surface collapse + 2-means post-bind 就能自然打赢 append-only”。
但微澜真正的盈余不是“比 k-means 更会分两堆”，而是**全局受限生成**：所有 surface 的义项共享一个有限预算，一处细分、
他处付代价，系统按边际回报自动决定哪些词该细、哪些该粗。这在单 surface 里**结构上不存在**（Σq=1 只是归一化）。
本站是 B 的**便宜前置**：在投入建全局 arena 前，先证语料**配不配**测这个盈余。

证据指针：

- 前站结论与 J3(i) finding：`DECISIONS.md`（2026-06-27）、`specs/M6B_sense_collapse_pilot_1_design.md`（§5 J3）
- 上游表示债教训（嵌入混义 / char 级退化）：`DECISIONS.md`（2026-06-25/26）、SENSE-WALL 两站 spec
- ATTRIBUTION-0 的“单旋钮两端、无单一标量兼得聚而不混”：`STATE.md`、`specs/M6B_oversplit_attribution_0_design.md`
- provider 接缝与 fail-closed 写法：`weilan/language_ingress/embedding_provider.py`、`specs/M6B_scale_deathline_pilot_1_design.md` 草案 §6.0

## 1. 一句话目标

用**真 provider** 对一小组**词级、多义、粒度异质**的 surface 做 embedding 可分性预检，判定：(a) 每个 surface 的两义是否
真嵌入可分（排除 representation debt）；(b) 是否存在**“无单一全局阈值能同时分干净所有 surface”的粒度困境**——这是
跨 surface 全局预算 pilot（B）能显出 full 优势的**必要前提**。**不建 arena、不跑竞争/崩溃、不出机制裁决。**

## 2. 回答什么 / 不回答什么

回答（precheck 级）：

- 所选语料**够不够格**做 B：每 surface 两义可分性 + 全局阈值困境是否存在。

不回答（移交后站 / 不属本站）：

- full 是否胜 append-only（属 `M6B-CROSS-SURFACE-BUDGET-PILOT-1`）；
- 任何机制/崩溃/守恒裁决；single-surface J3 重测；改 post-bind。

## 3. 主测量（预注册，事前钉死）

lab-side sense 标签只作**预检审卷 oracle**，用于构造 within/cross pair 与计算 precheck 裁决；**不得进入任何机制信号、
embedding provider、arena、competition、collapse 或后续 pilot 的运行通路**（标签确实参与“预检裁决”，但永不参与机制）。

**边界尺（裁决主信号；均值仅作 diagnostics，不作裁决）。** 对每个 surface s：

```text
within_low_s  = 同义 occurrence 对 cosine 的低分位（草案 q10；样本极小时用 min）
cross_high_s  = 异义 occurrence 对 cosine 的高分位（草案 q90；样本极小时用 max）
local_gap_s   = within_low_s - cross_high_s
sep_tol       = 预注册数值容差（草案 0.02）

surface s 局部可分  ⟺  within_low_s > cross_high_s + sep_tol

全局阈值区间：
  global_lower = max_s(cross_high_s)
  global_upper = min_s(within_low_s)
  单一全局 T 可行    ⟺  global_lower + sep_tol < global_upper
  无单一全局 T 困境  ⟺  每 surface 局部可分，且 global_lower + sep_tol ≥ global_upper

均值 within_s / cross_s 仍记录，但只作 diagnostics，绝不作裁决主信号
  （防“均值看着可分、边界其实糊掉”骗过门卫）。
```

同时记录每 surface 的 within/cross 全分布与分位、occurrence 计数、provider 身份/缓存命中、corpus/标签 hash。

## 4. 退出码（预注册，互斥，事前钉死）

判定顺序钉死，确保互斥：

```text
0. provider fallback / load fail / model identity 缺失                            → blocked_engineering
1. 任一 surface within_low_s ≤ cross_high_s + sep_tol                             → representation_debt
   （边界尺下嵌入分不开该义，机制无从测，停；不冒充、不硬测）
2. global_lower + sep_tol < global_upper（单一全局 T 可行，通吃所有 surface）      → no_granularity_dilemma
   （语料太易，append-only 单阈值足够，B 显不出 full 优势；需换更异质/更难 surface）
3. 每 surface 局部可分（within_low_s > cross_high_s + sep_tol）
   且 global_lower + sep_tol ≥ global_upper                                       → dilemma_present_authorize_pilot
   （B 前提成立：每义边界可分、但无单一全局阈值；授权建 CROSS-SURFACE-BUDGET-PILOT-1）
   其中 global_lower = max_s(cross_high_s)，global_upper = min_s(within_low_s)
```

```text
dilemma_present_authorize_pilot   语料够格：交付记录显式授权下一站建全局预算 arena + λ + 耦合探针。
no_granularity_dilemma            语料太易：单一全局阈值即可，B 无判别力；换 surface 重检，不授权。
representation_debt               嵌入分不开某义：机制层无从测；移交上游表示，不在本语料硬测机制。
blocked_engineering               provider fallback / 加载失败 / IO；修后重跑，不读取结论。
```

## 5. 杀死测试（mutation；每检查须演示会失败）

```text
- 喂“单一 T 可分所有”的合成 fixture → 必判 no_granularity_dilemma（不许误授权 B）。
- 喂含 within_low_s ≤ cross_high_s 的 fixture（边界糊）→ 必判 representation_debt（不许硬测）。
- 喂一个“均值可分但 q10/q90 边界交错”的 fixture → 仍必判 representation_debt（证明裁决走边界尺、不被均值骗）。
- 喂真困境 fixture（每义可分、无单一全局 T）→ 必判 dilemma_present_authorize_pilot。
- provider 进入 hash_fallback 仍出裁决 → provider-fail-closed check 必红。
- 把 representation_debt 读成 dilemma（硬测机制）→ debt-honesty check 必红。
- 把 no_granularity_dilemma 读成 authorize（在太易语料上授权 B）→ dilemma-required check 必红。
- lab sense 标签进入 embedding / arena / competition / collapse / 后续 pilot 任一机制通路 → label-isolation check 必红
  （标签可入 within/cross 配对与 precheck 裁决，不可入机制）。
- 建 arena / 调 kernel / 跑竞争或崩溃（越本站 precheck-only 范围）→ scope-creep check 必红。
```

## 6. 语料（预注册要求；精确选定留至冻结）

```text
要求：
  - 词级、干净分词、真多义、且粒度异质（≥3 surface，含 tight 与 diffuse 两类，才可能制造全局阈值困境）；
  - 每 surface 每义 ≥ K_min（草案 6）条真句 occurrence（非模板复制）；lab sense 标签只审卷；
  - 优先多字词（最干净）；单字/绑定语素（力/流，char 级）是 representation_debt 高危，作压力测试候选、由 PRECHECK 裁，不靠直觉预排除。
候选池（预注册；最终不凭直觉取舍，由 PRECHECK 自己裁——太易→no_granularity_dilemma，太脏→representation_debt，唯边界真交错才开 B）：
  - 易分：苹果（水果/公司）、小米（粮食/手机）；
  - 中难：资本（资金/社会权力·生产关系）、市场（交易场所/需求环境）；
  - 偏风险但有价值：银行（金融机构/河岸；英文 bank 更干净）、流（液体流动/数据流，单字高危，正好压测 representation_debt）。
provider fail-closed：provider_kind 须精确为 st:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2；
  hash_fallback / 加载失败 / model identity 缺失 → blocked_engineering；沿用 SCALE 草案 §6.0 写法。
去重前后数量 / hash / 样本 + 每 surface within/cross 入 manifest，冻结由正式 runner 重算。
```

## 7. 零器官改动 + 隔离纪律

- 只读 embedding + cosine 统计；**不建 arena、不调 kernel、不跑竞争/崩溃、不写主链**；
- corpus 走 PERF-STABLE-BASE-1 只读 staging 契约；lab sense 标签只审卷不入信号；
- 本站不产生机制裁决，只产 corpus-适配性裁决。

## 8. 实现入口与边界（本申报不实现）

拟新增（冻结后实现）：

```text
weilan/lab/m6b_cross_surface_budget_precheck_0.py        （separability + global-threshold-feasibility 分析、
                                                          退出码裁决、manifest+hash；provider fail-closed）
weilan/lab/m6b_cross_surface_budget_precheck_0_check.py   （§5 全部 mutation 牙；tiny 合成 fixture 真坏路；入 FAST）
specs/M6B_cross_surface_budget_precheck_0_design.md       （本文；冻结后补交付记录四节）
```

精确语料、sep_tol、K_min 于冻结写死并入 manifest。

## 9. 考前申报状态

```text
precheck_only_no_mechanism_verdict
primary = embedding_separability + global_threshold_feasibility（边界尺：within_low(q10)/cross_high(q90) +
          global_lower=max(cross_high) vs global_upper=min(within_low)；均值仅 diagnostics）
labels = precheck oracle only（入 within/cross 配对与裁决；不入任何机制通路）
exits = {representation_debt, no_granularity_dilemma, dilemma_present_authorize_pilot, blocked_engineering}
authorizes_B_only_if = dilemma_present
corpus = word_level_multi_surface_polysemy, granularity_heterogeneous, labels_audit_only
provider_fail_closed
zero_organ_change
```

## 交付记录（v0 实现 + 实跑；station in_progress，待 fork 决定 v1 / 落网）

### 改动清单
- `corpus/m6b_cross_surface_budget_precheck_0_fixture_v0.jsonl`：6 surface × 2 义 × 6 句 = 72 条 synthetic_natural_fixture
  （苹果/小米/资本/市场/流/bank）。
- `weilan/lab/m6b_cross_surface_budget_precheck_0.py`：边界尺（q10 within / q90 cross，小样本 min/max 回退）+ 全局阈值
  可行性 + 三出口裁决 + provider fail-closed + manifest/hash。
- `weilan/lab/m6b_cross_surface_budget_precheck_0_check.py`：6 齿（三裁决 + 边界不被均值骗 + provider gate + label
  isolation），standalone 通过；**暂未入 run_all（等 fork）**。

### run_all 尾部
check standalone：`python -m weilan.lab.m6b_cross_surface_budget_precheck_0_check` → RESULT: PASS（6 齿）。
未入回归网（维持 43/7/50）。

### 变异输出（real provider 实跑 v0）
provider=`st:…paraphrase-multilingual-MiniLM-L12-v2`。**VERDICT = representation_debt。** per-surface
（within_low(q10) / cross_high(q90) / sep）：苹果 0.429/0.402 ✓；bank 0.190/0.135 ✓；小米 0.279/0.298 ✗；
资本 0.295/0.493 ✗；市场 0.144/0.363 ✗；流 0.147/0.214 ✗。global_lower(max cross_high)=0.493 >
global_upper(min within_low)=0.145。**边界尺关键命中**：小米（mean 0.403/0.170）、资本（0.471/0.364）均值看着可分、
q10/q90 边界交错 → 判 not separable；均值尺会误放行。manifest：
`memory_store/m6b_cross_surface_budget_precheck_0/precheck_manifest.json`（gitignored，可重放重建）。

### 未决问题（fork）
v0 verdict=representation_debt：句级 MiniLM 嵌入对 4/6 多义 surface 边界分不开（within-sense 句向量方差太大）。
B 在此 fixture/sensor 上**无从干净测**。

**v0 的诚实 caveat（收敛时补）**：本 verdict 的门用**嵌入 cosine 单独**判，但 kernel 实际竞争用 **blended（嵌入 +
symbolic 上下文 jaccard）**。门比 kernel 自己的尺子钝 → v0 **可能低估可分性**；故 v0 是"偏钝尺子的初筛"，**不是 kernel
的终判**。fair-gate v1（blended，+可选 surface 上下文窗口而非整句）是下一章节把"债是可修噪声 vs 深层混义"判清的
决定性一刀。出路（用户裁）：
- (a) 接受 representation_debt——句级嵌入对细多义有债，B 路线在此 sensor 受阻；
- (b) 表示升级：PRECHECK v1 改 surface 上下文窗口嵌入（而非整句），看能否去掉 topic 方差噪声、令 4/6 分开；仍 sensor-only；
- (c) 策展：每义更多/更干净句，或只取边界可分 surface（但伤“粒度异质”目的）。
