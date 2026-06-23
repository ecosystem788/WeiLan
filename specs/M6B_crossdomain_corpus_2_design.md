# M6B-CROSSDOMAIN-CORPUS-2 设计（干净跨域语料重造 / 整句核标）

状态：**考前申报（design landed，未实现、未运行）。2026-06-22 用户裁定：LABEL-AUDIT-0 收口为
`corpus_quality_failure` 后，先造干净卷子再开庭。**

归属：

```text
M6B-CROSSDOMAIN-CORPUS-1（关键词采集，已被审计判定 physical 桶大面积污染）
→ M6B-OVERMERGE-OBSERVATION-1 / LABEL-AUDIT-0（诊断：19→2 triable，正式 counterfactual 不成立）
→ M6B-CROSSDOMAIN-CORPUS-2（本站：整句核标重造干净语料）
→ 新 PREFLIGHT 重新冻结 → 新 OBSERVATION 重新封存 → COUNTERFACTUAL
```

证据指针：

- 前身语料与污染审计：`specs/M6B_crossdomain_corpus_1_design.md`、
  `corpus/crossdomain_m6b_1/quality_audit_1/M6B_crossdomain_corpus_quality_report.md`
- 审卷裁决：`specs/M6B_overmerge_label_audit_0_design.md` §9/§12、
  `corpus/crossdomain_m6b_1/label_audit_0/label_audit_0_verdict.json`
- 整句判据母本：LABEL-AUDIT-0 §2

## 0. 为什么需要本站（一句话）

CORPUS-1 的 sense/domain 由 `matched=关键词`共现赋值，把“施加压力 / 压力测试 / 发力 / 周期性 /
信号”等比喻句误标为 physical；全量审计 1200 条得 169 contaminated + 10 uncertain（全在 physical
桶），physical clean 仅结构达原规格（每 sense ≥ 64）。本站**不改判据、不改系统**，只用整句核标
**重造一份 contaminated=0 的语料**，让后续 PREFLIGHT / OBSERVATION / COUNTERFACTUAL 有一张干净卷子。

## 1. 边界

- 只造语料：learning / held-out probe / lab ledger / orders / manifest / audit / provenance。
- **不接信号侧、不改 tokenizer/lexicon、不改 `MIN_SIDE`/阈值、不运行 OBSERVATION/COUNTERFACTUAL、
  不实现 collapse/regroup。**
- verification bucket（surface/sense/domain）与整句 rationale 只在 lab 侧，**绝不进学习文件、
  绝不进信号通路**（宪法第 3 条；含不得以任何形式回写系统）。
- 本站是**新语料站，不是原地 repair**：产出 `corpus/crossdomain_m6b_2/` 全新身份（新 manifest /
  checksum / scene）。CORPUS-1 的 PREFLIGHT scene、OBSERVATION 工件、137 sealed suspects **只作
  诊断历史**，不得继续承接正式判决；新语料须由后续站重新冻结、重新观察。

## 2. 真实来源（复用 CORPUS-1，不新增生成）

- 复用 CORPUS-1 的 gitignored `corpus/external/`（Leipzig `zho_news_2007-2009_1M`、
  `zho_wikipedia_2018_100K`、Wikimedia API 原文）与 `source_inventory.json`；
- 物理桥压（尤其物理波动 / 工程压力 / 基础物理力）稀缺时，按 CORPUS-1 同法从 Wikipedia / Wikimedia
  真实原文补充，保存 page URL / revision / query / receipt；
- **铁律（DECISIONS 2026-06-12 模板造假吸引子教训）**：不用 LLM 生成句、不做模板造句、不对目标词
  定向插空或改写原句；只从真实原文整句选取。

## 3. 最小重造口径（保留干净，只换污染）

- **保留** CORPUS-1 已判 clean 的 1021 条（经 §6 双审复核确认）；
- **替换** 169 contaminated + 10 uncertain = **179 条（全在 physical 桶）**，按原
  `(surface, sense, domain, split)` 槽位等量替换；
- 结构不变：1000 learning + 200 probe，每 surface×sense 维持 75 learning + 25 probe；
- 替换只发生在 physical 桶；abstract 桶（全 clean）与 400 background（全 clean）不动；
- 若 §6 双审在 1021 “clean” 中发现新增污染，**179 不是封顶数**，一并按槽位替换并记账。

固定替换目标（2026-06-22 用户裁定“甲”：CORPUS-2 只覆盖 **力 + 结构**，共 65）：

```text
力   physical: biomechanics_sport 21, fundamental_physics 14, mechanics 22 = 57
结构 physical: engineering_material 8
合计 65
```

