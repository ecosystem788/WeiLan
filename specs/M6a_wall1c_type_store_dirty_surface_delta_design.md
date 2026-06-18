# M6a-WALL-1c 设计(type_store occurrence 复用 + dirty-surface delta:切主链)

状态:**考前申报 + 段1 实测(2026-06-16;段1 已跑、靶心重定,段2 用户授权设计、待实现)**。
归属:WALL-1 存储家族第 3 刀(承 1a sqlite / 1b delta / 1b-2c active-window / 1b-2d recurrence)。由
[WALL-4a](M6a_wall4a_post3b_geography_watch_design.md) 路由(store 跑赢全场超线性墙)而来。
**probe-first 两轮把靶心从"SQLite 全写"挖到真墙:recluster 反复回查不变的旧 member 帧文本。**

## 性质

```text
段1(probe,已跑):store 内部拆账 → 主犯 = _frame_text 回查 896s(非 SQLite 写 76s、非纯建账 6.9s)
段2(cut,待实现):
  主刀 B = recluster occurrence 复用(已持久化 ref 不再回查 _frame_text,只补新增 member)→ 砍 896s
  配刀 A = dirty-surface delta write(只重写脏 surface)→ 砍 76s 写 + 非脏 checksum
切主链,入 run_all,逐位等价 + 变异牙;checksum 暂保全量安全模式;不动 recluster 频率 / recall 新鲜度 /
sentence_text / member-avg seam。
```

## 段1 实测结果(2026-06-16,store 内部拆账,WALL-1 配置 @2k)

```text
type_store_frame_text_query_s   896.3s   ← 唯一的墙(_frame_text 对旧 member 回查 stream_state)
type_store_backend_write_s       75.9s
type_store_checksum_s            47.6s
type_store_pure_rebuild_s         6.9s   ← records()+by_surface 纯 Python,微不足道
semantic_save_s 6.5 / stream_save_s 5.3   recluster_count=40
```

**靶心重定**:原以为是 SQLite 全写(借 WALL-2c3 旧账 + 架构推测),实测 SQLite 写仅 76s、纯建账仅 6.9s;
**真墙是 recluster 每次给每个 member 建 type_store occurrence 时 `sentence_text=_frame_text(i)` 回查老帧
(active-window 外部化后走 sqlite),帧文本不变、重查纯浪费**。证据 `memory_store/wall1c_store_breakdown.json`、
`weilan/lab/wall1c_store_breakdown_probe.py`。**若不 probe-first 直接做 backend delta,只砍 8% 的写库,
896s 原封不动——白刀。**

## 代码事实(已核,2026-06-16)

- [`_frame_text`](../weilan/runtime/scheduler.py:254):frame 在 active window 内 → RAM;否则
  `load_stream_frame(...)` **回 sqlite 读旧帧**。[`recluster`](../weilan/runtime/scheduler.py:473) 对每个
  cluster 的每个 member 调 `_frame_text(i)` 构 `TypeOccurrence(sentence_text=...)` → 每 recluster 把全部
  历史 member 文本重翻一遍(高频 surface 几乎每 recluster 全量重查 → O(k²))。
- `scheduler` 启动从 type_store 读 `self.member_occurrences`(occurrence_ref → TypeOccurrence,**含
  sentence_text**);recluster 后用新 by_surface 重建它。**旧 occurrence 本就在内存,重查 stream_state 纯浪费。**
- `sentence_text` 是 type_store 冷读契约(JSON/sqlite 都存、load 恢复);消费者 = member-avg recall seam
  ([`working_frame`](../weilan/memory/working_frame.py:179) 重嵌入 stored members);默认 centroid 路径不读它。
  **故不删 sentence_text、不弃 member-avg seam(那是 C,未来另开,不在 1c)。**
- [`SqliteBackend.save_type_store`](../weilan/memory/storage_backend.py:666):每 recluster `DELETE +
  全量 INSERT + 全量 checksum`(76s 写 + 48s checksum);types/occ/rel 无 row_hash。
- [`records()`](../weilan/memory/online_type.py:204):同 surface 内按 `(-count, member_refs[0])` 重排,
  `type_id=online:{surface}:{index}` → dirty 写必须**按 surface 整体**(单簇 delta 漏旧 type_id / relation)。
