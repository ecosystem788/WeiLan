# M6B-SENSE-COLLAPSE-PILOT-1 设计（把义项形成接到已建的 kernel 守恒崩溃环）

状态：**考前申报草案（design draft，未冻结、未实现）**。本文是动工前的预注册；实现、运行、裁决均在冻结之后。
本轮**没有**自行冻结或改 `PROJECT_CONTROL.json`；项目方明确下令冻结后，才标 authoritative、更新路由、进入实现。

归属：

```text
M6B-SENSE-WALL 线已终结（REACHABILITY-1/2 皆 exit C；主病灶=upstream unit debt，详 DECISIONS 2026-06-26）
→ M6B-PERF-STABLE-BASE-1（completed：纯语义无关地基 + 只读 corpus adapter staging + single-N profile harness）
→ 原 scale-first / birth-rate deathline 规划（specs/M6B_scale_deathline_pilot_1_design.md，design_draft，从未冻结为 authoritative station）暂停/废止：append-only 基质对赌注不可判；其语料/checkpoint/provider 工程件留存复用
→ M6B-SENSE-COLLAPSE-PILOT-1（本站：把义项形成接到 kernel 已建的守恒竞争-崩溃-重组环，在小语料上测它产不产出真结构，只出机制信号、不出终审）
→ （由本站信号授权）规模/MDL/跨域守恒耦合等后续站
```

性质：这是微澜**第一次正面把语义层接到内核动力学环**，不是建崩溃器官——**崩溃环已建**（见 §3 已核实事实），本站只做内核契约 §11/§13 早已预留的**投影接线 + 杀死测试**。本站是 **pilot**：产出 `collapse_does_real_work / collapse_vacuous / deflates_to_baseline / inconclusive_*`，**绝不产出 terminal「吸引子理论证伪/验证」**——理由见 §2。

证据指针：

- 路线与死刑线：`ROADMAP.md`（M6b 段）；SCALE 转向裁决：`DECISIONS.md`（2026-06-26）
- 内核长期契约：`weilan/kernel/KERNEL-PRINCIPLE-CONTRACT.md`（§2 attractor 准入、§4-8 算子、§11/§13 投影边界）
- 理论根本表述：`theory/元寂计划.md`（守恒/受限生成、寡头环、无内无外）
- 被取代站：`specs/M6B_scale_deathline_pilot_1_design.md`（其语料/checkpoint/provider 工程件本站复用）

## 1. 一句话目标

把同 surface 的义项簇**投影为 kernel 的 q 承载 Carrier**，用 occurrence→义项的匹配作 kernel `CompetitionOperator` 的 support 项，让**已建的** `run_kernel_cycle_contract` 读崩溃就绪、`apply_kernel_collapse_regroup_path` 执行带守恒/反复活/trace 不变式的分裂；在**小语料 + 已知多义 surface** 上测：这样产出的义项是否 **(A) 自由竞争下不回弹、(B) 自读出自稳、(C) 同时打赢 append-only 与既有 symbolic split 两条基线**——还是**退化（deflate）**。**不改 kernel 算子内部、不重写崩溃、不出终审。**

## 2. 回答什么 / 不回答什么

回答（机制 pilot 级，可砍死）：

- 把语义层接上 kernel 守恒崩溃环后，**分裂出的子义项在后续自由竞争下能不能存活**（不立刻重合并）；
- 系统对已知多义 surface 的**自读出**（召回/预测）是否随处理量**自稳**（无声 churn↓、自报置信↑）；
- 这套"接 kernel"是否**严格优于**两条基线：(a) `online_type` append-only 最近质心；(b) `type_carrier` 既有 symbolic-threshold 2+2 split——只有 full > 两基线，"接 kernel"才算加了真东西。

不回答（移交后站 / 不属本站）：

- terminal「竞争-崩溃吸引子理论证伪/验证」——本站被测路径仍只覆盖**嵌入感觉器官下游 + 单 surface 竞技场**，且统计功效仅 pilot 级（§7 阈值是操作性效应阈值，非显著性）；
- 规模死刑线（10⁶ 高频层斜率）——本站只在小 N 验机制，规模留待信号挣得后另立；
- 无参数 MDL 崩溃判据——本站**沿用 kernel 既有 attractor-switch 判据**（最小先行），MDL 化为后续 refinement（理由 §4.4）；
- 跨 surface 预算结清 λ / 跨域预算耦合 / 语义漂移慢变量——属"守恒是否全局真实"的后站，本站只做**单 surface 竞技场**；
- 改 tokenizer / role_rules / scheduler 取词 / 嵌入 provider 的任何"修复"。

