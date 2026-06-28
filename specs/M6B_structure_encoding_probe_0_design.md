# M6B-STRUCTURE-ENCODING-PROBE-0 设计（原生关系编码底料 + 三档谱 N 曲线诊断）

状态：**考前申报草案（design draft，未冻结、未实现）**。本文是动工前的预注册；实现、运行、裁决均在冻结之后。
本轮不自行冻结、不改 `PROJECT_CONTROL.json` 的 status、不进入实现；项目方下令冻结后才进入实现。

归属：

```text
M6B-CROSS-SURFACE-BUDGET-PRECHECK-0（completed，v0 verdict=representation_debt：句级 MiniLM 对 4/6 多义边界分不开）
→ 章转向（2026-06-27，三方交叉讨论收敛）：靶心从“修嵌入”改为“用微澜自己的关系结构替嵌入”。
→ M6B-STRUCTURE-ENCODING-PROBE-0（本站）：只造**底料**（occurrence + 上下文签名 + 倒排索引的轻量稀疏编码）
  并做**三档谱 × N 曲线诊断**——刻画 structure-only 可分性随暴露量 N 的**趋势**，是否朝 blended 收敛。
  **不建 WIR、不建 kernel/arena、不定 λ、不挑粒度、不出退场裁决。**
→（由本站 structure_signal_growing / converging_to_blended 授权）M6B-GLOBAL-BUDGET-GRANULARITY-PILOT-1：
  kernel/λ 接管粒度 + 提议-确认退场 + 必带 J3 式 deflation gate。
```

性质：**诊断站（characterize-only）。** 本线最重的判断已经立住——表示债是反复撞的墙（R1 嵌入混义 / R2 字级退化 /
PRECHECK-0 v0 句级边界交错），而三次墙都在**让权重（MiniLM）扛了结构该做的语义活**。最忠于创世原则（“以结构而非
权重承载经验……嵌入只作感觉器官，永不替它思考”）的方向是**从分布式结构（共现 / 上下文统计）判可分性，把嵌入降格成
有界提示**。本站不解决这件事，只**测量它是否可能**：structure-only 的可分性随真实语料暴露量 N 增长时，能不能追平
kernel 实际在用的尺子（blended）。这是嵌入退场的**便宜前置诊断**——投入建全局预算 arena 之前，先证“结构里到底有没有
够分义的信号、它随 N 是涨是死”。

证据指针：

- 前站结论与 fork：`DECISIONS.md`（2026-06-27）、`specs/M6B_cross_surface_budget_precheck_0_design.md`（交付记录）
- 表示债结构性两难（嵌入分开则 kernel 冗余 / 没分开则 kernel 无力）：`DECISIONS.md`（2026-06-25/26/27）、SENSE-WALL 两站 spec
- 章转向七要点（含⑤退场扳机可测、⑥原生编码=可审计稀疏关系图、⑦干净退场=提议-确认-衰减）：`DECISIONS.md`（2026-06-27 末条）
- 三档谱可复用的**真器官尺子**：embedding-only=`weilan/language_ingress/embedding_provider.py` cosine；
  blended=`weilan/memory/type_clusters.py`（`W_EMBEDDING=0.7`/`W_SYMBOLIC=0.3` + `_jaccard`，即 online_type `_blended`
  实际竞争用的尺子）；structure-only=`weilan/language_ingress/symbolic_field_match.py`（显式锚点比对，刻意不用嵌入/解析标签）
- WIR 现有 API（本站**不**采用，仅核实其存在以免日后误造）：`weilan/wir/{object,relation,verifier}.py`

## 1. 一句话目标

造一份**轻量、可审计、零 WIR 的原生关系编码底料**（occurrence 账本 + 透明上下文签名 + 倒排索引），在**递增真实语料
暴露量 N** 上，对一小组**已知多义 surface** 测三档相似度尺子（embedding-only / blended / structure-only）的**可分性
曲线**，判定 structure-only 的可分性随 N 是 **growing / converging-to-blended / plateaued-below / flat-dead /
exposure-insufficient** 中的哪一种**趋势**。**只刻画几个预注册粒度，绝不挑粒度；不建 kernel/arena、不定 λ、不出退场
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

## 3. 三档谱（预注册，事前钉死；全部复用既有器官尺子，不新发明相似度）

每档对同一份 occurrence 底料只换**相似度函数**，可分性度量与 N 轴完全共用，确保三档可比：

```text
T1 embedding-only   sim = cosine(provider_emb(a), provider_emb(b))                    （= PRECHECK-0 v0 的尺子）
T2 blended          sim = W_EMBEDDING*max(0,cos) + W_SYMBOLIC*jaccard(ctx_a, ctx_b)   （= online_type._blended 实战尺子；
                    复用 weilan/memory/type_clusters.py 的 W_EMBEDDING/W_SYMBOLIC/_jaccard，常量不改）
T3 structure-only   sim = 结构特征重叠（无嵌入入口）                                  （创世忠实档；本站新增的候选传感器）
```

