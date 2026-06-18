# M6a-WALL-1f-PROBE 设计(type_store row-level write amplification probe;只测不改)

状态:**考前申报(2026-06-17;先于实现/运行,用户授权设计)**。
归属:WALL-1 存储家族写入层诊断站。由 [WALL-1d](M6a_wall1d_type_checksum_manifest_design.md) 收尾的
mini-geography 路由而来:checksum 退位后 `backend_write`(301@5k,superlinear)成 store 内单一主头。
**给齿轮箱插内窥镜——先看哪颗齿真磨损,再决定拆哪颗;先 probe 量化 row-level diff 收益 + 验正确性可行,
不直接开 WALL-1f 正刀。**

## 性质(钉死)

```text
只测不改 · 不入 run_all · wrap save_type_store 旁路算账 · 调原 save(整 surface 重写)、不切主链 ·
复用 WALL-1d row_hash + POST-1C instrument 框架 · 写量是结构计数, 不报绝对秒(红线 #7)
```

## 立站理由:浪费在"重写不变旧行",但收益与正确性都要先量

- WALL-1d 后 `backend_write`(301@5k,superlinear)是 store 内单一主头。dirty-surface delta 每 recluster
  整 surface DELETE+INSERT,**包括大量不变的旧行**——尤其旧 occurrence(历史帧快照,内容不变,WALL-1c
  主刀 B 已证可复用)。
- 解法候选 = **row-level diff**:按主键 + canonical row_hash 比对新旧,只写差异、skip 不变行。
- **它是 row-level 非 cluster-level**:不靠"判断哪个簇变了"(cluster-level 的脆弱点——type_id 重排时
  "看似没变"的簇会换身份、relation endpoint 跟着漂),而是比对"最终该有哪些行"——集合运算、非语义判断,
  正确性稳一档(户口本逐行核对 vs 推理谁搬家)。
- 但:① 收益取决于三表 churn(occ 大省 / types·rel 看 type_id 重排频率);② **行数省 ≠ 秒数省**
  (SQLite commit/事务/index 固定开销)。两者都要先量 → probe-first。

## 代码事实(已核)

- `_save_type_store_delta`(storage_backend.py):整脏 surface DELETE+INSERT type/occ/rel,含不变旧行。
- WALL-1d 已为三表每行写 `row_hash` 列 + canonical 函数 `_type/_occ/_rel_row_hash` 与 `_*_key_payload`(复用)。
- instance_of relation:source=occ_ref(`occ:s{i}:{surface}`)、target=type_id(`online:{surface}:{idx}`);
  两端都系于 surface,但 **type_id 重排时 target 漂** → relation scope 以 target type_id 集合为准最稳(钉子②)。

## 核心:wrap save, 旁路 diff + 等价演算

```text
wrap save_type_store: 进入那刻磁盘=上轮 old, 参数 (records,relations,occ_by_surface,dirty)=本轮 new
  (new 是现有 recluster 的最终目标行集 —— 天然满足"基于目标行集, 非变化事件")
每脏 surface:
  old = 直接读 SQLite 表中该 surface 的 type/occ/rel raw rows(主键 + row_hash + canonical 重算必要字段);
        不走 load_type_store()(避免完整校验/聚合重建混入 probe 旧行读取口径)
  new = 参数该 surface 行, 用 WALL-1d canonical 函数【现算】 row_hash
  diff = outer join by 主键:
    同 key 同 hash → skip | 同 key 异 hash → upsert | 新 key → insert | 旧 key 消失 → delete
  A = new canonical 行集;  B = old 行集应用 diff;  牙: A == B 逐 surface
调原 save_type_store(整 surface 重写) —— 主链一字不动, probe 只旁路算账
```

## 怎么测(六组账)

