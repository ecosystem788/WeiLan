# STATE — 已测真相

最后验证：2026-06-27，M6B-STRUCTURE-ENCODING-PROBE-0 正式三顺序×5N 运行完成；16 齿 standalone check、layout、
project-control 通过，不入回归网。既有快层最近完成基线为 31/31；本次串行复验触及 10 分钟工具时限，未取得新 verdict，
待终端执行 `python -m weilan.lab.run_all --jobs 4`。
下架前最近一次全网完整验证为 2026-06-26 的 50/50。
回归网：本体-regression 只增不减；实验/站验证结题下架（DECISIONS 2026-06-27）。快层 31 / 性能层 7 / 全网 38。
<!-- doc_check:run_all_fast=31 perf=7 full=38 -->
<!-- project_control:station=M6B-STRUCTURE-ENCODING-PROBE-0 -->

本文件只保存当前可依赖的测量事实、路线位置与开放缺口。设计归 `specs/`，裁决归
`DECISIONS.md`，详细运行流水归 `logs/`，当前行动路由归 `PROJECT_CONTROL.json`。

## 速览（防遗忘，2026-06-27）

- **kernel 守恒竞争-崩溃-重组环已建**且强制反复活不变式（`existence`/`cycle`/`collapse_regroup_path`）；
  `online_type`/`type_carrier` 未接它——M6b 崩溃缺口曾判为**接线非建造**（本段曾误判“未建”，故立此速览）。
  **2026-06-28 再修正**：试接时查实现成崩溃门只读 q-分布形状、活体复算会崩**健康同质结构**（内容盲，设计如此，`operators.py:62`/
  `step.py:272`），且 MDL/内容分裂/残差压力在 kernel API 层不可接——故缺口**非纯接线，是五因子 vs MDL 的理论选择**；详 DECISIONS 2026-06-28。
- **结构编码 PROBE 已结题且未授权后站**：冻结的 per-occurrence PPMI/IDF 二阶稀疏关系特征在 16M token 仍近随机；
  g1=`exposure_insufficient`，g2/g3=`flat_dead`，所有粒度 `pilot_authorized=false`。`next_station=null`，等待 fork。
- 上游表示债仍是反复撞的墙（R1/R2/PRECHECK-v0）；本次只否定冻结特征族，不证明所有结构编码不可能。
- 探索站 `M6B-SENSE-COLLAPSE-PILOT-1`（J1 通 / J3(i) deflation-leaning）、`M6B-CROSS-SURFACE-BUDGET-PRECHECK-0`
  （v0=representation_debt）已收口，未入回归网。

## 当前路线

- 当前站 `M6B-STRUCTURE-ENCODING-PROBE-0`（`completed`，2026-06-27，结构编码 N 曲线诊断）：
  72 条显式预分词 probe、真 MiniLM、Leipzig 1M 句背景，original/seed17/seed43，N=1M→16M token。T2
  blended-pairwise AUC median=0.9241；T3 终点 g1=.4958、g2=.5125、g3=.5106。g2/g3 有 5/6 surface 过暴露门但
  0/6 过 AUC=0.75+bootstrap 下界硬门，故 `flat_dead`；g1 支持不足。全局预算粒度 PILOT 不获授权。16 齿 standalone
  通过，未入回归网。详 `specs/M6B_structure_encoding_probe_0_design.md` §11、`DECISIONS.md`（2026-06-27）。
- 已完成站 `M6B-CROSS-SURFACE-BUDGET-PRECHECK-0`（`completed`，2026-06-27，跨 surface 全局预算可行性预检）：
  v0 实跑（真 MiniLM provider，72 句 synthetic_natural_fixture，边界尺 q10/q90）verdict = **representation_debt**
  ——仅 苹果/bank 边界可分，小米/资本/市场/流 边界交错（边界尺抓住了均值会放走的 小米/资本）。故 B（全局预算 pilot）
  在句级嵌入上**不获授权**，靶心转入结构编码主线（见速览）。check 6 齿 standalone 通过，未入回归网。设计/裁决见
  `specs/M6B_cross_surface_budget_precheck_0_design.md`、`specs/M6B_sense_collapse_pilot_1_design.md`、
  `DECISIONS.md`（2026-06-27）。
