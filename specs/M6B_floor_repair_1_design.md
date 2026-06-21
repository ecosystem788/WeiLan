# M6B-FLOOR-REPAIR-1 设计(30k floor confound 解除)

状态:**考前申报,先于实现**。分支:在 `feature/m6b-floor-repair-scope-audit-1` 下游另开
`feature/m6b-floor-repair-1`(待项目方定;不擅自开)。
归属:M6B-FLOOR-REPAIR-SCOPE-AUDIT-1 下游;**M6B 第一个包含信号侧修改的修复站**
(此前 failure-attribution-0 / poly_company_002 / scope-audit 三站均"只测不改")。
证据指针:DECISIONS 2026-06-20(SCOPE-AUDIT `verdict=competition_weight_fixable` + 串行 +
attribute 硬边界)、`specs/M6B_floor_repair_scope_audit_design.md`、
`specs/M6B_poly_company_002_attribution_design.md`、`specs/M6B_30k_forensic_snapshot_design.md`、
`specs/M6a_profile_drift_design.md`(PROFILE-DRIFT 死刑线)、
`memory_store/m6b_floor_repair_scope_audit.json`、`memory_store/m6b_failure_attribution_0_trace.json`。

## 1. 一句话目标

只修 SCOPE-AUDIT 实测定的三块(layer4 兑现链 + layer6 上下文线索覆盖 + attribute 治标降门),把 30k
floor 从 27/36 收复到 **≥30/36**,解除 quality confound——让 content_forecast 的"域词收敛苗头"
(per_occ 0.682→0.535、A 域锚 0.421 < B 泛化 0.504)能被正式解读。不扩大、不合并 OVERMERGE、
不重跑 30k 帧流。

**口径(2026-06-20,trace 实读后纠正)**:本站目标是**解除 floor 评测/候选层 confound、恢复 M6B
后续观测资格**,**不是**修复系统能力缺口、更不是证明微澜已学会水果义类型判断。floor 恢复(~35/36)
几乎全靠治标(layer6 cue 覆盖 + attribute 降门),**`floor 恢复 ≠ 30k 学会水果义`**。

## 2. 性质与边界(本站性质转变)

**统一判据:评测世界分层 / 跨世界零污染(2026-06-20,FLOOR-REPAIR 第一性原则)**。评测层与信号常量被
**三个语义不同的世界**耦合共用:① 受控 42 句 baseline 世界(多义 5/10、M3c→9/10 的能力论证锚);②
30k 真实流世界(floor confound、域词收敛观测);③ 历史诊断快照世界(SCOPE-AUDIT gate=0.2、forensic
27/36)。**一个世界的修复不许污染另一个世界的真相**,每处评测/锚必须标明所属世界。三块按此分层:layer6
cue **可 scoped**(评测侧默认关,只 30k floor/forensic/VERIFY 开)→ 受控/ablation/M3c 逐位不变;
attribute 降门**不可 scoped**(信号侧全局)→ 必须实测受控涟漪(§3.2,已测=0);SCOPE-AUDIT redline
**解耦保留历史锚**、live 守护移交新 check(§5)。**裁定不重构**(为概念建造违宪法第 2 条,且 100k 仍被
store O(N²) 墙挡)——只立此轻统筹判据,亦为将来 OVERMERGE/CROSSDOMAIN 立规。

- **第一个包含信号侧修改的修复站(精确口径)**:**attribute 改 `role_rules` 候选门;layer4 若落地则
  改 winner 兑现链——这两块才是信号/本体侧。layer6 仅改 lab `eval_20_8d` scorer coverage,不进入
  信号通路。**此前 M6B 各站都"只测不改",本站起进入"改"。
- **layer6 与 attribute 同属治标(非能力根治)**:attribute 治候选前置门(信号侧),layer6 治 scorer
  对上下文 cue 的承认(评测侧);**二者都不是跨句类型机制的根治**,只是 30k floor confound 解除补丁。
  风险因层不同(信号侧 vs 评测侧),理论性质同为治标。
