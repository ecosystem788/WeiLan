# M6B-STRUCTURE-CANDIDATE-COMPETITION-0 设计（结构候选进内核竞争 · stage-1 最小命运闭环）

状态：**考前申报草案（design draft，未冻结、未实现）**。本文是动工前的预注册；实现、运行、裁决均在冻结之后。
本轮不自行冻结、不改 `PROJECT_CONTROL.json` 的 status、不进入实现；项目方下令冻结后才进入实现。

归属：

```text
M6B-STRUCTURE-ENCODING-PROBE-0（completed）：静态 local-anchor → 背景 PPMI/IDF 二阶 → 加权 Jaccard 到 16M token 仍 flat_dead
  （AUC≈0.50），全局预算粒度 PILOT 不获授权。失败诊断：键绑死局部位置 + 多义词自身画像被排除 + 75% 通用扩展稀释；
  根因不是"结构无信号"，是"把语义降格成静态相似度"——数据结构当了裁判，没当候选生成器。
→ 章转向（theory/转向.md + DECISIONS 2026-06-27）：(1) 接上 kernel 守恒竞争-崩溃-重组环；(2) 嵌入逐步退场。
  数据结构负责呈现差异，内核负责治理差异（差异出生→竞争→胜出→沉淀→召回→反馈→崩溃→重组）。
→ M6B-STRUCTURE-CANDIDATE-COMPETITION-0（本站 = stage-1）：建**最小完整命运闭环**——occurrence → 结构提案 →
  候选 carrier → kernel 守恒竞争 → 无参数 MDL 崩溃 + 带 trace 重组 → 自读出稳定性。只验**机制命题**。
→ stage-2 `…-BUDGET-COUPLING`（跨 surface 影子价 λ + 注入耦合测试，守恒是否全局真实）——本站不做。
→ stage-3 规模 + 嵌入退场 N 曲线 + M7 预算自调节——本站不做。
```

性质：**机制接线站（wire-not-build），不是新编码站。** kernel 守恒竞争-崩溃-重组环**已建**（`existence`/`cycle`/
`collapse_regroup_path`，强制反复活不变式），缺口是 `online_type`/`type_carrier` **没接它**——本站补的是接线，不是动力学。
PROBE-0 已经证明"再聪明的静态 Jaccard"是死路；本站把数据结构**降格成候选生成器**，把"什么算同义"的裁判权**交还
kernel**：同义不再由相似度定义，而由"反复被同一 carrier 成功解释且该 carrier 没因内部冲突崩溃"定义（动态归属史，非静态相似度）。

证据指针（含本轮亲验的 kernel API 行号，防假设）：

- 前站失败诊断：`specs/M6B_structure_encoding_probe_0_design.md`（交付记录）、`DECISIONS.md`（2026-06-27）
- 理论链（元寂计划 → 守恒竞争 → q/MDL 崩溃/trace → 自读出度量 → 预算自调节）：`theory/转向.md`
- kernel 已建、缺口是接线非建造：`STATE.md`（速览）、`ROADMAP.md`（转向二）、`weilan/kernel/KERNEL-PRINCIPLE-CONTRACT.md`
- kernel 竞争入口（已验）：`weilan/kernel/operators.py:120` `CompetitionOperator`，`:154`
  `total_advantage = q_advantage + structural_support + recurrence_support + field_match − pressure_penalty − void_penalty`；
  支持 map 入参 `structural_supports/recurrence_supports/field_matches/void_penalties`（`:130-133`，`Dict[str,float]` keyed by carrier）
- kernel step / 守恒（已验）：`weilan/kernel/step.py` `KernelStepInput` + `run_kernel_step`，`carrier_delta` 合并、Σq normalize
- 崩溃重组路径 + §7 反复活不变式（已验）：`weilan/kernel/collapse_regroup_path.py:241`
  `max_q_reduced = post_max_q < pre_max_q`、`effective_count_not_decreased`、entropy；`apply_kernel_collapse_regroup_path`；
  `run_kernel_collapse_regroup_dry_run`（用于不回弹测试）
- 退场是 N 曲线、不是本站（嵌入退场记忆）：`weilan/...memory/weilan-next-chapter-structural-encoding-line` 等四条记忆

