# M6B-KERNEL-AS-BUILT-STREAM-GOVERNANCE-0 设计（现成内核 · 流式治理正对照）

状态：**考前申报草案（design draft，未冻结、未实现）**。动工前预注册；实现、运行、裁决均在冻结之后。
本轮不自行冻结、不改 `PROJECT_CONTROL.json`、不进入实现；项目方下令冻结后才进入实现。

归属：

```text
M6B-STRUCTURE-ENCODING-PROBE-0（completed）：静态相似度路线 flat_dead。诊断：把语义降格成静态相似度，机制不在场。
→ 多轮收敛（本会话 + theory/转向.md）：
   ① kernel 内容盲——只搬 q、不懂意义；义项分离的活在 support 信号（表示），不在 kernel。故"kernel 产生语义"问法是病的。
   ② kernel 的诚实价值是【治理】（反过合 / 守恒预算 / 可定日期重组），不是【分义】。
   ③ 固定参数 + 有限批量 = 尸体；活的签名需要持续语流（或 M7 自移动预算，本站不建）。
   ④ 整条 M6B 的失败全是非机制原因——kernel 的治理价值【从没被干净测过】。
→ M6B-KERNEL-AS-BUILT-STREAM-GOVERNANCE-0（本站）：用【现成 kernel、不改参数、不改契约、不引入 MDL】，
   在【持续桥式漂移语流】上,只问【甲：固定 kernel 有没有治理价值】——要么活一次,要么死得明白。
→ 后续（仅当本站赢且窄声明成立）：乙（结构 support 取代嵌入,N 曲线）/ M7（预算自调节）/ 契约扩展（MDL·内容分裂）——本站不碰。
```

性质：**停止回避的第一刀。** 不直接碰 M7、不继续分义、不修静态结构、不改 kernel。把现成内核放进它该在的 regime
（持续语流的治理），让"固定参数是不是只有尸体稳定"这个一直被有限批量探针掩盖的问题，第一次能给出干净的"是/否"。

证据指针（含本会话亲验、驱动核心预测的 kernel 事实）：

- kernel 已建、内容盲、缺口是接线非建造：`STATE.md`、`ROADMAP.md`、`weilan/kernel/KERNEL-PRINCIPLE-CONTRACT.md`
- 六因子寡头读数（已验）：`weilan/kernel/operators.py:62` `OligarchReadout`
  = dominance/persistence/suppression/diversity_loss/pressure/stagnation；`diversity_loss = 1 − 跨 carrier 熵`
- 压力更新【不读】occurrence 误配残差（已验，核心预测之源）：`weilan/kernel/step.py:272`
  `_update_pressure_states(..., dominance_score, diversity_loss, ...)`——pressure 由 dominance+diversity 导出，非由成员内聚导出
- 崩溃重组匿名等 q + §7 不变式（已验）：`weilan/kernel/collapse_regroup_path.py:209/241`
  （`released_q/candidate_count` 匿名等 q；`max_q_reduced`/`effective_count_not_decreased`/entropy 强制）
- 入口（已验）：`run_kernel_step` / `KernelStepInput`（step.py）、`apply_kernel_collapse_regroup_path`、
  `run_kernel_collapse_regroup_dry_run`
- 前站失败诊断与 J3 软肋：`specs/M6B_structure_encoding_probe_0_design.md`、`specs/M6B_sense_collapse_pilot_1_design.md`

## 1. 一句话目标

用现成 kernel（不改参数 / 不改契约 / 不引入 MDL / 不加内容分裂 / 不加残差入口 / 不做 trace 消融），面对一条
**持续桥式漂移语流 + 一条静态流对照**，判定它能否比 append-only **更好地治理过合，同时静态流上不乱崩**——即是否做到
"**静时能稳，变时能动**"。读数在流的**行为**里取，不在终态划分里取。

## 2. 回答什么 / 不回答什么

回答（只问甲 · 治理）：

