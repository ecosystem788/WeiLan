# 工单 QA-1:问答舱 v0(血统问答前端)

状态:待领取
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

## 交付记录(Codex 填写)