## 1. 一句话目标

在 1k 量级、几个**已知多义 surface** 上，把 occurrence 流作为 difference 信号喂进 kernel 已有的
`CompetitionOperator`/`CollapseGate`/`collapse_regroup_path`，`online_type` 降为投影/读出层，验证一个**机制命题**：
**kernel 守恒竞争 + 无参数 MDL 崩溃 + 带 trace 重组，是否在自读出稳定性上严格优于两条 null（append-only 免费开簇 /
去-trace 纯 MDL），并展示标准非参聚类给不出的三样盈余（离散崩溃事件 + 可测 trace + 先组后稳）。** **不验嵌入退场，不上规模，
不建跨 surface 预算，不建 WIR 主链。**

## 2. 回答什么 / 不回答什么（两命题必须分开——这是本站不踩 PROBE-0 旧坑的关键）

本站只押**命题一（机制）**，明确不押**命题二（器官退场）**：

回答（机制命题，单 surface 即可给答案的盈余）：

- **崩溃产不产真东西**：每个 MDL 判该裂的分裂，自由竞争下是重新合并（崩溃空转）还是稳住分开且自读出变好？
- **trace 兑不兑现**：带 trace > 去-trace，在自读出稳定性上成立吗？还是 trace 是多余结构、该砍？
- **内核加不加值**：full 是否严格打赢 append-only 与 去-trace 纯 MDL 两条 null？打不赢就 deflate、就认。

不回答（移交后 stage / 不属本站）：

- **嵌入能不能退场**（= structure-only 可分性随 N 追平 blended）：这是 **stage-3 的 N 曲线**，本站嵌入**在**、不测退场；
- **守恒是不是全局真实**（跨 surface 注入耦合）：**stage-2 的 λ 影子价**；
- 任何规模裁决、M7 预算自调节、最终理论裁决。

**为什么必须拆**：PROBE-0 把"机制产真结构"和"嵌入退场"揉成一团，嵌入一关就冷启动饿死、撞第五次表示债，机制做了什么全被盖住。
**要干净看见内核，先把传感器从变量里拿掉**——故本站给内核**强输入**（嵌入在），退场留给挣得起的 N 曲线。

## 3. 四个核心对象（lab 侧；不上 WIR 主链）

```text
StructureProposal   来自 occurrence 的结构证据（非最终语义）：
                    surface / occurrence_ref / target_token_index / 局部锚点(邻接·窗口) / role-candidate 多重集 /
                    embedding_ref（冷启动通道，见 §5）/ source_trace / proposal_hash
CandidateCarrier    某 surface 竞技场内的解释候选；投影成 kernel `Carrier`（普通 q 载体）。维护：
                    carrier_key(sense:surface:cN) / occurrence_refs / accepted_evidence_keys / conflict_keys /
                    recurrence_count / lineage_refs / bounded_reservoir(分裂用充分统计量，见 §6) / trace_parent
SupportMaps         把当前 occurrence 对每个 candidate 的影响翻译成 kernel 已有四口（§5 来源纪律约束）：
                    structural_supports / recurrence_supports / field_matches / void_penalties（Dict[carrier_key,float]）
ProjectionReceipt   每条 occurrence 进入后的可审计账：候选如何生成、support 给了谁、advantage 如何排序、q 如何转移、
                    是否 collapse、winner 绑了谁、§7 不变式过没过、失败归因、标签有没有泄漏。
                    —— 这是"先活再立法"的活体记录；稳定字段日后才提升成 WIR relation/object，本站不提升。
```

## 4. 每条 occurrence 的闭环（映射到已验 kernel 算子，online_type 退为读出层）

每个 surface = 一个 arena，义项候选 = carrier，共享守恒预算 Σq_c=1。来一条 occurrence `o`：

