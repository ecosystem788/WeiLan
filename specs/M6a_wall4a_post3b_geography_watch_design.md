# M6a-WALL-4a / POST-3B-GEOGRAPHY-WATCH 设计(后 3b 地形重排 + kernel/audit runtime watch)

状态:**考前申报(2026-06-16;先于实现/运行,用户授权设计)**。
归属:WALL-4 入口诊断站。承 WALL-3b(centroid cache 收口——online centroid 重建拆除,余下最大层 per-cluster
cosine = 簇数 = M6b 心电图,不拆)。**本站不开刀,是把山脉在 WALL-1/2/3 之后重照一遍**:雾散了一层,
看清真正挡路的是山(残留墙)、桥(provider/kernel),还是微澜自己正在长出来的骨架(M6b 簇数)。

## 性质(钉死)

```text
只测不改 · 不入 run_all · 不开 audit-light · 不开 PERF-1b ·
不减少 cosine comparison · 不碰 M6b 簇数心电图
```

## 立站理由:地图被 WALL-1/2/3 改过道,旧顺序按春汛图指挥夏汛

母纲 `M6a_perf_wall_design.md` 的 WALL-4(audit-light + kernel perf watch)与其顺序,是 2026-06-14、
**拆墙之前**拍的。此后 WALL-1(store delta)、WALL-2c-adopt(recall member-avg→centroid)、WALL-3b
(online centroid cache)都改了成本结构。[WALL-2c3 地形图](M6a_wall2c3_current_wall_probe_design.md)
(2c-adopt / 3b 之前)已过期。**继续按旧 WALL-4 顺序看 kernel/audit,会漏掉真正的下一刀。**
照宪法"测到墙再动",先重排地形,让下一刀打在实测最大**可拆**墙上——这正是 WALL-3a→3b 走通的纪律
(探针先行,只拆探针确认的墙)。

## 只问一个问题

> WALL-1/2/3 之后,当前最大的**可拆**墙是谁?哪些超线性属 M6b 信号(不拆)/ 残留(可拆)/ 新墙?

不开任何刀。把成本照成六组账,给每一类各归其位,产出裁决路由。

## 怎么测(复用 m6a_scale_probe 非侵入 instrument,WALL-1 配置真实流)

复用 `weilan/lab/m6a_scale_probe.py` 的非侵入 instrumentation——`instrument()`(monkeypatch +
finally 恢复,"organs are never edited")、`timed_slot`/`timed_step`(包 `run_slot_competition`/
`run_kernel_step`)、`classify_per_thousand`(per-1k 单调上升且 max≥1.5×min 判 superlinear)。WALL-1
配置(SqliteBackend delta + active_window + recurrence_externalized)驱动真实 Leipzig 流。扩展输出**六组账**:

```text
1. 宏观相位地形(排序主轴)
   store / recall / online / kernel / embed(provider) / python_loop(other)
   每相 per-1k seconds + superlinear 分类 + 当前排序(对照 WALL-2c3 旧序:谁升谁降)

2. kernel watch(复用 slot/step 计时计数,候选分布从 timed_slot 的 candidates 参数取,不碰内核)
   kernel_competition_seconds / kernel_step_seconds / slot_count / kernel_step_count
   seconds_per_slot / steps_per_slot / candidate_count_histogram / slot_count_per_1k

3. audit runtime≈0 确认账(负证明,非主轴;给地板敲一下确认下面不空洞)
   runtime_wir_verify_call_count        # 期望 0
   runtime_guard_audit_call_count       # 期望 0
   runtime_overmerge_audit_call_count   # 期望 0
   audit_light_trigger = suspended
   范围:scheduler / memory streaming / online ingest / persistence path
   裁决:≈0 → audit-light 挂起;若发现 runtime audit 调用 → 再测 seconds / per-1k / payload

4. store 残留(WALL-2c3 已登记 type_store recluster 周期全写为残余 superlinear)
   semantic/stream delta rows / type_store write seconds / recluster period
   checkpoint rows early/mid/late

5. recall 残留(WALL-2c-adopt 只切 embedding 聚合,symbolic avg-jaccard 仍遍历 member)
   candidate count / member_pairs per frame / symbolic jaccard share
   centroid scoring cost / early·mid·late slope

6. online M6b 信号(= M6b 第一帧心电图,登记不裁、不剪、不优化;给 cluster-pressure 死刑线喂第一口实测)
   cosine_comparisons / cluster_count mean·max·p95
   cluster_count_per_surface_topK / new_cluster vs existing_absorb ratio
```

