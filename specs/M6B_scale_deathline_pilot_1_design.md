# M6B-SCALE-DEATHLINE-PILOT-1 设计（词级 Leipzig news 上的 M6b 死刑线 pilot）

状态：**考前申报草案（design draft，未冻结、未实现）**。本文是动工前的预注册；实现、运行、裁决均在冻结之后。

归属：

```text
M6B-SENSE-WALL 线已终结（REACHABILITY-1/2 皆 exit C；主病灶=upstream unit debt，详 DECISIONS 2026-06-26）
→ M6B-PERF-STABLE-BASE-1（completed：纯语义无关地基 + 只读 corpus adapter staging + single-N profile harness）
→ M6B-SCALE-DEATHLINE-PILOT-1（本站：词级真实语料上正式敲第一下 M6b 死刑线，只出 pressure 不出终审）
→ （由 pilot 信号授权）规模终审站（≥1 个数量级跨度、parameter band 过关、vocab/exposure null 过关 → terminal verdict）
```

性质：这是微澜**第一次正面敲自己的核心赌注**——ROADMAP 的 M6b 预注册死刑线：

> **高频层结构数随 N 是衰减收敛（「竞争-崩溃产生语义」存活），还是线性不衰减（被证伪，触发停止规则）。**

本站是 **pilot，不是终审**：在可行 N 上立硬测量管线、看第一段斜率，产出 `pressure / inconclusive / promising`，
**绝不产出 terminal falsification**。终审规模由 pilot 信号**挣得**后另立站。

本设计吸收前窗口审计抓出的两只幽灵——**参数（blend weight + cluster-open threshold）** 与
**词典/Heaps**——把它们写进预注册护栏，否则
不管曲线弯不弯都会被一句"你拍的参数 / 你分词器的词典"反掉。

证据指针：

- 路线与死刑线：`ROADMAP.md`（M6b 段）；SENSE-WALL 终结 / 转向裁决：`DECISIONS.md`（2026-06-25/26）
- 地基与只读 adapter：`specs/M6B_perf_stable_base_1_design.md`、`weilan/language_ingress/corpus_adapter.py`
- 词级语料事实：`corpus/external_manifest.json`（`zho_news_2007-2009_1M`，`pre-segmented with spaces`）、
  `corpus/leipzig_slice_1k_m4c/`（实测空格预分词样本）
- tokenizer 尊重空格：`weilan/language_ingress/tokenizer.py:38`（`if any(ch.isspace()...): text.split()`）
- 在线类型形成（结构数读取处）：`weilan/memory/online_type.py`（`OnlineTypeFormer.clusters[surface]`、
  `MIN_OCCURRENCES` 频率门、`OnlineCluster.stable`）；帧主链 `weilan/runtime/scheduler.py`
- 参数旋钮（P1 confound 源）：`weilan/memory/type_clusters.py`（`W_EMBEDDING / W_SYMBOLIC` 与 cluster-open 阈值）；
  实证：`specs/M6B_oversplit_attribution_0_design.md`（簇总 1222→632 只靠拧 symbolic）
- 规模墙事实：`STATE.md`（30k 已跑、official floor 27/36；`N^1.5` 存储、100k 直接运行不可行）

## 1. 一句话目标

在**词级 Leipzig 单源新闻**上、用现有主链（零器官改动），测**surface 进入高频层后新开、且随后 stable 的结构出生率随规模的斜率**，
并把它放在 **parameter robustness band**、**vocab/exposure null** 与 **order sensitivity** 三道护栏内读，得出 `promising / deathline_pressure /
inconclusive_*` 之一。**不出终审、不画氛围地图、不改任何语义器官。**

## 2. 回答什么 / 不回答什么

回答（pilot 级，可砍死）：
- 在可行规模上，高频层结构的**事后出生率**是否随 `N_sent` **衰减**，且不是高频 surface 队列扩张、
  词典饱和或 exposure（暴露量）变化制造的假象；
- 该结论在**预注册参数带与两种预注册顺序**内是否稳定；
- 同时把累计存量拆成 admission（入层存量）、transition（跨层稳定）与 post-entry birth（入层后出生），
  不再把三者混称为“新建”。

不回答（移交终审站 / 不属本站）：
- terminal「证伪 / 不证伪」裁决（需 ≥1 数量级跨度 + 全护栏过关，本站统计功效不足，见 §6）；
- 1M 全量审判；残余 `N^1.5` 存储斜率的 perf 拆解（属规模/perf 线，本站只把墙当窗口终点）；
- 粗角色/粗分类 readout（真值来源与许可未冻结，明确移交后站，不让 secondary 拖住 primary）；
- 任何需要改 tokenizer / role_rules / scheduler 取词 / collapse 的"修复"（零器官改动是铁律）。

