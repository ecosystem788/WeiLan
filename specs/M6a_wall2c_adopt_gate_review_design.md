# M6a-PERF-WALL-2c-adopt-gate-review 设计(V1 centroid 够不够格切主链:四段门禁,不切主链)

状态:**考前申报(2026-06-15;先于实现/运行,用户授权设计)**。
归属:WALL-2c 第二步(**shadow → adopt-gate-review → adopt**)。承
`specs/M6a_wall2c_shadow_design.md`(shadow 通过但 `requires_flip_review=True`)、
WALL-2c3 地形复测(recall 为当前 #1 墙)、母纲 `specs/M6a_wall2_recall_index_design.md`。
本站**只判 V1 生死,不切主链、不入 run_all、不做 adopt**。

## 只问一个问题

> V1 centroid recall 有没有资格进入 **WALL-2c-adopt**(切主链)?

**不**回答 V2 / hybrid / top-k / winner-nonwinner 成本账——那些是 V1 死后的尸检工具,
现在还没到。一次性把它们建出来 = 为"V1 万一不行"预建器官,违方法宪法第二条
(不为概念建造,只为问题建造)。先例:ONLINE-2 当初对抗炉报 `separated=False`,没有立刻
建 split/regroup,而是先严格复测——红测试不红就不建,regroup 代码未提交即回退。
**V2 现在就是那个"还没红的病":V1 还没倒,先不建它的账。**

## adopt 门四项(预注册,承 shadow)

进 **WALL-2c-adopt** 需**同时**:① centroid 下 M3d ≥ 8/10;② M4b 4/4 非失败 + ≥2 强翻转;
③ 三库零位移 / 解耦证明;④ 翻转**可解释**。前两项 shadow 已给净分(M3d 9/10、M4b 4/4),
但**门第四项认的是"可解释",不是"分更高"**(见下)。本 gate-review 补齐 ③④,并对 ①②
的净分做逐题解释,使四项都成为**会红的考卷**而非声明。

## 关键口径:门第四项是"可解释",不是"分更高"

centroid 的 M3d=9/10 **高于** member-avg 的 8/10。在 adopt 门的语境里,**一个没拆开
解释的净改善是红旗,不是绿灯**:10 题的净分会掩盖对冲——那"+1"可能是"救回一道 +
悄悄翻坏另一道,净 +1"。一个我们说不出为什么变好的语义改动,**不满足"可解释",
哪怕分更高也卡在门外**。

**最坏结局不是 V1 死,是 V1 靠一个没解释的 9/10 蒙混过门。** 那等于把一个我们不理解
的语义变化切进主链——正是 PROFILE-DRIFT-1 的温床:真实规模下净分看不出的隐藏腐蚀
(attr_mod_001 在 5k 才翻车,探针还漏测 5k、表面记成 10k)。门第四项就是防这种蒙混的。

## 承重事实(承 shadow,复述以自洽)

`FrameStreamScheduler.step`:`assignments = self._recall_assignments(...)` 只进
`FrameResult.assignments`(观测输出);喂竞争的是 `supports = self._recall_supports(...)`
(纯 content-key 匹配 + 来源句数,**无嵌入、不读 type assignment**);沉积看 `slot_results`;
online former 的 ingest 只从当前 tokens 生成 `TypeOccurrence`,recluster 从 `_online.clusters`
落 type_store——**路径里无 assignment 回写**。故 V1 改 recall 打分的爆炸半径**结构上**
只有读 `FrameResult.assignments` 的测试(M3d/M4b)。**但这是代码审计结论,不是可证伪结论**
——第 1/2 步把它升级成"投毒证明"。

## 四段门禁(三步测试 + 一步裁决;一个工单、一个 check、内部四段输出)

### 第 0 步:centroid O(1) / resume 一致性试杀(先验性能动机,最便宜)

先验证 V1 有没有**性能动机**,且这个动机可兑现。member-explosion 墙的存在已是既测事实
(WALL-2-probe/2b/2c3:member pairs/frame 70/202/346,late/early=4.9×),本步不重测斜率;
本步只试杀**"centroid 拿得到吗"**:

- recall 能否**稳定从 former 取到簇 centroid**(`OnlineCluster.vector_sum/count`,
  [online_type.py](../weilan/memory/online_type.py))而**不必在 recall 热路径现算全 member**;
- centroid 在 **finalize → 冷读 resume** 前后**逐位一致**(former 不序列化、冷启从 texts
  重建是 ONLINE-ADOPT 既有机制;centroid 作为其派生量须显式验确定性,因为 recall 要依赖它)。

**若 recall 拿不到稳定 centroid,或冷读/恢复不一致 → V1 当场出局**(没有可兑现的 O(1)
原语,adopt 无性能理由),后三步不必做。本步**只读验证、不持久化 centroid、不切主链**。

### 第 1 步:consumer poison 后端牙(主链是否消费 assignment)

在 `_recall_assignments` 返回处把 assignments **投毒**(全 abstain / `type_id` 乱指向
不存在或错簇),继续跑完整真实流;比 baseline(不投毒)与 poison 流的**沉积 / 类型 / 流
三库 backend-load**:

- **逐位不变 → 证明主链当前不消费 assignment**(沉积/竞争/online/30-36/M5 结构性绝缘),
  adopt 门第三项(解耦)由此从代码审计**升级为投毒证明**。

### 第 2 步:M3d / M4b positive control(毒是不是真的)

**同一个 poison** 必须让 M3d/M4b 这类**直接读 assignment 的消费测试变红**。注入点必须
正是 **M3d/M4b 实际读取 assignment 的那一处**(否则"压根没毒到 M3d/M4b 走的通道"会
让本步假绿——毒假,牙也假)。本步既证毒真,又证**消费者边界被测到**(M3d/M4b 是当前
仅有的承重消费者)。

### 第 3 步:M3d / M4b 迁移矩阵(逐题解释,不止净分)

逐题记 **member-avg → centroid** 的判定迁移,把 ①② 的净分拆开:

- **M3d 10 题 LOO**:每题 `(member-avg verdict, centroid verdict)`;**重点解释那一道
  8→9 的 +1 怎么来的**——是纯赚(一道 错→对、无反向),还是"救一道 + 暗坏一道、净 +1"。
- **M4b 4 probe**:每个 `(member-avg, centroid)` + strong/nonfail 归类;看 4/4 净持平
  内部**有没有 strong↔nonfail 的暗中迁移**。
- 每个翻转记两种 margin:`centroid_margin = centroid top1 − top2`、
  `member_avg_margin = member-avg top1 − top2`,标 near/far boundary;受控消费者后果定位。

净分过线只证"总账没亏";门第四项要的是"**每一笔承重翻转我都说得出为什么**"。

## 裁决表(四段 → 路线分叉;本站只判,不执行 adopt)

```text
第 0/1/2/3 全过:
  V1 够格 → 写 WALL-2c-adopt 工单(切主链;centroid 持久化 vs 读活 former 在该工单裁)。

第 0 步不过(centroid 拿不到 / 冷读不一致):
  V1 无可兑现性能动机 → 停,不 adopt。

第 1 或 2 步不过(三库被扰动 / 毒进不去):
  consumer boundary 不闭合,爆炸半径比预期大 → 停,不 adopt。

第 3 步不过(承重翻转不可解释,尤其 far-boundary 异簇翻转触及真实消费者):
  即使 M3d 9/10 也不 adopt。
```

任一步不过 → **不 adopt V1**,转开 `WALL-2c-v2-hybrid-review`(待触发:per-k 等价-成本
曲线 / winner-nonwinner pair 分账 / hybrid 边界兜底)。**那一站 V1 真倒下才建,本站不预付。**

## 范围(只此,不多做)

允许改动(实现阶段):

- 新增 `weilan/lab/wall2c_adopt_gate_review_check.py`(诊断,**复用** `wall2c_shadow_check`
  的 `compare_text` / `m3d_centroid_loo` / `m4b_shadow` / `instrument_scheduler_shadow`
  /三库等价基础设施;增量 = 第 0 步 centroid-resume 试杀 + 第 1/2 步 poison 牙 +
  第 3 步迁移矩阵摊开)。
- 本 spec 交付记录;实测后追加 `STATE.md` / `DECISIONS.md` / `logs/<当日>.md`。

禁止改动:

- **不切主链**:`recall_type_assignment` / `working_frame` / `scheduler` 主路径一字不动
  (投毒/试杀均在 lab 侧 monkeypatch,跑完复原)。
- 不改 `kernel` / `role_rules` / `online_type` / 沉积 / 复现门 / 竞争 / 校准参数 / 聚类判据。
- **不入 run_all**(诊断站);不引入主链新参数;**不做 adopt**(另立工单);
  **不做 V2 / hybrid / top-k / winner-nonwinner**(待触发);不 numpy/ANN;不持久化 centroid。

## 通过线(诊断站:问得到答案 + 四段各有牙)

1. 第 0 步:centroid 取用 + 冷读 resume 逐位一致,有明确 pass/fail。
2. 第 1 步:poison 后三库 backend-load 逐位等价(或如实记录被扰动)。
3. 第 2 步:同一 poison 使 M3d/M4b positive control **变红**(否则毒假,门不成立)。
4. 第 3 步:M3d/M4b 逐题迁移矩阵非空;8→9 来源拆解出账;near/far boundary 分类齐全。
5. 落 `memory_store/wall2c_adopt_gate_review.json` + 摘要 + 四段裁决预览,供 adopt 裁定。

## 房规自证(强制,有牙)

- **毒真进得去**:positive control(第 2 步)本身就是 poison 生效的牙——若它没红,
  整张门禁判为空洞。
- **试杀会咬**:第 0 步对 centroid 做一次确定性破坏(扰动 resume 重建)→ 一致性检查必失败。
- **迁移矩阵不自洽必抓**:逐题迁移计数与净分(M3d 9、M4b 4/4)对不上 → 一致性检查必失败。
- **确定性**:同流同种子,四段输出逐位一致。
- **零位移**:第 1 步的 baseline(不投毒)三库与 shadow 既有 baseline 同口径,主链不被门禁触碰。

## DECISIONS 措辞(原样进账本)

```text
semantic_zero_displacement PASS proves shadow instrumentation has no side effect;
it does not prove centroid V1 is semantically correct.

Assignment flips are harmless only under the current consumer boundary. If future
readout/output/self-observation consumes FrameResult.assignments, this gate must be reopened.

Consumer boundary is guarded by poison tests: backend poison must keep
deposition/type/stream loads unchanged, while M3d/M4b positive control must fail.
```

## 不做(刀口)

不切主链、不改任何器官语义、不入 run_all、不引入主链新参数、不做 adopt、不做 V2/hybrid、
不 numpy/ANN、不持久化 centroid、不碰 symbolic 有界签名、不报绝对秒数承诺。

## 待拍(gate-review 后,用户裁)

1. 四段全过 → 立 `WALL-2c-adopt` 工单;该工单内裁 centroid **持久化** vs **读活 former**
   (ONLINE-ADOPT 当前不序列化 centroid),并保留 member-avg 精确复算 seam。
2. 任一段不过 → 立 `WALL-2c-v2-hybrid-review`(per-k 等价-成本曲线 + winner/nonwinner
   pair 分账 + hybrid 边界兜底);本站不预付其账。

## 交付记录(2026-06-15)

### 改动文件清单

- `weilan/lab/wall2c_adopt_gate_review_check.py`:新增四段门禁诊断(不入 run_all)。
  **same-channel poison** 注入点 = `working_frame.recall_type_assignment`(流 / M3d / M4b
  共享通道,一处 patch 三处毒到);段0 centroid O(1) 可达 + **type_record→former centroid
  映射牙**(missing=0)+ resume 逐位;段1 两种毒三库 backend-load 逐位不变;段2 原生
  `recall_loo_scoring`/`scheduler.step` 在同一 poison 下变红;段3 member-avg→centroid
  迁移矩阵。verdict 三字段 `machine_gate_passed`/`explainability_required`/`eligible_after_review`。
- `memory_store/wall2c_adopt_gate_review.json`:默认 500 帧输出(gitignored)。
- 本 spec 交付记录;`STATE.md`/`DECISIONS.md`/`logs/20260615.md` 补测量与裁决。

### run 命令与摘要(诊断站,不入 run_all)

`python -u -m weilan.lab.wall2c_adopt_gate_review_check`(默认 500 帧,**单独跑**)PASS:
段0 missing=0/1305、resume 逐位;段1 abstain/scramble 三库逐位不变;段2 same-channel
M3d transfer 7→0、M4b strong 4→0;段3 member-avg 8→centroid 9/8、transfer flips=2、
M4b 4/4→4/4。`machine_gate_passed=True`、`explainability_required=True`、
`eligible_after_review=False`。两颗牙绿。raw 输出归 logs。

**运行特性(教训)**:诊断站常驻 sentence-transformers 模型(~几百 MB);**勿与其他常驻
模型的进程并发**——16GB 下并发跑曾触发 OOM,进程被杀、输出 buffer 丢失,表现为"僵尸
task"(墙钟假象,非真在算)。单独跑数分钟完成。段2 原生 `recall_loo_scoring`×2 是
same-channel 严格性的代价(比影子重算重)。

### 变异演练输出

- `positive_control_tooth`:把 same-channel poison 的 M3d transfer 伪报为存活 → 段2 检查必抓。
- `migration_tooth`:错置 centroid_score → 迁移一致性必抓。
- 段0 mapping kill:伪造 member_ref 必被判 missing(`fake_missing=1`)。
- 段0 resume kill:扰动 resume centroid 一位 → 逐位比较必红。

### 核心发现:8→9 不是纯赚,藏 centroid 大簇偏向暗坏

段3 迁移矩阵拆解 M3d member-avg 8→centroid 9 的净 +1,两个 transfer flip 方向相反:

- **poly_fruit_002(水果义)**:member-avg 0.437 弃权(被个别成员平均拖低),centroid 0.505
  跨 0.46 救回 → **+1 真赚**(structural 未兜底)。
- **perturb_type_apple_company(公司义)**:member-avg 正确归公司簇(苹果:1,0.481),centroid
  误归水果簇(苹果:0,0.555,**far-boundary 非近边界**)→ **翻坏**,但 structural 兜底未掉分。

两题同机制:**centroid 系统性抬高大簇(水果 苹果:0)的分**(0.505>0.437、0.555>0.481)。
水果义题救回、公司义题抢错,一体两面;与真实流(shadow)130 个 assign→异簇 疑似同源
(centroid 把边界 case 拉向更大簇)。受控世界 structural 兜底未掉 M3d 分,真实流无兜底。

### 未决问题(adopt 裁决,用户拍板)

四段硬门全过,但 `eligible_after_review=False`:门第四项"翻转可解释"一审即出问题——
perturb_type_apple_company 是 **far-boundary 清晰义项乱翻**(centroid 自信翻错,非近边界
敏感翻转),命中本 spec adopt 门槛④否决条件"非清晰义项乱翻"。**推荐:不直接 adopt V1**,
转 `WALL-2c-v2-hybrid-review`(或先做"真实流 130 assign→异簇 是否即大簇偏向"的轻验证再定)。
最终由用户拍板。
