# M6B-OVERMERGE-LABEL-AUDIT-0 设计（审判工具校准 / 审卷资格站）

状态：**考前申报（design landed，未实现、未运行）。2026-06-22 用户裁定选“甲”，开本站。**
本站只校准审判工具，**不动系统、不重跑 OBSERVATION、不改 sealed suspects、不执行反事实、
不输出 verdict**。

归属：

```text
M6B-OVERMERGE-OBSERVATION-1（已完成，封存 137 suspects）
→ M6B-OVERMERGE-LABEL-AUDIT-0（本站：审卷资格）
→ M6B-OVERMERGE-COUNTERFACTUAL-1（仅消费本站判 admissible 的对象）
```

证据指针：

- 路线总纲：`specs/M6B_failure_attribution_and_overmerge_falsification_design.md`
- 前站案卷：`specs/M6B_overmerge_observation_1_design.md`
- 封存工件：`memory_store/m6b_overmerge_observation_1/`（gitignored）
- 跨域语料与 lab ledger：`corpus/crossdomain_m6b_1/`
- 当前路由：`PROJECT_CONTROL.json`

## 0. 为什么需要本站（一句话）

OBSERVATION-1 封存的 19 个 overmerge 嫌疑，其 physical / abstract 之分来自 lab ledger 按
`matched=关键词`共现赋的 sense 标签。只读全覆盖复核（2026-06-22）显示这些标签大面积把抽象句
误标为 physical（新闻里“周期性/信号/振幅/施加压力/压力测试/发力”是比喻高发词），且 200 条
held-out probe 同源同病。**若直接进 COUNTERFACTUAL-1，等于拿脏卷子审一个其实判对的系统。**
本站先把秤校准：哪些嫌疑还能审、哪些不能审、当前语料是否还支撑 counterfactual。

## 1. 本站做什么、不做什么

做（且只做）三件：

1. **审 learning 侧 sense 标签真实性**：包括 19 个 overmerge suspect 的全部成员，以及每个桥
   surface（波动/压力/结构/力）learning 端 physical/abstract 两桶足以确立 §4 untriable 所需的
   **genuine-sense 普查**。每个 (surface, sentence) → `label_clean / label_contaminated /
   label_uncertain`。
2. **审 held-out probe 标签真实性**：200 条全审 → `probe_label_clean / probe_label_contaminated /
   probe_label_uncertain`；并特别记录“压力”“力”两个幸存 surface 的 probe 陪审团两侧是否足量。
3. **输出 COUNTERFACTUAL-1 的 admissibility rule**（§5）：界定哪些证据允许进下一站。

不做：

- 不改本体 / 信号常量；不调 `AVG_LINK_THRESHOLD / SPLIT_DELTA / MIN_SIDE / scorer / gate`。
- 不重跑 OBSERVATION；不改 sealed suspects 或任何 OBSERVATION 工件。
- 不执行 freeze / split / lineage isolation / 反事实；不输出四类最终 verdict。
- 不修语料（路线选项乙）；不改 probe 判分实现、不建结构内证定罪（路线选项丙）——本站只输出
  admissibility rule，判分方法的实现归后续站。
- 判读结果（`judged_sense / rationale`）**绝不回写系统、绝不进信号通路**（宪法第 3 条）。

## 2. 标签真实性判据（预注册，先于正式判读）

单位：每个 `(surface, sentence)`。判读依据是**整句语义**，`matched` 关键词只作线索、
**不作判据**（否则即用造成污染的同一把尺子自证）。

- `label_contaminated`：句中该 surface token 的实际义项 ≠ ledger 标注 sense。
- `label_clean`：实际义项 = 标注 sense。
- `label_uncertain`：截断 / 歧义 / 证据不足，无法判定。

每条判读必须留 `rationale`（一句话理由 + 该 surface 在句中的真实义项），可独立复核。
背景句 / 无 sense 成员不参与。

固定红线：

- 不得以 `matched` 关键词、`domain` 名或 cluster 归属反推 sense 真伪——只看整句。
- 不得在看到 admissibility 结果后放宽本节判据。

## 3. suspect 级 admissibility（由成员标签汇总）

