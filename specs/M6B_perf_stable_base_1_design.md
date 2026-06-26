# M6B-PERF-STABLE-BASE-1 设计（回 M6b 10⁶ 死刑线前的语义无关稳定地基）

状态：**考前申报冻结；实现已完成（adapter / robustness / single-N profile harness），但残余 N^1.5 scaling 归因未在本站完成，移交下一站规模站（2026-06-26 follow-up 修订）**。

归属：

```text
M6B-SENSE-WALL 线已终结（REACHABILITY-1/2 皆 exit C；主病灶=upstream unit debt，详 DECISIONS 2026-06-26）
→ M6B-PERF-STABLE-BASE-1（本站：纯语义无关性能 / 只读地基 + 等价门，给规模站装牢柄）
→ 规模粗语义站（成熟词级语料，10k→100k→1M，硬锚 M6b 死刑线 + 粗分类打赢 null）
```

性质：本站是**回 M6b 预注册死刑线（10⁶ 高频层结构数斜率是否衰减）前的稳定地基**。**只动"语义无关"的承载/
速度/规模能力**，由**等价门**逐位证明语义产出不变；**不解死刑线、不重做 WALL、不碰语义入口与单元选择**（后者
属规模站）。"针的任务完成了，先给铁棒装牢柄；柄不牢，敲规模会反震。"

证据指针：

- SENSE-WALL 终结裁决：`DECISIONS.md`（2026-06-26）；路线：`ROADMAP.md`（M6b 段，死刑线）
- 已做的性能线（不重做）：`specs/M6a_perf_wall_design.md`（WALL-0..5 总纲）及 WALL-0/1a/1b*/1c/1d/1f/2a/2b/2c/3b
  各 spec；入网 perf 套件见 `weilan/lab/run_all.py` 的 `PERF_CHECKS`
- 存储 / 帧流主链：`weilan/memory/store.py`、`weilan/runtime/scheduler.py`、`weilan/wir/`
- 当前行动路由：`PROJECT_CONTROL.json`

## 1. 一句话目标

在**不改变任何语义产出**（`run_all --all` 全网与受控地板 30/36 逐位等价）的前提下，把微澜**承载与续跑能力**
推到能跑 10⁴→10⁵→10⁶ 规模实验的稳定地基：① 接外部成熟语料的**只读 corpus adapter（staging）**；② 大跑
的 checkpoint/resume/manifest 加固；③ 提供 single-N profile harness 作为后续规模站的仪器雏形。本站**未完成**
残余 `N^1.5` scaling 归因，不声称已经把 storage_cost 与 structure_growth 在规模上分开。

## 2. 回答什么 / 不回答什么

回答：哪些规模成本是**语义无关、可 perf 消除**的，本站消除并以等价门证明零漂移；外部成熟语料能否被**只读**
接入并登记其原生单位/格式；大跑能否无损续跑。

不回答：微澜能不能在规模上识别（粗）语义（=规模站 + M6b 死刑线）；高频层结构数会不会衰减（=死刑线）；
残余 `N^1.5` 的 storage_cost / structure_growth 增长斜率如何拆分（=下一站规模粗语义 / M6b 死刑线准备站）；
语料该用什么单元喂语义主链（=规模站）。

## 3. 现状盘点（先认已做的，免得重做或写空）

WALL-0..3b **大部分已落**：算力画像（非 FLOPS 受限）、sqlite StorageBackend + 影子逐位等价、delta checkpoint、
active window、recurrence 外部化、type-store dirty-surface delta、checksum manifest、recall exact index、numpy
hot path、ONLINE-ADOPT、centroid cache——均有 spec 且 check 入网。**ROADMAP 明记：WALL-1/2/3 已降热点但
未解除 `N^1.5` 规模墙、100k 直接运行仍不可行。**

故本站**真缺口**只有三件，且都语义无关：

```text
A. single-N profile harness（只读仪器雏形；当前归因 uninformative）
B. corpus adapter（只读 staging，接外部成熟语料原格式）
C. 大跑 checkpoint/resume/manifest 加固
```

**不重列、不重做已完成的 WALL 项。**

## 4. 范围（三件，外加 profile 驱动的零漂移微优化）

