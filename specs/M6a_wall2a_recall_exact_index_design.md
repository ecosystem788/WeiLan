# M6a-PERF-WALL-2a 设计(recall exact index)

状态:**完成(2026-06-15;已实现并验收)**。
归属:M6a-PERF-WALL-2 第二步。承
`specs/M6a_wall2_recall_index_design.md` 与 WALL-2-probe 产物
`memory_store/wall2_recall_cost.json`。本站只做 **exact index(精确索引)**:
缩小 recall 取数候选,召回结果与 full scan 逐位一致。**不做 numpy hot path**。

## probe 事实

WALL-2-probe 默认 2k Leipzig 已测:

- measured recall frames=1950(前 50 帧 type store 为空)。
- type_scoring 91.5061s / 79.31%;winner_scan 22.0990s / 19.15%;
  cluster_filter 1.7666s / 1.53%。
- similarity calls/frame early/mid/late = 70.389 / 201.705 / 345.538,
  late/early=4.908977。
- matched surface clusters early/mid/late = 63.083 / 161.143 / 254.802。
- deposition scan early/mid/late = 2075.535 / 5563.748 / 8989.762。

结论:2a 先把 full-store scan 改成 exact bucket lookup;若 type_scoring 仍热,
再按 WALL-2-DECOMP 裁定进入 2b 复测/裁定。本站不得用 numpy 掩盖漏桶风险。
本站预期主要降低 winner_scan 与 cluster_filter;type_scoring 的 member
similarity calls 不作为本站下降目标。WALL-2 是否完成不得仅由 2a 判定,
必须以 2a 后 probe 复测决定是否进入 2b。

## 目标

1. `build_working_frame` 的 recalled types 不再每帧扫全 `type_records`,而是按
   当前帧 surface 取精确桶。
2. `recall_winner_records` 不再每帧扫全 `deposition_records`,而是按当前帧 terms
   取精确 content_key 桶,再用现有 `recall_eligible(record)` 门确认。
3. scheduler 主链默认走 indexed recall;full scan 保留为测试/退路 seam。
4. indexed 与 full scan 的 WorkingFrame / FrameResult / backend-loaded stores
   逐位一致。
5. 相似度打分语义不变:同一 surface/type 桶内的 member similarities 仍完整计算;
   本站不减少 similarity calls,只减少无关 store 扫描。

## 实现工单(给 Codex;守 CLAUDE 执行守则)

### 范围(只此,不多做)

允许改动:

- `weilan/memory/working_frame.py`
- `weilan/runtime/scheduler.py`
- 新增 `weilan/lab/wall2a_recall_exact_index_check.py`
- `weilan/lab/run_all.py`
- `weilan/lab/wall2_recall_cost_probe.py`(仅为识别 indexed path 后复测,不得改判据)
- `specs/M6a_wall2a_recall_exact_index_design.md`
- 实测完成后追加 `STATE.md`、`DECISIONS.md`、`logs/20260615.md`

禁止改动:

- `kernel` / `role_rules` / `semantic_competition` 语义逻辑 / `online_type`
- 沉积格式、复现门、校准参数、type clustering 判据
- sqlite 主链格式或新增持久索引表
- numpy / ANN / HNSW / LSH / 近似候选

### 索引制度

1. 在 `working_frame.py` 增加派生索引结构/构造函数:
   - `TypeRecallIndex`: `surface -> Tuple[TypeClusterRecord, ...]`。
   - `WinnerRecallIndex`: `term -> Tuple[ContentKey, ...]` 或等价确定性结构。
2. `TypeRecallIndex` 从当前 `type_records` 构建,桶内顺序必须与 full scan
   对 `type_records` 的确定性顺序一致。
   TypeRecallIndex 查询多个 surface 时,返回 `recalled_types` 必须按原始
   `type_records` 全局 rank 排序;不能按 surface 查询顺序拼接。索引构建时应记录
   global_rank。
