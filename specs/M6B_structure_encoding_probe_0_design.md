# M6B-STRUCTURE-ENCODING-PROBE-0 设计（原生关系编码底料 + 三档谱 N 曲线诊断）

状态：**设计已冻结、实现与正式运行已完成（2026-06-27）**。rev1 核验修订后由项目方授权开工；本站已按冻结参数完成
original + seed 17/43 三顺序、1M→16M token 正式诊断并收口，详文末交付记录。

归属：

```text
M6B-CROSS-SURFACE-BUDGET-PRECHECK-0（completed，v0 verdict=representation_debt：句级 MiniLM 对 4/6 多义边界分不开）
→ 章转向（2026-06-27，三方交叉讨论收敛）：靶心从“修嵌入”改为“用微澜自己的关系结构替嵌入”。
→ M6B-STRUCTURE-ENCODING-PROBE-0（本站）：只造**底料**（occurrence + 上下文签名 + 倒排索引的轻量稀疏编码）
  并做**三档谱 × N 曲线诊断**——用背景-N 共现统计回灌固定 probe occurrence，刻画 structure-only 可分性随暴露量 N 的
  **趋势**，是否追平或超过 blended pairwise baseline（成对混合基线）。
  **不建 WIR、不建 kernel/arena、不定 λ、不挑粒度、不出退场裁决。**
→（由本站 structure_signal_growing / converging_to_blended / exceeds_blended 且跨 surface 硬门通过后授权）
  M6B-GLOBAL-BUDGET-GRANULARITY-PILOT-1：
  kernel/λ 接管粒度 + 提议-确认退场 + 必带 J3 式 deflation gate。
```

性质：**诊断站（characterize-only）。** 本线最重的判断已经立住——表示债是反复撞的墙（R1 嵌入混义 / R2 字级退化 /
PRECHECK-0 v0 句级边界交错），而三次墙都在**让权重（MiniLM）扛了结构该做的语义活**。最忠于创世原则（“以结构而非
权重承载经验……嵌入只作感觉器官，永不替它思考”）的方向是**从分布式结构（共现 / 上下文统计）判可分性，把嵌入降格成
有界提示**。本站不解决这件事，只**测量它是否可能**：structure-only 的可分性随真实语料暴露量 N 增长时，能不能追平
或超过现有 blended 公式族的 pairwise baseline。它**不是** kernel 实战尺，也不等同于 `online_type` 的 centroid-to-cluster
（质心到簇）赋值路径。这是嵌入退场的**便宜前置诊断**——投入建全局预算 arena 之前，先证“结构里到底有没有
够分义的信号、它随 N 是涨是死”。

证据指针：

- 前站结论与 fork：`DECISIONS.md`（2026-06-27）、`specs/M6B_cross_surface_budget_precheck_0_design.md`（交付记录）
- 表示债结构性两难（嵌入分开则 kernel 冗余 / 没分开则 kernel 无力）：`DECISIONS.md`（2026-06-25/26/27）、SENSE-WALL 两站 spec
- 章转向七要点（含⑤退场扳机可测、⑥原生编码=可审计稀疏关系图、⑦干净退场=提议-确认-衰减）：`DECISIONS.md`（2026-06-27 末条）
- 三档谱的既有刻度来源：embedding-only=`weilan/language_ingress/embedding_provider.py` cosine；
  blended pairwise variant（成对混合变体）=`weilan/memory/type_clusters.py` 的 `occurrence_similarity`
  （复用 `W_EMBEDDING=0.7`/`W_SYMBOLIC=0.3` + `_jaccard`，**不冒充** `online_type._blended` 的 centroid-to-cluster 路径）；
  structure-only 沿 `weilan/language_ingress/symbolic_field_match.py` 的透明关系重叠家族，新增背景-N 稀疏二阶关系编码
- WIR 现有 API（本站**不**采用，仅核实其存在以免日后误造）：`weilan/wir/{object,relation,verifier}.py`

## 1. 一句话目标

造一份**轻量、可审计、零 WIR 的原生关系编码底料**（occurrence 账本 + 透明上下文签名 + 背景-N 倒排共现统计 + 稀疏二阶
关系图），在**递增真实语料暴露量 N** 上，对一小组**已知多义 surface** 测三档尺子的 rank-based AUC（基于排序的曲线下面积）
可分性曲线，判定 structure-only 的可分性随 N 是 **growing / converging-to-blended / exceeds-blended /
plateaued-below / flat-dead / exposure-insufficient** 中的哪一种**趋势**。**只刻画几个预注册粒度，绝不挑粒度；不建
kernel/arena、不定 λ、不出退场
裁决。**