- 固定 kernel 在持续语流里：静态流能不能稳（不乱崩）、漂移流能不能动（撤过合）、动完能不能再稳（不 thrash）？
- 它在治理上是否优于 append-only online_type？

不回答（移交后站）：

- **乙**：结构 support 能不能取代嵌入（嵌入退场 N 曲线）——本站嵌入在场供内容，**不测退场**；
- **M7**：预算 / 价格 / λ / 崩溃敏感度能不能自调节——本站不建，只**看清触发条件**；
- **契约扩展**：MDL / 内容感知分裂 / 残差压力入口是否该进 kernel——本站若输,正是这条的证据,但本站**不实现它**。

## 3. 主命题 + 核心预测（预注册，事前钉死）

主命题：**固定 kernel 在持续语流里有没有【选择性】治理价值**——该稳时稳、该动时动。

**核心预测（derivable，本站真正要证伪的）**：

```text
kernel-as-built 的所有崩溃信号都读 q-分布【形状】与 holder 动态，【没有】读 carrier 内部成员是否内聚的信号
（diversity_loss=跨carrier熵；pressure 由 dominance+diversity 导出，非由成员误配导出——step.py:272 已验）。
故同质-占优 carrier（静态流）与过合-占优 blob（漂移流）若达到相似 q-形状，对六因子门【近乎无法区分】。
=> 最可能结局 = 非选择性治理：collapse 两者皆崩（静态流乱崩、剪掉健康簇）或皆不崩（漂移流撤不了过合）。
   选择性治理（静稳变动）需要一个内容/内聚信号,而 kernel 缺这个入口。
若预测成立（非选择性）：这是 kernel-as-built 第一条【可推导】死刑线,且精确指向缺失件 = 内部内聚信号
   （= MDL/内容分裂会补的那样东西）→ 把"要不要扩契约"从猜测变成证据。
若预测被推翻（kernel 竟选择性治理）：说明存在一条我没看见的、能携带内部内聚的动态签名——这是更大的好消息，须查清其来源。
```

**本站允许输,而且预测的输是最有价值的输。**

## 4. 两条流 + 两个对照 + 消融

```text
流 A 静态流（更锋利的刀）：单义稳定输入（全水果义）。
   合格 kernel 必须：低事件率、高置信、低无声 churn、effective_count 稳——【不乱崩健康簇】。
   若静态流上频繁 collapse → 不是活,是癫簸,且证实核心预测（按 q-形状崩、不看内聚）。
流 B 桥式漂移流：水果义 →（渐变桥接句）→ 公司/产品义。
   append-only 必在此【贪心链式过合】成一团（须经 §7 预检证实）；
   合格 kernel 应：积累压力 → 释放重组窗口 → 撤过合 → 再稳。
对照 1 append-only online_type（吃同一嵌入+symbolic）：B 上过合或僵死;A 上稳。
对照 2 ablation kernel-competition-only（关 collapse,只守恒竞争）vs kernel-full：
   隔离"撤过合"到底是 collapse 之功,还是仅靠竞争亮吸暗。
内容来源:嵌入【在场】+ symbolic【在场】——本站测治理、不测退场,full 与 append-only 吃同一信号,唯一差别=kernel 动力学。
```

## 5. 伪持续流设计（不需真无限；要让系统经历完整命运弧）

```text
五段循环（≥2 轮,看能否形成小尺度寡头环,非一次性分裂）：
  段1 水果义稳定
  段2 桥接句逐步靠近 品牌/产品
  段3 公司义稳定
  段4 混合回流
  段5 回水果义 或 新桥接
关键不是 N 大,是让系统反复经历:稳定 → 过合压力 → 崩溃事件 → 重组 → 再稳定。
顺序纪律:段结构固定(它=实验操纵);段内 occurrence 顺序取若干固定 seed,判 verdict 是否单序列假象。
```

## 6. 读数 + 三态判定（在行为里读，零外部标签）

