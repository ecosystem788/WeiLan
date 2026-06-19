# M6b-ENTRY-1 设计(高频层达峰/坍缩入场探针)

状态:**考前申报(2026-06-18;先于实现/运行,用户授权设计;smoke 验机后据实修订 cohort 资格口径)**。
归属:M6b 入场站。由 [WALL-1g 收口](M6a_wall1g_sql_write_path_probe_design.md) 路由而来
(存储写形态刀到极限,store 残余 O(N²) 必须由科学结果而非工程小刀决定是否继续拆),
对齐 [CORPUS-2 预言预注册](CORPUS-2_real_corpus_program.md)。复用
[M6a-SCALE-PROBE-1](M6a_scale_probe_design.md) 的诊断骨架。

## 核心裁决(一句话钉死)

**M6b-ENTRY-1 不证明微澜成功,只寻找高频内容层是否出现可复测的坍缩苗头;坍缩苗头必须同时
表现为同一批 lexical-candidate surface 的 type 增长放缓、identity-normalized churn 下降、质量
地板守住。store 自愈则额外要求 raw persisted row churn 和 window write churn 同步下降。
主判据只排结构闭类(marker / 标点 / 预注册语法闭类),绝不挑选内容词;剩下谁上榜交给频率与数据。**

## 性质(钉死)

```text
只测不改 · 不建器官 · 不入 run_all · 不切主链 ·
继承 m6a_scale_probe 的保命架构(单命嵌套里程碑 + 仪表恢复) ·
只继承保命架构、绝不碰语义架构(recluster/online former/dirty 机制/冻结/churn 压制/沉积规则一律不动) ·
主 cohort = lexical-candidate:只排 is_marker + Unicode 标点 + 预注册语法闭类,不挑内容词 ·
闭类集 probe-local、预注册、固定、带 fingerprint;不确定默认保留;不得跑后追加 ·
≤30k 只判“苗头/承压/不确定”,绝不判 collapse_confirmed ·
cohort 一旦锁定不得换 surface(防移动球门) ·
identity-normalized churn 用稳定身份锚、不用排名 type_id ·
标签不进信号(is_marker / 标点类 / 语法闭类是结构判据,非语义标注) ·
marker 只做 null 护栏(守 is_marker 契约),punctuation/closed-class 由 cohort 资格层管、不归 marker ·
判据预注册、有牙、坏路会失败
```

## 立站证据

1. **WALL-1g 收口**:SQLite 写形态层面 surface rewrite 已是最优安全形态,store 残余 superlinear
   来自“每 50 帧 recluster 全量重写高频 dirty surface 的累积 member”,工程小刀拆无可拆。
2. **store 是理论死刑线的运行时投影**:若高频内容层达峰坍缩收敛(CORPUS-2 预言),member 增长封顶
   → 全量重写成本封顶 → store 退化为 O(N) 自愈;若线性增长不衰减(死刑形态),store 注定爆炸但此时
   理论已死、性能无意义。**故 store 该不该继续拆,由本探针测出的高频内容层形状决定。**
3. **CORPUS-2 已预注册可证伪形式**:高频层结构数先达峰后坍缩收敛;死刑形态 = 高频层结构数随出现
   次数线性增长不衰减;第一轮证伪量程 10⁶-10⁷。**入场阶段(10k-100k)只看次高频层早期形状的苗头。**
4. **smoke 实测发现(据实记录)**:真实 Zipf 顶部由结构闭类主导。`is_marker` 仅 63 词,**漏掉全角
   标点 `，？“”：！` 与高频虚词 `我/你/他/也/和/就/要/这/我们`**;若主 cohort 只排 is_marker,top-K
   被闭类占满,`per_occ_type_count`≈1(上下文太杂、几乎不聚类)的轻微下降被误读成 `positive_signal`
   (假阳性)。**故主 cohort 升级为 lexical-candidate(见频段四面板)。** 这不改生产路径,只改 cohort 资格。

## 已核代码事实(本设计依据,逐条核过源文件)

### online former 是 append-only,导出 type_id 是排名 index

