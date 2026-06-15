# M6a-PERF-WALL-1b-2c 设计(texts/token_layers 外部化 + active window)

状态:**完成(2026-06-14;已实现并验收)**。
归属:WALL-1b-2 的**第三小步**。承
specs/M6a_wall1b_delta_stream_design.md 的 WALL-1b-2 节,接
specs/M6a_wall1b2a_lookback_probe_design.md 与
specs/M6a_wall1b2b_backend_four_anchors_design.md。

本站只做 runtime 最大 RAM 占用项:`texts` / `token_layers` 从全历史常驻改为
**SQLite 外部化 + active window 常驻**。不做 recurrence 外部化;不切 sqlite 主链;
不改 role_rules / WIR / kernel / online_type。

## 已有证据

1b-2a 探针产物 `memory_store/wall1b2a_lookback.json` 给出当前 800 帧实测:

- forward path 对 texts/token_layers 的 resident 回看下界为 0。
- rebuild 是 on-demand 顺序全历史 replay,最大深度 799,不进 texts-W。
- recluster 是 on-demand 随机老 index,最大深度 799,必须有按 index 查老帧的接口。
- M4b 召回经 type_store/member_occurrences,不读 texts window。
- M3e recurrence 经 records.lineage / recurrence_refs,归 1b-2d,不在本站外部化。

因此 1b-2c 的刀口是:让前向只常驻最近 W 帧,同时给 cold rebuild 与 recluster
提供按需读取老 texts/token_layers 的 SQLite query。

## 已裁定(用户,2026-06-14)

1. `ACTIVE_WINDOW_FRAMES = PERSIST_INTERVAL = 10`。
2. W 口径:
   - `observed_max_depth_resident = 0`
   - `minimum_floor = PERSIST_INTERVAL`
   - `ACTIVE_WINDOW_FRAMES = max(0, PERSIST_INTERVAL) = 10`
3. safety margin 口径:不另加固定余量。证据已说明活路径不需要老 texts;W 只覆盖
   delta checkpoint 两次 flush 之间的 dirty-frame 地平线。`PERSIST_INTERVAL` 是
   现有工程节律常量,且代码契约已写明 stores 每 10 帧 flush,崩溃最多重活 K-1 帧。
4. active window 只在 sqlite backend 下启用。JSON backend 保持全历史退路。JSON
   backend 可实现 query/iter 兼容接口,但不得作为 active-window 性能目标。
5. 不改变 `load_stream_state` 默认语义。现有检查与 backend-level comparator 仍需
   完整对象比较;active scheduler 使用新增 query/iter 接口。
6. 全局 frame index 与窗口局部 index 必须分开:
   - `global_idx` 不得直接用于 `self.texts[global_idx]`。
   - 窗口访问必须先算 `local_idx = global_idx - window_start`。
   - 不在窗口内必须走 backend query。
7. cold resume active 模式不得先通过 `load_stream_state` 一次性把全历史装进 RAM
   再裁剪;必须顺序 iter replay 全历史,只把最后 W 帧装入 RAM。

## 目标

在 sqlite active-window 模式下:

- scheduler 运行时 `self.texts` / `self.token_layers` 只保留最近 W 帧。
- 老 frames 仍完整落 SQLite,可按 index 或顺序迭代查询。
- cold resume 能从 SQLite 全历史顺序 replay 重建 `_profiles` 与 `_online`,但不把
  全历史 texts/token_layers 常驻回 RAM。
- recluster 需要旧句文本时按 index query,不索引已被 window 淘汰的 `self.texts[i]`。
- 最终 semantic / type / stream 冷读对象与当前 full-history sqlite 路径逐位等价。

## 实现工单(给 Codex;守 AGENTS.md:不设计判据 / 不定参数 / 不自行发挥)

### 范围(只此,不多做)

只外部化 `texts` / `token_layers` 的历史常驻。**不做** recurrence_refs 外部化,
**不做** recall exact index,**不切** sqlite 主链,**不改**语义规则、沉积、复现门、
type 形成算法或校准参数。

允许改动文件:

- `weilan/memory/storage_backend.py`
- `weilan/memory/store.py`
- `weilan/runtime/scheduler.py`
- 新增或扩展一个 lab check(建议 `weilan/lab/wall1b2c_active_window_check.py`)
- `weilan/lab/run_all.py`(若新增 check,必须入网)
- `specs/M6a_wall1b2c_active_window_design.md`(实现后追加交付记录)
- 实测完成后追加 `STATE.md`、`DECISIONS.md`、`logs/20260614.md`