**T2 即 fair-gate v1。** 表示债记忆点名“fair-gate（blended）v1 未做”——本站把它做成 T2，用 kernel 自己的尺子复判
可分性，顺带回答“PRECHECK-0 的债是不是被比 kernel 钝的纯 cosine 尺子高估的”。**T3 是本线真正要立的命题**：结构能不能
独立扛起分义。三档同台，趋势才有意义（T1 是钝尺下限、T2 是现行尺、T3 是候选）。

**T3 的结构特征只许来自透明、label-free 的来源**（左右邻接 / 窗口共现 / 来源 / 位置 / 复现邻域；抽象 role 只能由
`role_rules` 真句法角色投影，**不可塞人工 / LLM / sense 语义标签**）。沿用 `symbolic_field_match` 的特征族口径
（context / offset / adjacency / span），不引入嵌入、不引入解析器语义标签。

## 4. 粒度轴（预注册数档；**只刻画、绝不挑选**）

T3 的“结构特征到底取多细”是粒度轴。预注册数档（草案三档，精确定义留至冻结），**每档都跑、都报曲线，本站不选赢家**：

```text
g1 adjacency-only        仅紧邻左右 token（最粗，冷启动最快但最易混）
g2 + windowed cooccur     g1 + 半径 r 窗口共现集合（草案 r=±3）
g3 + role-typed cooccur   g2 + role_rules 真句法角色作关系类型（最细、最贴“关系图”，冷启动最慢）
```

粒度轴是“搬了家的过拆/过合两难”（粗则混 / 细则冷启动饿死），它**正是下一站 λ 要定的东西**。本站**只把每档的 N 曲线
画出来**交给 PILOT 取材；任何“g2 最好、只报 g2”式收敛即越界（见 §6 granularity-no-select 牙）。

## 5. 主测量（预注册，事前钉死）

### 5.1 可分性度量 — 边界尺（延用 PRECHECK-0，确保跨站可比）

lab-side sense 标签**只作审卷 oracle**，用于在 probe 集上构造 within/cross 配对、计算可分性；**永不进入编码 / 任一相似度
尺子 / 倒排索引 / 任何机制信号**（标签参与“度量裁决”，不参与“编码与相似度”）。

```text
对每个 probe surface s、每档尺子 T、每个粒度 g、每个暴露量 N：
  within_low(s)  = 同义 occurrence 对 sim 的低分位（q10；样本极小用 min）
  cross_high(s)  = 异义 occurrence 对 sim 的高分位（q90；样本极小用 max）
  local_gap(s)   = within_low(s) - cross_high(s)
  surface s 局部可分 ⟺ local_gap(s) > sep_tol（草案 0.02）

聚合可分性（裁决主信号）：
  GAP(T,g,N) = probe 集上 local_gap 的稳健聚合（草案 median；同时记 separable_fraction = 局部可分 surface 占比）
均值 within/cross 仍记录，仅作 diagnostics，绝不作裁决（防均值看着可分、边界其实糊掉——PRECHECK-0 已演示均值会误放行）。
```

### 5.2 N 轴（暴露量）— 解“N 曲线要规模、可分性要标签”的语料矛盾

矛盾解法（预注册）：**小标签 probe 集作可分性 oracle，无标签真实背景切片作 N 轴**。N = 喂进结构编码器的**累计
occurrence 数**（背景切片，无标签）；每到一个预注册 N 检查点，就在**固定的 probe 集**上重测 §5.1。背景越大，结构签名
（共现 / 倒排邻域）越富（或不富）——这正是要测的。规模来自无标签背景，可分性来自小标签 probe，两不污染。

```text
N 检查点（草案，几何递增，≥4 点才可能谈趋势；精确值留冻结）：N ∈ {N0, 2·N0, 4·N0, 8·N0, …}
probe 集：一小组已知多义 surface（草案沿用 PRECHECK-0 的 苹果/小米/资本/市场/流/bank，每义 ≥ K_min=6 真句），
          全程固定不随 N 变；只用于 within/cross 配对，绝不进背景编码统计的标签通路。
```

### 5.3 趋势分类（裁决；趋势不是点 — 单点会在冷启动误杀）

以 `delta(T3,g,N) = GAP(T2_blended,g,N) − GAP(T3_structure,g,N)`（structure-only 待追平 blended 的缺口）的 **N 曲线
形状**裁决，按粒度逐档报，本站不跨档挑赢家：