对每个 overmerge suspect，按 §2 清洗后：

- `triable`（admissible）：genuine physical ≥ `MIN_SIDE=2` 且 genuine abstract ≥ `MIN_SIDE=2`
  （复用冻结下限，不新增魔数）。
- 否则 `label_contaminated_suspect`：不得进 COUNTERFACTUAL-1 主庭审、不得定罪，记为 inconclusive 证物。

## 4. probe 级 admissibility 与陪审团充分性

- 每条 probe 按 §2 判 `probe_label_clean / contaminated / uncertain`。
- 每个 surface 的陪审团充分性：`clean physical ≥ MIN_SIDE` 且 `clean abstract ≥ MIN_SIDE`
  （同一冻结下限，不引新魔数）。不足即该 surface 的 counterfactual 判分**一面倒 / 证据不足**。
- **untriable surface（训练 / 测试错位牙）**：若该 surface 在 **learning** 侧某一 sense 的
  genuine 成员数 = 0（系统从未学过该 sense），则无论 probe 侧多干净，该 surface 标 `untriable`
  ——系统没机会形成该 sense 簇，probe 判分测的是分布缺口、不是过合并。

## 5. COUNTERFACTUAL-1 admissibility rule（本站唯一对下一站的硬输出）

一个对象允许进入 COUNTERFACTUAL-1 主庭审，**当且仅当全部成立**：

```text
1. suspect = label_clean（§3 triable）
2. 其 surface 非 untriable（§4）
3. 该 surface 两侧 clean probe 均 >= MIN_SIDE（§4 陪审团充分）
```

否则：

- `label_contaminated` suspect → 不得定罪；
- probe 一面倒或 clean 数不足 → `inconclusive`；
- `untriable` surface → 不进庭审，记 untriable。

本 rule 不替 COUNTERFACTUAL-1 设计干预或判分实现，**只界定“谁有资格受审”**。

## 6. 工件（committed，因含不可重放的人工判读）

本站产出**入库**（非 gitignored）：人工判读不能由语料重放重建，必须留痕可复核。
路径建议（待实现站定）：

```text
suspect_label_audit.jsonl   每行 suspect_id / surface / order / member sentence_id /
                            labeled_sense / matched / judged_sense / classification / rationale
probe_label_audit.jsonl     每行 probe sentence_id / surface / labeled_sense / matched /
                            judged_sense / classification / rationale
admissibility.json          每 suspect 的 triable / contaminated；每 surface 的 untriable 与
                            陪审团充分性；最终 admissible 对象清单
audit_summary.json          scene_fingerprint（沿用 OBSERVATION）、分类计数、admissible 计数
```

raw 判读流水可入 `logs/`；裁决归 DECISIONS、事实归 STATE。

## 7. 通过线

1. 19 个 suspect 全部成员 + 各桥 surface learning 两桶的 genuine-sense 普查逐句判读并留 rationale；
2. 200 条 probe 全部判读并留 rationale；
3. admissibility rule 按 §5 机器可判，对每个 suspect / surface 给出确定结论；
4. 判读只用整句语义，`matched / domain` 不作判据（§2 红线）；
5. mutation self-tests 全部能抓住对应坏路径；
6. 本站不输出 verdict、不执行反事实、判读不回写信号侧。

## 8. 杀死测试（每项必须演示会失败）

- 用 `matched` 关键词当判据把金融“波动”判成 physical clean → §2 红线必红。
- 一个 suspect 清洗后 genuine physical < 2 仍标 `triable` → admissibility 必红。
- learning 某 sense genuine = 0 的 surface 未标 `untriable` → untriable 牙必红。
- probe 一面倒（一侧 clean < `MIN_SIDE`）却放行进庭审 → admissibility 必红。
- 把 `judged_sense / rationale` 注入 scheduler / former / recall / deposition 或 `cluster_snapshot`
  → label isolation 必红。
- 看到 admissibility 结果后放宽 §2 / §5 判据 → 冻结判据红线必红。

## 9. 预期结论与正式纠正（初判 → 全量审计）

