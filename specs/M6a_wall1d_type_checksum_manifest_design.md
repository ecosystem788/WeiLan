# M6a-WALL-1d 设计(type_store checksum 全量 → row_hash manifest 增量;只拆安全账本)

状态:**考前申报(2026-06-17;先于实现/运行,用户授权设计)**。
归属:WALL-1 存储家族第 4 刀(承 1a sqlite / 1b delta / 1b-2c·2d 外部化 / 1c occurrence reuse + dirty-surface delta)。
由 [POST-WALL-1C-GEOGRAPHY-1](M6a_post_wall1c_geography_watch_design.md) 路由(出口 A)而来:checksum 在 5k
反超 backend_write 成 store 内第一(@5k 314.6 > 286.7)、per-1k 斜率最陡(x6.77)、多点 superlinear。

## 性质(钉死)

```text
只拆 checksum 这一颗安全算盘 · 改"校验和怎么算", 不改"写入怎么发生" ·
入 run_all(等价/防篡改考卷) · 复用 1b-1.5 manifest 手法, 不重造 ·
非终局: 拆完不得宣布 store 墙结束, store 退位只能由复跑 POST-1C geography 裁决
```

## 立站理由:三层分离,先拆最安全的那颗算盘

POST-1C 把 store 拆成三层,各有出口、各有红线,**互不背锅、互不代偿**:

```text
checksum         = 安全账本层  → 本站 WALL-1d(manifest 增量化, 手法已验证, 风险最低)
backend_write    = 写入机制层  → WALL-1f(写入粒度, 有正确性风险, 待 1d 后复测再定)
高频标点簇 cluster_count = M6b 科学观测层 → 永不为存储优化而砍 (死刑线观测对象)
```

checksum 是三层里**风险最低**的一刀:它是派生量(校验和),增量化不碰任何行的写入语义;手法
[WALL-1b-1.5](M6a_wall1b15_checkpoint_cleanup_design.md) 已在 semantic/stream 验证(row_hash + keys_xor
manifest)。先拆它,把确定的、
安全的那半墙拿下,再由复测决定要不要动 write(WALL-1f)。

## 代码事实(已核,2026-06-17)

- type_store 现状(WALL-1c 后):三表 `types`/`occurrences`/`relations`;每次 recluster 末尾
  [`_save_type_store_full`](../weilan/memory/storage_backend.py:788) 与 `_save_type_store_delta` 都执行
  `INSERT OR REPLACE INTO type_meta VALUES('checksum', _canonical_checksum(全量 type+rel+occ payload))`
  ——**无论 full 还是 dirty delta, checksum 都全量重算**(O(全量行));`load_type_store` 读 'checksum' +
  全量重算比对(防篡改)。这是 @5k 314.6s 墙的根:O(全量)/recluster × N 次 = O(N²)。
- manifest 手法现成([`storage_backend.py:69`](../weilan/memory/storage_backend.py:69)-143):`_manifest_empty/
  _add/_remove`(row_count ± + `_xor_key` XOR 键 digest, O(1)/行)、`_write/_read/_maybe_read_manifest`
  (后者旧库无 manifest 时返回 None)、`_assert_manifest`(冷读比对 row_count + keys_xor)、各表 `row_hash`
  列 + `_*_row_hash` 行内容哈希(154-182)。semantic/stream 已用此替代全量 checksum。
- `_canonical_checksum`([:40](../weilan/memory/storage_backend.py:40))仍保留(退路 full 模式 / JSON 后端用)。

## 设计:type_store 三表 row_hash manifest, 按 dirty-surface 增量维护