- 已完成站 `M6B-PERF-STABLE-BASE-1`（`completed`，2026-06-26，语义无关性能稳定地基）：
  新增只读 `corpus_adapter` staging（只写 manifest / inventory / sample preview，不生成
  `FrameStreamScheduler` records，不调用 scheduler / working-frame / online_type）、single-N residual profile
  harness（当前归因 uninformative，多数成本落入 `mixed`；尚未产出多 N scaling 归因表）、
  长跑 checkpoint/resume/manifest fail-closed 牙，并以 `m6b_perf_stable_base_1_check` 入 FAST。
  本站不改 tokenizer / role_rules / semantic scoring / family / collapse / online_type，不解 M6b 高频层结构数
  死刑线；`N^1.5` storage_cost / structure_growth 斜率拆分移交下一站。规模站 profile 前须拓宽
  `classify_profile_row`，否则多 N 仍会继承 `mixed` 空表。新增 check 已入全网；`run_all --all --jobs 4`
  50/50 通过。
- 已完成站 `M6B-OVERMERGE-OBSERVATION-2`（`completed`，2026-06-23）：已在 CORPUS-3 力/流现场
  正式完成四 order × 700 帧 observation（观察），并通过 production artifact validator（生产证物验证器）。
  `scene_fingerprint = 787813b1aca515205cee5ca0a86bd92a1996ebdb6b054b5479ecd9af1fb7f072`；
  `formal_observation_executed = true`；`sealed_suspect_count = 23`；
  `observed_suspicions = suspect_order_sensitivity, suspect_oversplit`；
  `suspect_overmerge = 0`；`counterfactual_executed = false`；
  `final_verdict_emitted = false`。正式证物位于
  `memory_store/m6b_overmerge_observation_2/`：40 行 growth、3828 行 cluster snapshot、2000 行
  read-only probe、144 行 post-floor、23 条 sealed suspects。`sealed_suspects.jsonl` 独立封存：
  oversplit 16、order-sensitivity 7（力：8 oversplit + 1 order-sensitivity；流：8 oversplit +
  6 order-sensitivity）。正式证物 hash：`observation_summary.json`
  `89b1b30b184c311a82b8dd48e954196f5a57cfbaebaca5b570713e239a3ec852`；
  `order_sensitivity.json`
  `90a9864ddc5af4bf1868178a7a59effe6200c4ec42f040957567316f03d9e7cb`；
  `sealed_suspects.jsonl`
  `14db4e369b6b4a00cedff74a6cd6711ddaf5e6d9485bcb534b8badc22da94ba5`。
  首次正式动工撞到的 cross-surface label 现场已归档为非权威 blocked scene；权威现场为
  `ac559c6` 修正 `label_applicable_to_surface` / `incidental_cross_surface_occurrence` 后在 clean HEAD
  重冻 PREFLIGHT-1 并重跑成功的当前案卷。
- 已完成站 `M6B-OVERSPLIT-ATTRIBUTION-0`（`completed`，2026-06-24，只读 lab-side 旁路探针）：在
  OBSERVATION-2 同一冻结现场（scene `787813b1...`）重放在线类型形成，只改
  `(W_EMBEDDING, W_SYMBOLIC, threshold)` 三旋钮测 oversplit 成因，不改任何器官 / 不重跑 OBSERVATION-2。
  fidelity gate 通过：baseline（0.7/0.3）逐位复现 OBSERVATION-2 已登记摘要（`oversplit_like_total=16`、
  `mixed_island_total=0`），本地 crossref 对上 sealed 16 oversplit + 7 order-sensitivity。
  `strongest_attribution_hint = symbolic_is_sense_wall`（情形 b）：归一 sweep（symbolic 0.3→0、
  embedding=1−symbolic）下单例随 symbolic 单调塌缩（mean 0.904→0.690、簇总 1222→632），**但
  mixed island（overmerge）单调升 0→2→2→5**——symbolic 项是“防混义的墙”，oversplit 与 overmerge
  是同一旋钮两端，无单一权重兼得“聚得起”与“不混义”；sense-wall 主在 力（renorm 下 力 mixed 4 / 流 1）。
  对照臂 `0.7/0.0`（未归一）最碎（singleton 0.936），证明“只关 symbolic 不归一”是 `cosine≥0.657`
  抬门槛的错误实验。本站只标 hint、不裁决、不建器官；A/B/C/D 留待下一站设计裁定。报告
  `attribution_report.json` SHA-256
  `23a063fc3b2e12f2bf10f5353bc18364ea5d48e2f6e9d2250acb53f1b3ed6d43`（gitignored 运行物，可重放重建）。
  证据指向下一站宜为“聚而不混”二层反事实（C），而非简单重校准（A/B）或旧 overmerge 解焊动作集。
  下一站 `M6B-OVERMERGE-COUNTERFACTUAL-1` 仍只能消费 OBSERVATION-2 的 `sealed_suspects.jsonl`，
  不得继承 PREFLIGHT-0 / OBSERVATION-1 / blocked scene。