**砍死线**：本站任何路径都不得 emit terminal 理论裁决；不得改 kernel 算子内部公式换结果；不得把分裂回弹/退化读成"理论被证伪"。scope check 必红。

## 3. 已核实的代码现状（预注册审计层，事前钉死；不冒充、不假设）

冻结时由 step-0 audit 在 clean HEAD 重核并 hash 入 manifest。当前（本草案撰写时）已读源码核实：

```text
已建（kernel 内，本站复用、禁止重写）：
  ExistenceBudget（existence.py）          守恒 q：normalize 重分配到 sum=total_q；check_conserved。
  run_kernel_cycle_contract（cycle.py）     读路径：carriers→守恒 CompetitionField→operator authority→CollapseGateDecision。
  apply_kernel_collapse_regroup_path        应用路径：释放 holder q、发 CollapseEvent+TraceState、造 regroup 候选、
    （collapse_regroup_path.py）            归一守恒，并强制 max_q_reduced / entropy_not_decreased / q_conserved，
                                            否则 raise。trace：lineage_refs + weak_seed_allowed + direct_holder_allowed=False。
  CompetitionOperator/OligarchDetector/      readout/decision/contract 级算子；support 项（field_match/structural/
  CollapseGate/RegroupContractReader         recurrence）是 operators.py 明文预留给语义层的接缝。
    （operators.py）

已建但不在本站主路径（作基线/参照，不复用其判据；本草案撰写时已直接读到，但 GitHub 未同步、跨工具可能看不到 → step-0 audit 必在 clean HEAD 复核路径与存在性）：
  weilan/language_ingress/type_carrier.py   ProvisionalTypeCarrier + detect_split_candidate + apply_split_decision：内容分裂（苹果
                                            fruit/company），symbolic-threshold、toy 2+2、无 q 守恒、不接 kernel、不在 scaling 路径。
                                            step-0 audit 证其在 clean HEAD 存在则作 baseline-b 只读复用；不存在则本 pilot 内新增 tiny lab baseline(仅对照)。

缺口（本站新增代码所在；只在 lab/语义投影层，不动 kernel 内部）：
  1. 投影接缝：义项簇 ↔ kernel Carrier(q)；occurrence→义项匹配 → CompetitionOperator 的 field_match support。
  2. 内容相干的崩溃：kernel 把 holder 的"预算"裂成匿名候选，本站需把它绑定到 holder 成员的相干子簇
     （借 type_carrier 式内容划分思路，但归 kernel 的守恒/反复活不变式管）。
  3. online_type（scaling 义项路径）当前**完全不接** kernel 算子（不 import kernel；scheduler._ingest_online 只喂 OnlineTypeFormer，
     kernel 竞争/recall 不回流）——本站只在**独立 lab 投影 runner** 内接，不改 online_type 主路径（最小侵入）。
```

step-0 audit 必须重核上述每一条仍成立；任一条与源码不符 → exit = `blocked_engineering`（先对齐再测）。

## 4. 接线设计（预注册，事前钉死）

### 4.1 投影：义项 → Carrier

每个 surface 是一个**竞技场**。该 surface 当前的每个义项簇 c 投影为一个 `Carrier`：

```text
carrier_key = f"sense:{surface}:{cluster_id}"
q           = 该义项的存在份额（见 4.2）
signature   = 义项血统签名（lineage refs：parent trace / open frame / member occurrence refs 摘要）
source_ref  = surface 竞技场 id
active      = True
```

观察层（occurrence、member_refs）保持 append-only：occurrence ref 永不重编号；崩溃只重编号**义项** carrier（与 元寂计划 line 68-69 一致，与 [[weilan-append-only-on-trial]] 的收口一致——append-only 对观察成立、对义项结构不成立）。

### 4.2 q 来源 = occurrence 匹配作 competition support，kernel 做守恒重分配

来一个 occurrence o（surface s）：