外加各相 early/mid/late 斜率;只排复杂度票序,不报绝对秒承诺(红线 #7)。

## 触发条件(钉死,kernel 分两类——否则后人会把"linear 但耗时大"误判成"架构超线性墙")

```text
kernel → PERF-1b:
  [架构类]   kernel per-1k superlinear  或  kernel 内部 candidate/slot/step 结构性爆炸
             → 架构墙,触发 PERF-1b
  [可行性类] kernel 仍 linear,但 per-step/per-slot 绝对成本致 M6b 实验在本机跑不完
             → 实验可行性闸:记录、另议工程运行策略(切片/并行/硬件),**不当架构墙**
  仅占比上升不触发(份额是相对数,前墙拆掉后机械上升)

audit → audit-light:
  runtime audit ≈ 0  → audit-light 挂起(默认结局,负证明锁定)
  audit 意外进入 runtime 且 seconds/payload 超线性、或成 persist 主因、或样本体积威胁 run 稳定
             → 另开 audit-light
  否则保留完整审计——小规模完整审计是微澜的骨密度,不为"看起来工程化"过早抽薄
```

红线对齐:不承诺 10⁶ 绝对时间(架构外推只排票序);但"M6b 实验能否在有限时间跑出来"是合法工程事实,
单列为可行性闸,与架构墙判然两分。

## 裁决路由表(探针输出后)

```text
store 残余最大              → WALL-1c type_store / recluster delta
recall member 残余最大      → WALL-2d symbolic member bound
online cosine 最大          → 移交 M6b cluster-pressure,不拆(硬规则)
kernel superlinear          → PERF-1b
kernel linear 但 M6b 不可执行 → 记可行性闸,另议运行策略,不当架构墙
audit runtime ≈ 0           → audit-light 挂起
audit 意外进 runtime 且成墙   → 另开 audit-light
provider 成墙               → WALL-5 / provider cache
```

## 通过线(诊断站:问得到答案 + 有牙)

1. 六组账非空(audit 账为负证明,期望全 0),各相 per-1k 斜率 + superlinear 分类出账,当前墙排序出账。
2. 关键对照:后 WALL-1/2/3 排序 vs WALL-2c3 旧序(recall 225.6 / online 208.7 / store 156.7 /
   kernel 90.2 @5k)——谁升谁降、谁仍 superlinear 出账。
3. 路由表各支有数据支撑(贴标签:残留 / M6b / kernel / audit / provider)。
4. 落 `memory_store/wall4a_geography.json` + 摘要。
5. 自证有牙(见下)。

## 房规自证(强制,有牙;不膨胀)

- **确定性**:同流同种子,六组计数逐位一致(seconds 排除)。
- **包装零位移**:instrument 前后聚类结果(records()/cluster_count trace)逐位不变(只读不改)。
- **变异牙(四颗)**:
  1. 人为植入一次 runtime WIR verify 调用 → audit≈0 确认账必红(证负证明有牙,不是空过)。
  2. 人为把一条 superlinear 序列喂 `classify_per_thousand` 标成 linear → 分类牙必红。
  3. 人为漏计一相 seconds → 相位地形账不闭合 / 排序错乱被抓。
  4. 同流同种子输出逐位一致(确定性牙)。

## 范围(只此)

允许改动:
- 新增 `weilan/lab/wall4a_post3b_geography_watch.py`(只读 instrument,复用 m6a_scale_probe 的
  instrument/timed_slot/timed_step/classify_per_thousand,扩六组账 + audit 负证明计数 + 候选分布)。
- 本 spec 交付记录;实测后 `STATE.md` / `DECISIONS.md` / `logs/<当日>.md`。

禁止改动:
- **不开 audit-light、不开 PERF-1b、不减少/近似 cosine comparison、不碰 M6b 簇数**;不改
  online/recall/store/kernel/scheduler 算法;**不入 run_all**(诊断站);不报绝对秒承诺。

## 不做(刀口)

本站只照账 + 路由,不开任何刀;不碰簇数;audit 确认≈0 即挂起 audit-light(不为"母纲有一项"建轻量审计);
不优化 kernel;不提前做 M6b 的达峰-坍缩-收敛观测(轻登记 cluster 信号即止,那是 10⁶ 的活)。

## 待拍(探针后)

按裁决路由表选下一站(WALL-1c / WALL-2d / 移交 M6b / PERF-1b / 可行性闸另议 / audit-light / WALL-5)。

## 交付记录(实现后补)
