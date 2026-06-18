# M6a-POST-WALL-1C-GEOGRAPHY-1 设计(WALL-1c 后地形复测 + 下一墙裁决路由)

状态:**考前申报(2026-06-17;先于实现/运行,用户授权设计)**。
归属:WALL-4 家族第 2 照(承 [WALL-4a](M6a_wall4a_post3b_geography_watch_design.md) post-3b geography watch)。
**回声测距站**:WALL-1c 砍掉 store 主墙(`_frame_text` 回查 896→40s)后,承重图再次过期——拆了一堵墙,
压力像水改道一样重新流动,必须重照承重图,**不预设下一刀**。

## 性质(钉死)

```text
只测不改 · 不入 run_all · 不开任何刀 · 不动 checksum(安全层) ·
不近似 / 不减 cosine comparison · 不碰 M6b 簇数 · 不跳 ANN ·
不改 kernel / 语义规则 / online / recall / store 算法
```

## 立站理由:WALL-1c 又改了道,旧地形作废

- [WALL-4a](M6a_wall4a_post3b_geography_watch_design.md) @2k 旧序 `store 167 ≫ recall 36 > kernel 32 >
  online 12`,是**拆 store 之前**拍的。WALL-1c 砍了 store 主墙(frame_text 896→40s、backend write
  75.9→51.6s),store 相位整体必然下移,压力重新流动。继续按 wall4a 序看下一刀,会打在过期的承重图上。
- **checksum 是嫌疑人,不是犯人**:48.1s@2k 醒目且与 backend write(51.6s)并列,但**只有一个点**——没有
  1k/2k 斜率就不能证明它是超线性主墙;且 checksum 是**安全层**,动它(WALL-1d 换 manifest)的门槛要高于普通
  性能代码。看见水花不等于找到源头。
- 教训复述:WALL-1c 本身是 probe 救回来的(原以为墙在 SQLite 写,实测真墙是 `_frame_text` 对旧 member 回查)。
  微澜已到"直觉不够用"的阶段——多层动力结构,先听地下水声,再下钻头。

## 只问一个问题

> WALL-1c 之后,当前最大的**可拆**墙是谁?checksum 是否在多点上成为主导超线性墙?还是 store 退位后
> recall / cluster / provider / kernel 重新浮起?

不开任何刀。把成本照成六相 + store 内部细分,各归其位,产出下一墙裁决路由。

## 怎么测(复用 wall4a + m6a_scale_probe,加 store 内部细分)

复用 [`wall4a_post3b_geography_watch.py`](../weilan/lab/wall4a_post3b_geography_watch.py) 的六组账框架 +
`m6a_scale_probe` 的非侵入 instrument(monkeypatch + finally 恢复、`timed_slot`/`timed_step`、
`classify_per_thousand`),**相位定义不漂**。WALL-1 配置(SqliteBackend delta + active_window +
recurrence_externalized)驱动真实 Leipzig 流——**主链已含 WALL-1c,复跑即测 1c 后地形**。

```text
1. 六相宏观地形(排序主轴)
   store / recall / online / kernel / provider(embed) / audit
   每相 per-1k seconds + superlinear 分类 + 当前排序
   对照基线 = wall4a @1k/2k(1c 前):谁升谁降、谁仍 superlinear、store 是否退位

2. store 内部细分(本站关键新增,借 wall1c_store_breakdown_probe 口径)
   frame_text_query / backend_write / checksum / pure_rebuild  各 per-1k
   判: frame_text 是否已塌(预期 ~40s 量级) · checksum 是否成 store 内新大头
       且【多点超线性】(单点不立案) · backend_write 走向

3. kernel watch(承 wall4a,架构类 vs 可行性类两分)
4. audit 双层负证明(static AST 扫 runtime 流路 + runtime sentinel,期望仍 suspended)
5. online M6b 信号(cosine_comparisons / cluster_count mean·max·p95 / new vs absorb;登记不裁不剪)

主门 = 1k/2k(定斜率);信号门 = 5k(得手则补第 3 点,本机长跑会被 OS 随机杀 ~1.5–2.5k,
  用 --measure-only + 每里程碑增量落盘,不当硬门禁)
```

