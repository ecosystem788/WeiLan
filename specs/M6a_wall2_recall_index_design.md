# M6a-PERF-WALL-2 设计(recall exact index + numpy hot path)

状态:**WALL-2-probe 完成(2026-06-15;只测不改,不入 run_all)**。
归属:M6a-PERF-WALL 第三墙(WALL-0 画像、WALL-1 store/内存墙已拆)。总纲
specs/M6a_perf_wall_design.md。本墙拆 **recall 的 O(k²) 相似度墙**:只缩候选 + 批量算,
**不改召回语义、不碰 kernel / role_rules / 沉积 / 复现门 / online 算法**。

## 问题(SCALE-PROBE 实测)

10k recall 两两相似度累计 **2443s,O(k²)**,高频簇随规模必爆——WALL-1 拆完 store 墙后
的当前最大算法墙。读 scheduler / working_frame,recall 路径有三处随规模涨:

1. **类型召回打分**:`recall_type_assignment` 对匹配 surface 的每个簇的每个 member 算
   embedding 相似度——嵌入重,主嫌。
2. **胜者元组召回**:`recall_winner_records` 按 term 扫全 `deposition_records`——O(N)/帧。
3. **簇过滤**:按 surface 扫全 `type_records`——O(types)/帧。

## 为什么多步(用户裁定,2026-06-14)

两种改动是两种等价制度,**不能并一刀**:

| 子改动 | 性质 | 等价证明 | 必要性 |
|---|---|---|---|
| **exact index**(分桶取有界候选) | 精确 | 召回结果与全库扫**逐位一致** | **拆墙**(O(k²)→有界) |
| **numpy 批量相似度** | 近似(浮点) | 与纯 Python **1e-6 容差** | 常数提速,**条件性** |

混一刀则等价对比糊:结果变了分不清是 index 漏桶(bug)还是 numpy 浮点(预期)。故先把
index 证成逐位精确,再加 numpy 带容差,顺序不可反。且 **index 是必做拆墙,numpy 可能
省掉**(拆完 index 墙若已平则不做)——别为一个可能不需要的常数优化绑架拆墙那刀。

## 三步

- **WALL-2-probe(测先于建)**:recall 成本拆解。考前申报见下(本站第一刀,本文件即工单)。
- **WALL-2a(exact index,逐位精确)**:确定性分桶(surface / role / content_key /
  type_id / source_count)取有界候选,召回结果与全库扫逐位一致。考前申报见
  `specs/M6a_wall2a_recall_exact_index_design.md`。
- **WALL-2b(numpy hot path,容差,条件性)**:有界候选批量相似度,与纯 Python 1e-6
  容差,缺 numpy 降级纯 Python。**已触发并申报(2026-06-15)**:2a 实测 type_scoring
  99.17% 满足条件门;定性收窄为**常数刀**(只批量化逐 member cosine,不解决 O(member)
  增长)。考前申报见 `specs/M6a_wall2b_numpy_hot_path_design.md`,裁决见 DECISIONS 2026-06-15。
- **WALL-2c(member-explosion,动语义,另立)**:recall 改打 cluster centroid,
  O(member)→O(cluster)。WALL-2c3 实测 recall 为当前 #1 墙。分 **shadow→adopt-gate-review→
  v2-hybrid-review→adopt 四段**(房规:WALL-1a 即影子先行):2c-shadow 只读对照 centroid vs
  member-avg、量化偏移(已完成,`requires_flip_review=True`);**2c-adopt-gate-review 四段门禁**
  (centroid O(1)/resume + consumer poison + same-channel positive control + 迁移矩阵;已完成:
  硬门全过但 `eligible_after_review=False`,段3 抓到 far-boundary 大簇偏向暗坏);**2c-v2-hybrid-
  review 真实流归因定 v2 形态**(已完成:实测反预期——far-boundary 暗坏是少数派、翻坏 84.5%
  near-boundary 且几乎全落无消费者噪声 surface,V1 真实面近乎无害);**2c-adopt:V1 centroid 切
  主链**(用户裁 A,**已完成 31/31**:embedding 项 O(member)→O(cluster)、centroid 持久化进
  type_store、symbolic jaccard 残留待 probe,wall2c_adopt_check 护栏入 run_all 实证三库零位移、
  m3d 9/8、member-avg seam;**WALL-2c 系列收官**)。**贴身护栏 = M3d(8/10)+ M4b(4/4+2)**——recall
  assignment 是观测输出、不喂竞争/沉积,故沉积/30-36/M5 结构性绝缘(shadow 实证逐位不变),30/36
  是外层网非主看门狗。考前申报见 `specs/M6a_wall2c_shadow_design.md`、
  `specs/M6a_wall2c_adopt_gate_review_design.md`、`specs/M6a_wall2c_v2_hybrid_review_design.md`、
  `specs/M6a_wall2c_adopt_design.md`。

## 共享红线(承总纲)

- 召回结果与全库扫**逐位一致**(2a;exact index 只缩候选不改语义);numpy 路径**1e-6
  容差证书**(2b)。
- **近似不偷可复算**(红线 6):不上 ANN / HNSW;主链结果须可由精确路径复算。
- 缺 numpy 降级纯 Python(红线 2),降级路径同测。
- 不碰 kernel / role_rules / 沉积 / 复现门 / online 算法(器官换代只动 recall 取数与
  打分实现)。
- run_all 不退;每步带变异(漏桶 / 容差越界必被抓)。外推只排序不报绝对秒数(红线 7)。

---

## WALL-2-probe 工单(考前申报;本站第一刀;守 CLAUDE 执行守则)

### 范围(只此,不多做)

只测 recall 成本结构。**不改** recall、**不建** index、**不入** run_all(诊断站,类
WALL-0 compute_profile / wall1b2a lookback probe)。不碰语义 / kernel / 沉积 / 复现门。

