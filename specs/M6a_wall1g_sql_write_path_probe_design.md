# M6a-WALL-1g-PROBE 设计(type_store SQL write-path bottleneck probe)

状态:**考前申报(2026-06-18;先于实现/运行,用户授权设计)**。
归属:WALL-1 存储家族 SQL 执行形态诊断站。由
[WALL-1f 正刀实验](M6a_wall1f_type_store_row_diff_design.md) 的秒数闸失败路由而来:
三表 row-level diff 在 @2k 将 logical row mutations 从 `481402` 降到 `144315`(约 70%),
但 type-save elapsed 从 `83.13s` 升到 `106.51s`(反慢约 28%)。

**WALL-1f 已证明“少写”和“逐位正确”都成立;WALL-1g 只回答一件事:
为什么少写 70% 仍然更慢——慢在 Python safety/diff,还是 SQLite write shape?**

## 性质(钉死)

```text
只测不改 · 不入 run_all · 不切主链 · WALL-1f seam 默认 False 不动 ·
不改 type_id / relation endpoint / cluster / centroid / dirty-surface / recluster 周期 ·
不通过 PRAGMA 降安全性取巧 · 不把 logical row reduction 当 elapsed-time 胜利 ·
所有臂在临时目录/clone DB 运行 · paired 对照只改变被申报的执行形态
```

## 已核代码事实

### 共同固定成本

`SqliteBackend._connect()` 每次 type save:

```text
sqlite3.connect(new connection)
PRAGMA journal_mode=WAL
```

当前环境 SQLite 3.37.2;WAL 后 `PRAGMA synchronous=FULL(2)`。surface rewrite 与 row-diff
均为每 save 一次 connection、一次 transaction、一次 commit。type_store 四个非主键次级索引:

```text
types(surface)
occurrences(surface)
relations(source_object_id)
relations(target_object_id)
```

### A:surface rewrite 当前默认

```text
创建 dirty surfaces / old type / old occurrence / old relation TEMP tables
SQL set-based DELETE 三表旧 scope
Python 循环逐行 INSERT OR REPLACE 新 type/occ/relation
逐行 manifest remove/add + 三 manifest write
一次 commit
```

不读取/解析 old full row content,不对 old canonical row_hash 做 write-time sanity。

### B:WALL-1f safe row-diff seam

```text
读 old full rows
JSON decode old member_refs/centroid/context_tokens/evidence
重算 old canonical row_hash并核 stored hash
Python materialize/hash new rows
old/new dict outer diff + sort
逐 PK DELETE
executemany INSERT ... ON CONFLICT DO UPDATE
逐差异 manifest update + 三 manifest write
一次 commit
```

故 B 比 A 独有:old fetch/decode/hash、Python maps/diff、per-key mutation、conflict path。

## 测量口径修正(禁用旧名)

**WALL-1g 不得复用 `type_store_checksum_s` 作解释。** 现有 instrument 包装
`_canonical_checksum()`;该函数同时承担 row_hash、manifest key digest、legacy full checksum,
指标已经混合,名称会误导。

WALL-1g 必须拆:

```text
connect_s
pragma_wal_s
begin_s

old_scope_query_s
old_rows_fetch_s
old_json_decode_s
old_row_hash_recompute_s

new_row_materialize_s
new_row_hash_s
diff_plan_s
temp_stage_s

delete_types_s / update_types_s / insert_types_s
delete_occurrences_s / update_occurrences_s / insert_occurrences_s
delete_relations_s / update_relations_s / insert_relations_s

manifest_compute_s
manifest_write_s
meta_write_s
commit_s
close_s
```

允许另报 `total_s` 与未归类 residual;要求:

```text
sum(segments) <= total_s
residual = total_s - sum(segments)
residual_ratio 明示
```

不得伪造精确 `index_constraint_cost_s`;index 只用 clone 对照臂间接测。

## 实验材料与配对纪律

- 主测 @2k Leipzig 流;smoke 可用 100/200/300 验 instrument 与牙,不裁性能。
- 同一 provider 实例/embedding cache 热态、同一语料顺序、同一 scheduler 参数:
  active window、recurrence externalization、recluster 周期、checksum mode 全相同。