```text
1. runner 先 build_kernel_competition_field（读 carrier.q，ExistenceBudget 归一），再显式调
   read_kernel_operator_authority(..., field_matches=field_match(o,·))——field_match 是语义层提供的 support 项，走 CompetitionOperator。
   注意 field_matches 不接 run_kernel_cycle_contract（它不吃该参数），必须直接接 authority 读数。
2. kernel 只给权威读数（advantage / ranked / conserved_q_transfer_ready），**不提供"挪 q"的写入函数**；lab 投影 runner 据该 readout
   执行预注册的 q 更新（亮的吸暗的），并用 ExistenceBudget.normalize/check_conserved + mutation 牙证明 q 守恒。
   分工钉死：kernel = 权威读数 + collapse/regroup 不变式；runner = 语义投影层的 q 写回。q 永远 sum=1，新义项不免费开（破 append-only 免费开簇）。
3. o 被 advantage 最高的义项吸收、更新质心与有界成员蓄水池（见 4.5）；被迫吸收低匹配 o → 该义项 pressure 上升（误配压力，喂 PressureState）。
```

### 4.3 崩溃/重组 = 调 kernel 已建路径，本站只补"内容相干"

```text
读：runner build field → read_kernel_operator_authority(field_matches=...) → CollapseGateDecision（kernel 既有 attractor-switch 判据）。
应用：collapse_ready 时调 apply_kernel_collapse_regroup_path——它已强制 q 守恒 + max_q↓ + effective_count↑ + entropy↑ + trace 弱保留，
  但它生成的是**按 regroup_candidate_count 平均分 q 的匿名候选**（regroup:{step}:{index}:{holder}），**不知道 holder 成员按内容怎么分**。
分工钉死：kernel 负责"旧身份断 + q 守恒 + trace 弱保留 + 分布更分散"；**runner 负责 post-bind**——把这些匿名候选对应到 holder
  成员蓄水池的相干子簇（子义项）。**内容相干分裂是 lab runner 的 projection-bind，不是 kernel 自带能力。**
  子划分占位方法（如最大方差轴/2-means）入 §5 相图（换规则翻号则 inconclusive）。
```

### 4.4 为什么不现在上无参数 MDL（最小先行）

本站**沿用 kernel 既有 collapse 判据**（oligarch_score / attractor-switch），不引入 MDL。理由：(1) 最小侵入、先证"接上 kernel 能不能产出真结构"这件最便宜的事；(2) MDL 化是判据 refinement，应在机制接通且不退化后另立；(3) 避免一次性堆太多新机制（违 总原则 #2/#3）。kernel 既有判据自带参数（如 `oligarch_score>0.55`、`collapse_threshold` 兼容位）——这些是 **kernel 契约参数，不许本站 per-result 调**；其敏感性按 §5 相图读。

### 4.5 受限生成 = 有界蓄水池（顺带守工程预算）

每义项只留**有界成员蓄水池**做分裂依据，不留全部 member_contexts（元寂计划 line 33-34 明列记忆容量为有界预算）。这同时使内存有界——避免 SCALE 站担心的 append-only 无界 member_contexts 墙。蓄水池容量是预注册参数，入 §5 相图。

## 5. 判据：理论盈余必须能输（吸收前讨论；parameter 当相图不当门）

本站不要求"结论对参数不变"（那是注定落空的姿态）。改为**双层输出**（吸收用户裁定）：

```text
adjudication_status：对"接 kernel 是否加了真东西"可判 / 不可判。
scientific_finding ：参数相图拓扑（broad_basin / fine_tuned / degenerate / irregular）等科学发现，即便不可裁决也记录。
```

三道 primary 判据（全部 lab-side 标签只作事后审卷，不进信号通路；合宪法第3条 + 无内无外）：

