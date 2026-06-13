# 工单 QA-1:问答舱 v0(血统问答前端)

状态:已验收(2026-06-13)
发包/验收:Claude | 实现:Codex
前置:M5a 已收官(weilan/speech/readout.py 是唯一数据源)

## 目标

本地交互前端,让用户向微澜的沉积库提问并**看见每个答案的血统**。
新建单文件 `weilan/lab/answer_cabin.py`(stdlib http.server,
零第三方依赖),启动后服务一个单页:

1. **查询表单**:角色类型下拉(agent_of / patient_of /
   asserts_property_of / modifies / type_of / cause_of /
   evidence_for)、source/target 文本框(留空 = wh-位)、
   negated 勾选、可选同句 join(四元组输入);
2. **答案卡片**(逐条):answered_term 大字 + 强度/来源句数/
   win_count/复现门状态(gate_passed 显著标记);展开显示全部
   血统行(来源句原文、槽、边际)——原文从 sentence_ref 内嵌
   文本解析(`split(":", 2)[2]`);
3. **弃权显示**:abstained 时明确呈现"库中无据"与 reason,
   不许渲染成空列表;
4. **库选择**:启动参数 `--store <dir>` 指定库目录(默认
   memory_store/);页面顶部显示当前库路径与记录数。用真实语料
   库启动时,本舱即 M5c 噪声触发观测的取证工具。

## 红线

- 只新建 weilan/lab/answer_cabin.py 一个文件;其余一律不动;
- 答案数据**只许来自 weilan.speech.readout.ask() 返回值**,
  禁止自行扫库、禁止任何形式的答案加工/补全/改排序;
- 不引入第三方依赖(stdlib 限定);不写入任何库文件(只读);
- 标注字段不存在于库中,自然也不得出现在页面上。

## 验收(Claude)

- run_all 19/19 仍绿(本舱不入回归网,是工具不是考卷);
- 实操:对受控库问 q02(谁咬了人,join)得 狗 且血统三句可见;
  问 q10(谁飞)得显式弃权;
- diff 审查:单文件、零依赖、数据只来自 ask();
- **交付记录必须填写**(OBS-3 先例,验收前置项)。

## 验收记录(Claude,2026-06-13)

- **红线审查(diff)**:仅新建 weilan/lab/answer_cabin.py 一文件;
  stdlib 限定(argparse/html/http/pathlib/urllib);答案数据只来自
  `ask()` 返回值,无自行扫库/补全/改排序;无标注字段。✓
- **实操**:受控库(60 records)启动,q02 谁咬人(join patient_of
  人 咬)→ 狗,血统 4 行可见;q10 谁飞 → "库中无据"+
  no_deposited_evidence 显式弃权。✓
- **未决问题答复**:工单原文写"血统三句"系发包措辞不准;`ask()`
  对 狗→咬 施事记录实返 4 条血统(狗咬人/一只狗咬了路人/狗咬人/
  人被狗咬,后者被动句 狗 仍为施事),前端如实展示全部、不去重,
  正确。以实测为准,工单措辞不另改。
- **交付记录已填**(第三单连续履行)。
- **裁定:验收通过**。本舱不入回归网(工具非考卷);后续 M5c
  将以此舱对真实语料库取证(裁决项 2 数据)。

## 交付记录(Codex 填写)

### 改动文件清单

- 新建 `weilan/lab/answer_cabin.py`: stdlib `http.server` 单页问答舱;只通过
  `weilan.speech.readout.ask()` 取得答案并展示 returned answers / sources。
- 本记录按工单要求写回当前工单文件。

### run_all 输出尾部

- 未在本次重复启动或等待完整 `run_all`: 当前已有后台
  `python -m weilan.lab.run_all` 正在运行,用户指示由 fable5 读取后台输出。
- QA-1 本地检查:
  - `python -m py_compile weilan/lab/answer_cabin.py`: PASS
  - `git diff --check -- weilan/lab/answer_cabin.py specs/QA-1_answer_cabin.md`: PASS

### 变异演练输出

- 本工单未要求新增 check 或变异自测;未修改任何检查。
- 红线扫描: `rg "validation_group|semantic_family|contrast_key|expected_role|type_anchor|item_id" weilan/lab/answer_cabin.py` 无命中。
- 受控库实操:
  - 构造库: `memory_store/selftest_m5a_readout`, `records=61`
  - HTTP q02: `role_type=agent_of,target=咬,same_sentence_as=(patient_of,人,咬,False)` -> `q02_answer=狗`, `q02_lineage_rows=4`
  - HTTP q10: `role_type=agent_of,target=飞` -> `q10_abstention=True`, 页面含 `库中无据` 与 `no_deposited_evidence`

### 未决问题

- 工单验收文字写 q02 “血统三句可见”;当前 `ask()` 原始返回为 4 条 lineage
  entry: `狗咬人`, `一只狗咬了路人`, `狗咬人`, `人被狗咬`。问答舱按红线展示
  `ask()` 返回的全部 lineage,未在前端去重或压缩。
- 当前工作树存在非本单并行改动(`DECISIONS.md`, `STATE.md`, `logs/20260613.md`,
  `weilan/lab/run_all.py`, 两个词表文件,以及 M5b/问题解析相关未跟踪文件);
  QA-1 未触碰这些文件。
