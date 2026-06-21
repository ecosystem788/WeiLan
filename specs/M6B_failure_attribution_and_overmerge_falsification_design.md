# M6B-FAILURE-ATTRIBUTION & OVERMERGE-FALSIFICATION 设计(语义断桥路线总纲)

状态:**路线总纲持续有效；第 0 站与第 1 站已完成，第 2 站待开**。本文件先于任何
运行落盘(每站工作法第一步);后续各站到站再补各自详细申报与交付记录。
归属:用户委托设计(2026-06-19 对话收敛);Claude 落地申报。
证据指针(已核实):
- 主链关闭 collapse:weilan/semantic_competition/slot_competition.py:50
  (`allow_collapse_apply=False`)、weilan/kernel/step.py:232(崩溃路径 gated)。
- 类型层第三四层未建:weilan/memory/online_type.py:14-51(Layers 3-4 reserved,
  `EVENT_PRESSURE_OBSERVED/SPLIT_REQUIRED/REGROUP` 从不 emit)。
- 评分历史兜底语句:weilan/lab/eval_20_8d.py:207-219(`_polysemy_verdict`
  固定返回 "cross-sentence type machinery not built yet",非 30k 实时根因)。
- 聚类判据 v2:weilan/memory/type_clusters.py:48-53、232-264
  (`AVG_LINK_THRESHOLD=SPLIT_CEILING=0.46`、`SPLIT_DELTA=0.125`、
  `_cut` = link<ceiling ∧ gap≥split_delta ∧ 两侧≥MIN_SIDE)。
- 反事实定罪方法论母本:specs/M6a_profile_drift_design.md(冻结消融三证)。
- 规模墙:STATE.md M6b 节(store ~N^1.5,100k 不可行)。

## 路线定性(一句话)

本路线**不是为了建 collapse**,是为了**证明当前 append-only 在线类型形成到底
需不需要 collapse**。在拿到"需要"的可证伪证据之前,不建任何语义层崩溃器官
(宪法第 1、2 条;ONLINE-2 历史精神)。

## 背景事实(已测/已核实,记录在案)

- 30k official floor = **27/36 < 30**,失分集中在 `attribute_role_contrast` 与
  `polysemy_split`;施受反转(agent/patient)与因果方向**未坏**(STATE.md M6b 节)。
- 30k content_forecast 副审计显**域词收敛苗头**:per_occ 0.682→0.535、24 词全降、
  A 域锚 0.421 < B 泛化 0.504(预注册,不进 verdict)。
- `eval_20_8d.py` 的 "cross-sentence type machinery not built yet" 是 **20.8d
  基线(M3 之前)的固定兜底字符串**:winner 未把 `POLYSEMY_SUBJECT` 与 mapped
  head 配对即返回。M3c/M3d/M4b **已建过**该机制(多义 5→9 批量、召回 LOO 8/10)。
  故正确根因表述是:**建过的机制在 30k 真实流下没兑现成评分需要的 winner
  pair**,而非"机制没建"。**该字符串在 30k breakdown 里反复出现,但反复出现 ≠ 反复确认根因**——它不得
  作为真实根因写入任何裁决。

## 六条共识(本路线核心红线,逐条机器化或可证伪)

1. **谨慎机制派**:不直接建 semantic collapse/regroup;先证明缺口咬人。
2. **探针先行**:先造能杀死"需要 collapse"主张的检查,再决定建不建。
3. **只能做 kernel 投影**:若真要断桥,只能把 type/semantic cluster 投影成
   kernel carrier、由 kernel 算子裁决;**禁止 type 层自建第二套 collapse**
   (KERNEL-PRINCIPLE-CONTRACT 第 11 条)。
4. **near-zero 先做 readout**:只给局部竞争场装"差异趋零"观察口,不定义全局重启。
5. **跨域语料必须真实造桥**:无跨域同形词压力,overmerge 探针是假阴性机器。
6. **FLOOR-REPAIR 与 OVERMERGE 独立性是假设、不是事实**:固化前先诊断;若
   polysemy 根因落在聚类判据或 type-relation 兑现链,则二者**合并为同一判据
   实验**(欠分裂 + 过合并一起测/一起调/一起定线)。**绝不在测量前调被测旋钮**。

> 第六条的工程要害:`polysemy_split` 失分(该分的没分开)与 overmerge(不该合的
> 合一起)很可能是**同一个判据旋钮(0.46 + 0.125)的同向症状**——都指向"30k 真
> 实流下判据不够爱分裂"。若 FLOOR-REPAIR 靠把判据调得更爱分裂来修 polysemy,
> 会顺手把 overmerge 也减掉,使探针变绿——那是**考前改题,不是审判 append-only**。