```text
flat_dead                结构无分义信号：所有 N 的 GAP(T3) ≤ sep_tol 且无上升趋势 → 结构里没有可分信号，连冷启动后也不长。
converging_to_blended     收敛到现行尺：最大 N 处 |delta| ≤ conv_tol（草案 0.03）且 delta 单调非增 → structure-only 已追平
                          blended（嵌入退场静态扳机的候选刻度；本站只**标记**，PILOT 才用 λ+提议-确认-衰减**确认**）。
structure_signal_growing  在长、未到位：GAP(T3) 随 N 严格上升且 delta 严格下降，但最大 N 处仍 |delta| > conv_tol → 趋势正、
                          扳机未到，需更大 N（交汇点在观测窗外）。
plateaued_below_blended   涨后封顶：GAP(T3) 先升后平（斜率→0）而 delta 仍 > conv_tol → 结构有信号但停在 blended 之下
                          （结构性表示债持续，嵌入不可纯退）。
exposure_insufficient     叫不出趋势：N 点不足 / 曲线噪声大单调性未立 / probe 样本过薄 → 不出趋势裁决，要求加 N，不读曲线。
```

裁决优先序（互斥，事前钉死）：

```text
0. provider fallback / load fail / model identity 缺失 / 背景 staging IO 失败        → blocked_engineering
1. N 点 < 预注册下限 或 单调性未立 或 probe 样本 < K_min                            → exposure_insufficient
2. 所有 N 的 GAP(T3,g) ≤ sep_tol 且无上升                                           → flat_dead
3. 最大 N 处 |delta| ≤ conv_tol 且 delta 单调非增                                    → converging_to_blended
4. GAP(T3) 随 N 严格升、delta 严格降，且最大 N 仍 |delta| > conv_tol                 → structure_signal_growing
5. GAP(T3) 先升后平（末段斜率 ≤ plateau_tol）且 delta 仍 > conv_tol                  → plateaued_below_blended
```

裁决**逐粒度档独立给出**；本站不输出“哪个粒度赢”，不输出“嵌入该退”，不输出任何 kernel 裁决。

### 5.4 诚实 caveat（裁决随行，写进交付记录）

- **converging_to_blended 是必要非充分**：它只证“结构有足够信号匹配 blended”，**不证 kernel/λ 加值、不证 collapse
  有用**——那是 PILOT 的 deflation gate（full vs append-only）要挣的。PROBE 标记收敛≠授权退场。
- **追平的是 blended 不是 embedding-only**：blended 含嵌入项；structure-only 追平 blended，意味结构已**吸收**嵌入的
  那份贡献——这才是退场命题的正确刻度（不是追平钝尺 T1）。
- **永不交汇 = 创世命题承压**：若跨足够大 N 仍 flat_dead / plateaued_below，则“结构能独立承载语义”在此语料/特征族上
  未兑现，须如实入账，不得粉饰为“N 还不够”（exposure_insufficient 有预注册的客观闸，不许当万能借口）。

## 6. 杀死测试（mutation；每检查须演示会失败）

```text
- 喂结构特征纯噪声（随机化 context 签名）的合成 fixture → 必判 flat_dead（不许误报 growing）。
- 喂 GAP(T3) 随 N 升至 blended 的 fixture → 必判 converging_to_blended。
- 喂 GAP(T3) 先升后平、卡在 blended 之下的 fixture → 必判 plateaued_below_blended。
- 喂只有 2 个 N 点 / probe 样本过薄的 fixture → 必判 exposure_insufficient（冷启动闸：不许把 2 点当趋势）。
- 喂“某单一 N 快照看着收敛、但整条曲线仍在动”的 fixture → 必不出点裁决；trend-not-point 牙必红。
- 让分析器只报表现最好的那个粒度档（丢弃其余预注册档）→ granularity-no-select 牙必红（必须每档都报曲线）。
- 用均值尺替边界尺、令“均值可分但 q10/q90 交错”的 surface 被算成可分 → boundary-ruler 牙必红（延用 PRECHECK-0）。
- lab sense 标签进入编码 / 任一相似度尺子 / 倒排索引 / 背景统计（越出 within/cross 配对与度量裁决）→ label-isolation 牙必红。
- provider 进入 hash_fallback 仍出裁决 → provider-fail-closed 牙必红。
- 建 WIR object/relation / 建 kernel/arena / 定 λ / 跑竞争或崩溃 / 输出退场或粒度选择裁决（越本站 characterize-only 范围）
  → scope-creep 牙必红。
```

## 7. 语料（预注册要求；精确选定留至冻结）

