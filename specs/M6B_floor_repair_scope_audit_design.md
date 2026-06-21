# M6B-FLOOR-REPAIR-SCOPE-AUDIT-1 设计(FLOOR-REPAIR 范围审计)

状态:**考前申报,先于实现**。分支 `feature/m6b-floor-repair-scope-audit-1`。
归属:M6B-FAILURE-ATTRIBUTION-0 下游;**确定 FLOOR-REPAIR 真实范围,不修复、不调参、不动信号侧**。
证据指针:DECISIONS 2026-06-20(merged 纠正 + 串行 + attribute 死刑线预注册 + layer6 防洗分)、
`specs/M6B_failure_attribution_and_overmerge_falsification_design.md`、
`specs/M6a_profile_drift_design.md`(PROFILE-DRIFT 死刑线)、
`memory_store/m6b_30k_forensic_snapshot/`、`memory_store/m6b_failure_attribution_0_trace.json`。

## 1. 一句话目标

在**不跑帧流、不修任何东西**的前提下做两个薄核,把 FLOOR-REPAIR 从"看着像三块"收敛成
"实测该修哪几块"——核心是判定 **attribute layer1 是否触发 PROFILE-DRIFT 死刑线、根本不该在候选规则层修**。

## 2. 性质与边界

- 诊断/审计,**不修复**:输出是范围裁定 + 死刑线判断,不动 role_rules/scorer map/任何信号侧。
- **不跑帧流(O(N²) 禁区)**:复用 forensic snapshot + 第 0 站 trace;若必须重算,**只允许重算
  O(N) 分布画像(profile)**,禁止重建 scheduler 重跑 30k。
- **串行不合并**(DECISIONS 2026-06-20):本站只管 FLOOR 侧,不碰 OVERMERGE(等 CROSSDOMAIN-CORPUS-1)。

## 3. 第一步:可复算性盘点(artifact-first,不足就停)

开工先盘点两薄核所需字段在既有工件里齐不齐:
- **layer6**:第 0 站 trace 里 poly_fruit_002/003、perturb_type_apple_sweet 的
  closed winner + winner head + scorer 判定在不在。
- **attribute**:attr_mod_001/002/003 + perturb_attr_red_apple 的候选生成记录(modifies 候选有没有)、
  红等词的 `property_score`、SVO-cap / 词对门判定在不在。

不足时分级处理:
- 缺 type/assignment 级 → 复用 forensic snapshot;
- 缺候选生成/画像级且**只需 O(N) profile 复算** → 允许一次轻量 profile 重算(分钟级,非帧流);
- 需重建 scheduler 重跑帧流 → **停,留问题,不擅自重跑**(同第 0 站铁律)。

> 关键可行性洞察:attribute 诊断要的是"30k 后红的 property_score / 候选生成",这是 **O(N) 画像统计**,
> 不是 O(N²) 的 store/recall。重算画像比重跑帧流便宜几个数量级,故本站可行,不被规模墙卡死。

> **profile 复算红线**:复算**必须复用当前 language ingress / tokenization / profile 公式**
> (`tokenize` → `build_profiles`),**不得以后验字符串(substring)搜索补造 token / occurrence / profile
> 计数**——否则等于 lab 侧自造一套"红"的世界。语料切片复用 forensic snapshot scene fingerprint
> 锁定的同一 30k 范围。

## 4. 薄核 A:layer6 scorer coverage audit

确认 poly_fruit_002/003、perturb_type_apple_sweet 是否真为"**系统已闭合正确 winner,仅 scorer map 未覆盖 head**"。

逐题判据(全部成立才算 layer6 确认):
1. baseline 有 closed winner(非 deferred);
2. winner 表达了方向正确的 `苹果→head`(head 是该题期望义项的合法表面);
3. 失分**唯一原因**是该 head 不在 scorer map(`POLYSEMY_HEAD_MAP`/`TERM_MAP`);
4. M3c/M3d type evidence 与该义项一致。

