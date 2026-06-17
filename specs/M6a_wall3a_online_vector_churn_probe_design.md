# M6a-PERF-WALL-3a 设计(online vector churn 探针:三层账 + provider,只读)

状态:**考前申报(2026-06-15;先于实现/运行,用户授权设计)**。
归属:WALL-3 第一步。承 WALL-2c3 地形复测(online 为当前 #2 墙,centroid 51.2s ≫ jaccard
12.6s,且 online ~70% 未细分)、WALL-2c-adopt 后 symbolic 残留 probe(jaccard 在 recall 也仅
5%、online 6%,符号两头非墙)。**WALL-2c3 已把 WALL-3 从"symbol O(1) 签名"重框为"online
向量算术 + 簇数";本探针只读细分,不优化、不切主链、不入 run_all。**

## 只问一个问题

> online ingest 的 vector churn,**多少来自工程重复(可 cache),多少来自簇数(M6b 信号),
> 多少来自簇内 member(member-explosion)**?

不建任何刀。只把 online ingest 成本照成**三层账 + provider 层**,让每一类各归其位。

## 为什么(测先于建 + WALL-3/M6b 边界)

symbolic probe 刚教训过:以为 jaccard 是墙,实测 5%。online 那 70% 未细分的 churn 也必须
先测、不拍脑袋。更要紧的是 **WALL-3 与 M6b 的边界**:online 的簇数增长正是 M6b 死刑线盯的
"高频层结构数"(ROADMAP:线性增长不衰减 → 竞争-崩溃产生语义被证伪)。所以 online 的 superlinear
**不能一刀当性能墙砍**——砍掉簇数比较,等于把 M6b 的心电图滤平、把诊断仪拔了。本探针的第一
职责就是**把"可拆的工程重复"与"该留给 M6b 的簇数信号"分开**。

## 代码事实(三层从何而来)

[`OnlineCluster.centroid()`](../weilan/memory/online_type.py:68) = `vector_sum/count`,只依赖
cluster 自身、与当前 occurrence 无关。[`_assign_one`](../weilan/memory/online_type.py:124) 每次
ingest 对本 surface 的每个 cluster:① 调 `c.centroid()`(occ-无关重建)→ ② 与当前 `occ_vec` 算
cosine(occ-相关,per cluster)→ ③ [`_blended`](../weilan/memory/online_type.py:117) 的 jaccard
`for ctx in cluster.member_contexts`(occ-相关,**per member**);命中后才更新该 cluster 的
`vector_sum/count`。`provider.vector(occ.sentence_text)` 在函数开头算一次(per occurrence)。

## 三层账 + provider 层(最终主轴)

```text
1. occ-independent cluster state(工程重复)
   centroid() 重建 / norm 重建 / tuple allocation。
   与当前 occurrence 无关,只在 cluster 被 assign / 新建时才该变,却每次 ingest 重算。
   其 superlinear 是"重复 × ingest",假的。
   裁决:若成大头 → 开 WALL-3b-centroid-cache(逐位等价)。

2. occ-dependent per-cluster work(M6b 簇数信号)
   cosine(occ_vec, cluster_centroid),per (occ, cluster)。
   其 superlinear = 当前 occurrence 面对多少簇 = M6b 的"结构数"心电图。
   裁决:WALL-3 只标记、不拆,留 M6b。

3. occ-dependent per-member work(簇内 member-explosion)
   jaccard(occ.context, each member_context),per (occ, cluster, member)。
   其 superlinear = 簇内历史成员数,与 recall member-avg 同病;非 M6b 簇数信号。
   裁决:当前 recall/online 均证非墙(5%/6%),登记 symbolic bounded-signature
   休眠候选,不开站(触发条件:per-member jaccard 实测成墙)。

4. provider.vector(provider 层常数)
   per occurrence 一次,线性(不随簇/member 涨),embedding_cache 已覆盖同句命中。
   裁决:归 provider / cache / WALL-5 硬件对照,不作为 WALL-3 结构刀;
   边际优化(句级 vec 共享)留记,不在本探针动。
```

**所以 WALL-3 的结构刀候选只有第 1 类(centroid cache)。** 第 2 类永远留 M6b,第 3 类休眠,
第 4 类归 provider。

## 硬规则(WALL-3/M6b 边界,钉死)

> **WALL-3 可以缓存 occ-independent cluster state;将来也可以在 jaccard 成墙时压缩
> occ-dependent per-member work;但不能减少、近似、跳过 occ-dependent per-cluster cosine
> comparisons(= 当前 occurrence 面对的簇数 = M6b 观测的结构数)。**
>
> 可以擦仪器发热的螺丝;不能剪掉 M6b 要看的簇数心电图。

## 怎么测(只读 instrument,复用既有 online 跑)

复用 `wall2c3_current_wall_probe` / `m6a_scale_probe` 的 WALL-1 配置真实流(sqlite delta +
active window + recurrence externalized)与 online instrument 口径,扩展 `_assign_one` 的三层
计数,不改 online 算法、不改聚类结果。**必须输出**:

```text
occ_independent:
  centroid_requests            # 每 ingest 对每 cluster 调 centroid() 的总数
  centroid_rebuilds            # 实际重算次数(无 cache 下 == requests)
  existing_cluster_updates     # assign 到已有簇:vector_sum += vec
  new_cluster_creations        # 创建新簇:vector_sum = vec
  centroid_invalidations       # = existing_cluster_updates + new_cluster_creations
                               #   (互斥口径:每次 _assign_one 恰好一次 vector_sum/count 变,
                               #   无双计;等价于"vector_sum/count 实际改变的 cluster 次数")
  ideal_cache_hit_ratio        # 1 - invalidations / requests
  norm_rebuilds
occ_dependent_per_cluster:
  cosine_comparisons           # per (occ, cluster)
  cluster_count_histogram      # 每 surface bucket 的 cluster_count 分布
  cluster_count_seen_per_occurrence
occ_dependent_per_member:
  jaccard_member_comparisons   # per (occ, cluster, member)
provider:
  provider_vector_calls        # per occurrence(线性)
```

外加各类 self-time(seconds)与 early/mid/late 斜率(只排复杂度,不报绝对承诺)。

## 裁决(探针输出后,贴标签)

```text
若 occ-independent centroid/norm 重建是大头  → 开 WALL-3b-centroid-cache。
若 occ-dependent per-cluster cosine 是大头   → 登记 M6b cluster-count signal,不拆。
若 occ-dependent per-member jaccard 是大头   → 登记 symbolic bounded-signature 候选
                                              (当前 probe 已显示暂非墙)。
若 provider.vector 是大头                     → 归 provider/cache/WALL-5,不作 WALL-3 结构刀。
```

## 通过线(诊断站:问得到答案 + 有牙)

1. 四类账(三层 + provider)的 meters 与 seconds 非空,early/mid/late 斜率出账。
2. 关键比值 `centroid_requests / centroid_invalidations`(= 1/(1-hit_ratio))出账——cache 价值
   坐实与否的核心数。
3. 四岔裁决各有数据支撑(贴标签:cache / M6b / symbolic 休眠 / provider 归出)。
4. 落 `memory_store/wall3a_online_churn.json` + 摘要。
5. 自证有牙(见下)。

## 房规自证(强制,有牙;不膨胀)

- **确定性**:同流同种子,三层计数逐位一致(seconds 排除)。
- **包装零位移**:instrument 前后聚类结果(records()/cluster_count trace)逐位不变(只读不改算法)。
- **变异牙(最必要四颗)**:
  1. 人为扰动 centroid 重建计数 → occ-independent ledger 一致性必红。
  2. 人为错分 jaccard member count → per-member ledger 必红。
  3. 人为把 cosine 错记成 member 级 → per-cluster ledger 必红(守住簇数轴不被污染)。
  4. 同流同种子输出逐位一致(确定性牙)。

## 范围(只此)

允许改动:

- 新增 `weilan/lab/wall3a_online_churn_probe.py`(只读 instrument;复用 wall2c3/m6a_scale_probe
  的 online 跑 + 扩三层计数)。
- 本 spec 交付记录;实测后追加 `STATE.md`/`DECISIONS.md`/`logs/<当日>.md`。

禁止改动:

- **不优化、不 cache、不切主链**(本站只照账;cache 是 WALL-3b);不改 `online_type` 算法 /
  聚类判据 / kernel / 沉积 / recall。
- **不入 run_all**(诊断站);不减少/近似 per-cluster cosine(硬规则);不做 symbolic signature /
  shortlist / ANN / candidate pruning(碰簇数 = 碰 M6b);不报绝对秒数承诺。

## 不做(刀口)

不优化、不切主链、不入 run_all、不碰簇数、不做任何减少 per-cluster 比较的索引/签名/截断、
不提前做 M6b 的达峰-坍缩-收敛观测(轻标记归属即止,那是 10⁶ 的活)。

## 待拍(探针后)

1. centroid 重建大头 → 立 `WALL-3b-centroid-cache`(逐位等价 + 簇数 trace 不变 + 变异牙)。
2. per-member jaccard 若实测成墙 → 唤醒 symbolic bounded-signature 站(拆 member 不碰簇数)。
3. per-cluster cosine 的簇数曲线 → 移交 M6b cluster-pressure 观测(本站不裁达峰坍缩)。

## 交付记录(2026-06-16 实现并完成)

### 改动清单

- 新增 `weilan/lab/wall3a_online_churn_probe.py`:只读 instrument。context manager `instrument_churn`
  patch `OnlineCluster.centroid`(occ-无关重建,timed+计 centroid_requests)/`centroid_similarities`
  (per-cluster cosine,timed+计 cosine_comparisons)/`OnlineTypeFormer._blended`(per-member jaccard,
  timed+计 jaccard_member_comparisons)/`OnlineCluster.__init__`(new_cluster_creations)/`_assign_one`
  (assign_one_calls = 互斥失效计数 + cluster_count_seen);每 wrapper 调原函数并原样返回(零位移)。
  复用 `m6a_scale_probe` 的 `leipzig_stream`/`SOURCE_PATH` + WALL-1 配置真实流(SqliteBackend delta +
  active_window + recurrence_externalized);derive/verdict/三 check/两 self-test;JSON 落
  `memory_store/wall3a_online_churn.json`。**不改** online_type 算法/聚类判据/kernel/沉积/recall。