```text
J1 不回弹存活（re-merge survival）：
   对已知多义 surface，kernel 判定并应用的每次分裂，在后续自由竞争 K 步后，子义项质心不回到 parent ε 邻域、
   q 不重并回单一寡头。每个该裂的分裂都回弹 → 崩溃是空的。
   **分两增量**：(i) mechanism-level（受控可分向量、无 provider，隔离机器 vs 表示）——分离 fixture 须 collapse 触发且
   survives（q 保留 + 质心分离 + 标签分配纯度），homogeneous fixture 须不触发；(ii) real-embedding J1（真 provider、
   真多义语料）属后续增量。**已落 (i) 并通过**（见 `weilan/lab/m6b_sense_collapse_pilot_1.py: j1_re_merge_survival`、
   check 两齿）：受控分离 fixture `collapse_fired=True / survives=True`，homogeneous `collapse_fired=False`——
   机制层崩溃**非空**且有选择性；(ii) 未做，不冒充。

J2 自读出自稳（self-readout stability）：
   在共分类划分（co-classification partition）上测，非 sense-id；按"可准入离散事件归因"算稳定性——
   合法 collapse/absorption（事件有据 + 过 kernel 不变式 + 不回弹）不进分母，无声漂移进分母。
   分短/长滞后两尺度（短滞后该稳=快变量；长滞后可漂=慢变量）；按自报 q 间隔置信加权（低置信抖动不罚）。
   随处理量：无声 churn↓ 且 置信↑ = 活的收敛；置信↓/万物相融 = 死的归零（判为非此收敛）；churn 不降 = 无吸引子。

J3 退化双 null（deflation）：
   full（接 kernel）必须严格优于 (a) append-only online_type、(b) symbolic-split baseline（type_carrier 若 step-0 audit 证存在则复用其判据，否则 tiny lab baseline），在 J1+J2 上。
   只有 full > 两基线，"守恒竞争 + 崩溃 + trace" 这套盈余才算兑现；否则该缩回基线。
   额外尸僵防护：append-only 的"零事件=零 churn"是僵直不是收敛，J2 须配"先经事件重组、再自稳"的二段判据，
   不准用 frozen 稳定冒充 converged 稳定。
   **J3(i) mechanism-level（受控向量）已跑，finding = `deflation_leaning_or_tie`，full 未胜 append-only**（见
   `j3_deflation_null`、check `j3_deflation_null_fair_and_deterministic`——该齿只守 null 的公平性+确定性，**不**把
   "full 胜"设为通过条件）：separable fixture 两者皆 recover（tie）；diffuse confound 上 full purity 0.875 <
   append-only 1.0（append-only 胜，T=0.4）。病灶 = 一次性 2-means post-bind 对歧义成员的种子错误、自由竞争锁死——
   **正是理论预警的 regroup 划分 DOF 软肋**。**结论：本机制层未清除 deflation，full 的盈余尚未兑现。** 且受控向量上
   无法（不靠 post-hoc 调）构造出 append-only 单阈值全失败的 confound（incremental append-only 在受控数据上很鲁棒）。
   故 J3 的真正战场是 **real-embedding 真多义（ATTRIBUTION-0 单阈值困境真实存在处）= J3(ii) 后续增量**；若要让 full 赢，
   改 post-bind 必须**预注册、不得调到赢**。
```

parameter / 占位规则相图：子划分规则、蓄水池容量、kernel 契约参数的副值，构成相图轴；候选 verdict 在要求的相图点上须一致，翻号 → `inconclusive_parameter_sensitive`（双层：同时记 phase topology）。order（original / deterministic hash）翻号 → `inconclusive_order_sensitive`。

## 6. 语料（预注册要求；精确选定留至冻结）

```text
要求（非具体文件，冻结时定并 hash 入 manifest）：
  - 词级或干净分段（避免 SENSE-WALL 的 char 级退化；symbolic 项在 char 级会废）；
  - 已知多义 surface + lab-side sense 标签（只审卷，不进信号）；每 surface 足够 occurrence 触发崩溃；
  - 分两层：layer-1 = 极小已知多义 fixture（如 苹果 fruit/company 类，几个 surface）跑 J1 + kernel 不变式（最便宜杀手锏）；
            layer-2 = ~1k 干净语料跑 J2 + J3。
候选来源（冻结时裁定其一/组合）：
  - corpus/controlled_small_semantic_corpus_20_6/（含多义分裂组，受控）；
  - PERF-STABLE-BASE-1 已 stage 的 Leipzig 词级只读切片（复用其 corpus adapter）；
  - 必要时新建极小 word-level 多义 fixture（lab fixture，非新语料站）。
不换嵌入 provider；provider fail-closed（精确 st 模型，hash_fallback/缺失 → blocked_engineering），沿用 SCALE 草案 §6.0 的 provider fail-closed 写法。
```

## 7. 退出码（预注册，互斥，事前钉死）

判定顺序钉死：