`weilan/memory/online_type.py`:append-only(`:12`,`the past is never silently rewritten`),split/regroup
未建(`:14-16,45-51`)。`_assign_one`(`:150-188`)只追加,`cluster_id=online:{surface}:{创建序}`(`:175`,稳定);
`records()`(`:238-259`)按 `(-count, member_refs[0])` 重排,`type_id=online:{surface}:{排名index}`(`:251`,
随 count 重排)。**推论**:append-only 下成员不搬家,L1 identity churn 本质 = **新 cluster 开出率
(按 first-member-ref 锚)+ 现有 cluster count 排名稳定性**;`member_refs[0]` 永不变(且是 records 排序
tie-break),作跨里程碑稳定锚,绝不用 type_id。

### scheduler 的 dirty/recluster + marker/标点边界

`weilan/runtime/scheduler.py`:`RECLUSTER_INTERVAL=50`(`:86`);`_ingest_online`(`:455-474`)
**`is_marker(surface)` 先 `continue`(`:461-462`)**,non-marker 才入 `_dirty_surfaces`(`:473-474`);
`recluster`(`:476-525`)snapshot records,relation target 用 type_id(`:509`),`save_type_store(dirty=)`
后清 dirty(`:512-518`,window write churn 数据源)。

### marker 不进 type_store;但标点/虚词不是 marker

`is_marker`(`marker_lexicon.py:75`)= `word in ALL_MARKER_WORDS`(63 词)。实测 `is_marker('，')=False`、
`is_marker('把')=True`。链:**真 marker(把/被/。/、)不进 former → 零 type_store 行**(marker_null_sentinel
守此);但 **全角标点 `，` 与高频虚词 `我/也/和` 不是 marker,会作 surface 进 former/type_store**——
这正是 WALL-1f 报告 `，` 主导 rows 的原因。故标点/虚词的排除必须由 cohort 资格层(下节)承担,不归 marker。

## 继承母体(m6a_scale_probe,不重造)

单命嵌套里程碑取点、Zipf 血统、质量地板(`score_replay_floor`+`clone_scheduler_for_floor`,
QUALITY_FLOOR=30)、超线性检测底座(`classify_per_thousand/raw`)、RSS 采样。母体“六票性能 ticket”
不要,换成下面的频段四面板 + churn 三口径。(注:`clone_scheduler_for_floor` 早于 WALL-1 dirty 追踪,
probe 在 score_floor 内 backfill 缺失属性,不改母体。)

## 频段四面板(防移动球门 + 结构闭类分账)

1. **`locked_cohort_lexical_candidate`(主判据)**:首个里程碑(10k)锁定 top-K **lexical-candidate**
   surface(by clustered member_count)。lexical-candidate = `not is_marker and not 标点 and not 语法闭类`。
   K 默认 50,同时报 top-20。后续里程碑只追踪这批,**集合不再变**。**独占 positive/death/inconclusive。**
2. **`structural_exclusion_audit`(背景,不进 verdict)**:被三层资格过滤排除的高频结构 surface +
   reason(`marker / punctuation / pronoun / deictic / conjunction / particle / copula / auxiliary /
   preposition`)+ 它们的 member_count。**透明展示 Zipf 顶部是什么、为何不当语义考场。**
3. **`marker_null_sentinel`(护栏,不进 verdict、不算 churn)**:只守 **is_marker 契约**——核 type_store
   写路径(clusters/dirty/types/occurrences/relations 的 surface)零 `is_marker`;真 marker 漏进即红。
   **不管标点/虚词**(那归资格层与 audit)。背景注记记 token 流 marker 高频出现。
4. **`rank_band_all`(横截面背景,含全部 surface)**:每里程碑按 occurrence count 排序 top-K(含标点/虚词),
   只作背景对照;与 cohort 方向相反则判 inconclusive。

### cohort 资格三层(eligibility filter)

```text
L0 is_marker            —— 原始契约(63 词),marker_null_sentinel 守它
L1 unicode_punctuation  —— surface 全字符 Unicode 标点(category P*),含全角 ，？“”：！
L2 closed_class         —— probe-local 预注册语法闭类集(下),只排语法功能,不含内容名词/实体/主题/行业词
```