```text
schema:    types/occurrences/relations 各加 row_hash 列; type_meta 存三表 per-table manifest
           {row_count, keys_xor}(承 _manifest_*)。
delta 写:  dirty-surface 重写时——删脏 surface 旧行逐行 _manifest_remove(键 digest XOR 出),
           插脏 surface 新行逐行 _manifest_add(XOR 入) + 写 row_hash 列。非脏 surface manifest 不碰。
           => checksum 维护从 O(全量行) 降到 O(脏行), 取代 _canonical_checksum 全量重算。
full/首次/fallback: 从全表重建三 manifest(O(全量) 一次, 可接受); dirty=None/异常/旧库无 manifest
           → fallback(重建 manifest 或保留 full-checksum 退路模式, 承 1b-1.5)。
load(两层强校验, 缺一不可):
  ① 内容层: 逐行读 row_hash 列 + 按行内容重算 expected 比对(承 semantic load storage_backend.py:1513,
     不符 → StorageIntegrityError) —— 内容完整性的【唯一】承担者。
  ② 集合层: 重建三表 manifest(row_count + keys_xor)比对 _assert_manifest —— 抓 insert / delete / 键替换。
  keys_xor 仅混 key_payload(键)的 digest、非内容, 【不得单独充内容完整性证明】; 内容只由 ① 承担。
  旧库无 manifest(_maybe_read → None)→ fallback 全量 checksum / 重建; 强度 == 旧全量, 不退。
  JSON 后端全量 checksum 不变。
```

## 硬约束(钉死)

- **逐位等价**:冷读 type_store(types + occ + rel + centroid)与 WALL-1c 全量 checksum 口径**完全一致**;
  resume 逐位;三库冷读一致。manifest 只换"校验怎么算",不动任何行的内容/顺序/写入。
- **防篡改不退(两层强校验, 缺一不可)**:① 逐行 row_hash 重算比对存储列(抓改字段内容)+ ② manifest
  row_count/keys_xor(抓增行 / 删行 / 键替换 / 等值替换);**keys_xor 仅键级, 内容完整性只由逐行 row_hash
  承担**;强度 ≥ 旧全量 checksum。考卷四牙:改字段→row_hash(①)、insert→row_count、delete→row_count、
  等值替换→keys_xor(②)。
- **缺依赖/旧库/异常 → fallback**(重建 manifest 或全量 checksum);**JSON 全量 checksum 不变**。
- **禁区**:不碰 `backend_write` 的 DELETE+INSERT 与 dirty 粒度;不碰 frame_text / online / recall /
  kernel / 簇数 / 语义 / records 排序 / centroid 口径 / type_id 规则。

## 三层红线(钉死,延伸自 POST-1C)

```text
WALL-1d 只动 checksum 层。backend_write 砍不砍是 WALL-1f 的事, 本站一行不碰。
WALL-1f(若来日开)砍 write 只能改写入机制(行级增量 / manifest), 绝不通过合并/裁剪/压低
  高频(标点)簇来减写入量 —— 那些簇是 M6b 高频层观测对象, 拿存储优化刀割科学信号 = 违宪。
三层不互相代偿: checksum 砍完不替 write 背锅, write 不替簇增长背锅。
```

## 非终局(钉死,写死防越界)

```text
WALL-1d 的成功标准只限于 checksum 复杂度下降 + 安全等价 + 防篡改不退。
不得以 WALL-1d 成功推导 store 已退位 —— store 退位只能由复跑 POST-1C geography 裁决。
强制收尾: WALL-1d 落地后复跑 post_wall1c_geography_watch(mini-geography, 加 1d-before 对照),
          由其四出口路由表裁决下一步, 本站不下 store 终局结论。
```

## 怎么测

1. **WALL-1d 考卷(入 run_all)** `wall1d_type_checksum_manifest_check`:承 `storage_delta_wall1b_check` 形态——
   - 逐位等价:同流 full-checksum vs manifest → type_store backend-load(types+occ+rel+centroid)逐位一致;
     受控 42 + Leipzig 子集;resume 冷读一致。
   - manifest 真增量:dirty recluster 的 manifest 维护操作数 ≪ 全量行数;非脏 surface manifest 不变。
   - 防篡改四牙(承 1b-1.5):改字段→row_hash、insert→row_count、delete→row_count、等值替换→keys_xor,
     各自 load 必 StorageIntegrityError。
   - fallback:旧库无 manifest / dirty=None / 异常 → 退全量 checksum 且冷读一致。
2. **mini-geography(诊断, 不入 run_all)**:复跑 `post_wall1c_geography_watch.py`(加 1d-before 对照),
   只看 checksum 是否大降、backend_write 是否成 store 新主头、store 是否退位。