**防洗分红线(本站只审计,不改 map)**:本站**不动 scorer map**。即便确认 layer6,补 head 也归后续
FLOOR-REPAIR,且只补"已闭合、方向正确、证据足够"的 head,不放宽判据。本站产出仅"layer6 成立/不成立 + 证据"。
后续补 map(非本站)须**逐题证明**:① winner 已闭合 ② 方向正确 ③ head 来自系统 winner/type evidence
(非 lab 臆造)④ scorer 只是没收录**同义** head。**禁止**为让题过把模糊/近义 head 收进去——那是洗分。

杀死测试:
- 无 closed winner 的题报 layer6 → 必须拒;
- winner 方向错(苹果→错义)却报"已答对" → 必须拒;
- 构造"放宽 map 就能过"的题 → 不得算 layer6(那是洗分,不是覆盖)。

## 5. 薄核 B:attribute static-gate recurrence audit(本站核心)

### 5.1 核心切分(本站唯一最重要产出)

对每题,判定 `attr:红:苹果`(及同类裸定语 modifies)候选:

```text
未生成(前置门控)   ← 静态画像/阈值在竞争前枪毙候选 = 违宪,不在候选层修
  vs
生成后竞争输(权重) ← 候选进了竞争但 advantage 不够 = 可在竞争层议
```

两路修复方向完全不同,**不得混判**。这是整站的产出核心。

### 5.2 逐项查清

- 红等词的 30k `property_score` 是多少,跌破了哪道静态门
  (`SVO_LEFT_PROPERTY_CAP=0.4` / `PROPERTY_PAIR_THRESHOLD=0.2`);
- `generate_role_candidates` 对该句的输出里,modifies 候选**在不在**;
- 形态C(modifies 分支豁免 SVO 排除)为何 10k 有效、30k 失效;
- 存不存在"**不动 M1**"的修法。

### 5.3 死刑线触发条件(预注册判据)

判 **触发 PROFILE-DRIFT 死刑线**(→ 上交架构/自调节层,attribute 移出 FLOOR-REPAIR)当且仅当:
- 候选**未生成**(前置门控成立),且
- 任何能让候选重新生成的修法,都**必须**牺牲 M1 泛化或硬压全局统计
  (即拆/改 M1 赖以成立的 `PROPERTY_PAIR_THRESHOLD=0.2` 词对门机制)。

判 **不触发**(attribute 留 FLOOR-REPAIR):
- 候选**生成后竞争输**(权重问题,可在竞争层议且不动 M1),或
- 存在干净的"不动 M1"修法。

> 机理预判(待本站证实/证伪,**非结论**):大概率"未生成 + 触发死刑线"——PROFILE-DRIFT 根因即前置门,
> 红画像在真实语料下必然渐兼类、跌破任意固定阈值,而词对门 0.2 正是 M1 机制本身。本站的价值正是把这个
> 预判**实测钉死或推翻**,不是替它下结论。

**"不动 M1 修法"判定分两层(防"理论上能修"放行)**:
1. `candidate_fix_hypothesis`——本站可提"看似不动 M1 的修法候选";
2. `m1_zero_displacement_check`——**仅当**该候选通过 M1 零位移实测(`generalization_m1_check` 绿 +
   `profile_strict`/`few_shot` 不位移),才算"存在不动 M1 修法"。

只有 hypothesis、没过 check,**不得**判不触发(默认偏向 triggered/candidate)。

杀死测试:
- 候选明明在 `generate_role_candidates` 输出里却报"未生成" → 必须抓;
- 报"存在不动 M1 的修法"但该修法实测使 M1 测量位移 → 必须抓(**M1 零位移是死刑线判定的硬约束**);
- `0.46/0.125` 或任何信号侧阈值在本站被改 → 报红(本站只审计)。

## 6. 输出:FLOOR-REPAIR 范围裁定

```text
floor_repair_scope =
  layer6_confirmed: [题号...]         # 后续补 scorer map(带防洗分红线)
  layer4_in_scope: poly_company_002   # 兑现链修复(第 0 站已定罪)
  attribute_layer1:
    verdict = static_gate_deathline_triggered | static_gate_deathline_candidate
            | competition_weight_fixable | inconclusive
    # triggered      → 候选未生成 ∧ 无过 check 的不动-M1 修法:上交架构/自调节层,移出 FLOOR-REPAIR
    # candidate      → 高度疑似但证据未齐(缺 profile / M1 check 未跑):不进 FLOOR-REPAIR,补证
    # weight_fixable → 候选生成后输,或有过 check 的不动-M1 修法:留 FLOOR-REPAIR + M1 零位移保护
    # inconclusive   → 切分不清:补探针
```