```text
probe 集（可分性 oracle，小、固定、有标签，只审卷）：
  - 草案沿用 PRECHECK-0 的 6 surface（苹果/小米/资本/市场/流/bank），每义 ≥ K_min=6 真句 occurrence；
  - 词级、干净分词优先；单字/绑定语素（流，char 级）作 representation-debt 高危压测点，由曲线自己说话，不凭直觉预排除。
背景集（N 轴，大、递增、无标签，只喂结构编码统计）：
  - 走 PERF-STABLE-BASE-1 的只读 staging 契约（只读 manifest/inventory/sample，不生成 scheduler records、不调
    working-frame/online_type）；
  - 真实语料切片，几何递增；与 probe 集**去重隔离**（背景含 probe surface 出现是允许的——那正是结构信号来源——但
    背景**永不携带 probe 的 sense 标签**进入任何统计）。
provider fail-closed：provider_kind 须精确为 st:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2；
  hash_fallback / 加载失败 / model identity 缺失 → blocked_engineering（沿用 PRECHECK-0 / SCALE 草案 §6.0 写法）。
去重前后数量 / hash / 样本 + 每 (T,g,N) 的 GAP/within/cross 全分布入 manifest，冻结由正式 runner 重算。
精确 N 检查点、sep_tol、conv_tol、plateau_tol、r、K_min、粒度档定义于冻结写死并入 manifest。
```

## 8. 零器官改动 + 隔离纪律

- 编码底料是 **lab 侧轻量稀疏 dict + 倒排索引**，**不上 WIR、不写 weilan/ 主链、不调 kernel**（WIR 在沉淀/预算站才
  挣到位——结构喂 kernel、须守恒/可审/留血统时；本站只诊断，形式不提前长出，遵宪法第 2 条）；
- 三档相似度**复用既有器官常量/函数**（provider cosine、`type_clusters` 的 `W_EMBEDDING/W_SYMBOLIC/_jaccard`、
  `symbolic_field_match` 特征口径），**只读、不改其常量**；
- corpus 走 PERF-STABLE-BASE-1 只读 staging；lab sense 标签只审卷不入信号；
- 本站只产**编码可分性诊断**（曲线 + 趋势裁决），不产机制裁决、不产粒度选择、不产退场决定。

## 9. 实现入口与边界（本申报不实现）

拟新增（冻结后实现）：

```text
weilan/lab/m6b_structure_encoding_probe_0.py        （轻量稀疏编码底料：occurrence 账本 + 透明上下文签名 +
                                                      倒排索引；三档谱 × 粒度 × N 的边界尺可分性；趋势分类器；
                                                      manifest+hash；provider fail-closed；零 WIR / 零 kernel）
weilan/lab/m6b_structure_encoding_probe_0_check.py    （§6 全部 mutation 牙；tiny 合成 fixture 真坏路；
                                                      standalone，按现行分层规则**暂不入 run_all**，待 fork 决定落网）
corpus/m6b_structure_encoding_probe_0_probe_set.jsonl  （probe oracle，可分性审卷；沿用/扩 PRECHECK-0 6 surface）
specs/M6B_structure_encoding_probe_0_design.md         （本文；冻结后补交付记录四节）
```

落网纪律：依 2026-06-27 分层裁定，**实验/站验证 suite 结题即下架、findings 留 DECISIONS**；本站 check 默认 standalone，
是否、何时入本体-regression 由 fork 时项目方裁（与 PRECHECK-0 / SENSE-COLLAPSE 同例）。

## 10. 考前申报状态

```text
characterize_only_no_mechanism_no_granularity_selection_no_retirement_verdict
primary = structure_only separability TREND vs blended over N
          （边界尺 GAP=median local_gap(within_q10 − cross_q90)；delta=GAP_blended − GAP_structure 的 N 曲线形状）
spectrum = {embedding_only(cosine), blended(W_E/W_S+jaccard=kernel 实战尺/fair-gate v1), structure_only(关系重叠,零嵌入)}
granularity = 数档预注册，全部刻画，绝不挑选（挑选属 λ/PILOT）
labels = separability oracle only（入 within/cross 配对与趋势裁决；不入编码/相似度/倒排/背景统计任一通路）
exits = {flat_dead, converging_to_blended, structure_signal_growing, plateaued_below_blended,
         exposure_insufficient, blocked_engineering}
authorizes_PILOT_only_if = structure_signal_growing | converging_to_blended
trend_not_point  ·  trend_per_granularity_independently
caveat = converging 必要非充分（不证 kernel/λ/collapse 加值，那是 PILOT 的 deflation gate）；
         追平的是 blended 非 embedding_only；永不交汇=创世命题承压、不得用 exposure_insufficient 当万能借口
zero_organ_change  ·  no_WIR_no_kernel_no_arena_no_lambda  ·  provider_fail_closed
corpus = small labeled polysemy probe oracle + large unlabeled increasing real background (PERF-STABLE-BASE-1 staging)
```