## 2. 回答什么 / 不回答什么

回答（诊断级，趋势不是点）：

- structure-only 里**有没有**够分义的信号；它随 N **是涨是死**；涨的话朝 blended **收没收敛**（= 嵌入退场扳机的
  静态半边是否可能成立）。
- 几个**预注册**结构粒度各自的曲线长什么样（刻画，供下一站 λ 取材）。

不回答（移交后站 / 不属本站）：

- 该用哪个粒度（**挑粒度是 λ 的活**，PROBE 挑就是偷做 deflation）；
- full（λ+collapse）是否胜 append-only（属 PILOT 的 deflation gate）；
- 嵌入到底**该不该**退场、何时退（PROBE 只给曲线，退场是 PILOT 用提议-确认-衰减挣的）；
- 任何 kernel / 守恒 / 崩溃 / 全局预算裁决。

## 3. 三档谱（预注册，事前钉死；同一 probe、同一排序度量，不把不同原始分数硬相减）

T1/T2 是固定 probe 上的**水平基线**，只计算一次；它们不随背景 N 或 T3 粒度 g 变化。T3 才读取背景前缀 `B_N`，按 g
生成 N-dependent（随 N 变化）的稀疏表示。报告可为对齐而在每个 N 重复 T1/T2 值，但不得伪称其自身形成 N 曲线：

```text
T1 embedding-only   sim = cosine(provider_emb(a), provider_emb(b))                    （= PRECHECK-0 v0 的尺子）
T2 blended-pairwise sim = W_EMBEDDING*max(0,cos) + W_SYMBOLIC*jaccard(ctx_a, ctx_b)
                    （= type_clusters.occurrence_similarity 公式；复用 W_EMBEDDING/W_SYMBOLIC/_jaccard，常量不改；
                     非 online_type centroid-to-cluster，非 kernel 实战尺）
T3 structure-only   sim = weighted_jaccard(encode_probe(a,index_N,g), encode_probe(b,index_N,g))
                    （背景-N 稀疏关系重叠；零嵌入；本站新增的候选传感器）
```

**T2 是 fair-gate v1 的 pairwise 版本。** 它回答“PRECHECK-0 的债是否被纯 cosine 尺子高估”，但不回答 online assignment
（在线赋值）或 kernel 的实际行为。**T3 是本线真正要立的命题**：结构能不能独立扛起分义。三档同台只在统一的 AUC 排序
刻度上比较；**原始 cosine / blended / weighted-Jaccard 的 GAP 不跨尺相减**。

**T3 的结构特征只许来自透明、label-free 的来源**（左右邻接 / 窗口共现 / 来源 / 位置 / 复现邻域；抽象 role 只能由
`role_rules` 产生的 role candidate（角色候选）多重集投影，**不选赢家**，不可称“真句法角色”，不可塞人工 / LLM / sense
语义标签）。沿用 `symbolic_field_match` 的特征族口径
（context / offset / adjacency / span），不引入嵌入、不引入解析器语义标签。

### 3.1 背景-N 回灌闭环（本轮核验后新增的硬契约）

固定 probe occurrence `o` 不会因 N 自行变化；因此本站显式定义：

```text
index_N = build_background_index(B_N)
encode_probe(o, index_N, g) -> sparse_map[relation_key, nonnegative_weight]
sim_T3(a,b,N,g) = sum_k min(v_a[k],v_b[k]) / sum_k max(v_a[k],v_b[k])
```

`build_background_index` 只读背景前缀的 token observation（token 观察），按关系通道 `h` 维护可审计计数：背景单位数 `U_N`、
token 文档频次 `df_N(y)`、锚点次数、`count_N(x,h,y)`、通道总事件数。对背景锚点 `x` 到二阶邻居 `y` 的边权固定为：

```text
PPMI_N(x,h,y) = max(0, log(count_N(x,h,y) * events_N(h)
                            / (count_anchor_N(x,h) * count_target_N(h,y))))
reliability_N = count_N(x,h,y) / (count_N(x,h,y) + support_k)
IDF_N(y)      = log((1 + U_N) / (1 + df_N(y)))
assoc_N(x,h,y)= PPMI_N * reliability_N * IDF_N
```