attribute verdict 为 triggered / candidate / inconclusive 时,**attribute layer1 不进 FLOOR-REPAIR**
(只有 weight_fixable 才留)。`triggered` 是宣判(证据已满足预注册判据),`candidate` 只是预判待证——
二者**不得混用**,DECISIONS 读起来不会把"疑似"当"已判"。

## 7. 红线

- **只测不改**:不动 role_rules/scorer map/type_clusters/任何信号侧;`0.46/0.125` 及画像阈值冻结,位移报红。
- **不跑帧流**;profile 复算仅 O(N),需 scheduler 重跑即停、留问题。
- 标签不进信号;**M1 零位移是死刑线判定硬约束**。
- 不合并 OVERMERGE;不因审计便利扩大裁决。
- 纯逻辑/坏路径检查入 fast tier(回归网只增不减);真实诊断脚本手动跑,不进 fast tier。

## 8. 不做清单

- 不修 attribute、不补 scorer map、不调阈值(都是后续的事);
- 不跑 CROSSDOMAIN/OVERMERGE;
- 不建 collapse/regroup;
- 不因"大概率触发死刑线"就跳过实测直接上交(预判必须被本站证据兑现)。

## 交付记录(2026-06-20,Claude 执行——Codex 额度耗尽)

### 改动清单
- 新增 `weilan/lab/m6b_floor_repair_scope_audit.py`(诊断器官,`--validate`):artifact-first
  读第 0 站 trace + M1 反事实,**不跑帧流、不改信号侧**,词对门临时 monkeypatch 在 finally 恢复。
- 新增 `weilan/lab/m6b_floor_repair_scope_audit_check.py`(纯逻辑变异自测,入 fast tier)。
- `run_all` FAST_CHECKS 31→32。产出 `memory_store/m6b_floor_repair_scope_audit.json`。

### run_all 尾部
- 器官 + 检查单跑 PASS;`run_all --jobs 4` fast tier **32/32 green, 457.5s**。
- (full tier `--all` 含 perf 提交前补跑。)

### 变异输出
- 6 check + 4 自测全过:layer6 坏 winner/topology 被拒、verdict 三路由(weight_fixable/
  triggered/candidate)、threshold tamper 被抓、零出现词 property_score 返回 None。
- 实测暴露并修正一处自身 bug:`gate=round(red,6)` 抬高门致红假"未恢复";去 round 后红恢复。

### 关键实测结论
- 薄核 A:三个 layer6 题全确认 coverage(winner 已闭合,仅 scorer map 未收录 head)。
- 薄核 B:attribute 四题全 `not_generated_front_gate`;红 30k `property_score=0.1395<0.2`。
- 死刑线**未触发**:降门到 0.1395 → 红苹果恢复 ∧ M1(marker 14/14·strict 0/4·few_shot 4/4)
  不动 → `competition_weight_fixable`。**Claude 自押的"几乎确定触发"被本站实测推翻**(预判可被
  自己的探针杀死,spec"不因预判跳过实测"红线兑现)。

### 未决问题
- 该非-M1 修法是 PROFILE-DRIFT 否决的治标降门(红持续稀释→更大尺度跌至 0 时降门=放行零样本=
  才真撞 M1;根治=局部上下文生成候选,动 M1)。**接受治标 vs 上交架构层是用户工程决策,本站不裁**。
- 死刑线未被**穷尽**排除:本站证"存在一个不动-M1 修法",非"无任何修法动 M1";triggered 留待穷尽。
- layer6 补 map(后续 FLOOR-REPAIR)须逐题证明四条件,禁洗分。

裁决归 DECISIONS、事实归 STATE;本文件不复述验收输出,不接收运行后反向改写判据。
