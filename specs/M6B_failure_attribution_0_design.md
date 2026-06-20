# M6B-FAILURE-ATTRIBUTION-0 设计（第 0 站：诊断，不修）

状态：**考前申报已验收，允许实现（2026-06-19）**。
母纲：`specs/M6B_failure_attribution_and_overmerge_falsification_design.md`。
性质：只测不改；逐题反事实归因；输出 FLOOR-REPAIR 与
OVERMERGE-FALSIFICATION-1 的串行/合并/阻断裁定。

## 1. 案发现场与补证边界

本站默认输入是既有 30k artifact，而不是默认完整复跑 30k：

- `memory_store/m6b_entry1_probe.json`
- `memory_store/m6b_entry1_floor_breakdown_30k.json`

归因器第一步必须做 artifact sufficiency audit（工件充分性审计），确认：

1. source report 最新 official 点为 30k，floor=`27/36`；
2. breakdown 分组为 attribute `6/10`、reversal `10/10`、
   causal `6/6`、polysemy `5/10`；
3. 失败项集合与 breakdown 一致；
4. 是否已有逐题候选、竞争、画像、类型拓扑、type assignment（类型指派）、
   recall evidence（召回证据）等因果追踪。

若因果追踪不足，默认 verdict 必须为 `blocked_missing_trace`，并给出显式
`--supplement-trace` 命令。只有用户授权的该显式入口可补跑真实 30k；补跑：

- 只增加 lab-side trace；
- 不写主链 store；
- 不改信号侧；
- 不改 `AVG_LINK_THRESHOLD=0.46` / `SPLIT_DELTA=0.125`；
- 不改语料、评分映射或 cohort；
- 补证结果必须与既有 artifact 的 `27/36` 和失败项集合精确同案。

补跑不是新实验生命，只是对既有案发现场补齐不可逆丢失的 trace；若同案校验失败，
不得继续归因。

## 2. 冻结输入与红线

本站冻结：

- `AVG_LINK_THRESHOLD=0.46`
- `SPLIT_DELTA=0.125`
- controlled corpus 内容与评分映射
- 30k source report 的 floor 与失败项集合

禁止修改：

- `weilan/language_ingress/role_rules.py`
- `weilan/semantic_competition/slot_competition.py`
- `weilan/memory/type_clusters.py`
- `weilan/memory/working_frame.py`
- `weilan/memory/online_type.py`
- `weilan/lab/eval_20_8d.py`

历史兜底字符串 `cross-sentence type machinery not built yet` 只能作为 scorer
输出记录，永不得作为因果归因证据。

## 3. 六层定义

每个失败项只能定罪一层；证据不足则阻断，不硬归：

1. candidate generation channel（候选生成通道）：健康画像下仍不生成应有候选；
2. slot competition / winner selection（槽位竞争/胜者选择）：正确候选已存在，
   所需证据齐全，但竞争未选中；
3. type topology / assignment（类型拓扑/指派）：type cluster 的分岛、成员归属或
   当前 occurrence 的 assignment 本身错误；
4. type/recall projection closure（类型/召回投影闭合）：类型或召回证据已存在且
   按既有 M3c/M3d 口径正确，但没有兑现进 winner；
5. real-stream profile drift（真实流画像退化）：保留 records/recurrence/type/recall，
   仅冻结健康里程碑画像即可恢复；
6. scorer coverage distortion（评分覆盖失真）：系统已完成 winner 闭合，内部又有
   足够且正确的 M3c/M3d 类型/召回证据，但正式 scorer 仅因映射覆盖拒绝该 winner。

## 4. 层 6 严格闸门

层 6 仅当以下条件**同时成立**才可定罪：

1. 正确方向的 winner 已经存在，不能是“没有投影进 winner”；
2. winner 与目标 subject 已闭合，只是使用了评分映射未覆盖的 head/surface；
3. type assignment / cluster transfer 按既有 M3c/M3d 口径判对；
4. 扩充 lab-side scorer coverage 后正式题恢复；
5. 不改 winner、不增加候选、不改变竞争、不改变 type topology。

若缺 winner，必须路由层 1/2/4；尤其“系统有正确类型证据但未兑现成 winner”
只能定罪层 4，禁止偷塞给层 6。

## 5. 层 3 / 层 4 分闸

polysemy 项按下列顺序判：

- baseline type assignment/cluster transfer 已正确，但正式 winner 不闭合；
  固定 topology，仅加 lab-side projection 后恢复 → 层 4。
- baseline type assignment/cluster transfer 错误；临时替换目标 surface 的 topology
  后 assignment 变正确，并在同一固定 projection readout 下恢复 → 层 3。
- topology 替换后 assignment 仍错 → 层 3 定罪拒绝，继续查其他层或阻断。
- assignment 正确却归层 3，或 assignment 错误却归层 4，均为红线失败。

projection readout 在层 3/4 对照中必须完全相同；唯一变量是 topology/assignment，
防止把两个层一起换掉后冒充单层因果。

## 6. 逐题证据包

每个失败项输出：

- baseline candidates、slot grouping、winner、defer；
- profile statistics；
- 目标 surface 的 type records、成员与 assignment；
- recalled types / recalled winners / winner recall supports；
- canonical scorer 与 M3c/M3d diagnostic scorer；
- 每个干预的 before/after、目标恢复与非目标位移；
- rejected layers 与拒绝原因；
- convicted layer 或 `inconclusive`。

