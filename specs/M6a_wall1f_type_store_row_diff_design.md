# M6a-WALL-1f 设计(type_store 三表 row-level diff;实验 seam,未切主链)

状态:**实验实现完成、性能闸未过、未切主链(2026-06-18;用户授权设计+实现)**。
归属:WALL-1 存储家族写入层第 5 刀(1a SQLite / 1b delta / 1c occurrence reuse +
dirty-surface / 1d checksum manifest / 1f row-level write)。
由 [WALL-1f probe](M6a_wall1f_write_amplification_probe_design.md) 出口裁决而来:
@2k 整 surface 当前写量 481362 rows,三表 row-level potential 144512,潜在减写 69.98%;
occ-only 只减总量 33.72%、只覆盖 full savings 48.19%,不足以先行。

**本刀只把“脏 surface 全删全插”换成“最终目标行集逐行核对后只写差异”;不判断哪个簇变了,
不改变任何最终行、type_id、relation endpoint 或语义。**

## 性质(钉死)

```text
候选正刀 · SQLite type_store 三表 row-level diff · JSON / full-save 不变 ·
按主键 + canonical row_hash 做 skip/upsert/insert/delete ·
三表 mutation + 三 manifest 同一 transaction 原子提交 ·
旧 surface rewrite 保留 seam 作 A/B 对照与显式退路 ·
入 run_all(perf) · 正确性闸与 elapsed-time 闸缺一不可
```

## 立刀证据

WALL-1d 后 @5k store 内 `backend_write 301s` 成单一主头且 superlinear。WALL-1f probe 直接读
SQLite raw rows、重算 old/new canonical row_hash,已证明 row-level 最终行集 diff 在真实 recluster 数据上
逐 surface `A(new)==B(old 应用 diff)`:

```text
@2k                         current surface rewrite    row-level potential    reduction
types                              140294                    44637              68.18%
occurrences                        170534                     8212              95.18%
relations                          170534                    91663              46.25%
three tables                       481362                   144512              69.98%

type_id identity churn 9.36% · relation churn 70.49% · occurrence stability 100%
```

relation churn 高不是改做 cluster-level delta 的理由:row-level diff 不推断“哪个簇没变”,只比较最终主键和
整行 hash。type_id 重排、relation endpoint 漂移自然表现为 delete/insert/upsert,由集合差分承受。

## 代码现状与改造点

当前 `_save_type_store_delta`:

1. 由 dirty surfaces 构 `dirty_old_types/occurrences/relations` 临时集合;
2. 三表旧行全部 manifest remove + DELETE;
3. 三表新行全部 INSERT + manifest add;
4. 写三个 manifest 后 commit。

改造后:

1. dirty surface 仍是**候选边界**,不降为 dirty cluster;
2. 在同一 SQLite connection/transaction 内读 old raw rows并构 new canonical rows;
3. 三表分别按 primary key + canonical row_hash outer diff;
4. skip 不发 SQL、不碰 manifest;只执行 upsert/insert/delete;
5. 写三个增量 manifest并与 row mutation 一次 commit。

`save_type_store` 的参数、scheduler dirty surface 规则、recluster 周期均不变。

## 目标行模型(唯一真相)

目标不是变化事件,而是本轮 save 参数给出的最终行集:

```text
new_types(surface) = records where record.surface == surface
new_occ(surface)   = occurrences_by_surface[surface]
new_type_ids       = primary keys of new_types(surface)
new_rel(surface)   = relations where target_object_id ∈ new_type_ids
```

old 必须直接读 SQLite raw rows,不走 `load_type_store()`:

```text
old_types(surface) = SELECT ... FROM types WHERE surface=?
old_occ(surface)   = SELECT ... FROM occurrences WHERE surface=?
old_type_ids       = primary keys of old_types(surface)
old_rel(surface)   = SELECT ... FROM relations
                     WHERE target_object_id ∈ old_type_ids
```

**old/new relation scope 必须分别用 old/new type_id set 构造,禁止复用一侧集合、混合集合、只按 source、
字符串包含 surface 或 relation_id 前缀取 scope。** 跨多个 dirty surfaces 时先分别构各 surface 集,
最终可并成去重后的 old/new relation maps执行一次表级 diff。

## canonical row 与 diff

复用 WALL-1d:

```text
types       PK=type_id        hash=_type_row_hash(...)
occurrences PK=occurrence_ref hash=_occ_row_hash(...)
relations   PK=relation_id    hash=_rel_row_hash(...)
```

old row 读取 stored `row_hash` 与全部 canonical 必要字段,立即重算:

```text
stored_hash != canonical(old fields) -> StorageIntegrityError,停止,不得 fallback 覆盖
```

new row 永远现算 canonical hash。每表:

```text
same PK + same hash      -> skip   (0 SQL row mutation)
same PK + different hash -> upsert (1 logical row mutation)
new PK                    -> insert (1)
old PK absent in new      -> delete (1)
```

实现可用 `INSERT ... ON CONFLICT(PK) DO UPDATE SET ...`,不得用会隐式 delete+insert 的
`INSERT OR REPLACE` 冒充一次 upsert 写量。批量 `executemany` 按排序后的 PK 执行,保证确定性。

## manifest 原子维护

manifest 仍是 `{row_count, keys_xor}` 的键集合账本,内容完整性仍由逐行 row_hash 承担。

```text
skip:    manifest 不动
upsert:  _manifest_remove(old key) + _manifest_add(new key)
         (同 key 时 count/xor 净不变,但操作语义显式完整)
insert:  _manifest_add(new key)
delete:  _manifest_remove(old key)
```

**same-PK upsert 时 manifest 不承担内容证明**:同 key 的 remove+add 对 row_count/keys_xor 净效应为零;
新内容完整性只由新 canonical `row_hash` 写入及冷读逐行重算承担,不得把 manifest 不变解释为内容未变。

以下必须位于**同一 transaction**:

```text
BEGIN IMMEDIATE
  read old rows + stored row_hash sanity
  read three stored manifests
  execute three-table delete/upsert/insert
  write three manifests
  optional full-checksum retreat mode accounting
COMMIT
```

任一 mutation / manifest / meta 写失败必须 rollback,不得留下“行已变、manifest 未变”或反向半套状态。

## fallback 与 seam

- 保留现有整 surface rewrite 为 `_save_type_store_surface_rewrite`(命名可按实现整理),通过
  `type_row_diff_enabled=False` seam 显式启用,用于 A/B、回滚和 full-checksum 退路测试。
- 通过结构闸与秒数闸后,默认 `SqliteBackend(delta_enabled=True)` 才启用 row-level diff;
  **本次实测秒数闸失败,当前默认保持 `type_row_diff_enabled=False` surface rewrite**。
- 缺表、旧库无 manifest等**能力缺失**可抛 `_DeltaUnavailable` 并 fallback full rebuild。
- canonical row_hash mismatch、partial manifest、negative manifest、SQL constraint、A≠B 等
  **完整性/实现错误不得 fallback full 覆盖**,必须 rollback 并向上抛。
- fallback 只处理能力缺失;凡一致性可疑、账本不完整、canonical sanity 失败均 **fail-closed**,
  不得借 full rewrite 自愈或洗掉现场。
- JSON backend、`delta_enabled=False` full save、首次建库保持现状。

## stats 与可观测口径

`last_write_stats["type"]` / `write_history` 增加每表:

```text
old_rows / new_rows / skip / upsert / insert / delete
current_dirty_surface_write_rows = old_rows + new_rows
row_level_actual_write_rows = upsert + insert + delete
write_reduction_ratio = (current - actual) / current
```

保留兼容字段:

```text
type_upserts / relation_upserts / occurrence_upserts
type_deletes / relation_deletes / occurrence_deletes
row_writes = actual three-table mutations + meta_upserts
```

兼容字段必须反映**真实执行**而非 new row 总数。manifest 三次 meta upsert 的常数项单列,不混进三表
reduction 分母。probe 的 `potential` 在正刀后变为 `actual`,两者应逐位相等。

## 自证与考卷(入 run_all perf)

新增 `weilan/lab/wall1f_type_store_row_diff_check.py`,至少覆盖:

1. **逐位等价**:同流同种子 row-diff 主链 vs surface-rewrite seam,三库 backend-load
   (types/occ/relations/centroid + semantic + stream)逐位一致;受控 42 + Leipzig 子集。
2. **resume 等价**:中途冷启后继续,最终三库逐位一致。
3. **A==B 灵魂牙**:真实 recluster 每次 old 应用执行 diff 后等于 new canonical 目标集。
4. **真 skip 牙**:对不变 occurrence 安装 `BEFORE UPDATE/DELETE` abort trigger;row-diff 必须仍成功,
   surface rewrite seam 必须被 trigger 咬红,证明 skip 真未发 SQL。
5. **type_id 重排牙**:构造 surface 内排序/身份变化,旧 type 与旧 relation 无残留、新 endpoint 全闭合。
6. **relation 双 scope 牙**:构造 source 不能可靠识别 surface、但 target 属 old/new type_id 的 relation;
   混用 old/new set 或 source-only 必红。
