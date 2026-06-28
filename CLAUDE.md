# 微澜 (WeiLan)

结构语义生物实验体:以结构而非权重承载经验的语言智能。语言作为观察摄入,
经验作为结构沉积;每条语义有血统可查;语义 = 跨语料反复胜出而沉淀的吸引子。
LLM/嵌入可作感觉器官,永不替它思考。

- 目标形态与里程碑(含死刑线):ROADMAP.md
- 当前已测真相(数字与裁决):STATE.md
- 重大裁决账本:DECISIONS.md
- 理论文献(仅供参考,非规范):theory/

## 启动协议

1. 读本文件(新会话自动加载)。
2. 读 `PROJECT_CONTROL.json`(当前站/状态/上下站/入口检查);`authoritative_spec`
   非空则读取执行,为空则 `expected_spec` 为待创建目标、不读取。
3. `python -m weilan.lab.run_all` —— 日常快网(快层 31 套件,网络无关;
   `--jobs 4` 并行约 2.78x,默认串行);**提交/推送前必跑
   `python -m weilan.lab.run_all --all`**(全网 38 套件,主门禁)。
   <!-- doc_check:run_all_fast=31 perf=7 full=38 -->
   回归网:本体-regression 只增不减;实验/站验证 suite 结题下架(DECISIONS 2026-06-14 / 2026-06-27)。
4. 读 STATE.md;动工前对照 ROADMAP.md 与 DECISIONS.md。
5. 不要从 legacy/ 或 logs/ 启动,除非任务就是考古。

每站工作法(全程):考前申报入 specs/(先于运行)→ 写器官 → 写考卷
(带变异自测)→ 入 run_all → STATE/DECISIONS/logs 同站同提交。

## 三区地图

```text
weilan/                    本体(微澜的器官;禁止 import lab/legacy,机器强制)
  kernel/                  动力学权威(守恒竞争/压力/崩溃/重组);
                           其长期边界见 weilan/kernel/KERNEL-PRINCIPLE-CONTRACT.md
  language_ingress/        语言入口:分词/词表/标记词表(含标点·疑问闭类)/
                           分布画像/角色规则/嵌入 provider(+持久缓存)
  semantic_competition/    竞争层:跨句复现 + 多步槽竞争
  memory/                  记忆(M3):沉积记录/持久库/类型聚类/召回工作帧/复现门
  runtime/                 帧流(M4):调度器——观察→竞争→沉积→召回影响下一帧
  speech/                  言语(M5):从沉积结构读出答案(结构化 + 自然语言问句)
  wir/                     结构核心(object/relation/verifier/state/dump);
                           M3b 审计采用为记忆 schema(spine 系暂置)
  lab/                     实验室:考卷+验证器+layout_check+doc_check+run_all
legacy/                    阁楼:旧代码与旧文档,勿 import,勿引用为现状
corpus/                    语料数据(受控考试+学习+真实切片,见 corpus/README.md)
specs/                     工单与考前申报:站点设计/通过线/执行边界(ls 见清单)
theory/                    理论文献(参考)
logs/                      编年日志,logs/<YYYYMMDD>.md,只增
```

## 方法宪法(全程适用)

1. 可证伪优先:先造能杀死主张的测试,再做主张;每个检查必须演示过它会失败。
2. 不为概念建造,只为问题建造:形式在问题咬人的车站长出(WIR 于 M3,帧于 M3/M4)。
3. 标签永不进入信号通路(机器强制;含 LLM 生成的标签——洗白即违规);
   全语料单一全局配置;留一法为主数字(规模化后改 k 折/留出)。
4. 回归网只增不减;每站交付附变异演练(真实坏路径,走真实管道)。
5. 死刑线提前写入 ROADMAP,触发即停,不找借口。

## 执行守则(所有 agent:Claude / Codex / 其他)

规则一套,按**工作模式**分、不按身份分:
- **执行 spec 工单**:设计已在考前申报定;只动工单列出的文件;工单未写明的设计决定,
  停下在 spec 末尾留问题,不自行发挥。
- **被授权设计**(用户委托或写考前申报):按方法宪法设计,产出归 specs / DECISIONS。

补充铁律(余者见方法宪法):不删文件、不动 legacy/、不擅自 git commit(项目方定);
交付记录入该 spec 末尾四节(改动清单 / run_all 尾部 / 变异输出 / 未决问题),
不灌 DECISIONS/STATE、raw 转储归 logs。

## 文档契约(各归其位;机器能回答的不写,只指)

| 文档 | 职责 | 纪律 |
|---|---|---|
| CLAUDE.md | 入口:地图/协议/宪法/执行守则/契约/资源 | 百行级(doc_check 限行数);不写站点细节;改动须过 doc_check |
| STATE.md | 已测真相:能力数字、关键指标、开放缺口 | 每站至多一小段;裁决只指 DECISIONS 不复述;不贴验收输出(doc_check 校验);数字与 lab 一致 |
| PROJECT_CONTROL.json | 当前行动路由指路牌:站/状态/前后站/受限名/入口检查 | 薄索引非历史账;只装路由,不写数字/裁决/叙事;过 project_control_check |
| ROADMAP.md | 目标形态、器官图、M1-M7、死刑线 | 只写未来路线与死刑线;不追每站完成细节;完成与否以 lab 为准 |
| DECISIONS.md | 裁决账本:裁了什么 + 为什么 | 只增不删;每条带日期 + 证据指针;不复述完整验收输出(doc_check 校验) |
| logs/ | 编年过程流水 + 命令输出(可详细) | 只增,按日;详细但不作真理来源 |
| theory/ | 理论参考 | 非规范;取件须经工程验证 |
| corpus/README.md | 数据出处与构成 | 随数据走 |
| specs/ | 单站档案:设计/边界/通过线/参数申报/交付记录 | 实现前写明;修订留痕指向 DECISIONS;交付记录=策展摘要+指针(raw dump 归 logs);裁决归 DECISIONS、事实归 STATE;不替代 lab |
| legacy/README.md | 阁楼门牌与回收候选 | 勿 import |
| REPOSITORY_TREE.md | 目录树快照 | 自动生成,不许手改;只作快照不参与解释;不作真理来源 |
| weilan/kernel/KERNEL-PRINCIPLE-CONTRACT.md | 内核长期边界契约 | 命名例外;改动等同改理论核心 |
| 微澜过程代码文件备份/ | 废弃开发线历史记录 | 非规范,勿引用为现状 |

## README 政策

模块契约写在模块 docstring(代码即文档,验证器扫描的就是源文件,与代码同生死);
包级说明用 `__init__.py` docstring。README 形式仅存于:数据目录(corpus)、
阁楼门牌(legacy)。其余位置不再新建 README。

## 资源

- 考试语料:`corpus/controlled_small_semantic_corpus_20_6/corpus.json`(42 句,
  五组对比);学习语料/真实切片/旧料门牌见 corpus/README.md
- 嵌入器官:`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
  **已安装,M2 起在用**;provider 接缝在 weilan/language_ingress/embedding_provider.py;
  向量持久缓存 memory_store/embedding_cache.json(gitignored,可重建,跨考卷共享)
- 记忆/帧流落盘:memory_store/(gitignored 生成物,可由语料重放重建)
- 环境:Python 3.9 / Windows;本体零强制外部依赖
  (嵌入缺失则降级 hash_fallback,管道仍可导入;前端为 lab 侧可选)