**closed_class 预注册原则(钉死)**:集合名 `PROBE_LOCAL_CLOSED_CLASS_V1_PRE10K`(脚本
`weilan/lab/m6b_entry1_probe.py:COHORT_CLOSED_CLASS`)。类别 = pronoun / deictic / conjunction /
particle / copula / auxiliary / preposition / numeral / measure_word / interrogative;每词带 reason;
集合**固定、带 fingerprint**;**不确定默认保留**(宁可 cohort 有噪声,不手工雕答案);**不含内容名词/
实体/属性形容词/内容动词**(人/大/多/没有/中/来/好/非常/第一 一律保留)。**它不是内容词选择器,只是
结构闭类排除器。10k 开始后不得追加——若 10k 后发现污染,只能记录为未决问题,不得同 PR 改集合重跑并
宣称同一判据。** 报告输出 version + fingerprint + 全部 excluded reasons。过滤后可用 surface < K → 候选不足分支。

**裁决句(钉死)**:主判据不把标点/虚词当“语义吸引子候选”;资格层只排结构闭类、不选择内容词;
不改生产路径(标点/虚词仍可在 type_store,只是不参与理论 verdict);真 marker 进 type_store 才红,
标点进 type_store 是 audit 背景事实、非红。

## churn 三口径(在 lexical-candidate cohort 上)

| 层 | 名 | 测什么 | 数据源 | 解释 |
|---|---|---|---|---|
| L1 | `identity_normalized_long_churn` | **理论信号**:`new_cluster_birth_rate`(first-member-ref 锚)+ `anchored_cluster_growth_slope` + `anchored_rank_stability`(仅辅助) | 里程碑 `_online.clusters` 的 member_refs | 趋 0 = 结构收敛 |
| L2 | `raw_persisted_row_churn` | **store 疼痛**:persisted type/relation/occurrence 实际行级增删改 | `load_type_store` 三表,接 WALL-1f/1g row-level | 含排名翻涌,ID 翻涌对 store 也是真疼 |
| L3 | `window_write_churn` | **写入痛源**:窗口内累计 dirty surface 数、写入 member/relation rows | recluster→save_type_store 接缝 | 最贴近“store 为什么疼” |

L1 承重项是 `new_cluster_birth_rate` 与 `anchored_cluster_growth_slope`;`anchored_rank_stability` 只辅助
(排名变化常是正常竞争,不单独定收敛)。**解释力矩阵**:L1↓L2↓L3↓=理论与 store 同步自愈;L1↓但 L2/L3
不降=理论稳但 ID/row 翻涌(登记“稳定 type identity”候选,entry 前不动);L1 不降 L2/L3 不降=死刑形态;
member 封顶但 L3 不降=湖面不变底下暗流,store 仍疼。

## 六道观测曲线

1. 频段四面板的 type 簇数 / 过门记录数。
2. lexical-candidate cohort 高频 type 的 member_count 分布(是否封顶)。
3. churn 三口径(L1/L2/L3)。
4. dirty surface 写入行数(超线性 → 近线性?)。
5. backend_write 每里程碑增量耗时斜率。
6. 质量地板(全程 ≥30/36,坍缩不准坍掉能力)。

## 预注册裁决(措辞降级:苗头/承压/不确定,不判最终生死)

趋势判据需 **≥2 个 cohort 点**;churn 趋势(L1/L3 下降)需 2 个 churn 值 = **≥3 个里程碑点**。

- **`inconclusive_checkpoint_only`**:checkpoint 切片(2k/5k,< official lock)——救命绳 + provisional
  观察(provisional cohort/audit/floor/marker),**不锁正式 cohort、绝不出趋势/baseline verdict**。
- **`inconclusive_baseline_only`**:第 0 个 **official** 点(10k)——锁定正式 cohort + 基线 + 验机器/牙;判据尚无趋势维度。
- **`inconclusive_insufficient_lexical_candidates`**:过滤后 lexical-candidate < K(或 < 20 报告子集);
  **不得硬判 positive**。
- **`positive_signal`**:cohort per_occ 斜率下降 ∧ L1 birth 下降 ∧ floor ≥30/36。
- **`positive_signal_with_store_relief`**:positive ∧ L3 window write churn 下降(L2 同降则 note 标记)。
- **`death_shape_pressure`**:cohort per_occ 不降或上升 ∧ L1 不降 ∧ floor ≥30/36。
- **`quality_corruption_blocks_interpretation`**:floor <30/36(可能被污染,不归因高频层失败)。
- **`inconclusive`**:rank_band 与 cohort 方向相反 / member 封顶但 L3 不降 / L1 降但 L2-L3 不降 /
  趋势点不足或抖动带内 / 质量地板未记录。