```text
1 匹配     每 candidate 算对 o 的契合 → field_matches            （§5 来源：嵌入通道 + symbolic 上下文重叠）
2 竞争     run_kernel_step(KernelStepInput) 按 advantage 守恒挪 q  → CompetitionOperator（operators.py:154）
           亮吸暗；查 total_q_preserved
3 吸收+压力 winner 吸 o、更新 reservoir；若 o 契合低却被迫收下     → pressure 累积（误配压力）
           （best-but-bad），该 carrier pressure += 残差
4 寡头检测 dominance × persistence × suppression × stagnation     → OligarchDetector
5 崩溃门   无参数 MDL：裂 ⟺ L(c1)+L(c2)+Δmodel < L(c)            → CollapseGate / CollapseGateDecision（§6）
6 崩溃+重组 沿占位分裂规则裂 c→c1,c2；q 守恒；旧身份不延续、新号；  → apply_kernel_collapse_regroup_path
           c1,c2 带 trace_parent（弱约束，非 holder）              （§7 不变式硬校验）
7 再竞争   回 1
```

**合规线（契约 §13 不绕过 kernel）**：q 分配、holder、pressure、collapse gate **全由 `run_kernel_step` /
`apply_kernel_collapse_regroup_path` 做**；runner **不自写"谁赢"公式**、不在 kernel 外写 q（违则 kernel-authority 牙红）。
新 candidate **不免费得 q**——只能经 `carrier_delta` 进 step 后归一化、或由崩溃释放预算而来；总 q 恒守恒。

## 5. 嵌入的位置（决定 B：在，但作一路有界差异通道，非相似度权威）

```text
嵌入在 stage-1 —— 但只作 SupportMaps 的一路 difference 通道，与 symbolic 上下文重叠并排，绝不单独当"什么算同义"的裁判。
来源纪律（J2 诚实的命门）：full 与两条 null 喂【完全相同】的原始差异信号（嵌入通道 + symbolic 通道）；
  full 与 null 的【唯一】差别 = kernel 那层动力学（守恒竞争 + MDL 崩溃 + trace）。
  → 任何只让 full 多看一路信号、或把 sense 标签焊进 support 的做法，support-provenance 牙必红。
退场不在本站证明：嵌入贡献 vs 结构贡献随 N 此消彼长是 stage-3 N 曲线；本站固定单一 N、不读退场。
```

为什么在：(a) 整条 M6B 撞了四次"传感器太弱"，嵌入出 + 1k → 第五次冷启动饿死、盖住机制；(b) 退场闸照样有效，因为 null
吃同一份嵌入、被减掉了；(c) 不背叛创世——错的是嵌入当**权威**（0.7 定义同义），不是嵌入作**通道**；本站正把它从权威降为通道。

## 6. 无参数 MDL 崩溃门 + 编码方案（决定 A：钉死"无参数"背后藏的那个编码）

"无参数"只在**给定编码方案后**成立；不钉编码就是把任意性偷渡进来。预注册：

```text
两部码（two-part code），over carrier 的 bounded_reservoir 充分统计量（不留全部 member_contexts，受限生成→有界内存）：
  L(c) = L_model(c) + L_data(members | c)
    L_data = Σ_member  −log P(member 的 symbolic 上下文特征 | c 的多项式画像)     （数据在模型下的码长）
    L_model = (carrier 参数个数) × ½·log(n_c)                                    （BIC 型模型代价）
  Δmodel = 多声明一个 carrier 的固定 bit 代价（= 一次区分的"价格"占位；其全局影子价 λ 留 stage-2，本站为常数）
  裂 ⟺ L(c1) + L(c2) + Δmodel < L(c)
唯一自由度 = 编码族本身（事前声明、入 manifest）。纪律：跨【预注册的几个合理编码族】跑相图；若 verdict 翻号 → inconclusive，
  不许看结果后挑编码族。崩溃门**不拧阈值**——它算"这次分裂省不省 bit"，不是选一个 threshold 替数据发言。
对照 kernel 五因子 collapse_pressure：作 MDL 的启发式快速包络，两者同向；MDL 为原理核心、五因子为近似。
```

## 7. trace 最小版 + §7 反复活不变式（决定：分层 + 不变式，不靠"继承少"）

崩溃打破的是**义项层**身份，**观察层永远 append-only**（occurrence_ref 永不重编号）——这一刀同时收口
[[weilan-append-only-on-trial]]：建 collapse **不违反** append-only，两者活在不同层；血统穿过崩溃仍可查
（occurrence 稳定 + 义项带 trace_parent 链）。