```text
0. step-0 audit 不符 / provider fallback / kernel 不变式 raise / IO 故障          → blocked_engineering
1. J1/J2 必需分母为 0、有效箱不足、方向落入数值容差带                              → inconclusive_null
2. 子划分规则 / 蓄水池 / kernel 副参数翻号                                         → inconclusive_parameter_sensitive（+phase topology）
3. order 翻号                                                                       → inconclusive_order_sensitive
4. J1 通过（分裂存活不回弹）且 J2 活的收敛 且 J3 full>两基线                        → collapse_does_real_work
5. J1 大面积回弹（该裂的分裂自由竞争下重合）                                        → collapse_vacuous
6. J1/J2 成立但 J3 full 不优于基线（盈余没兑现）                                    → deflates_to_baseline
7. 以上皆不满足 / 信号混合                                                          → inconclusive_short_span
```

```text
collapse_does_real_work   接 kernel 后产出自由竞争存活、自读出自稳、且严格优于两基线的义项结构。
                          机制级正信号（pilot，非理论终审）；交付记录授权下一站（MDL 化 / 跨 surface λ / 规模）。
collapse_vacuous          kernel 该裂的分裂自由竞争下普遍重合——崩溃在语义层产不出真结构。强坏信号（pilot 级）。
deflates_to_baseline      机制能跑通但不优于 append-only / symbolic split——盈余（守恒+崩溃+trace）未兑现，该缩回基线。
inconclusive_*            功效/参数/顺序/分母不足以判向。
blocked_engineering       audit 不符 / provider / kernel 不变式 / IO 故障；修后重跑，不读结构结论。
```

## 8. 杀死测试（mutation；每检查须演示会失败）

```text
- 本站重写/绕过 kernel 守恒或崩溃公式（不调 apply_kernel_collapse_regroup_path 而自造分裂） → kernel-authority check 必红（§3/§4.3，违 §13）。
- 新义项免费开簇（不走守恒重分配）→ conserved-open check 必红（§4.2）。
- 把分裂回弹（J1 失败）读成 collapse_does_real_work → re-merge-survival check 必红（§5 J1）。
- J2 在 sense-id 上测、或把合法事件改动算进 churn 分母、或用 frozen 稳定冒充 converged → self-readout-stability check 必红（§5 J2）。
- 跳过 J3 双 null 直接报正信号，或 full 不优于基线仍报 collapse_does_real_work → deflation-null check 必红（§5 J3）。
- 观察层 occurrence ref 被重编号（把 append-only 误施于义项之外）→ observation-append-only check 必红（§4.1）。
- 本站偷偷引入 MDL 判据或跨 surface λ（越本站范围）→ scope-creep check 必红（§2/§4.4）。
- 改 tokenizer/role_rules/scheduler 取词/嵌入 provider → forbidden-organ check 必红（§2）。
- 跑完挑参数档/挑 order/挑 K → post-hoc-pick check 必红（§5）。
- emit terminal 理论裁决 → pilot-only check 必红（§2）。
- step-0 audit 与源码不符仍继续测 → audit-fail-closed check 必红（§3）。
- lab-side sense 标签进入 field_match / 竞争信号 → label-isolation check 必红（§5，宪法第3条）。
```

## 9. 零内核改动 + 隔离纪律

- **不改 kernel 算子内部**（competition/oligarch/collapse/regroup 公式、ExistenceBudget、不变式）——本站是消费者；
- 本站**新增代码**只在 lab 投影 runner + 语义投影接缝（义项↔Carrier、field_match support、内容相干子划分占位）；
- **不改 online_type / type_carrier 主路径**（在独立 runner 内接 kernel，最小侵入；两基线就地复用其现状作对照）；
- corpus 走 PERF-STABLE-BASE-1 只读 staging 契约；provider fail-closed 沿用 SCALE 草案 §6.0；
- 测量只读结构与事件，不写回、不优化信号；lab-side 标签只审卷不入信号通路。

## 10. 实现入口与边界（本申报不实现）

拟新增（冻结后实现）：

```text
weilan/lab/m6b_sense_collapse_pilot_1.py        （投影 runner：义项↔Carrier 接缝、field_match support、调 kernel cycle/collapse 路径、
                                                  内容相干子划分、J1/J2/J3 判据、两基线对照、相图、退出码裁决、manifest+hash）
weilan/lab/m6b_sense_collapse_pilot_1_check.py   （§8 全部 mutation 牙；tiny fixture + kernel 不变式/回弹/退化/标签隔离真实坏路；入 FAST）
specs/M6B_sense_collapse_pilot_1_design.md       （本文；冻结后补交付记录四节）
（可能）weilan/language_ingress/ 内一个只读投影模块——若接缝逻辑超出 lab，须再申报，不在本稿擅自扩。
```

