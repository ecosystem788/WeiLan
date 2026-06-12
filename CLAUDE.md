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
2. `python -m weilan.lab.run_all` —— 全套回归,当前唯一主门禁。
3. 读 STATE.md;动工前对照 ROADMAP.md 与 DECISIONS.md。
4. 不要从 legacy/ 或 logs/ 启动,除非任务就是考古。

## 三区地图

```text
weilan/                    本体(微澜的器官;禁止 import lab/legacy,机器强制)
  kernel/                  动力学权威(守恒竞争/压力/崩溃/重组);
                           其长期边界见 kernel/KERNEL-PRINCIPLE-CONTRACT.md
  language_ingress/        语言入口:词表/分词/occurrence/标记词表/分布画像/角色规则
  semantic_competition/    竞争层:跨句复现 + 多步槽竞争
  wir/                     结构核心(object/relation/event/guard/state/dump),
                           沉积站(M3)审计后启用为记忆 schema
  lab/                     实验室:考卷+验证器+layout_check+doc_check+run_all
legacy/                    阁楼:旧代码与旧文档,勿 import,勿引用为现状
corpus/                    语料数据(42 句受控语料,见 corpus/README.md)
specs/                     工单与考前申报:站点设计/通过线/执行边界
theory/                    理论文献(参考)
logs/                      编年日志,logs/YYYYMMDD.md,只增
```

## 方法宪法(全程适用)

1. 可证伪优先:先造能杀死主张的测试,再做主张;每个检查必须演示过它会失败。
2. 不为概念建造,只为问题建造:形式在问题咬人的车站长出(WIR 于 M3,帧于 M3/M4)。
3. 标签永不进入信号通路(机器强制;含 LLM 生成的标签——洗白即违规);
   全语料单一全局配置;留一法为主数字(规模化后改 k 折/留出)。
4. 回归网只增不减;每站交付附变异演练(真实坏路径,走真实管道)。
5. 死刑线提前写入 ROADMAP,触发即停,不找借口。

## 文档契约(各归其位;机器能回答的不写,只指)

| 文档 | 职责 | 纪律 |
|---|---|---|
| CLAUDE.md | 入口:地图/协议/宪法/契约/资源 | 百行级;改动须过 doc_check |
| STATE.md | 已测真相:能力数字、裁决、开放缺口 | 只写测量结果;数字与 lab 一致(doc_check 校验) |
| ROADMAP.md | 目标形态、器官图、M1-M7、死刑线 | 计划可改;完成与否以 lab 为准,不以文档为准 |
| DECISIONS.md | 裁决账本 | 只增不删;每条带日期与证据指针 |
| logs/ | 编年过程记录 | 只增,按日;不作真理来源 |
| theory/ | 理论参考 | 非规范;取件须经工程验证 |
| corpus/README.md | 数据出处与构成 | 随数据走 |
| specs/ | 工单与考前申报:站点设计、通过/降级线、参数申报、执行边界 | 实现前写明;修订必须留痕并指向 DECISIONS;完成事实归 STATE,裁决归 DECISIONS,不替代 lab |
| legacy/README.md | 阁楼门牌与回收候选 | 勿 import |
| REPOSITORY_TREE.md | 目录树快照 | 由提交流程自动生成,不许手改,不作真理来源 |
| kernel/KERNEL-PRINCIPLE-CONTRACT.md | 内核长期边界契约 | 命名例外;改动等同改理论核心 |

## README 政策

模块契约写在模块 docstring(代码即文档,验证器扫描的就是源文件,与代码同生死);
包级说明用 `__init__.py` docstring。README 形式仅存于:数据目录(corpus)、
阁楼门牌(legacy)。其余位置不再新建 README。

## 资源

- 语料:`corpus/controlled_small_semantic_corpus_20_6/corpus.json`(42 句,五组对比)
- 嵌入选型(M2 接入用):`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`(未安装,
  适配器一行可换,见 lab/ablation_20_8e.py 的 provider 接缝)
- 环境:Python 3.9 / Windows;本体零外部依赖
