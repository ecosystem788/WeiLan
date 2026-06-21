# M6B-FLOOR-REPAIR-1-VERIFY 设计(独立法医复核)

状态:**考前申报,先于实现**。分支:在 FLOOR-REPAIR-1 之上(待项目方定;不擅自开)。
归属:M6B-FLOOR-REPAIR-1 下游;**独立复核站,不加机制、不补洞、不修**。给这次补丁盖"**可继续观测**"
章,不是"能力根治"章。
证据指针:`specs/M6B_floor_repair_1_design.md`(交付记录)、DECISIONS 2026-06-20/21(评测世界分层 +
FLOOR-REPAIR-1 落地)、`memory_store/m6b_failure_attribution_0_trace.json`(36 题 winners + 30k profiles)、
`specs/M6B_30k_forensic_snapshot_design.md`(sealed snapshot,002/003 assignment)、
`weilan/lab/m6b_floor_repair_1_check.py`(C/D 常驻牙,引用)、
`weilan/lab/m6b_floor_repair_scope_audit.py`(`declared_scene_redline`,E 组)。

## 1. 一句话目标

独立复核 FLOOR-REPAIR-1 是否在**不污染历史基线、不重跑 30k 帧流、不合并 OVERMERGE** 的前提下,解除
30k floor quality confound——回答"补丁有没有按申报的世界边界生效",**不**回答"微澜是否变聪明"。

## 2. 性质与边界

- **法医复核,只读不修**:不补 scorer map、不调 gate、不改 policy、不动 `0.46/0.125`、不重跑 30k 帧流、
  不合并 OVERMERGE。**禁止持久写 / 源码写 / artifact rewrite / 全局 live 常量·scorer map·cue map 的持久
  修改**;**允许**只读脚本在局部函数内用参数化 policy(如 `accept_context_cues`)或 `finally`-restored
  monkeypatch 做反事实评估(attribute repaired arm 需要)——临时、进程内、退出即还原。
- **不自验自夸**:只读 sealed snapshot / trace / 当前代码 / 已声明 policy 做复核。
- **不变第二个 implementation 站**:layer4 路径不清楚就别硬验,只记缺口。

## 3. 五组验(C/D 引用本站常驻牙,不重造)

VERIFY 的独立增量集中在 FLOOR-REPAIR-1 **没做的** A / B / E;C / D 已由 `m6b_floor_repair_1_check`
(fast tier 常驻)覆盖,VERIFY **引用复核**——确认它**在 `FAST_CHECKS` 成员表里 ∧ `run_all --all` 全网含
它 ∧ 绿**(防"引用"只引用了一个孤立脚本),不重造一套验自己。

### A. 30k floor 端到端复核(核心增量,手动诊断)

**口径**:在 sealed 现场上**作用 FLOOR-REPAIR 的两处 policy 变化**重评分,不重跑帧流。历史 baseline
口径与修复后口径**严格分开**(本组最易出的小鬼门)。开工先 artifact-first 盘点:36 题 baseline 能否从
trace `baseline_winners` + floor breakdown(`m6b_entry1_floor_breakdown_30k.json`)重建,不足则停、留问题、
不重跑 30k。

- **baseline sanity(历史口径,禁用 live gate)**:**只用 trace/breakdown 保存的 `baseline_winners` +
  `accept_context_cues=False` 重评分**,复现 **27/36**。**不得用当前 live gate(0.1395)重新生成 baseline
  winners**——live gate 已是 0.1395,重生成就不是历史 baseline 了。复现 ≠27/36 即口径错,停。
- **layer6 三题**(poly_fruit_002/003、perturb_type_apple_sweet):核心是**已存 winner + cue policy 重评**
  ——trace winner 上 `evaluate_item(accept_context_cues=True)` → 翻 pass。**附属 sanity**(非核心依赖):
  30k profile 单句重跑对照,确认降门没意外改这三题 winner(三关键词 score 不落 `(0.1395,0.2)`);若意外
  改了,该题改走重跑 arm。
- **attribute 四题 repaired arm**(attr_mod_001/002/003、perturb_attr_red_apple):**才允许**在 30k profile
  上按 **live gate 0.1395** 单句重跑候选+竞争(`recall_sup=0` 故空 recurrence 可复现,同 SCOPE-AUDIT
  `_red_apple_restored`)→ 新 winner → `evaluate_item(cue 开)` → 实救几题。
