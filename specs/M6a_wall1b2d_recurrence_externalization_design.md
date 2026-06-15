# M6a-PERF-WALL-1b-2d 设计(recurrence_refs 外部化)

状态:**完成(2026-06-14;已实现并验收)**。
归属:WALL-1b-2 的**第四小步**。承
specs/M6a_wall1b_delta_stream_design.md 的 WALL-1b-2 节,接
specs/M6a_wall1b2c_active_window_design.md。

本站只做 recurrence_refs 的 RAM 外部化:runtime 不再全历史常驻
`self.recurrence_refs`;M3e distinct-source recurrence 通过 backend query-by-key /
lineage query 计算。**不改复现门语义,不改 type_store,不做 recall exact index。**

## 背景

1b-2c 已把 `texts` / `token_layers` 改为 sqlite-only active window,但
`recurrence_refs` 仍由 scheduler 全量常驻。1b-2a 探针已把 M3e / recurrence
归类为 store-mediated / on-demand:可按 content_key query,不应继续占用随历史线性
增长的 RAM。

现语义红线:

- `_recurrence_table()` 给 slot competition 的支持仍表示"过去强证据出现次数"。
- `distinct_source_count(record)` / `recall_eligible(record)` 仍以 lineage 的不同
  sentence_ref 计数,不得改为 win_count 或自我确认。
- 重放同一语料不得靠重复 checkpoint / 重复自身来源推开复现门。

## 目标

在 sqlite recurrence-externalized 模式下:

- scheduler 运行时不全量持有 `recurrence_refs`。
- 每帧候选所需 recurrence count 通过 backend query-by-key 得到。
- M3e distinct-source recurrence / recall eligibility 通过 semantic lineage query
  或 backend-loaded record lineage 计算,语义与当前 full-memory 路径逐位等价。
- 最终 semantic / type / stream 冷读对象与当前 full-memory sqlite 路径逐位等价。

## 实现工单(给 Codex;守 AGENTS.md:不设计判据 / 不定参数 / 不自行发挥)

### 范围(只此,不多做)

只外部化 recurrence_refs 的历史常驻。**不改**复现门语义,**不改** type_store,
**不做** recall exact index,**不切** sqlite 主链,**不动** role_rules / WIR /
kernel / online_type。

允许改动文件:

- `weilan/memory/storage_backend.py`
- `weilan/memory/store.py`
- `weilan/runtime/scheduler.py`
- 新增或扩展一个 lab check(建议 `weilan/lab/wall1b2d_recurrence_externalization_check.py`)
- `weilan/lab/run_all.py`(若新增 check,必须入网)
- `specs/M6a_wall1b2d_recurrence_externalization_design.md`(实现后追加交付记录)
- 实测完成后追加 `STATE.md`、`DECISIONS.md`、`logs/20260614.md`

### 改 StorageBackend / store 接缝

1. 增加 recurrence query-by-key:
   - `load_recurrence_refs(path, content_key)` → refs set。
   - `recurrence_count(path, content_key)` → len(refs)。
2. 增加 lineage distinct-source query:
   - `lineage_source_count(path, content_key)` 或等价接口,以 semantic lineage 的
     sentence_ref 去重计数。
   - 该接口必须与 `distinct_source_count(record)` 语义一致。
3. JSON backend 可用现有完整 load 实现兼容接口;SQLite backend 必须走 `recurrence`
   / `lineage` 表按 key 查询。
4. 不改变 `load_stream_state` / `load_store` 默认完整读语义;backend-level comparator
   仍需要完整对象比较。
5. query 路径必须保留 row_hash / manifest 防篡改:
   - 单行字段篡改由 row_hash 抓。
   - 增删/等量替换集合篡改由现有冷读 manifest 抓;若 query-by-key 不重算全表
     manifest,专项 check 必须证明最终冷读仍抓住。

### 改 FrameStreamScheduler

1. 增加 recurrence externalized 模式开关,默认关闭,默认行为逐位不变。
2. 该模式只在 sqlite backend 下启用;JSON backend 保持 full-memory 退路。
3. active 模式下:
   - 不把完整 `recurrence_refs` 常驻在 `self.recurrence_refs`。
   - 当前 batch 新增但尚未 checkpoint 的 recurrence refs 可保留小型 pending delta。
   - `_recurrence_table(candidates)` 改为候选感知,不再遍历全量 refs;只对当前帧
     候选 content_key 按 key 查询 backend + pending delta,返回候选所需 count。
   - pending delta 保持"过去帧 +1"语义:当前帧比赛前不把当前帧写入 recurrence,
     当前帧比赛后才加入 pending/dirty,因此当前帧不自证。
   - `_recall_supports()` 的 recall eligibility 不得依赖 win_count;必须通过 record
     lineage 或 lineage query 得到 distinct source count。semantic records 本站不
     外部化,recall eligibility 语义不改。
4. `_persist` 仍 append dirty recurrence refs;checkpoint 成功后清空 pending delta。
5. full-memory 路径保持现状,作为退路和等价 baseline。
6. recurrence query 防篡改口径:query-by-key 命中行由 row_hash 保护;集合级增删/
   等量替换由最终 cold read/manifest 保护。

### 检查与变异

新增/扩展 lab check,必须覆盖:

- full-memory sqlite baseline vs recurrence-externalized sqlite final backend loads
  逐位等价。