> **【2026-06-20 诊断更新,见 DECISIONS】** 第 0 站逐题归因实测:polysemy 5 失分 =
> 3×layer6(scorer 覆盖,winner 已闭合)+ 002 layer4(兑现链)+ 003 layer3 **降级**,
> **无干净 layer3**——polysemy 主因**不在**聚类判据(0.46/0.125),第六条担心的"同旋钮"
> 未被证实。**裁定改为:FLOOR-REPAIR 与 OVERMERGE 暂按串行**(理论同源 ≠ 工程合并站点)。
> attribute layer1 = PROFILE-DRIFT 复发,大概率前置门控、几乎确定触发死刑线、不在本路线
> 修。CROSSDOMAIN-CORPUS-1 已于 2026-06-21 完成，OVERMERGE 前置桥压已解除、现可另审。

## 第 0 站:M6B-FAILURE-ATTRIBUTION-0(诊断,不修)

**输入**:30k(及可达里程碑)floor breakdown 逐题。
**目标**:把 27/36 每个失败项**反事实定罪**到层,输出 FLOOR-REPAIR 与 OVERMERGE
的**串行/合并**裁定。**只诊断,不动任何信号侧参数**。

归因六层(逐题落一层,带反事实证据,非相关):
1. 候选生成通道(role_rules:该出的槽没出,如 `modifies` 未生成);
2. slot competition / winner 选择(候选在但竞争没选中);
3. type cluster 判据(0.46 / 0.125:该分的没分 / 不该合的合);
4. type relation / recall evidence 已存在但未兑现进 winner(关系链/召回证据/
   winner pair 三者没闭合);
5. 规模真实流画像退化(PROFILE-DRIFT 同族,比率被开放词表稀释);
6. 评分器历史归因字符串失真(题目映射表覆盖,非微澜能力)。

**反事实定罪要求(复用 PROFILE-DRIFT 三证法,lab 侧、不切主链)**:每个归因必须
由一次干预实证——冻结/隔离/替换该层后失分是否精确复现或恢复。例:
- 疑层 1 → records-only 复现 + 候选层旁路对照;
- 疑层 3 → 冻结该 surface 的聚类(或临时改 split 仅在副本)看失分是否随之动;
- 疑层 5 → 冻结画像(records/recurrence 仍真实)看 floor 是否恢复(PROFILE-DRIFT 铁证形)。

**输出裁定(本站唯一交付)**:
- attribute 半若落**层 1**(候选通道,与判据正交)→ **可单独先修**,但碰先天层,
  必须带 **M1 零位移保护**(generalization_m1_check 绿、profile_strict/few_shot 不位移)。
- polysemy 半若落**层 3 或层 4**(判据 / type-relation 兑现)→ **不得单独先修**,
  与 OVERMERGE-FALSIFICATION-1 **合并**为同一判据双向实验。
- 任一半落**层 6**(评分覆盖)→ 改题侧覆盖,不算微澜能力失分,不进 floor 腐蚀账。

**第 0 站杀死测试**:
- 归因器变异:把一个其实正交的失分**硬归**到判据层 → 反事实干预后 floor **不**
  随之恢复,定罪**必须被拒**(证明定罪是因果不是相关)。
- 串/合裁定变异:构造一个 polysemy 失分明确落层 1 的合成场 → 裁定必须输出
  "串行",不得误判"合并"(反之亦然)。

## 第 1 站:M6B-CROSSDOMAIN-CORPUS-1(真实造桥)

**状态:已完成(2026-06-21)**。详细申报与交付见
`specs/M6B_crossdomain_corpus_1_design.md`；本站只造桥，不输出 OVERMERGE verdict。

真实**采集**(非模板冲压——DECISIONS 2026-06-12 模板造假吸引子教训)共享 surface、
跨域义项语料:物理光/文学光、物理场/气场、物理力/意志力、经济波动/情绪波动、
市场压力/心理压力、结构(物理/社会/文学)……让受控/同形词在两个真实语境都高频出现。
**红线**:学习语料(无标注);"跨域同形"身份**只在 lab 侧用于观测**,绝不作为
标签进信号侧(宪法第 3 条);overmerge 是否发生由系统自竞争裁,不由我们告知。

**关键设计点(绕开规模墙)**:overmerge 的桥压来自**语料构造**,不来自**规模**。
故 falsification 在**可达尺度(≤10k)**即可判定,**不被 store ~N^1.5 / 100k 不可行
卡死**——这把 STATE"100k 不可行"开放缺口与本路线解耦。