- 已完成站 `M6B-SENSE-WALL-REACHABILITY-1`（`completed`，2026-06-25，只读 label-free 可达性反事实）：
  在 OBSERVATION-2 同一冻结现场（scene `787813b1...`）重放 baseline 簇，用预注册 label-free
  `recurrence_neighborhood` 信号（`PrimarySignalProfile`：role/context/source 签名，零 sense/标签入口）
  + `mutual_nearest(k=1)+development_median_gate` 无标签门，做 leave-one-order-out 四折“聚而不混”测试。
  **裁决 `exit = signal_insufficient_under_preregistered_primary_heldout`**（= `append_only_not_convicted`
  + `counterfactual_not_ready` + `upstream_representation_debt_opened`）：四折全 `cluster_os 4 → family_os 4`
  （同义岛未聚）、`mixed 0 → 1`（merge 跨义项），order 一致。即首个预注册 label-free 信号**不足以**聚而不混，
  问题移交上游表示（嵌入 / 分词），**非给 append-only 定罪**。报告 `reachability_report.json` SHA-256
  `6eaf6d8d40b11978e0e8bf497235f5625efb1aa0e993bc6b36c3a7019924e84a`（gitignored，可重放重建）。运行中曾抓出
  跨-order 边匹配实现缺陷（0 规则的伪 C），改为 development-median 门后重跑得真 C（详 DECISIONS 2026-06-25）。
  下一步开放：上游表示升级 / 把 exploratory 信号预注册为新 primary 复验（§3.2 多重比较红线下本站不挑赢家）；
  见下方 REACHABILITY-2。
- 已完成站 `M6B-SENSE-WALL-REACHABILITY-2`（`completed`，2026-06-25，第二个且最后一个预注册 primary）：
  换真结构信号 `label_free_structural_role_distribution`（`PrimarySignalProfileV2`：role_rules 真句法角色 +
  distribution_profile 生态位 + 谓词-论元关系，零标签入口）重做四折“聚而不混”。**裁决
  `exit = signal_insufficient_under_preregistered_primary_heldout`**：四折全 `cluster_os 4 → family_os 4`、
  `mixed 0 → 0`、`folds_clean=0`，order 一致。**关键 caveat（钉子2 审计揭出）**：结构信号在 char 级语料上
  退化为噪声——top predicate-argument 关系绝大多数指向标点/单字碎片（`modifies/type_of -> ，/通/和/量`），
  真句法角色（agent_of/patient_of）只稀疏成形。故 C 的含义是**两个预注册 primary 都不足**（R1 嵌入混义 +
  R2 结构信号被 char 级分词喂废），**上游表示债坐实并锁定到 char 级分词**，**非给 append-only 定罪、非
  “结构原理上不行”**。运行整流：runner 初版 role_cache 仅按 `sentence_index` 缓存、同句含 力/流 时复用错
  surface（污染并伪造 `mixed 0→1`），已修为 `(sentence_index, surface)` + cross-surface isolation 牙，
  clean 重跑得 `mixed 0→0` 的真 C（详 DECISIONS 2026-06-25）。报告 SHA-256
  `a5d49080f1df24c162983cd4494799b63b6350384576d735b5a09962bbeb9f55`（gitignored，可重放重建）。**按 §9，
  R2 是最后一发，M6B-SENSE-WALL 线终结，不开 R3。** 下一步开放（项目方裁）：上游分词 / 分段升级（修了既能让
  结构信号变真，也能重做干净 OBSERVATION），或回 M6b 尺度大目标；不在 力 / char 语料上继续钻。`next_station` 暂空。