零计数边不写入；冻结值为 `support_k=3`、`min_edge_support=2`、每锚点最多 32 个邻居，按
`(-weight, channel, target)` 排序确定 ties（并列）。每个 probe occurrence
先从自身显式 tokens 取得局部锚点，再把每个锚点经 `assoc_N` 扩成二阶关系键；同一 relation key 的权重相加。直接局部键与
二阶键分通道保存并分别 L1 归一化；有二阶边时 direct/expanded mass（直接/扩展质量）=`0.25/0.75`，无二阶边时 direct=1.0，
防直接键或高频锚点吞没其余信号。

**禁止坏路：**不得把某 surface 在 `B_N` 的全局统一签名复制给该 surface 的所有 probe occurrence；那会令同 surface 的各义
表示相同。背景只能通过每个 occurrence 自己的局部锚点/role candidate 多重集回灌。`encode_probe` 的生产签名不得接收
`sense`；oracle label（审卷标签）在编码完成后才进入 within/cross 配对。

## 4. 粒度轴（预注册数档；**只刻画、绝不挑选**）

T3 的“结构特征到底取多细”是粒度轴。冻结三档，**每档都跑、都报曲线，本站不选赢家**：

```text
g1 adjacency-expanded       以紧邻左右 token 为局部锚点，经 index_N 扩成二阶邻居（最粗，冷启动最快但最易混）
g2 + windowed-expanded      g1 + 半径 r=±3 窗口内带 offset 的锚点扩展
g3 + role-candidate-typed   g2 + role_rules 所有涉及目标 occurrence 的非 unknown role candidate 多重集；
                            role_type/direction 作关系通道、partner term 作锚点，保留 multiplicity/prior，绝不竞争选赢家
```

`unknown_or_defer` 是 floor sentinel（保底哨兵）而非关系，g3 明确不编码；其余候选全部保留，不按结果择优。role profile
只允许由 `LabelFreeProfiles(values, provenance_fields=("tokens",))` 进入 `generate_role_candidates`；裸 mapping 或 provenance
含 `sense/label` 均 fail-closed。若目标 occurrence 没有非 unknown 候选，g3 退化为 g2 并显式记
`role_candidate_count=0`，不得伪造角色。现有 `generate_role_candidates` 只接收 text 并在内部 tokenize；lab 调用时必须传
`" ".join(tokens)`，利用既有 whitespace observation（空格分词观察）路径精确保留 fixture tokens，不修改 `role_rules`。

“涉及目标 occurrence”冻结为 `unique_target_token_and_source_or_target_term_equality_v1`：fixture 先强制 surface 在 tokens 中
恰出现一次，随后仅保留 `candidate.source_term == surface` 或 `candidate.target_term == surface` 的非 unknown 候选；由于 surface
唯一，该 term 必落在 `target_token_index`。surface 重复时 fail-closed，不作猜测。规则名写入 manifest。

粒度轴是“搬了家的过拆/过合两难”（粗则混 / 细则冷启动饿死），它**正是下一站 λ 要定的东西**。本站**只把每档的 N 曲线
画出来**交给 PILOT 取材；任何“g2 最好、只报 g2”式收敛即越界（见 §6 granularity-no-select 牙）。

## 5. 主测量（预注册，事前钉死）

### 5.1 可分性度量 — AUC 主尺 + PRECHECK 边界诊断

lab-side sense 标签**只作审卷 oracle**，用于在 probe 集上构造 within/cross 配对、计算可分性；**永不进入编码 / 任一相似度
尺子 / 倒排索引 / 任何机制信号**（标签参与“度量裁决”，不参与“编码与相似度”）。

不同尺子的原始分数/GAP 不在同一测量尺度，故主裁决改用 rank-based AUC：