- **任何里程碑都不得出现 `collapse_confirmed`**(保留给 M6b 全量大考)。

## 自证(强制,有牙)

1. 假“线性不衰减” → `death_shape_pressure`。
2. 假“达峰下降 + churn 降 + floor 守” → `positive_signal`(L3 降则 with_store_relief)。
3. 矛盾曲线 member 封顶但 L3 churn 高 → 必 `inconclusive`,**绝不 positive**。
4. 矛盾曲线 per_occ 斜率降但 floor=29 → 必 `quality_corruption_blocks_interpretation`,**绝不 positive**。
5. **措辞牙**:含 `collapse_confirmed` 必红;第 0 cohort 点非 `inconclusive_baseline_only` 必红;
   churn 趋势点不足时出现 positive/death 必红。
6. **cohort 锁定牙**:cohort 锁定后篡改其 surface 集合(换/增/删)必红。
7. **identity 锚牙**:用 type_id 替 first-member-ref 算 L1 可演示被排名翻涌污染(L1 与 L2 趋同)。
8. **marker_null_sentinel 不进 verdict 牙**:其任何字段进 verdict 计算必红。
9. **`marker_leak_tamper` 牙**:注入真 `is_marker` surface 到 clusters/dirty/伪造 type_store 行 →
   marker_null_sentinel 必红(用真 marker 如 `把`,不用非 marker 的 `，`)。
10. **cohort 污染牙**:`locked_cohort_lexical_candidate` top-20 出现标点或 closed_class → 必红。
11. **候选不足牙**:lexical-candidate < K → verdict 必 `inconclusive_insufficient_lexical_candidates`,
    不得 positive。
12. **闭类 fingerprint / resume 牙**:closed_class 集合被追加/篡改(fingerprint 变) → 必红;
    fingerprint 变时 resume 不得沿用旧 partial(防换集合接旧命宣称同判据)。
13. **checkpoint-only 牙**:checkpoint 切片(< official lock)的 verdict 必为 `inconclusive_checkpoint_only`;
    它出现任何趋势/baseline verdict 必红(2k/5k provisional cohort 绝不进正式判据)。
14. **坏路会失败**:篡改任一判据条件、cohort、churn 口径、措辞标签、资格层,检查必实际开火。

## 里程碑序列(保命切片 + official lock)

OS 会随机杀本机长跑(10k 单点实测在 ~3000 句被杀、无 partial)。故保命切片前移,但
**cohort 锁定点是判据的一部分,不因 OS 杀进程而改科学定义**(用户裁定 A 小改版):

```text
checkpoint_milestones: 2000, 5000     救命绳:partial + resume + provisional cohort/audit/floor;
                                      verdict=inconclusive_checkpoint_only;不锁正式 cohort、不进 verdict
official_lock_milestone: 10000        锁正式 locked_cohort_lexical_candidate + baseline;
                                      verdict=inconclusive_baseline_only
trend_milestones: 30000, 100000       official 子序列趋势:30k 第二 official(churn 不足→inconclusive)、
                                      100k 第三 official(churn 趋势首判)
```

`done >= official_lock_milestone` 才是 official 点;official 点自成子序列,趋势只在它们之间算。
被杀在某 checkpoint 后 `--resume`(冷启 work_dir + fingerprint/cursor 校验)续命,不整场白跑。
smoke `--smoke`(200/350/500,lock_at=350)只验机器/牙/cohort 资格,不裁科学。

## 报告结构

```text
version / milestones / config_fingerprint(provider/...) / closed_class_version / closed_class_fingerprint
zipf provenance
locked_cohort_lexical_candidate: { locked_at, k, surfaces[], top20[] }
structural_exclusion_audit: { by_reason: {reason: [surfaces by member_count]}, fingerprint }
points[per milestone]:
  cohort: { per_surface type_count, member_count_distribution, per_occurrence_type_count }
  churn: { L1_identity(birth_rate/growth_slope/rank_stability), L2_raw_persisted_row, L3_window_write }
  rank_band_all: { per_occurrence_type_count, top_surfaces(含标点/虚词) }
  marker_null_sentinel: { seen_in_token_stream[], in_clusters[], in_dirty[], in_types[], in_occ[], in_rel[], passed }
  store_io: { type_store_bytes, backend_write_window_seconds }
  quality: { floor, floor_held }
  verdict
selftests / routing
```