## 3. 主测量（primary）——预注册定义，事前钉死

### 3.1 为什么不是累计数：append-only 下"峰后坍缩"测不到

本体是 **append-only 在线类型形成，collapse 器官未建**（SENSE-WALL 全程零假设）。累计 `type_count` /
`cluster_count` 天然单调，拿它去等 ROADMAP 字面的"达峰-坍缩"会**问错问题**。append-only 下唯一能收敛的量是
**新建速率**：老吸引子能否吸收新 occurrence，使"新建高频簇"的速率随 N 下降。

### 3.2 三个规模单位（禁止再共用一个 N）

```text
N_sent：去重后已处理的 Leipzig 句/帧数；ROADMAP 的 10k→100k→1M 统一指它。
T_occ：实际喂给 OnlineTypeFormer 的 eligible sentence-surface occurrence 数。
       与 scheduler._ingest_online 一致：每句每 surface 最多一次，marker 排除；它是句频事件，不是 token frequency。
N_token：空格切分后的原始 token 数；只作语料审计，不进 primary 横轴。
```

primary 横轴固定为 `log10(N_sent)`；每个 checkpoint 同时记录 `T_occ / N_token / T_occ÷N_sent`。任何把
100k occurrence 偷换成 100k sentence，或反过来，均为 scope failure。

### 3.3 高频层事件账本与 primary

```text
高频层（high-frequency layer）：
  surface 的 eligible sentence-frequency 首次达到 K_HF 时进入高频层，进入帧记 e_K(surface)。
  K_HF 主值 50；副值 {30, 100}。三个 K 只改变读数、不改变聚类，同一条 trajectory 同时读取，绝不重复跑三次。

簇事件（由 append-only member_refs 的到达顺序只读推导）：
  open_frame(c)   = cluster 第一条 member_ref 的句帧；
  stable_frame(c) = cluster 首次覆盖第 2 个 distinct source sentence 的句帧；未 stable 则为空。

三分解（全部是 K-dependent，实际键为 event(c,K)）：
  admission(c,K)  : stable_frame(c) ≤ e_K(surface)，surface 跨 K 时整批带入的旧 stable 簇；
  transition(c,K) : open_frame(c) ≤ e_K(surface) < stable_frame(c)，低频期已开、入层后才 stable；
  post_entry_birth(c,K): e_K(surface) < open_frame(c) < stable_frame(c)，进入高频层后新开且随后 stable。

逐 log 箱 b：
  B_hf(b,K)       = stable_frame 落在箱 b 的 post_entry_birth(c,K) 数；
  X_hf(b,K)       = 箱内发生且其 frame > e_K(surface) 的 eligible occurrences；surface 在箱中途跨 K 后的后续
                    occurrence 立即进入 exposure（与 B_hf 的 post-entry 风险集同口径）；
  r_birth(b,K)    = B_hf(b,K) / Δlog10(N_sent)；                 # PRIMARY absolute rate
  lambda_hf(b,K)  = B_hf(b,K) / X_hf(b,K)；                     # exposure null；X=0 时不可判
```

`S_hf / admission / transition / provisional / total_clusters / relation_count` 全部逐箱记录，但只作解释和审计。
`r_birth` 才能称“边际新建率”；禁止再用 `ΔS_hf` 冒充新建事件。

这仍对准 ROADMAP 的“高频层结构数”死刑线：`S_hf` 的增长可由新 surface 入层机械制造，只有剥离 admission 与
transition 后仍持续发生的 post-entry birth，才是在问“老吸引子能否吸收新经验”。若累计 `S_hf` 线性而
`r_birth` 衰减，坏象来自队列构成而非竞争不收敛；若 `r_birth` 自身不衰减，才形成真正的 deathline pressure。

### 3.4 "斜率弯了 / 没弯" 的操作性判据（事前定，不跑完挑）

固定 log-grid 见 §6.2。设首个有效箱与末个有效箱的 `q_birth = r_birth_last / r_birth_first`：

```text
q_birth ≤ ρ_flat（ρ_flat = 0.50，且各箱 r_birth 单调非增） → operational strong decay
q_birth ≥ ρ_lin （ρ_lin  = 0.80）                              → near-nondecay / linear pressure
ρ_flat < q_birth < ρ_lin                                      → inconclusive_short_span
r_birth_first = 0、有效箱少于 3、任一必需分母为 0             → inconclusive_null
```

