# M6a-PERF-WALL-1b-1.5 设计(checkpoint hidden O(N) cleanup)

状态:**考前申报(2026-06-14,用户裁定。先于代码。待过目)**。
归属:WALL-1b 内的清理小站,介于 **1b-1(已完成,写入行 delta)** 与 **1b-2(内存
外部化)** 之间。总纲 specs/M6a_perf_wall_design.md;承 specs/M6a_wall1b_delta_stream_design.md。
**只清 store 时间墙的暗 O(N),不碰内存站(1b-2)、不切主链、不改 store 语义。**

## 问题:rows 已 delta,seconds 仍 O(N)(1b-1-PERF-SMOKE 实测)

delta 写入行数已转平(early/mid/late mean 184/187/183,不随 N),但 checkpoint-core
seconds 仍单调升(late 0.0708 → 0.1899 → 0.3754s)。**store 的"时间墙"没真拆**,
累计仍 O(N²) 时间,只是常数小了一半(74.8s→42.9s)。

**根因(确定,非怀疑)**:WALL-1a 的 `SqliteBackend.save_store` 每次 checkpoint 都
`for key in sorted(records): checks.append(...)` 再 `_canonical_checksum(checks)` ——
**checksum 遍历全量 records + 全量 lineage** 构建 canonical,即使 delta 只写少数行。
checksum = O(N + lineage) / checkpoint → 累计 O(N²)。数据已**排除另两项**:Codex 的
core(不含 type)late 仍升 → 不是 type 周期写;事务/连接是常数开销(不随 N)。
**checksum 是 core 内唯一的 O(N) 暗管道。**

## 红线(承上,本站重点)

- **不改 store 语义 / 内容**:db 行内容逐位不变(只改"如何校验",不改"存什么")。
- **防篡改不退**:常规 checkpoint 不再每次全量校验,但**冷读 / 审计仍全量校验**,
  手改 sqlite 行必被抓(M3a 红线)。
- delta 三路冷读逐位等价(1b-1)不退;resume bit-equal / no-future-leak /
  recurrence 不自证 不退;run_all 不退;不碰 role_rules / WIR / kernel。
- **失败可退回**:全量-checksum-per-checkpoint 模式开关(关掉增量即回 1b-1 行为)。

## 一把刀:checksum 从"每 checkpoint 全量"改"增量 + 冷读全量验"

### 第 1 步:先拆段计时(测先于建)

把单次 checkpoint 拆 `checksum / upsert-delta / commit` 三段实测(late 桶),**钉死
checksum 段主导**——虽已强指向,不盲信预判;同时确认事务/commit 是常数。

### 第 2 步:checksum 增量化(核心)

常规 checkpoint **不再 over 全量 records 算 canonical checksum**。方向(推荐 b):
- **(b) per-row hash + count manifest**(推荐,最简、刀口清楚):
  - 每行带 `row_hash`(= 行字段规范 hash),delta 写行时一并写其 row_hash(**O(delta)**);
    `meta` 维护行数 manifest(增量计数,O(1))。
  - **冷读 / 审计**:逐行重算 row_hash 比对(抓字段篡改)+ 比对行数 manifest(抓增删)。
    **O(N) 一次,冷读不频繁,可接受**——兑现"常规 checkpoint 不扫整库,冷读全量验"。
- (a) merkle 树(touched 叶更新 → root O(log N)):更纯但实现量大;**列为备选**,
  非首选(收窄阶段不引入树)。

### 第 3 步:辅(不平均用力)

type 周期全写**已单独计时**(core vs all-store),保持标记不混入 delta 主时间;
连接复用 / 单事务是**常数**优化,计时显示有收益再做。主刀是 checksum。

## 通过线(可证伪)

1. **checkpoint 时间墙转平**:PERF-SMOKE 复测,checkpoint-core 的 **checksum 段不再
   随 N 单调升**(段占比大降);core late 趋平。(时间绝对值受机器噪声 → 判据看
   **checksum 段占比 + 趋势**,非绝对秒数硬线。)
2. **delta 三路冷读逐位等价不退**:storage_delta_wall1b_check 复跑绿。
3. **防篡改不退**:冷读 / 审计全量校验仍抓手改 sqlite 行(变异)+ 抓增删行
   (count manifest 变异)。
4. resume bit-equal / no-future-leak / recurrence 不自证 不退。
5. **run_all 不退**(storage 检查复跑绿;校验逻辑改动若新增检查则入网)。
6. **退路**:全量-checksum 模式开关在,关增量即回 1b-1。

## 不做(刀口,留 1b-2)

不做 active window、不做 stream externalization、不切 sqlite 主链、不改
role_rules / WIR / kernel。这些是 1b-2(内存维度),与本站(store 时间维度)分刀。

## 待拍残点

1. checksum 方案:**(b) per-row hash + count manifest**(推荐)vs (a) merkle vs
   周期性全量(每 K checkpoint 全量一次)。
2. "时间墙转平"判据:**checksum 段占比大降 + core late 不单调升**(推荐,抗噪声)
   vs 绝对秒数硬线。