- recurrence-externalized cold resume 与 one-shot 逐位等价。
- 运行中 `self.recurrence_refs` 不得随历史 N 全量增长;只允许 empty / pending delta
  级别结构。
- M3e distinct-source recurrence 不退:同一来源重复不得推开复现门,不同来源达到
  门槛后才可 recall-eligible。
- M4a 四锚 backend-level 不退。
- 1b-2c active window 不退。

变异自测:

- query-by-key 返回空 refs 时,包含 recurrence 支持的流必须与 baseline 不等价或
  检查失败;证明检查咬到 query 路径。
- distinct-source query 改成 win_count / 总 refs count 时,同源重放必须被抓。
- externalized 模式下 `lineage_source_count` 退化成 win_count / 总 lineage count 时,
  同源重复 lineage 必须被抓。
- 漏写 dirty recurrence ref 时,baseline 等价或冷读比较必须失败。
- 人工篡改 recurrence / lineage 行后,冷读或专项 audit 必须失败。

### 验收(全绿才算完成)

- `python -m weilan.lab.wall1b2d_recurrence_externalization_check` PASS(若文件名调整,
  以新增 check 为准)。
- `python -m weilan.lab.wall1b2c_active_window_check` PASS。
- `python -m weilan.lab.frame_stream_m4a_check` PASS。
- `python -m weilan.lab.storage_delta_wall1b_check` PASS。
- `python -m weilan.lab.run_all` PASS。
- `python -m weilan.lab.doc_check` PASS。
- 交付记录追加到本 spec 末尾,包含 AGENTS.md 要求的四节:
  改动文件清单 / run_all 输出尾部 / 变异演练输出 / 未决问题。
- 实测事实追加到 STATE / DECISIONS / logs;不得提前声明 recall exact index 或
  WALL-1b 全部完成。

## 不做(刀口)

不改复现门语义;不改 type_store;不做 recall exact index;不做 online O(1) 签名;
不切 sqlite 主链;不碰 role_rules / WIR / kernel / online_type;不上 merkle。

## 待过目问题

无。目标与边界按用户裁定:recurrence_refs 不再全历史常驻 RAM;M3e distinct-source
recurrence 通过 backend query-by-key / lineage query 计算;语义逐位等价。

## 交付记录(2026-06-14,Codex)

### 改动文件清单

- `weilan/memory/storage_backend.py`:新增 `load_stream_cursor`,
  `load_recurrence_refs`, `recurrence_count`, `lineage_source_count`;SQLite
  recurrence query 走 `recurrence`/`lineage` 表并校验命中行 row_hash。
- `weilan/memory/store.py`:公开 recurrence query 与 cursor 薄包装。
- `weilan/runtime/scheduler.py`:新增 `recurrence_externalized` 模式;默认关闭;
  sqlite-only;`_recurrence_table(candidates)` 候选感知,只 query 当前候选 keys;
  externalized 模式下 `self.recurrence_refs` 只保留 pending delta,checkpoint 后清空。
- `weilan/lab/wall1b2d_recurrence_externalization_check.py`:新增 2d 专项检查与五变异。
- `weilan/lab/run_all.py`:新增 2d check 入回归网(27→28)。
- `specs/M6a_wall1b2d_recurrence_externalization_design.md`:补用户建议、完成记录与验收输出。
- `STATE.md`:追加 WALL-1b-2d 已测事实。
- `DECISIONS.md`:追加 WALL-1b-2d 裁定与证据。
- `logs/20260614.md`:追加当日实现与验证记录。

### run_all 输出尾部

```text
PASS    29.8s  weilan.lab.storage_backend_wall1a_check
PASS    36.4s  weilan.lab.storage_delta_wall1b_check
PASS    49.9s  weilan.lab.wall1b2c_active_window_check
PASS    60.8s  weilan.lab.wall1b2d_recurrence_externalization_check

RESULT: PASS (28/28 suites green, 830.5s)
```

### 变异演练输出

`python -m weilan.lab.wall1b2d_recurrence_externalization_check`:

```text
[check] externalized_equivalence: PASS
[check] externalized_requires_sqlite: PASS
[self-test] query_by_key_has_teeth: PASS (bad input rejected)
[self-test] same_source_does_not_self_prove: PASS (bad input rejected)
[self-test] externalized_same_source_lineage_query_has_teeth: PASS (bad input rejected)
[self-test] missing_dirty_recurrence_detected: PASS (bad input rejected)
[self-test] recurrence_tamper_detected: PASS (bad input rejected)
RESULT: PASS - recurrence refs are query-backed and backend-equivalent
```

`python -m weilan.lab.wall1b2c_active_window_check`:

```text
RESULT: PASS - sqlite active window is bounded and backend-equivalent
```

`python -m weilan.lab.frame_stream_m4a_check`:

```text
RESULT: PASS — the stream replays, resumes and never peeks; divergence from batch measured and on record
```

`python -m weilan.lab.storage_delta_wall1b_check`:

```text
RESULT: PASS - sqlite delta checkpoint is bit-equal and structurally incremental
```

`python -m weilan.lab.doc_check`:

```text
RESULT: PASS — docs point at reality and lies would be caught
```

### 未决问题

recall exact index、online O(1) 签名与 sqlite 主链切换未做,留后续 WALL 站。