```text
对每个 surface s、尺子 T、粒度 g、暴露量 N：
  W_s = 同义 occurrence pair 的 similarity 列表
  C_s = 异义 occurrence pair 的 similarity 列表
  AUC_s(T,g,N) = [sum_{w in W_s, c in C_s} I(w>c) + 0.5*I(w=c)] / (|W_s|*|C_s|)
  # 0.5 = 随机排序；1.0 = 每个同义 pair 都排在每个异义 pair 之前

  auc_separable_s ⟺ occurrence-level sense-stratified bootstrap 的 AUC 5% 下界 >= auc_gate=0.75
  AUC_MED(T,g,N) = surface 级 AUC_s 的 median
  separable_fraction(T,g,N) = auc_separable surface 数 / 全部预注册 surface 数
```

bootstrap 冻结 128 次；重复抽到同一 ref 时不把 self-pair 当新证据。`AUC_MED` 描述总体形状，**不得单独授权**。跨-surface
授权硬门为：最大 N 时
`separable_fraction >= 2/3`（当前 6 surface 即至少 4/6），且每个通过 surface 自身满足 §5.2 暴露/支持门。未过硬门时，
即使 median 很高也不授权 PILOT。

PRECHECK-0 的 `within_low(q10) / cross_high(q90) / local_gap` 全量保留为 cross-station diagnostic（跨站诊断）与坏路报警；
均值也只作 diagnostics。它们均不参与 T2/T3 跨尺 delta，不再承担本站主裁决。

### 5.2 N 轴（暴露量）— 解“N 曲线要规模、可分性要标签”的语料矛盾

矛盾解法（预注册）：**小标签 probe 集作可分性 oracle，无标签真实背景切片作 N 轴**。N = 背景前缀的**累计 token
occurrence 数**；每到一个预注册 N 检查点，用 `index_N` 重新编码固定 probe 并重测 §5.1。规模来自无标签背景，可分性来自
小标签 probe，两不污染。

```text
N 检查点（累计 token occurrence）：N ∈ {1M, 2M, 4M, 8M, 16M}
probe 集：沿用 PRECHECK-0 的 苹果/小米/资本/市场/流/bank，每义 K_min=6 真句，
          全程固定不随 N 变；只用于 within/cross 配对，绝不进背景编码统计的标签通路。
```

全局 N 不冒充每个 surface 的真实暴露。每个检查点必须同时记录：

```text
n_surface(s,N)       = B_N 中 surface s 的 occurrence 数
anchor_support(o,g,N)= encode_probe 使用的局部锚点中，在 index_N 获得至少 min_edge_support 的比例/计数
```

冻结 `min_surface_exposure=6`、`min_anchor_support=0.50`；任一 surface 未过门时，该 surface 只报
`surface_exposure_insufficient`，不得计入“通过”分子，也不得用总体 N 掩盖。

**顺序纪律：**单一 corpus prefix（语料前缀）会把 N 与来源/领域顺序混淆。正式运行用同一去重背景集生成 original order
（原序）及 seed 17/43 两个 deterministic affine permutations（确定性仿射排列）；各顺序均使用嵌套前缀。趋势用跨顺序
median 曲线，并以 occurrence-level stratified bootstrap
（按 surface/sense 分层的 occurrence 级自助法）给 AUC 区间；不得把高度 order-sensitive（顺序敏感）的曲线叫作趋势。

### 5.3 趋势分类（裁决；趋势不是点 — 单点会在冷启动误杀）

以同尺度的
`delta_auc(g,N) = AUC_MED(T2_blended_pairwise) − AUC_MED(T3_structure,g,N)` 为带符号缺口，结合每-surface AUC、
`separable_fraction`、跨顺序区间裁决。按粒度逐档报，本站不跨档挑赢家：

```text
flat_dead                 所有合格 N 的 AUC_MED(T3) 未越过随机+margin，跨顺序 slope 无正证据。
converging_to_blended     末段 m=2 个 N 点均 |delta_auc| ≤ conv_tol=0.03，末段 slope 已稳定。
exceeds_blended           末段 m=2 个 N 点均 delta_auc < -0.03，且末段稳定；结构尺明确超过 T2 pairwise baseline。
structure_signal_growing  AUC_MED(T3) 随 log2(N) 的稳健 slope 为正、delta_auc 下降，末段 delta_auc > conv_tol；仍需更大 N。
plateaued_below_blended   末段 |slope| ≤ plateau_tol，而 delta_auc > conv_tol；结构有信号但封顶在 T2 下方。
exposure_insufficient     N 点/probe 样本/surface 暴露/anchor 支持/跨顺序一致性任一不足，或区间无法建立方向；不读趋势。
```

