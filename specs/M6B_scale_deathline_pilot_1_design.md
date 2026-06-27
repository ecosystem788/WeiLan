# M6B-SCALE-DEATHLINE-PILOT-1 设计（词级 Leipzig news 上的 M6b 死刑线 pilot）

状态：**考前申报草案（design draft，未冻结、未实现）**。本文是动工前的预注册；实现、运行、裁决均在冻结之后。

归属：

```text
M6B-SENSE-WALL 线已终结（REACHABILITY-1/2 皆 exit C；主病灶=upstream unit debt，详 DECISIONS 2026-06-26）
→ M6B-PERF-STABLE-BASE-1（completed：纯语义无关地基 + 只读 corpus adapter staging + single-N profile harness）
→ M6B-SCALE-DEATHLINE-PILOT-1（本站：词级真实语料上正式敲第一下 M6b 死刑线，只出 pressure 不出终审）
→ （由 pilot 信号授权）规模终审站（≥1 个数量级跨度、threshold 带过关、Heaps null 过关 → terminal verdict）
```

性质：这是微澜**第一次正面敲自己的核心赌注**——ROADMAP 的 M6b 预注册死刑线：

> **高频层结构数随 N 是衰减收敛（「竞争-崩溃产生语义」存活），还是线性不衰减（被证伪，触发停止规则）。**

本站是 **pilot，不是终审**：在可行 N 上立硬测量管线、看第一段斜率，产出 `pressure / inconclusive / promising`，
**绝不产出 terminal falsification**。终审规模由 pilot 信号**挣得**后另立站。

本设计吸收前窗口审计抓出的两只幽灵——**参数（threshold）** 与 **词典/Heaps**——把它们写进预注册护栏，否则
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

在**词级 Leipzig 单源新闻**上、用现有主链（零器官改动），测**高频层结构的边际新建速率随 N 的斜率**，
并把它放在 **threshold 鲁棒带** 与 **vocab/Heaps null** 两道护栏内读，得出 `promising / deathline_pressure /
inconclusive_*` 之一。**不出终审、不画氛围地图、不改任何语义器官。**

## 2. 回答什么 / 不回答什么

回答（pilot 级，可砍死）：
- 在可行 N（已证 30k 可跑）上，高频层结构的**边际新建速率**是否随 N **衰减**，且**衰减快于词表自身增长**；
- 该结论在**预注册参数带内是否稳定**（不被一档 threshold 翻号）；
- 次要：留出词的**粗角色/粗类**能否被结构信号预测、打赢 random null 与 frequency-only null。

不回答（移交终审站 / 不属本站）：
- terminal「证伪 / 不证伪」裁决（需 ≥1 数量级跨度 + 全护栏过关，本站统计功效不足，见 §6）；
- 1M 全量审判；残余 `N^1.5` 存储斜率的 perf 拆解（属规模/perf 线，本站只把墙当窗口终点）；
- 任何需要改 tokenizer / role_rules / scheduler 取词 / collapse 的"修复"（零器官改动是铁律）。

## 3. 主测量（primary）——预注册定义，事前钉死

### 3.1 为什么不是累计数：append-only 下"峰后坍缩"测不到

本体是 **append-only 在线类型形成，collapse 器官未建**（SENSE-WALL 全程零假设）。累计 `type_count` /
`cluster_count` 天然单调，拿它去等 ROADMAP 字面的"达峰-坍缩"会**问错问题**。append-only 下唯一能收敛的量是
**新建速率**：老吸引子能否吸收新 occurrence，使"新建高频簇"的速率随 N 下降。

### 3.2 primary 指标定义