这里的 0.50/0.80 是 **operational effect-size threshold（操作性效应阈值）**，不是统计显著性；全文不得写
“显著衰减”。绝对率候选还必须过 §4 的 exposure/vocab null。

## 4. primary 的 null：exposure + vocab/Heaps，事前钉死（吸收 P3）

自然语言词表按 Heaps 定律增长；固定 K 下高频 surface 队列也持续扩张。故即便每个 surface 内部已经收敛，
累计结构仍可随新 surface 入层而增长。本站不用一个含糊 ratio 抵消全部 confound，而设两道互补 null：

```text
逐箱记录：
  V_all(N)       eligible distinct surface 累计数（marker 排除）
  V_hf(N,K)      已进入高频层的 distinct surface 数
  V_hf_stable    高频层中至少有 1 个 stable cluster 的 surface 数
  S_hf           高频层 stable cluster 总数（存量，只作审计）
  E_hf           S_hf - V_hf_stable                             # 每 surface 基线一个簇之外的 excess structure；<0 即 blocked
  excess_ratio   E_hf / V_hf_stable
  r_vocab(b)     ΔV_hf / Δlog10(N_sent)
  q_vocab        r_vocab_last / r_vocab_first                    # 首率为 0 时 inconclusive_null
  lambda_hf(b)   B_hf / X_hf                                   # §3.3 exposure-normalized birth risk

promising 的 null 必要条件（缺一不可）：
  1. q_birth < q_vocab（结构出生率衰减快于高频 surface 入层率）；
  2. lambda_hf 的末箱严格低于首箱（不允许持平冒充收敛）；
  3. excess_ratio 的末点严格低于首点（不允许持平）；
  4. admission / transition 分解完整，B_hf 不含入层存量。

互斥出口：
  r_birth 衰减，但 q_birth≥q_vocab、lambda_hf 不降或 excess_ratio 不降，任一成立 → vocab_bounded；
  分母为 0、q_vocab 无法定义、或方向落在数值容差带（1e-12） → inconclusive_null；
  只有三项都严格下降才允许 promising 候选。
```

“同语料去空格”走的是现有 tokenizer 的 **unsegmented lexicon-greedy baseline（无空格词典贪心基线）**，
并非严格 raw-char；仅作退化对照、不作 primary。若要 strict-char，runner 必须显式逐字符构造 token，且另列名称，
不得把两者混报。

## 5. parameter robustness band：参数不许决定结论（吸收 P1）

ATTRIBUTION-0 已证簇总 1222→632 只靠拧 symbolic；同时实际 assign-or-open 还受 `threshold=0.46` 控制。
故只扫 weight 却称“threshold band”不诚实。预注册一个 **cross-shaped 7-arm band**：

```text
baseline：w_embedding=0.7, w_symbolic=0.3, threshold=0.46

weight arm（归一保持 w_embedding = 1 - w_symbolic；threshold=0.46）：
  w_symbolic ∈ {0.1, 0.2, 0.3, 0.4, 0.5}                       # 5 arms，含 baseline

threshold arm（权重固定 0.7/0.3）：
  threshold ∈ {0.42, 0.46, 0.49}                               # 3 arms，含 baseline

唯一 arm 合计 = 5 + 3 - 1 = 7。
K_HF ∈ {30,50,100} 是同一 trajectory 的三个只读切面，不是 21 次运行。
```

网格不是新拍值：weight 步长 0.1 沿用 ATTRIBUTION-0 已跑 sweep，向 baseline 两侧各延两档；threshold 下/上界
取现有 `type_clusters.py` 校准注释中的 cross-sense upper `0.6×0.7=0.42` 与 within-sense lower
`0.7×0.7=0.49`，0.46 为现行中点。它们是 robustness arms，不改主参数。

实现只允许 lab-side `ReplayFormer` 式实例属性覆盖 `_blended`，不得改器官全局常量；每个 arm 独立空状态、
独立 checkpoint。baseline arm 必须先过 §6.1 逐位等价牙。

裁决规则：候选 verdict 在要求运行的 7 arms × 3 K 上必须一致；任一翻号 →
`inconclusive_parameter_sensitive`。这不是调参选结果，而是拒绝由某一档参数替数据发言。

## 6. 跑法、N 阶梯、撞墙、升级（吸收 P5 + 用户规模裁定 + measurement-mode 框算）

