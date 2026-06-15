# M6a-PERF-WALL-2b 设计(recall numpy hot path / type_scoring 常数刀)

状态:**考前申报(2026-06-15;先于实现/运行,用户授权设计)**。
归属:M6a-PERF-WALL-2 第三步。承 `specs/M6a_wall2_recall_index_design.md`(母纲)
与 WALL-2a(`specs/M6a_wall2a_recall_exact_index_design.md`)、WALL-2-probe 产物
`memory_store/wall2_recall_cost.json`。

## 身份(收窄,承重)

**WALL-2b = 常数刀**:在**不改召回语义**的前提下,把 recall `type_scoring` 的逐
member Python cosine 批量化(numpy 可用则向量化,缺则降级纯 Python)。
**它明确不解决 recall 的 O(member) 增长**——member-explosion 复杂度墙单独登记为
**WALL-2c**(见末节),那是动 recall 语义的一站,不进 2b。

做完 2b 不得宣称"WALL-2 拆墙完成",只能宣称"type_scoring 常数热路径剥离完成"。

## 触发事实(WALL-2a 实测)

2a 把 full-store scan 拆掉后(`wall2_recall_cost_probe` 默认 2k):

- `type_scoring` 36.1060s / **99.17%**;`winner_scan` 0.1234s / 0.34%;
  `cluster_filter` 0.1773s / 0.49%。
- similarity calls/frame early/mid/late = **70.389 / 201.705 / 345.538**,
  late/early = 4.908977。

母纲 2b 的条件门是"probe / 2a 实测打分仍热才做"——`type_scoring` 99.17% 成立,
**2b 触发**。同时 late/early=4.9 证明 member 数随 N 涨(O(member)),numpy 治不了,
留 2c。

## 热路径(已核实,带行号)

`FrameStreamScheduler.step` → [`_recall_assignments`](../weilan/runtime/scheduler.py:333)
→ [`build_working_frame`](../weilan/memory/working_frame.py:251)
→ [`recall_type_assignment`](../weilan/memory/working_frame.py:147) 内层:

```python
sims = [
    occurrence_similarity(occurrence, member, provider)
    for member in members
]
scored.append((sum(sims) / len(sims), record.type_id))
```

[`occurrence_similarity`](../weilan/memory/type_clusters.py:116) =
`W_EMBEDDING * max(0, cosine) + W_SYMBOLIC * jaccard`;
[`cosine`](../weilan/language_ingress/embedding_provider.py:124) 是纯 Python 384 维
三重循环;`provider.vector` 在 recall 时已缓存(WALL-0 实测 cold_encodes=0),
故成本=cosine 算术 + jaccard,逐 member 重复。

**现成样板**:[`online_type.centroid_similarities`](../weilan/memory/online_type.py:83)
已是同款 numpy/fallback 模式,且**复刻带 norm 完整 cosine**(`(c @ v) / (cn * vn)`,
零范数保护 + try/except 降级 + docstring "same result within 1e-6");
[`_blended`](../weilan/memory/online_type.py:117) 已示范"embedding 批量 / jaccard 留
Python"的拆分。2b 照抄此形状,是一致性不是新发明。

## 目标

1. 把 `recall_type_assignment` 的 per-member embedding cosine **批量化**,jaccard
   仍逐个 Python 算。
2. numpy 路径**复刻带 norm 的完整 cosine**(`dot / (|q| * |m|)`),**不假设向量已
   归一化只做 dot**(fallback provider/未来换 provider 会破;且偏离 house style)。
3. 留 `use_numpy` seam;缺 numpy 或异常**降级纯 Python**,降级路径同测。
4. 召回语义不变:被比较的 **(occurrence, member) pair 集合不变**;归属离散结果
   逐位相等;blended 连续值 1e-6 容差。

## 实现工单(守 CLAUDE 执行守则)

### 范围(只此,不多做)

允许改动:

- `weilan/memory/working_frame.py`(或并到 `type_clusters.py` 的
  `occurrence_similarity` 旁,择一,保持 import 无环)
- 新增 `weilan/lab/wall2b_numpy_hot_path_check.py`
- `weilan/lab/run_all.py`(新 check 入 fast tier)
- `weilan/lab/wall2_recall_cost_probe.py`(仅改 `similarity calls` 计数口径为
  **pair 计数**,不改判据)
- `specs/M6a_wall2b_numpy_hot_path_design.md`(交付记录)
- 实测完成后追加 `STATE.md`、`DECISIONS.md`、`logs/<当日>.md`

禁止改动:

- `kernel` / `role_rules` / `semantic_competition` 语义 / `online_type` 语义
- 沉积格式 / 复现门 / 校准参数(`W_EMBEDDING`/`W_SYMBOLIC`/`AVG_LINK_THRESHOLD`)/
  type clustering 判据
- sqlite 主链格式;不新增持久索引表
- **不引入 centroid / signature 打分(那是 WALL-2c,动语义)**
- 不 ANN / HNSW / LSH / 近似候选
- **不假设向量归一化跳 norm**(provider `normalized=True` 契约小快刀留 2c 后另议)