只读初判（2026-06-22，仅看 overmerge 簇内成员）曾估：19 → 17 `contaminated` / 2 `clean`，且
`波动` learning 真物理 = 0 → 预期 `untriable`。**全量审计已纠正此预判**：按 §2 整句复核全部
1000 learning + 200 probe（见 §12 与 `quality_audit_1/`），`波动` physical clean = 57（远非 0），
**无 surface untriable**；suspect 侧 2 `triable`（压力 / 力）与初判一致，且与 38 条人工锚零冲突。
此即“可证伪优先”在审计自身上的兑现：预判走查 → 全量推翻 → 以工件为准，不反向改写 §2 判据。

## 10. 执行边界

设计站本次只新增：

```text
specs/M6B_overmerge_label_audit_0_design.md
```

后续实现站允许新增：

```text
weilan/lab/m6b_overmerge_label_audit_0.py
weilan/lab/m6b_overmerge_label_audit_0_check.py
```

及 §6 工件，并按每站工作法更新本 spec 交付记录、STATE、DECISIONS、当日日志、目录树。任何需要改
本体 / 语料 / probe 判分实现的问题，**停止并写入本 spec 未决问题，不自行扩站**——尤其不在本站滑入
乙（修语料）或丙（改判分实现）。

## 11. 未决问题（待裁定）

- 若 §5 admissible 对象为 0，或 clean probe 子集不足以 robust 定罪 → 是否转乙（修语料：learning /
  probe 两侧真实双义平衡 + 小子集人工核标）由项目方裁定；本站只负责把“够不够”钉死，不自行修料。
- 工件入库路径（§6）与是否需要第二判读者复核 inter-rater 一致性，留实现站定。

## 12. 交付记录（实现后填）

### 全量语料质量审计增量（2026-06-22）

- 新增 `weilan/lab/m6b_crossdomain_corpus_quality_audit.py`，全量 join
  1000 learning + 200 probe + 1200 ledger；逐句输出 clean / contaminated / uncertain。
- 工件：
  `corpus/crossdomain_m6b_1/quality_audit_1/{row_audit.jsonl,summary.json,M6B_crossdomain_corpus_quality_report.md}`。
- 全量 1200：1021 clean / 169 contaminated / 10 uncertain；400 background 全 clean。
- 19 overmerge suspects 清洗后 2 triable，仅覆盖压力/力。按原规格每 sense clean≥64，
  physical clean 为压力29、波动57、结构92、力43；故正式 COUNTERFACTUAL-1 不足，
  仅支持两个探索性 pilot。
- 最小修料不是全量重造：保留 1021 clean，按原
  `(surface,sense,domain,split)` 槽位替换 179 contaminated/uncertain。
- `crossdomain_corpus_m6b_check`、1200 行唯一 join/计数复核与 Python compile 均通过。

### 收口裁决（2026-06-22，用户裁定）

LABEL-AUDIT-0 **verdict = `corpus_quality_failure` / `counterfactual_not_ready`**：

- `counterfactual_formal_ready = false`（按原规格每 sense clean ≥ 64，physical clean 仅结构达标：
  压力 29 / 波动 57 / 结构 92 / 力 43）；
- `pilot_possible = true`（压力 / 力 clean probe 两侧 ≥ `MIN_SIDE=2`）——但 pilot 仅可选、不入主线；
- `corpus_repair_required = true`；
- suspect 侧：19 overmerge → 2 `triable`（压力 / 力）/ 17 `contaminated`；**无 surface untriable**；
- 暂不跑探索性 pilot（避免把焦点拉回“能否判 append-only”；当前硬结论是“卷子不达标、正式审判不成立”）。

机器工件：`corpus/crossdomain_m6b_1/label_audit_0/label_audit_0_verdict.json`。下一步走
`M6B-CROSSDOMAIN-CORPUS-2`（重造干净小卷子，**非原地 repair**：旧 PREFLIGHT scene / OBSERVATION /
sealed suspects 仅作诊断历史，新语料须重新冻结、重跑 Observation）。`m6b_overmerge_label_audit_0_check`
已入 FAST（网增至 37 fast / 44 full）。STATE / DECISIONS / `logs/20260622.md` 已同步。

本站结论一句话：**不是 append-only 被定罪、也不是被洗清，而是当前语料不足以审它。**