### 改 StorageBackend / store 接缝

1. 增加 stream frame 查询能力:
   - 顺序迭代全部 frames:`iter_stream_frames(path)` → `(idx,text,tokens)`。
   - 按 index 读取单帧:`load_stream_frame(path, idx)`。
   - 读取最近窗口:`load_stream_window(path, start_idx)` 或等价接口。
2. JSON backend 可用现有 `load_stream_state` 实现这些接口(兼容退路,允许全量读);
   SQLite backend 必须用 `frames` 表 `ORDER BY idx` / `WHERE idx=?` 查询。JSON
   不作为 active-window 目标。
3. SQLite stream delta 写不得依赖 scheduler 仍持有全历史 list:
   - dirty 中增加显式 `frame_rows`(global idx → text/tokens),或等价结构。
   - 写 dirty frame 时从 `frame_rows` 取值,不再用 `texts[idx]` 访问全历史 list。
4. 保持冷读校验不退:row_hash + row_count + keys_xor 仍逐行重算;篡改仍 raise
   `StorageIntegrityError`。
5. 不改变 `load_stream_state` 的默认完整读语义。

### 改 FrameStreamScheduler

1. 增加 active window 模式开关,默认关闭,默认行为逐位不变;active window 仅在
   sqlite backend 下启用。
2. active 模式下维护:
   - `window_start`:当前 `self.texts[0]` 对应的全局 frame index。
   - `self.texts` / `self.token_layers`:仅最近 W 帧。
   - helper:`_frame_text(idx)` / `_frame_tokens(idx)`:
     - idx 在窗口内 → 从 RAM 取。
     - idx 已淘汰 → 通过 backend 按 index query。
   - 禁止用 `global_idx` 直接索引 `self.texts[global_idx]`;必须经
     `local_idx = global_idx - window_start`。
3. cold `__init__` active 模式:
   - 从 backend 顺序 `iter_stream_frames` replay 全历史,重建 `_profiles` 与 `_online`。
   - 只把最后 W 帧装入 `self.texts` / `self.token_layers`。
   - recurrence_refs 仍按现状加载,留 1b-2d。
4. `step` append 当前帧后裁剪窗口,保证常驻帧数不超过 W。
5. `recluster` 中所有旧文本读取必须经 helper,不得直接 `self.texts[i]` 访问全局
   index。
6. `_persist` 在 active 模式下把新增 frame 的 `(idx,text,tokens)` 放入 dirty
   `frame_rows`,使 SQLite delta 可 append 老历史而不要求 scheduler 常驻全历史。

### 检查与变异

新增/扩展 lab check,必须覆盖:

- full-history sqlite baseline vs active-window sqlite final backend loads 逐位等价。
- active 模式运行中与 cold resume 后,`len(texts)` 与 `len(token_layers)` 均不超过 W。
- 至少跑到 `W + PERSIST_INTERVAL + 1` 帧后,必须出现 `cursor > W` 且
  `len(texts) == W`;防止短流假绿或未真正裁剪。
- recluster 命中被淘汰老 frame 时必须通过 backend query 取回文本;最终 type store
  与 baseline 等价。
- M4a 四锚 backend-level 不退。
- storage_delta_wall1b 防篡改不退。

变异自测:

- 禁用/破坏老 frame query 后,包含 recluster 的 active-window 流必须失败或与 baseline
  不等价;若仍绿,说明检查没有咬到外部化路径。
- 将窗口裁剪关闭或放宽为全历史常驻,active-window bound 检查必须失败。
- 漏写 dirty frame_rows 中一帧,冷读或 baseline 等价比较必须失败。
- 删除 SQLite `frames` 表中一行后,active cold resume 走 `iter_stream_frames`
  必须因 frames manifest 的 `row_count/keys_xor` 不一致而失败。

### 验收(全绿才算完成)

- `python -m weilan.lab.wall1b2c_active_window_check` PASS(若文件名调整,以新增 check
  为准)。
- `python -m weilan.lab.frame_stream_m4a_check` PASS。
- `python -m weilan.lab.storage_delta_wall1b_check` PASS。
- `python -m weilan.lab.run_all` PASS。
- `python -m weilan.lab.doc_check` PASS。
- 交付记录追加到本 spec 末尾,包含 AGENTS.md 要求的四节:
  改动文件清单 / run_all 输出尾部 / 变异演练输出 / 未决问题。
- 实测事实追加到 STATE / DECISIONS / logs;不得提前声明 recurrence 外部化或
  1b-2 全站完成。

## 不做(刀口)