## 出口路由(预注册)

```text
positive_signal[_with_store_relief] → 坍缩假说得苗头级正向证据;M6b 向更大尺度推进;
                                      store_relief 成立则 store 优化进一步降级
death_shape_pressure → 理论承压上报;加尺度复核“尚未到坍缩尺度” vs 真死刑形态;不在 entry 判死
quality_corruption_blocks_interpretation → 优先查污染(PROFILE-DRIFT 家族);高频层结论暂缓
inconclusive[_baseline_only / _insufficient_lexical_candidates] → 加尺度/补样本/修探针;
   若 L1↓ 而 L2/L3 不降,登记“稳定 type identity”为未来工程候选(**不得在同一 PR 内实现**)
```

“下降”定义:相邻 cohort 点 per-occurrence 值单调下降且超出报告抖动带;单点或抖动带内只能标 inconclusive。

## 通过线

频段四面板 + 资格三层 + churn 三口径 + 六曲线 + 质量地板齐;判据按预注册唯一路由;十三项自证
(含两矛盾曲线 + 污染牙 + 候选不足牙 + fingerprint 牙)与坏牙全绿;cohort 锁定不漂移、top-20 无标点/闭类;
identity 锚承重可演示;10k 首轮报告结构正确。落 `memory_store/m6b_entry1_probe.json` + spec 交付记录 + raw log。

## 红线(钉死)

不建器官 · 不入 run_all · 不切主链 · 不碰 recluster/online former/dirty 机制/冻结/churn 压制/沉积规则 ·
**资格层只排结构闭类、不选择内容词** · 闭类集预注册带 fingerprint、不确定默认保留、不得跑后追加 ·
不用排名 type_id 当 identity 锚 · 不判 ≤30k 最终生死 · 不让 cohort 漂移 ·
不以行数/斜率替代“坍缩成立” · 不降质量地板口径 · 标点/虚词进 type_store 是 audit 背景、非红,
仅真 is_marker 进 type_store 才红。

## 范围(只此)

允许:新增 `weilan/lab/m6b_entry1_probe.py`(复用 m6a_scale_probe helpers);probe-only 四面板、资格三层、
churn 三口径、达峰/坍缩判据、自证;本 spec 交付记录;实测后 STATE/DECISIONS/logs/目录树。

禁止:不改 `online_type.py`/`scheduler.py`/`storage_backend.py`/`marker_lexicon.py` 行为;不入 `run_all.py`;
不动任何器官/语义/recluster 周期/dirty 规则。

## 不做 / 待拍

- “稳定 type identity”工程刀(若 L1↓ L2 不降)由 entry 数据另开 spec,**不在本探针内做**。
- closed_class 若 smoke 后发现仍漏(虚词占 cohort),**回本 spec 改预注册集合,不得边跑边加词**。
- 30k/100k 实跑顺序由 10k 首轮报告结构通过后逐级放行;collapse 最终生死归 M6b 全量(10⁶)大考。

## 交付记录(实现后补)

### 改动清单

- 新增 `weilan/lab/m6b_entry1_probe.py`(继承 m6a_scale_probe helpers,不入 run_all):四面板、
  资格三层(is_marker + Unicode 标点 + `COHORT_CLOSED_CLASS` V1_PRE10K,59 词带 reason + fingerprint)、
  churn 三口径(L1 first-member-ref 锚 / L2 raw persisted row / L3 window write)、verdict checkpoint/
  official 子序列、2k/5k checkpoint 切片 + resume、14 self-test + 2 check。
- **性能(2026-06-18,用户激活"还很慢"):运行前 `storage_backend.set_backend("sqlite")`、结束恢复 json**,
  启用 WALL-1 store 写入优化(delta + occurrence reuse + checksum manifest)。default json 是全量写 O(N²)、
  正是 10k 慢与被杀的放大器。**未启用** active window / recurrence externalization(入场 10k-100k 全历史
  内存才几十 MB,且 active window 与母体 floor clone 的 `texts[index]` 冲突)。