3. `WinnerRecallIndex` 从当前 `deposition_records` 构建:
   - 只索引通过现有 `recall_eligible(record)` 的 record。
   - 同一 record 进入 source_term 与 target_term 两个 term 桶。
   - 查询多个 terms 时必须去重 content_key,最终仍按 `record_id` 排序,
     结果与 `recall_winner_records` full scan 一致。
4. scheduler 持有派生 index:
   - 初始化/cold resume 后从已加载 stores 构建。
   - `recluster()` 后重建 type index。
   - `deposit_winners` 后只按 dirty semantic keys 增量更新 winner index;
     记录从未 eligible 变为 eligible 的帧必须进入 index。
   - full scan seam 保留,建议 `recall_index_enabled=True` 默认打开;
     lab check 可用 `False` 跑 baseline。
5. `build_working_frame` 支持可选 indexes;未传 index 时走现有 full scan,
   保持现有外部调用兼容。
6. 不缓存、不预写 occurrence similarity;member-level 打分完整保留给 2b。

### 检查与变异

新增 `weilan/lab/wall2a_recall_exact_index_check.py`,必须覆盖:

- **working_frame_exact_equivalence**:受控世界 + Leipzig prefix store 上,
  full scan frame 与 indexed frame 的 occurrences / recalled_types /
  assignments / recalled_winners 逐位一致。
- **scheduler_exact_equivalence**:同一 Leipzig prefix,full-scan seam vs indexed
  默认路径的 FrameResult 关键字段与 backend-loaded semantic/type/stream stores
  逐位一致。
- **recall_regressions_hold**:`recall_m3d_check`、`recall_loop_m4b_check`、
  `frame_stream_m4a_check` 不退。
- **candidate_scan_reduced**:indexed path 的 type lookup 与 winner lookup 走桶,
  不再扫描全量 `type_records` / `deposition_records`;用计数/包装证明,不写死秒数。
- **wall2_probe_after_index**:`wall2_recall_cost_probe` 能识别 indexed path,
  输出 indexed 后三段占比与候选规模;相似度调用不要求下降,但 scan 计数应转为
  bucket 口径。该 probe 仍不入 run_all。

变异自测必须有牙:

- 删掉一个 surface bucket,working_frame 等价检查必须失败。
- 删掉一个 winner term bucket,called winners / scheduler 等价检查必须失败。
- 模拟 dirty record 从 single-source 变为 recall-eligible 后不更新 index,
  检查必须失败。
- 取消最终 `record_id` 排序或制造重复 content_key,顺序/去重检查必须失败。

### 验收(全绿才算完成)

- `python -m weilan.lab.wall2a_recall_exact_index_check` PASS。
- `python -m weilan.lab.recall_m3d_check` PASS。
- `python -m weilan.lab.recall_loop_m4b_check` PASS。
- `python -m weilan.lab.frame_stream_m4a_check` PASS。
- `python -m weilan.lab.wall2_recall_cost_probe --frames 120` PASS(快速复测 indexed path)。
- `python -m weilan.lab.wall2_recall_cost_probe` PASS(默认 2k 诊断复测;不入 run_all)。
- `python -m weilan.lab.doc_check` PASS。
- `python -m weilan.lab.run_all --all` PASS。
- 交付记录追加到本 spec 末尾,含:
  改动文件清单 / run_all 输出尾部 / 变异演练输出 / 未决问题。

## 不做(刀口)

不做 numpy;不做 ANN/HNSW/LSH;不新增持久索引表;不改复现门;不改沉积;
不改 role_rules / kernel / online_type;不改 type clustering 参数;不引入新校准参数;
不按性能秒数写死通过线。

## 待过目问题

无。本站采用派生 RAM exact index,不落 sqlite。原因:当前 recall 主路径已经把
semantic/type stores 加载为对象;2a 的目标是先证 exact index 等价并拆 full-store
scan。持久索引、type_store 外部化或 numpy 批量打分均留后续站点裁定。

