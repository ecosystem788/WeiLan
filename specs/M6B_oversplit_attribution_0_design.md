# M6B-OVERSPLIT-ATTRIBUTION-0 设计（OBSERVATION-2 oversplit 的最小旋钮归因探针）

状态：**implemented / formal_run_complete（2026-06-24）**。

归属：

```text
M6B-OVERMERGE-OBSERVATION-2（completed：suspect_overmerge=0、16 oversplit + 7 order-sensitivity）
→ M6B-OVERSPLIT-ATTRIBUTION-0（本站：归因，不定罪）
→ 据结果分叉：
   A. calibration repair（重校在线类型器阈值/权重）
   B. segmentation repair（CORPUS-3 分词现场）
   C. merge/alias/consolidation counterfactual（聚而不混的二层反事实）
   D. order-invariance counterfactual（顺序不变性反事实）
```

性质：本站是**只读、lab-side 的归因探针**。在 OBSERVATION-2 同一冻结现场、同一 700×4 occurrence
流上，用受控的 `(W_EMBEDDING, W_SYMBOLIC, threshold)` 重放在线类型形成，只测“OBSERVATION-2 的
oversplit 形态在最小旋钮变动下是否塌缩”，据此把 oversplit 的成因归到“symbolic/分词/阈值校准伪影”
还是“append-only 真碎片化”。**本站不审 append-only 是否有罪**，不改任何系统器官，不建
merge/alias/collapse/regroup，不进入 COUNTERFACTUAL 裁决，只产出一份归因报告。

证据指针：

- 前站结果与潜伏缺陷：`specs/M6B_overmerge_observation_2_design.md`（§7.3 / §18）
- 裁决：`DECISIONS.md`（2026-06-23 OBSERVATION-2 完成、2026-06-24 复核裁定）
- 冻结现场：`memory_store/m6b_overmerge_preflight_1/`
- 在线类型器：`weilan/memory/online_type.py`（`_blended` / `_assign_one`）
- 校准常量：`weilan/memory/type_clusters.py`（`W_EMBEDDING=0.7` / `W_SYMBOLIC=0.3` /
  `AVG_LINK_THRESHOLD=0.46`）
- 当前行动路由：`PROJECT_CONTROL.json`

## 1. 一句话目标

在 OBSERVATION-2 同一冻结现场、同一 700×4 occurrence 流上，只改 `(W_EMBEDDING, W_SYMBOLIC,
threshold)` 三个旋钮、其余一切不动，测 OBSERVATION-2 sealed 的 oversplit 形态是否经得起“最小旋钮
归一”——以此判定 oversplit 主因是 symbolic 项 / 分词 / 阈值的校准错配，还是 append-only 的真碎片化。

## 2. 本站回答什么 / 不回答什么

本站只回答：

1. `baseline_replay`（0.7/0.3/0.46）能否复现 OBSERVATION-2 的 oversplit / singleton 形态；
2. 归一去掉 symbolic 项（1.0/0.0/0.46）后，`singleton_rate` 是否显著塌缩；
3. 塌缩时 `mixed_island_count` 是否随之升高（即 symbolic 项是否是当前的“防混义墙”）；
4. symbolic 权重从 0→0.3（每点归一）时，碎片化与混义如何此消彼长；
5. 上述形态在四 order 间是否仍有顺序敏感。

本站不回答：

- append-only 机制最终有罪 / 无罪；
- OBSERVATION-2 的 23 条 sealed suspects 谁该被 freeze / split / merge；
- 是否该建 merge / alias / collapse / regroup；
- tokenizer 该怎么改、阈值该定多少（本站只给归因证据，不落实修复）；
- 任何 COUNTERFACTUAL 四类最终 verdict。

`no_calibration_artifact` 只表示本站未观察到旋钮塌缩，不等于 append-only 有罪，也不构成机制定罪。

## 3. 现场与复用边界（五条写死，任一越界即 blocked）

### 边界一：只读 lab-side

