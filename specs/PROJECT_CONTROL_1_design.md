# PROJECT-CONTROL-1 设计(当前行动路由的薄指路牌 · MVP)

状态:**已实现并通过全网(2026-06-21);分支 `feature/project-control-1`**。基点取当前
HEAD(`feature/m6b-overmerge-preflight-0`)而非 master——`entry_check_module` 指向的
preflight check 尚未合 master,off-master 会令 `find_spec` 失配(详 §16)。

修订史(2026-06-21):
- 一轮 review:硬修四处(A5 `expected_spec` 存在性、A8 现实锚、umbrella 名称语义、
  single-current 作用域)。
- 二轮 review:全面砍到 MVP(10 态→5 态;A1–A9+B1→5 检查;去
  `objective`/`boundaries`/route 节点 status/`regression_protected`/B1)。
- **三轮 review:实施前收紧四处**——① `entry_gate`→`entry_check_module`,判定改
  `importlib.util.find_spec`(定位不执行、避免顶层副作用)+ 限格式 `weilan.lab.*_check`;
  ② 按状态恢复最小工单约束(in_progress/verification_pending/completed 必须有权威 spec);
  ③ 收紧受控字段(`reason` 枚举、pred/next 形状、站名 sanity、spec 路径仓库内);
  ④ 两处表述精确化(entry-check 是定位器非"已通过"凭证;名单总长线性增长)。

归属:文档治理站,**不属于任何实验路线**;独立于进行中的
`M6B-OVERMERGE-OBSERVATION-1`(§2)。

性质:它是仓库根目录下的一张**当前指路牌**,不是第六本账。只建"当前该做什么"的薄
索引 + 5 项机器守卫。**不产生实验数字/裁决/过程叙事**,不推进 OBSERVATION-1,不碰
信号侧与本体器官。

## 1. 一句话目标

新增薄文件 `PROJECT_CONTROL.json`(根)+ 检查 `weilan/lab/project_control_check.py`
(入 run_all),让冷启动 agent **不必先读数百行历史**,只读一个文件即知:当前站 /
状态 / 上一站 / 下一站 / 哪个名字不能当当前站 / 权威 spec 与入口检查在哪。其余事实
各归原位(STATE/ROADMAP/DECISIONS/specs/lab),**只做路由,不做第二真相源**。

直接动机(机械漂移已咬过人):本轮对话中另一 agent 把审判链**总站名**当成了下一具体
站名——极薄路由正是为拦这种错而存在。机器无法替代人工的判断漂移整理,人工也无法
持续保证机械漂移不复发;故**薄自动路由 + 定期人工校准**,不是二选一(§7)。

## 2. 为什么独立成站(不混进实验工单)

治理规则变更与实验站同提交会污染实验 provenance——"只观察不干预"的站若同时在改"实验
怎么被治理",判决清白被搅浑。故本站只动治理设施,**绝不碰 OBSERVATION-1 的 scene/
指标/runner/信号侧**;OBSERVATION-1 另站设计运行,本站不依赖、不阻断它。

## 3. MVP 范围:回答什么 / 暂不做什么

**回答(七问的机械内核)**:当前站、状态、上一站、下一站、不可作当前站的名称、
权威/预期 spec、入口检查。

**暂不做(等真咬人再加;现在加 = 概念优先,违宪法第 2 条)**:
- 复杂生命周期状态机(转移规则);
- `allowed/forbidden` 行为列表——对 agent 行为无法真验证,真护栏在站点 spec 与站点
  自己的 check 里(如 OBSERVATION-1 必须拒绝输出 verdict),不在指路牌;
- 强制 predecessor/successor 状态组合(B1 路由不变量);
- `objective` 自由文本字段——去掉它,指路牌**无任何叙事落脚点**(义务读 spec 取目标);
- `entry_check_module` 的 `regression_protected` 对账(nice-to-have,非已发生的 bite);
- 多余文档间联动(只保留不可省的:§6)。

## 4. 文件 schema(`weilan_project_control_v1` · 扁平 MVP)

根目录 `PROJECT_CONTROL.json`。**全字段皆受控**(枚举/路径/名称),无自由文本 →
结构性无法长成叙事。落地内容(反映 2026-06-21 真实现状):

```json
{
  "schema_version": "weilan_project_control_v1",
  "current_station": "M6B-OVERMERGE-OBSERVATION-1",
  "status": "ready_for_design",
  "authoritative_spec": null,
  "expected_spec": "specs/M6B_overmerge_observation_1_design.md",
  "predecessor": "M6B-OVERMERGE-PREFLIGHT-0",
  "next_station": "M6B-OVERMERGE-COUNTERFACTUAL-1",
  "entry_check_module": "weilan.lab.m6b_overmerge_preflight_0_check",
  "non_current_names": [
    { "name": "M6B-OVERMERGE-FALSIFICATION-1", "reason": "umbrella_only" }
  ]
}
```