- **floor 验证不跑帧流**(O(N²) 禁区):修复后的 floor 恢复在 **30k sealed forensic snapshot +
  trace 30k profile** 上重测(第 0 站已证 sealed snapshot 精确复现 27/36),禁止重建 scheduler
  重跑 30k。
- **串行**:只做 FLOOR 侧;不碰 OVERMERGE(等 `M6B-CROSSDOMAIN-CORPUS-1`)。
- **冻结**:`AVG_LINK_THRESHOLD=0.46`、`SPLIT_DELTA=0.125` 不动(位移报红);layer6 cue 覆盖只在
  独立 `POLYSEMY_CONTEXT_CUE_MAP` 增义项定向、方向一致、有 winner 闭合的上下文 cue,不放宽判据。

## 3. 三块范围(逐块:改哪里 / 判据 / 风险)

风险/涟漪从低到高:layer6 < attribute < layer4。执行顺序与降级见 §6。

### 3.1 layer6 — 水果义上下文线索评分覆盖(contextual-cue coverage,评测侧,治标)

> **定性纠正(2026-06-20,trace 实读)**:这**不是** synonym-head coverage。三题 winner 闭合的是
> **句内关系**——`type_of(苹果→汁水)` / `modifies(果园→苹果)` / `asserts_property_of(甜→苹果)`,
> **没有任何 winner 把苹果归类到"水果"**(baseline_reason 自承 `cross-sentence type machinery not
> built yet`)。汁水/果园/甜 是**水果义上下文线索**,不是"水果"的同义词。补 map = 告诉评测器:当
> expected 是 `apple_fruit` 时,系统真实生成的这些 context cue 可作**水果义替身证据**——合法,但
> **治标**,**不得宣称系统已闭合 apple_fruit 类型判断**。

- **三题 winner head(trace 实读)**:poly_fruit_002→`汁水`(type_of)、poly_fruit_003→`果园`
  (modifies)、perturb_type_apple_sweet→`甜`(asserts_property_of)。
- **改哪里(map 结构让真相自己站着,不靠文档拄拐)**:**不混进**
  `POLYSEMY_HEAD_MAP["apple_fruit"]={水果}`(否则后人误读"汁水是水果同义 head"=埋雷)。
  `eval_20_8d.py` 新开显式结构:
  ```python
  POLYSEMY_CONTEXT_CUE_MAP = {"apple_fruit": {"汁水", "果园", "甜"}}
  ```
  评分函数分两路:**direct type head**(水果)/ **contextual fruit cue**(汁水/果园/甜),cue 路在
  reason 里明确标注"上下文线索替身,非类型判断"。
- **接受条件(四条,逐题证,替换旧"缺同义 head")**:
  1. winner 已闭合,非 deferred;
  2. winner 是系统真实产生的**句内关系**,不是 lab 伪造;
  3. cue 与 apple_fruit **方向一致**,且有 type evidence 支撑(`transfer_correct=true`、apple_fruit
     anchor > company,如 sweet 题 5 > 2);
  4. cue **只作为 contextual cue** 被 scorer 接受,**不声明它等同于 apple_fruit 类型判断**。
- **风险**:cue 覆盖比同义 head 更易撑松判据(开"看见甜就判水果"的漏斗);必须靠 §7 加强自测证明
  scorer 只在**特定 winner 结构 + 方向一致 + 无 company 污染**下接受 cue。

### 3.2 attribute — 词对门治标降门(信号侧,中风险 + known limitation)

- **现状(SCOPE-AUDIT 薄核 B + 死刑线判定)**:attr_mod_001/002/003 + perturb_attr_red_apple 四题,
  裸定语 modifies 候选**未生成**(前置门控);红 30k `property_score=6/43=0.1395 <
  PROPERTY_PAIR_THRESHOLD=0.2`,候选在竞争前被枪毙。verdict=`competition_weight_fixable`:降门到
  0.1395 → 红苹果恢复 ∧ M1 三项不动。