- M1–M5 已完成；泛化、仲裁、沉积、帧流、结构化问答均有常驻回归。
- M6a 已完成在线类型形成和可达规模探针；10k/30k 暴露了质量地板与存储增长问题。
- M6B failure attribution（失败归因）、floor repair（地板修复）、
  CROSSDOMAIN-CORPUS-1（跨域语料）与 OVERMERGE-PREFLIGHT-0（过合并预检）已完成。
- `M6B-OVERMERGE-OBSERVATION-1` 已完成正式四顺序 × 1000 帧观察并通过 production validator
  （生产验证器）；封存 137 个嫌疑，但没有输出 overmerge verdict（过合并判决）。
- 已完成站 `M6B-OVERMERGE-LABEL-AUDIT-0`（审卷资格站）**收口 verdict =
  corpus_quality_failure / counterfactual_not_ready**：只读全量审 1200 条 corpus + 38 条人工锚
  （零冲突），19 overmerge → 2 triable（压力/力）/ 17 contaminated；**无 surface untriable**
  （四面 learning 端均有真物理）；但按原预注册每 sense clean ≥ 64，physical clean 仅结构达标
  （压力 29 / 波动 57 / 结构 92 / 力 43）。结论：`counterfactual_formal_ready=false`、
  `pilot_possible=true`、`corpus_repair_required=true`。设计与收口见
  `specs/M6B_overmerge_label_audit_0_design.md`，全量报告见
  `corpus/crossdomain_m6b_1/quality_audit_1/M6B_crossdomain_corpus_quality_report.md`。
- 已完成站 `M6B-CROSSDOMAIN-CORPUS-2`（`completed`；整句核标重造干净小卷子，非原地 repair）：
  artifact-first precheck 实测 **压力 / 波动 物理义在源语料枯竭**（去重既有后 raw 仅余 NEW 真物理
  压力 13 / 波动 0，物理上限 ~42 / ~57 < 64），裁定“甲”——**本站只覆盖 力 + 结构**（replace 力 57 +
  结构 8 = 65，保留其余 clean），压力 / 波动 标 `source_supply_blocked` / `deferred`，另立 source-balanced
  新站。整句核标（`matched` 仅检索线索）、domain 降为 `subdomain_hint`、配额按 surface×sense、双审第二
  判读者 Codex 全量审、宁小不脏（不外采 / 不降线 / 不收比喻）。**corpus 已建并升 final**：
  `corpus/crossdomain_m6b_2/` learning 700（300 target + 400 bg）/ probe 100 / 总 800，力 / 结构 各
  physical 75L+25P、abstract 75L+25P；65 NEW 整句核标真物理 + 735 kept clean；零标签泄露、deferred 零进入、
  四顺序 id 一致、与全 CORPUS-1 交叉去重；builder + check（入 FAST）均通过。**Codex 双审已完成（2 轮）**：
  65→62 confirmed + 7 同槽替换（3 NEW 冲突 + 4 kept 反悔）全部 round-2 confirmed，interrater 69 条全
  `double_reviewed_passed`，manifest **`final_clean_corpus / final_double_reviewed_passed`**；check 的
  `interrater_status_consistent` 双向守卫（provisional 不准称 final、final 须全过且 manifest 一致）。设计见
  `specs/M6B_crossdomain_corpus_2_design.md`，供给报告 `corpus/crossdomain_m6b_2/artifact_precheck.json`。
  当时下一步为 `M6B-OVERMERGE-OBSERVATION-2` 设计并重新封存 → COUNTERFACTUAL；正式
  `M6B-OVERMERGE-COUNTERFACTUAL-1` 暂缓。`M6B-OVERMERGE-FALSIFICATION-1` 仅是历史总称，不是可执行站名。

## 能力基线（20.8d，42 句受控语料）

