# ROADMAP — 目标形态与里程碑

计划可改;完成与否以 lab 为准。死刑线提前写明,触发即停。

## 目标形态:结构语义生物

一个以结构而非权重承载经验的语言生物:把语言当观察来摄入,把经验当结构
来沉积;每条"信念"有血统可查、有证据可审;语义不是标注出来的,是在反复
竞争中胜出而沉淀的;持续地活着(帧流),而不是被逐次调用;可以使用 LLM
和嵌入作感觉器官,但永远不让它们替自己思考。

相对 LLM 的三个可检验的存在理由:
1. 信念透明——任何语义结构可追溯到产生它的句子、竞争和证据分项;
2. 不重训的持续学习——沉积代替梯度,学新不忘旧;
3. 有界自治——守卫和审计长在身体里,能力每长一寸,免疫系统跟一寸。

## 器官图

```text
感官      文字入口(已有);库=观测仪器;远期多模态
本能      闭类标记词表 + 内核动力学法则(先天偏置)
心脏      kernel:证据仲裁/差异放大/崩溃重组(weak_edge,M2 决战)
记忆      WIR-schema 持久沉积:身份+血统+强度;召回=压力        ← 已建(M3),规模墙仍在
语义      吸引子=跨语料反复胜出的结构;类型分裂自分布而来        ← 已起步(M3),M6b 审判中
帧流      连续生命循环:显现→竞争→沉积→下一帧条件              ← 已建(M4),可恢复
言语      从结构读出的回答(结构化 + 自然语言问句)              ← 已建(M5),生成式复述未建
免疫      lab:可证伪检查/审计/消融,与器官同步生长(持续)
自调节    手调参数移交微澜内部调节                              ← 远期(M7)
```

## 里程碑

| 站 | 内容 | 通过线 | 死刑线/降级线 |
|---|---|---|---|
| M1 泛化 | 全新内容词句子零样本考 | 规则+画像迁移,句法组保持高分 | 不迁移=学到样本非规律,规则层回炉 |
| M2 仲裁 | 真嵌入作有界证据入竞争;句法-主题冲突局;交付观察舱 | C 臂在冲突局胜过线性加权 B 臂 | **内核死刑线**:输且修不好→内核降级为可选放大器,理论核心承压 |
| M3 沉积 | WIR-schema 持久记忆、复现阈值、跨次积累、类型分裂 | 多义 5/10→8/10;重启后知识仍在 | 积累不改善判断=吸引子假说承压 |
| M4 帧流 | runtime 复活为调度器;语料流;召回影响下一帧 | 第一个真闭环:前文改变后文理解 | —(工程站) |
| M5 言语 | 结构化问答,从沉积结构读出答案 | 对已读语料问答准确率 | —(工程站) |
| M6a 涌现起点 | 语料千级(2-5k);在线类型形成首测 | 分层收敛苗头:沉积结构开始接管 | —(观测站) |
| M6b 坍缩死刑线 | 语料 10⁶(全量 Leipzig) | 高频层达峰-坍缩-收敛(预言见 CORPUS-2) | **理论死刑线**:高频层结构数线性增长不衰减→"竞争-崩溃产生语义"被证伪,触发停止规则 |
| M7 自调节 | 校准参数移交内部机制 | 开放研究,无承诺 | — |