7. **stored row_hash 污染牙**:脏 scope 内旧行字段/hash 不一致 -> `StorageIntegrityError`;数据库原样,
   禁止 fallback full 洗掉证据。
8. **transaction rollback 牙**:在 rows 已 mutation、manifest 尚未写时注入失败;rollback 后 raw rows、
   manifests、cold load 全与前态一致。
9. **manifest 三牙不退**:insert/delete/key-swap 的 row_count/keys_xor 仍由 cold load 抓;
   field tamper 仍由 row_hash 抓。
10. **fallback**:首次/legacy 缺 manifest走 full rebuild且结果等价;partial manifest 拒绝,不 fallback。
11. **非脏隔离**:非 dirty surface 的 raw rows 与 row_hash 前后逐位相同。
12. **确定性**:同流两趟 diff counts、mutation 顺序 fingerprint、最终 stores逐位一致。

考卷必须证明会失败:至少显式运行 bad scope、污染 hash、skip 被写、transaction 半提交四颗反例。

**A==B 属于考卷/debug 牙,不默认进入 production runtime 热路径**。runtime 依靠同一套 canonical diff
构造、事务原子性与冷读完整性校验;仅 debug/test seam 可开启逐 save 的完整 A==B 重演。

## 性能验收(结构闸 + 秒数闸)

### 结构闸

- @2k 同配置 `row_level_actual_write_rows == probe row_level_potential_write_rows`(允许因代码演进报告新实测,
  但定义必须一致)。
- 相对 surface-rewrite seam 三表 mutation reduction **至少 50%**,否则 probe 预测未兑现,不切主链。
- occurrence skip ratio 保持高且非空;types/relations 账均非空,禁止只优化 occurrence 冒充三表落地。

### 秒数闸

- 同机、同流、同 provider cache 状态做 row-diff vs surface-rewrite paired A/B;只报告 ratio/排序与抖动,
  不报绝对秒承诺。
- paired A/B 只切换 `type_row_diff_enabled`;语料、种子、provider/cache 状态、active window、
  recurrence externalization、recluster 周期、checksum 模式及其余 scheduler/backend 配置必须同口径。
- `type_store_backend_write_s` 必须明确低于 surface-rewrite seam且超出当次重复测量抖动带。
- 切主链后复跑 `post_wall1c_geography_watch --measure-only --milestones 1000,2000`
  (机器允许再补 5k),重排 store 内部与全场地形。
- 若结构减写达标但 backend-write 秒数不降:row-level 正确性可以保留为实验结果,**默认主链不切或回 seam**,
  转 SQL batch / transaction / index probe;不得用行数替秒数宣布 WALL-1f 完成。

## 通过线

逐位等价 + resume + A==B;十二项考卷全绿且四颗坏路真红;三表 row-level actual 与 probe potential 对齐;
mutation reduction ≥50%;paired A/B backend-write 明确下降;mini-geography 重排完成;全 `run_all --all`
通过。满足后才裁定 WALL-1f 正刀完成。

## 红线(钉死)

不改 type_id 规则 / records 排序 / centroid / relation endpoint 语义 · 不改 dirty surface 产生规则 /
RECLUSTER_INTERVAL / recall 新鲜度 · 不砍、合并、压低高频簇(M6b 观测对象) · 不降冷读完整性 ·
不以 fallback 覆盖 corruption · 不把 upsert 写成 REPLACE 的隐式双写 · 不把结构行数冒充 elapsed-time ·
不顺手改 checksum/recall/online/kernel。

## 范围(只此)

允许:

- `weilan/memory/storage_backend.py`:type delta row diff、surface-rewrite seam、manifest 原子维护、
  stats/fallback 分类。
- 新增 `weilan/lab/wall1f_type_store_row_diff_check.py`,加入 `weilan/lab/run_all.py` perf tier。
- 必要时复用/扩展 `wall1f_write_amplification_probe.py` 只用于 actual-vs-potential 对账。
- 实现后本 spec 交付记录、STATE/DECISIONS/logs、自动目录树。

禁止:其他器官、语义算法、语料、type_id、簇形成、relation schema、JSON 行为。

## 不做 / 后续路由

- 行数降而秒数不降 -> `WALL-1g SQL batch/transaction/index probe`(名称实现时再申报),不继续磨 row diff。
- WALL-1f 成功后仍须由新 geography 决定转 M6b、WALL-2d 或其他真实主墙;不得预判 store 已退位。
- manifest 内容哈希升级、稳定 type_id、relation schema 改造均不属本刀。

## 交付记录(实现后补)