- 优先一次生成/保存相同 type-save event snapshots,各臂重放同一
  `(records, relations, occurrences_by_surface, dirty_surfaces)` 序列;
  若内存/磁盘成本不可接受,至少同进程顺序 paired 并交替 AB/BA,报告顺序效应。
- **若未使用同一 event snapshot replay,所有 elapsed 结论降级为 `suggestive`**;
  只有结构计数与同口径相对排序可用于下一步设计,不得直接触发任何正刀。
- 每臂至少两次 2k paired 重复或 AB/BA 两序;若机器资源不允许,须显式报告单趟证据等级,
  不得把抖动当结论。
- 结果落 `memory_store/wall1g_sql_write_path_probe.json`;过程 raw 归 `logs/<当日>.md`。

## 实验臂(顺序钉死)

优先级:

```text
C1/C2 → E → D1/D2 → index clone → commit/connect
```

先判断 Python/safety 税是否已吃光收益,再优化 SQL 马鞍。

### A — surface rewrite baseline

现有默认 `type_row_diff_enabled=False`。完整执行并分段:

```text
TEMP scope build
set-based DELETE
逐行 INSERT OR REPLACE
manifest compute/write
commit
```

它是 elapsed 基线与 F 的执行载体。

### B — current safe row-diff

现有实验 `type_row_diff_enabled=True`;debug A==B 关闭(非 runtime 默认),但保留:

```text
old full raw read
old JSON decode + canonical row_hash sanity
new materialize/hash
Python diff
逐 PK delete + ON CONFLICT upsert
manifest + commit
```

B 必须继续逐位等价,但本 probe 不重新证明 WALL-1f 全部正确性;复用 WALL-1f 考卷作为前置门。

### C1 — full-safe plan-only

执行 B 从 connect 到完整 diff plan 的全部工作,包括:

```text
old full rows fetch
old JSON decode
old canonical row_hash recompute + stored-hash sanity
new materialize + canonical row_hash
old/new maps + diff plan
manifest delta plan(内存计算)
```

**不执行任何 persistent SQL mutation、manifest/meta write 或 commit mutation**;transaction rollback/close。
输出 planned skip/upsert/insert/delete 必须与 B actual 逐位一致。

C1 测“完整安全 row-diff 的 read/Python/planner 下限”。

### C2 — PK + stored-row_hash plan-only lower bound

只读:

```text
old PK + stored row_hash
new PK + canonical row_hash
diff plan
```

不读 old full content、不 JSON decode、不重算 old canonical hash、不写 SQL。

**C2 是不安全理论下限,永不得作为正刀方案或安全证明。**
**C2 只允许估算 old full-row fetch/decode/hash sanity 税;不得参与正刀路由中的安全可行性判断。**

```text
C1 - C2 = old content fetch/decode/canonical sanity 税(近似)
```

若 C1/C2 diff plan 计数不一致,说明 stored row_hash 污染或口径不对;probe 必红,不得继续性能裁决。

### E — TEMP staging + SQL set-based merge

最高价值 SQL shape 候选,但须在 C1 显示 planner 税可接受后才解释其路线价值。

将 new target rows 批量装入三张 TEMP target tables(含 PK、全部字段、row_hash),由 SQLite 做:

```sql
DELETE old keys absent from temp_new;
UPDATE same PK WHERE old.row_hash != temp_new.row_hash;
INSERT new keys absent from old;
```

要求:

- TEMP tables 有明确 PK/index,装载用 executemany。
- mutation 使用 set-based SQL,不得回到 per-row conflict loop。
- 输出实际 delete/update/insert counts。
- manifest 可在 probe 内按已知 diff counts/key sets演算,但不改主库默认路径。

**E 仅为 SQL write-shape diagnostic arm,不自动获得正刀安全资格。**
E 可不把 old full rows搬回 Python,因此本臂 elapsed 不能证明 write-time old canonical sanity 已解决。
**E 的 final equivalence 只证明 SQL set-based merge 的最终行集正确;
不证明 write-time old-row integrity sanity 已解决。**
若 E 获胜,后续正刀 spec 必重新设计完整性:

```text
cold-load integrity 继续必抓;
dirty-scope write-time sanity 是 full/debug/lab、SQL 可实现机制还是其他 fail-closed 边界,
需另行预注册,不得由 E probe 偷渡裁决。
```