`slope` 用 Theil-Sen robust slope（Theil-Sen 稳健斜率）在 `log2(N)` 轴上计算；`slope_tol=0.01`、`plateau_tol=0.01`、
末段 `m=2`。三顺序中至少 75% 对 slope 是否 `> slope_tol` 同侧才算 order-consistent；不要求每个相邻点严格单调。

裁决优先序（互斥，事前钉死）：

```text
0. provider fallback / load fail / model identity 缺失 / 背景 iterator/hash/IO 失败   → blocked_engineering
1. N 点/probe/surface 暴露/anchor 支持/跨顺序一致性不足                               → exposure_insufficient
2. 所有合格 N 的 AUC_MED(T3) ≤ 0.5+auc_margin 且 slope 无正证据                      → flat_dead
3. 末段 m 点 delta_auc < -conv_tol，末段稳定                                           → exceeds_blended
4. 末段 m 点 |delta_auc| ≤ conv_tol，末段稳定                                          → converging_to_blended
5. |末段 slope| ≤ plateau_tol 且末段 delta_auc > conv_tol                              → plateaued_below_blended
6. slope > slope_tol、delta_auc 下降、末段 delta_auc > conv_tol                        → structure_signal_growing
7. 曲线不满足以上任一可识别形状                                                       → exposure_insufficient
```

裁决**逐粒度档独立给出**；本站不输出“哪个粒度赢”，不输出“嵌入该退”，不输出任何 kernel 裁决。

### 5.4 诚实 caveat（裁决随行，写进交付记录）

- **converging_to_blended / exceeds_blended 都是必要非充分**：它们只证“结构在 rank-based AUC 上匹配/超过 T2 pairwise
  baseline”，**不证 online assignment 等价、不证 kernel/λ 加值、不证 collapse
  有用**——那是 PILOT 的 deflation gate（full vs append-only）要挣的。PROBE 标记收敛≠授权退场。
- **追平的是 blended-pairwise 不是 embedding-only**：它只表明结构在本站审卷尺度上吸收了该 blended 公式的排序贡献；
  不得写成“追平 kernel 实战”。
- **永不交汇 = 创世命题承压**：若跨足够大 N 仍 flat_dead / plateaued_below，则“结构能独立承载语义”在此语料/特征族上
  未兑现，须如实入账，不得粉饰为“N 还不够”（exposure_insufficient 有预注册的客观闸，不许当万能借口）。

## 6. 杀死测试（mutation；每检查须演示会失败）

```text
- N 回灌闭环：喂会反复强化已知二阶邻域的无标签背景前缀，固定 probe 的 encode hash/AUC 必随 N 发生预期变化；
  删除 index_N 回灌或只建不用倒排索引 → n-axis-live 牙必红。
- 喂只含无关 token 的增量背景，probe 编码不得凭 N 总量无故改善；否则 irrelevant-background 牙必红。
- 把同 surface 全局签名复制给所有 probe occurrence → per-occurrence-identity 牙必红。
- probe fixture 的每条 `tokens[target_token_index]` 必须等于 surface；删去/拆开 小米、资本、市场、bank 任一目标 →
  target-token-contract 牙必红；不得回退改 `lexicon_zh`。
- 喂结构特征纯噪声（随机化 context 签名）的合成 fixture → 必判 flat_dead（不许误报 growing）。
- 喂 AUC(T3) 随 N 升至 T2 且末段稳定的 fixture → 必判 converging_to_blended。
- 喂 AUC(T3) 稳定超过 T2 的 fixture → 必判 exceeds_blended，不许因 |delta| 回大误报 growing。
- 喂 AUC(T3) 先升后平、卡在 T2 之下的 fixture → 必判 plateaued_below_blended。
- 喂只有 2 个 N 点 / probe 样本过薄的 fixture → 必判 exposure_insufficient（冷启动闸：不许把 2 点当趋势）。
- 喂“某单一 N 快照看着收敛、但整条曲线仍在动”的 fixture → 必不出点裁决；trend-not-point 牙必红。
- 构造相同背景集的两种强顺序偏置；若只靠单一顺序即可出趋势、或 order-sensitive 未降级 exposure_insufficient →
  order-confound 牙必红。
- 全局 N 很大但某 surface 的 n_surface/anchor_support 不足 → 该 surface 必报 surface_exposure_insufficient。
- 让分析器只报表现最好的那个粒度档（丢弃其余预注册档）→ granularity-no-select 牙必红（必须每档都报曲线）。
- 令 median AUC 很高但 separable_fraction < 2/3 → 必不得授权 PILOT；cross-surface-hard-gate 牙必红。
- 对 T2/T3 原始 GAP 直接相减，或让任一原始分数单调缩放改变跨尺裁决 → rank-scale-isolation 牙必红。
- 用均值尺掩盖 q10/q90 交错 → boundary diagnostic 牙必红（延用 PRECHECK-0，但不参与跨尺 delta）。
- lab sense 标签进入编码 / 任一相似度尺子 / 倒排索引 / 背景统计（越出 within/cross 配对与度量裁决）→ label-isolation 牙必红。
- `generate_role_candidates` 收到裸 profiles mapping，或 `LabelFreeProfiles.provenance_fields` 出现 `sense/label` →
  profile-label-isolation 牙必红；只许精确 `("tokens",)`。
- g3 丢弃某个非 unknown role candidate、选赢家，或把 unknown floor 当真关系 → role-candidate-multiset 牙必红。
- 候选的 source_term/target_term 不等于唯一 target token 却进入 g3，或 surface 在 tokens 重复仍猜 target →
  target-candidate-alignment 牙必红。
- staged source hash 不符、格式不支持、iterator 只读不到完整 N 仍出裁决 → staged-source-iterator 牙必红。
- provider 进入 hash_fallback 仍出裁决 → provider-fail-closed 牙必红。
- 建 WIR object/relation / 建 kernel/arena / 定 λ / 跑竞争或崩溃 / 输出退场或粒度选择裁决（越本站 characterize-only 范围）
  → scope-creep 牙必红。
```