## 复测裁决表(预写;WALL-1d 后复跑 POST-1C 探针据此路由)

```text
store 仍显著第一(store/次名 ≥ 1.5x) + backend_write superlinear
                                          → WALL-1f(type_store write 粒度; 非 WALL-1e)
store 退位(store 非第一, 或 store/次名 < 1.5x) + 最大剩余项 per-1k linear 且可行性可承受
                                          → 转 M6b
recall 浮首                                → WALL-2d(symbolic member bound; 不跳 ANN)
剩余最大 = 簇数 / 簇相关 superlinear:
  证据指向科学现象本身(高频层结构数持续线性/超线性增长)
                                          → M6b 信号, 观测死刑线, 不砍簇
  证据指向 occ-无关实现浪费(重复 centroid rebuild / 多余扫描 / 可缓存派生量)
                                          → WALL-3c 诊断, 只拆实现浪费, 不砍簇
kernel superlinear → PERF-1b; kernel linear 但 M6b 不可执行 → 可行性闸; audit 进 runtime → audit-light
```

阈值口径:`store/次名 ≥ 1.5x = 显著第一`、`< 1.5x = 退位`——**路由阈值, 非绝对性能承诺**(红线 #7,
只排票序 / 类)。

## 通过线

- **checksum 维护 O(全量行) → O(脏行)**,绝对值大降(砍 @5k 314.6 的大头);逐位等价 + 防篡改四牙全抓 +
  fallback 一致;考卷入 run_all(+1)。
- **不承诺 checksum 转 linear**:dirty-surface 整体重写下,脏行随高频 surface 累积仍增长,故 checksum
  manifest 与 backend_write **同阶同源**,很可能仍 superlinear(系数大降)。**根除 store superlinear 归
  WALL-1f**(让脏行不随累积),不在本站。perf demonstration = mini-geography 复跑显 checksum 相位大降。

## 范围(只此)

允许:`weilan/memory/storage_backend.py`(type_store 三表 row_hash 列 + per-table manifest 维护 + delta
增量 + load 校验 + fallback,复用 `_manifest_*`/`_xor_key`/`_*_row_hash`);`weilan/memory/store.py`(若分派
需要);新增 `weilan/lab/wall1d_type_checksum_manifest_check.py` 入 run_all。本 spec 交付记录;实测后
STATE/DECISIONS/logs。WALL-1d 落地后复跑(非改)`post_wall1c_geography_watch.py`。

禁止:不碰 backend_write / dirty 粒度 / frame_text / online / recall / kernel / 簇数 / 语义 /
records 排序 / centroid / type_id 规则;不把 mini-geography 另立新 spec(复跑现成探针);不报绝对秒承诺;
不以本站成功宣布 store 退位。

## 不做 / 待拍

- **WALL-1f(type_store write 粒度)**:backend_write 那半墙。有 WALL-1c 论证的 cluster-level 正确性风险
  (漏 type_id 重排 / 幽灵 relation),需新设计,可能先 probe 确认更细粒度保逐位等价;**砍 write 不砍高频簇**。
  WALL-1d + mini-geography 后由裁决表决定是否开。
- **WALL-1e(纯 Python 建账)**:pure_rebuild 5k 仅 19s,非墙,不开(命名已占用,write 刀不得复用此名)。
- 转 M6b / WALL-2d / WALL-3c 均按复测裁决表,数据说话。

## 交付记录(实现后补)

### 改动清单

- `weilan/memory/storage_backend.py`:type_store 三表 `types`/`occurrences`/`relations` 各加 `row_hash` 列
  (`_ensure_column`,旧库 ALTER)+ type_meta 存 per-table manifest(row_count + keys_xor)。新增
  `_type_*`/`_occ_*`/`_rel_*` 的 `row_hash`(整行内容)与 `key_payload`(主键)函数,复用 1b-1.5 的
  `_manifest_*`/`_xor_key`/`_assert_manifest`/`_maybe_read_manifest`。
  - full save:逐行写 row_hash + 重建三 manifest + `_write_manifest`;`full_checksum_per_checkpoint`
    控全量 checksum 退路(默认 manifest 模式则 `DELETE 'checksum'`)。
  - delta save:`_read_manifest` 三表;新增 `dirty_old_relations` 临时表;删旧前逐旧 pk
    `_manifest_remove`,插新行写 row_hash + `_manifest_add`;**manifest 模式跳过 O(全量) payload 构造与
    checksum**(这是砍墙处);缺 manifest(旧库)`_read_manifest` 抛 `_DeltaUnavailable` → fallback full 重建。
  - load:两层强校验——① 逐行重算 row_hash 比对存储列(内容);② 重建三 manifest 比对 `_assert_manifest`
    (集合);旧库无 manifest → 降级走 'checksum'(不读 row_hash 列)。'checksum' 若在(退路模式)仍比对。