### D1 — direct UPDATE by PK

复用 B/C1 生成的安全 diff plan:

```text
delete keys -> DELETE by PK
changed same-PK -> UPDATE ... WHERE PK=?
insert keys -> plain INSERT
```

绕开 `ON CONFLICT` conflict path。与 B 的差值近似衡量 conflict-path 税。

### D2 — changed same-PK DELETE + INSERT

复用同一安全 diff plan:

```text
delete keys + changed keys -> DELETE by PK
insert keys + changed keys -> plain INSERT
```

用于判断 SQLite 是否更偏好顺序删插。D2 会造成 changed row 的 index 双写,必须单独报告
physical mutation count,不得只用 logical upsert=1 掩盖。

D1/D2 分开,否则 conflict check、UPDATE/index maintenance、delete+insert 双写会混账。

### F — surface rewrite segmented timing

不是独立结果路径,是 A 的强制拆账:

```text
scope TEMP build
old-key/manifest scan
set-based DELETE per table
new materialize/hash per table
INSERT OR REPLACE per table
manifest compute/write
commit
```

用于解释为什么 A 虽多写却可能更快。

### Index clone diagnostic

仅在临时 DB clone 对照:

```text
normal secondary indexes
vs
without non-unique secondary indexes
```

保留:

```text
PRIMARY KEY / UNIQUE constraints
row_hash
manifest
WAL + synchronous FULL
相同 mutation arm与目标 rows
```

只报告臂间 elapsed 差异,命名 `secondary_index_clone_effect`,不叫精确 index cost。
不得改主库索引,不得由 probe 直接建议删除索引;若差距大,另开查询侧+写侧联合 spec。

### Commit/connect/WAL PRAGMA diagnostic

所有主臂必须拆 `connect_s / pragma_wal_s / begin_s / commit_s / close_s`。

- connection/WAL PRAGMA 是 store 总固定成本,但 A/B 共同承担,不能自动解释 B-A。
- commit 一臂只做 profile,不得通过 `synchronous=OFF/NORMAL`、禁 WAL、延迟 durability 获胜。
- 允许在临时 clone 上用“同安全参数、不同 transaction grouping”诊断,但不得跨越 scheduler
  checkpoint 原子边界;任何跨-save 合并仅作理论账,不作可采用方案。

## Instrument 实现约束

- 新增 `weilan/lab/wall1g_sql_write_path_probe.py`,不修改 production 默认写入行为。
- 可通过 probe-only backend subclasses / context managers复用:
  `_read_type_row_diff_old`、`_build_type_row_diff_new`、`_type_row_diff_counts`、manifest helpers。
- 计时点尽量包住明确函数/SQL execute块;不得用“总时间减多个重叠 timer”制造负数或双计。
- 每个 segment 附:

```text
calls
rows_fetched / rows_decoded / hashes
planned mutations
executed SQL statements或executemany rows
elapsed
```

- sqlite trace callback可用于 statement count,不用于 elapsed 归因。
- `EXPLAIN QUERY PLAN` 可记录 A/E 关键 DELETE/UPDATE/INSERT SELECT 的索引使用,但不是性能胜利本身。

## 自证(强制,有牙)

1. **wrapper 零位移**:A/B 跑完 cold loads逐位一致;C1/C2不写,DB raw snapshot前后相同。
2. **plan 对账**:C1/C2 planned counts == B logical diff counts;E/D1/D2 final canonical rows == B target rows。
   E 此处只取得 final-set correctness,不取得 write-time old-row integrity 证明。
3. **计时守恒**:各臂 `segments + residual == total`(允许浮点误差),无负 segment、无重复归因。
4. **paired 同口径牙**:故意改一个非 arm 配置(provider/cache/active window/checksum mode)时,
   config fingerprint 必拒绝比较。
5. **C2 不安全标签牙**:报告 schema 必带 `safety="lower_bound_only"`;缺标签必红。
6. **E 非正刀标签牙**:必须带 `diagnostic_only=true` 与 write-time sanity 缺口;缺失必红。
7. **statement/row 非空**:每个 mutation 臂真正执行其申报 SQL shape;空跑不得计胜。
8. **index clone 隔离牙**:只允许移除列出的 non-unique secondary indexes;PK/manifest/WAL/synchronous
   任一变化必红。