核心原则:**死刑线问的是"`OnlineTypeFormer` 高频层结构边际新建率会不会收敛",不是"JSON/checksum/snapshot 能不能陪它跑到 100k"。前者是理论刀口,后者是工程墙。** 故本站 **100k 是承诺的主目标
(已有旧 30k 规模锚，但不冒充本站同语料/同指标结果；不能再缩成"有空加跑")，只指 deathline primary 的
measurement-mode，不指完整 semantic pipeline 的全持久化长跑。**

### 6.0 measurement-mode 契约(本站 primary 跑法,事前钉死)

primary 事件从 `OnlineTypeFormer.clusters / _pending / _seen` 与 runner 同步维护的 `e_K` 事件账本**内存现成读**，
不靠 full pipeline 全持久化：

```text
measurement-mode 路径(lab-side primary measurement runner):
  tokenizer(空格预分词) → TypeOccurrence → OnlineTypeFormer.ingest → 读 clusters
  逐固定 log-grid 读 event decomposition / r_birth / lambda_hf / vocab / RSS / wall-clock；只在 grid milestone 落盘。
  不做每 PERSIST_INTERVAL 帧全持久化;不做每 RECLUSTER_INTERVAL 帧 type_store 全快照;不跑每帧 recall 探针。

性质声明(必须写入 manifest 与交付记录):
  本站 primary 测的是 OnlineTypeFormer 的结构增长,不是完整 semantic pipeline 输出;
  measurement-mode 是只读测量路径,不产生语义裁决,不替代 full pipeline。

provider fail-closed:
  provider_kind 必须精确为 st:sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2；
  hash_fallback / load failure / model identity 缺失 → blocked_engineering，绝不继续出 primary；
  manifest 记录 provider class、model id、embedding dim、cache path/hash、cache hit/miss 与 fallback=false。
  所有 arm 共享同一只读 sentence-vector 事实；同一 cache 只允许单 writer（先 baseline 预热/原子封存，后续 arm 只读），
  禁止多进程各自覆盖 embedding_cache.json 造成 last-writer 丢项。
```

依据(已验证,非假设):`scheduler._ingest_online`（`weilan/runtime/scheduler.py:455`）把每帧 `(index,text,tokens)`
构造成 `TypeOccurrence` 喂 `self._online.ingest(...)`,**clustering 决策只用 occurrence 的 embedding 质心 +
symbolic jaccard,kernel 竞争 / recall / slot 结果均不回流进 online former**。故 OnlineTypeFormer 的结构是
**occurrence 流的纯函数**,measurement-mode 与 full scheduler 的 `_online` 在同序同输入下应逐位一致。

### 6.1 measurement / full-scheduler 等价牙(吸收 ChatGPT;防"另起炉灶")

measurement-mode 绕开 scheduler 单跑 `OnlineTypeFormer`,必须证明测的是**同一个器官**:

```text
在 1k / 3k / 10k 上，measurement-mode 与 full scheduler._online 生成 canonical state digest：
  _seen 全表、_pending occurrence refs/context、每 surface 的 cluster 顺序、cluster_id、member_refs 顺序、
  source_sentences、count、vector_sum 的规范化十六进制浮点表示全部入 digest；
  total_clusters / stable / per-surface counts 只作人读摘要，不代替 state digest。
两路 digest 必须逐位一致；
任一不齐 → exit = blocked_engineering(measurement runner 漂出本体,先修对齐再测)。
```

对齐后才有资格说 100k measurement-mode 测的是微澜本体结构,不是另造的东西。

### 6.2 三层阶梯(吸收 ChatGPT)

```text
层1 calibration / full-scheduler sanity:  1k / 3k / 10k
    actual Leipzig word-level 全句（非旧短句/字级切片）；过 §6.1 state digest 与 provider gate。

层2 固定 log-grid（N_sent，事前钉死）：
    10k / 15k / 22k / 30k / 46k / 68k / 100k
    10k→30k 有 3 个箱，足以计算 30k q；10k→100k 有 6 个箱。
    30k 是旧规模锚点，不冒充旧 30k 运行的同一数据；100k 是本站承诺主目标。

层3 checkpoint：只在上述 milestone 落盘；50k 取消（46k 已是固定 grid 点，不再事后补 waypoint）。
    manifest 记录 N_sent/T_occ/N_token、事件分解、runtime/RSS、provider、7 arms、3 K、两 order、
    corpus/order/config/state hashes。
```

