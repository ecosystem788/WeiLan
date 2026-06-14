# M6a-PERF-WALL-1b 设计(delta checkpoint + stream 外部化)

状态:**WALL-1b-1 与 PERF-SMOKE 已完成(2026-06-14);WALL-1b-2 待做**。
归属:WALL-1b,**先拆 store O(N²) 写入墙;内存上限墙留给 WALL-1b-2**。承 WALL-1a(接缝 + sqlite
影子 + 逐位等价的地基已就位)。总纲 specs/M6a_perf_wall_design.md。
依据:WALL-1a 基准——全量 sqlite 写 ≈ json(都 O(N)/次),故墙未拆;WALL-0 画像
io_store 35.2% + SCALE-PROBE store 3161s/10k O(N²) + 内存 ~17KB·句 → 10⁶ 约 53GiB。

## 为何分两步(用户裁定:刀口清楚,不缠一团)

- **WALL-1b-1:delta checkpoint** —— 先让 sqlite 从"全量写"变"增量写",证冷读完整。
  (这是 store 的病:单次 O(N) × 周期写 = 累计 O(N²)。)
- **WALL-1b-2:stream externalization + active window** —— 再把 runtime 历史从 RAM
  外部化。(这是内存上限的病:全握历史 → 10⁶ 撑不住。)
先 store 增量(store bug),再 runtime 内存(memory bug),不把两类 bug 缠成毛线兽。

## 红线(承 WALL-1a 八条;本站重点)

确定性 + 冷读逐位一致(M4a 四锚)、语义等价(逐位)、run_all 不退、缺依赖降级、
**不碰内核动力学**、外推只排序。**失败可退回 json / sqlite full-write**(条9)——
delta 与外部化都是可关掉的开关,关掉即回 WALL-1a 全量 + 全握 RAM 的已验证状态。

---

## WALL-1b-1:delta checkpoint(单次写 O(N)→O(delta))

### 目标

单次 checkpoint 只写**自上次 checkpoint 变化的行**,不 DELETE+INSERT 全表。
累计 O(N²) → O(N)。

### delta 来源(scheduler 脏集,非 backend 全量 diff)

backend 全量 diff 仍是 O(N) 读 → 失去 O(delta)。改由 **scheduler 跟踪脏集**(它本就
知道每帧改了什么),save 时传给 backend:
- **semantic**:本批 `deposit_winners` 触及的 content_keys → UPSERT 这些 records 行 +
  **append** 新增 lineage entries(lineage 是 append-only,带 seq)。
- **stream**:新 frames(append idx 范围)+ 新 recurrence (ck,ref) 行(append)+
  cursor 更新(单行)。
- **type**:recluster 是周期(1/RECLUSTER_INTERVAL)全替换 online-former 快照,
  频率低;**待拍:type 仍周期全写,还是也增量**(全写频率低,可接受;增量更纯)。

backend 增量接口:`save_store(records, *, dirty=None)`——`dirty=None` → 全写
(WALL-1a 行为 / 退路);给 `dirty`(脏 keys / 新 frame 区间 / 新 recurrence rows)
→ 只 UPSERT/append 这些。接口对调用方默认透明(dirty 缺省 = 全写,行为不变)。

### 冷读等价(命根)

增量写后的 db 内容必须 == 全量写 db == json(逐位)。lineage append 的 seq 递增 =
deposit 顺序,冷读 ORDER BY seq 复刻。冷读 load 逐位等价 WALL-1a/json。

### 通过线(1b-1,可证伪)

1. **单次 checkpoint 写 O(delta)**:写入耗时不随 N 线性涨;SCALE-PROBE 复测 store
   每千句成本**转平**(不再超线性)(条1)。
2. **冷读重建逐位等价 json / 1a 全量写**(条2):新增 `delta_checkpoint` check ——
   同一批流,delta 写的 db 与 full 写的 db 冷读逐位等价。变异:delta 漏写一个脏 key
   → 与 full 不等价,被对比抓(否则空洞)。
3. **resume bit-equal**(条3,backend-load 比较,非 raw-file)。
4. **no-future-leak 不退**(条4)。
5. **recurrence_refs 不自证**(条5):M3e 复现门按 distinct source count;delta append
   不改门语义(重放免疫:同语料二次沉积不开门)。
6. **run_all 不退**(条8)。
7. **退路**:`dirty=None` 退全写(条9)。

---

## WALL-1b-2:stream externalization + active window(内存有界)

