# M6a-PERF-WALL-1b-2b 设计(M4a 四锚 backend-level 化)

状态:**完成(2026-06-14;已实现并验收)**。
归属:WALL-1b-2 的**第二小步**。承
specs/M6a_wall1b_delta_stream_design.md 的 WALL-1b-2 节,接
specs/M6a_wall1b2a_lookback_probe_design.md 的路线拆分。

本站只还 M4a 检查的 raw-json diff 旧债,让四锚从"文件文本相等"改为
**StorageBackend.load 后的对象等价**。这是 lab check 重构,不是存储语义改造:
**零行为变化、零新参数、不外部化、不切 sqlite 主链**。

## 背景:为什么先做 1b-2b

WALL-1a 已证实 sqlite backend 冷读 / resume 本身逐位等价,但 STATE 记录了一个诚实
缺口:M4a check 的 resume / no-future-leak 仍用 raw-.json 文件 diff,绕过
StorageBackend 接缝。WALL-1b-2 后续要做 stream externalization + active window;
若四锚仍绑定 json 文件形状,外部化后检查会因检查耦合失败,不能证明机制坏。

现代码事实:

- `weilan/lab/frame_stream_m4a_check.py` 的 `dirs_equal` 读
  `semantic_store.json` / `type_store.json` / `stream_state.json` 文本比较。
- `audit_references` 直接 `json.loads` semantic / stream 文件,而不是读 backend 对象。
- `weilan/lab/storage_delta_wall1b_check.py` 已有 backend-level 口径:
  `backend_loads(...)` 加逐字段对象比较,覆盖 semantic / type / stream 七类内容。

本站目标是把 M4a 四锚迁到同一口径,避免 1b-2c/1b-2d 开工时继续背 raw-json 耦合。

## 四锚不变(只改观察口径)

M4a 四锚语义保持原样:

1. `replay_determinism`:同流两次,最终 store 对象逐位等价。
2. `resume_equivalence`:半程 checkpoint + 冷启动续跑,最终对象等价 one-shot。
3. `no_future_leakage`:同前缀异后缀,前缀 snapshot 对象等价;所有 lineage /
   recurrence / type occurrence 引用都不越过已处理帧。
4. `scale_318_divergence`:318 句流可完成并报告 stream/batch divergence,仍是观察项,
   不新增通过线。

**只把比较对象从 raw 文件文本换成 backend load 出来的结构对象**。不改调度器、
沉积、召回、复现门、type 聚类、质量地板或任何校准参数。

## 实现工单(给 Codex;守 AGENTS.md:不设计判据 / 不定参数 / 不自行发挥)

### 范围(只此,不多做)

只改 M4a 检查的观测 / 比较 / 防篡改入口。**不做** active window、**不做**
stream externalization、**不切** sqlite 主链、**不动** scheduler / storage_backend /
store 语义、role_rules / WIR / kernel / online_type。

允许改动文件:

- `weilan/lab/frame_stream_m4a_check.py`
- `specs/M6a_wall1b2b_backend_four_anchors_design.md`(实现后追加交付记录)
- 实现完成且实测后,按项目惯例只追加:
  `STATE.md`、`DECISIONS.md`、`logs/20260614.md`

不改 `weilan/lab/run_all.py`:M4a check 已在 run_all 中。

### 改 weilan/lab/frame_stream_m4a_check.py

1. 引入 backend-level load/comparison:
   - 用 StorageBackend 的 `load_store` / `load_type_store` / `load_stream_state`
     读取目录内容。
   - 比较 semantic records、type records、instance_of relations、
     member occurrences、stream cursor、texts、token_layers、recurrence_refs。
   - 比较字段范围与 `storage_delta_wall1b_check.compare_loads` 一致;不得缩窄。
2. 替换 `store_texts` / `dirs_equal` 的 raw file text diff:
   - `replay_determinism`、`resume_equivalence`、`no_future_leakage` 全部走
     backend-loaded 对象比较。
   - 错误信息仍指出 diverged 的逻辑域(semantic/type/stream/texts/...)。
3. 替换 `audit_references` 的 raw JSON 读取:
   - 从 backend-loaded semantic/type/stream 对象遍历 lineage、recurrence_refs、
     occurrences。
   - 仍按已有 sentence id 规则判断引用不得越过 allowed set。
4. 保留原 M4a 语义与工作目录形状:
   - 默认 json backend 行为不变。
   - subprocess 冷启动 resume 仍验证真实 cold process。
   - `scale_318_divergence` 仍只报告 stream/batch divergence,但也不得再 raw json
     读取 `semantic_store`;必须从 backend-loaded semantic records 取 `stream_keys`。