<!-- doc_check:loo_overall=30/36 verdict=kernel_weak_edge -->

| 组 | 留一法 | 复位 |
|---|---:|---:|
| 施受反转（含被动、把字） | 10/10 | 10/10 |
| 因果方向（含推测陷阱） | 6/6 | 6/6 |
| 属性对比、否定 | 9/10 | 9/10 |
| 多义分裂 | 5/10 | 5/10 |
| **总计** | **30/36** | **30/36** |

留一与复位逐项一致。六个失分均已结构化：一个稀疏属性画像，五个缺跨句类型机制。
这是受控基线，不得与后续批量聚类、召回或 cue-on（线索开启）诊断分数混写。

## 核心裁决与已建能力

- 消融裁决：`kernel_weak_edge`。B 线性 argmax 与 C 内核动力学同为 30/36；内核已测价值是
  置信差异放大和更宽的冲突安全区，不是该尺度上的额外正确题。
- M1：新内容词 marker-driven（标记驱动）泛化 14/14；画像依赖词严格零样本 0/4，
  few-shot（少样本）4/4。
- M2：嵌入证据只作有界竞竞争信号；内核在剂量扫描中保持更宽安全区，结论见
  `specs/M2_arbitration_design.md`。
- M3：持久沉积、血统审计、在线类型形成与召回闭环已建；多义批量 9/10，留一召回 8/10；
  真实学习语料扩至 318 句且受控地板未降。
- M4：连续帧流、断流恢复与召回入竞争已建；至少两个真实 history flip（历史翻转）成立；
  真实中文流后受控原文复读保持 30/36。
- M5：结构化读出 12/12，自然语言问句 10/10；1000 条新闻噪声未改变 22 道受控问答。

## M6 已测事实

- `TYPE-FORMATION-ONLINE` 已采用 append-only online type formation（仅追加在线类型形成）；
  批量重聚类不再作为规模主路径。
- M6a 10k 质量地板未过；M6b 30k official floor 为 27/36。30k 同时出现 per-occurrence
  （每出现一次的摊销量）下降和领域词收敛苗头，不能只按“不会收敛”解释。
- 存储主链约呈 `N^1.5` 增长；100k 直接运行当前不可行。WALL-1/2/3 已降低若干热点，
  但未解除该规模墙。
- FAILURE-ATTRIBUTION-0 将 `poly_company_002` 定位为 layer4 兑现链缺口；
  `poly_company_003` 仅能降级为 layer3 proxy（代理），不能当干净 topology（拓扑）定罪。
- FLOOR-REPAIR-1 在 non-regression assumption（不回归假设）下可认证到 32/36；
  full-36 exact repaired floor（完整 36 题精确修复地板）仍未验证。attribute 修复只救 2/4，
  是治标且已显示复发边界。
- CROSSDOMAIN-CORPUS-1 已封存 1200 条真实来源语料：1000 learning + 200 held-out；
  verification labels（验证标签）只在 lab ledger（实验室账本）中，不进入系统信号。
- OVERMERGE-PREFLIGHT-0 已通过：真实 provider、冻结常量、四顺序输入、完整 floor 基线与
  五类 Observation schema（模式）均已锁定。它只证明现场 ready，不构成 overmerge 结论。

## 前站事实：M6B-OVERMERGE-OBSERVATION-1（已完成）

- 主病理边界是 sense（义项），不是 domain（领域）：
  同 surface、同簇内 physical / abstract 两侧各至少 `MIN_SIDE=2` 才是 overmerge 嫌疑。
- oversplit（过拆）只在同 surface + sense + domain 被拆入多个簇，且每簇该组成员均至少 2 时成立。
- `cluster_tracking_key` 追踪同一 order 内的簇生命线；`snapshot_digest` 证明里程碑快照；
  persisted type ID（持久类型 ID）只作当次显示。
- verification label、sense、domain 保存在 lab-side evidence（实验室侧证据）中，
  不写入系统侧 `cluster_snapshot.jsonl`。
- probe（探针）只走只读 working-frame route（工作帧路由），不调用 `scheduler.step()`；
  floor 只在 1000 帧 namespace（命名空间）的副本上运行。