**功效仍按 pilot 计**：0.50/0.80 是操作性效应阈值，最多支撑 pressure，不出 terminal verdict。

### 6.3 parameter band 与 order 的分层采样

```text
30k：7 parameter arms 全跑到固定 30k grid；每条 trajectory 同时读 K={30,50,100}。
     baseline 另跑 deterministic hash-order 到 30k。

100k：original-order baseline 必跑。
      若 baseline 只得到 inconclusive_short_span/inconclusive_null，则不为挑结果扩跑其余 arms；按 inconclusive 退出。
      若 baseline 产生 promising / deathline_pressure / vocab_bounded 候选：
        从各自 30k checkpoint 把其余 6 parameter arms 全续到 100k，
        并把 hash-order baseline 续到 100k；全带一致后才准出候选 verdict。

order：original order 与 deterministic hash-order 都在去重后 corpus 上产生；
       hash key = SHA256(corpus_sha256 || original_sentence_id)，升序；算法与 hash 入 manifest。
       两顺序候选翻号 → inconclusive_order_sensitive。
```

这套采样不是“15/21 组合”：K 不重跑；参数是 7 条 trajectory；第二顺序只跑 baseline。候选才支付完整
100k 鲁棒性成本，inconclusive 不靠扩跑碰运气。

### 6.4 checkpoint / resume 能力契约（不冒充前站已有）

前站只提供通用 JSON payload manifest/checksum helper，**没有**提供 OnlineTypeFormer 的 SQLite delta checkpoint。
本站若宣称可续跑，必须在 lab runner 内明确新建、并通过杀死测试：

```text
runner-owned SQLite（每 arm/order 独立）：
  run_identity / cursor / seen / pending / clusters / cluster_members / member_contexts / e_k_events / measurements
  仅 upsert 自上个 milestone 后 dirty rows；禁止把全状态 JSON 塞进一个 SQLite blob 伪装 delta。
  checkpoint transaction 原子提交，随后写 manifest entry + DB checksum/WAL state。

resume：加载后在 1k/3k/10k 与 one-shot 继续到同一终点，canonical state digest + measurement ledger 逐位一致。
任一不齐 → blocked_engineering；不得退化为从 0 全量 replay 后声称“resume 成功”。
```

### 6.5 WALL capability 使用声明(吸收 ChatGPT;runner 必须显式)

```text
1. primary measurement 用 OnlineTypeFormer 的内存结构信号(§6.0);
2. 1k/3k/10k 与 full scheduler._online 对齐(§6.1);
3. 100k baseline 走 measurement-mode,不走每步全持久化;
4. checkpoint 必须满足 §6.4 runner-owned SQLite delta 契约，不用 JSON 全写;
5. 若确需 full scheduler long-run,必须显式启用 active_window_frames 与 recurrence_externalized;
6. 禁止用默认 JSON backend + full snapshot 跑 100k 后再声称"性能墙不允许"。
```

### 6.6 撞墙 = 窗口终点,不是证据(吸收 P4,修正前窗口"撞墙=数据")

存储 `N^1.5`(全管道)是**预算天花板**,与结构数曲线无关:即便结构在收敛,存储照样撞墙;`N^1.5` 不是 bug,
过得了"排除工程故障"护栏却**仍非死刑线证据**。所以:

```text
信号永远是"撞墙之前那段 r_birth 斜率",不是墙本身。
撞 BUDGET_WALL 且斜率尚不足判 → exit = inconclusive_budget_wall(不是 deathline_pressure);
  此时 30k 不得视为 completed,只能输出 inconclusive_budget_wall 并记录撞墙前斜率。
撞墙来自 manifest/checkpoint/IO/adapter/缓存 bug → exit = blocked_engineering(工程故障修,结构增长不修)。

BUDGET_WALL（本草案冻结建议；本机约 32 GiB RAM / 8 logical CPUs）：
  单 trajectory wall-clock ≤ 12h；runner RSS ≤ 12 GiB；整站累计 wall-clock ≤ 96h。
  10k calibration 用 actual word-level 全句拟合保守上界；预计越墙不等于证据，按 inconclusive_budget_wall 停。
```

### 6.7 框算依据与升级授权(用户要的"大胆"机制)

本地旧 perf 工件(`memory_store/post_wall1c_geography.json`,1k/2k/5k)来自不同句长/旧路径，只能说明 full pipeline
的 store 曾是主墙，**不得**外推词级全句 measurement-mode 的 100k 小时数或 RSS。是否可达只由 §6.2 actual Leipzig
calibration + §6.6 冻结预算裁定；文档不再宣称“7–10h / 765MB / 现实可达”为先验事实。