## 第 2 段:OVERMERGE 审判链（拆为三站）

为防“先看见混簇、再围绕它设计必然恢复的干预”，原大站
`M6B-OVERMERGE-FALSIFICATION-1` 拆为：

```text
M6B-OVERMERGE-PREFLIGHT-0
→ M6B-OVERMERGE-OBSERVATION-1
→ M6B-OVERMERGE-COUNTERFACTUAL-1
```

- PREFLIGHT：冻结输入/常量/runner/full-36 floor/schema，只输出 ready/blocked；
- OBSERVATION：四顺序、五里程碑只观察，最多输出嫌疑，不干预；
- COUNTERFACTUAL：只对观察站封存的嫌疑簇做反事实定罪，禁止事后挑靶。

### 第 2A 站:M6B-OVERMERGE-PREFLIGHT-0（只验可运行性）

详细申报见 `specs/M6B_overmerge_preflight_0_design.md`。本站只输出
`preflight_ready/preflight_blocked`，不产生嫌疑、主 verdict 或 modifier。

三条硬边界：

- `full_36_baseline` 只作为后续 floor 比较的 scene baseline，不参与 verdict，不解释能力变化；
- 常量只从已确认的 production authority 读取；缺名、多候选或来源不明立即 blocked，不猜别名；
- smoke 只留 path receipt；临时 cluster/type/deposition 状态必须在已删除的 throwaway namespace，
  不得成为 OBSERVATION 输入。

### 主判决与 modifier

主 verdict 保持四类：

```text
healthy_convergence
false_convergence
divergent_expansion
inconclusive
```

顺序敏感不升为第五类，改为独立 modifier：

```text
order_sensitive
floor_regression
probe_confusion
counterfactual_guilty
```

### 第 2B 站:M6B-OVERMERGE-OBSERVATION-1（只观察）

在跨域语料上跑现有 append-only former,**四类 verdict 预注册,双面可亮**:

- **健康收敛(→ 不建器官)**:per_occ 在官方里程碑间↓ ∧ floor ≥30/36 ∧ 跨域同形
  词**分岛**(同 surface ≥2 stable cluster、各自召回各自域、跨域召回不串)∧ 无
  overmerge 反事实定罪。
- **假收敛(→ 进第 3 站)**:per_occ↓ ∧ floor↓ ∧ 失分**反事实定罪到跨域 overmerge**
  (见下)。
- **发散膨胀(→ 不建 collapse,先查召回/index/候选规模)**:per_occ 不降或升 ∧
  cluster/member 线性增长不衰减 ∧ floor 可守可掉。
- **不可判定(→ 不建,补探针或修前置)**:floor 掉但反事实不能证明 overmerge,
  或**桥压不足**(跨域 surface occurrence 低于预注册阈值),或第 0 站前置未过。

OBSERVATION 不直接落四类 verdict，只产出
`suspect_overmerge/suspect_oversplit/suspect_order_sensitivity/no_obvious_pathology/inconclusive`。
四类 verdict 待 COUNTERFACTUAL 后综合裁决。

### 第 2C 站:M6B-OVERMERGE-COUNTERFACTUAL-1（反事实定罪）

**反事实定罪标准(核心牙,lab 侧、不切主链)**:嫌疑 cluster A 被怀疑过度吞并某
跨域义项 → 三选一干预:(a) freeze A 不再吸收新 occurrence;(b) 临时 split A→A1/A2;
(c) 从 recall/type support 隔离 A 的跨域 lineage → 复测 floor + domain-specific
probe → **恢复才定罪 overmerge;不恢复则 append-only 无罪,另查根因**。

加严硬线：干预必须**同时**改善 held-out probe、不得伤害同义项不同领域控制、不得
牺牲完整 36 题 floor；缺一不得落 `counterfactual_guilty`。

**审判链杀死测试**:
- 假收敛伪造:人造 per_occ↓ 但 floor 掉是别的原因的曲线 → verdict 落**不可判定**,
  不得落假收敛。
- 桥压哨兵:跨域 occurrence 不足时 → verdict **必须**落不可判定(桥压不足),
  **禁止**报健康收敛(防假阴性)。
- 测量前调旋钮牙(第六条机器化):若在第 0 站输出"合并"裁定前,检测到
  `SPLIT_DELTA/AVG_LINK_THRESHOLD` 被改 → 红线检查报红。

## 第 3 站(条件触发):M6B-KERNEL-PROJECTED-TYPE-REGROUP-1