- **改哪里**:`weilan/language_ingress/role_rules.py:46` `PROPERTY_PAIR_THRESHOLD` **从 0.2 降到
  0.1395,或降到 red_30k_property_score 以下的最小固定值;不得降到使 score=0 的零样本词通过**
  (治标魔数要像手术针、不像铲子,不给宽自由度;§7 变异自测守);`SVO_LEFT_PROPERTY_CAP=0.4` 不动。
- **绑 M1 zero-displacement guard**(硬约束,见 §5)。
- **风险 = 本站 known limitation**(见 §4)。
- **受控涟漪实测(2026-06-20,补 SCOPE-AUDIT 真空)**:降门 0.2→0.1395 后受控 42 句 LOO/RESUB **30/36
  逐组逐位不变、0 题翻转**,M1 **marker 14/14·strict 0/4·few_shot 4/4** 零位移 → 按裁定规则(M1 零位移 ∧
  受控不降 ∧ 零样本不放行)**attribute 留 scope**。机理:降门只动 (0.1395, 0.2) 区间词,受控干净世界无词
  落此区间,30k 的红(0.1395)才在区间被救——同门两世界互不串。

### 3.3 layer4 — poly_company_002 兑现链(产品路径未定,最高风险,**非必达**)

- **现状(第 0 站定罪 layer4)**:eligible company evidence 已存在(对当前 occurrence 的 frozen
  blended relevance=0.485071 ≥ 0.46,方向 company,资格达门),但**没闭合进 winner**;诊断"共同
  projection readout"(纯 lab 函数,不进 records/type_store/下一帧)单独把该 evidence 投进 readout
  即恢复 canonical scorer。
- **本站工作**:把"已有 evidence 没兑现"在**产品侧**接通——让同一 eligible company evidence 真正
  闭合成 winner。**本站对 layer4 只承诺薄设计 + 最小接线尝试,不承诺修成**(layer4 是唯一可能牵动
  recall/readout/winner 生成链的部分,涟漪远大于另两块,强塞会把清晰修复站变成沼泽)。
- **改哪里(待执行时钉)**:第 0 站只做了诊断 readout,**产品兑现路径未定**。"没闭合进 winner"必须
  在产生 winner 的本体通道修(评测侧只读 winner、不产生 winner,故 layer4 比 layer6 深)。候选器官 =
  recall 支持通道(M4b `RECALL_SUPPORT_CAP`)或 readout/竞争闭合侧。**执行第一步是薄设计**:从第 0 站
  diagnostic projection readout 推导最小产品改动面。
- **硬约束**:① 复用第 0 站诊断证明的**同一** eligible evidence(relevance 0.485≥0.46);② **不改
  topology/assignment**(layer4 的定义就是 topology 对、只差兑现);③ 不偷标签(不读
  expected_role/type_anchor);④ 兑现后其他 8 失败项与原正确题零位移。
- **风险与降级**:产品路径若需动 `RECALL_SUPPORT_CAP` 等全局召回参数,涟漪面远大于补 map;若最小
  改动面不清晰、或会涟漪召回回归,**停下留问题、把 002 留作已知缺口**,不硬接——因为 floor≥30 已由
  layer6+attribute 达成(见 §6),layer4 是 34→35 的锦上添花,不阻断本站达标。

## 4. attribute 硬边界(known limitation,写死)

用户裁定原文,刻进 spec / DECISIONS / `role_rules.py` 改动处注释三处:

> 本修复只解除 30k floor confound。
> 它不宣称解决 PROFILE-DRIFT 根因。
> 若更大规模下红的 property_score 继续稀释并跌至无法降门而不放行零样本,则重新触发 PROFILE-DRIFT
> 死刑线,上交 M7 / 架构层。

降门是 PROFILE-DRIFT-1 否决过的魔数;接受它是**用户工程决策**(收复 floor 优先),不是理论胜利。
治标不羞答答地不修,也不伪装成根治。

## 5. 依赖锚迁移 + FLOOR-REPAIR check 接管 live(防洗绿)