```text
高频层（high-frequency layer）：
  surface 的累计 occurrence_count 首次越过 K_HF 时"进入"高频层。
  K_HF 预注册为绝对阈值（不随 N 漂移），主值 K_HF = 50，
  鲁棒副值 {30, 100} 同跑；主值定结论，副值翻号 → inconclusive（见 §5 同款规则）。

结构数 S_hf(N)：
  截至处理到第 N 个 occurrence 时，归属于"已进入高频层之 surface"的
  stable 簇数量（OnlineCluster.stable，即 lineage span ≥ STABLE_MIN_SOURCES）。
  provisional（未 stable）簇只作 secondary 图，不进 primary。

边际新建率 r(b) ＝ ΔS_hf / Δlog10(N)：
  按 log10(N) 分箱（见 §6 阶梯），逐箱计 S_hf 增量除以该箱 log-跨度。
  r 是本站 PRIMARY，S_hf 累计曲线只作 secondary 展示。
```

`type_count` / `cluster_count` / `relation_count` 累计值、provisional 簇数：全部记录、入 manifest，但
**只作 secondary**，不得当 primary 报结论。

### 3.3 "斜率弯了 / 没弯" 的判据（事前定，不跑完挑）

设首箱率 `r_first`、末箱率 `r_last`（按 §6 阶梯的最低/最高可用 log 箱）。绝对结构率比 `q = r_last / r_first`：

```text
q ≤ ρ_flat（预注册 ρ_flat = 0.50，且 r 单调非增）        → 绝对结构率显著衰减
q ≥ ρ_lin （预注册 ρ_lin  = 0.80）                       → 绝对结构率近似不衰减（线性嫌疑）
ρ_flat < q < ρ_lin                                       → inconclusive_short_span（功效不足，不判）
```

**但绝对率衰减还不够定 promising**——必须过 §4 的 vocab null。

## 4. primary 的 null：Heaps / 词表增长，事前钉死（吸收 P3）

自然语言词表本身按 Heaps 定律 ~N^β 无界增长；**结构数增长可能只是新词不断出现，不是语义不收敛**。且
Leipzig 的预分词来自**固定词典的分词器**，词级也有顶（≈词典规模），**收敛可能是词典饱和、不是微澜竞争收敛**
——这是字级"几千字封顶"的高配同款 confound。故 primary 必须与 vocab 增长对照：

```text
同时记录并入 manifest（逐箱）：
  V_all(N)   distinct surface 累计数
  V_hf(N)    已进入高频层的 distinct surface 累计数
  r_struct(b) = ΔS_hf / Δlog10(N)        （= §3.2 的 r）
  r_vocab(b)  = ΔV_hf / Δlog10(N)        （高频层词表的 Heaps 速率）
  ratio(b)    = S_hf / V_hf              （每高频词承载的结构数）

促性判据（事前）：
  仅当 结构率衰减快于词表率（r_struct 的 q  <  r_vocab 的 q），
  且 ratio(b) 不随 N 单调上升，
  才允许把绝对率衰减读作"微澜的收敛"。
  若 S_hf 与 V_hf 同步增长（ratio 平或升）→ promising 不成立，记 vocab_bounded（收敛不可归因给竞争）。
```

raw-char / 无空格语料只作**退化基线对照**（预期天然有界、平凡收敛），**不作 primary 判据**。

## 5. threshold 鲁棒带：参数不许决定结论（吸收 P1）

ATTRIBUTION-0 已证簇总 1222→632 只靠拧 symbolic。故**单参数点的任何斜率结论都可被一句话打穿**。预注册：

```text
baseline 参数点 = 当前冻结常量（W_EMBEDDING / W_SYMBOLIC 与 cluster-open 阈值，
  实现时从 type_clusters 读出并记入交付记录，不在本站改这些常量）。
robustness 带 = 对 symbolic 权重对称取 baseline ± 2 档（归一保持 embedding = 1 − symbolic），
  共 5 个参数点；阈值常量同 baseline。具体网格值在冻结时写死、入 manifest。

裁决规则：
  primary 的定性结论（promising / deathline_pressure / inconclusive_short_span）
  必须在 5 个参数点 + {K_HF 主副值} 上 全部一致；
  带内任一翻号 → exit = inconclusive_threshold_sensitive（不许挑一档报）。
```