### A. single-N profile harness（只读，先行；不是 N-scaling 诊断）

当前 `profile_residual_cost` 是 single-N cProfile harness，不是 N-scaling 诊断。它只能提供一次运行中的
auditable category snapshot，且当前 `classify_profile_row` 覆盖太窄，实跑多数成本会落入 `mixed`；因此当前归因
uninformative，不能把 single-N profile 报告当作残余 `N^1.5` 归因结论。

```text
storage_cost      序列化 / IO / 索引 / 对象——候选语义无关成本类
compute_cost      向量 / 浮点 / provider——候选计算成本类
structure_growth  高频层结构数（簇/类型/关系）随 N 的增长斜率——= M6b 死刑线，本站不修
mixed             当前分类器未能解释的残余；本站不得把它硬拆成结论
```

storage_cost vs structure_growth 的增长斜率归因，留给下一站规模粗语义 / M6b 死刑线准备站。规模站正式测
N-scaling 前，必须先拓宽 `classify_profile_row` 的归类覆盖，否则多 N 仍会继承本站的 `mixed` 空表。本文明确：
residual N-scaling attribution deferred to scale station；no claim that storage_cost and structure_growth have been
separated at scale。
机器守卫短语：no claim that storage_cost and structure_growth have been separated at scale；拓宽 classify_profile_row。

### B. corpus adapter（只读 staging）

接外部成熟语料（如 OSCAR/CommonCrawl 派生、Wikipedia、UD 树库、已分词中文、句段/文档语料）**按其原生格式**
读入，登记 `format / native_unit（char/word/token/sentence/paragraph/doc/dep-tree）/ 规模 / 来源 / checksum`
到只读 staging 清单。**严禁触碰语义入口**：不改 tokenizer / scheduler 取词 / role_rules / 不把外部语料喂进
主帧循环。"语料是什么格式就先按什么格式登记，不强行字级化、不统一成自己的完美格式"——真正怎么喂语义由规模站裁。

### C. 大跑 robustness

checkpoint/resume/manifest 加固到能扛 10⁵–10⁶ 长跑：断点无损续跑、manifest 可逐位校验、断电/中断后重跑等价
（沿用 WALL-1b15 checkpoint 与 manifest 家法，向大规模延伸）。

### D. profile 驱动的零漂移微优化（本 follow-up 不执行）

本 follow-up 不重开 PERF 大改，不做多 N scale profile，不按当前 single-N / mixed-heavy 空表推进优化。后续若规模站
拓宽分类器并测出明确语义无关热点，仍须每一处过等价门；不得动已做 WALL 项判据。

## 5. 等价门（语义无关的机器证明，非口头）

任一代码改动须满足，否则拒收：

```text
1. python -m weilan.lab.run_all --all  改前改后 42/7/49 逐位一致；
2. 受控地板 eval_20_8d（30/36 留一/复位）逐位不变；
3. 关键 artifact hash / cluster summary / readout 等价（沿用 WALL correctness-by-equivalence）；
4. 只允许运行时间 / IO / 存储方式 / 内存占用变化，语义产出一个 bit 都不许动。
```

corpus adapter 因只读 staging、不进语义主链，其等价证明=证明它**没有任何写入语义主链的路径**（机器牙）。

## 6. 通过线（可被砍死）

全部满足方可 `perf_stable_base_complete`：

1. B/C 与 single-N profile harness 交付；profile 报告必须自标注 `single_n_harness=true`、
   `n_scaling_attribution_done=false`、`attribution_informative=false`，并明确残余 N-scaling attribution deferred to scale station；
2. **每处代码改动等价门全绿（语义零漂移）**；
3. 实测**性能/规模余量变好**（存储斜率 / 时间 / 内存 至少一项可量化下降），**或**诚实给出"已无语义无关可省"
   的结论（也是有效结果）；
4. corpus adapter 证明为只读、零语义主链写入；大跑续跑等价；
5. mutation self-tests 抓住 §7 坏路。

**砍死线**：任何"要语义漂移才换来的提速"一律拒收；任何把 structure_growth（死刑线信号）当存储低效 perf 修掉
的行为，scope check 必红。**拿不到语义无关的提速，就如实记"无可省"，绝不偷语义换性能。**