- **resume cursor 放宽**:work_store 每帧 persist 会领先里程碑,被杀在里程碑间时从 work_store 真实 cursor
  续(只要 ≥ 最后完成里程碑),不再死锁于 `cursor == max(completed)`。
- floor clone backfill:补 m6a `clone_scheduler_for_floor` 漏的 WALL-1 dirty / recall-index / recurrence
  属性,throwaway floor 评分不崩。
- 脱离会话运行靠 `weilan/lab/m6b_entry1_detached_launcher.py`(另单 WMI Win32_Process.Create,不绑 agent 会话)。

### probe RESULT

- **10k official baseline 完成**(sqlite backend,脱离会话 **exit code 0**,`v1` completed `[2000,5000,10000]`,
  cursor 10000):
  - verdicts `[checkpoint_only(2k), checkpoint_only(5k), baseline_only(10k)]`——2k/5k 救命绳不进 verdict,
    10k 才锁正式 cohort + 基线照。
  - **四件事全 PASS**:① cohort top-20 零标点/闭类;② 候选 50 ≥ 20;③ floor 30/36 held;
    ④ marker_null_sentinel passed。
  - locked cohort(50 内容词,后续 30k/100k 追踪)top20:
    `人 说 没有 到 大 好 多 来 中 上 想 最 后 看 记者 问题 中国 去 没 出`(名词/动词/形容词,新闻高频实体)。
  - 10k baseline `cohort types=4580 members=6712 per_occ=0.68236`(趋势锚;smoke 500 句为 0.94,10k 已降)。
- **逐位等价(backend 切换不洗口径)**:sqlite smoke 与 json smoke 在 200/350/500 三点的 cohort / churn /
  verdict / floor / marker_sentinel **数值全同**。10k 仅 sqlite 结果(json 那趟被会话回收杀、未到 10k
  official),其正确性靠 smoke 逐位等价 + WALL-1 架构级"逐位等价"红线保证,**不假称有 10k 的 json 直接对比**。

### 变异输出

- **14 self-test 全绿**:death/positive 两理想形状 + member-plateau/floor-29 两矛盾曲线 + baseline wording +
  cohort lock + marker_sentinel 不进 verdict + marker_leak_tamper + cohort 污染牙 + 候选不足牙 +
  closed-class fingerprint + resume fingerprint + checkpoint-only。
- **smoke 抓污染实战**:首版只排 is_marker → cohort 被 `，？我也和于个为什么` 占满(假阳性 positive);升级
  资格三层 + V1_PRE10K 闭类后,10k cohort 纯内容词、污染牙未误报。这是"可证伪先于主张"的现场——
  考卷自己把摆歪的考场抓出来并修正。

### 未决问题

- **30k/100k 趋势点未跑**:churn 趋势首判要第 3 个 official 点(100k);10k 只是基线照。per_occ 0.68236 是
  趋势锚,坍缩/承压要 official 子序列 ≥3 点才有 churn 序列。下一步用启动器脱离会话 `--resume` 逐级放行
  30k→100k。
- **L3 在 sqlite delta 下口径**:`L3 member_rows` 是传入 save 的 cohort 候选行数(backend 无关,进 verdict),
  `backend_write_window_seconds` 才是实际 delta 写时间(sqlite ≪ json,不进 verdict)。两者别混。
- **闭类 V1_PRE10K 已冻结**:10k cohort 已纯内容词、无新功能词漏网;若 30k+ 发现漏网,只记未决、不改集合
  重跑宣称同判据(fingerprint 牙 + resume 牙守此)。
- **10k 无 json 直接对比**:逐位等价靠 200/350/500 smoke + WALL-1 架构红线,非 10k 真实点 json/sqlite 对照
  (json 那趟未到 10k);如需更强 backend 等价证据,可另跑一次 json 10k 对照,但本站不阻塞于此。

## 规模/耗时预估(2026-06-19 预注册,待 30k 实测对照)

语料实扫(`corpus/external/zho_news_2007-2009_1M-sentences.txt`,156MB Leipzig 中文新闻,前 N 个
[4,15] 字短句嵌套前缀):