## 交付记录(2026-06-15,Codex)

### 改动文件清单

- `weilan/memory/working_frame.py`:新增 `TypeRecallIndex` 与
  `WinnerRecallIndex`;`build_working_frame` 支持可选 index,未传时保持 full scan。
  Type 多 surface 查询按原始 `type_records` global rank 排序;winner 查询按 term
  bucket 去重后按 `record_id` 排序。
- `weilan/runtime/scheduler.py`:新增 `recall_index_enabled` seam,默认开启 indexed
  recall;初始化/cold resume 构建派生 index,dirty semantic keys 后增量 upsert
  winner index,recluster 后重建 type index。
- `weilan/lab/wall2a_recall_exact_index_check.py`:新增 2a 专项检查与四变异。
- `weilan/lab/wall2_recall_cost_probe.py`:识别 indexed path,scan 计数改为 bucket
  口径,用于 2a 后复测。
- `weilan/lab/run_all.py`:新增 2a check 入 fast tier,全网 28→29。
- `specs/M6a_wall2a_recall_exact_index_design.md`:补用户裁定、完成记录与验收输出。
- `STATE.md`:追加 WALL-2a 已测事实并同步 run_all 29/29。
- `DECISIONS.md`:追加 WALL-2a exact index 裁定与证据。
- `logs/20260615.md`:追加实现、probe 与回归记录。

### run_all 输出尾部

`python -m weilan.lab.run_all --all`:

```text
PASS    27.9s  weilan.lab.storage_delta_wall1b_check
PASS    27.1s  weilan.lab.wall1b2c_active_window_check
PASS    36.2s  weilan.lab.wall1b2d_recurrence_externalization_check

RESULT: PASS (29/29 suites green [25 fast + 4 perf], 645.5s)
```

说明:2a 后发现 `noise_probe_m5c_check` 对 `real_stream_m4c_check` 共享快照有
并行顺序依赖;已修复为缺共享快照时生成私有 cold snapshot,随后
`python -m weilan.lab.run_all --all --jobs 4` 通过。

### 变异演练输出

`python -m weilan.lab.wall2a_recall_exact_index_check`:

```text
[check] working_frame_exact_equivalence: PASS
[check] scheduler_exact_equivalence: PASS
[check] candidate_scan_reduced: PASS
[check] dirty_update_visible: PASS

[self-test] missing_surface_bucket_detected: PASS (bad input rejected)
[self-test] missing_winner_bucket_detected: PASS (bad input rejected)
[self-test] dirty_update_detected: PASS (bad input rejected)
[self-test] order_dedup_detected: PASS (bad input rejected)
RESULT: PASS - exact recall index matches full scan and reduces store scans
```

回归与 2k 复测:

```text
python -m weilan.lab.recall_m3d_check                  PASS
python -m weilan.lab.recall_loop_m4b_check             PASS
python -m weilan.lab.frame_stream_m4a_check            PASS
python -m weilan.lab.wall2_recall_cost_probe --frames 120 PASS
python -m weilan.lab.wall2_recall_cost_probe           PASS
python -m weilan.lab.doc_check                         PASS
python -m weilan.lab.noise_probe_m5c_check             PASS (shared/private snapshot)
```

`python -m weilan.lab.wall2_recall_cost_probe` after index:

```text
cluster_filter     0.1773s   0.49%
type_scoring      36.1060s  99.17%
winner_scan        0.1234s   0.34%
early=70.389 mid=201.705 late=345.538 late/early=4.908977
```

### 未决问题

- WALL-2b 是否开工待用户裁定。2a 已拆 full-store scan,但 type_scoring 仍为
  99.17%,member similarity calls 不变;numpy 仍只是 `candidate_for_2b`。
- 持久索引、type_store 外部化、ANN/HNSW/LSH 均未做。