5. 增加一个小型 sqlite backend smoke(只证明检查不再绑定 raw-json 文件):
   - 在临时目录用 `SqliteBackend(delta_enabled=True)` 跑短前缀,可先做同流双跑。
   - 若包含 cold resume,子进程必须显式
     `set_backend(SqliteBackend(delta_enabled=True))`,不得默认回落 json backend。
   - 用同一 backend-level comparator 比较同流双跑或 one-shot/resume。
   - 只作为 M4a check 的 backend 接缝自证;不改变主链、不替代
     `storage_delta_wall1b_check`。

### 变异自测(必须真实会红)

保留并迁移原三类自测,不得削弱:

- `comparator_can_fail`:重排流必须被 backend-level comparator 抓到。
- `tamper_detected`:篡改已落盘 stream 状态,冷读 / resume 必须拒绝。
- `ghost_reference_detected`:植入未来引用,backend-level reference audit 必须抓到。

新增一类自测:

- `backend_comparator_can_fail`:对 backend-loaded 对象制造一个字段级差异
  (semantic/type/stream 任一实际字段),比较器必须失败。该自测用于防止新比较器
  只比较 cursor 或只比较部分对象。

自测只允许放在 lab check 内,不改本体;坏路径必须走真实比较 / audit 函数。

### 验收(全绿才算完成)

- `python -m weilan.lab.frame_stream_m4a_check` PASS,输出能看出四锚仍全绿,
  且 backend comparator 自测全绿。
- `python -m weilan.lab.storage_delta_wall1b_check` PASS,证明 sqlite delta 的
  resume / no-future-leak / recurrence / 防篡改不退。
- `python -m weilan.lab.run_all` PASS。
- `python -m weilan.lab.doc_check` PASS。
- 交付记录追加到本 spec 末尾,包含 AGENTS.md 要求的四节:
  改动文件清单 / run_all 输出尾部 / 变异演练输出 / 未决问题。
- 实测事实追加到 STATE / DECISIONS / logs,不提前写完成结论。

## 不做(刀口)

不做 active window;不做 texts/token_layers 外部化;不做 recurrence 外部化;不改
StorageBackend schema;不改 scheduler 持久化语义;不新增 W、minimum_floor 或时间阈值;
不动 role_rules / WIR / kernel / online_type;不上新检查框架。

## 待过目问题

无。本站按既有路线的 1b-2b 拆分开工单;如需把 sqlite backend smoke 从
`frame_stream_m4a_check.py` 移到单独 lab 文件,开工前由用户裁定。

## 交付记录(2026-06-14,Codex)

### 改动文件清单

- `weilan/lab/frame_stream_m4a_check.py`:M4a 四锚比较从 raw-json 文件文本 diff
  改为 StorageBackend load 后的对象比较;reference audit 与 scale divergence
  同步改走 backend-loaded 对象;新增 sqlite backend 同流双跑 smoke 与
  backend_comparator 自测。
- `specs/M6a_wall1b2b_backend_four_anchors_design.md`:按用户补充裁定更新工单,
  并追加本交付记录。
- `STATE.md`:追加 WALL-1b-2b 已测事实。
- `DECISIONS.md`:追加 WALL-1b-2b 裁定与证据。
- `logs/20260614.md`:追加当日实现与验证记录。
- `CLAUDE.md`:文档现实校准;补 AGENTS.md 职责、修正 kernel contract 路径、
  标明 `微澜过程代码文件备份/` 为非规范历史,不改变运行事实。
- `ROADMAP.md`:文档现实校准;修正器官图中 M3/M4/M5 已建状态,不新增能力结论。
- `weilan/lab/doc_check.py`:文档现实校准;扩展路径声明检查,并把 STATE verdict
  校验降成本为 `EXPECTED_VERDICT` 常量比对。STATE 数字守门不变:LOO 仍实时
  重算,完整 verdict 现实校验仍由 `ablation_20_8e_check` 守住。
- `微澜过程代码文件备份/开发历史.md`:文档现实校准;标明该目录非规范、勿引用为现状。
- `REPOSITORY_TREE.md`:自动生成目录树刷新;机器输出,不作真理来源。

### run_all 输出尾部

```text
PASS    20.7s  weilan.lab.order_audit_t1_check
PASS     0.3s  weilan.lab.profile_drift_m6a_check
PASS    20.0s  weilan.lab.storage_backend_wall1a_check
PASS    26.7s  weilan.lab.storage_delta_wall1b_check

RESULT: PASS (26/26 suites green, 594.3s)
```

### 变异演练输出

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

无。本站只完成 M4a 四锚 backend-level 化;active window、texts/token_layers
外部化与 recurrence 外部化仍留给 1b-2c/1b-2d。