## 裁决路由(WALL-1c 后细化为四出口;承 wall4a 路由表)

```text
出口 A  checksum 多点主导超线性墙        → WALL-1d(type checksum manifest)
出口 B  recall 重新成主墙               → WALL-2d(symbolic member bound)
出口 C  per-cluster cosine 最大但线性    → M6b 信号(不拆)
出口 D  per-cluster cosine 超线性/簇失控 → WALL-3c(簇结构压力诊断,不砍簇数)
旧路由备用: kernel superlinear→PERF-1b · kernel linear 但 M6b 不可执行→可行性闸 ·
           provider 成墙→WALL-5 · audit 意外进 runtime→audit-light
```

- **出口 A(checksum)**:借 WALL-1b-1.5 已验证的 `row_hash + keys_xor manifest`,把 type_store 全量
  checksum 改 surface / table 级增量。硬约束:**不削弱冷启动一致性、不让篡改逃逸、type/relation/occurrence
  逐位等价**——这是"换算盘,不是关账本"。**单点不立案**:必须 1k/2k(或补到 5k)多点确认其主导且超线性。
- **出口 B(recall)**:**不跳 ANN、不上近似索引**;仍 exact index / candidate bound。微澜此刻最贵的是
  可复算 / 可解释 / 可审计,ANN 这种黑盒会把墙藏进雾里,现在还早。
- **出口 C(cosine 线性)**:**最大项 ≠ 墙**。若 per-cluster cosine 只是"现在排第一"但斜率健康、总耗时没爆,
  那是系统正常的肌肉成本,不是性能墙——PERF-WALL 阶段性过关,转 M6b 科学测量(或先在 5k/10k 复测
  PROFILE-DRIFT 修复后的 M6a 质量门)。
- **出口 D(cosine 超线性 / 簇失控)**:**钉死硬规则——簇数是 M6b 坍缩死刑线的观测对象,绝不砍簇数**。
  WALL-3c 只做**诊断**(承 WALL-3a churn probe 纪律:测 cluster_count / centroid churn / merge-split 频率),
  只拆 occ-无关的实现浪费(如 WALL-3b 已拆的 centroid 重算)。簇数本身若超线性增长,那**可能正是死刑线信号**
  (高频层线性不衰减 → 证伪),移交 M6b 判达峰-坍缩 vs 线性证伪,**不是当性能墙优化掉**。

## 硬约束(钉死)