step-0 audit 基准、语料精确选定、子划分占位规则、蓄水池容量、相图轴、order 规则在冻结时一并写死并入 manifest。

## 11. 考前申报状态

```text
design_draft（未冻结）
pilot_only_no_terminal_verdict
premise_corrected：kernel 守恒崩溃环已建（existence/cycle/collapse_regroup_path 已核实），本站=投影接线+杀死测试，非建器官
primary = {J1 re-merge survival, J2 self-readout stability(event-attributed, id-invariant), J3 deflation double-null}
baselines = append-only online_type + symbolic type_carrier split（full 须严格优于两者）
kernel_use = 调 apply_kernel_collapse_regroup_path（守恒/反复活/trace 已由 kernel 强制）；不重写 kernel
collapse_criterion = kernel 既有 attractor-switch（最小先行；MDL 化移交后站）
scope = 单 surface 竞技场；跨 surface λ / 跨域耦合 / 规模 / MDL 移交后站
parameter = 相图不当门；双层输出（adjudication_status + scientific_finding/phase_topology）
zero_kernel_change + observation_append_only + label_isolation
escalation_earned_by_signal
```

本轮只完成设计草案，**没有**自行冻结或改 `PROJECT_CONTROL.json` / `DECISIONS.md` / `ROADMAP.md`。项目方下令冻结后再动路由与账本。

## 交付记录（探索性增量收口；本站 concluded，未入回归网）

本站按用户裁定作**探索性增量收口**：J1 机制通、J3(i) deflation-leaning 已诚实封存；**不入 run_all、不改
`PROJECT_CONTROL` status 为 in_progress、不出 terminal 裁决**。靶心移交 `M6B-CROSS-SURFACE-BUDGET-PRECHECK-0`
（单 surface 测不到全局受限生成盈余；详 DECISIONS 2026-06-27）。

### 改动清单
- `weilan/lab/m6b_sense_collapse_pilot_1.py`：投影 runner——step0_audit、义项↔Carrier 投影、守恒竞争写回
  （kernel 读 advantage + ranked winner、runner 写 q、`ExistenceBudget` 证守恒）、kernel-routed 崩溃
  （调 `apply_kernel_collapse_regroup_path`）、内容相干 post-bind（2-means + trace_key/candidate_key 弱血统 +
  空 child degenerate 守卫）、J1 re-merge survival、J3 deflation 双 null（`append_only_recovery`/`j3_deflation_null`）。
- `weilan/lab/m6b_sense_collapse_pilot_1_check.py`：8 齿（step0 / 守恒竞争 / kernel-routed / spec 守栏 /
  J1 两齿 / post-bind 检测 / J3 公平+确定）。**standalone 通过，未入 run_all**（按用户“不急落网”）。
- `specs/M6B_sense_collapse_pilot_1_design.md`：本文（源码事实收紧版 + J1/J3 finding）。

### run_all 尾部
本站 check **未入 run_all**（探索性，回归网维持 43/7/50）。standalone：
`python -m weilan.lab.m6b_sense_collapse_pilot_1_check` → RESULT: PASS（8 齿）。

### 变异输出
- J1 separable：`collapse_fired=True / survives=True`（purity 1.0、质心分离）；homogeneous：`collapse_fired=False`。
- post-bind 检测：identical 向量暴露空 child（degenerate 守卫生效）。
- J3：separable `tie`（full 1.0 / append-only 1.0）；diffuse confound `append-only 胜`（full 0.875 /
  append-only 1.0）→ `verdict=deflation_leaning_or_tie`。check 齿只守 null 公平+确定，**不**以 full 胜为通过条件。

### 未决问题
- **single-surface 测不到 full 真正盈余**（全局受限生成是跨 surface 现象）→ 移交 PRECHECK-0 → CROSS-SURFACE-BUDGET-PILOT-1。
- 一次性 2-means post-bind 是 J3(i) 软肋（理论预警的 regroup 划分 DOF）；改 post-bind 若要做须**预注册**、不得调到赢。
- J3(ii)-A（单 surface 真嵌入）性价比低、易掉 representation debt，**不做**；真刀是跨 surface B。