升级授权:不现在拍 1M,让 pilot 信号**挣**到:

```text
若 10k→100k 段在 parameter band + order 内稳定、未打赢 exposure/vocab null，且 q_birth ≥ ρ_lin →
  exit = deathline_pressure,且交付记录显式授权下一站投存储优化、把跨度推到 ≥1 数量级做 terminal verdict。
若已现明显衰减(promising) → 收敛已露,无需为冲 1M 烧存储;升级非必需。
```

斜率清晰在弯 → 不必烧钱;斜率顽固线性 → 这顽固本身就是授权砸钱的强坏信号。两端都不需要现在勇敢,需要曲线先说话。

## 7. 语料（用户专问；这站真正的难处，不是脚注）

```text
主语料  = Leipzig zho_news_2007-2009_1M，预分词空格，单源新闻；不换、不混多源、不引 jieba。
单位    = whitespace pre-segmented（tokenizer 直接 text.split()，零器官改动，已证）。
退化基线 = 同语料去空格后的 unsegmented lexicon-greedy 版，仅作对照，不作 primary；不冒称 raw-char。
```

### 7.1 分词来源 = 本站新承重器官，当器官审计（吸收审计教训）

上一条命（sense-wall）就死在分词。这次不轻飘地说"加空格就行"。预注册声明并入 manifest：

```text
segmentation_source = Leipzig pre-segmented corpus（外部观测，非微澜生成标签）
segmentation_status = external observation, not WeiLan-generated label（符合宪法第3条：切分是 observation 不是 annotation）
tokenizer_mode      = whitespace pre-segmented
confound_acknowledged = 词级有词典/分词器上限（≈词典规模），不是无限开放宇宙 → 必经 §4 vocab null 拆分
```

### 7.2 去重 = 预注册审计层，不是事后清洗

```text
1. exact duplicate 句去重：删（事前定为删）。
2. normalized duplicate：去多余空白后完全相同视为同句，删。
3. near-duplicate：本站只报告比例，不删除（避免引入又一个参数系统）。
4. 去重前后数量 / hash / 样本全部入 manifest。
5. N_sent 阶梯从去重后 corpus 产生两条预注册顺序：original order + §6.3 deterministic hash-order；
   两者的完整 sentence-id 序列 hash 入 manifest，不跑完挑顺序。
```

### 7.3 已知缺点（写进申报，不假装没有）

新闻体裁偏置；外部分词器/词典饱和 confound（靠 §4 拆）；可能有近重复（只报告）；非通用语义全貌。
**换语料只会带来新缺点（许可/格式/清洗/多分词器/体裁混杂/下载稳定性）；第一刀单源最干净。**

## 8. secondary 明确移交（本站不实现）

粗角色/粗类别 readout 需要独立、许可明确的 UD/树库或人工真值；当前来源未冻结。本站只做死刑线 primary，
不创建 secondary 数据下载、标签 ledger、预测器或退出码。后续若另立 readout 站，仍须同时打赢 random null 与
frequency-only null，并禁止用 `role_rules` 自身输出当真值。这个移交不影响本站 completed / inconclusive。

## 9. 退出码（预注册，互斥，事前钉死）

判定顺序钉死，确保互斥：

```text
0. provider / equivalence / checkpoint / IO 故障                         → blocked_engineering
1. 撞冻结预算且未形成完整判据                                             → inconclusive_budget_wall
2. 分母/有效箱/q_vocab 不可定义                                           → inconclusive_null
3. ρ_flat < q_birth < ρ_lin                                               → inconclusive_short_span
4. q_birth ≤ ρ_flat：若中间箱非单调 → inconclusive_null；否则
                    null 三条件全过 → promising；任一 null 不过            → vocab_bounded
5. q_birth ≥ ρ_lin：lambda/excess 任一不降 → deathline_pressure；
                    两者都降（绝对坏、相对好，信号冲突）                   → inconclusive_null
6. 只有 4/5 的候选才扩跑完整参数与 hash-order；parameter 翻号优先记
   inconclusive_parameter_sensitive，baseline order 翻号优先记 inconclusive_order_sensitive。
```