## 7. 杀死测试

- 任一改动令 `run_all --all` 或 30/36 出现**一处不等价** → equivalence gate 必红；
- corpus adapter 出现任何写入 scheduler/tokenizer/role_rules/语义主链的路径 → staging-isolation check 必红；
- 用 perf 手段抹掉 / 改变 structure_growth 斜率（冒充"修存储"）→ death-line-untouched check 必红；
- 改 tokenizer / role_rules / semantic scoring / family / collapse / online_type 主参数 → forbidden-organ check 必红；
- 重做 / 改判已完成 WALL 项的判据 → no-rework check 必红；
- 报告宣称提速但等价门未全绿 → unproven-gain check 必红。

## 8. 不做清单

- 不碰 tokenizer / role_rules / semantic scoring / family / collapse / online_type 主参数；
- 不改语义入口与**单元选择**（怎么喂语料归规模站）；corpus adapter 只读 staging；
- **不"解"死刑线**：高频层结构数增长是规模站要**测**的，不是本站要 perf**修**的；
- 不重做 / 不改判 WALL-0..3b；
- 不为提速牺牲任何语义产出；不建 UNIT-AUDIT 窄站；不在本站做规模粗语义判定。

## 9. 实现入口与边界

拟新增 / 扩展（本次申报不实现）：

```text
weilan/lab/m6b_perf_stable_base_1.py        （profile 归因 + 大跑 robustness 验证 + adapter staging 驱动）
weilan/lab/m6b_perf_stable_base_1_check.py   （等价门 / staging 隔离 / death-line-untouched / 无重做 变异牙，入 FAST）
weilan/language_ingress/corpus_adapter.py    （只读 staging / format inventory，零语义主链写入）
```

存储/续跑改动落在现有 StorageBackend / checkpoint / manifest 接缝内，沿用其等价测试。adapter 独立、只读。

## 10. 考前申报结论（2026-06-26）

实验问题、语义无关边界、只读 adapter / 大跑加固 / single-N profile harness、等价门（run_all+30/36 逐位）、
可砍死通过线、死刑线不碰原则、不重做 WALL、杀死测试均已预注册。follow-up 后当前状态：

```text
design_frozen
implemented_adapter_robustness_single_n_harness
n_scaling_attribution_deferred
semantics_neutral_only
equivalence_gated
death_line_untouched
```

本站只给"铁棒装柄"——纯语义无关地基 + single-N profile harness（当前归因 uninformative）；任何需要碰语义、单元、
死刑线判据或残余 N-scaling 归因的问题，停下记未决，留给规模站。命名说明：本站记 `M6B-PERF-STABLE-BASE-1`（回 M6b 死刑线的地基）；若项目方偏好以 `M6C`
作新相位标签，仅改名、不改本设计。

## 11. 执行修订（2026-06-26）

1. 回归网计数不得把 `42/7/49` 写死为永久事实。执行口径为：既有回归网改前改后逐位一致；新增本站 check 单独通过。若当前基线为 42/7/49，则只表达“除新增 check 外原 42/7/49 不漂”，新增后由 `run_all.py` 动态计数。
2. profile 归因输出可审计归因表，至少把主导热点分类为 `storage_cost / compute_cost / structure_growth / mixed`；必要时给区间估计或 qualitative verdict，不强行伪精确百分比。follow-up 校正：当前 profile 是 single-N cProfile harness，不是 N-scaling 诊断；当前归因 uninformative（多数落入 mixed）；不得把 single-N profile 报告当作残余 N^1.5 归因结论。
3. adapter staging 只允许写入 staging manifest / inventory / sample preview；不得生成 FrameStreamScheduler 可直接消费的 records；不得调用 `build_working_frame` / `scheduler.step` / `online_type`。corpus adapter 是码头登记，不是进料口。
4. storage_cost vs structure_growth 的增长斜率归因，留给下一站规模粗语义 / M6b 死刑线准备站；规模站 profile 的前置条件是拓宽 `classify_profile_row`，否则多 N 仍会继承 `mixed` 空表。