M1–M5 工程(月级,已完成);M6 科学(成败未知);M7 研究。
**M6 前置**:TYPE-FORMATION-ONLINE(类型形成在线化)已完成 append-only 主路径；
collapse/regroup（坍缩/重组）不是预设必建器官，只能由 M6b 反事实证据授权。
**规模口径校准(2026-06-13)**:原表"M6=千级"与 CORPUS-2 预言量程
(10⁶-10⁷)漂移,据用户裁决分层 M6a(千级)/ M6b(10⁶),与 CORPUS-2 对齐。
**M6b 断桥路线(2026-06-21 起,执行中)**:failure attribution、floor repair、
CROSSDOMAIN-CORPUS-1/2/3、OVERMERGE-PREFLIGHT-0/1、`M6B-OVERMERGE-OBSERVATION-1/2`、
`M6B-OVERMERGE-LABEL-AUDIT-0`、`M6B-OVERSPLIT-ATTRIBUTION-0` 均已完成。
**M6B-OVERMERGE 伞已完成任务并改名 M6B-SENSE-WALL(2026-06-25)**:疑似 overmerge 经 label audit →
干净语料重造(CORPUS-2/3)→ OBSERVATION-2 证明正式现场 `suspect_overmerge=0`,真实病理是
sense-wall / oversplit / order-sensitivity;ATTRIBUTION 进一步证明 oversplit 与 overmerge 是同一旋钮
两端(symbolic 是"防混义的墙"),无单一标量权重兼得"同义聚"与"异义不混"。主线问题遂从"append-only
要不要 collapse"改写为"有没有可达的 label-free 分义信号能聚而不混"。该问题已由
`M6B-SENSE-WALL-REACHABILITY-1/2` 两个预注册只读可达性反事实收口为 C(signal_insufficient):
append-only 未定罪、问题移交上游感觉器官(embedding/分词/表示),不在类型层硬建 collapse。旧
`M6B-OVERMERGE-COUNTERFACTUAL-1`(overmerge 解焊框架)已 superseded。详 `PROJECT_CONTROL.json`、
`DECISIONS.md` 与 `specs/M6B_sense_wall_reachability_1_design.md` /
`specs/M6B_sense_wall_reachability_2_design.md`。

**M6B-SENSE-WALL 线已终结(2026-06-26):REACHABILITY-1/2 两个预注册 label-free primary 皆 exit C。** R2 后
只读审计把主病灶逼到**上游 unit debt**——力/流 是绑定语素、只活在复合词(推力/执行力/河流/主流)里,字级
tokenizer 劈碎复合词、令结构信号退化为噪声(谓词-论元 93% 指向单字/标点),分段后真句法角色即涌现。**裁定:这次
sense-wall 很大部分是"绑定语素×字级单元"放大的实验性硬墙,非本体墙;append-only 未定罪、结构原理未证伪**(详
DECISIONS 2026-06-26)。**转向:回 M6b 预注册死刑线(10⁶ 高频层结构数斜率是否衰减),用"铁棒敲规模"代替"针扎
力"。** 路线:`M6B-PERF-STABLE-BASE-1`(纯语义无关性能地基 + run_all/30-36 等价门;接外部成熟语料的 corpus
adapter 仅只读 staging)→ 规模粗语义站(成熟**词级**/句段级原生语料,10k→100k→1M,**硬锚死刑线 + 粗分类打赢
frequency/random null**,不做氛围地图;raw-char 仅退化基线)。**WIR 分层 carrier(build-later)**:词级 occurrence
竞争、语素级 carrier 经 `contains_morpheme` 受益,是日后正确处理 力 这类语素的架构答案,现不做。UNIT-AUDIT 窄站
不开。

**转向二(2026-06-26):scale-first 暂停,改"机制先行"。** 独立核查 weilan/kernel/(并以 step0_audit 活体复核)证守恒
竞争-崩溃-重组环**已建**(existence/cycle/collapse_regroup_path,强制 max_q↓/effective_count↑/entropy↑/q守恒/trace弱
保留),但 online_type 与 type_carrier 均不接它——"collapse 由 M6b 证据授权才建"的死锁化解,缺口是**接线非建造**。
`M6B-SCALE-DEATHLINE-PILOT-1`(design_draft,从未冻结)暂停:append-only 基质对赌注不可判。新站
`M6B-SENSE-COLLAPSE-PILOT-1` 把义项接上 kernel 崩溃环,小语料测产不产出真结构(J1 不回弹/J2 自读出自稳/J3 双基线),
只消费 kernel 不重写;规模/MDL/跨域守恒耦合由信号挣得后另立。**死刑线措辞不变,仅操作化改为机制先行。** 详
`DECISIONS.md`(2026-06-26)、`specs/M6B_sense_collapse_pilot_1_design.md`。

