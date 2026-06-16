# M6a-PERF-WALL-2c-shadow 设计(recall centroid 代表:影子对照,不切主链)

状态:**考前申报(2026-06-15;先于实现/运行,用户授权设计)**。
归属:WALL-2c 第一步(shadow → adopt)。承 `specs/M6a_wall2_recall_index_design.md`
(母纲)、WALL-2a/2b、WALL-2c3 地形复测(`memory_store/wall2c3_geography.json`:recall
为当前 #1 墙,member-explosion 未拆)。本站**只造代表 + 影子对照 + 量化偏移,绝不切主链**。

## 为什么 shadow-first(房规,不是新发明)

recall 当前对簇内**全部 member 求平均**相似度(O(member)),这是 WALL-2c3 实测的 #1 墙。
拆它要把"逐 member 打分"换成"对簇代表(centroid)打分"——这是**动 recall 判定语义**
(cosine 到均值 ≠ 均值的 cosine)。本项目对动语义/承重换代的房规就是**影子先行**:
WALL-1a 当初即"StorageBackend 接缝 + 影子双写 → 逐位等价 → 再切主链"。recall→centroid
直接改 **M3c/M3d 多义召回**与 **M4b 同句异史**的判定,而 PROFILE-DRIFT-1 已证明 regime
变化能把考试地板震塌。故先影子量化偏移,够干净再立 WALL-2c-adopt 切主链。

## 承重事实:2c 的爆炸半径只有 M3d/M4b(沉积结构性绝缘)

核 `FrameStreamScheduler.step`:`assignments = self._recall_assignments(...)` 只进
`FrameResult.assignments`(观测输出);喂竞争的是 `supports = self._recall_supports(...)`
(纯 content-key 匹配 + 来源句数,**无嵌入、不读 type assignment**),竞争结果才
`deposit_winners`。**所以改 `recall_type_assignment` 打分,只改 type-recall assignments,
不改沉积/竞争/复现门**:

- **直接受影响(贴身护栏)**:`recall_m3d_check`(召回 LOO 8/10)、`recall_loop_m4b_check`
  (同句异史 4/4 非失败 + 2 强翻转)——它们直接消费 assignments。
- **结构性绝缘(外层网,应逐位不变)**:30/36 考卷(竞争驱动)、M5 问答(读沉积胜者)、
  沉积/类型/流三库。shadow 须**实证**这层绝缘(换 centroid 后三库冷读逐位等价)。

## 当前 recall 语义 与 候选代表(预注册公式)

当前 [`recall_type_assignment`](../weilan/memory/working_frame.py:147) 对每个 surface 匹配簇:
`score = mean_m [ W_EMB·max(0,cos(occ, m)) + W_SYM·jaccard(occ.ctx, m.ctx) ]`
(经 [`occurrence_similarities_to_members`](../weilan/memory/type_clusters.py:128)),最高分簇
过 `AVG_LINK_THRESHOLD=0.46` 且无 tie 则归属,否则弃权。

**候选代表 V1(本站预注册的唯一主候选,零新参数)**——只换嵌入聚合方式:

```text
emb_rep = max(0, cosine(occ_vec, centroid)),  centroid = mean_m(member sentence vectors)
score_v1 = W_EMB · emb_rep + W_SYM · mean_m jaccard(occ.ctx, m.ctx)
```

即把"逐 member cosine 再平均"换成"对 centroid 一次 cosine";**symbolic 项暂保持精确
avg-jaccard 不动**(WALL-2c3 实测符号侧是支流,且这样能干净隔离"嵌入聚合"这一处语义变化)。
centroid 即 `OnlineCluster.vector_sum/count`([online_type.py:68](../weilan/memory/online_type.py:68))
所存之物;shadow 从 recall 已加载的 type_store members 现算,口径一致。W_EMB/W_SYM/阈值
全沿用,**不引入任何新校准参数**。symbolic 有界签名(top-k 等)留 WALL-2c3 之后按需另议
(待拍),不进本站。

## 范围(只此,不多做)

允许改动:

- 新增 `weilan/lab/wall2c_shadow_check.py`(只读影子诊断)
- `specs/M6a_wall2c_shadow_design.md`(交付记录)
- 实测后追加 `STATE.md`、`DECISIONS.md`、`logs/<当日>.md`

禁止改动:

- **不切主链**:`recall_type_assignment` / `working_frame` / `scheduler` 主路径一字不动
  (影子在 lab 侧另算 centroid 分,不改器官)
- 不改 `kernel` / `role_rules` / `online_type` / 沉积 / 复现门 / 竞争 / 校准参数 / 聚类判据
- 不入 run_all(诊断站);不引入信号通路新参数(候选公式只在影子比较里,不入主链)
- 不做 adopt、不做 numpy/ANN、不持久化 centroid、不碰 symbolic 有界签名

## 怎么测(影子只读)

对四类世界,逐 recall assignment **同时**算当前 member-avg 与候选 V1 两套,记偏移:

1. **受控 M3d 世界**(复用 `recall_m3d_check.build_full_world` / `flatten_members` /
   `recall_loo_scoring` / `PASS_LINE`):centroid 下 LOO 多义召回是否仍 ≥ 8/10。
2. **M4b 同句异史世界**(复用 `recall_loop_m4b_check` 口径):centroid 下是否仍 4/4 非失败
   + ≥2 强翻转。
3. **Leipzig 真实前缀**(默认 2k,WALL-1 配置或默认皆可,只读):逐 assignment 偏移分布。
4. **沉积绝缘实证**:同一真实流跑完,member-avg vs V1 的**沉积/类型/流三库 backend-load
   逐位等价**(证明换打分不动沉积管道);30/36 与 M5 在两套下应一致。

**偏移指标(预注册)**:① 翻转分类计数——同 type_id / assign→abstain / abstain→assign /
assign→异簇;② 胜者簇 `|score_current − score_v1|` 分布(mean/p50/p95/max);③ 近边界翻转
占比(当前分落在阈值或 tie 的 ε 内的翻转——"可解释"的敏感翻转);④ M3d/M4b 在 centroid 下的
分数。

**房规自证(强制,有牙)**:
- **scorers 真不同**:存在 occurrence 使 score_v1 ≠ score_current(否则影子空洞,比 X 与 X)。
- **沉积零位移**:member-avg 与 V1 同流后三库冷读逐位等价(主线不被影子触碰)。
- **确定性**:同流同种子同偏移输出。
- **变异牙**:把 V1 退化为复制 member-avg(伪代表)→"scorers 真不同"检查必失败;
  人为错置一个翻转计数 → 一致性检查必抓。

## 通过线(诊断站:问得到答案 + 有牙)

1. 四类世界偏移指标非空;M3d/M4b 在 centroid 下分数有答案。
2. 沉积/类型/流三库 member-avg vs V1 逐位等价(绝缘实证)。
3. 自证四牙全绿(scorers 真不同 / 沉积零位移 / 确定性 / 两变异)。
4. 落 `memory_store/wall2c_shadow.json` + 摘要,供 adopt 门槛裁定。

## 预注册 adopt 门槛(shadow 后据此裁,本站不执行 adopt)

进 **WALL-2c-adopt**(切主链)需**同时**:① centroid 下 M3d ≥ 8/10;② M4b 4/4 非失败 +
≥2 强翻转;③ 沉积/类型/流三库逐位不变(绝缘成立);④ 真实流翻转**可解释**(主要落近边界,
非清晰义项乱翻)。任一不达 → 不 adopt,回头改代表(如 top-k 精查 / symbolic 有界签名 /
V2),或判定 centroid 在本尺度尚不可替 member-avg,如实记录。

## 不做(刀口)

不切主链、不改任何器官语义、不入 run_all、不引入主链新参数、不做 adopt、不 numpy/ANN、
不持久化 centroid、不碰 symbolic 有界签名、不报绝对秒数承诺。

## 待拍(shadow 后,用户裁)

1. 据偏移与 M3d/M4b 决定是否进 **WALL-2c-adopt**;adopt 时 centroid **持久化** vs
   **读活 `_online` former**(ONLINE-ADOPT 当前不序列化 centroid),保留 member-avg 精确
   复算 seam。
2. symbolic 有界签名(top-k counter 等)是否需要——按 WALL-2c3"符号侧是支流"暂缓,
   除非 shadow 显示 symbolic 项导致偏移不可接受。
3. centroid 是否提为 online 与 recall **共享**簇代表——**等 WALL-3 online churn 细分探针**
   测清 online 真正需要代表携带什么,再定共享形;**本站不为 online 的想象过度设计**。

## 交付记录(2026-06-16,Codex)

### 改动文件清单

- `weilan/lab/wall2c_shadow_check.py`:新增只读影子诊断。实现 current
  member-avg vs centroid V1 双评分、M3d centroid LOO、M4b 双史 centroid verdict、
  Leipzig 前缀 shadow instrumentation、三库零位移、确定性与两颗变异牙。
- `memory_store/wall2c_shadow.json`:默认 2k shadow 诊断输出(gitignored)。
- `specs/M6a_wall2c_shadow_design.md`:补交付记录。
- `STATE.md`、`DECISIONS.md`、`logs/20260616.md`:补测量事实与裁决记录。

### run 命令与摘要(诊断站,不入 run_all)

执行命令:

```text
python -m py_compile weilan/lab/wall2c_shadow_check.py
python -m weilan.lab.wall2c_shadow_check --frames 120
python -m weilan.lab.wall2c_shadow_check --frames 500
python -m weilan.lab.wall2c_shadow_check
```

默认 2k 输出摘要:

```text
[observe] M3d centroid LOO score=9/8
[observe] M4b centroid strong=4 nonfail=4
[check] shadow_semantic_zero_displacement: PASS
[check] deterministic_shadow: PASS (150 frames)
[check] shadow_report_nonvacuous: PASS

-- shadow assignment flips --
  abstain_to_assign      337
  assign_to_other        130
  same_type              13249
-- score delta --
  mean=0.004606631 p50=0.0 p95=0.039570428 max=0.142470591
-- adopt gate preview --
  m3d=True m4b=True semantic_zero=True needs_flip_review=True
RESULT: PASS - centroid recall representative measured in shadow
```

世界拆分:

```text
Leipzig stream: total=13671; same_type=13207; abstain_to_assign=335;
assign_to_other=129; near_boundary_flips=335; p95_delta=0.038718935.
M3d centroid LOO: 9/10, pass line 8/10.
M4b centroid: strong=4, nonfail=4, pass line strong>=2 and nonfail>=3.
```

### 变异演练输出

```text
[self-test] clone_scorer_rejected: PASS (bad input rejected)
[self-test] flip_count_tamper_rejected: PASS (bad input rejected)
```

两颗牙分别证明:

- V1 退化成 member-avg 复制品时,`scorers 真不同` 会失败。
- 人为错置翻转计数时,summary consistency 会失败。

### 未决问题

- Shadow 的三条硬门(M3d/M4b/三库零位移)均达标,但真实 Leipzig 前缀出现
  467/13716 个 assignment 翻转,其中 337 个为 abstain→assign,130 个为 assign→异簇;
  adopt 前必须做翻转 review,不能直接切主链。
- near-boundary flips=335,主要解释 abstain→assign;`assign_to_other=130` 需要看
  是否集中在标点/噪声 surface 或清晰义项乱翻。
- `score_delta p95=0.03957,max=0.14247`;centroid V1 不是近恒等替换。若翻转 review
  不干净,下一站应转 V2(top-k 精查 / symbolic 代表 / centroid shortlist + exact
  refine),而不是 adopt。
- Adopt 仍需另立 `WALL-2c-adopt` 工单;本站未切主链,未持久化 centroid。