### 要回答

1. recall 总时间在三子路径(类型召回打分 / 胜者元组扫 / 簇过滤)如何分布。
2. 每帧候选规模:匹配 surface 的簇数、member 数、按 term 命中的 deposition 记录数——
   随 N(early / mid / late)怎么涨。
3. embedding 相似度调用次数/帧 随 N 的斜率(确认 O(k²) 来源在打分)。
4. 哪段值得 numpy(打分内层是否浮点密集且可批量),给 2b 一个去/留判断。

### 怎么测

- 真实 Leipzig 流(默认 2k,`--frames` 可调);复用 WALL-0 cProfile 口径分类 recall
  自时间,并 instrument 三子路径的调用计数 + 候选规模(只读拦截,语义不变,带"包装
  前后真实流 records/stream/type 冷读逐位一致"自证)。
- 输出 `memory_store/wall2_recall_cost.json` + 控制台摘要:三子路径 seconds 占比、
  候选规模 early/mid/late、相似度调用斜率、numpy 建议。

### 通过线(诊断站:问得到答案 + 探针有牙)

1. 三子路径耗时占比 + 候选规模随 N 斜率,非空,四问各有答案。
2. **变异自证**:人为放大一个子路径调用计数(或错置计数)探针必抓;否则空洞。
3. 包装语义零位移:真实流 records / stream / type 冷读逐位一致(只读拦截不改值)。
4. 确定性:同流同种子同输出。
5. 落 json + 摘要,供 2a 定分桶键、2b 定去留。

### 不做(刀口)

不建 index、不改 recall、不入 run_all;不在本步定 2a 分桶细节或 2b 实现(probe 后申报)。

### 待拍(probe 后,用户裁)

1. 2a 分桶键集合(surface / role / content_key / type_id / source_count 取哪些)。
   → 已裁(2026-06-15,WALL-2a 完成):surface 桶(type)+ term 桶(winner),派生 RAM。
2. 2b 是否做(打分实测是否仍热)。
   → **已裁(2026-06-15):做,定性为常数刀**;考前申报
   `specs/M6a_wall2b_numpy_hot_path_design.md`;member-explosion 复杂度墙另立 WALL-2c。
   见 DECISIONS 2026-06-15。
3. index 常驻 RAM 还是落 sqlite(与 WALL-1 后端、type_store 内存残洞一并看)。
   → 2a 采派生 RAM index(不落 sqlite);type_store/centroid 持久化留 WALL-2c 一并裁。

## 交付记录(2026-06-15,Codex)

### 改动文件清单

- `weilan/lab/wall2_recall_cost_probe.py`:新增 WALL-2-probe 诊断脚本;使用
  `SqliteBackend(delta_enabled=True)` 同流 baseline / instrumented 双跑,以
  backend-loaded semantic/type/stream 冷读对象比较证明包装零位移;instrument
  三个 recall 子路径的 seconds、计数与候选规模。
- `memory_store/wall2_recall_cost.json`:默认 2k Leipzig probe 输出(生成物,
  gitignored),供 WALL-2a/2b 过目裁定。
- `specs/M6a_wall2_recall_index_design.md`:更新 probe 完成状态与交付记录。
- `STATE.md`:追加 WALL-2-probe 已测事实。
- `DECISIONS.md`:追加 WALL-2-probe 测量结论与待裁项指针。
- `logs/20260615.md`:追加 probe 命令与摘要。

### run_all 输出尾部

本工单明示为诊断站:不改 recall、不建 index、**不入 run_all**。因此未运行
`python -m weilan.lab.run_all`。执行的验收命令为:

```text
python -m py_compile weilan/lab/wall2_recall_cost_probe.py
python -m weilan.lab.wall2_recall_cost_probe --frames 120
python -m weilan.lab.wall2_recall_cost_probe
```

默认 2k probe 尾部:

```text
-- recall seconds share --
  cluster_filter     1.7666s   1.53%
  type_scoring      91.5061s  79.31%
  winner_scan       22.0990s  19.15%
-- early/mid/late similarity calls per frame --
  early=70.389 mid=201.705 late=345.538 late/early=4.908977
-- numpy recommendation --
  candidate_for_2b: type_scoring subpath is material and made of member similarity calls
wrote memory_store\wall2_recall_cost.json
RESULT: PASS - recall cost decomposition measured with read-only wrappers
```

### 变异演练输出

`python -m weilan.lab.wall2_recall_cost_probe`:

```text
[check] deterministic_counts: PASS (80 frame sample)
[check] wrapper_semantic_zero_displacement: PASS
[check] recall_probe_nonvacuous: PASS
[check] counter_consistency: PASS
[self-test] bad_similarity_count_rejected: PASS (bad input rejected)
```

2k 测量口径:输入 2000 帧,前 50 帧 type store 为空不进入 working-frame recall,
实际 measured recall frames=1950。候选规模 early/mid/late:

```text
matched_surface_clusters_mean = 63.083 / 161.143 / 254.802
member_candidates_mean        = 70.389 / 201.705 / 345.538
deposition_records_scanned    = 2075.535 / 5563.748 / 8989.762
type_records_scanned_mean     = 858.077 / 3005.154 / 5504.154
winner_term_matches_mean      = 118.468 / 294.229 / 476.458
```

### 未决问题

按本 spec "待拍"保留,不在本步自行裁定:

1. WALL-2a 分桶键集合(surface / role / content_key / type_id / source_count 取哪些)。
2. WALL-2b 是否做;numpy 现在是 `candidate_for_2b`,但应在 exact index 后复测再定。
3. index 常驻 RAM 还是落 sqlite(与 WALL-1 后端、type_store 内存残洞一并看)。