```text
读数（全内部量）：事件率 / 无声 churn（两事件间无据重分类）/ 自报置信(top−次席 q 差)/ q 分布 /
   effective_count 轨迹（带内振荡 vs 单调增）/ collapse 可定日期性 / collapse 后自读出是否重稳 / co-classification 划分。
判定（三态 + 基线）：
  活的治理      静稳(A 低事件高置信) ∧ 变动(B 有据重组撤过合) ∧ 组后自稳 ∧ effective_count 有界振荡 ∧ 跨顺序一致
  尸体稳定      很快冻住、不再重组、append-only 式僵直（含 A、B 都不动）
  无界 thrash   一直重组但无声 churn 高、置信下降、结构不自稳、effective_count 单调增
  非选择性治理  A 与 B 行为近乎一致（皆崩 或 皆不崩）——核心预测之实现
  不优于 append 治理读数上不胜对照 1
```

## 7. 预检门（artifact-first；冻结由正式 runner 重算）

```text
P1 append-only 过合校准：先证 append-only 在流 B 上【确实】链式过合（桥接梯度须够细）。
   若 append-only 没过合 → 流 B 失准、kernel 无靶可打 → blocked_engineering（不读 kernel 结果）。
P2 静态流基线：先证流 A 在 append-only 下稳定（不无故开簇）——作 kernel 乱崩的对照零点。
P3 kernel 不变式：collapse 须过 §7（max_q↓/effective_count↑/entropy↑/不回弹 dry_run）,否则 blocked_engineering。
P4 provider fail-closed：provider_kind 须精确 st:…MiniLM-L12-v2;hash_fallback/加载失败 → blocked_engineering。
```

## 8. 退出码（预注册，互斥，事前钉死）

```text
0 kernel 不变式 / provider / IO / 标签隔离 / 预检 P1-P4 任一失败                      → blocked_engineering
1 段内顺序翻号                                                                         → inconclusive_order_sensitive
2 A 与 B 行为近乎一致（皆崩 / 皆不崩）——内容盲、按 q-形状治理                          → non_selective_governance
3 很快冻住、不再重组（A、B 皆僵）                                                      → corpse_stability
4 一直重组但无声 churn 高 / 置信塌 / effective_count 单调增                            → unbounded_thrash
5 治理读数上不胜 append-only 对照                                                      → not_better_than_append_only
6 静稳 ∧ 变动 ∧ 组后自稳 ∧ 有界振荡 ∧ 胜 append-only ∧ 守恒/隔离/order 稳            → live_governance
```

授权后续（乙 / 契约扩展讨论）⟺ `live_governance`。其余皆停在本站如实归因。
**`non_selective_governance` 是预测的硬输 → 指向"现成五因子 + 匿名等 q 不是合适的第一性崩溃机制",回 kernel 契约层重想,不上 MDL/λ/WIR/M7。**

## 9. 杀死测试（mutation；每检查须演示会失败）

```text
- 静稳牙：喂纯静态流,kernel 若频繁 collapse → 必判 non_selective_governance / unbounded_thrash,不许算 live。
- 过合校准牙：append-only 在流 B 上不过合时 → 必判 blocked_engineering(P1),不许拿一个没靶子的流报 kernel 赢。
- collapse-ablation 牙：kernel-competition-only 若已能撤过合 → collapse 无独立功,不许把竞争之功记到 collapse。
- 同信号牙：full 与 append-only 必须吃同一嵌入+symbolic;让 full 多看一路 → 红。
- silent-churn 牙：塞一次无事件无声重分类 → 必进不稳分母（不被"假报满分"吞掉）。
- corpse 牙：append-only 的 churn≈0 不得读成收敛;缺"组后自稳"二段 → 必不算 live。
- §7 牙：构造产 q≈parent 子簇的分裂 → 必违 max_q↓、必驳回;构造会回弹的分裂 → dry_run 抓出、不报正信号。
- bounded-oscillation 牙：effective_count 单调增 → 必判 unbounded_thrash,不许当"结构数在涨=活"。
- label-isolation 牙：sense 标签只进 metric/审卷;进流/编码/support/candidate 任一 → 红。
- scope-creep 牙：改 kernel/online_type 主路径 / 加 MDL / 加内容分裂 / 加残差入口 / 做 trace 消融 / 上规模 / 建 M7 / 测退场 → 红。
```