**转向三(2026-06-27):嵌入退场 → 结构编码主线。** SENSE-COLLAPSE-PILOT-1 J3(i) 显示单 surface full 未胜 append-only
(deflation-leaning);CROSS-SURFACE-BUDGET-PRECHECK-0 v0=representation_debt(句级嵌入 4/6 多义边界分不开)。靶心从
"修嵌入"转为"用微澜自己的关系结构替嵌入":原生编码 = 可审计稀疏关系图(WIR object/relation),相似=关系重叠非稠密
cosine;嵌入退场扳机 = structure-only 可分性随 N 追平 blended(交汇=退场刻度,永不交汇=创世命题证伪);编码与 kernel
预算是一个机制两半(编码出底料、λ 定粒度)。两站:`M6B-STRUCTURE-ENCODING-PROBE-0`(底料+三档谱 N 曲线诊断,只刻画不挑
粒度)→ `M6B-GLOBAL-BUDGET-GRANULARITY-PILOT-1`(λ 定粒度+提议-确认退场;deflation gate 必随行)。同日回归网分层裁定:
本体只增不减、实验/站验证结题下架(FAST 43→31)。详 `DECISIONS.md`(2026-06-27)。

**转向三实测收口(2026-06-27):冻结特征族未挣到 PILOT。** STRUCTURE-ENCODING-PROBE-0 用显式预分词 72 probe、
Leipzig 1M 句背景、original+2 seed、1M→16M token 测 per-occurrence PPMI/IDF 二阶稀疏关系：g1 暴露/支持不足，
g2/g3 AUC 始终约 0.50–0.54、终点 0/6 surface 过硬门，裁为 flat-dead。故原计划的
`M6B-GLOBAL-BUDGET-GRANULARITY-PILOT-1` **不获授权**，`next_station=null`。若继续结构编码，须另开新特征族 fork；
不得在本站事后调权重/粒度。详 `DECISIONS.md` 同日末条与 `specs/M6B_structure_encoding_probe_0_design.md` §11。

## 概念回归点(取自 theory/,只取承重件)

- **WIR**(theory/WIR.md):目的活着,旧形式已废。作为持久语义记忆的 schema
  于 M3 回归:身份(内容元组签名)+血统+审计;wir 核心是种子,接入前按
  20.8 标准逐件审计;其约束清单逐条转成会失败的检查。
- **感知帧**(theory/感知层和感知帧的相关讨论.md):三层拆分正确
  (Sensation/Working/Next-frame)。20.8a 即诚实版 Sensation 层;Working
  帧于 M3 召回侧承重(共在边界),帧流于 M4 成为主循环。

## 工程策略(2026-06-12 议定,裁决见 DECISIONS.md)

**性能**:不提前优化,测到墙再动;lab 报告记录套件耗时以监控蠕变。
已知伤疤:内核步全量重建将在 M3/M4(持久记忆/帧流)撞墙,解法已被旧项目
验证(theory/WIR.md 之 PERF-1b:局部可变更新,33s→3.5s),到站即用。
留一法 O(n²),语料过百句改 k 折或固定留出集,主数字诚实性不损。

**语料注入**:大规模注入必须排在 M3(免疫系统)之后;路径
42 → 200-500(M3 验证沉积)→ 千级(M6)。学习语料(无标注,喂积累)与
考试语料(有标注,只进 lab)永久分家。弃权率(unknown_or_defer 占比)为
扩量期关键指标——对不懂的内容诚实弃权是能力不是缺陷。来源 M3 末议定;
成熟资源候选:分级读物/儿童文学语料、CHILDES 中文、简化百科(学习侧);
成熟树库标注半自动转考题(考试侧,合法)。

**LLM/库进场表**(身份永远是器官,不是大脑):
出题人(M1 起,lab 侧,生成带标注考题)→ 嵌入证据(M2,有界场证据,
sentence-transformers,网络安装已获批)→ 分词器 jieba(随扩量,观测仪器,
回环/OOV 检查照旧把关)→ 解析/复述证据(M2 验证仲裁机器之后)→ 嘴
(M5 后,只把结构化答案润色成流利文本,不决定内容)。
红线:LLM 产物进考试侧合法,进信号侧非法——让 LLM 标注学习语料再喂给
本体 = 标签洗白,违宪法第 3 条,与手写答案同罪。

**前端**:观察舱随 M2 交付——lab 侧静态 HTML,渲染 q 轨迹、优势分项、
画像表、复现表、审计结果,用于亲见仲裁战,不模拟人格。对话前端绑定
M5,围绕"每个答案可展开其血统"设计(信念透明的杀手级演示)。

## 反目标

不做聊天壳子;不承诺 AGI 时间表;不把"意识"放上里程碑——造不出会为它
失败的检查的东西不进计划。可测前件是:闭环、积累、泛化、自调节。