```text
最小版只建三样，trace 一律【只做出生初值 + 血统指针，零持续作用力】：
  lineage_id  → lineage/审计：纯记账，对竞争零作用力，永远安全
  weak_seed   → 只定 c1/c2 出生质心初值；出生后对 parent 零回复力，随后自由竞争漂走
  §7 不变式   → 一次 regroup 合法 ⟺ ①Σq(children)=q(parent) ②max q(children)<q(parent)（形式化"非复活"）
                ③entropy(children)>entropy(parent) ④自由竞争 K 步后子簇质心不回 parent ε 邻域（不回弹，用 dry_run 测）
不建（高危入口，单列后续假设，等确实因缺它失败再加）：sibling-affinity / 任何 trace 持续作用力。
双 null（trace 兑现判据）：full 必须打赢 (a) append-only 免费开簇 (b) 去-trace 纯在线 MDL；
  只有"带 trace > 去 trace"在自读出上成立，trace 才算盈余；否则 trace 多余，砍。
```

## 8. 主测量：自读出稳定性 + 盈余三签名（无内无外，零外部标签）

度量在系统**自身**读出上做，不用外部 partition 评分（合 元寂计划"无内无外"，且躲开"标签污染信号通路"墙）：

```text
划分尺（对 id 重编号不变）：同 surface 的一对 occurrence "同义吗" = co-classification partition（ARI/VI），不盯 sense-id。
事件归因（离散性盈余 → 让稳定性可测）：
  一次重分类【合法】 ⟺ 能归因到一个被记录、且过准入（§7 不变式 + MDL 划算 + 不回弹）的离散事件（WirEvent 级）；
  一次重分类【churn】 ⟺ 两事件间无声发生（嵌入噪声/顺序效应/边界抖动）。
  自读出稳定性 = 1 − 无声重分类 / 全部重分类     （合法 collapse/absorption 不进分母；滥发事件过不了准入，堵"假报满分"）
分层（守内部量）：短滞后(近窗)须高度稳定（快变量），长滞后允许漂（慢变量）；只在系统自报高置信（top 与次席 q 差大）处追究不稳。
先组后稳（防 append-only 用尸僵冒充收敛）：合格收敛 = "先经事件重组、然后自稳"二段式；
  只稳不组 = 尸体（append-only churn≈0 假满分），只组不稳 = 混乱，先组后稳 = 寡头环。
盈余三签名（理论对非参聚类的独有盈余，全部能输）：
  ① 离散性：有没有可定日期的锐利崩溃跳变（vs 平滑优化）
  ② trace：崩溃产物携不携带母体可测痕迹、§7 不变式守得住（vs 随机 order 噪声）
  ③ 先组后稳：自读出在事件后自稳（vs 无界 churn / 置信坍塌）
```

## 9. 双 null 退场闸（allow-to-lose——本站的资产）

```text
full              = proposal + kernel 守恒竞争 + MDL 崩溃 + trace 重组 + q 写回
null-a (append)   = online_type 免费开簇 append-only（吃同一嵌入+symbolic）
null-b (no-trace) = 同 full 但去掉 trace（lineage/weak_seed 全去），纯在线 MDL 分裂
full 算"加了真东西" ⟺ 在自读出稳定性 + 先组后稳 + 盈余三签名上【同时】严格胜 null-a 与 null-b，且 q 守恒/标签隔离/order 稳。
否则如实判 deflate。**带着"它可能第五次 deflate"进场**：theory/转向.md 自承，若见平滑/无痕迹/各义项粒度独立，
  理论就该缩回非参聚类——这是允许的，能输才是这一站的资产；不能输的建造是仪式接线。
```

## 10. 语料（预注册要求；精确选定留至冻结）