**实现结果**:row-level diff 正确性全绿(逐位一致 + 八变异牙),结构减写 70.0% 达标;
但 elapsed-time 闸失败(type save 反慢 28%)。因此**本次不切主链**,`type_row_diff_enabled`
默认保持 `False`,现有 surface rewrite 主链不动。**WALL-1f 不裁定完成**,下一站转 WALL-1g
SQL batch / transaction / index probe,不以行数替秒数宣胜。

### 改动清单

- `weilan/memory/storage_backend.py`:
  - `SqliteBackend` 增 `type_row_diff_enabled` / `type_row_diff_debug_equivalence` seam;默认因秒数闸失败保持
    `False`。现有整 surface delta 保留为 `_save_type_store_surface_rewrite`;实验路径为
    `_save_type_store_row_diff`。
  - row-diff 在 `BEGIN IMMEDIATE` 内直接读 dirty surface raw type/occ rows,old relation 只按 old
    type_id set、new relation 只按 new type_id set;逐旧行 canonical 重算 stored row_hash。
  - 三表主键+row_hash diff;skip 不发 SQL;upsert 使用 `ON CONFLICT DO UPDATE` 非 REPLACE;
    mutation + 三 manifest + meta 单 transaction。same-PK manifest 净不变,内容只由 row_hash 证明。
  - fallback 从 catch-all 收窄为仅 `_DeltaUnavailable`;partial manifest / row_hash mismatch / SQL /
    debug A==B 等均 rollback + fail-closed。
  - stats 增三表 old/new/skip/upsert/insert/delete/current/actual/reduction + mutation fingerprint;
    保留既有兼容字段。
- 新增 `weilan/lab/wall1f_type_store_row_diff_check.py` 入 perf tier:row-diff vs rewrite 逐位、resume、
  debug A==B、真 skip trigger、type_id 重排、relation 双 scope 坏牙、hash 污染 fail-closed、
  late-failure rollback、legacy fallback/partial manifest、非脏隔离、确定性。
- `weilan/lab/run_all.py`:perf tier +1。

### run_all 尾部

`python -m weilan.lab.run_all --all --jobs 4` → **35/35 PASS**
(28 fast + 7 perf,474.1s)。新增 WALL-1f 考卷 66.3s;既有 wall1c/wall1d 同网全绿。

### 结构与性能 RESULT

- 受控+Leipzig 小流考卷:row-diff 与 surface rewrite 三库逐位一致;结构 rows `952→618`(减 35.1%),
  小流固定开销下 type-save ratio 约 1.4–1.6(只作牙,不作规模裁决)。
- 正式 2k paired A/B(同流、同 provider/cache、同 scheduler/backend 配置,**只切
  `type_row_diff_enabled`**):

  ```text
                         surface rewrite      row diff
  type row mutations          481402            144315
  current surface rows            -             481165
  structural reduction            -              70.00%
  type save seconds             83.13             106.51
  elapsed ratio                    1.00              1.28
  ```

- 结构闸兑现:actual `144315` 与 probe potential `144512` 同量且差异仅 0.14%(运行细节/终帧口径);
  mutation reduction 70.0% ≥ 50%,三表均实际参与。
- **秒数闸失败**:row-diff 虽少写 70%,但 raw-row 读取、JSON decode、canonical hash 与逐行 SQL
  固定/计算开销使 type save 反慢约 28%。按预注册出口:**不切主链,默认留 surface rewrite;
  转 SQL batch / transaction / index probe**。不复跑 post-wall1c geography,因为候选未获切主资格。

### 变异输出

- 真 skip:不变 occurrence 安装 UPDATE/DELETE abort trigger,row-diff 通过、surface rewrite 被咬红。
- relation 双 scope:external source + target type_id 重排,正确路径清旧换新;故意丢 old target scope 时
  debug A==B 必红。
- stored row_hash 污染:dirty save 抛 `StorageIntegrityError`,raw DB 原样,无 fallback 洗证据。
- transaction late failure:rows/meta 已执行但 commit 前注错,rollback 后三表+manifest逐位等前态且冷读绿。
- legacy 全缺 manifest + checksum 可 fallback full;partial manifest 必 fail-closed。

### 未决问题

- 下一站应单独申报 SQL write-path probe,定位 row-diff 反慢来自:
  raw canonical sanity、Python/JSON materialization、per-row executemany、index maintenance、transaction
  固定开销中的哪一层。不得在 WALL-1f 内继续试刀。
- row-diff 代码与考卷作为实验 seam 保留,默认关闭;未来 SQL probe 若能越过秒数闸可复用,但再次切主链前
  必须重跑 paired 2k + mini-geography。