本站**不改 runner、不改 OBSERVATION-2 正式 frozen scene、不重跑正式 OBSERVATION-2、不触发
PREFLIGHT-1 重冻**。OBSERVATION-2 spec §4（runner 改动即须重冻）对本站不适用——因为本站不动
OBSERVATION-2 runner 与其 scene。本站只**读取** PREFLIGHT-1 冻结现场与 CORPUS-3 order 文件、**在
内存中**重放在线类型形成、把结果写进**本站独立报告目录**。

- 启动须冷读 PREFLIGHT-1 scene 并复验 `scene_fingerprint == 787813b1...`（OBSERVATION-2 现场）；
  漂移即 blocked。
- 必须用与 OBSERVATION-2 相同的真实 embedding provider 与缓存，无 fallback。
- 输入必须是 OBSERVATION-2 同一四 order × 700 occurrence 流（同集合、同序列，逐 order
  `input_order_sha256` 复验）。
- 不写入、不覆盖 `memory_store/m6b_overmerge_observation_2/` 任何文件，不写入 PREFLIGHT-1 现场。

### 边界二：三臂必须俱全

```text
baseline_replay          W_EMBEDDING=0.7  W_SYMBOLIC=0.3  threshold=0.46
semantic_only_renorm     W_EMBEDDING=1.0  W_SYMBOLIC=0.0  threshold=0.46
semantic_only_same_scale W_EMBEDDING=0.7  W_SYMBOLIC=0.0  threshold=0.46
```

第三臂 `semantic_only_same_scale` 必须保留：它专门证明“只关 symbolic 而不归一”会把有效门槛抬到
`0.7·cosine ≥ 0.46 → cosine ≥ 0.657`，是错误实验。缺第三臂即 blocked。

### 边界三：sweep 每点必须归一

```text
symbolic_weight_sweep    symbolic ∈ {0.0, 0.1, 0.2, 0.3}；每点 embedding = 1 − symbolic；threshold=0.46
```

即 embedding 随 symbolic 变，**绝不固定 0.7**。任一 sweep 点 `embedding + symbolic ≠ 1.0` 即 blocked。

### 边界四：输出指标至少八项

见 §5，不得只报 `cluster_count`。

### 边界五：禁止动作

见 §10。

## 4. 实验臂与重放口径

每个臂 / 每个 sweep 点，在四 order 各自独立空状态、按 OBSERVATION-2 同一 700 前缀重放在线类型形成
（`OnlineTypeFormer`，只改三旋钮，其余 `MIN_OCCURRENCES=4`、`STABLE_MIN_SOURCES=2` 等一律不动），
在 700 endpoint 计指标。

- 重放只在内存，绝不落系统侧 store，绝不写回器官全局常量；三旋钮经构造参数注入。
- `baseline_replay` 必须与 OBSERVATION-2 sealed 形态一致（见 §8 通过线第 1 条），否则证明重放
  harness 失真 → blocked。
- sense / label 用 CORPUS-3 lab ledger join，且**采用 label-applicable 过滤**（同 OBSERVATION-2 的
  `sense_counts` 口径，**不沿用 `detect_oversplit` 的未过滤潜伏缺陷**，见前站 §18）。

## 5. 输出指标（每臂 × 每 order × 每 surface，并给跨 order 汇总）

```text
singleton_rate                    member_count==1 的簇占比
cluster_count                     簇总数
mean_member_count                 成员数 / 簇数
mixed_island_count                phys>=2 且 abs>=2 的簇数（label-filtered；overmerge 代理）
oversplit_like_count              同 surface+sense 有 >=2 个各 >=2 成员簇的 (surface,sense) 数（label-filtered；oversplit 代理）
order_sensitivity_proxy           上述形态跨四 order 的差异度（如 singleton_rate 极差、sense-island 向量是否跨 order 不一致）
nearest_rival_cosine_distribution 各簇最近邻质心 cosine 的分布（min/median/max + 直方）
cohesion_distribution             各簇 cohesion 的分布
```

