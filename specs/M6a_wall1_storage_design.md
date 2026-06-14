# M6a-PERF-WALL-1 设计(sqlite 存储后端 + stream 外部化)

别名 **M6a-STORAGE-BACKEND-1**。
状态:**WALL-1a 已完成(2026-06-14,run_all 25/25,逐位等价三证)**;WALL-1b 待做。
实现后修订留痕(诚实):**O(delta) 增量写、active window 内存有界、M4a check 去
raw-.json 文件耦合,均归 WALL-1b**——全量 sqlite 写 ≈ json(基准实测),store O(N²)
墙尚未拆,WALL-1a 是地基(接缝+影子+逐位等价)。详 DECISIONS 2026-06-14。
归属:WALL-1,拆 io_store 最大墙(SCALE-PROBE store 3161s/10k O(N²);WALL-0 帧内
io_store 35.2%)+ 内存上限墙(~17KB·句 → 10⁶ 约 53GiB)。总纲
specs/M6a_perf_wall_design.md。

## 两层拆分(用户裁定:一步太大,先证同一性再移内存)

- **WALL-1a:StorageBackend 接缝 + SQLite 影子双写 + 逐位等价**(不动 RAM)。
  先证明"新仓库和旧仓库装的是同一个微澜",再谈切换。
- **WALL-1b:stream history 外部化 + active window 内存有界**(1a 通过后再做)。
  runtime 只握活跃窗口 + 索引,老历史落 sqlite 按需查询。

## 红线(继承总纲八条;WALL-1 重点)

sqlite-first **但 JSON 后端保留、不直接替换主链**;确定性 + 冷读逐位一致(M4a 四锚);
**语义等价优先于性能**(快是目标,但不得越过等价);缺依赖降级;run_all 不退;
不碰内核动力学。

---

## WALL-1a:接缝 + 影子 + 逐位等价

### StorageBackend 接缝

抽象三库 save/load(类比 embedding_provider 接缝)。`JsonBackend` = 现有
store.py 逻辑,仍是**主后端**;`SqliteBackend` = **影子**;`dual` 模式同批流
**双写**、读后**双读结构化比较**。调用方(scheduler / 各 check)零改动,签名/
返回类型不变。后端由配置选:`json`(默认)/`dual`(影子验证)/`sqlite`(切换后)。

### 三库关系化 schema(先申报:主索引字段关系化,少量 JSON blob 允许)

不粗暴塞一个 blob。主索引/查询字段**关系化**,只把不参与索引的结构存 blob。

- **semantic**:
  `records(ck_role, ck_src, ck_tgt, ck_neg, strength REAL, win_count)`
  主键 (ck_role,ck_src,ck_tgt,ck_neg);
  `lineage(rowid, ck_role,ck_src,ck_tgt,ck_neg, sentence_ref, slot_key, margin REAL)`
  索引 (ck_*)。
- **type**:
  `types(type_id PK, surface, member_count, mean_internal_similarity REAL)` 索引 (surface);
  `occurrences(occurrence_ref PK, surface, sentence_index, sentence_text,
  context_tokens /*JSON blob*/)` 索引 (surface);
  `relations(relation_id PK, relation_type, source_object_id, target_object_id,
  strength REAL, evidence /*JSON blob*/)`。
- **stream**:
  `meta(cursor)`;`frames(idx PK, text, tokens /*JSON blob*/)`;
  `recurrence(ck_role,ck_src,ck_tgt,ck_neg, ref)` 多行,索引 (ck_*)。
  关系化字段:content_key(4 列)、source_ref、type_id、surface、occurrence_ref、
  sentence_index、relation_type、recurrence key——为 WALL-2 召回索引铺路。

### 影子双读逐位等价(钉字段)

同批流双写 JSON + SQLite,读后结构化比较,**全部逐位一致**才算同一性:
semantic records、type records、member occurrences、stream cursor、texts、
token_layers、recurrence_refs。任一条血统 / 强度 / type relation / recurrence ref
不一致即红。

### 确定性

sqlite 查询一律带确定 `ORDER BY`,复刻 JSON backend 的 `sorted` 顺序,使 load 出
的对象序与 JSON 逐位相同;子进程冷读一致。浮点(strength/margin)用 REAL 并在
影子期**实测往返无损**,若不无损退 TEXT(存 repr)。

### WALL-1a 小基准(为退路决策,不预设魔数)

影子期实测四类延迟:① 每 10 帧增量写入;② 单次 checkpoint;③ 冷读三库;
④ 按 surface / type_id / content_key 查询。数据出来再决定是否需要 log/shard。

### WALL-1a 通过线(能杀死方案)

- 影子读出任一不一致即红:血统 / 强度 / type relation / recurrence ref。
- **冷读不一致红;M4a 四锚不一致红;run_all 不绿红。**
- 新增检查 **storage_backends_agree**(入 run_all,24→25):受控流后 JSON 与 SQLite
  双读逐位等价;变异演练:故意篡改一后端一行,对比器必抓(否则空洞)。
- 性能提升是目标,但**不优先于语义等价**——等价不过,性能再好也不切。

---

## WALL-1b:stream 外部化 + active window(1a 通过后)

runtime RAM 只持:最近 W 帧 texts/token_layers + recurrence 索引(或热子集)+
former 摘要;冷读 / 召回 / 画像对老历史走 sqlite query。**W 按 M4b 召回 / M4c
复现门 / M4a resume 的回看深度定**(active window 不得浅于这些机制回看深度)。
通过线:RAM 不随 N 线性涨(on-demand 命中)+ 四锚不破 + 召回/复现门正确 +
run_all 不退。

## 退路(不预设魔数)

sqlite 若在微澜访问模式(每帧/每 10 帧小写 + 召回 query)实测延迟不达标,降级
append-only log + delta + shard;触发阈值由 WALL-1a 基准实测后入 DECISIONS。

## 待拍残点(其余已由用户裁定)

1. **单 .db 多表 vs 三 .db**:我倾向单 .db 多表(事务/原子性/备份更简);你"三库"
   措辞我读为"库内关系化、文件数未强制"——若要贴现有三文件心智则三 .db。请定。
2. **影子验证规模**:建议受控 318 + Leipzig 2k 逐位等价即可切(覆盖增量写/召回
   query/重放,省时);要更狠可加 5k。请定。