- 正式现场固定在提交 `9d0b93e`，scene fingerprint 为
  `8f145ec65a67f9e8f74613efd863447f1dac81cdc14e76134dd53c728c30c5d0`；
  PREFLIGHT 复验与正式 artifact validator 均通过。
- 正式工件：80 条 growth、4580 条 cluster snapshot、4000 条 probe、144 条 floor rows；
  封存 137 个 suspects（19 overmerge、80 oversplit、38 order-sensitivity）。
- 1000 帧终点 probe（每 order 200 条）：
  `a_then_b=43 correct/12 mixed/7 wrong/138 abstain`，
  `b_then_a=30/22/9/139`，`interleaved=34/19/9/138`，
  `original_source_order=37/13/11/139`。
- 四个 order 的 scene floor 均为 33/36，且主 namespace 未变化；该 floor 只作同现场比较，
  禁止解释为能力分数。
- order-sensitivity 由 3 个 mixed-island presence 差异、4 个 sense-island count 差异和
  31 个逐 probe 分类差异构成。
- 2026-06-22 已修复 31 条逐 probe order-sensitivity sealed suspect 的缺失 `surface`；
  均由 `affected_probe_ids` 唯一连接 `probe_confusion.jsonl` 回填，嫌疑集合与计数未变。
- 本站不得 freeze、split、lineage isolation，不得推荐反事实动作，不得输出最终四类 verdict。

证据：`specs/M6B_overmerge_observation_1_design.md`、
`weilan/lab/m6b_overmerge_observation_1.py`、
`weilan/lab/m6b_overmerge_observation_1_check.py`。

## 开放缺口

- **kernel-as-built 第一条可推导+经验死刑线（2026-06-28）**：现成崩溃门只读 q-分布形状、无 within-carrier 内聚入口，
  活体复算下**健康同质占优 carrier 也被崩**——分不清"健康占优"与"病态过合"。选择性治理需要一个它没有的内部内聚信号；
  "接 kernel"遂从接线任务变为五因子 vs MDL 的**理论选择**。两份未冻结草案（candidate-competition-0 /
  kernel-as-built-stream-governance-0）带阻断问题，下一步（契约扩展 / 最小张力扳机验证 / 停止）未定。详 DECISIONS 2026-06-28。
- Observation 已生成嫌疑清单和顺序差异，但这些仍是 Observation 级证物，不是最终判决。
- `M6B-OVERMERGE-LABEL-AUDIT-0` 已判定：sealed overmerge 之分大面积来自关键词标签污染，清洗后
  19→2 triable，且语料 physical clean 未达原规格（每 sense ≥ 64），正式 COUNTERFACTUAL-1 暂缓；
  须先经 `M6B-CROSSDOMAIN-CORPUS-2` 重造干净语料、重新冻结观察，方能开庭。**无 surface untriable**
  （早先“波动 untriable”预判已被全量审计推翻：波动 physical clean=57）。
- layer4 产品兑现路径仍未补；不能用 lab projection（实验室投影）冒充本体能力。
- attribute 全局画像门仍是尺度敏感治标；更大尺度可能再次越过固定阈值。
- floor artifact（地板工件）仍需保存全 36 winners，避免后续法医只能在失败集上推断。
- 100k 存储墙未解除；不可用不可达规模代替当前可达语料构造的 overmerge 审判。
- 生成式复述、真正 OOV（词表外）能力、结构能力归因、嵌入退场和 M7 自调节均未完成。

## 证据入口

- 当前路由：`PROJECT_CONTROL.json`
- 路线与死刑线：`ROADMAP.md`
- 裁决账本：`DECISIONS.md`
- 当日流水：`logs/20260621.md`、`logs/20260622.md`
- M6B 总纲：`specs/M6B_failure_attribution_and_overmerge_falsification_design.md`
- 前置现场：`specs/M6B_overmerge_preflight_0_design.md`
- 前站：`specs/M6B_overmerge_observation_1_design.md`、`specs/M6B_overmerge_label_audit_0_design.md`
- 当前站：`specs/M6B_perf_stable_base_1_design.md`
- 历史细节：各站 `specs/*_design.md` 交付记录；不从本文件恢复逐站执行过程。