字段语义:

- **`current_station` 作用域**:只跟踪**主实验/产品路线**的当前站;并行治理/维护/诊断
  工作(如本 PROJECT-CONTROL-1 站自身)不占 `current_station`。故实现本站期间它仍是
  OBSERVATION-1——主实验未推进,我在建指路牌而非推进实验。
- **`status`**:取自 5 值枚举(§5 参数申报),受控词表,非状态机。
- **`authoritative_spec` 非空 → 已落盘权威 spec,必须存在、应被读取执行**;为空 →
  `expected_spec` 是待创建目标,不尝试读取(`ready_for_design`/`blocked` 常态,非缺文件)。
  **按状态强制**:`in_progress`/`verification_pending`/`completed` 必须有非空且存在的
  `authoritative_spec`(§5 #3)——开工阶段不得无权威工单。
- **`predecessor` / `next_station`**:字符串或 `null`(下一站未定/分叉时不硬编线性后继)。
  `current_station` 不得等于二者(防自指/复制粘贴错)。
- **`entry_check_module`**:前置检查入口的**定位器**,值为 `weilan.lab.*_check` 模块名;
  判定用 `find_spec`**定位、不执行**(§5 #4)。**是否通过由运行回执决定,本控制文件
  不声称它当前已通过。**
- **`non_current_names`**:声明"不可作当前站"的名称;`reason` 取枚举
  `{umbrella_only, superseded, alias_only, legacy_name}`(全受控,无自由文本)。角色中立
  命名——避免把将来"被取代旧名"误塞进 "umbrella_only"(重犯名称错位)。
- **spec 路径(`authoritative_spec`/`expected_spec`)**:必须是仓库内 `specs/*.md`;
  **禁绝对路径、禁 `..`**(§5 #3)。

## 5. 五项机器检查(`project_control_check.py`)+ 参数申报

宪法第 1 条:每项检查都必须演示能失败(§10 杀死测试逐项配对)。

1. **`well_formed`**:JSON 可解析;`schema_version` 已知;必备字段在;
   `status ∈ STATUS_ENUM`;`predecessor`/`next_station` 为字符串或 `null`;
   `current_station` ≠ `predecessor` 且 ≠ `next_station`;所有站名(current/pred/next/
   `non_current_names[].name`,非 null 时)匹配 `NAME_PATTERN`;
   `non_current_names[].reason ∈ NON_CURRENT_REASON`;
   `current_station` 不命中任一 `non_current_names[].name`(防总站名当当前站——本站直接动机)。
2. **`current_station_present`**:`current_station` 非空字符串。
3. **`spec_paths_safe_and_required`**:`authoritative_spec`/`expected_spec`(非 null 时)
   必须是仓库内 `specs/*.md`、无绝对路径、无 `..`;`expected_spec` 只验**父目录存在 +
   格式**(文件缺失不判红,`ready_for_design` 常态);**按状态**:
   `status ∈ {in_progress, verification_pending, completed}` 时 `authoritative_spec`
   必须非空且文件存在;`{ready_for_design, blocked}` 时可为 null(非空则必须存在)。
4. **`entry_check_module_resolves`**:`entry_check_module` 匹配 `weilan.lab.*_check`,
   且 `importlib.util.find_spec(...)` 能**定位**它。
   ⚠ **精确:`find_spec` 只定位、不 import、不执行顶层代码**——`import_module` 会跑模块
   顶层(preflight check 顶上 `from weilan.lab.m6b_overmerge_preflight_0 import ...` 即会
   执行);且 `find_spec` 对一个能定位的 check 不去执行其 `output_dir.exists()`,故不会因
   缺 gitignored 工件而在 fresh clone 上误红。格式限 `*_check` 防填一个可定位的标准库
   模块(如 `os`)误绿。
5. **`state_anchor_matches`**:`STATE.md` 的 `<!-- project_control:station=X -->` 锚
   == `current_station`(用既有注释锚机制,不 scrape 散文)。

**参数申报(实现前钉死)**:

```text
SCHEMA_VERSION      = "weilan_project_control_v1"
STATUS_ENUM         = {ready_for_design, in_progress, verification_pending, completed, blocked}
SPEC_REQUIRED_WHEN  : status ∈ {in_progress, verification_pending, completed}
ENTRY_CHECK_MODULE  : 格式 weilan.lab.*_check;判定 importlib.util.find_spec(定位,不执行)
NON_CURRENT_REASON  = {umbrella_only, superseded, alias_only, legacy_name}
SPEC_PATH           : 仓库内 specs/*.md;禁绝对路径、禁 ".."
NAME_PATTERN        = ^[A-Za-z0-9][A-Za-z0-9-]*$   # 宽松 sanity,非 canonical(站名历史异构,强格式会误杀)
RUN_ALL_COUNT       : fast 34→35 / perf 7(不变) / full 41→42
  # 只加 project_control_check 入 FAST;preflight_check 读 gitignored 工件、fresh clone
  # 必失败,结构性不入网——故不取 "36/7/43"。
```

## 6. 接缝(只保留不可省的联动)

- **run_all 注册**:`project_control_check` 入 `FAST_CHECKS`(纯文件 + find_spec,网络无关、秒级)。
- **套件数锚(一次性,非每站)**:`CLAUDE.md`/`STATE.md` 的
  `<!-- doc_check:run_all_fast=34 perf=7 full=41 -->` → `35/7/42`,否则 doc_check 红。
- **STATE 锚**:`STATE.md` 顶部加 `<!-- project_control:station=... -->` 供 #5 比对。
- **CLAUDE 启动协议**(精确化,不诱导读不存在的 spec):
  ```text
  2. 读 PROJECT_CONTROL.json(当前站/状态/入口)
  3. authoritative_spec 非空 → 读取执行;为空 → expected_spec 是待创建目标,不读取
  ```
- **CLAUDE 契约表**:加一行 `PROJECT_CONTROL.json`(当前路由指路牌)。CLAUDE 100→~106 行,
  不触 120 顶。
- **每站转站的边际成本 ≈ 改两处一行**:`PROJECT_CONTROL.json` 滑动窗口 + `STATE.md` 锚;
  套件数锚/CLAUDE 只在增删检查时动,非每站。目标控制在分钟级。

## 7. 它不替代什么 / 不会变成什么(立论)

- **不替代定期人工校准**:本文件管机械漂移(站名失效、路径断、锚不一致);判断漂移
  (路线是否合理、STATE 是否膨胀、文档职责是否失衡)机器判不了,仍由用户定期喊 agent
  做全局审计。**这件事不该、也无法自动化。**
- **不会变成"STATE 第二"**:`current_station/status/predecessor/next_station/entry_check_module`
  是**滑动窗口**(只描述前/当前/下,**每次维护增量 O(1)**);`non_current_names`
  **总名单随历史名称线性增长**(只增、不回头编辑),但仅保存扁平名称约束(同 `layout_check`
  的 `MOVED_MODULE_PREFIXES`,可维护);**无自由文本字段**。
- **不保证 current 是"对的"**:只验格式良好与机械自洽;"当前站是否真该做"是判断,由人设定。

## 8. 通过线

1. `PROJECT_CONTROL.json` 存在、schema 良好、如实编码现状。
2. `project_control_check.py`:5 项检查在真实文件全 PASS;全部杀死测试 PASS(坏输入被拒)。
3. 入 `run_all` FAST_CHECKS;`--jobs 4` fast 全绿(35),`--all` full 全绿(42)。
4. `doc_check` 绿:套件数锚 `35/7/42`;`CLAUDE.md` ≤120 行;STATE 锚就位且匹配。
5. 每项检查都演示过会失败(§10);无法变红者不得交付(§9)。

## 9. 降级线(含日落条款)

- **空转 check 必删**:任何检查在 §10 变异下无法变红 = vacuous,删除而非交付(宪法第 1 条)。
- **模型打架即停**:若 route 无法不扭曲地表达一次真实转站,停下留问题、放宽 schema,
  **不强塞线性模型**。
- **日落条款(MVP 退出闸)**:若**连续两个站**发现"维护本控制文件的成本 > 它拦下的
  错误",即删除或降级为纯人工指路牌。指路牌必须始终比它防的错更便宜。

## 10. 杀死测试(变异自测,真实坏路径)

- `schema_version` 改未知值 / 删必备字段 / `status` 写枚举外 / `reason` 非枚举 /
  `predecessor` 写成非串非 null / `current_station == predecessor` / 站名含空格或路径字符
  → #1 必红。
- 把 `M6B-OVERMERGE-FALSIFICATION-1`(总站名)写进 `current_station` → #1 必红(本站直接动机)。
- `current_station` 留空 → #2 必红。
- `status=in_progress` 但 `authoritative_spec=null` → #3 必红(开工无工单);
  **非空** `authoritative_spec` 指向缺失文件 → #3 必红;spec 路径用绝对路径或含 `..` → #3 必红;
  **反证**:`ready_for_design` 且 `authoritative_spec=null`、`expected_spec` 父目录在格式对 → #3 **不红**。
- `entry_check_module` 改成不匹配 `weilan.lab.*_check` 或 `find_spec` 定位失败 → #4 必红;
  填一个可定位的标准库模块(如 `os`)→ #4 必红(格式拦);**反证**:preflight check 名匹配且
  `find_spec` 找到 → #4 绿(证明判 find_spec 定位、非 execute)。
- `STATE.md` 锚与 `current_station` 不一致 → #5 必红。

## 11. 执行边界 + 红线

**新建**:`PROJECT_CONTROL.json`(根)、`weilan/lab/project_control_check.py`、本 spec。
**修改(同一提交)**:`run_all.py`(FAST 34→35)、`CLAUDE.md`(启动协议+契约表+锚 35/7/42)、
`STATE.md`(project_control 锚+套件数锚)、`DECISIONS.md`(裁决:MVP 决策 + entry-check 现实锚)。
**禁动**:本体器官与信号通路;任何实验站逻辑/scene/阈值;**尤其不推进/不改 OBSERVATION-1**;
其他 specs 正文、corpus、legacy。

**红线**:只装路由,不写实验数字/裁决/叙事(违则成重复真相源);无 `boundaries` 行为
check(真护栏在站点);`entry_check_module` 判 `find_spec` 可定位、**非执行、不声称已通过**;
不退役人工校准层;不擅自开分支/commit。

## 12. 交付记录(2026-06-21,Claude 执行)

### 改动清单
- (新建)`PROJECT_CONTROL.json`(根)、`weilan/lab/project_control_check.py`(5 检查 + 初始 14 杀死测试)。
- (改)`weilan/lab/run_all.py`:FAST_CHECKS 34→35(`project_control_check` 紧随 `doc_check`,归治理三件套)。
- (改)`CLAUDE.md`:启动协议插 PROJECT_CONTROL 读取步并重编号(→5 步)+ 契约表加 `PROJECT_CONTROL.json` 行
  + run_all 锚 `34/7/41`→`35/7/42`;实测 **103 行**(≤120,未触 `claude_within_budget`)。
- (改)`STATE.md`:套件数锚 `35/7/42` + 新增 `<!-- project_control:station=M6B-OVERMERGE-OBSERVATION-1 -->`
  站锚 + 最后验证 `41/41(770.1s)`→`42/42(815.8s)`。
- (改)`DECISIONS.md`:追加 PROJECT-CONTROL-1 裁决(MVP 砍裁 + 两条现实锚 + 日落条款 + 分支基点理由)。
- 分支基点:`feature/project-control-1` off 当前 HEAD 而非 master(理由见状态行)。

### run_all 尾部
- `run_all --all --jobs 4` **42/42 绿(35 fast + 7 perf,815.8s)**。
- 治理三件套单跑全 PASS:`project_control_check`(5 检查 + 初始 14 杀死测试)、`doc_check`(锚 35/7/42 对账、
  103 行)、`layout_check`(weilan.lab 80 模块干净导入)。

### 变异输出
- 初始 14 杀死测试全拒坏输入:bad_json / 枚举外 status / `current==predecessor` /
  umbrella 当 current / 非枚举 reason / 站名含空格 / current 空 /
  `in_progress` 无工单 / 绝对路径 /
  `..` 路径 / 非 `*_check` 入口(os) / 入口不可定位 / 锚不匹配 / 锚缺失。
- 后续 Codex 复核补 4 条真实坏路：非字符串 status、非字符串 current、非字符串 reason、
  重复 STATE anchor；总数 18。前三者旧实现可能抛原生 `TypeError`，重复锚旧实现静默取第一处。
- **find_spec 反证**:preflight check 名匹配且可定位(不执行其 `output_dir.exists()`)→ #4 绿,
  证明判定是"定位"而非"执行"——一次性闸无须入网亦不在 fresh clone 误红。

### 未决问题
- 跑一两个站后评估是否补回 `objective` / 更多状态 / `regression_protected` 对账(日落条款反向亦适用)。
- 本分支待项目方决定合并时机;preflight 合 master 后本分支可 rebase,entry-check 自然在 master 解析。

### 后续同日复核
- Codex 补强非字符串字段与重复 STATE anchor 四条坏路，杀死测试 14→18。
- Observation fixture check 入 FAST 后，全网扩为 36/7/43；`run_all --all --jobs 4`
  43/43 通过（509.5s）。这是后续站扩网，不反写本治理站原始 35/7/42 交付事实。

裁决归 DECISIONS、事实归 STATE;本文件不复述验收输出,不接收运行后反向改写判据。
