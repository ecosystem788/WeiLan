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

## 已定(用户裁定,2026-06-14)

1. **checksum 方案 = (b) per-row hash + count manifest**,不上 merkle(merkle 漂亮但
   实现量大,会把小站做成新系统)。
2. **转平判据 = checksum 段占比大降 + core late 不单调升**,不设绝对秒数硬线
   (时间受机器/缓存/WAL 影响,写死秒数=新魔数)。
3. 设计补充(本设计方):manifest 除 `row_count` 外含 `keys_xor`(每表主键 sha256 的
   XOR 累积),补 count 防不住的"等量替换"(删+加同 count),不弱化 M3a 防篡改,且仍
   O(delta) 增量、不引入 merkle。

## 实现工单(给 Codex;守 AGENTS.md:不设计判据 / 不定参数 / 不自行发挥)

### 范围(只此,不多做)
只剪 checkpoint 全量 checksum 这根暗管道。**不做** active window、**不做** stream
externalization、**不切** sqlite 主链、**不动** role_rules / WIR / kernel / online_type。

### 改 weilan/memory/storage_backend.py(SqliteBackend)
1. 每数据表加 `row_hash` 列 = sha256(该行字段的 canonical 序列化,沿用现有
   `_canonical_checksum` 同款 json-canonical + sha256,**无新魔数**)。写行(full 或
   delta)时算并写。
2. 每库 `meta` 存 manifest:`row_count`(每表)+ `keys_xor`(每表主键 sha256 的 XOR
   累积)。delta 写时增量更新:upsert/append → 更新 count、XOR-in 新 key;删 → XOR-out。
3. **删掉每 checkpoint 的全量 `_canonical_checksum`(over 全量 records/lineage)**。
   常规 checkpoint 只写 touched `row_hash` + 增量 manifest(达成 O(delta))。
4. load(冷读 / 审计):逐行重算 `row_hash` 比对 + 重算 `row_count`/`keys_xor` 比
   manifest;任一不符 `raise StorageIntegrityError`。**冷读全量验 = 防篡改红线**。
5. 退路开关:保留"全量-checksum-per-checkpoint"模式(默认增量;开关可回 1b-1 行为)。
6. append 表(lineage / recurrence,无单一主键)自然键:lineage 用 `(ck,seq)`、
   recurrence 用 `(ck,ref)` 计 row_hash 与 keys_xor。

### 改 weilan/lab/storage_delta_perf_smoke.py
checkpoint 计时拆 `checksum / upsert / commit` 三段;输出 early/mid/late 各段 seconds +
checksum 段占比。判据见"已定 2"。

### 扩 weilan/lab/storage_delta_wall1b_check.py(或新增 check,入 run_all)
通过线 + 变异(可证伪),全部必绿:
- delta 三路冷读逐位等价不退(原 check)。
- **防篡改四变异必被抓**:① 改一行字段值(row_hash);② 删一行(count);
  ③ 加一行(count);④ 等量替换(删+加不同 key、同 count → keys_xor)。
- resume bit-equal / no-future-leak / recurrence 不自证 不退。

### 验收(全绿才算完成)
- `python -m weilan.lab.storage_delta_wall1b_check` PASS(含四变异)。
- `python -m weilan.lab.storage_delta_perf_smoke` PASS(段计时:checksum 段占比大降、
  core late 不单调升)。
- `python -m weilan.lab.run_all` PASS(不退)。
- `python -m weilan.lab.doc_check` PASS。
- 交付记录入 STATE / DECISIONS / logs / 本 spec(完成记录 / 实测 / 文件清单 /
  run_all 尾部 + 变异输出)。

### 不发挥(AGENTS.md)
不上 merkle;不顺手做 active window / externalization / 主链切换;不新增校准参数
(hash 一律 sha256 + json-canonical);通过线用本工单的,不自定;db schema 加列若需
迁移,旧 db 可重建(gitignored 生成物)。

## 交付记录(2026-06-14,Codex)

### 改动文件清单

- `weilan/memory/storage_backend.py`:SqliteBackend 的 semantic/stream 数据表
  records / lineage / frames / recurrence 增加 `row_hash`;meta 增加每表
  `row_count` + `keys_xor` manifest;默认 delta checkpoint 删除全量
  semantic/stream checksum,只写 touched row_hash + 增量 manifest;冷读逐行
  重算 row_hash 并重算 manifest;保留 full-checksum-per-checkpoint 退路。