### 批量函数

新增确定性批量打分(命名贴 repo,如):

```text
occurrence_similarities_to_members(occurrence, members, provider, use_numpy=True) -> List[float]
```

- 内部公式与 `occurrence_similarity` 逐字相同:
  `W_EMBEDDING * max(0, emb_sim) + W_SYMBOLIC * jaccard`。
- embedding 项:把 members 的句向量(`provider.vector`,已缓存)堆成矩阵,numpy
  批量算带 norm 的 cosine(照 `centroid_similarities`);缺 numpy/异常 → 逐个
  `cosine` 纯 Python。
- symbolic 项:jaccard 仍逐个 Python(非当前主墙)。
- `recall_type_assignment` 改调它替换 `sims = [...]`;其余打分/排序/门/tie 逻辑
  一字不动。

## 检查与变异

新增 `weilan/lab/wall2b_numpy_hot_path_check.py`,必须覆盖:

- **numpy_vs_pure_equivalence**:受控世界 + Leipzig prefix store 上,`use_numpy=True`
  vs `use_numpy=False`:① 被比较 (occurrence, member) pair 集合逐一相同;
  ② 归属离散结果(`type_id` / `reason` / `abstained`)**逐位相等**;
  ③ blended 连续值 1e-6;**测试语料须含贴阈值 / 贴 tie 样本**并断言无一翻转。
- **fallback_path_tested**:强制 `use_numpy=False` 与模拟 numpy 缺失(import 失败)
  两条降级路径均与基线逐位一致。
- **recall_regressions_hold**:`recall_m3d_check` / `recall_loop_m4b_check` /
  `frame_stream_m4a_check` 不退。
- **probe_pair_metric**:`wall2_recall_cost_probe` 计数改为 **pair**(member
  candidates),2b 后 pair 数仍 70/202/346(只动"怎么算"不动"算什么"),
  `type_scoring` 秒数下降;该 probe 仍不入 run_all。

变异自测必须有牙(每颗演示过会失败):

1. **漏 member**:批量里丢掉一个 member → 等价检查失败。
2. **跳 norm(承重牙)**:numpy 路径只做 dot 不除 norm。因当前 provider 恰好归一化,
   此牙**必须用构造的非归一化 provider**(返回幅度不一的原始向量)在小构造世界上
   测——否则 dot≈cosine 翻不动、牙是空的。构造世界里跳 norm 必翻一个贴边归属 →
   被抓。**这颗牙是"不假设归一化"修正的实证。**
3. **越容差**:对单个 pair 注入 >1e-6 偏移 → 连续值容差检查失败。
4. **jaccard 置零**:symbolic 项算错 → blended 偏移被抓(防只改 embedding 却碰坏
   公式其余项)。

## 验收(全绿才算完成)

- `python -m weilan.lab.wall2b_numpy_hot_path_check` PASS。
- `python -m weilan.lab.recall_m3d_check` PASS。
- `python -m weilan.lab.recall_loop_m4b_check` PASS。
- `python -m weilan.lab.frame_stream_m4a_check` PASS。
- `python -m weilan.lab.wall2_recall_cost_probe --frames 120` PASS(快速复测)。
- `python -m weilan.lab.wall2_recall_cost_probe` PASS(默认 2k 复测;不入 run_all)。
- `python -m weilan.lab.doc_check` PASS。
- `python -m weilan.lab.run_all --all` PASS(29→30,新 check 入 fast tier)。
- 交付记录追加本 spec 末尾四节(改动清单 / run_all 尾部 / 变异输出 / 未决问题)。

## 护栏定位(承重,防错挂看门狗)

embedding 热路径**只在** `_recall_assignments`(type-recall assignments);
`_recall_supports`(喂竞争的 `extra_stage3_supports`)是**纯符号 content-key 匹配 +
来源句数门,零嵌入余弦**且已被 2a 的 `WinnerRecallIndex` 索引——2b **不碰竞争支持
通道**。故 2b 爆炸半径只是 type-recall assignments,**贴身护栏 = recall 等价检查 +
`recall_m3d_check`(8/10)+ `recall_loop_m4b_check`(4/4+2 翻转)逐位不翻**;
`run_all --all`(含 30/36 考卷)是外层网。**30/36 强护栏属 WALL-2c(动语义那站),
不是 2b 的主看门狗**——竞争吃 supports 不吃 assignments,把 2b 成败寄托在 30/36
是否动会找错狗。

## 不做(刀口)

不做 centroid / signature 打分(2c);不 ANN/HNSW/LSH;不新增持久索引表;不改
复现门 / 沉积 / `role_rules` / `kernel` / `online_type` / type clustering 参数;
不假设归一化跳 norm;不按性能秒数写死通过线。

## 待过目 / 待拍(2b 实测后,用户裁)

1. 2b 后复测,pair 数若仍随 N 涨(预期会)→ 进 **WALL-2c**。
2. **WALL-2c 待裁**:recall 改打 cluster centroid / signature 的语义变化口径
   (member 均值 → centroid 余弦);centroid **持久化** vs **读活 `_online` former**
   (ONLINE-ADOPT 当前不序列化 centroid);强 30/36 护栏 + 等价/容差证书;是否
   并入 WALL-3(online O(1) 签名同病同药)。