- [`_ingest_online`](../weilan/runtime/scheduler.py:454):逐 surface ingest → dirty-surface 标脏点。
- recall 读 recluster 快照(`_recall_assignments` 用 `self.type_records`)→ 不动 recluster 频率 / 新鲜度。

## 段2 主刀 B:recluster occurrence 复用(砍 896s)

recluster 构 by_surface 时,对每个 member ref:

```text
if ref in self.member_occurrences:    # 已持久化(上轮快照,内存里就有)
    复用旧 TypeOccurrence,**不调 _frame_text**
else:                                 # 新增 / 首次持久化 member
    只对该 ref 调 _frame_text(i) 构新 TypeOccurrence
```

- 利用现有结构:scheduler 启动已从 type_store 载 `self.member_occurrences`,recluster 后重建它。复用不改
  语义(occ ref → 文本不变),只是不再翻旧账。
- **不**把 sentence_text 塞进 `OnlineCluster`(那会把 active-window 外部化掉的文本又拉回内存——刚清空仓库
  又把箱子搬回客厅)。只复用 scheduler 已有的 `member_occurrences`。
- 回查量:全量 members → 仅本轮新增 member(≈ recluster 间隔内新出现的 ref,有界)。

## 段2 配刀 A:dirty-surface delta write(砍 76s 写 + 非脏 checksum)

```text
标脏(#3):_ingest_online 里 surface 走完 online.ingest 即 self._dirty_surfaces.add(surface);
  不在 token 初筛 / 不在 absorb 内;over-mark pending 无害。
清空(#1,crash-safe):delta 写成功并校验通过后才清 _dirty_surfaces;绝不在 recluster 开头取出即清。
SqliteBackend.save_type_store(dirty 模式)对每脏 surface:
  ① 查该 surface 旧 occurrence_ref 集 + 旧 type_id 集;
  ② DELETE relations WHERE source_object_id IN 旧occ_refs OR target_object_id IN 旧type_ids
     (#2:relations 无 surface 列、两端都可能挂,不可 WHERE surface=?);
  ③ DELETE types/occurrences WHERE surface=?;④ INSERT 该 surface 当前全部 type/occ/relation。
  非脏 surface 不碰。
空 dirty(#6):跳过写;dirty=None / delta 异常 → fallback 全写。JSON 后端全写不变。
checksum:第一刀全量安全模式 + 单独计账;成新墙 → WALL-1d manifest。
```

两层关系:**B 主刀砍 896s frame_text 回查墙;A 配刀砍 76s 写 + 非脏 checksum。** 实现可先 B(大头、聚焦
recluster)验逐位等价 + frame_text 大降,再叠 A。

## 硬约束(钉死)

- **逐位等价**:type_store 冷读 full == (B 复用 + A delta),含 centroid(2c-adopt)/ checksum / 全库
  type_id·relation·occurrence 集合 / 排序;三库冷读一致、resume 逐位。**复用的 occurrence 必须与重查口径
  逐字节同**(同 ref → 同 sentence_text / context)。
- recall 新鲜度不变;dirty 写覆盖 surface 内 type_id 重排;缺依赖 / 异常 → fallback 全写。
- 不删 sentence_text、不弃 member-avg seam、不动 recluster 频率 / type_id 规则 / records 排序 / centroid 口径。

## 怎么测(`wall1c_type_store_delta_check`,入 run_all)

1. **逐位等价**:同流 full vs (B+A) → type_store backend-load(types+occ+rel+centroid+checksum)逐位一致;
   受控 42(苹果内重排)+ Leipzig 子集同测。
2. **resume 等价**:冷启 backend-load 与 full 一致。
3. **B 真省**:`recluster_new_text_fetch_count ≪ recluster_member_total`;`type_store_frame_text_query_s` 大降。
4. **A 真增量**:脏 surface row_writes ≪ full;非脏 surface 不被触碰。
5. **回归不退**:M4a 四锚 / wall2c_adopt / wall3b / recall_loop_m4b / online_type_t1 全绿;`run_all --all` +1。
6. **变异牙**:
   - 禁用 occurrence 复用、强制旧 ref 走 _frame_text → perf 牙红(frame_text 不降)。
   - 复用错 ref 的 occurrence → full/reuse type_store 不一致,必红。
   - 新增 ref 不调 _frame_text → sentence_text 缺失,必红。
   - dirty surface 内 type_id 重排后仍须一致(否则红)。
   - 漏删旧 relation / 旧 occurrence 幽灵残留 → 必红。
   - 单簇错粒度(只更新新簇不整 surface 重写)→ 必红;checksum mismatch → 必红;dirty=None fallback 与 full 一致。
   - member-avg seam 开启时 full / reuse 仍逐位等价。