- `weilan/lab/storage_delta_perf_smoke.py`:checkpoint 计时拆成 checksum /
  upsert / commit 三段,输出 early/mid/late 段均值和 checksum 占比;新增
  delta timing 趋势证据。
- `weilan/lab/storage_delta_wall1b_check.py`:保留三路冷读等价、resume、
  no-future-leak、recurrence 不自证;新增四个 sqlite 篡改变异:
  field→row_hash,delete→count,insert→count,equal replace→keys_xor。
- `STATE.md` / `DECISIONS.md` / `logs/20260614.md` / 本 spec:追加本站实测与交付记录。

### run_all 输出尾部

命令:`python -m weilan.lab.run_all`

```text
PASS    20.0s  weilan.lab.storage_backend_wall1a_check
PASS    24.4s  weilan.lab.storage_delta_wall1b_check

RESULT: PASS (26/26 suites green, 506.3s)
```

### 变异演练输出

命令:`python -m weilan.lab.storage_delta_wall1b_check`

```text
[check] three_way_cold_read_equivalence: PASS
[check] resume_bit_equal: PASS
[check] no_future_leakage: PASS
[check] recurrence_refs_do_not_self_prove: PASS
[check] field_tamper_row_hash_detected: PASS
[check] delete_row_count_detected: PASS
[check] insert_row_count_detected: PASS
[check] equal_replace_keys_xor_detected: PASS
[check] delta_structural_scaling: PASS
[self-test] comparator_has_teeth: PASS (bad input rejected)
[self-test] delta_count_has_teeth: PASS (bad input rejected)
[observe] semantic+stream row writes: full=912 delta=285
[observe] one-frame delta rows: N=13 sem=8 stream=7; N=37 sem=8 stream=7
RESULT: PASS - sqlite delta checkpoint is bit-equal and structurally incremental
```

建前分段测量(测先于建):`python -m weilan.lab.storage_delta_perf_smoke --frames 1200 --skip-json`

```text
sqlite_delta checksum early/mid/late = 0.018963 / 0.059612 / 0.105207s
sqlite_delta late checksum_ratio_mean = 0.596138
RESULT: PASS - sqlite delta checkpoint shows structural store-wall relief
```

验收分段测量:`python -m weilan.lab.storage_delta_perf_smoke`

```text
[check] resume_equivalent: PASS
[check] quality_not_regressed: PASS
[check] delta_structural: PASS
[check] delta_timing: PASS
checkpoint rows full=3,630,116 delta=37,475 ratio=0.010323
checkpoint checksum seconds full=96.369733 delta=0.850244 ratio=0.008823
checkpoint checksum share full=0.512482 delta=0.067550 share_ratio=0.131810
delta checksum early/mid/late = 0.005008 / 0.003830 / 0.003869s
checkpoint seconds late/early full=4.008360 delta=1.168048
RESULT: PASS - sqlite delta checkpoint shows structural and timing relief
```

### 未决问题

无本工单未决。active window、stream externalization、sqlite 主链切换、
role_rules/WIR/kernel/online_type、merkle 均未做,留后续工单。

## 独立复核补注(2026-06-14,Claude review)

复核裁定:实现与测试与本 spec 一致;四变异非空泛、各自隔离对应机制(尤其
equal-replace 仅 keys_xor 能开火);独立 `run_all` 26/26 复现(554.4s,与交付
506.3s 仅缓存抖动)。对 spec line 76「不弱化 M3a 防篡改」补一句精确边界:

- **行内容完整性未降**:row_hash 仍为整行 sha256,任意字段改动冷读必抓(与原
  全量 checksum 等强)。
- **改变的只是集合成员完整性**:由「全量 key 的 sha256」降为「per-key sha256 的
  XOR + count」。XOR 理论上可被构造性碰撞抵消,但 records/frames/recurrence 的
  主键约束排除重复 key 平凡抵消;在「意外损坏 + 不改 meta 的朴素篡改」威胁模型内
  与原方案等价;能构造 XOR 碰撞的攻击者本就能直接重写 manifest。
- **裁定**:对 gitignored、可重放重建的本地缓存,该降级在威胁模型内可接受,四变异
  已覆盖现实路径。故「不弱化防篡改」在威胁模型内成立;严格密码学意义下集合成员
  维度有上述精确边界,如实记录。