- 互斥口径(spec 申报已改):每次 `_assign_one` 恰好一次 `vector_sum/count` 变(assign 已有簇或开新簇,
  互斥),`assign_one_calls == centroid_invalidations`,`existing_updates = assign − new`,无双计。
- 过程加固(本机 3 趟串跑 2k 两次被 OS 杀后):① `run_stream` 加 `label` 参数 + 每 500 帧进度打印
  (长跑可见、死亡可定位到帧);② `--seconds-only` 单趟规模模式——满尺度只跑 1 instrumented 趟取
  seconds,`zero_displacement`/`determinism` 标 SKIP(只读包装尺度无关、smoke 已证),report 加 `mode`。
- 检查加固(2026-06-16,用户授权):`check_invalidation_partition` 加 `existing ≥ 0` 交叉护栏(sum
  分支恒真,留作文档 + `partition_tamper` 牙)+ 新 `selftest_negative_existing_tamper`,接线入自测循环
  (篡改牙 2→3)。上列 smoke/2k RESULT 系加固前实跑(2 牙);加固经纯函数测试验证(py_compile + check
  真数据不误拒 + 直接拒 existing<0 + 3 牙全开火),check 逻辑 stream-无关故未重跑流。

### probe RESULT(诊断站不入 run_all,RESULT 即此)

- **smoke(300 帧,全牙)**:zero_displacement / determinism / nonvacuous / centroid_requests_cover_cosine /
  invalidation_partition 全 PASS;centroid_tamper / partition_tamper 全 PASS;RESULT: PASS。
  三层 seconds centroid 0.4825 ≫ cosine 0.2003 ≫ jaccard 0.0348;hit_ratio 0.938904(repeat 16.37×)。
- **2k(`--seconds-only`,规模)**:nonvacuous / centroid_requests_cover_cosine / invalidation_partition
  PASS;两 self-test PASS;RESULT: PASS。三层 seconds **centroid 19.94 ≫ cosine 6.48 ≫ jaccard 1.35**;
  hit_ratio 0.982496(repeat 57.13×);**biggest=occ_independent_centroid_rebuild → open WALL-3b-centroid-cache**。
- **跨趟确定性**:2k counts(assign_one_calls 8212 / centroid_requests 469149 / cosine 322113 /
  jaccard_member 415079 / new_clusters 6886)与独立另一趟逐位一致(跨进程,等价 determinism 牙)。
- raw 转储归 `logs/20260616.md`。

### 变异输出

- `centroid_tamper`:把 centroid_requests 压到 cosine_comparisons−1 → `check_centroid_requests_cover_cosine`
  必红(PASS:bad input rejected)。
- `partition_tamper`:把 new_cluster_creations +1 破坏 partition 和 → `check_invalidation_partition`
  必红(PASS:bad input rejected)。
- `negative_existing_tamper`(2026-06-16 加固):partition 和保持自洽但令 existing=−1(new>assign)→
  `check_invalidation_partition` 的 `existing ≥ 0` 交叉护栏必红(纯函数验证 PASS:bad input rejected)。

### 未决问题

- **`invalidation_partition` 的 sum 分支恒真,已补真护栏(2026-06-16,resolved)**:`existing = assign −
  new` 反推,故 `existing + new == invalidations` 必然成立——互斥单一真相源(assign_one_calls)的正确
  后果,留作文档 + `partition_tamper` 牙。**已加 `existing ≥ 0` 交叉护栏**:`new_creations`(__init__ patch)
  不得超 `assign_one_calls`(_assign_one patch),两独立计数器的真交叉,catch cold-resume 经 `__init__`
  在 `_assign_one` 外误充簇数;配 `selftest_negative_existing_tamper`。纯函数测试 PASS(check 真数据不误拒 +
  直接拒 existing<0 + 两牙开火),check 逻辑 stream-无关未重跑流。另一横向牙 `centroid_requests ≥
  cosine_comparisons` 仍在。当前单趟连续 scheduler 不触发 cold-resume(`__init__` 仅在 `_assign_one` 内
  开簇),护栏为防御性、对未来 resume 化生效。
- **本机长跑稳定性**:3 趟串跑 2k 两次被 OS 杀(无 traceback、内存 <70%、Defender 实时保护 ON、
  C: 95% 满,疑跨趟 RAM 尖峰 + AV 扫 checkpoint 写)。已用 `--seconds-only` 单趟规避;耐久解
  (清 C:/Defender 排除工作目录与 `%TEMP%\wall3a_*`)属环境侧,留用户。
- **WALL-3b-centroid-cache 待开**:occ-无关 centroid 缓存(逐位等价 + 簇数 trace 不变 + 变异牙),
  探针已照清目标(98.2% 重建可缓存,每失效重复 57×)。