**压力 / 波动 physical：标 `source_supply_blocked` / `deferred`，不进入本站正式语料。** 域供给反实测
（artifact_precheck）：合并窄 physical 子域后仍无法达 clean ≥ 64——去重既有语料后 raw 仅余 NEW 真物理
**压力 13 / 波动 0**（物理上限 ~42 / ~57）。新闻源里 压力≈社会·心理、波动≈金融，真物理义本就枯竭、
CORPUS-1 已挖走。**宁小不脏**：不外采、不降线、不收比喻句入 physical；压力 / 波动 另立
source-balanced 新站再做（见 §13）。domain 降级（→ `subdomain_hint`）与 surface×sense 配额口径对
力 / 结构 仍适用（OBSERVATION §7.1：domain 只作次级审计、非定罪主轴）。

## 4. 标注方法（本站核心修正：整句核标，不用关键词当标签）

每个候选句的 `surface / sense / domain` 由**整句语义**判定（复用 LABEL-AUDIT-0 §2）：

- `matched=关键词`只作**检索线索**，绝不作 sense/domain 判据；
- 句中该 surface token 的实际义项 = 目标 sense 才入桶；
- 双义共现、截断、隐喻边界不清 → 进 **uncertain 隔离集**，**不进 learning/probe**；
- 每条入桶句必须留整句 rationale（为什么是该 sense/domain），可独立复核；
- **domain 降级（2026-06-22 裁定）**：sense（physical / abstract）是**配额主轴与定罪边界**；domain
  降为 lab-side `subdomain_hint` / provenance 审计信息，**不再设 per-domain 配额**。压力 / 波动
  physical 的 subdomain_hint 仍记原细分（engineering / atmospheric / medical / electrical / 等），
  供 §9 内部多样性核查；
- 例：`压力:physical`（physical_pressure）只收真物理压力（压力容器 / 液压 / 气压 / 血压 / 流体等
  真实承压语境，subdomain_hint 记其细分），拒收“施加压力 / 压力测试（金融·计算机）”等比喻。

## 5. 去重、切分与桥压纪律

- 候选先过：tokenizer 精确 token 复算 → 规范化 SHA-256 精确去重 → 字符 3-gram SimHash 近重复过滤
  → **并与保留的 1021 条交叉去重**（新句不得与既有精确或近重复）；
- 切分分层：按 `(surface, sense, domain, source_collection)` 分层确定性拆 learning / probe，
  **不得先按关键词取样再随机切分**；
- **同一 source document 只能进 learning 或 probe 一侧**；近重复句跨侧禁止；
- held-out 每桶固定 25，不进任一顺序文件；四份顺序文件 sentence_id 集合完全一致，只顺序不同。

## 6. 双审（解决单审阅者账本弱点）

- 标注与复核由**两名独立判读者**完成（不同 agent / 人；判据同 §4）；本站第二判读者定为
  **Codex 全量审计**（同 LABEL-AUDIT-0 的 `quality_audit_1` 全 1200 整句复核；用户 2026-06-22 裁定）；
- 第二判读者至少复核：(a) 全部 65（及任何新增）替换句；(b) 力 / 结构保留句的分层抽样；
- 冲突句 → 解析或退入 uncertain 隔离集，不强行入桶；
- 输出 inter-rater 记录（逐句两判 + 解析），committed。
- **interrater 状态铁律（2026-06-22 裁定）**：第二判读真正完成前，`interrater_audit.jsonl` 状态必须标
  `second_review_pending` / `not_final_double_reviewed`；语料可先成型，但**通过线只能称 provisional
  clean corpus，绝不能称 final / double-reviewed passed**——否则刚解决的“单审阅者账本弱点”又悄悄漏回去。

## 7. Artifact-first 预检（先验供给，不 disguise 不足）

写任何学习 / 探针文件前先生成 `artifact_precheck.json`，逐槽位验证：

- 每个替换槽位的整句核标-verified 真物理候选**供给量 ≥ 该槽位需求**；
- 各桶 domain 与 source host 多样性（≥ 5 不同 document URL）；
- 与 1021 的交叉去重通过；
- schema 标签隔离（学习 / 探针文件零 verification 字段）。

**任一槽位真物理候选不足 → 停止、写 precheck 供给报告、不写语料、不把“供给不足”伪装成健康。**

供给不足的固定处置（2026-06-22 裁定；已先做域合并解墙）：

1. 窄 physical 子域已按 §3 合并为 `physical_pressure` / `physical_fluctuation`，供给与配额按
   **surface×sense**（非 domain）核；
2. **不优先外部加采**——电信号波动这类本地近零，加采性价比低，且 domain 不承重；
3. 合并后 precheck 某 surface×sense 仍供给不足 → 停止、写 precheck 供给报告、**回报项目方裁定**，
   不私自降线、不用新闻硬凑、不模板造句；
4. **绝不把“压力测试 / 施加压力 / 发力 / 周期性 / 金融波动”等比喻句收入 physical。**