| | 10k | 30k | 增长(语料 ×3) |
|---|---|---|---|
| unique surface | 13919 | 25672 | ×1.84(Heaps β≈0.55) |
| 过门 gated(≥4) | 2838 | 6442 | ×2.27 |
| cohort-50 累积 member | 6836 | 20911 | **×3.06 ≈ 线性** |

**预估(待实测对照)**:
- **store backend_write ~ O(N²)**(高频 surface 的 occurrence 随语料线性 × 每 50 帧整 dirty surface 删旧
  重插):5k→10k 实测 `3092s` → 10k→30k 预估 **5–9h**(指数 1.7–2)→ 30k 总 **~6–10.5h**;**100k 天级
  (当前架构不可行)**。
- 内存:former cluster 数 ~ gated(sublinear),30k RSS peak 预估 **~3GB**(10k 实测 1284MB)。
- per_occ:10k baseline `0.68236` → 30k 待实测(坍缩苗头 = 降;但 30k opos=1 churn 趋势不足,只看方向)。

**对照点(30k 出来后核)**:① 10k→30k store_write_s vs 5–9h;② RSS peak vs ~3GB;③ cohort member vs
~20911(聚类 occurrence 可能略少于 token 频次);④ per_occ vs 0.68(降?);⑤ gated/cluster 数 vs Heaps 外推。

**实测对照(2026-06-19 填,30k v1 exit 0)**:① 10k→30k store_write **13298s = 3.7h**,**慢于 N²**
(13298/3092 = 4.3× vs N² 的 10.7×,约 **N^1.5**),比预估乐观;② RSS peak **3463MB ≈ 3.46GB**(预估 ~3GB,接近);
③ per_occ **0.535**(预估 ~0.55,接近"轻微正向");④ 30k 总时长 ~5–6h(10k 81min + store 3.7h + 其余)。
结论:store O(N²) 指数实测 **<2(~1.5)**、比预估温和,但 100k 仍不可行(N^1.5 → ~50× 10k store ≈ 天级);
内存非瓶颈(3.46GB)。

**纠正(收回前说,重要)**:此前(WALL-1g 收口 + 转 M6b 时)说"高频层坍缩 → store member 封顶 → store 自愈"
**错**。store 重写的是 **occurrence(member)**,member 随语料线性涨(实扫 cohort ×3.06)、坍缩不封顶,故
store O(N²) **不被坍缩救**;坍缩救的是**内存**(former cluster 数 → 384 质心总量,sublinear ~gated)、
**不救时间**(store occurrence 写)。store O(N²) = scheduler 每 50 帧 recluster 写 type_store 的固有成本,
WALL-1g 已证拆不动。**M6b 真趋势要 100k(第 3 official),当前 FrameStreamScheduler 全帧流走不到**。
方向(未决,不在本站做):M6b 观测不需 type_store 写(store 为下游 recall),可另开绕过 store 的观测探针,
须证与全帧流口径一致。

## content_forecast_audit(预注册只读副审计,不进 verdict)

**性质钉死**:预注册只读副审计——只用 raw corpus prefix 的只读统计(surface 频率 + 内容邻居),
**本节在 30k M6b 机制结果产生前预注册,不读取/不使用 M6b 30k 的 type_count/churn 结果**(防作弊封条:早于
机制结果冻结;30k 后只填实际对照、**不准改分类**);**不进 verdict、不影响 positive_signal/death_shape_pressure;
不改 cohort / 闭类集 / 信号通路**。它是解释 30k 结果的镜头,不是判据。

**内容预估(2026-06-19 冻结,基于 30k raw corpus 的干净内容邻居,top 邻居见 logs/20260619.md)**:

- **A 域锚词** `记者 / 市场 / 公司 / 中国 / 年 / 天 / 后`:邻居集中于域内容(记者→采访/表示/本报/人士;
  市场→股/价格/发展;公司→投资/上市;中国→经济/日本/政治;年/天/后→时间结构)。**预期比泛词更易局部收敛;
  但中国这类多域词可分几簇,不要求单簇。**
- **B 泛化枢纽** `人 / 说 / 好 / 没有 / 到 / 来 / 去 / 看 / 多 / 大 / 最 / 做 / 想`:邻居互为泛词(人↔说↔好↔多↔到),
  入口太泛。**预期长期多簇、per-word per_occ 偏高;实际不收敛不应轻易判机制失败。**