**仅当**第 2 站判**假收敛**才立站。形态**只能**是 kernel 投影:
```text
type cluster / semantic island  → kernel Carrier
overmerge evidence              → pressure / suppression / diversity_drop(kernel 可读)
kernel OligarchDetector/CollapseGate → decision
kernel RegroupOperator          → old type identity breaks(旧 type_id 不延续)
new type candidates             → next occurrence competition
```
语义层只负责:提供 carrier、上下文证据、压力观测、回归验证。collapse/regroup
裁决权归 kernel。

**kernel 投影死刑线(机器可检查)**:
- `online_type.py` / 任何 type 层**不得 emit 独立 collapse/regroup**;保留事件名
  不得成为独立机制。
- 真断桥必须走 `apply_kernel_collapse_regroup_path`(调用可 grep 实证)。
- 允许新增 semantic/type → kernel carrier **projection adapter**,但 adapter **只做**
  carrier 化 / 证据映射 / 回归记录;**不得自行判断 `collapse_ready`、不得自行
  break identity**;`collapse_ready` 与 regroup contract **必须来自 kernel**。
- `allow_collapse_apply` 仅在 **type-carrier 投影竞争**里可开;**句内 slot 竞争
  永远 `False`**(slot_competition.py 不变)——崩溃只在高频类型层、不在句内。
- 违反任一条 = 违 KERNEL-PRINCIPLE-CONTRACT 第 11 条,该站作废重做。

## 正交并行站:NEAR-ZERO-READOUT-1

只做一件小而关键的事——把"差异趋零"从普通 `yield` 里显式读出:
```text
有 carrier ∧ advantage_spread 低于阈值 ∧ q 近均匀 ∧ 无有效 transfer ∧ 无足够沉积价值
  → readout = near_zero_difference → 不沉积,等待扰动
```
**边界**:只做**局部竞争场** readout(单 slot / 单 surface);**不是**全局环归零、
**不是** 0→1 重启、**不是** M7。它给未来全局环留**观察口**,不实现重启机制。
当前 cycle.py 仅 `carrier_count==0` 才 `wait_for_difference`(cycle.py:326),
非空近均匀场落 `else→yield`,本站补的就是这盏灯。

**杀死测试**:near_zero / collapse_ready / normal-yield **三态不混**——把近均匀场
误判为 collapse 或正常竞争都被抓;`carrier_count==0`(空场)与 near_zero(满场零差异)
两种"归零"区分清楚。

## 未决问题(待各站到站裁定,不预设魔数)

- ~~跨域语料来源/规模/采集合法性~~ **已由 CROSSDOMAIN-CORPUS-1 站定**：
  Leipzig + Wikimedia API 真实原文，1200 条总量，8 主桶各 100 条，许可/来源/revision/
  checksum/receipt 完整落档；verification bucket 只在 lab 侧。
- per_occ 收敛阈值、桥压不足阈值、advantage_spread 近零阈值——**待真实数据导出,
  不预设魔数**(同 M3c 量纲修正、WALL 阈值留基准定的传统)。
- 第 0 站若判"合并",合并实验的判据双向通过线(欠分裂线 + 过合并线)如何同时钉死
  而不互相洗绿。

## 交付记录(实现后逐站填;考前申报此处留空)

各站收官时在本节追加:① 改动清单 ② run_all 尾部 ③ 变异输出 ④ 本站未决问题;
raw dump 归 logs/;裁决归 DECISIONS、事实归 STATE,本文件不复述验收输出。
**本文件只记录考前申报与路线裁定,不接收运行成功后反向改写通过线**(防跑完再把
verdict 定义调到刚好通过——同"冷过不洗绿"口径)。

### 第 1 站:CROSSDOMAIN-CORPUS-1

- 改动:`specs/M6B_crossdomain_corpus_1_design.md`、`corpus/crossdomain_m6b_1/`、
  `weilan/lab/crossdomain_corpus_m6b.py`、`crossdomain_wikimedia_collect_m6b.py`、
  `crossdomain_corpus_m6b_check.py`。
- 结果:1200 条 = 1000 learning + 200 held-out；目标 8 桶各 100 条(75+25)，
  四个 surface 双侧 1:1；背景 400 条。
- 审计:扫描 1,100,107 句；精确重复拒绝 380，近重复拒绝 1；四顺序成员集合一致；
  学习文件零 lab 字段泄露。
- 验证:`python -m weilan.lab.crossdomain_corpus_m6b_check` →
  `PASS ... total=1200 learning=1000 heldout=200`。
- 未决:per_occ 收敛线、里程碑与四类 verdict 数值仍归第 2 站预注册；本站不得提前解释
  cluster 是否健康分岛。