- 新增 `weilan/lab/wall1d_type_checksum_manifest_check.py` 入 run_all PERF 层:逐位等价(full-path vs
  delta-path,验 delta 增量 manifest == full 重建)+ resume + fallback(旧库无 manifest → full 重建)+
  四牙(field_tamper→row_hash① / ghost_insert·row_delete→row_count② / key_swap→keys_xor②,各隔离一层)。
- 连带适配 `weilan/lab/wall1c_type_store_delta_check.py` 的 tamper 牙:新 schema 6/7 列(ghost/stale INSERT
  补 row_hash);`checksum` 牙(改全量 checksum)→ `field_tamper`(manifest 模式无全量 checksum,改内容由
  row_hash ① 抓)。逐位等价/reuse 主体不动。
- WALL-1d 落地后复跑(非改)`post_wall1c_geography_watch.py` 作 mini-geography(下节)。

### run_all 尾部

`python -m weilan.lab.run_all --all --jobs 4` → **34/34 PASS**(28 fast + 6 perf,431.7s)。

### 变异输出

- `wall1d` 考卷:逐位等价(full-path vs delta-path,验 delta 增量 manifest == full 重建)+ resume +
  fallback(旧库无 manifest → full 重建,mode=fallback_full)PASS;四牙各隔离一层全开火——
  `field_tamper`→row_hash①、`ghost_insert`(带正确 row_hash)→row_count②、`row_delete`→row_count②、
  `key_swap`(删+插换键)→keys_xor②。
- `wall1c` 适配后七牙全绿(含 `field_tamper` 替 `checksum`);逐位等价/reuse 主体不退。
- perf demonstration(mini-geography 复跑,WALL-1 配置,measure-only):
  - **@2k checksum 48.6→32.5(降 33%);@5k checksum 314.6→184.6(降 41%,省 130s)**。
  - checksum 退位:@5k store 内 `backend_write 301 > checksum 185 > frame_text 117`(WALL-1c 后曾是
    checksum 314 居首)。store @5k 约 633→503(降约 130)、仍第一(store/recall ~3.5x)。
  - **checksum 仍 superlinear**(O 脏行,系数降):高频 surface 几乎每 recluster 都脏,脏行 ≈ 高频全量,
    manifest 省的是非脏低频 surface 那部分 —— 故 33–41% 而非 90%,与 spec 通过线"不承诺转 linear"一致。

### 未决问题

- **store 主头转 backend_write → WALL-1f 立案**:WALL-1d 砍 checksum 后,@5k `backend_write 301` 成 store
  内单一主头(superlinear),store 仍跑赢全场。下一刀 WALL-1f(type_store write 粒度),按既定红线:只改写入
  机制、不砍高频(标点)簇(M6b 观测对象);更细 delta 有 WALL-1c 论证的 cluster-level 正确性风险,需新设计
  (可能先 probe 确认更细粒度保逐位等价)。
- **本站任务已闭环**:checksum 这颗安全算盘已增量化并退位(从 store 内并列双头/居首 → 第二),降幅受限是
  结构性的(高频脏行 ≈ 高频全量),非实现缺陷;不在 1d 扩刀追 write。
- **未达 M6b 进入条件**:store 仍显著第一(store/recall ~3.5x ≥ 1.5x),按复测裁决表 → WALL-1f,不转 M6b。
- stats 的 `meta_upserts`/`row_writes` 未计入 manifest 的常数 3 写/save(诊断辅助数,不影响秒数与裁决)。