## 10. 零器官改动 + 边界

- kernel **只读不改**：走 `run_kernel_step` / `apply_kernel_collapse_regroup_path` / `run_kernel_collapse_regroup_dry_run` 既有入口；
- **不加** MDL、内容分裂、occurrence 残差压力入口、trace 消融（这些 = 契约扩展,本站明确不碰；本站若输正是它们的证据）；
- online_type 作 append-only 对照与读出投影,主路径不改；观察层 append-only 不破（occurrence_ref 永不重编号）；
- 嵌入在场**只作内容通道**（测治理非退场）；lab sense 标签只审卷不入信号；
- 不上规模、不测乙、不建 M7（只把 M7 触发条件看清）。

## 11. 实现入口与边界（本申报不实现）

```text
weilan/lab/m6b_kernel_as_built_stream_governance_0.py        （伪持续流 runner;现成 kernel step/collapse 投影;
                                                             append-only 对照 + competition-only ablation;
                                                             P1-P4 预检;行为读数 + 三态判定;manifest/hash;provider fail-closed）
weilan/lab/m6b_kernel_as_built_stream_governance_0_check.py   （§9 全部 mutation 牙;tiny 合成流真坏路;standalone,暂不入 run_all）
corpus/m6b_stream_governance_0_streams.jsonl                  （静态流 + 桥式漂移五段流;预分词;sense 只审卷）
specs/M6B_kernel_as_built_stream_governance_0_design.md       （本文;冻结后补交付记录四节）
```

桥接梯度、段长、轮数、seed、事件率/置信/churn/振荡带阈值于冻结写死并入 manifest。

## 12. 窄赢 / 硬输声明（防滑坡）

```text
赢(live_governance) 只证：现成 kernel 在流式治理上有价值——能治理 append-only 治理不了的过合态,且静态流不乱崩。
  【不】证:它产生语义 / 结构替代权重 / M7 成立 / collapse 是对的第一性机制。仅此,但这是 kernel 的第一个干净正结果。
输(non_selective / corpse / thrash / not_better) 证：现成 kernel 连固定参数下最小流式治理都没证明价值。
  → 不再往上搭 MDL/λ/WIR/M7;回契约层问"五因子+匿名等 q 是否根本不是合适的第一性崩溃机制"。这是基于证据的、体面的停止点。
```

## 13. 考前申报状态

```text
governance_only_question_jia · kernel_as_built · no_param_change · no_contract_change · no_MDL · no_content_split
claim = 固定 kernel 在持续语流里是否【选择性】治理(静稳变动) 且胜 append-only
core_prediction = 内容盲 → 同质占优 与 过合占优 q-形状近似 → 最可能 non_selective_governance(可推导硬输,指向缺失的内聚信号)
NOT-claim = 嵌入退场(乙,N 曲线) / 守恒全局真实(λ) / 语义产生 / M7 / 契约扩展实现
streams = 静态流(锋利对照) + 桥式漂移五段循环;append-only 对照 + competition-only ablation;嵌入在场仅供内容
readouts = 事件率/无声 churn/置信/q 分布/effective_count 振荡带/collapse 可定日期/组后自稳(全内部,零外部标签)
exits = {live_governance, non_selective_governance, corpse_stability, unbounded_thrash, not_better_than_append_only,
         inconclusive_order_sensitive, blocked_engineering}
authorizes_next_only_if = live_governance
allow_to_lose = true（预测的输最有价值:指向契约层,是体面的停止点）
kernel_read_only · observation_append_only · no_scale · provider_fail_closed
```