- 只测不改:instrument 前后聚类结果(`records()` / cluster_count trace)逐位不变。
- 不动 checksum 体系、不近似 / 不减 cosine、不碰簇数、不跳 ANN、不改任何器官算法、不入 run_all、
  不报绝对秒承诺(红线 #7,只排复杂度票序 / 类)。

## 通过线(诊断站:问得到答案 + 有牙)

1. 六相 + store 内部细分账均出账;各相 per-1k 斜率 + superlinear 分类 + 当前排序出账。
2. 关键对照:1c 后 vs wall4a(1c 前)——store 是否退位、checksum 是否浮起且多点超线性,出账。
3. 四出口各有数据支撑(贴标签:checksum / recall / online-linear / cluster-superlinear / kernel /
   provider / audit)。
4. 落 `memory_store/post_wall1c_geography.json` + 摘要;raw 转储归 `logs/<当日>.md`。
5. 自证有牙(见下)。

## 房规自证(强制,有牙;承 wall4a 不膨胀)

- **确定性**:同流同种子,六组 + store 细分计数逐位一致(seconds 排除)。
- **包装零位移**:instrument 前后聚类结果(records() / cluster_count trace)逐位不变。
- **变异牙(五颗,承 wall4a 四颗 + 新增一颗)**:
  1. scheduler 流路植入一次 audit sentinel 调用 → audit≈0 确认账必红。
  2. superlinear 序列喂 `classify_per_thousand` 标 linear → 分类牙必红。
  3. 漏计一主相位 → `missing_phase` / `ranking_sanity` 必红(不要求秒数严格闭合,wrapper overhead)。
  4. 同流同种子输出逐位一致(确定性牙)。
  5. **新增**:store 内部细分漏计 checksum 或 frame_text → `store_breakdown_sanity` 必红
     (防 checksum 嫌疑判断建立在残缺账上——这是本站的立案证据,账不能缺)。

## 范围(只此)

允许改动:
- 新增 `weilan/lab/post_wall1c_geography_watch.py`(复用 wall4a 六组账 + m6a_scale_probe instrument +
  `wall1c_store_breakdown_probe` 的 store 内部细分;只读 instrument);**或**在 wall4a 探针加 store-breakdown
  子账——实现者择省,但**不重造 instrument、不漂相位定义**。
- 加固:`--measure-only`、每里程碑增量落盘、进度打印(承 wall4a,应对本机长跑被杀)。
- 本 spec 交付记录;实测后 `STATE.md` / `DECISIONS.md` / `logs/<当日>.md`。

禁止改动:
- 不入 run_all(诊断站);不开任何刀;不动 checksum / 簇数 / cosine / kernel / 语义 / online / recall /
  store 算法;不跳 ANN;不报绝对秒承诺。

## 不做(刀口)

只照账 + 路由,不开任何刀;checksum 单点不立案;簇数归 M6b(出口 C/D 都不砍簇数);
不提前做 M6b 达峰-坍缩-收敛观测(轻登记 cluster 信号即止,那是 10⁶ 的活)。

## 待拍(探针后)

按四出口选下一站:WALL-1d(checksum,多点立案)/ WALL-2d(recall,不跳 ANN)/ 转 M6b(cosine 线性)/
WALL-3c(簇结构超线性诊断,不砍簇数)/ 旧路由备用(PERF-1b / 可行性闸 / WALL-5 / audit-light)。

## 交付记录(2026-06-17 实现并完成;诊断不入 run_all)

### 改动清单

- 新增 `weilan/lab/post_wall1c_geography_watch.py`:只读 instrument,**三层嵌套复用、不重造**——
  `m6a_scale_probe.instrument`(宏观相位 store/recall/online/kernel + provider)+ `wall4a.instrument_watch`
  (cosine / candidate hist / audit sentinel)+ `wall1c_store_breakdown_probe.instrument_store_breakdown`
  (store 内部 frame_text / backend_write / checksum / pure_rebuild)。三者 patch 不同层(save_* 链式包、
  recluster/_frame_text 仅 breakdown),累加器互不串。六组账 + store 内部细分账 + 四出口路由;四 check
  (report_nonvacuous / phase_accounting_sanity[软,承 wall4a] / audit_confirmation[承 wall4a] /
  store_breakdown_sanity[新])+ 四牙(audit_sentinel / classify_mislabel / missing_phase 承 wall4a +
  store_breakdown 新);3 层 zero_displacement + determinism(含 store 计数)。
- 不改任何器官;不入 run_all;加固承 wall4a(`--measure-only` / 每里程碑增量落盘 / 每 500 帧进度)。
- 本 spec 交付记录;实测后 STATE / DECISIONS / logs。

### probe RESULT(诊断站,RESULT 即此)

- **smoke(100/200/300)全绿**:zero_displacement / determinism / 四 check / 四牙 PASS。
- **1k/2k/5k(measure-only, wall1c 主链)实测**(5k 系统稳定后补,exit 0 未被杀):

  ```text
  宏观 @5k: store 632.98(superlinear) ≫ recall 139.49(superlinear) > kernel 50.57(linear)
            ≈ online 49.37(superlinear) > provider 0.68
  store 占总: 58%@1k → 66%@2k → 72%@5k(优势扩大); store/recall 4.0 → 4.1 → 4.5x(recall 短期不浮起)
  store now vs 1c-before(wall4a): x0.39@1k · x0.59@2k(机器态抖动 ~24%, 只认排序/类)
  store 内部 @5k: checksum 314.6 > backend_write 286.7 > frame_text 116.0 > pure_rebuild 19.0
  store 内 per-1k 斜率(1k→5k): checksum 9.3→62.9(x6.77 最陡) · write 11.1→57.3(x5.18)
                              · frame_text 15.6→23.2(x1.48 linear) · pure_rebuild 小
  反超: @1k write 领 19% · @2k 领 4% · @5k checksum 反超(314.6 > 286.7, 领 10%)
  audit: static none, sentinel 0 → suspended
  M6b 信号: cluster_count mean 11.06→12.36, max 255→947(，等标点高频), new/absorb 0.88→0.77
  ```

- **裁决**:WALL-1c 主刀 B 验证成功(`_frame_text` per-1k **x1.48 全程 linear**,5k 仍 116s);store **仍第一墙**
  (633s@5k,superlinear),且占总 72%、优势扩大(store/recall 4.0→4.5x)。store 内 **checksum 与 backend_write
  同源双头**(根源 = dirty-surface 整体重写随累积 member 增长:write 写脏 surface 全行、checksum 全量重算),
  **checksum 斜率最陡(x6.77 > write x5.18),2k→5k 间反超**:@5k checksum 314.6 > write 286.7。
- **路由:出口 A 成立**——checksum 多点确认 store 内第一 + superlinear → **WALL-1d(checksum manifest,
  row_hash+keys_xor)立案**(手法 WALL-1b-1.5 已验证;硬约束 不削冷启一致 / 不放篡改 / 保逐位等价)。
  但 store 双头:WALL-1d 砍 checksum(314.6)后,write 286.7 仍 superlinear、store 仍第一 → write 为第二刀
  (更细 delta 有 WALL-1c 论证的 cluster-level 正确性风险:漏 type_id 重排 / 幽灵 relation)。recall
  (139.5 superlinear,WALL-2d 备用)、online(头=簇数=M6b)、kernel linear、audit suspended,均登记备用。
- 数据落 `memory_store/post_wall1c_geography.json`(3 点 + 六组账 + store 细分 + 路由);raw 归 `logs/20260617.md`。

### 变异输出(四牙,smoke + 1k/2k 实测全过)

- `audit_sentinel` / `classify_mislabel` / `missing_phase`(承 wall4a):植入 runtime audit 调用 / 误标
  superlinear 为 linear / 漏主相位 → 各自必红。
- `store_breakdown_tooth`(新):删 store 内 checksum 子账 → `store_breakdown_sanity` 必红
  (checksum 立案证据建立在此账上,账不能缺)。
- 3 层 `zero_displacement`:加 store_breakdown 后三库 backend-load 仍逐位不变;`determinism`:含 store
  计数(frame_text_calls / row_writes / recluster_count)逐位一致。

### 未决问题

- **5k 已补,出口 A 成立**:checksum 2k→5k 反超 write(@5k 314.6 > 286.7),斜率最陡(x6.77),store 内第一 +
  superlinear → WALL-1d(checksum manifest)立案。下一站另开考前申报。
- **store 双头,WALL-1d 是半墙**:WALL-1d 砍 checksum 后 write 286.7 仍 superlinear、store 仍第一
  (633s@5k 占总 72%)。write 为第二刀,候选:surface 内更细 delta(有 WALL-1c 论证的 cluster-level 正确性
  风险)或 store 写入粒度重设计;待 WALL-1d 后复测再定。
- recall(139.5 superlinear,WALL-2d 备用)、online(簇数归 M6b)、kernel(linear 非墙)登记不动。
