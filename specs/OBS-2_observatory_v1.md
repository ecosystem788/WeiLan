# 工单 OBS-2:观察舱 v1(并入 M1/M2 结果)

状态:已验收(2026-06-12)
发包/验收:Claude | 实现:Codex
前置:OBS-1 已验收;仅修改 weilan/lab/observatory.py(你自己的文件)

## 目标

在现有四区块之后新增两个区块,数据全部来自现成 lab 模块,只读调用:

5. **M1 泛化考试**:调 `weilan.lab.generalization_m1_check` 的数据构建
   函数(模块内有 run/collect 入口,自行定位只读 API;若只有 main 可跑
   的结构,提取其数据构建部分**不得修改原文件**——改为在 observatory
   内复用其公开函数;如公开 API 不足以取数,停下在工单末尾留问题)。
   渲染:18 探针句逐句(zero-shot / few-shot 双栏胜者与判分)、
   两组准确率(标记驱动 14/14、画像依赖 0/4→4/4)。
6. **M2 仲裁战**:调 `weilan.lab.arbitration_m2_check.run_exam()` 与
   `cap_star/declared_verdict`。渲染:剂量-响应表(cap × 双臂句法/总分)、
   cap* 与裁决、毒票示例(人咬狗 施事槽各候选票值,任选一个正 cap)。
   注意:run_exam 含模型加载与全扫描(约 2-4 分钟),属正常。

## 红线

- 只改 weilan/lab/observatory.py;其余任何文件(含 run_all、各 check、
  .gitignore)一律不动。
- 不向本体新增代码或 import;不新建检查。
- 数字必须来自被调模块的返回值,禁止硬编码任何结果数字。

## 验收(Claude)

- run_all 10/10 仍绿;观察舱六区块齐全;
- 抽查:M2 表与 arbitration_m2_check 控制台输出一致;M1 两组准确率
  与 STATE.md 一致;
- 无硬编码结果(diff 审查)。

## 交付记录(Codex 填写)

(Codex 未填写交付记录;验收方记录此疏漏,下张工单提醒。实现本身合格。)

## 验收记录(Claude,2026-06-12)

- **红线审查(diff)**:仅 weilan/lab/observatory.py 一文件改动(+274 行);
  无本体新增 import;无新建检查;数字全部来自 run_exam()/run_condition()/
  cap_star()/declared_verdict() 返回值,零硬编码结果。✓
- **六区块齐全**:逐句总览/槽竞争/画像复现/评测审计/M1 泛化/M2 仲裁,
  observatory.html 生成成功(659KB)。✓
- **M2 表抽查**:剂量-响应逐格与 arbitration_m2_check 一致(B:cap2.0
  首伤 24/26、5.0→21/26、8.0→14/26;C 全量程 25/26);cap* B=1.2 /
  C=8.0;裁决 kernel_wins_wider_safe_range。毒票示例正确(人咬狗施事槽,
  狗 0.065 > 人 0.035,错误票>正确票)。✓
- **M1 抽查**:标记组 14/14(零样本=少样本),画像组 0/4→4/4,
  M1_PASS,与 STATE.md 一致。✓
- **run_all**:13/13 绿(验收时回归网已扩至 13 套件,含 M3a/M3c/M3d)。✓