这不是"乱调参选好看的"——恰相反，是**禁止参数决定结论**：只有结论对参数稳健，才算数据自己在说话。

## 6. 跑法、N 阶梯、撞墙、升级（吸收 P5 + 用户规模裁定 + measurement-mode 框算）

核心原则:**死刑线问的是"`OnlineTypeFormer` 高频层结构边际新建率会不会收敛",不是"JSON/checksum/snapshot 能不能陪它跑到 100k"。前者是理论刀口,后者是工程墙。** 故本站 **100k 是承诺的主目标(30k 已跑过、不能再缩成"有空加跑"),但只指 deathline primary 的 measurement-mode,不指完整 semantic pipeline 的全持久化长跑。**

### 6.0 measurement-mode 契约(本站 primary 跑法,事前钉死)

primary 结构数从 `OnlineTypeFormer.clusters / _pending / _seen` **内存现成读**(§3.2),不靠全持久化:

```text
measurement-mode 路径(lab-side primary measurement runner):
  tokenizer(空格预分词) → TypeOccurrence → OnlineTypeFormer.ingest → 读 clusters
  逐里程碑读 S_hf / V_hf / cluster counts / RSS / wall-clock,周期 checkpoint(只在 milestone 落盘)。
  不做每 PERSIST_INTERVAL 帧全持久化;不做每 RECLUSTER_INTERVAL 帧 type_store 全快照;不跑每帧 recall 探针。

性质声明(必须写入 manifest 与交付记录):
  本站 primary 测的是 OnlineTypeFormer 的结构增长,不是完整 semantic pipeline 输出;
  measurement-mode 是只读测量路径,不产生语义裁决,不替代 full pipeline。
```

依据(已验证,非假设):`scheduler._ingest_online`（`weilan/runtime/scheduler.py:455`）把每帧 `(index,text,tokens)`
构造成 `TypeOccurrence` 喂 `self._online.ingest(...)`,**clustering 决策只用 occurrence 的 embedding 质心 +
symbolic jaccard,kernel 竞争 / recall / slot 结果均不回流进 online former**。故 OnlineTypeFormer 的结构是
**occurrence 流的纯函数**,measurement-mode 与 full scheduler 的 `_online` 在同序同输入下应逐位一致。

### 6.1 measurement / full-scheduler 等价牙(吸收 ChatGPT;防"另起炉灶")

measurement-mode 绕开 scheduler 单跑 `OnlineTypeFormer`,必须证明测的是**同一个器官**:

```text
在 1k / 3k / 10k 上,measurement-mode 的 OnlineTypeFormer cluster signal
(total_clusters / stable 簇数 / per-surface cluster counts / member counts)
必须与 full scheduler._online 逐位对齐;
任一不齐 → exit = blocked_engineering(measurement runner 漂出本体,先修对齐再测)。
```

对齐后才有资格说 100k measurement-mode 测的是微澜本体结构,不是另造的东西。

### 6.2 三层阶梯(吸收 ChatGPT)

```text
层1 calibration / full-scheduler sanity:  1k / 3k / 10k
    用 full scheduler(或等价对照)证明 measurement-mode 读到同一 OnlineTypeFormer 结构(= §6.1 等价牙)。
层2 baseline deathline runner:            10k / 30k / 100k
    measurement-mode 跑 primary。30k 是旧锚点,100k 是本站主目标。
层3 checkpoint policy:                     周期 checkpoint,只在 milestone 落盘。
    manifest 记 runtime / RSS / cluster counts / vocab counts / threshold·K_HF 配置 / corpus hash。
50k = feasibility / wall-localization waypoint:
    100k 能跑则 50k 只作中继、不单独成判据;100k 撞墙则补 50k 定位墙在哪。
```