- 其他题(含 poly_company_002/003):trace winner 不变、不在 cue map / 非 attribute → 状态不变。
- **产出分两层(artifact 盘点已确认:trace/breakdown 只有 9 failed、无 27 passing winners,全 36 winners
  不在任何工件)**:
  - **第一层·硬验 failed-set repair gain**:9 failed 历史口径仍 fail;policy 后 layer6 3 翻 + attribute
    实救 X 翻 → `certified_gain = 3 + X`。逐题变化表(9 项:item / baseline / repaired / 翻没翻 / 原因)。
  - **第二层·不声称 full-36 exact floor**:27 个原 pass 项 winner 不在 sealed 工件、30k 重放禁止,降门
    对 pass 项的负涟漪**无法复核**。
  - 声称口径:`baseline_sealed_floor = 27/36`;`repaired_floor_under_non_regression = 27 + 3 + X ≥ 30`
    (在"原 pass 不负翻"假设下);`full_36_exact_repaired_floor = unverified`。**只声称"confound 解除证据
    成立、足以继续观测",不声称"完整 36 题 floor 已硬验 ≥30"**——法医不能"没看到伤口就说一定没伤"。
- **floor_claim_kind(产出字段,防语义混)**:
  ```text
  floor_claim_kind:
    failed_set_certified_repair: true
    full_36_exact_repaired_floor: false
    assumption: original_pass_non_regression
    limitation: original passing winners not sealed; no 30k stream replay
  ```
- 负涟漪风险评估(非硬证,记 limitation):30k 稀释让 score **降**(更可能留 type_of 不变)、受控 42 句
  0 负翻、M1 零位移、零样本挡——方向不支持负涟漪,但**低 ≠ 已证伪**。

### B. 历史基线不污染 + 牙(防静默洗绿核心,手动 + 逻辑)

证明 cue scorer **没进默认评测口径**(不是"当前 live 没变",而是"默认口径下 cue 不生效"):
- `accept_context_cues=False`(默认)重算受控 42 句 resub / LOO → 20.8d 旧锚**多义 5/10、overall 30/36**
  逐组逐位不变。
- **牙(非空证明)**:同样受控 42 句改 `accept_context_cues=True` 重算 → 受控**会**变(多义 5/10→8/10、
  overall 30/36→33/36,三题翻)。证明"开了就变、关着才不变" = 默认关真的隔离了污染。光看"受控不变"不够。
- **诚实标注(防误读)**:cue-on 的受控 33/36 是 `controlled cue-on positive control, not a capability
  score`——只作污染阳性对照,**绝不**写进 STATE 能力表,绝不被读成"受控世界多义变强了"。

### C. attribute 安全窗 + M1(引用复核)

确认 `m6b_floor_repair_1_check` 在 FAST_CHECKS 且绿——它已验:live `PROPERTY_PAIR_THRESHOLD==0.1395`
(≠0.2)、`SVO_LEFT_PROPERTY_CAP==0.4`、红苹果救 / 边缘 0.10 挡 / 零样本 0 挡、M1 marker 14/14·strict
0/4·few_shot 4/4。VERIFY 引用其结论 + 复核它确实入网,不重造。

### D. layer6 cue 非漏斗(引用复核)

确认 `m6b_floor_repair_1_check` 的 `layer6_cue_scoped_and_no_funnel` 在网且绿(company-cue-不救-fruit /
fruit-cue-跨义项-不加分 / 无 winner 不加分 / 方向错不加分 / deferred 不加分)。VERIFY 引用,不重造。

### E. 历史诊断锚解耦(新增,逻辑牙)

评测世界分层的核心锁芯,两句对偶:
- **SCOPE-AUDIT 的 historical redline 只能读 declared frozen scene、不得读 live `role_rules`**:
  `declared_scene_redline()` 读 `FROZEN` 字面量(0.2/0.4),篡改历史声明被抓、live gate 动而锚不动。
- **FLOOR-REPAIR 的 live redline 只能由 `m6b_floor_repair_1_check` 负责**:`check_live_gate_declared`
  守 live==0.1395。
- 三世界不混:SCOPE-AUDIT artifact/spec/DECISIONS 仍记历史 gate=0.2,本站 check 守 live,互不越界。