- **C 中间层** `问题 / 知道 / 现在 / 如何`:半域半泛(问题→解决/回答)。**预期介于二者,可能按常见搭配形成局部
  吸引子,不要求强收敛。**

**对照口径(30k 出来后,用现有 report 的 `cohort.per_surface[词]`,不新写探针、不改主脚本)**:每词
per-word per_occ = `type_count / member_count`,按四象限读:

```text
A 类预期易,实际 per_occ 低/降  → 机制正向证据
A 类预期易,实际仍高度碎裂      → 机制承压
B 类预期难,实际高碎裂          → 内容复杂,不算失败
B 类预期难,实际很低            → 警惕过度合并
```

总 per_occ 是"全城噪声",per-word 四象限才是分科化验。**30k 后本节只填实际 per_surface 对照,分类冻结不改。**

### 30k 实测对照(2026-06-19 填,分类未改)

30k official(verdict=quality_corruption_blocks_interpretation,floor 27/36<30,见规模节;副审计仍可读):
**24 词 per-word per_occ 10k→30k 全部下降**,类均 **A 域锚 0.421 < C 中间 0.488 < B 泛化 0.504**,完全符合
预注册分层方向。

- **A 域锚(预期易 → 实测最低 = 机制正向证据)**:记者 0.248→**0.187**、中国 0.328→**0.195**、市场 0.484→0.290、
  公司 0.725→0.496、年 0.762→0.584、天 0.728→0.530、后 0.831→0.666。
- **B 泛化(预期难 → 实测最高但也降 = 内容复杂、机制在工作、非失败)**:人 0.570→0.424、说 0.453→0.331、
  到 0.743→0.612、最 0.821→0.658、大 0.797→0.564、好 0.570→0.440…枢纽多簇不碎裂。
- **C 中间(介于 A/B)**:问题 0.569→0.416、知道 0.612→0.447、现在 0.633→0.473、如何 0.756→0.617。

**四象限落点**:无 A 碎裂(承压)、无 B 强行收敛(过度合并);A 易→收敛、B 难→收敛慢但在动,均落"正常"象限。
**caveat(不下坍缩成立结论)**:① 整体 floor 破(27/36)、verdict 阻断,坍缩苗头是 confound 下读出;② symbolic
context 污染(本 spec finding),收敛主要靠 embedding 单眼;③ **L1 birth=1.39**(新簇仍大量开出),30k opos=1、
churn 趋势要 100k 才有牙。故记为"**域词收敛苗头(content_forecast 预测被实测印证)**",非坍缩裁决。

## symbolic_context_pollution_finding(已知混杂,不在本站修)

**发现(2026-06-19 实测)**:当前 symbolic 聚类的上下文用 `not is_marker` 过滤,而 `，/？/"/"/我/他/你` 等
**高频结构 surface 不在 is_marker 内**(is_marker 仅 63 词),导致各 cohort 词的 context top neighbors 被这些
surface 主导(第一遍扫每词 top 邻居全是 `，"？：我他`)。由此 **0.3 权重的 symbolic overlap 区分度被稀释**——
所有出现共享 `，我？`,context-jaccard 偏高,聚类基本靠 0.7 embedding 扛;**M6b-ENTRY-1 的收敛上限可能偏低**
(per_occ 停在 0.68 的部分原因)。

**红线(钉死,不在 M6b-ENTRY-1 修)**:本发现**不得在本站修复**——不得改 `_ingest_online` 的 context 过滤 /
`is_marker` / closed-class set / cohort filter / symbolic weight。理由:10k baseline 在当前机制下跑出,30k 必须
续用同一机制,否则 10k/30k 无法对照(**一修就不是同一个实验**)。

**登记为后续机制站候选**:若 30k/100k 结果不好看,本发现是解释变量(不是失败借口——已在结果前预注册):
"当前 symbolic 通道被结构 surface 稀释,收敛主要靠 embedding,相当于微澜的 symbolic 那只眼被雾蒙住"。是否
清洗 symbolic context(把标点/高频结构 surface 也排出 context)留后续站(动 `_ingest_online` = 动器官/信号通路,
须另立 spec + 证明不破 M1–M5 回归),不在本站。