## 通过线

B:new_text_fetch ≪ member_total + frame_text_query_s 大降 + 逐位等价;A:delta 真增量 + 逐位等价;
全变异牙抓;run_all 不退;perf demonstration(复跑段1 拆账探针:frame_text_query_s 从 ~896s@2k 大降,
store 相位 per-1k 转平 / 近线性)。不报绝对秒承诺(红线 #7)。

## 范围(只此)

允许:`weilan/runtime/scheduler.py`(recluster occurrence 复用 + dirty-surface 标脏 / 清)、
`weilan/memory/storage_backend.py`(save_type_store dirty 模式 + fallback)、`weilan/memory/store.py`(分派);
新增 `weilan/lab/wall1c_type_store_delta_check.py` 入 run_all;段1 探针
`weilan/lab/wall1c_store_breakdown_probe.py`(已建,诊断不入 run_all)。本 spec 交付记录;实测后 STATE/DECISIONS/logs。

禁止:不删 sentence_text、不弃 member-avg seam(= C,未来另开);不改 RECLUSTER_INTERVAL / recall 新鲜度 /
type_id 规则 / records 排序 / centroid 口径 / kernel / 沉积 / online 聚类;不做 cluster-level delta;不在 1c
改 checksum 体系;JSON 全写不变;不报绝对秒承诺。

## 不做 / 待拍

- **C(删 sentence_text + 退役 member-avg seam)**:未来若正式退役 seam 再开,不属 1c(拆等价护栏类工作)。
- **WALL-1d(type checksum manifest)**:checksum 若在 B+A 后成新 store 大头再开(段1 已量 47.6s,B 砍掉
  896s 后其占比会升,可能逼近)。
- **WALL-1e(纯 Python 建账)**:段1 实测仅 6.9s,**非墙,不开**。
- store 拆平后地形再排,接 WALL-5 / M6b。

## 交付记录(实现后补)

### 改动清单

- `scheduler.recluster()` 对已持久化 member ref 直接复用 `member_occurrences`,仅新增 ref 调
  `_frame_text`;`sentence_text` / context / member-avg seam 均保留。
- `_ingest_online()` 在 occurrence 真正进入 online cluster 后标脏 surface;type save 成功后才清脏。
  冷启重放保守重建 dirty 集,避免上次 type snapshot 后的已持久帧漏写。
- SQLite type store 增 dirty-surface 模式:临时 surface 集合批量找旧 type/occurrence,按 relation 两端清旧,
  整 surface 重插;relation 两端加索引。空 dirty 跳过,缺表/异常 fallback full,JSON 仍全写,
  checksum 仍按完整当前快照计算。
- 新增 `wall1c_type_store_delta_check` 入 perf tier;段1 probe 补实际 row mutations 与 full-equivalent 计账。

### run_all 尾部

`python -m weilan.lab.run_all --all --jobs 4`:**33/33 PASS**(28 fast + 5 perf,427.0s)。

### 变异输出

- 专用考卷受控 42 + Leipzig 子集:full vs reuse+delta 三库冷读逐位一致;resume 与 member-avg seam 一致。
- 小流观测:frame-text fetch `419→201`,query `3.29s→1.32s`,type row mutations `1864→1152`。
- 2k WALL-1 实流:`type_store_frame_text_query_s 896.3→40.1s`(约 22×);type row mutations
  `830482→481402`(约降 42%);backend write `75.9→51.6s`;checksum `48.1s`。
- forced old fetch / wrong-ref reuse / missing new text / ghost occurrence / ghost relation / stale cluster /
  checksum corruption 七牙均实际开火并被拒;非脏 surface 原始 rows 前后相同。

### 未决问题

- B 已拆主墙;A 的整 surface 边界已达语义允许的粒度。当前 checksum `48.1s` 已与 backend write
  `51.6s` 接近,若后续仍主导,按既定边界另开 WALL-1d manifest,不在 1c 扩刀。
- 秒数受机器态影响,只保留同机排序、量级与结构计数,不作绝对耗时承诺。