## 4. 通过线

- A:**failed-set repair gain 硬验**(9 failed 历史口径仍 fail;policy 后 `certified_gain = 3 + X`);
  `repaired_floor_under_non_regression = 27 + gain ≥30` 证 floor-confound 在"原 pass 不负翻"下解除;
  **不声称 full 36 题 exact repaired floor**(27 原 pass winner 未封存、30k 重放禁止);baseline sealed 锚 27/36。
- B:默认口径(cue 关)受控基线**逐位不变**;牙证明 cue 开会变(隔离非空)。
- C/D:`m6b_floor_repair_1_check` 在 FAST_CHECKS 且绿(引用)。
- E:历史锚解耦、live 守护转交、三世界不混。
- `0.46 / 0.125` 未动;无 30k 帧流重放;`run_all --all` 绿。

## 5. layer4 处理

layer4 留缺口(FLOOR-REPAIR-1 未做),**VERIFY 不卡 layer4**,只记录:
`poly_company_002 layer4 remains known gap / not in this repair closure`。
(若将来 layer4 落地,另加一组:只兑现已有 eligible evidence、不改 topology/assignment/`0.46/0.125`、
不偷 expected label;路径不清不硬验。)

## 6. 杀死测试(变异自测,真实坏路径)

- A baseline sanity 复现 ≠27/36 → 报错(重评分口径不忠实,不得用它宣称 floor 恢复)。
- A repaired 把一道**不该翻**的题记成翻 → 逐题表回归保护必抓。
- B 牙:若 cue 开重算受控**不变**(=cue 没在 30k 口径生效或未真开)→ 牙报错(防"假装隔离")。
- B:若默认口径(cue 关)受控被抬高(cue 漏进默认)→ 必红。
- E:把 `declared_scene_redline` 改成读 live gate(伪解耦)→ live 降门后历史锚假红 → 必抓。
- 本站出现**持久** gate/map/policy/`0.46/0.125` 写(源码 / artifact / 未还原的全局常量)→ 报红(只读
  站;临时 `finally`-restored monkeypatch 不算)。

## 7. 红线

- 只读不修:**禁止源码写 / 持久 artifact rewrite / 全局 live 常量(`PROPERTY_PAIR_THRESHOLD` live
  0.1395、`SVO_LEFT_PROPERTY_CAP`、`0.46/0.125`)·scorer map·cue map 的持久修改**;**允许**局部函数内
  参数化 policy / `finally`-restored monkeypatch 做反事实(临时、进程内、退出还原),否则 attribute
  repaired arm 无法做。
- 不重跑 30k 帧流;floor 复核在 trace/sealed snapshot 上作用 policy;需 scheduler 重跑即停、留问题。
- 标签不进信号;不合并 OVERMERGE;不因复核便利扩大裁决。
- C/D **引用** `m6b_floor_repair_1_check`,不重造(避免自验自夸 + 回归网冗余)。

## 8. 不做清单

- 不修 layer4、不补 scorer map、不调 gate、不改 policy;
- 不重跑 30k 帧流、不动 `0.46/0.125`、不建 collapse/regroup;
- 不采集跨域语料、不跑 OVERMERGE;
- 不把 VERIFY 变成第二个 implementation 站(路径不清只记缺口);
- 不因"floor 涨了"跳过 baseline sanity / B 牙 / 逐题回归保护。

## 9. 入网与顺序

- 真实 floor 复核(A / B)依赖 gitignored trace/snapshot → **手动诊断脚本**
  (`weilan/lab/m6b_floor_repair_1_verify.py`,`--validate`);开工先验 trace/snapshot 在,不在则停。
- 纯逻辑牙(B 牙 / E + 引用 C/D 在网)→ `weilan/lab/m6b_floor_repair_1_verify_check.py` 入 fast tier
  (32→... 实际 33→34);套件数锚 `33/7/40`→`34/7/41`。
- 收尾**跑一次 full**(`--all`,含 fast,不 fast+full 都跑)。
- 顺序:本 spec → 实现 verify(只读)→ 跑 full → STATE/DECISIONS 记 floor confound 是否解除 + 哪些仍
  治标/缺口 → 再决定 CROSSDOMAIN vs store 线。

## 10. 后续工程修正(非本站 follow-up)