```text
promising
  q_birth ≤ ρ_flat 且 r_birth 各箱单调非增；q_birth < q_vocab；lambda_hf 与 excess_ratio 均严格下降；
  original-order 的 7-arm × 3 K 候选一致，且 baseline 在 original/hash 两 order 一致。
  微澜收敛迹象成立（pilot 级，非统计显著性声明）。

deathline_pressure
  q_birth ≥ ρ_lin，且 lambda_hf 不下降或 excess_ratio 不下降（相对 exposure/vocab null 无优势），
  original-order 的 7-arm × 3 K 稳定，且 baseline 在 original/hash 两 order 一致。
  强坏信号（pilot 级 pressure，非终审）；交付记录授权下一站推 ≥1 数量级做 terminal verdict（§6.7）。

vocab_bounded
  r_birth 衰减，但 q_birth≥q_vocab、lambda_hf 不降或 excess_ratio 不降，至少一项成立；
  且 original-order 7-arm × 3 K、baseline 两 order 对该候选一致。收敛不可归因给竞争，可能是队列扩张/词典饱和。

inconclusive_short_span
  ρ_flat < q_birth < ρ_lin：跨度/功效不足以判向（§3.4）。

inconclusive_null
  r_birth_first=0、有效箱少于3、必要分母为0、q_vocab 不可定义或方向落入数值容差带（§3.4/§4）。

inconclusive_parameter_sensitive
  primary 候选在 7-arm parameter band 或 K_HF 副值内翻号（§5）——参数决定了结论，不算数。

inconclusive_order_sensitive
  original order 与 deterministic hash-order 候选翻号（§6.3）——顺序决定了结论，不算数。

inconclusive_budget_wall
  撞预算墙、斜率尚不足判（§6.6）；非 deathline。

blocked_engineering
  provider fallback、measurement/full digest 不齐、resume 不等价，或 manifest/checkpoint/IO/adapter/缓存 bug；
  工程故障修后重跑，不读取结构结论。
```

**砍死线**：本站任何路径都**不得**emit terminal「证伪/不证伪」；任何把 structure_growth 当 perf 低效"修掉"的
动作、任何改语义器官换斜率的动作，scope check 必红。

## 10. 杀死测试（mutation；每检查须演示会失败）

```text
- 把 primary 偷换成 ΔS_hf / 累计 type_count，而非 post_entry_birth 事件 → primary-event-definition check 必红（§3.3）。
- 把 admission 或 transition 混入 B_hf → event-decomposition check 必红（§3.3）。
- 把 N_sent / T_occ / N_token 任两者混用 → scale-unit check 必红（§3.2）。
- 少于 3 个有效箱仍计算 q，或跑完挑箱 → fixed-log-grid check 必红（§3.4/§6.2）。
- 把 K_HF 三值实现成三次聚类运行，或跨 trajectory 拼 K → same-trajectory-K check 必红（§5）。
- 缺任一 weight/threshold arm 就报候选 → parameter-band-required check 必红（§5）。
- 报 promising 却允许 lambda_hf / excess_ratio 持平，或未过 q_birth<q_vocab → exposure-vocab-null check 必红（§4）。
- 分母为 0 仍报 promising/deathline_pressure → null-denominator check 必红（§3.4/§4）。
- provider 进入 hash_fallback 仍继续 primary → provider-fail-closed check 必红（§6.0）。
- 缺 deterministic hash-order，或两 order 翻号仍报候选 → order-sensitivity check 必红（§6.3）。
- 把撞预算墙 / N^1.5 读成 deathline_pressure → wall-not-evidence check 必红（§6.6）。
- 本站 emit terminal falsification（越权终审） → pilot-only check 必红（§2/§9）。
- 改 tokenizer / role_rules / scheduler 取词 / collapse / online_type 主参数 → forbidden-organ check 必红。
- 本站偷偷实现 secondary/readout → deferred-secondary check 必红（§8）。
- 跑完挑 K_HF / 挑 N 切法 / 挑参数档 / 挑 order → post-hoc-pick check 必红（§3.2/§5/§6.3/§7.2）。
- corpus adapter 出现写入语义主链路径 → staging-isolation check 必红（沿用 PERF-STABLE-BASE-1 牙）。
- 只比 aggregate counts、不比 canonical state digest，或 digest 不齐仍继续 → measurement-equivalence check 必红（§6.1）。
- checkpoint 把全状态塞 JSON/blob、resume 从 0 replay、或 one-shot/resume digest 不齐 → checkpoint-resume check 必红（§6.4）。
- 用默认 JSON backend + 每步全持久化 / full snapshot 跑大 N 后声称"性能墙不允许" → wall-capability check 必红（§6.5）。
- 把去空格 tokenizer 输出冒称 strict raw-char → baseline-name check 必红（§4/§7）。
- 撞 BUDGET_WALL 却把 30k 标 completed（而非 inconclusive_budget_wall + 撞墙前斜率） → budget-wall-honesty check 必红（§6.6）。
```