## 6. 输出与报告

本站独立报告目录（不与 OBSERVATION-2 混放）：

```text
memory_store/m6b_oversplit_attribution_0/
  attribution_report.json      三臂 + sweep 的全部指标 + 每臂相对 baseline 的塌缩量 + strongest_attribution_hint
  scene_receipt.json           PREFLIGHT-1 现场复验、provider、order hash 回执
  observation_2_crossref.json  baseline_replay vs OBSERVATION-2 已登记摘要形态的对账（含 evidence_unavailable 标记）
  raw/                         必要的逐簇明细（大物件，gitignored，可由重放重建）
```

report 是策展事实，不是 raw dump；必要的逐簇明细写入
`memory_store/m6b_oversplit_attribution_0/raw/`，`logs/` 只记录命令、摘要、hash 与结论（大物件进
memory_store，可引用摘要与 hash 进 logs / STATE / DECISIONS）。report 只描述，不裁决、不建议修复动作。

## 7. 分叉判定证据（本站只给排序证据，不预设阈值、不替下一站判案）

本站**不预设固定百分比**作为“显著塌缩 / 明显冒出”的判据，以免后续 AI 自造标准。判定以 report 中
`baseline_replay → semantic_only_renorm` 的**相对变化排序**呈现；本站只在报告里标记一个
`strongest_attribution_hint`（最强指向下列哪个情形），**是否真正进入 A/B/C/D 由下一站设计裁定**。

读 `semantic_only_renorm`（归一，`cosine ≥ 0.46`）相对 `baseline_replay`：

1. **`singleton_rate` 相对塌缩、且 `mixed_island_count` 不升** → 指向 oversplit 是 symbolic / 分词 /
   阈值**校准伪影**（提示 A 重校准 / B 分词）。
2. **`singleton_rate` 塌缩、但 `mixed_island_count` 相对升高** → 指向 symbolic 项是当前**防混义的墙**，
   缺“聚而不混”的二层机制（提示 C：聚而不混的反事实重设计，不沿用旧 overmerge 解焊动作集）。
3. **`singleton_rate` 不塌、碎片与 `order_sensitivity_proxy` 仍在** → 指向 append-only 碎片化是
   **真机制病**，扛住了最小旋钮（提示以 merge / alias / consolidation 为靶的反事实，必要时叠加 D 顺序
   不变性）。

`semantic_only_same_scale` 只作对照：若它与 baseline 同样碎、而 `semantic_only_renorm` 塌了，即证明
“unrenormalized 关 symbolic”是抬门槛的错误实验，`strongest_attribution_hint` 不被这条误导。

本站只产出 `strongest_attribution_hint` 与支撑它的排序证据，**不替下一站做 freeze/split/merge 决定，
不输出最终 verdict，也不裁定真正走哪条岔路**。

## 8. 通过线

以下全部满足，本站才可输出 `attribution_complete`：

1. `baseline_replay` 在四 order 700 endpoint 复现 OBSERVATION-2 **已登记的正式摘要形态**
   （committed 文档 STATE / DECISIONS，不依赖 gitignored 原始证物）：`suspect_overmerge=0`、
   `oversplit_like_count=16`、`order_sensitivity_proxy` 与 7 条 sealed order-sensitivity **同方向**
   （力 弱 / 流 强）。若本地存在 `memory_store/m6b_overmerge_observation_2/sealed_suspects.jsonl` 则
   逐条 crossref；不存在则只做摘要级复现并在报告记 `evidence_unavailable`。**摘要级复现不一致仍
   → blocked（重放失真）；逐条 crossref 因 gitignored 证物缺失而跳过，不算失败**；