按 log10(N) 分箱算 r:10k→100k 给 1 decade。**功效仍按 pilot 计**——最多支撑 pressure,不出 terminal verdict(§2)。

### 6.3 threshold 带的 N 分层采样(吸收 ChatGPT;防护栏自压垮)

§5 的 5 参数点 × K_HF 主副值若机械地在 100k 全跑(15 组合)会把 100k 拖死。改分层:

```text
30k:  完整 threshold 带 × K_HF 主副值(鲁棒性结论在此 N 建立)。
100k: 仅 baseline 必跑。
pilot verdict = 30k full robustness + 100k baseline 一致。
仅当 100k baseline 产生 promising / deathline_pressure 候选,
  或 100k baseline 与 30k 带结论"翻号"(threshold 敏感性可能 N-依赖)时,
  才补跑 100k 关键边界参数,而非默认 15 组合。
```

这既保住 P1(参数不许决定结论:鲁棒带在 30k 全做、100k 翻号即触发补跑),又不让护栏把 100k 跑死。

### 6.4 WALL capability 使用声明(吸收 ChatGPT;runner 必须显式)

```text
1. primary measurement 用 OnlineTypeFormer 的内存结构信号(§6.0);
2. 1k/3k/10k 与 full scheduler._online 对齐(§6.1);
3. 100k baseline 走 measurement-mode,不走每步全持久化;
4. 周期 checkpoint 若落盘,必须显式用 SQLite delta / type row-diff,不用 JSON 全写;
5. 若确需 full scheduler long-run,必须显式启用 active_window_frames 与 recurrence_externalized;
6. 禁止用默认 JSON backend + full snapshot 跑 100k 后再声称"性能墙不允许"。
```

### 6.5 撞墙 = 窗口终点,不是证据(吸收 P4,修正前窗口"撞墙=数据")

存储 `N^1.5`(全管道)是**预算天花板**,与结构数曲线无关:即便结构在收敛,存储照样撞墙;`N^1.5` 不是 bug,
过得了"排除工程故障"护栏却**仍非死刑线证据**。所以:

```text
信号永远是"撞墙之前那段 r 斜率",不是墙本身。
撞 BUDGET_WALL 且斜率尚不足判 → exit = inconclusive_budget_wall(不是 deathline_pressure);
  此时 30k 不得视为 completed,只能输出 inconclusive_budget_wall 并记录撞墙前斜率。
撞墙来自 manifest/checkpoint/IO/adapter/缓存 bug → exit = blocked_engineering(工程故障修,结构增长不修)。
```

### 6.6 框算依据与升级授权(用户要的"大胆"机制)

本地 perf 工件(`memory_store/post_wall1c_geography.json`,post-WALL-1c,1k/2k/5k,语义零位移;gitignored 运行物,
冻结时由 runner 重测,不当永久事实)框算:全管道总墙钟 ≈ N^1.75(store ≈ N^1.86,占 ~67%,checksum/snapshot/
backend_write 为超线性主 driver),外推 100k ≈ 20–55h(= STATE 所谓"不可行")。**但 store 那 67% 几乎全是持久化
/校验/快照——measurement-mode 周期落盘后,活循环(kernel+online+recall)≈ N^1.55,100k ≈ 7–10h 一夜跑;内存非墙
(RSS 峰值 ~765MB 且 1k–5k 持平、per-sentence 递减)。** 故 100k 现实可达,前提是走对路(§6.0)。具体墙钟以 §6.2
层1 实测为准,不把框算小时数写死为事实。

升级授权:不现在拍 1M,让 pilot 信号**挣**到:

```text
若 10k→100k 段在 threshold 带内稳定、打赢 vocab null 后 仍呈强线性(q ≥ ρ_lin) →
  exit = deathline_pressure,且交付记录显式授权下一站投存储优化、把跨度推到 ≥1 数量级做 terminal verdict。
若已现明显衰减(promising) → 收敛已露,无需为冲 1M 烧存储;升级非必需。
```