## 7. 语料（预注册要求；精确选定留至冻结）

```text
probe 集（可分性 oracle，小、固定、有标签，只审卷）：
  - 草案沿用 PRECHECK-0 的 6 surface（苹果/小米/资本/市场/流/bank），每义 ≥ K_min=6 真句 occurrence；
  - 新 fixture 每行显式保存 `text / tokens / surface / target_token_index / sense / ref`。T1/T2 读原始 text；T3 只读
    `tokens/surface/target_token_index/ref`，且在进入编码器前剥离 sense。机器门强制 `tokens[target_token_index] == surface`；
  - T2 由上述字段构造临时 `TypeOccurrence`：`sentence_text=text`，`context_tokens` 为剔除 target_token_index 与 marker 后的
    其余 tokens，再原样调用 `type_clusters.occurrence_similarity`；不经 `collect_surface_occurrences` 重新分词；
  - `tokens` 是 lab 侧预分词 observation（观察），不要求 `in_lexicon=True`，但须完整、确定、可 hash 重放；不得只在目标词两侧
    加空格后把左右整段当巨型 token。不得修改 `lexicon_zh`，避免涟漪既有零样本/分词测量；
  - 目标跨度绑定只含 surface identity/position，不含 sense；单字/绑定语素（流）继续作高危压测点，由曲线说话。
背景集（N 轴，大、递增、无标签，只喂结构编码统计）：
  - PERF-STABLE-BASE-1 staging 仍只负责 manifest/inventory/sample preview，**不冒充完整数据流**；
  - 本站在 `weilan/lab/m6b_structure_encoding_probe_0.py` 内实现 lab-only readonly source iterator（实验侧只读源迭代器）：
    以 staging manifest 的 source path/format/native_unit/sha256 为唯一入口，先逐源复核 hash，再按冻结选中的真实 source 格式
    顺序解码全部单位并产出 `(source_ref, unit_index, text_or_tokens)`；不落 scheduler records、不调用 tokenizer/working-frame/
    online_type/kernel、不写源文件。仅为所选 corpus 冻结一个 decoder；未知格式 fail-closed 为 blocked_engineering；
  - 冻结 source=`corpus/external/zho_news_2007-2009_1M-sentences.txt`，decoder=`leipzig_id_tab_space_tokens_v1`，
    1,000,000 个预分词中文新闻句；以 source SHA-256 fail-closed；
  - 真实语料切片，几何递增；与 probe 集**去重隔离**（背景含 probe surface 出现是允许的——那正是结构信号来源——但
    背景**永不携带 probe 的 sense 标签**进入任何统计）。
provider fail-closed：provider_kind 须精确为 st:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2；
  hash_fallback / 加载失败 / model identity 缺失 → blocked_engineering（沿用 PRECHECK-0 / SCALE 草案 §6.0 写法）。
去重前后数量 / source hash / 顺序 seed / 样本 + 每 (T,g,N,order) 的 AUC/within/cross、边界 diagnostics、n_surface、
anchor_support 全分布入 manifest，冻结由正式 runner 重算。
冻结参数均由 runner constants 写入 manifest：N、AUC/CI、趋势阈值、窗口、支持门、bootstrap、顺序与三粒度定义不得实跑后改写。
```