一次干预只允许替换一个因果层；标签只在 lab scorer / oracle counterfactual 中使用，
不得进入信号路径。

## 7. 串行/合并裁定

- 任一真实 polysemy 失败定罪层 3 或层 4 → `merged`；
- polysemy 全部定罪层 1/2/5/6，且无层 3/4 → `serial`；
- 任一失败 inconclusive、基线不同案、trace 不足或红线失败 → `blocked`。

attribute 若定罪层 1，只登记“可独立先修”；后续修复必须另立站并携带
M1 零位移保护。

## 8. 唯一交付工件

`memory_store/m6b_failure_attribution_0.json`：

```text
baseline
artifact_sufficiency
frozen_constants
failed_items[]
  baseline_trace
  interventions[]
  rejected_layers[]
  convicted_layer
  causal_evidence
group_summary
execution_verdict = serial | merged | blocked
verdict_reason
redline_checks
```

## 9. 杀死测试

1. wrong-layer hard attribution（错层硬归）：把一个正交失败伪报层 3；topology
   干预不恢复时必须拒绝。
2. serial/merged mutation（串/合变异）：
   - 合成 polysemy 候选缺失且 type evidence 不成立 → `serial`；
   - 合成 baseline assignment 正确、projection 恢复 → 层 4 + `merged`；
   - 合成 baseline assignment 错、topology 替换后正确、同一 projection 恢复
     → 层 3 + `merged`。
3. scorer theft（评分器偷罪）：无 winner、只有正确 type evidence 的场景，
   层 6 必须拒绝并路由层 4。
4. threshold tamper（判据篡改）：0.46/0.125 任一位移立即报红。

## 10. 验收线

- artifact-first 默认入口不触发 30k 重放；
- 缺 trace 时明确阻断并要求显式补证；
- 补证与既有案发现场完全同案；
- 9 个失败项各有单层反事实证据或诚实阻断；
- 层 6 严格闸门、层 3/4 分闸和全部杀死测试通过；
- `python -m weilan.lab.m6b_failure_attribution_0_check` 通过；
- `python -m weilan.lab.run_all` 通过；
- 提交前 `python -m weilan.lab.run_all --all` 通过；
- git diff 无信号侧修改。

## 交付记录

### 改动清单

- 新增 `weilan/lab/m6b_failure_attribution_0.py`：默认只审计既有 30k
  artifacts；缺 trace 时输出 `blocked_missing_trace`，只有显式
  `--supplement-trace` 才允许 no-persist 30k 同案补证。
- 新增 `weilan/lab/m6b_failure_attribution_0_check.py` 并纳入 fast tier：
  机器化层 6 严格闸门、层 3/4 分闸、串/合裁定与判据篡改牙。
- 补证采用 WMI 脱离进程；前两次分别因 lab trace 字段错误、会话进程树回收
  未交付，第三次 WMI run exit 0。两次失败均未改信号侧、判据或语料。
- 唯一裁决工件：
  `memory_store/m6b_failure_attribution_0.json`；同案原始 trace：
  `memory_store/m6b_failure_attribution_0_trace.json`。
- 逐题结果：
  - attribute 四项（attr_mod_001/002/003、perturb_attr_red_apple）定罪层 1；
  - poly_fruit_002、poly_fruit_003、perturb_type_apple_sweet 定罪层 6；
  - poly_company_003 定罪层 3；
  - poly_company_002：baseline assignment 错，但既有 topology 替换未恢复，
    单层层 3/4/1/6 均不能定罪，诚实落 inconclusive。
- 最终 `execution_verdict=blocked`：已有层 3 证据表明不能宣告 serial，但因
  poly_company_002 未完成单层因果定罪，也禁止提前宣告 merged。

### run_all 尾部

- 定向：`python -m weilan.lab.m6b_failure_attribution_0_check`
  → `RESULT: PASS`（6/6 causal gates）。
- fast tier（加入本站检查后）：`python -m weilan.lab.run_all --jobs 4`
  → `RESULT: PASS (29/29 fast-tier suites green, 501.8s, jobs=4)`。
- 最终 full gate：`python -m weilan.lab.run_all --all --jobs 4`
  → `RESULT: PASS (36/36 suites green [29 fast + 7 perf], 641.0s, jobs=4)`。

### 变异输出

- wrong-layer hard attribution：baseline assignment 已正确时强指层 3，
  被拒并落层 4。
- serial/merged mutation：候选缺失合成场落 serial；assignment 正确+
  projection 恢复落层 4/merged；assignment 错+topology 恢复落层 3/merged。
- scorer theft：无 closed winner、只有正确 type evidence 时，层 6 拒绝并
  路由层 4。
- threshold tamper：伪造 `AVG_LINK_THRESHOLD+0.01` 与冻结值可区分；真实
  `0.46/0.125` 未位移。

### 未决问题

- `poly_company_002` 不是可合法硬归层 3 的案例：30k 当前 assignment 被
  fruit-majority cluster 吞并（5 fruit / 2 company），但既有 M3c/M3d
  topology 替换未恢复该题；只有固定 projection 能让 scorer 变绿会同时替换
  层 3 与层 4，不能作为单层证据。需另补**只改变 topology/assignment、固定
  projection readout**的定向干预，完成前第 0 站保持 blocked。
- 层 6 三项只表示 scorer coverage 覆盖旧映射未包含的已闭合 winner；不得把
  无 winner 的 company 项并入层 6。
