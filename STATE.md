# STATE — 已测真相

最后完整验证：2026-06-21，`python -m weilan.lab.run_all --all --jobs 4`
43/43 通过（36 fast + 7 perf，509.5s）。2026-06-22 新增 `m6b_overmerge_label_audit_0_check` +
`crossdomain_corpus_m6b_2_check` 入快层（网增至 38 fast / 7 perf / 45 full），各自单独通过；
PREFLIGHT-1 收口后快层 `python -m weilan.lab.run_all --jobs 4` 38/38 通过（674.5s）；
OBSERVATION-2 第一阶段 validator/fixture check 入网后，回归网增至 39 fast / 7 perf / 46 full；
`python -m weilan.lab.run_all --jobs 4` 已 39/39 通过（718.1s）；
全网 `--all` 仍待提交前执行。
回归网分层：快层 39 / 性能层 7 / 全网 46；日常跑快层，提交或推送前跑全网。
<!-- doc_check:run_all_fast=39 perf=7 full=46 -->
<!-- project_control:station=M6B-OVERMERGE-PREFLIGHT-1 -->

本文件只保存当前可依赖的测量事实、路线位置与开放缺口。设计归 `specs/`，裁决归
`DECISIONS.md`，详细运行流水归 `logs/`，当前行动路由归 `PROJECT_CONTROL.json`。

## 当前路线

- 当前站 `M6B-OVERMERGE-PREFLIGHT-1`（`completed`，2026-06-23）：已在 CORPUS-3 力/流现场重冻。
  `M6B-OVERMERGE-OBSERVATION-2` 已 `blocked`——正式 runner 动工撞 target-surface 可观察性 blocker：
  CORPUS-2 无空格生文本 char 级分词，多字面 `结构` 碎成 `结`/`构`、系统不成簇（`力` 单字正常）；
  jieba-repair 被证伪（jieba 溶 `力`：CORPUS-1 力 可观察靠 Leipzig 源预切而非 jieba）。裁决退役
  `结构`、目标 surface 改 `力 / 流`、保 char 级生文本。`流` 整句核标 280 条，Codex 第二判读
  272 一致 / 8 冲突；8 条按原槽替换并经 Claude round-2 8/8 通过。final 工件为 700 learning /
  100 probe / 总 800（力 200 + 流 200 + background 400），manifest
  `final_clean_corpus / final_double_reviewed_passed`；力/background 逐条沿用 CORPUS-2，结构退役，
  压力/波动 deferred。正式专站 check 全绿，并用当前 tokenizer/provider/online former 从空状态实际
  证成 `力` 与 `流` 两个系统簇。check 暂未入 FAST（网仍 39/7/46）。下一步：以 CORPUS-3 重冻
  PREFLIGHT-1；旧 `4157...` 力/结构 scene 已失效。新 scene
  `6fedd6bbf50ddc772c1dd6d93772c5d1977c85243080e4b72e394ebe29094d54`
  冻结 CORPUS-3 final、力/流、700 learning / 100 probe、20 行 exposure、四 order smoke、
  full-36 与 OBSERVATION-2 contract；另冻结 fresh namespace 实际成簇回执（力/流均成簇，结构零出现）。
  preflight 专站 check 全绿，未运行正式 OBSERVATION-2。正式长跑仍须在 tracked authority/spec/runner
  干净提交后重生成 scene。详见 DECISIONS 2026-06-23 与
  `specs/M6B_crossdomain_corpus_3_design.md`。
- 下一站 `M6B-OVERMERGE-OBSERVATION-2`（考前申报已冻结，第一阶段
  validator/parser/fixture 已实现，正式四 order runner 尚未实现，正式 Observation 未运行）；
  前置 `M6B-OVERMERGE-PREFLIGHT-1` 已 `preflight_ready`：scene
  `6fedd6bbf50ddc772c1dd6d93772c5d1977c85243080e4b72e394ebe29094d54`，冻结 CORPUS-3 final、
  力+流 2 surface、700 learning / 100 probe、140/280/420/560/700 五里程碑、20 行 exposure、
  四 order smoke、full-36 与 OBSERVATION-2 schema；`subdomain_hint` 仅 lab-side，压力/波动 deferred。
  旧 PREFLIGHT-0 scene、OBSERVATION-1 工件与 137 suspects 不可继承。本站权威设计为
  `specs/M6B_overmerge_observation_2_design.md`；前置冻结设计见
  `specs/M6B_overmerge_preflight_1_design.md`。第一阶段真实六件工件冷读通过；fixture
  validator 固定验证 40 growth / 60 snapshot / 20 probe / 144 floor，并有七颗目标变异牙；
  fixture suspects 非正式案卷。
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
  当前下一步为 `M6B-OVERMERGE-OBSERVATION-2` 设计并重新封存 → COUNTERFACTUAL；正式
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
- 当前站：`specs/M6B_crossdomain_corpus_2_design.md`
- 历史细节：各站 `specs/*_design.md` 交付记录；不从本文件恢复逐站执行过程。