斜率清晰在弯 → 不必烧钱;斜率顽固线性 → 这顽固本身就是授权砸钱的强坏信号。两端都不需要现在勇敢,需要曲线先说话。

## 7. 语料（用户专问；这站真正的难处，不是脚注）

```text
主语料  = Leipzig zho_news_2007-2009_1M，预分词空格，单源新闻；不换、不混多源、不引 jieba。
单位    = whitespace pre-segmented（tokenizer 直接 text.split()，零器官改动，已证）。
退化基线 = 同语料去空格后的 raw-char 版，仅作对照，不作 primary。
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
5. N 阶梯从"去重后固定顺序"切片；顺序与切法事前钉死，不跑完挑（order-sensitivity 是微澜已知毛病）。
```

### 7.3 已知缺点（写进申报，不假装没有）

新闻体裁偏置；外部分词器/词典饱和 confound（靠 §4 拆）；可能有近重复（只报告）；非通用语义全貌。
**换语料只会带来新缺点（许可/格式/清洗/多分词器/体裁混杂/下载稳定性）；第一刀单源最干净。**

## 8. 次要测量（secondary）——粗角色/粗类打 null，不抢 primary

```text
任务   = 预测留出词的粗角色 / 粗类别（coarse role / category）。
null   = 必须同时打赢 random null 与 frequency-only null，否则不算语义沉淀。
真值来源（事前钉死，防循环）：
  ground truth 取自 lab/考试侧的外部来源（如 UD/树库小样本或独立标注），
  只进 lab ledger、绝不进 learning signal；
  禁止用 role_rules 自己的输出当真值（=自己预测自己的循环论证）。
裁决从属：primary 不存活（结构不收敛）时，secondary 再漂亮也可能是频率幻觉/局部拟合/语料偏差，
  故 secondary 永不单独翻盘 primary。
```

## 9. 退出码（预注册，互斥，事前钉死）

```text
promising
  绝对结构率显著衰减（q ≤ ρ_flat 且单调非增），且 结构率衰减快于 vocab 率、ratio 不升，
  且 threshold 带 + K_HF 主副值全一致。微澜收敛迹象成立（pilot 级）。

deathline_pressure
  绝对结构率近似不衰减（q ≥ ρ_lin）、相对 vocab null 无优势，且 threshold 带稳定。
  强坏信号（pilot 级 pressure，非终审）；交付记录授权下一站推 ≥1 数量级做 terminal verdict（§6.4）。

vocab_bounded
  绝对结构率衰减，但 S_hf 与 V_hf 同步（ratio 平或升）——收敛不可归因给竞争，可能是词典饱和。

inconclusive_short_span
  ρ_flat < q < ρ_lin：跨度/功效不足以判向（§3.3）。

inconclusive_threshold_sensitive
  primary 结论在 threshold 带或 K_HF 副值内翻号（§5）——参数决定了结论，不算数。

inconclusive_budget_wall
  撞预算墙、斜率尚不足判（§6.3）；非 deathline。

blocked_engineering
  撞墙来自 manifest/checkpoint/IO/adapter/缓存 bug（§6.3）；工程故障，修后重跑。
```

**砍死线**：本站任何路径都**不得**emit terminal「证伪/不证伪」；任何把 structure_growth 当 perf 低效"修掉"的
动作、任何改语义器官换斜率的动作，scope check 必红。

## 10. 杀死测试（mutation；每检查须演示会失败）