2. 三臂俱全且参数精确，sweep 每点归一（`embedding + symbolic = 1.0`）；
3. PREFLIGHT-1 `scene_fingerprint` 复验一致、provider 无 fallback、四 order input hash 一致；
4. 八项指标对每臂 × order × surface 完整，跨 order 汇总在；
5. 全程未写入 OBSERVATION-2 / PREFLIGHT-1 现场，未改任何系统器官与主参数；
6. mutation self-tests 全抓对应坏路；
7. 报告只含归因证据，无 counterfactual verdict、无修复动作、无 merge/collapse 推荐；
8. 情形判定（§7 三选一）只依 §5 指标，不引新魔数。

本站通过只表示我们拿到了一份“oversplit 成因归因证据”，据此再决定走 A/B/C/D 哪条岔路。

## 9. 杀死测试

- sweep 某点 `embedding` 固定 0.7（未归一）→ renormalization check 必红；
- 缺第三臂 `semantic_only_same_scale` → arm-completeness check 必红；
- 用 unrenormalized 关 symbolic（0.7/0.0/0.46）冒充 `semantic_only_renorm` → arm-identity check 必红；
- `baseline_replay` 与 OBSERVATION-2 **已登记摘要形态**（`suspect_overmerge=0` / `oversplit_like_count=16`）
  不一致 → replay-fidelity gate 必 blocked；缺 gitignored `sealed_suspects.jsonl` 只记
  `evidence_unavailable`，不算失败；
- 写入 / 覆盖 `memory_store/m6b_overmerge_observation_2/` 或 PREFLIGHT-1 现场 → read-only check 必红；
- 改 online_type 主参数（`MIN_OCCURRENCES` / `STABLE_MIN_SOURCES` / 三旋钮以外）或 tokenizer
  → forbidden-mutation check 必红；
- `oversplit_like` / `mixed_island` 用未过滤 label 计数 → label-applicability check 必红
  （不复制 `detect_oversplit` 的潜伏缺陷）；
- 报告出现 `candidate_action` / `freeze` / `split` / `merge` / final verdict → phase-boundary check 必红；
- scene / provider / order hash 漂移 → scene gate 必 blocked。

## 10. 不做清单

- 不修 tokenizer、不改 CORPUS-3；
- 不改 online_type 主参数的**全局值**（`AVG_LINK_THRESHOLD` / `W_EMBEDDING` / `W_SYMBOLIC` /
  `MIN_OCCURRENCES` / `STABLE_MIN_SOURCES`）——三旋钮只在本站重放的**局部副本**里变，绝不写回器官；
- **不做“只置 `W_SYMBOLIC=0` 而不归一”当作纯语义实验**（那是 `cosine ≥ 0.657` 的抬门槛陷阱，本站
  用第三臂专门钉死它）；
- 不改、不重跑 OBSERVATION-2 runner 与 frozen scene，不触发 §4 重冻；
- 不建 merge / alias / collapse / regroup；
- 不执行 freeze / split / lineage isolation；
- 不推荐 Counterfactual 动作，不输出最终 verdict；
- 不把 `subdomain_hint` 当语义真值；
- 不据本站结果直接改 OBSERVATION-2 §8 病理定义或通过线。

## 11. 实现入口与边界

拟新增（本次申报不实现、不运行）：

```text
weilan/lab/m6b_oversplit_attribution_0.py
weilan/lab/m6b_oversplit_attribution_0_check.py
```

正式命令：

```text
python -m weilan.lab.m6b_oversplit_attribution_0
python -m weilan.lab.m6b_oversplit_attribution_0_check
```

`m6b_oversplit_attribution_0_check` 提供不依赖 gitignored 报告的 tiny fixture 与上述变异牙，加入
FAST；本站重放若有规模则长跑部分不入日常 run_all。实现复用 `OnlineTypeFormer` 的重放机制，但三旋钮
经构造参数注入，绝不改器官全局常量；scene gate、read-only 隔离与 phase boundary 与 OBSERVATION-2
同源思路但独立模块。

## 12. 考前申报结论（2026-06-24）

实验问题、只读边界、三臂、归一 sweep、八项指标、三分叉判定、通过线与杀死测试均已预注册。当前状态：