### 目标

runtime RAM 只握 **active window**(最近 W 帧 texts/token_layers)+ 索引 + former
摘要;老历史落 sqlite,召回 / 画像 / 冷读按需 query。RAM 不随 N 线性涨(条6)。

### recurrence 外部化(条5)

recurrence_refs 不再全握 RAM;按 content_key query sqlite(用 WALL-1a 的 recurrence
索引)。**M3e 复现门(distinct source count)由 query 算,不靠 win_count / 自我确认**;
重放免疫(同语料二次沉积推不开门)不变。

### active window W

W 按 **M4b 召回 / M4c 复现门 / M4a resume 回看深度**定——active window 不得浅于这些
机制需要回看的历史深度(否则召回/复现/恢复会缺数据)。**待拍:W 具体值**(回看深度
实测后定;保守起点 = 索引/recurrence 常驻,先把最大的 texts/token_layers 改按需)。

### M4a 四锚改 backend-level check(条7)

WALL-1a 发现:m4a check 的 resume_equivalence / no_future_leakage 用 **raw-.json 文件
diff**,绕过接缝,sqlite/外部化下失败(check 文件耦合,非 resume 坏)。1b-2 把这些锚
改为 **StorageBackend.load 出对象的比较**,使 sqlite + 外部化下四锚可验、不退。

### 通过线(1b-2,可证伪)

1. **active window 内存有界**(条6):RAM 不随 N 线性涨;on-demand query 命中老历史;
   SCALE-PROBE 复测内存每句字节转平 / 10⁶ 投影回落到可容。
2. **M4a 四锚 backend-level 全绿**(条7);no-future-leak 不退(条4);resume bit-equal
   (条3)。
3. **recurrence_refs 不自证**(条5):M3e 门由 sqlite query 算,重放免疫实测不变。
4. **run_all 不退**(条8)。
5. **退路**:active window 退回全握 RAM(条9)。

---

## 失败/退路矩阵(条9,显式)

| 出问题 | 退到 |
|---|---|
| delta 写不等价 / 有 bug | `dirty=None` 全写(WALL-1a) |
| 外部化后召回/复现/resume 缺数据 | active window 退回全握 RAM |
| sqlite 整体不达标 | json backend(WALL-1a 接缝保留) |

## WALL-1b-1 完成记录(2026-06-14)

本次只完成 **delta checkpoint**,不完成 active window,不完成 stream history
externalization,不切 sqlite 为主链。裁定口径已落地:

1. type recluster 暂时周期全写。
2. delta 接口由 scheduler 传 dirty,backend 不做内部全量 diff。
3. active window W 与 stream externalization 留给 WALL-1b-2。

实现要点:StorageBackend 增加 `dirty` 透明参数;JSON backend 忽略 dirty,仍走原 full
save,默认主链逐位不变。SQLite backend 在 dirty 存在时只 upsert dirty semantic
records、append 新 lineage、新 frames、新 recurrence refs,继续写 checksum;delta
出错或禁用时退回 sqlite full-write。scheduler 在每帧 deposit / append frame /
recurrence_refs 新增时记录 dirty,checkpoint 成功后清空 dirty。

实测:json full-write、sqlite full-write、sqlite delta-write 三者冷读逐位等价;
sqlite-only resume bit-equal;no-future-leak 不退;recurrence_refs 空 flush 不自证;
手改 sqlite semantic 行被 checksum 抓住。结构计数显示 store 墙开始下降:受控 42 句
semantic+stream 写入 full=892 vs delta=275;同一帧增量 N=13 与 N=37 均为
semantic=7 / stream=6。该证据只证明写入行数墙已拆,不声称 active window 或 RAM
有界已经完成。

## WALL-1b-1-PERF-SMOKE 记录(2026-06-14)

本次只做 delta 性能烟测,不改主链语义,不进入 run_all,不做 active window,
不做 stream history externalization,不切 sqlite 为主链。新增
`weilan/lab/storage_delta_perf_smoke.py`,默认命令:

```text
python -m weilan.lab.storage_delta_perf_smoke
```

2k 真实 Leipzig 流实测 PASS:

- total_frames=2000,checkpoint_interval=10,checkpoint_count=201。
- json full / sqlite full / sqlite delta 冷读与 resume 等价。
- quality_floor 三路均 30/36,质量不退。
- sqlite semantic+stream checkpoint rows:full=3,629,312 vs delta=37,073
  (delta/full=1.02%)。