```text
- 把 primary 偷换成累计 type_count（而非边际率 r） → primary-definition check 必红（§3.1）。
- 只跑单一 threshold 点就报斜率结论（跳过鲁棒带） → threshold-band-required check 必红（§5）。
- 报 promising 却没过 vocab null（S_hf 与 V_hf 同步仍称收敛） → heaps-null-required check 必红（§4）。
- 把撞预算墙 / N^1.5 读成 deathline_pressure → wall-not-evidence check 必红（§6.3）。
- 本站 emit terminal falsification（越权终审） → pilot-only check 必红（§2/§9）。
- 改 tokenizer / role_rules / scheduler 取词 / collapse / online_type 主参数 → forbidden-organ check 必红。
- secondary 用 role_rules 自身输出当真值 → circular-truth check 必红（§8）。
- 跑完挑 K_HF / 挑 N 切法 / 挑参数档 → post-hoc-pick check 必红（§3.2/§5/§7.2）。
- corpus adapter 出现写入语义主链路径 → staging-isolation check 必红（沿用 PERF-STABLE-BASE-1 牙）。
- measurement-mode cluster signal 在 1k/3k/10k 与 full scheduler._online 不齐却继续报 primary → measurement-equivalence check 必红（§6.1）。
- 用默认 JSON backend + 每步全持久化 / full snapshot 跑大 N 后声称"性能墙不允许" → wall-capability check 必红（§6.4）。
- 撞 BUDGET_WALL 却把 30k 标 completed（而非 inconclusive_budget_wall + 撞墙前斜率） → budget-wall-honesty check 必红（§6.5）。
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
                                                   primary（OnlineTypeFormer 直喂）、逐箱计 r_struct/r_vocab/ratio、
                                                   threshold 分层采样、周期 checkpoint(SQLite delta)、退出码裁决、manifest+hash）
weilan/lab/m6b_scale_deathline_pilot_1_check.py   （§10 全部 mutation 牙：primary-definition / threshold-band /
                                                   heaps-null / wall-not-evidence / pilot-only / forbidden-organ /
                                                   circular-truth / post-hoc-pick / staging-isolation /
                                                   measurement-equivalence / wall-capability / budget-wall-honesty；入 FAST）
specs/M6B_scale_deathline_pilot_1_design.md       （本文；冻结后补交付记录四节）
```

层1 等价牙的对齐基准（full scheduler._online cluster signal）在冻结时连同语料切片/去重/threshold 网格 /
`BUDGET_WALL` / 周期 checkpoint 间隔的具体数值一并**写死并入 manifest**；正式大跑工件 gitignored、可重放重建。

## 13. 待项目方裁定（冻结前的未决问题）

1. **secondary 真值来源**：UD 中文树库小样本是否可获取/许可？若暂不可得，secondary 是否降为"仅 primary、
   readout 留待数据到位"——不让 secondary 拖住 primary 主路。
2. **threshold 带步长**：symbolic ±2 档的具体网格值（实现时从冻结常量推），是否需项目方点头。
3. **BUDGET_WALL 数值**：wall-clock / 峰值内存上限按本机实测定，需用户给一个可接受的单次 pilot 预算。
4. **命名相位**：沿用 `M6B-` 还是改 `M6C-` 作新相位标签（仅改名、不改设计）。
5. **ρ_flat=0.50 / ρ_lin=0.80 / K_HF=50**：这三个预注册阈值是否采纳，或由项目方改定（改后即冻结，不再跑完调）。

## 14. 考前申报状态

```text
design_draft（未冻结）
pilot_only_no_terminal_verdict
primary = marginal_new_high_freq_type_rate（非累计数，从 OnlineTypeFormer.clusters 内存读）
primary_null = heaps_vocab_growth
threshold_robustness_band_required（30k full / 100k baseline 分层采样）
run_mode = measurement_mode（OnlineTypeFormer 直喂 + 周期 checkpoint），with measurement/full-scheduler 等价牙
main_scale = 100k（承诺主目标，measurement-mode；非全持久化长跑）；30k 旧锚点；50k wall-localization waypoint
escalation_earned_by_signal（terminal verdict 留给后续 ≥1 数量级站）
corpus = single_source_leipzig_word_level, segmentation_as_observation_organ
zero_organ_change
```

§13 五问获裁、阈值与网格钉死后，本草案可冻结为 authoritative spec 并进入实现。