```text
probe（已知多义，小、固定、有标签只审卷）：苹果/小米/市场/资本/流/bank 系，沿用预分词 fixture（tokens + target_token_index，
  机器门 tokens[target]==surface），每义 ≥ K_min 真句；1k 量级，不追大背景 N（PROBE-0 已证大背景不自动分义）。
正对照（关键——给崩溃一个能赢的靶子）：构造一段【append-only 注定过合】的 sense-drift 流：让同 surface 两义经渐变中介句
  相接，使最近簇 append-only 链式吞并成一团（可证地 overmerge）；崩溃的活就是把它打散复原两义。
  预注册"append-only 在此流上 overmerge 度量"为对照基线；无此对照，嵌入在 + 干净数据大概率 deflate（append-only 已够好）。
  正对照只用 surface identity 构造，sense 标签只事后审卷，绝不入流/编码/support。
顺序：原序 + 若干固定 seed 排列；趋势用跨顺序读数；翻号 → inconclusive_order_sensitive。
provider fail-closed：provider_kind 须精确为 st:…MiniLM-L12-v2；hash_fallback/加载失败/identity 缺失 → blocked_engineering。
```

## 11. 退出码（预注册，互斥，事前钉死）

```text
0 kernel 不变式/provider/IO/audit/标签隔离任一失败                                  → blocked_engineering
1 不同顺序翻号                                                                       → inconclusive_order_sensitive
2 proposal 对分义无有效支持，kernel 无米下锅（support 近随机）                       → candidate_signal_dead
3 每 occurrence 都开新候选、复现不足、雪花仓库                                       → overfragmented
4 carrier 持续吞异义 occurrence，pressure/collapse 未生效                            → overmerge_persists
5 collapse 发生但子簇自由竞争下重合/退化（崩溃空转）                                 → collapse_vacuous
6 full 能跑但不优于 null-b 去-trace 纯 MDL                                           → deflates_to_static
7 full 不优于 null-a append-only                                                     → deflates_to_append_only
8 full 在自读出+先组后稳+盈余三签名上严格胜双 null，且守恒/隔离/order 稳            → competition_adds_real_work
```

授权 stage-2 ⟺ `competition_adds_real_work`（机制挣到资格，才轮到跨 surface λ）。其余皆停在本站如实归因，不外推、不洗绿。

## 12. 杀死测试（mutation；每检查须演示会失败）

```text
- kernel-authority：support 必须经 CompetitionOperator 的 support map 入竞争；runner 自写 winner 公式 / 在 kernel 外写 q → 红。
- q-conservation：新增候选不得免费开 q；任何 carrier_delta 进入后 Σq 必守恒；free q creation → 红。
- support-provenance：full 与双 null 必须吃同一组原始差异信号；让 full 多看一路 / sense 焊进 support → 红。
- label-isolation：sense 标签只进 metric/审卷；进 proposal/support/field_match/candidate creation 任一 → 红。
- collapse-nonvacuous：喂 MDL 判该裂的分裂，自由竞争（dry_run）下若重合 → 必判 collapse_vacuous，不许算正信号。
- anti-resurrection(§7)：构造一次产出 q≈parent 子簇的分裂 → 必违 §7 max_q↓、必被驳回（复活）。
- no-rebound：构造"该裂但会回弹"的流 → 子簇 K 步内缩回合并时，必不报正信号。
- trace-deflation：full 不优于 null-b 去-trace → 必判 deflates_to_static，不许靠"接了 trace"自动算赢。
- append-deflation：full 不优于 null-a → 必判 deflates_to_append_only。
- snowflake：每 occurrence 开新候选、复现不足 → 必判 overfragmented。
- overmerge：正对照过合流上，carrier 长期吞异义且 collapse 不生效 → 必判 overmerge_persists。
- silent-churn：把一次无事件的无声重分类塞进序列 → 必进自读出不稳分母（不被"假报满分"吞掉）。
- append-only-corpse：null-a 的 churn≈0 不得被读成收敛；缺"先组后稳"二段 → 必不算合格收敛。
- mdl-encoding-phasediagram：换一个预注册编码族令 verdict 翻号 → 必判 inconclusive（不许看结果挑编码）。
- split-rule-phasediagram：换占位分裂规则令 verdict 翻号 → 必判 inconclusive（分裂自由度诚实暴露）。
- order：原序与 seed 顺序翻号 → 必不报正信号。
- scope-creep：改 kernel/online_type/type_carrier 主路径 / 写 stable memory / 上 WIR 主链 / 建 sibling-affinity / 上规模 /
  建跨 surface λ → scope 牙必红。
```

## 13. 零器官改动 + 隔离纪律 + 边界（机器与人共守）