- rows/checkpoint p95:full=34,077 vs delta=211。
- early/mid/late rows mean:sqlite full=6,034/17,862/29,916;sqlite delta=184/187/183。
- checkpoint-core seconds:sqlite full=74.7597s vs delta=42.9311s(delta/full=57.4%)。
- all-store seconds(含 type 周期全写):sqlite full=87.2640s vs delta=57.7426s。

结论:delta 已开始拆 store 墙,结构行数证据充分,可以进入 WALL-1b-2。诚实残项:
delta late checkpoint seconds 仍从 0.0708/0.1899/0.3754s 上升,说明 checksum
全表扫描、事务频率、type 周期全写仍可能钝化时间收益;这些不是 active window
完成证据,也不是 stream externalization 完成证据。

## 待拍残点

1. active window W 值(回看深度实测后定)。
2. stream history externalization 的 query 边界与 M4a backend-level 四锚改造。

## 交付记录(WALL-1b-1)

### 改动文件清单

- `weilan/memory/storage_backend.py`
- `weilan/memory/store.py`
- `weilan/runtime/scheduler.py`
- `weilan/lab/storage_delta_wall1b_check.py`
- `weilan/lab/run_all.py`
- `STATE.md`
- `DECISIONS.md`
- `logs/20260614.md`
- `specs/M6a_wall1b_delta_stream_design.md`

### run_all 输出尾部

```text
PASS    17.9s  weilan.lab.storage_backend_wall1a_check
PASS    19.6s  weilan.lab.storage_delta_wall1b_check

RESULT: PASS (26/26 suites green, 448.9s)
```

### 变异演练输出

```text
python -m weilan.lab.storage_delta_wall1b_check
[check] three_way_cold_read_equivalence: PASS
[check] resume_bit_equal: PASS
[check] no_future_leakage: PASS
[check] recurrence_refs_do_not_self_prove: PASS
[check] checksum_tamper_detected: PASS
[check] delta_structural_scaling: PASS
[self-test] comparator_has_teeth: PASS (bad input rejected)
[self-test] delta_count_has_teeth: PASS (bad input rejected)
[observe] semantic+stream row writes: full=892 delta=275
[observe] one-frame delta rows: N=13 sem=7 stream=6; N=37 sem=7 stream=6
RESULT: PASS - sqlite delta checkpoint is bit-equal and structurally incremental
```

### 未决问题

- active window / stream history externalization 尚未完成,留给 WALL-1b-2。
- M4a 原检查仍有 raw-.json 文件 diff 耦合;本次新增检查已用 backend-load 比较,
  旧检查改造留给 WALL-1b-2。

## 交付记录(WALL-1b-1-PERF-SMOKE)

### 改动文件清单

- `weilan/lab/storage_delta_perf_smoke.py`
- `STATE.md`
- `DECISIONS.md`
- `logs/20260614.md`
- `specs/M6a_wall1b_delta_stream_design.md`

### run_all 输出尾部

```text
PASS    23.2s  weilan.lab.storage_backend_wall1a_check
PASS    25.3s  weilan.lab.storage_delta_wall1b_check

RESULT: PASS (26/26 suites green, 697.1s)
```

### 变异演练输出

```text
python -m weilan.lab.storage_delta_perf_smoke
[check] resume_equivalent: PASS
[check] quality_not_regressed: PASS
[check] delta_structural: PASS
sqlite checkpoint rows: full=3,629,312 delta=37,073
sqlite rows/checkpoint p95: full=34,077 delta=211
sqlite early/mid/late rows mean:
  full=6,034/17,862/29,916
  delta=184/187/183
RESULT: PASS - sqlite delta checkpoint shows structural store-wall relief

python -m weilan.lab.storage_delta_wall1b_check
[check] checksum_tamper_detected: PASS
[self-test] comparator_has_teeth: PASS (bad input rejected)
[self-test] delta_count_has_teeth: PASS (bad input rejected)
RESULT: PASS - sqlite delta checkpoint is bit-equal and structurally incremental
```

### 未决问题

- active window / stream history externalization 尚未完成,留给 WALL-1b-2。
- delta 行数已转平,但 checkpoint 秒数 late bin 仍上升;怀疑 checksum 全表扫描、
  事务频率、type 周期全写拖累时间收益。
- smoke 按裁定不进入 run_all;需要时人工运行 `python -m weilan.lab.storage_delta_perf_smoke`。