不外部化 recurrence_refs;不改 M3e distinct-source 门;不做 recall exact index;
不做 online O(1) 签名;不碰 role_rules / WIR / kernel / online_type;
不上 merkle;不把 JSON 主链切成 sqlite。

## 待过目问题

无。W、safety margin 与启用 backend 已裁定;实现不得再改口径。

## 交付记录(2026-06-14,Codex)

### 改动文件清单

- `weilan/memory/storage_backend.py`:新增 stream frame query/iter 接口;SQLite
  query 直接读 `frames` 表;active delta 写脏帧时使用显式 `frame_rows`,不再依赖
  scheduler 持有全历史 list;`load_stream_state` 完整读语义保持不变。
- `weilan/memory/store.py`:公开 `iter_stream_frames` / `load_stream_frame` /
  `load_stream_window` / `load_stream_cursor_recurrence` 薄包装。
- `weilan/runtime/scheduler.py`:新增 `ACTIVE_WINDOW_FRAMES = PERSIST_INTERVAL`
  与 sqlite-only active window 模式;默认关闭,默认主链行为不变;active cold resume
  用 iter replay 重建 `_profiles` / `_online`,只保留最后 W 帧。
- `weilan/lab/wall1b2c_active_window_check.py`:新增 1b-2c 专项检查与四变异自测。
- `weilan/lab/run_all.py`:新增 1b-2c check 入回归网(26→27)。
- `specs/M6a_wall1b2c_active_window_design.md`:补用户裁定、完成记录与验收输出。
- `STATE.md`:追加 WALL-1b-2c 已测事实。
- `DECISIONS.md`:追加 WALL-1b-2c 裁定与证据。
- `logs/20260614.md`:追加当日实现与验证记录。

### run_all 输出尾部

```text
PASS     0.4s  weilan.lab.profile_drift_m6a_check
PASS    17.5s  weilan.lab.storage_backend_wall1a_check
PASS    20.1s  weilan.lab.storage_delta_wall1b_check
PASS    19.8s  weilan.lab.wall1b2c_active_window_check

RESULT: PASS (27/27 suites green, 516.1s)
```

### 变异演练输出

`python -m weilan.lab.wall1b2c_active_window_check`:

```text
[check] active_equivalence: PASS
[check] active_requires_sqlite: PASS
[self-test] old_frame_query_has_teeth: PASS (bad input rejected)
[self-test] window_bound_has_teeth: PASS (bad input rejected)
[self-test] missing_frame_row_detected: PASS (bad input rejected)
[self-test] iter_manifest_delete_detected: PASS (bad input rejected)
RESULT: PASS - sqlite active window is bounded and backend-equivalent
```

`python -m weilan.lab.frame_stream_m4a_check`:

```text
[check] replay_determinism: PASS
[check] resume_equivalence: PASS
[check] no_future_leakage: PASS
[check] sqlite_backend_smoke: PASS
[check] scale_318_divergence: PASS
[self-test] comparator_can_fail: PASS (bad input rejected)
[self-test] tamper_detected: PASS (bad input rejected)
[self-test] ghost_reference_detected: PASS (bad input rejected)
[self-test] backend_comparator_can_fail: PASS (bad input rejected)
RESULT: PASS — the stream replays, resumes and never peeks; divergence from batch measured and on record
```

`python -m weilan.lab.storage_delta_wall1b_check`:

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
RESULT: PASS - sqlite delta checkpoint is bit-equal and structurally incremental
```

`python -m weilan.lab.doc_check`:

```text
RESULT: PASS — docs point at reality and lies would be caught
```

### 未决问题

recurrence_refs 仍全量常驻,留 1b-2d;本次只完成 texts/token_layers active window。

## 补丁记录(2026-06-14,Codex)

用户复核指出:active cold resume 依赖 `iter_stream_frames()`,而 SQLite iterator
若只逐行校验 `row_hash`,删除/等量替换 frame 行这类集合级篡改不会在该读路径上
立即暴露。修正:

- `weilan/memory/storage_backend.py`:SQLite `iter_stream_frames()` 在完整迭代结束后
  重算 frames manifest 并 `_assert_manifest(row_count/keys_xor)`。
- `weilan/lab/wall1b2c_active_window_check.py`:新增
  `iter_manifest_delete_detected` 变异,删除 `frames` 一行后 active cold resume 必须
  被 iterator manifest 校验拒绝。

复验:

```text
[self-test] iter_manifest_delete_detected: PASS (bad input rejected)
RESULT: PASS - sqlite active window is bounded and backend-equivalent

RESULT: PASS (27/27 suites green, 516.1s)
```