- **kernel 只读不改**：走 `run_kernel_step` / `apply_kernel_collapse_regroup_path` 既有入口，不改 `weilan/kernel/` 一行；
- **online_type / type_carrier 主路径不改**：本站新增的是 lab 侧投影 runner，让 online_type 退为读出层的**对照接法**，不动其主路径；
- **观察层 append-only 不破**：occurrence/member_refs 永不重编号；只义项层 collapse；
- **WIR 缓建**：先 `ProjectionReceipt`（lab），证明命运链有用再立法成 WIR——先活再立法，遵宪法第 2 条不为概念建造；
- **规模/跨 surface λ/嵌入退场 全部留后 stage**：本站固定单 N、单 arena 内 Σq=1（只是规范，非预算）；
- **不建高危件**：sibling-affinity / trace 持续作用力 / 自定义 collapse（绕 kernel）一律不建（契约 §13）；
- tokenizer/role_rules/provider/lexicon 不改；lab sense 标签只审卷不入信号。

## 14. 实现入口与边界（本申报不实现）

拟新增（冻结后实现）：

```text
weilan/lab/m6b_structure_candidate_competition_0.py        （四对象 + per-occurrence 闭环投影到 run_kernel_step/
                                                            collapse_regroup_path；无参数 MDL 门 + bounded reservoir；
                                                            trace 最小版 + §7 不变式校验；自读出稳定性 + 盈余三签名；
                                                            双 null；ProjectionReceipt + manifest/hash；provider fail-closed）
weilan/lab/m6b_structure_candidate_competition_0_check.py    （§12 全部 mutation 牙；tiny 合成 fixture 真坏路；
                                                            standalone，按现行分层规则暂不入 run_all，待 fork 落网）
corpus/m6b_structure_candidate_competition_0_probe_set.jsonl （probe oracle，预分词 tokens + target_token_index，sense 只审卷）
corpus/m6b_structure_candidate_competition_0_overmerge_stream.jsonl （append-only 注定过合的正对照 sense-drift 流）
specs/M6B_structure_candidate_competition_0_design.md        （本文；冻结后补交付记录四节）
```

精确 K_min、N、MDL 编码族与 Δmodel、占位分裂规则、reservoir 容量、§7 的 K/ε、自读出 lag/置信阈/划分参数、顺序 seed 于冻结写死并入 manifest。

## 15. 考前申报状态

```text
wire_not_build_mechanism_claim_only_no_retirement_no_scale_no_cross_surface_budget
claim = stage-1 机制：kernel 守恒竞争 + 无参数 MDL 崩溃 + 带 trace 重组，自读出上是否严格胜双 null + 展示盈余三签名
NOT-claim = 嵌入退场（stage-3 N 曲线）/ 守恒全局真实（stage-2 λ 注入）/ 规模 / M7
embedding = IN，但仅作一路 difference 通道（非权威）；full 与双 null 吃同一信号，唯一差别 = kernel 动力学
primary = 自读出稳定性（co-classification + 事件归因无声 churn + 先组后稳 + lag/置信分层，零外部标签）+ 盈余三签名（离散/trace/先组后稳）
nulls = {append-only 免费开簇, 去-trace 纯 MDL}；allow-to-lose（可能第五次 deflate，能输是资产）
mdl = 两部码 over bounded reservoir，唯一自由度=编码族（事前声明 + 相图，翻号则 inconclusive）；崩溃门不拧阈值
trace = 最小版 lineage_id + weak_seed + §7 反复活不变式（max_q↓/entropy↑/不回弹 dry_run）；观察层 append-only 不破
corpus = 1k probe + append-only 注定过合的正对照流（给崩溃可赢靶子）
exits = {competition_adds_real_work, deflates_to_static, deflates_to_append_only, candidate_signal_dead,
         overmerge_persists, overfragmented, collapse_vacuous, inconclusive_order_sensitive, blocked_engineering}
authorizes_stage2_only_if = competition_adds_real_work
kernel_read_only · online_type_demoted_to_readout · observation_append_only · WIR_deferred(lab ProjectionReceipt first)
no_sibling_affinity · no_scale · no_cross_surface_lambda · provider_fail_closed
```