```text
design_frozen
implemented
formal_run_complete
strongest_attribution_hint = symbolic_is_sense_wall
no_verdict
```

本站只审 OBSERVATION-2 的 oversplit 是否经得起最小旋钮归因；不审 append-only 是否有罪。后续实现站
按“写器官 → 写考卷（带变异自测）→ 入 FAST → 运行 → 写归因报告 → 更新 STATE/DECISIONS/路由”推进；
任何需要改系统器官、tokenizer、CORPUS-3 或 OBSERVATION-2 判据的问题，必须停下记为未决，不在本站扩站。

## 13. 交付记录（正式运行完成，2026-06-24）

### 改动清单

- `weilan/lab/m6b_oversplit_attribution_0.py`：只读旁路探针。lab 侧 `ReplayFormer`（实例级 blend 权重，
  器官全局常量不动）+ `CaptureFormer`（每 order 捕获一次 occurrence 流）；capture-once + 按 order 断点
  续跑；scene gate、八项指标（label-filtered）、baseline fidelity gate、三分叉 hint、report 相位边界。
- `weilan/lab/m6b_oversplit_attribution_0_check.py`：tiny fixture + 6 颗变异牙，入 FAST（回归网 40/7/47）。

### 运行与验证

- 真实 provider、PREFLIGHT-1 scene gate 通过（`787813b1...`），只读、不触 OBSERVATION-2 / frozen scene、
  不触发 §4 重冻。
- baseline（0.7/0.3）逐位复现 OBSERVATION-2 已登记摘要（`oversplit_like_total=16` / `mixed_island_total=0`）；
  本地 crossref 对上 sealed 16 oversplit + 7 order-sensitivity；capture-once 裸路径与全-scheduler 路径逐位一致。
- `strongest_attribution_hint = symbolic_is_sense_wall`。归一 sweep（symbolic 0.3→0、embedding=1−symbolic）：
  `singleton_rate_mean` 0.904 / 0.820 / 0.726 / 0.690，簇总 1222 / 997 / 794 / 632，mixed island 0 / 2 / 2 / 5；
  sense-wall 主在 力（renorm 力 mixed 4 / 流 1）；对照臂 `0.7/0.0`（未归一）最碎（singleton 0.936）。
- 报告 `memory_store/m6b_oversplit_attribution_0/attribution_report.json` SHA-256
  `23a063fc3b2e12f2bf10f5353bc18364ea5d48e2f6e9d2250acb53f1b3ed6d43`（gitignored，可重放重建）。

### 变异输出

`python -m weilan.lab.m6b_oversplit_attribution_0_check` 6 颗牙全 PASS：arm 归一 / 完整 / 身份（拒非归一
sweep、拒缺对照臂、拒 `0.7/0.0` 冒充 renorm）、surface_metrics fixture、label-applicable 过滤（不继承
`detect_oversplit` 缺陷）、baseline fidelity gate（拒 oversplit≠16 / mixed≠0）、report 相位边界（拒 verdict /
candidate_action / 越界 hint）、三情形 hint 判定。

### 未决问题

- 本站只给 `strongest_attribution_hint`，不裁决路线；A/B/C/D 由下一站设计裁定。证据指向 C（聚而不混的
  二层反事实），但维持 / 重设 COUNTERFACTUAL 靶子属 ROADMAP / DECISIONS 级，由项目方拍板。
- sweep 显示无单一标量权重兼得“同义聚”与“异义不混”——这是“需要二层机制”的可证伪证据；但二层机制的
  具体形态未设计，且 KERNEL §11 禁类型层自建 collapse，须投影内核裁。
- `detect_oversplit` 潜伏缺陷（OBSERVATION-2 §18）本站未触发（采 label-filtered 计数）；其修复仍待下次
  OBSERVATION 重跑。

裁决归 DECISIONS、事实归 STATE、raw dump 归 `memory_store/.../raw`；本节只留策展摘要与证据指针，不得在
运行后反向改写病理定义或通过线。