**爆炸半径(实测)**:fast tier 里唯一被降门打破的是 SCOPE-AUDIT 的
`selftest_threshold_redline_catches_tamper`——它 live 读 `role_rules` 并断言"还原后 gate==0.2",降门即恒红。
forensic snapshot / failure-attribution fast check 纯逻辑、不 live-eval,不破;真 27/36 复现是手动 30k
路径、不入 fast tier。

**迁移原则:解耦保留历史锚 + live 守护移交(不退役、不偷改 0.2→0.1395)**。旧站封存铭牌留档案馆(守"当时
冻结场景"),新桥限重牌挂桥头(守"现在 live gate"),不互相抢工作。回归网只增不减:不删 SCOPE-AUDIT 的牙,
只把它从"抓 live gate"改成"证明当时没偷动 gate"。

执行三步:
1. **改 `m6b_floor_repair_scope_audit_check`**:redline selftest 不再读 live `role_rules`;改为验证**历史
   声明现场**(器官内 `DECLARED_FROZEN_SCENE` gate=0.2 / cap=0.4,篡改历史声明→抓)。器官 artifact(已
   commit)与 `threshold_redline()`(器官内部 monkeypatch 还原用)不动。
2. **新增 `m6b_floor_repair_1_check`(接管 live,入 fast tier)**:
   - 当前 live `PROPERTY_PAIR_THRESHOLD == FLOOR_REPAIR_DECLARED_GATE`(0.1395);`SVO_LEFT_PROPERTY_CAP
     == 0.4` 不动;
   - **attribute 安全窗**:红苹果 modifies 候选恢复 ∧ 零样本裸定语(score 0)仍被挡;
   - **M1 zero-displacement**:`generalization_m1_check` 常驻读 live gate,仍 marker 14/14·strict 0/4·
     few_shot 4/4;
   - **layer6 cue scorer 不滑成裸词漏斗**(§7 layer6-1..4),且 `accept_context_cues` 默认关、受控
     baseline 不受 cue 影响。
3. **run_all FAST_CHECKS**:保留 `m6b_floor_repair_scope_audit_check` + 新增 `m6b_floor_repair_1_check`。

**profile_drift_m6a_check**:导入 live `PROPERTY_PAIR_THRESHOLD`,用 `(gate+cap)/2`(inside)与 `gate*0.75`
(below)构造漂移带——降门后相对带**大概率自洽**(实现时跑确认),但其文字说明讲的是 0.2 老世界,**交付
记录点名复看**避免"检查仍绿、说明还在讲老世界"的文档漂移。

## 6. 通过线 + 执行顺序与降级

**执行顺序(低涟漪→高,每块独立可验)**:layer6 → attribute → layer4(layer4 先薄设计)。

**目标分层**:
- **必达**:layer6 + attribute 让 30k floor **≥30/36**(27+7=34/36)。
- **尽力(非必达)**:layer4 薄设计 + 最小接线,成则 35/36,产品路径不清晰则留 002 缺口、不阻断达标。

**通过线**:
- 30k sealed snapshot 重测 floor **≥ 30/36**(解除 confound),由必达两块保证、不依赖 layer4。
- M1 零位移:`generalization_m1_check` 绿(marker 14/14 · strict 0/4 · few_shot 4/4)。
- 受控 42 句考试地板不跌(联合世界复位 30/36 不降级)。
- `run_all --jobs 4` fast 全绿,`--all` full 全绿(含 perf)。
- poly_company_003(第 0 站降级、无干净 layer)不在范围,留已知缺口(故上限 35/36 而非 36)。

## 7. 杀死测试(变异自测,真实坏路径)

- **layer6-1**:把 company cue(股价/芯片/公司)塞进 `apple_fruit` cue map → 必须被拒或令负控失败
  (证明不是"看见任意词就判水果")。
- **layer6-2**:把 fruit cue(汁水/果园/甜)用在 `apple_company` expected 上 → 必须不加分(cue 义项
  定向,不跨义项漏判)。
- **layer6-3**:无 closed winner 的 cue → 不加分(禁止无 winner 偷塞评分器)。
- **layer6-4**:cue 关系**方向错**(果园不修饰苹果 / 甜不是苹果属性)→ 不加分(证明只在特定 winner
  结构下接受 cue,非关键词漏斗)。
- attribute 门降到 0 → 零样本裸定语放行 → `generalization_m1_check` strict 由 0/4 变正 → 必红。
- attribute 门保持 0.2(不降)→ 红苹果不恢复 → floor 仍 27/36(证明修复真在起作用,非 clone 假象)。
- layer4 兑现改动 topology/assignment → 必红(layer4 定义是 topology 对、只差兑现)。
- `0.46/0.125` 任一位移 → 报红。

## 8. 出口:M6B-FLOOR-REPAIR-1-VERIFY(独立复核站,后续 spec)

FLOOR-REPAIR-1 完成后,**独立验证站**(不自验自夸)用 30k sealed snapshot 复核四件事:
1. 30k floor 是否回到 ≥30/36;
2. M1 是否零位移;
3. layer6 cue 覆盖是否逐题满足新四条件(winner 闭合 / 系统真实句内关系 / 方向一致+type evidence /
   仅作 contextual cue 不冒充类型判断),且 `POLYSEMY_CONTEXT_CUE_MAP` 与 direct head map 分离;
4. poly_company_002 是否只兑现已有证据,不偷改 topology/assignment。

VERIFY 读 sealed snapshot、不重跑 30k 帧流(同本站红线)。其完整 spec 在 FLOOR-REPAIR-1 实现落定后写
(验的具体数字依赖实现)。

## 9. 红线

- 只动三块列出的处:`role_rules.py`(词对门常量)、`eval_20_8d.py`(新增 `POLYSEMY_CONTEXT_CUE_MAP`,
  不混 `POLYSEMY_HEAD_MAP`)、layer4 兑现链
  产品器官(待钉);`0.46/0.125` 及聚类判据冻结。
- 不跑帧流;floor 验证用 sealed snapshot;需 scheduler 重跑即停、留问题。
- 标签不进信号;M1 零位移是降门的硬约束。
- layer6 cue 只在 `POLYSEMY_CONTEXT_CUE_MAP`(与 direct head map 分离)接受义项定向、方向一致、有
  winner 闭合的上下文 cue;不放宽判据、不冒充类型判断(防洗分/防"洗绿")。
- 不合并 OVERMERGE;不因审计/修复便利扩大裁决。

## 10. 不做清单

- 不修 poly_company_003(降级、无干净 layer,留已知缺口);
- 不动 `0.46/0.125`、不改聚类判据、不建 collapse/regroup;
- 不采集跨域语料、不跑 OVERMERGE;
- 不把 attribute 降门包装成根治(硬边界 §4 写死);不把 layer6 cue 覆盖写成"补同义 head"、不宣称
  系统已闭合 apple_fruit 类型判断;
- 不因"floor 会涨"跳过逐题四条件 / M1 guard 实测。

## 交付记录(2026-06-21,Claude 执行)

### 改动清单
- **layer6(评测侧,scoped)**:`eval_20_8d.py` 新增 `POLYSEMY_CONTEXT_CUE_MAP`(三条 direction-strict
  `(role_type,source,target)` signature,与 `POLYSEMY_HEAD_MAP` 分离)、`_polysemy_verdict`/`evaluate_item`
  加 `accept_context_cues=False` 两路、`__all__` 导出。默认关 → 受控/ablation/M3c 逐位不变。
- **attribute(信号侧)**:`role_rules.py` `PROPERTY_PAIR_THRESHOLD` 0.2→0.1395 + 硬边界三行刻字(治标 /
  会复发 / 死刑线重触发条件)。
- **锚迁移**:`m6b_floor_repair_scope_audit.py` 加 `declared_scene_redline()`(历史锚,读 FROZEN 字面量、
  解耦 live)+ FROZEN 注释更新;`..._check.py` selftest 改为"历史锚解耦 live + 抓篡改",不再读 live gate。
- **新 check**:`m6b_floor_repair_1_check.py`(接管 live:gate==0.1395 / cap==0.4 / attribute 安全窗 /
  M1 零位移 / layer6 cue scoped+防漏斗;4 check + 3 牙),入 FAST_CHECKS(32→33)。
- **文档漂移修**:`profile_drift_m6a_check.py` DRIFT 注释标 FLOOR-REPAIR 后值(~0.27/~0.10)+ 旧值对照
  (逻辑相对 gate 自洽、未改)。
- **套件数锚**:`run_all.py` FAST_CHECKS 32→33;CLAUDE.md/STATE.md doc_check 锚 `32/7/39`→`33/7/40`。
- **layer4**:薄设计后裁定留缺口,无代码改动(见关键实测)。

### run_all 尾部
- `run_all --jobs 4` fast tier **33/33 green, 775.4s**。
- `run_all --all --jobs 4` full tier **40/40 green(33 fast + 7 perf,893.7s)**。

### 变异输出
- 新 check 7 项全过;layer6 防漏斗五条坏路全拒(方向错/关系错/company-head-当-fruit/fruit-cue-跨义项/
  deferred),三题 cue off→on 才救;锚迁移 selftest:live gate 动而历史锚不动 + 篡改历史声明被抓。
- **实测暴露并修正一处自身设计漏洞**:初版用 gate=0 测零样本(score 0)放行,但零样本在"红苹果"被
  `x_property > y_property`(红 0 不 > 苹果 0.024)挡住、非被 gate 挡 → selftest 红,暴露"零样本双重保险、
  没真测到 gate 边界";改用边缘词 0.10(>邻居、<gate)测纯 gate 边界(gate 0.09 放行、0.1395 挡)。

### 关键实测结论
- **layer6 scoped 干净**:cue 默认关时受控 LOO/RESUB 30/36 逐组逐位不变(多义 5/10);cue 开时三题
  (汁水/果园/甜 winner)才救;受控/ablation/M3c"5→9"故事零污染。
- **attribute 降门安全**:受控 42 句涟漪=0(0 翻转)、M1 零位移(marker 14/14·strict 0/4·few_shot 4/4);
  安全窗——红 0.1395 救 modifies、边缘词 0.10 被 gate 挡(type_of)、零样本 0 被挡。
- **锚迁移成功**:SCOPE-AUDIT redline 解耦为历史锚(gate=0.2 场景)、live 守护移交新 check,fast 33/33 印证
  (回归网只增不减、不删牙不偷改 0.2)。
- **layer4 留缺口(薄设计裁定)**:`diagnostic_projection` 从 assignment+eligible evidence(relevance 0.485)
  直接构造 winner、绕过竞争,是 lab 函数;产品兑现要在本体 winner 生成链(M4b 召回闭环 `RECALL_SUPPORT_CAP`/
  readout)新增"assignment-bound eligible type evidence → 闭合 winner"——是 M4b 召回闭环的实质扩展、非小
  接线,涟漪本体信号通路、最小改动面不清晰。按非必达降级留缺口,floor≥30 不依赖它。
- **floor≥30**:由 layer6(3 题 winner cue 已证可救)+ attribute(红苹果 0.1395 已证救)保证;端到端 floor
  数字 + 完整四件事归 VERIFY 站(不自验自夸)。

### 未决问题
- **floor 端到端 + 四件事 → M6B-FLOOR-REPAIR-1-VERIFY**(用户设计的独立复核站,sealed snapshot,下一站)。
- **layer4(poly_company_002)缺口**:产品兑现待 M4b 召回闭环扩展或单独站。
- **attribute 治标会复发**:更大尺度红 property_score 继续稀释,跌至无法降门而不放行零样本则重触发
  PROFILE-DRIFT 死刑线、上交 M7(刻字已写死)。
- profile_drift `DRIFT_INSIDE`=0.27 仍在 (gate 0.1395, cap 0.4) 内、自洽;注释已更新。

裁决归 DECISIONS、事实归 STATE;本文件不复述验收输出,不接收运行后反向改写判据。