VERIFY 被"只封 failed_items"的旧工件卡住(无 27 passing winners)。**本次不回头补**——补就要重跑 30k
(禁区)。但**从下一站起**,forensic snapshot / official floor artifact 的 schema 须升级,存全 36 题:

```text
floor_breakdown_full:
  36 items
  expected
  winner
  verdict
  policy
  profile_ref
```

这样未来 VERIFY 不再被"只封失败项"的工件卡住,能做完整 36 题端到端 floor 复核。

## 交付记录(2026-06-21,Claude 执行)

### 改动清单
- 新增 `weilan/lab/m6b_floor_repair_1_verify.py`(手动诊断器官,`--validate`):A failed-set repair gain +
  B 受控隔离+牙 + E 锚解耦 + C/D 引用在网;只读,局部 `finally`-restored monkeypatch 做反事实、不持久写。
- 新增 `weilan/lab/m6b_floor_repair_1_verify_check.py`(纯逻辑牙,入 fast):B/E/CD 判定逻辑与真 audit 分离、
  selftest 用 synthetic dict;另含 live-tamper 真解耦牙 + 历史声明篡改牙。
- `run_all` FAST_CHECKS 33→34;CLAUDE/STATE doc_check 锚 `33/7/40`→`34/7/41`。

### run_all 尾部
- 器官 `--validate` + check 单跑 PASS。
- `run_all --all --jobs 4` full tier **41/41 green(34 fast + 7 perf,767.1s)**。

### 变异输出
- check 4 check + 5 牙全过:B vacuous-tooth / B drifted-baseline / E mixed-worlds / C-D orphan / 历史声明
  篡改,坏路全拒;live-tamper 下历史锚仍 True(真解耦)。
- 器官自带牙:baseline sanity(9 failed 历史口径仍 9/9 fail,否则口径错停)、known-gap flip 抓(002/003
  若意外翻则报错)。

### 关键实测结论(降档口径,防强宣判)
- **A failed-set repair gain(硬验)**:baseline sealed 27/36;policy 后 `certified_gain=5`(layer6 3 +
  attribute 2);`repaired_floor_under_non_regression=32/36`(≥30 → confound 解除可继续观测)。逐题:layer6
  三题 cue 开全翻;attribute **只救 2/4**(attr_mod_001 + perturb_attr_red_apple 翻,**attr_mod_002/003
  仍 fail**——其裸定语词 30k score < 0.1395,降门没够到);002/003 known_gap 仍 fail。
- **`full_36_exact_repaired_floor=unverified`**:27 个原 pass winner 未封存、30k 重放禁止,降门对 pass 项
  负涟漪无法复核(风险低:30k 稀释让 score 降、受控 0 负翻、M1 零位移——低 ≠ 已证伪)。
- **B 受控隔离 + 牙**:默认(cue 关)受控 resub/LOO 30/36、多义 5/10 锚不变;cue-on positive control 多义
  8/10(`controlled cue-on positive control, not a capability score`)——证"开了就变、关着才不变"。
- **E 锚解耦**:historical redline 读 declared scene、live 动而锚不动;live 守护属 `m6b_floor_repair_1_check`;
  三世界不混。**C/D**:`m6b_floor_repair_1_check` 在 FAST_CHECKS ∧ 全网,引用复核非孤立。

口径(防强宣判,实测照此写):

```text
VERIFY confirms repair-side gain on sealed failed items.
VERIFY does not claim exact repaired 36-item floor because original passing winners were not preserved.
The result is sufficient to mark 30k floor confound as practically cleared for continued observation,
with pass-side negative ripple retained as known limitation.
```

### 未决问题
- **full-36 exact floor unverified**(artifact 不足:只封 failed_items;30k 重放禁区)。follow-up:下一站起
  floor artifact schema 存全 36 winners(§10),未来 VERIFY 不再被卡。
- **attribute 治标只救 2/4**:attr_mod_002/003 词 30k score < 0.1395 未被救;更大尺度红继续稀释即治标
  复发的活证据(对应刻字死刑线条件)。
- floor confound **practically cleared**(32/36 救题侧硬验),非"完整 36 题 floor 已硬验 ≥30"。

裁决归 DECISIONS、事实归 STATE;本文件不复述验收输出,不接收运行后反向改写判据。