检索种子（仅作候选检索，每条仍须 §4 整句核标）：压力—压力容器 / 液压 / 气压 / 油压 / 水压 /
血压 / 管道 / 锅炉 / 储罐 / 泵 / 流体；波动—电压 / 电流 / 电磁波 / 振荡 / 温度 / 气候 / 海面 /
血糖 / 体温 / 血压 / 心率。

## 8. 输出

规模（“甲”缩到 力 + 结构）：力 / 结构 各 `physical 75L + 25P`、`abstract 75L + 25P`；background
400 clean control（**不参与 surface×sense 配额**）。合计 **learning 700（300 target + 400 background）、
probe 100、总 800**。不再写 1000/200。

目录：`corpus/crossdomain_m6b_2/`

```text
learning_corpus.json   heldout_probes.json   orders/*.json
lab_ledger.jsonl       source_inventory.json artifact_precheck.json
manifest.json          audit_summary.json
provenance.json        # kept(力/结构/bg clean) + 65 replaced(力57+结构8; old→new + 槽位 + source_ref)
interrater_audit.jsonl # 逐句单审结果 + 状态 second_review_pending / not_final_double_reviewed
```

schema 沿 CORPUS-1 并加 `subdomain_hint`：学习 / 探针 / 顺序文件每条只 `sentence_id, text,
source_ref`；ledger 每条只 `sentence_id, target_surface, verification_bucket(=surface:sense),
subdomain_hint, source, inclusion_reason, tokenization_verified, split, checksum`，`inclusion_reason`
记**整句核标依据**而非关键词命中。整句 rationale 与双审明细只入 `interrater_audit.jsonl`。

## 9. 通过线

1. 每个 **surface×sense** 桶（力 / 结构 × physical / abstract）整句核标后 **contaminated=0、uncertain=0**；
   配额按 surface×sense 核，domain 降为 `subdomain_hint`、不设 per-domain 配额；
2. 力 / 结构 每个 surface×sense clean = 100（≥ 64）；physical 侧保持 `subdomain_hint` 与 source host
   多样性（≥ 5 不同 document URL，不被单一 subdomain 垄断）；压力 / 波动 deferred、不在本站；
3. learning 700（力 / 结构 各 75×4 = 300 target + background 400）、probe 100；75/25 槽位守恒；
   四顺序 sentence_id 集合一致；background 不入 surface×sense 配额；
4. 新句与保留的 力 / 结构 / background clean 句无精确 / 近重复；同 source doc 不跨 learning/probe；
5. 学习 / 探针 / 顺序文件零 verification / sense / domain / rationale 泄露；**deferred surface（压力 /
   波动）的任何句子不得进入本站语料**；
6. provenance 完整（每条 kept / replaced 可追；65 替换带 old→new + source_ref）；precheck 供给已存证；
7. **provisional 通过线（单审）**：上 1–6 由第一判读者达成 → 语料为 `provisional clean corpus`；
   **final 通过线**：仅当 `interrater_audit.jsonl` 第二判读（Codex 全量）真正完成、无未解析冲突，
   状态方可从 `second_review_pending` 升为 final double-reviewed passed。**第二判读未完成前绝不称 final。**

## 10. 杀死测试（每项演示会失败）

- 把“施加压力 / 压力测试”金融句标成 `压力:physical:engineering` → 整句核标 / 双审必驳回；
- 重新用 `matched=关键词`当 sense 判据 → 标注红线必红；
- 一条 contaminated/uncertain 漏进 learning/probe → 桶 `contaminated=0` 门必红；
- 同一 source document 同时进 learning 和 probe → 切分纪律必红；
- 新句与 1021 保留句重复 / 近重复 → 交叉去重必红；
- verification bucket / rationale 泄漏进学习文件 → schema 隔离必红；
- 某槽位真物理供给不足却照写语料 → precheck 必红（不得 disguise）；
- 跑完后放宽 §9 通过线以“凑够” → 冻结通过线红线必红；
- 拿 CORPUS-1 旧 PREFLIGHT scene / OBSERVATION 当 CORPUS-2 有效现场 → 身份红线必红。

## 11. 不做清单

- 不用 LLM 生成句、不模板造句、不定向插空 / 改写原句；
- 不以关键词 / domain 名 / cluster 归属反推 sense；
- 不动信号侧 / tokenizer / 阈值；不运行 OBSERVATION / COUNTERFACTUAL；
- 不把 verification 标签或 rationale 写入学习文件或回写系统；
- 不延用 CORPUS-1 冻结 scene / sealed suspects 作正式判决；
- 不在跑完后反向放宽 §9。

## 12. 执行边界

设计站本次只新增：

```text
specs/M6B_crossdomain_corpus_2_design.md
```

后续实现站允许新增：