## 8. 零器官改动 + 隔离纪律

- 编码底料是 **lab 侧轻量稀疏 dict + 倒排索引**，**不上 WIR、不写 weilan/ 主链、不调 kernel**（WIR 在沉淀/预算站才
  挣到位——结构喂 kernel、须守恒/可审/留血统时；本站只诊断，形式不提前长出，遵宪法第 2 条）；
- T1/T2 **复用既有器官常量/函数**（provider cosine、`type_clusters.occurrence_similarity` 的
  `W_EMBEDDING/W_SYMBOLIC/_jaccard`），只读、不改常量；T3 是透明 sparse weighted Jaccard（稀疏加权 Jaccard）候选，
  沿 `symbolic_field_match` 的关系重叠家法但不冒充原函数等价；
- corpus 以 PERF-STABLE-BASE-1 staging manifest 为只读权威，完整 N 流由本站 lab-only iterator 消费源文件；不生成
  scheduler records；lab sense 标签只审卷不入信号；
- 本站只产**编码可分性诊断**（曲线 + 趋势裁决），不产机制裁决、不产粒度选择、不产退场决定。

## 9. 实现入口与边界（本申报不实现）

拟新增（冻结后实现）：

```text
weilan/lab/m6b_structure_encoding_probe_0.py        （lab-only source iterator + 背景-N PPMI/IDF 倒排统计；
                                                      per-occurrence 二阶稀疏编码；T1/T2 固定基线 + T3 粒度×N；
                                                      AUC/暴露/顺序稳健趋势分类；manifest+hash；provider fail-closed；
                                                      零 WIR / 零 kernel）
weilan/lab/m6b_structure_encoding_probe_0_check.py    （§6 全部 mutation 牙；tiny 合成 fixture 真坏路；
                                                      standalone，按现行分层规则**暂不入 run_all**，待 fork 决定落网）
corpus/m6b_structure_encoding_probe_0_probe_set.jsonl  （显式 tokens + target_token_index 的 probe oracle；
                                                        沿用/扩 PRECHECK-0 6 surface，sense 只审卷）
specs/M6B_structure_encoding_probe_0_design.md         （本文；冻结后补交付记录四节）
```

落网纪律：依 2026-06-27 分层裁定，**实验/站验证 suite 结题即下架、findings 留 DECISIONS**；本站 check 默认 standalone，
是否、何时入本体-regression 由 fork 时项目方裁（与 PRECHECK-0 / SENSE-COLLAPSE 同例）。

## 10. 冻结契约与交付状态

```text
characterize_only_no_mechanism_no_granularity_selection_no_retirement_verdict
primary = rank-based AUC structure_only separability TREND vs blended-pairwise baseline over N
          （delta_auc=AUC_MED_blended_pairwise − AUC_MED_structure；原始 GAP 禁止跨尺相减；q10/q90 仅诊断）
spectrum = {embedding_only(cosine fixed baseline), blended-pairwise(type_clusters formula fixed baseline,非 kernel/online assignment),
            structure_only(per-occurrence background-N PPMI/IDF sparse weighted-jaccard,零嵌入)}
granularity = 数档预注册，全部刻画，绝不挑选（挑选属 λ/PILOT）
labels = separability oracle only（入 within/cross 配对与趋势裁决；不入编码/相似度/倒排/背景统计任一通路）
exits = {flat_dead, converging_to_blended, exceeds_blended, structure_signal_growing, plateaued_below_blended,
         exposure_insufficient, blocked_engineering}
authorizes_PILOT_only_if = (structure_signal_growing | converging_to_blended | exceeds_blended)
                           AND terminal separable_fraction >= 2/3
                           AND per-surface exposure/support gates pass for counted surfaces
trend_not_point  ·  trend_per_granularity_independently
caveat = converging 必要非充分（不证 kernel/λ/collapse 加值，那是 PILOT 的 deflation gate）；
         追平的是 blended-pairwise AUC 非 kernel 实战；永不交汇=创世命题承压、不得用 exposure_insufficient 当万能借口
zero_organ_change  ·  no_WIR_no_kernel_no_arena_no_lambda  ·  provider_fail_closed
corpus = pretokenized small labeled probe oracle + staged-source lab-only readonly iterator over large unlabeled real background
actual = {g1: exposure_insufficient, g2: flat_dead, g3: flat_dead}
pilot_authorized = false
station = completed
```

