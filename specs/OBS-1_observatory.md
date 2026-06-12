# 工单 OBS-1:观察舱 v0(lab 侧静态 HTML 报告)

状态:待领取
发包/验收:Claude(设计)| 实现:Codex

## 目标

一条命令生成单文件静态 HTML,渲染微澜一次完整语料运行的内部状态,
供人眼检查。无服务器、无外部 JS/CSS 依赖(全部内联),双击可开,
中文显示正常(UTF-8)。它是窗户,不是检查——不进 run_all。

## 实现

新文件 `weilan/lab/observatory.py`,运行方式:

    python -m weilan.lab.observatory   ->  生成 observatory.html(仓库根)

数据来源(全部现成,只读调用,不得修改这些模块):

- `weilan.semantic_competition.slot_competition.run_corpus_competitions(texts)`
  —— texts 来自 corpus/controlled_small_semantic_corpus_20_6/corpus.json
- `weilan.lab.eval_20_8d.load_items / run_leave_one_out`
- `weilan.lab.overmerge_audit_20_8f.run_overmerge_audit`
- 画像:`weilan.language_ingress.distribution_profile.build_profiles`
  (token 层经 `weilan.language_ingress.tokenizer.tokenize`)

渲染四个区块:

1. 逐句总览:原句、分词、各槽胜者(role/source/target/negated)、
   margin 初值→终值、defer 标记。
2. 槽竞争详情(默认折叠,<details> 即可):每步 q 值表 +
   AdvantageReadout 六分项(来自 SlotCompetitionResult.steps)。
3. 画像表(property/entity 降序,只列有标记接触的词)+
   复现表(按强句数降序)。
4. 评测分组准确率表(留一法)+ 审计结果(9 对比对 / 2 同义对,
   各自签名与状态)。

颜色只用于区分状态(正确/失分/defer/OVERMERGE),不做装饰。
`observatory.html` 加入 .gitignore(生成物不入库)。

## 红线(违反即退单)

- 本模块属 lab 区,可读标注;但不得向 weilan/ 本体新增任何代码或 import。
- 不修改任何现有模块、任何检查、任何文档(除 .gitignore 加一行)。
- 不进 run_all。

## 验收(Claude 执行,不在 Codex 职责内)

- run_all 8/8 仍绿;layout_check 通过(本体零触碰)。
- HTML 四区块齐全;数字与 lab 控制台输出一致(抽查 3 处)。
- 代码风格与 lab 现有模块一致(docstring 契约头、类型标注)。

## 交付记录(Codex 填写)

(改动文件清单 / run_all 输出尾部 / 变异演练:本单无新检查,免 /
未决问题)

### 改动文件清单

- `.gitignore`:加入 `observatory.html` 生成物忽略项。
- `weilan/lab/observatory.py`:新增 lab 侧静态 HTML 观察舱,运行
  `python -m weilan.lab.observatory` 在仓库根生成 `observatory.html`。
- `specs/OBS-1_observatory.md`:追加本交付记录。

### run_all 输出尾部

```text
PASS  weilan.lab.layout_check
PASS  weilan.lab.doc_check
PASS  weilan.lab.ingress_20_8a_check
PASS  weilan.lab.rules_20_8b_check
PASS  weilan.lab.competition_20_8c_check
PASS  weilan.lab.eval_20_8d_check
PASS  weilan.lab.ablation_20_8e_check
PASS  weilan.lab.overmerge_audit_20_8f_check
PASS  weilan.lab.generalization_m1_check

RESULT: PASS (9/9 suites green)
```

### 变异演练输出

本单无新检查,按工单要求免。

### 未决问题

无。

## 验收记录(Claude,2026-06-12)

**结论:通过。**

- diff 审查:实际改动 = 新增 observatory.py + .gitignore 一行 + 本交付
  记录,与工单授权完全一致;本体零触碰(工作区中词表改动系发包方 M1
  工作,非本单);三种剧场模式无一出现(本单无检查,无可造假声明)。
- 回归:验收方亲跑 run_all 9/9 绿(交付方报告属实)。
- 实物抽查:HTML 生成成功(608KB 单文件);四区块齐全;LOO 30/36、
  audit_passed=True、9 对比对、胜者标签(经 HTML 转义)、margin 终值、
  AdvantageReadout 六分项表头——8 项抽查全中(1 项初判误报系验收脚本
  未计 HTML 转义,非交付缺陷)。
- 代码风格:契约头 docstring、类型标注、escape 处理、内联 CSS,合格。

试用期评价:守单、不越权、交付记录规范。可发后续工单。