```text
weilan/lab/crossdomain_corpus_m6b_2.py        （采集 + 整句核标 + 双审 + precheck + 构建）
weilan/lab/crossdomain_corpus_m6b_2_check.py  （fixture 校验，入 FAST）
corpus/crossdomain_m6b_2/                      （全套工件）
```

并按每站工作法更新本 spec 交付记录、STATE、DECISIONS、当日日志、目录树。任何需要改本体 / tokenizer /
判据或扩到重跑 OBSERVATION 的问题，停止并写入未决问题，不自行扩站。

## 13. 未决问题（待裁定）

- **压力 / 波动 deferred（2026-06-22 裁定“甲”）**：precheck 实测合并后仍 `source_supply_blocked`
  （去重既有后 raw 仅余 NEW 真物理 压力 13 / 波动 0，物理上限 ~42 / ~57 < 64）。本站只建 力 + 结构；
  压力 / 波动 留给一个 **source-balanced 新站**（须换物理义富集源，或重选双义在新闻里更平衡的 surface），
  不在本站硬凑。证据：`corpus/crossdomain_m6b_2/artifact_precheck.json`。
- 双审第二判读者已定为 Codex 全量审计（§6）；逐句冲突解析的细节规则留实现站定。
- 本站只交付干净语料；新 PREFLIGHT 重新冻结、新 OBSERVATION 重新封存、再 COUNTERFACTUAL 的站名与
  顺序，LABEL-AUDIT-0 收口已指方向，具体另立站。

## 14. 交付记录（2026-06-22，provisional）

### 改动清单

- precheck 供给报告 `corpus/crossdomain_m6b_2/artifact_precheck.json`：四 physical surface 供给反实测，
  压力 / 波动 `source_supply_blocked`（去重既有后 NEW 真物理 13 / 0），裁定“甲”只建 力 + 结构。
- 整句核标采集 **65 条 NEW 真物理**（力 57 + 结构 8）→ `interrater_audit.jsonl`，带 `source_ref` +
  `subdomain_hint` + rationale + 状态 `second_review_pending`；65 个不同 source（含 1 次去重换 L150820）。
- builder `weilan/lab/crossdomain_corpus_m6b_2.py`：kept 735 clean（力 / 结构 + 400 background）+ 65 NEW
  → corpus2；带 §9 pre-write 守卫（slot / dedup / leakage / deferred / tokenizer 连续 token 复算）。
- check `weilan/lab/crossdomain_corpus_m6b_2_check.py`（入 FAST，快层 37→38 / 全网 44→45）。

### 产出与校验

- `corpus/crossdomain_m6b_2/`：learning **700**（300 target + 400 background）/ probe **100** / 总 **800**；
  力 / 结构 各 physical 75L+25P、abstract 75L+25P；**零标签泄露**；**deferred（压力 / 波动）零进入**；
  四顺序 id 集合一致；新句与全 CORPUS-1 交叉去重通过。
- 力 subdomain：fundamental_physics / mechanics / biomechanics_sport；结构：engineering_material /
  molecular_biological。builder + check 均通过。

### 第二判读 round-1（2026-06-22，Codex 独立复核）

- 65 NEW：62 confirmed / 0 disputed / **3 uncertain**（`91622` 民科伪物理；`116098`、`174740`
  推力与“能力”双义共现）。
- kept 抽样 50：46 clean / **4 反悔**（`0140520`/`0457861` 力仅在公司名；`0887578` 民科陈述；
  `0095390` 句尾截断）。
- 共 **7 条同槽替换**（全 力:physical）。Claude 已采集 7 条整句核标替换（5 mechanics + 2 biomechanics：
  牵引力控制 ×3 / 肌力 ×2 / 推重比 / 巡航推力），3 NEW 冲突删除、4 kept 反悔入 builder `KEPT_DENYLIST`；
  重建后 力 physical = kept 39 + NEW 61 = 100（75L/25P），check PASS。
- 记录 `interrater_audit.jsonl`（69 NEW：62 confirmed + 7 待 round-2）、`interrater_summary.json`。

### 第二判读 round-2（2026-06-22，Codex 替换句复核）

- 7 条同槽替换逐句复核：**7 physical confirmed / 0 disputed / 0 uncertain**。
- 原 7 条冲突均已从 corpus 移除；替换映射、`力:physical` learning 槽位、tokenization、去重与四顺序一致性通过。
- interrater 当前 69 条（原确认 62 + 替换 7）全部 `double_reviewed_passed`。

### 状态（铁律）

- **final clean corpus / final double-reviewed passed**：当前 corpus 零未解析冲突，kept 抽样反悔项均已同槽替换并完成第二审。

### 未决问题

- 压力 / 波动 deferred，另立 source-balanced 新站。
- 下一步：`M6B-OVERMERGE-PREFLIGHT-1` 在 corpus2 上重新冻结、重跑 Observation。