## 11. 交付记录（2026-06-27）

### 11.1 改动清单

- `weilan/lab/m6b_structure_encoding_probe_0.py`：label-free `ProbeView` / `LabelFreeProfiles` 边界、目标候选唯一对齐、只读
  Leipzig iterator、背景-N PPMI×reliability×IDF 分桶倒排、per-occurrence 二阶稀疏编码、T1/T2 固定基线、T3 三粒度、
  AUC+bootstrap、暴露门、三顺序趋势分类、provider/hash fail-closed、manifest+hash 与进度输出。
- `weilan/lab/m6b_structure_encoding_probe_0_check.py`：16 齿 standalone mutation suite；未入 `run_all`。
- `corpus/m6b_structure_encoding_probe_0_probe_set.jsonl`：72 条显式 tokens + target_token_index probe；6 surface × 2 sense × 6。
- 正式 receipt：`memory_store/m6b_structure_encoding_probe_0/structure_encoding_probe_report.json`（gitignored，可重放）；
  report hash=`ccb3dceaa78fa99e9986e7dbab081c4dea2c9f405b0d6ef309c17775f812ed28`，source hash=
  `eaaaa88687c896e17759a906d6f88aacd00394ee1ec31fa5c92c59a818447f90`。

### 11.2 验证

```text
python -m weilan.lab.m6b_structure_encoding_probe_0_check
→ RESULT: PASS (16 teeth)

python -m weilan.lab.m6b_structure_encoding_probe_0 \
  --output memory_store/m6b_structure_encoding_probe_0/structure_encoding_probe_report.json
→ 3 orders × 5 checkpoints 全 complete；wall≈959.7s；真实 MiniLM provider；无 fallback
```

### 11.3 正式测量

T1/T2 固定基线（AUC median / bootstrap 下界过 0.75 的 surface 比例）：

```text
embedding-only   0.9153 / 4/6
blended-pairwise 0.9241 / 4/6
```

这不推翻 PRECHECK-0 的 q10/q90 representation_debt：AUC 只判排序，边界尺更严；小米等可以排序良好但尾部仍交错。

T3 跨顺序 median AUC 曲线：

```text
N(token)  1M      2M      4M      8M      16M     verdict
g1        .5016   .5150   .5176   .5023   .4958   exposure_insufficient
g2        .5002   .5368   .5315   .5183   .5125   flat_dead
g3        .5035   .5271   .5220   .5241   .5106   flat_dead
```

最大 N 时 g2/g3 有 5/6 surface 通过 exposure/support 门（仅英文 `bank` 在中文新闻背景 n=1 不足），但 **0/6** 通过 AUC
硬门；因此 flat_dead 不依赖 bank 缺语料。g1 仅 `流` 通过支持门，故诚实停在 exposure_insufficient，不把低支持读成死亡。

### 11.4 裁决与 fork

```text
g1 = exposure_insufficient
g2 = flat_dead
g3 = flat_dead
pilot_authorized = false（all granularities）
```

在本次冻结的“probe 局部锚点 → 背景 PPMI/IDF 二阶邻域 → weighted Jaccard”特征族上，结构信号到 16M token 仍近随机，
没有向 blended-pairwise 收敛；`M6B-GLOBAL-BUDGET-GRANULARITY-PILOT-1` **不获授权**。这是否定该特征族，不是证明所有
结构编码不可能。后续若改关系传播、图路径或动态确认机制，必须另开 fork 重新预注册；不得在本站看结果后调权重/粒度翻案。
`next_station=null`，等待项目方选择新特征族 fork 或结束本章。