9. **安全 PRAGMA 牙**:任何臂 `synchronous != FULL` 或非 WAL必红。
10. **坏路会失败**:篡改一个 timer、plan count、config fingerprint、E 安全标签,检查必须实际开火。

## 报告结构

```text
version / environment(SQLite version, PRAGMA, index list)
config_fingerprint
milestones / repeats / arm_order

arms:
  A_surface_rewrite
  B_safe_row_diff
  C1_full_safe_plan_only
  C2_stored_hash_lower_bound
  E_temp_set_merge
  D1_direct_update
  D2_delete_insert_changed
  index_clone variants

每臂:
  total_s / segments / residual
  structural counts
  SQL statement+row counts
  final equivalence / safety classification

comparisons:
  C1_vs_C2_sanity_tax
  B_minus_C1_sql_mutation_tax
  E_vs_A_vs_B
  D1_vs_B conflict_effect
  D2_vs_D1 delete_insert_effect
  secondary_index_clone_effect
  connect_commit_share

routing / caveats
```

只报告同机 ratio、排序、重复抖动与结构计数,不报绝对秒承诺。

## 出口路由(预注册)

```text
C1 已接近 B 大头 / C1-C2 大
  → Python old fetch/decode/hash/diff 是主犯;
    暂停 row-diff,或另开 safe planner设计;不急 SQL merge

C1 可接受,E 明显快于 A/B且超出抖动带
  → WALL-1g 正刀候选:TEMP staging + set-based merge
    (安全完整性另立硬约束,probe E 不自动转正)

D1 明显快于 B
  → ON CONFLICT path 是主犯;候选 direct UPDATE + INSERT split

D2 明显快于 D1/B
  → SQLite 偏好 delete+insert;另评估 physical double-write/index代价与安全性

secondary index clone 差距大
  → index maintenance 是主犯;另开 index/transaction write-path spec,
    必须联合证明查询侧不退

connect/PRAGMA/commit 占大头但各写形态接近
  → 固定 durability 路径是主墙;只研究同安全级 transaction grouping,
    不降 PRAGMA

logical rows省但所有安全 SQL shape均不快于 A
  → surface rewrite 保持默认;WALL-1f/1g存档收口;
    停止磨 SQLite,重排地形转 M6b / WALL-2d
```

“明显快”定义:paired repeats 的中位 ratio 优于对照,且差值超过该组重复抖动带;单趟只能标
`suggestive`,不能触发正刀。

## 通过线

A–F 主账、index clone、connect/commit 账齐;C1/C2 安全税可读;各臂 canonical final equivalence成立;
十项自证与坏牙全绿;paired 同口径;出口按预注册规则唯一路由。落
`memory_store/wall1g_sql_write_path_probe.json` + spec 摘要 + raw log。

## 红线(钉死)

不改 production 默认 `type_row_diff_enabled=False` · 不改任何器官/语义/type_id/relation/cluster ·
不删主库索引 · 不降 WAL/synchronous/constraint/manifest/row_hash · 不把 C2/E 当安全正刀 ·
不以 EXPLAIN/行数代替 elapsed · 不把单趟抖动当胜利 · 不顺手实现 WALL-1g 正刀。

## 范围(只此)

允许:

- 新增 `weilan/lab/wall1g_sql_write_path_probe.py`。
- probe-only backend subclasses、TEMP DB/schema、timer/trace/EXPLAIN helpers。
- 本 spec 交付记录;实测后 STATE/DECISIONS/logs/目录树。

禁止:

- 不改 `weilan/memory/storage_backend.py` production 行为(若纯 probe hook 必须先回本 spec修订说明)。
- 不入 `weilan/lab/run_all.py`。
- 不切主链、不改 PRAGMA 安全级、不改主库索引/事务边界。

## 不做 / 待拍

- E/D1/D2/index/transaction 任一正刀必须由 probe 数据另开 spec。
- safe planner、SQL-side integrity、写时抽样等完整性设计不在 probe 内裁定。
- probe 后是否继续 store,由出口决定;允许结论是“停止磨 store”。

## 交付记录(实现后补)

### 改动清单

### probe RESULT

### 变异输出

### 未决问题