```text
1. 分表写量: types/occ/relations 各 old_rows/new_rows/skip/upsert/insert/delete +
   current_dirty_surface_write_rows / row_level_potential_write_rows / write_reduction_ratio / skip_ratio_by_table
   其中 current_dirty_surface_write_rows = old_rows_deleted_by_surface_rewrite +
   new_rows_inserted_by_surface_rewrite;row_level_potential_write_rows = upsert + insert + delete;skip 不计潜在写量。
2. 高频 surface 排名(标点 ，？" 。 单列): old/new_rows / skip_ratio / type_id_churn_ratio / relation_churn_ratio
   —— 确认压力源, 不为优化砍标点簇(M6b 观测对象)
3. churn: type_id_churn(重排频率) / relation_churn / occ_stability(旧 occ skip 率)
4. occ_only_potential_reduction vs full_three_table_potential_reduction(钉子③: occ-only 先行依据)
5. 写量 × 秒数交叉: 行数 reduction 与 mini-geography backend_write 秒数对照
   —— 行数省且秒数降 → row-level 真值; 行数省但秒数不降 → 瓶颈在 commit/txn/index
6. 出口路由(下表)
```

## 三颗钉子(钉死)

```text
① row_hash 防污染: 读存储 row_hash 列只用于统计 diff 成本; 等价牙/sanity 必须用 canonical 函数
   【重算】 old/new 行的 row_hash, 确认存储 row_hash 与内容一致 —— 不把污染的旧 hash 当真理。
② relations scope = 端点 type_id 集合(对 type_id 重排最稳):
   old_rel_scope(surface) = relations where target type_id ∈ 该 surface 的【旧】 type_id 集
   new_rel_scope(surface) = relations where target type_id ∈ 该 surface 的【新】 type_id 集
   实现必须分别构造 old/new type_id set,禁止拿一侧集合复用到另一侧或混合集合。
   对偶牙: 故意错 scope(只按 source / 字符串含 surface) → A≠B 必红。
③ occ-only 先行硬条件: 输出 occ_only vs three-table potential reduction; 若 occ-only 已吃掉大部分收益,
   优先 occ-only 正刀(不碰 type_id/relation 漂移, WALL-1f 最低风险), types/relations 仍 surface rewrite,
   且其冷读三库逐位一致的理论路径须清晰(occ row-level 不改 type_id/rel)。
```

## 自证(强制, 有牙)

- **确定性**: 同流同种子, 六组计数逐位一致。
- **包装零位移**: probe wrap 调原 save, 三库 backend-load 与无 probe 逐位一致(只读旁算, 不改写入)。
- **A==B 等价牙(灵魂)**: 逐脏 surface, 用真实 recluster 数据, B(old 应用 diff)==A(new canonical)。
- **scope 对偶牙**: 错 relations scope → A≠B 必红(scope 正确性靠数据兜, 非人工审)。
- **row_hash 重算牙**: 存储 row_hash 与 canonical 重算不一致 → 必红(防旧 hash 污染当事实)。
- 写量非空 + reduction_ratio ∈ [0,1] 合理。

## 出口路由(probe 后裁决)

```text
occ skip 高 + types/rel churn 可接受  → WALL-1f 正刀: 三表 row-level diff
occ skip 高 + types/rel churn 高      → WALL-1f 正刀: occ-only row-level 先行, types/rel 留 surface rewrite
行数省但秒数不降(瓶颈 commit/index)  → 转 SQL batch / transaction / index probe, 不急 row-level
row-level 潜在节省低                  → 暂停 WALL-1f, 不砍空气, 重看 M6b / WALL-2d
```

## 通过线