3. provider `normalized=True` 契约小快刀(跳 norm)是否单独做。

## WALL-2c 登记(member-explosion wall)

- 现象:type recall 仍按 cluster members **求平均**相似度;member 数随高频
  (Zipf 头部)surface 增长(2a 实测 similarity calls/frame late/early=4.9 @2k);
  numpy 治常数不治此。
- 终局解:对 cluster **signature / centroid** 打分,O(member) → O(cluster) 或
  O(top-k member)。机器已半备好——`online_type` 的 `OnlineCluster` 已存 centroid
  (`vector_sum` / `count`),但 recall 未用、且 centroid 当前不序列化。
- 性质:**动 recall 语义**(踩 WALL-2 红线"exact index 只缩候选不改语义")——
  必单独立站,自带考前申报 + 强 30/36 护栏 + 等价/容差证书,**不进 2b**。

## 交付记录(2026-06-15,Codex)

### 改动文件清单

- `weilan/memory/type_clusters.py`:新增
  `occurrence_similarities_to_members`,numpy 路径批量计算带 norm cosine,
  symbolic jaccard 仍逐 member Python;缺 numpy / 异常降级纯 Python,公式与
  `occurrence_similarity` 同源。
- `weilan/memory/working_frame.py`:recall type scoring 改用批量 helper;新增
  `recall_use_numpy` seam 供等价检查强制纯 Python 路径。
- `weilan/lab/wall2b_numpy_hot_path_check.py`:新增 2b 专项检查,覆盖 controlled
  world + Leipzig prefix 的 numpy/scalar 等价、贴阈值/贴 tie 样本、fallback
  路径与四个变异自测。
- `weilan/lab/wall2_recall_cost_probe.py`:type_scoring instrumentation 改走
  批量 helper;计数口径改为 compared `member_pairs`,`similarity_calls` 仅保留
  兼容别名。
- `weilan/lab/run_all.py`:新增 2b check 入 fast tier,全网 29→30。
- `memory_store/wall2_recall_cost.json`:默认 2k probe 复测生成物(gitignored)。
- 本 spec、`STATE.md`、`DECISIONS.md`、`logs/20260615.md`:补交付记录与裁决事实。

### run_all 输出尾部

`python -m weilan.lab.run_all --all --jobs 4`:

```text
PASS    45.0s  weilan.lab.wall1b2c_active_window_check
PASS   177.2s  weilan.lab.noise_probe_m5c_check
PASS    45.2s  weilan.lab.wall1b2d_recurrence_externalization_check

RESULT: PASS (30/30 suites green [26 fast + 4 perf], 414.1s, jobs=4)
```

2b 专项与 probe 复测:

```text
python -m weilan.lab.wall2b_numpy_hot_path_check              PASS
python -m weilan.lab.recall_m3d_check                         PASS
python -m weilan.lab.recall_loop_m4b_check                    PASS
python -m weilan.lab.frame_stream_m4a_check                   PASS
python -m weilan.lab.wall2_recall_cost_probe --frames 120     PASS
python -m weilan.lab.wall2_recall_cost_probe                  PASS
```

默认 2k probe after 2b:

```text
cluster_filter     0.2150s   0.66%
type_scoring      32.4095s  98.91%
winner_scan        0.1435s   0.44%
member pairs/frame early=70.389 mid=201.705 late=345.538 late/early=4.908977
```

### 变异演练输出

`python -m weilan.lab.wall2b_numpy_hot_path_check`:

```text
[check] numpy_vs_pure_equivalence: PASS
[check] threshold_and_tie_edges: PASS
[check] fallback_path_tested: PASS

[self-test] missing_member_detected: PASS (bad input rejected)
[self-test] skipped_norm_detected: PASS (bad input rejected)
[self-test] over_tolerance_detected: PASS (bad input rejected)
[self-test] jaccard_zero_detected: PASS (bad input rejected)
[observe] compared pairs controlled=762 leipzig=501
RESULT: PASS - numpy recall scoring matches scalar pair semantics
```

`python -m weilan.lab.wall2_recall_cost_probe --frames 120`:

```text
[check] deterministic_counts: PASS (80 frame sample)
[check] wrapper_semantic_zero_displacement: PASS
[check] recall_probe_nonvacuous: PASS
[check] counter_consistency: PASS
[self-test] bad_member_pair_count_rejected: PASS (bad input rejected)
```

### 未决问题

- 2b 后 member pair 数仍随 N 增长(2k late/early=4.908977),符合预期:常数刀已落,
  **member-explosion wall** 仍须进 WALL-2c / WALL-3 裁定。
- WALL-2c 仍待单独立站:recall 改打 centroid/signature 会动语义,需要强 30/36
  护栏、centroid 持久化/读取口径与等价/容差证书。
- provider `normalized=True` 契约小快刀仍未做;2b 继续复刻带 norm cosine,不跳 norm。