## 11. 零器官改动 + 隔离纪律

- 不改 `tokenizer` / `role_rules` / `scheduler` 取词 / `semantic scoring` / `family` / `collapse` / `online_type` 主参数；
- 词级通过**空格预分词输入**走现有主链获得（已证零器官改动）；参数常量只读、不改；
- corpus adapter 沿用 PERF-STABLE-BASE-1 的只读 staging 契约（`weilan/language_ingress/corpus_adapter.py`）；
  本站新增的"进料"只发生在**测量 runner 内部**：层1 校准走 `scheduler.step`（full 对照），层2 primary 走
  measurement-mode 复刻 `_ingest_online` 的 `TypeOccurrence` 构造喂 `OnlineTypeFormer.ingest`（§6.0），两者与
  adapter staging 分离；measurement-mode 与 full 在小 N 由 §6.1 等价牙绑定；
- 测量只读结构计数，不写回、不优化死刑线信号。

## 12. 实现入口与边界（本申报不实现）

拟新增（冻结后实现）：

```text
weilan/lab/m6b_scale_deathline_pilot_1.py        （三层 runner：层1 full scheduler 校准 + 等价牙、层2 measurement-mode
                                                   event ledger + r_birth/lambda/excess、7-arm parameter band、两 order、
                                                   runner-owned SQLite delta checkpoint、退出码裁决、manifest+hash）
weilan/lab/m6b_scale_deathline_pilot_1_check.py   （§10 全部 mutation 牙；tiny fixture + provider/order/state-digest/
                                                   checkpoint-resume 真实坏路；入 FAST，正式长跑不入日常 run_all）
specs/M6B_scale_deathline_pilot_1_design.md       （本文；冻结后补交付记录四节）
```

层1 canonical state digest 基准在冻结时连同语料去重、固定 log-grid、7-arm parameter band、两 order、
`BUDGET_WALL` 与 SQLite schema 一并写死并入 manifest；正式大跑工件 gitignored、可重放重建。

## 13. 整改后预注册裁定（原五项未决已收束）

1. **secondary**：移交后站；本站仅 primary，不下载/引入 UD 真值。
2. **parameter band**：采用 §5 的 cross-shaped 7 arms；weight 与实际 cluster-open threshold 分开扫。
3. **BUDGET_WALL**：草案值采用单 trajectory 12h、RSS 12 GiB、整站 96h；actual Leipzig 10k calibration 只负责
   提前判断能否在墙内继续，不得跑后改墙。
4. **命名**：保留 `M6B-SCALE-DEATHLINE-PILOT-1`，维持 ROADMAP M6b 血统。
5. **操作性阈值**：保留 `ρ_flat=0.50 / ρ_lin=0.80 / K_HF=50`，副 K 为 `{30,100}`；明确 ρ 不是统计显著性。

冻结前只读语料可行性预检（不含 embedding / clustering，不是结果）：去重后前 10k/30k/100k `N_sent` 对应
`T_occ=205474/619558/2064929`，`V_hf(K=50)=672/1943/5004`；K=100 在 10k 已有 256 个 surface，三档均非空。
这些数字冻结时由正式 runner 重算、hash 入 manifest，预检本身不作裁决。

## 14. 考前申报状态

```text
design_draft（未冻结）
pilot_only_no_terminal_verdict
primary = post_entry_stable_birth_rate（事件率，非 ΔS_hf；横轴 log10(N_sent)）
primary_null = at_risk_exposure + vocab_growth + excess_structure
parameter_band = 7 arms；K={30,50,100} same-trajectory readout；order={original,deterministic_hash}
run_mode = measurement_mode + canonical full-scheduler equivalence + provider fail-closed
checkpoint = runner-owned SQLite delta + one-shot/resume bit-equivalence
main_scale = fixed log-grid 10k/15k/22k/30k/46k/68k/100k N_sent
escalation_earned_by_signal（terminal verdict 留给后续 ≥1 数量级站）
corpus = single_source_leipzig_word_level, segmentation_as_observation_organ
zero_organ_change
```

本轮只完成设计整改，**没有**自行冻结或改 `PROJECT_CONTROL.json`。项目方明确下令冻结后，才把本稿标为
authoritative spec、更新路由并进入实现。