六组账出账;A==B 逐脏 surface 成立;scope 对偶牙 + row_hash 重算牙 + 确定性牙 + 零位移开火;occ-only vs
三表 reduction 量化;写量 × mini 秒数交叉出账;出口裁决有数据支撑。落 `memory_store/wall1f_write_amplification.json`
+ 摘要;raw 归 `logs/<当日>.md`。只排写量比例 / churn / 出口,不报绝对秒(红线 #7)。

## 红线(钉死)

不砍 / 合并高频簇(M6b 观测对象) · 不改 type_id 规则 / records 排序 / centroid 口径 / relation endpoint
语义 · 不切主链 / 不改 store 写入(probe 调原 save) · 不真执行 row-level delete/upsert · 不报绝对秒承诺 ·
不把 M6b 科学信号当垃圾成本。

## 范围(只此)

允许:新增 `weilan/lab/wall1f_write_amplification_probe.py`(只读 wrap + 旁路 diff / 等价演算,复用 WALL-1d
row_hash + POST-1C instrument 框架 + measure-only / 增量落盘);本 spec 交付记录;实测后 STATE/DECISIONS/logs。
禁止:不入 run_all;不切主链;不改任何器官;不真写 row-level;不报绝对秒。

## 不做 / 待拍

- **WALL-1f 正刀**(三表 / occ-only row-level diff)按出口路由另开 spec。正刀注记(probe 不验,正刀 spec 写明):
  manifest 降 row-level(skip 不碰、upsert remove 旧+add 新同 key、insert/delete ±1);delete/upsert/manifest
  同一 transaction 原子;relations scope 严格按钉子②。
- 不改 type_id(承受重排,不为省 diff 而稳定 / 改写 type_id —— 结构身份系统不属 WALL-1f)。
- 转 M6b / WALL-2d / SQL probe 均按出口路由,数据说话。

## 交付记录(实现后补)

### 改动清单

- 新增 `weilan/lab/wall1f_write_amplification_probe.py`:以 `ProbeBackend` 包装 SQLite type save,
  save 前直接读 `store.db` 三表 raw rows,逐旧行 canonical 重算并核 stored `row_hash`;new 从本轮目标参数
  独立构造。old relation scope 严格用 old type_id set,new scope 严格用 new type_id set。
- 逐 surface / 逐表执行主键+canonical row_hash outer diff,`skip/upsert/insert/delete` 出账并做
  `B(old 应用 diff)==A(new)`;随后无条件调用原 `SqliteBackend.save_type_store`,不执行 row-level 写。
- 写量口径落死:`current = old delete + new insert`;`potential = upsert + insert + delete`;skip=0。
  输出三表账、高频 surface/标点单列、type_id/relation churn、occ stability、occ-only vs 三表、与
  `post_wall1c_geography.json` backend-write 秒数的结构交叉账及出口路由。落盘
  `memory_store/wall1f_write_amplification.json`,不入 `run_all`。

### probe RESULT

- smoke(100/200/300)全绿:包装三库零位移、同流计数逐位确定、A==B、scope 对偶牙、SQLite
  stored-row_hash 污染牙、非空/ratio 范围均通过。
- 正式 1k/2k:
  - current dirty-surface rows `119129 → 481362`;三表 row-level potential `25407 → 144512`,
    full reduction `78.67% → 69.98%`。
  - occurrence reduction `91.77% → 95.18%`,occ stability `1.0`;但 occ-only 总 reduction
    仅 `31.79% → 33.72%`,只覆盖 full savings `40.41% → 48.19%`。
  - types reduction `78.71% → 68.18%`,type_id churn `15.08% → 9.36%`;relations reduction
    `65.55% → 46.25%`,relation churn `51.56% → 70.49%`。
  - 高频压力仍由 `，/？/”/我/“/：` 等主导,只记账不砍簇。@2k `，` relation churn 0.867,
    但 type_id churn 0.045,说明主要是 relation 内容/端点行变化而非 identity 全面重排。
- 出口:**开 WALL-1f 正刀为三表 row-level diff**。occ-only 虽风险最低,但只吃不到一半总可省写量;
  types/relations 的剩余收益仍实质,且 type_id identity churn 已低。秒数只作既有 geography 排序/量级交叉,
  未实现替代写路径前不承诺 elapsed-time 降幅。

### run_all 尾部

`python -m weilan.lab.run_all --all --jobs 4` → **34/34 PASS**
(28 fast + 6 perf,517.2s)。本 probe 按设计不入 run_all;全门禁用于确认旁路诊断未改既有器官。

### 变异输出

- `scope_dual_tooth`:构造 source-only 会漏、target-type scope 可见的 relation;把错误 diff 应用于权威
  old row set 后 A≠B,坏 scope 被拒。
- `row_hash_recompute_tooth`:临时 SQLite occurrences 行写入污染 stored `row_hash`;raw-row reader
  canonical 重算后必红。
- 包装零位移:probe 与无 probe 同流三库 backend-load 逐位一致;确定性:两趟 meter fingerprint 逐位一致。

### 未决问题

- 正刀另开 spec:三表 row-level mutation 与三 manifest 同 transaction;skip 不碰;upsert 对 manifest
  先 remove 旧 key/add 新同 key;insert/delete ±1;relations 继续严格 old/new type_id 双集合。
- 本 probe 只证明结构写量可省约 70%,不证明 SQLite 秒数同比下降。正刀后须复跑 mini-geography;
  若行数下降而 backend-write 秒数不降,转 SQL batch/transaction/index 诊断。
