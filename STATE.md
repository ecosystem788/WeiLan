# STATE — 已测真相

最后验证:2026-06-21,`python -m weilan.lab.run_all --all --jobs 4` 41/41 绿(770.1s)；
另有 `python -m weilan.lab.m6b_overmerge_preflight_0_check` 专站检查通过。
回归网已分层(快层 34 默认 / 性能层 7 / `--all` 全网 41;只增不减但分层,见 DECISIONS);
<!-- doc_check:run_all_fast=34 perf=7 full=41 -->
日常跑快层,提交/推送前跑全网。本文件只记录测量结果;就绪与否问 lab,不问本文件。

**当前进度**:M1–M5 全站通过(工程站完成,牌桌见各节);CORPUS-2 真实
语料已入库并预注册涌现预言。**M6a 规模探针已完成,10k 质量地板失败,
M6b direct path blocked**;性能墙换代(M6a-PERF-WALL)进行中;
WALL-1c→POST-WALL-1C 复测→WALL-1d(checksum manifest)均收官;WALL-1f row-diff 少写 70%但反慢,
WALL-1g 两次 snapshot replay 又证无安全 SQL shape 胜过 surface rewrite;store 写形态刀收口。
**M6b-ENTRY-1 高频层入场探针完成 + 10k baseline**(sqlite WALL-1 backend、逐位等价 json、脱离会话 exit 0):
cohort 资格三层(marker/标点/V1_PRE10K 闭类)锁 50 内容词,10k official 四件事 PASS
(cohort 干净 / 候选 50≥20 / floor 30/36 / marker_null_sentinel passed),per_occ baseline 0.68236;30k official=quality_corruption(floor 27/36)但 content_forecast 副审计显**域词收敛
苗头**(per_occ→0.535、A 域锚 0.421<B 泛化 0.504、内容预测逐词印证);store ~N^1.5、100k 不可行。
**M6B-OVERMERGE-PREFLIGHT-0 已完成并 ready**：真实跨域工件、production 冻结现场、四顺序
runner 路径、完整 36 题 scene baseline 与后续 schema 均已通过；下一站只允许进入
`M6B-OVERMERGE-OBSERVATION-1`，尚无 overmerge verdict。
M7 自调节(开放研究)。下方"能力"表为 20.8d 基线
(多义 5/10),其后各站记演进(多义经 M3c 升 9/10 等),勿把基线当现状。

<!-- doc_check:loo_overall=30/36 verdict=kernel_weak_edge -->

## 能力(20.8d 留一法评测,42 句受控语料 · 基线)

| 组 | 留一法 | 复位 |
|---|---|---|
| 施受反转(含被动/把字) | 10/10 | 10/10 |
| 因果方向(含推测陷阱) | 6/6 | 6/6 |
| 属性对比+否定 | 9/10 | 9/10 |
| 多义分裂 | 5/10 | 5/10 |
| **总计** | **30/36 = 0.83** | 30/36 = 0.83 |

留一 = 复位,逐项一致:系统不依赖自我确认。六个失分原因全部结构化:
1 个稀疏画像(红色,单次出现且跟在量词后),5 个缺跨句类型机制(股价/芯片/
甜/汁水/果园 不在严格映射表)。

## 消融裁决(20.8e,预先声明的裁决表)

| 臂 | 总分 | 备注 |
|---|---|---|
| A 嵌入余弦(字符袋替身,标签级宽松计分) | 18/36 = 0.50 | 施受 7/10、因果 1/6 崩溃;多义 7/10 为其最强组 |
| B 直接 argmax(同信息,无动力学) | 30/36 = 0.83 | |
| C 完整内核动力学 | 30/36 = 0.83 | 置信对比度 8.68 vs B 4.46 |

**裁决:kernel_weak_edge。** 内核在该尺度无判定级增量(B=C 逐组同分),
可测增量为置信对比度翻倍(差异放大被测到)。A 与 B/C 精确互补:A 强在
多义(主题),B/C 强在句法(结构)——M2 仲裁战场的实测依据。

## 动力学事实(20.8c)

- 74 槽 × 9 步,q 守恒全程;平均边际 0.232 → 0.894(差异放大)。
- 语料 9 步读出零自然翻盘(胜者=初始 argmax);24 步探针证明压力可掀翻
  纯模式领跑者(寡头必崩,归因:pressure_relief 5.63 + field_match 4.32)。
- 有界复现(上限 0.15)推不翻句法;转移机制对正支撑碾压结构免疫
  (转移只从负优势方流出)。读出视界是承重参数。

## 语义审计(20.8f,双向)

- 9 个对比对签名全部分开(防过度合并),签名非空;
- 2 个语态同义对签名完全一致(防过度分裂)——语态归一化:主动/被动
  同义句收敛到同一内容元组;
- 否定对恰差一个布尔位,该位承重且被看守;
- 内容元组判同(非 ref):重复句 id 全异而探测器照常开火。

## M1 泛化(2026-06-12,18 句全新内容词探针)

| 组 | 零样本(strict) | 少样本(few_shot) |
|---|---|---|
| 标记驱动(施受7+属性4+因果3) | **14/14 = 1.00** | 14/14 |
| 画像依赖(裸定语 绿叶子 类) | 0/4(如预言) | **4/4** |

**裁决:M1_PASS。** 先天语法(标记+语序)对从未见过的内容词满分迁移;
裸定语零样本全灭(落入 type_of 分支);仅暴露原文(无标签)即可习得
性质画像并全部修复——"经验补全先天"的可证伪预言成立。
变异演练:删"把"→ 标记组跌 11/14,被通过线当场拦截。

## M2a 嵌入信号实测(2026-06-12,真模型 MiniLM-L12-v2,384 维)

- 角色结构反向失明:反义对余弦 0.938-0.969 **高于** 同义语态对
  0.926-0.951;因果方向对 0.916。嵌入在施受/因果槽是真实强度的错误证词。
- 多义解析 4/5(恰为 B/C 全部失分项);唯一失手 股价上涨(差 0.0015)。
- 嵌入独用(A 臂真模型):0.56(字符袋 0.50,B/C 0.83)——独自不堪用,
  价值仅在并入。否定敏感度 0.64-0.79。
- M2 考题据此定型:嵌入加权跨句胜者投票(标签自由),剂量-响应扫描,
  裁决表见 specs/M2_arbitration_design.md。

## M2 仲裁战裁决(2026-06-12)

**kernel_wins_wider_safe_range——内核跨过死刑线。**

嵌入加权邻居投票(标签自由,有界)注入竞争,剂量扫描
cap ∈ {0…8.0}(量程修正透明记录于 DECISIONS):

- B(线性求和):cap 2.0 首伤(24/26),5.0 时 21/26,8.0 崩至 14/26;
- C(内核动力学):**全量程 25/26 一题未丢**,断点右删失(>8.0);
- cap*_B = 1.2,cap*_C ≥ 8.0,安全工作区宽 6.7 倍以上。

机制归因:转移只从负优势方流出——有界毒票推不翻标记证据撑正的领跑者
(结构免疫,20.8c 观察的应力验证)。毒票实存性经检查证实(人咬狗的
施事槽,错误票 > 正确票)。边界如实:现实工作区(cap≤0.3)双臂均安全,
内核所胜为鲁棒性边际,非本语料分数;C 真实断点未测得。
完整曲线与裁决表:lab/arbitration_m2_check.py、specs/M2_arbitration_design.md。

## M3 沉积站(进行中,2026-06-12)

- **M3a 持久沉积**:60 条胜者记录落盘——身份=内容元组,血统闭包
  (强度可由血统重算),跨进程冷读一致,篡改被校验和拒收。
- **M3b WIR 审计:采用核心**(verifier 真验证/最小 schema);spine 系暂置。
- **M3c 类型机制:多义 5/10 → 9/10**,过申报线(≥8/10)。
  苹果 20 次出现聚成 水果型(14)/公司产品型(3)/公司型(2)/汁水孤点(1);
  四个旧失分由簇标签转移获救(果园/甜/股价/芯片),股价上涨由与
  苹果公司直接配对获救(M2a 质心硬币局的局部解)。阈值敏感性:
  0.40→9, 0.46→9, 0.55→7(裁决在平台上)。单态控制(咬/狗/红)无
  虚假分裂。类型库持久+防篡改;instance_of 关系经 WirVerifier 闭包
  验证(WIR 在新链中的首次实战)。量纲修正记录于 DECISIONS。
- **M3d 召回共在(Working Frame v0):召回 LOO 8/10**,踩线过申报线
  (≥8/10,同一条线,被考句整体移出聚类世界后仅凭库召回)。帧 =
  句内出现 + 召回类型(含成员上下文)+ 召回胜者元组 + provisional
  归属;归属规则零新参数(同混合相似度,同 0.46 门)。perturb 组
  4/4 全由召回转移命中;M3c 批量聚类的双人簇获救(股价上涨)在
  LOO 下不可复现(-- ),如实记录。弃权门承重(置 1.01 全弃权,
  禁用门则自测红);子进程冷读两库构帧与进程内一致;篡改拒收;
  帧 WIR 闭包。帧不过夜,过夜的仍只有两库。
- **M3e 复现门:60 条记录 7 条入召回**(RECALL_MIN_SOURCES=2,
  不同来源句数,考前申报)。过门者恰为跨句真复现内容(人咬狗一族、
  红苹果、苹果是水果);53 条孤证留库积累不入共在集。重放免疫实测:
  同语料二次沉积强度/win_count 增长但资格集逐条不变(自确认买不到
  席位);win_count 冒牌门在重放下放行弱记录(门槛变量承重)。
  血统截断即失格;资格仅凭库可重算(子进程冷读一致)。
  M3d 回归护栏 8/10 不动;probe 帧胜者召回 19→3(门后只剩真复现)。

- **M3f 语料扩量:42 → 318(276 句受控自产学习语料,词表 103→149)**。
  考试地板守住:联合世界复位 30/36 一分未跌(降级线未触发);
  零标注/零 OOV/规模完整(441 新槽 q 守恒+血统闭包+防篡改);
  弃权 0/441(受控语料对规则层全可解,观测指标)。
  **聚类判据 v2**(首考碎裂红的产物):天花板 0.46 + 凝聚间隙 0.125
  (旧世界中点导出)+ 2+2 规则。回归护栏全守(M3c 9/10、M3d 8/10);
  扩量世界:米 2 簇/光 4 簇(新多义分裂),控制 鱼2/鸟1/树2/桥1/船1
  (修订线 [1,3] 且每簇 ≥2,用户批准;残余分裂带间隙证书,系框架
  子结构——纯几何与义项分裂不可分,实测结论入 DECISIONS)。

**M3 沉积站收官**(a 持久沉积 / b WIR 采用 / c 类型机制 / d 召回共在 /
e 复现门 / f 语料扩量,全绿)。通过线兑现:多义 5/10 → 9/10(批量)/
8/10(LOO 召回),重启后知识仍在(两库冷读实测),扩量不塌。

## M4 帧流站(进行中,2026-06-12)

- **M4a 调度器 v0:微澜第一次连续地活**。weilan/runtime 重生
  (帧循环:观察→竞争→沉积→落盘,RECLUSTER_INTERVAL=50);
  前缀诚实(画像含 1..n,复现佐证只来自 1..n-1)。四锚全绿:
  重放确定性、跨进程断流恢复逐位一致、无未来泄漏(同前缀异后缀
  快照逐位同+引用审计)、318 句流完整。**批流分歧首测**:共享
  297 记录键 / 流独有 13 / 批独有 9(前缀生命 vs 全知批量,观测)。
  帧流状态库(stream_state.v1:游标+原文+token 层+复现句集)入
  store;原子替换加 Windows 重试(杀毒占用实测撞上)。
- 附带修补:layout_check 边界缺口——weilan.memory 自 M3a 起
  未入扫描且与 weilan.runtime 同列"已迁阁楼"误杀名单;重生器官
  除名并入本体包扫描(本体 6 包全覆盖)。
- **M4b 召回入竞争:闭环闭合,4/4 非失败 + 2 强翻转,踩线过
  ROADMAP 通过线("前文改变后文理解")**。双通道:类型归属随帧
  (Working Frame 基于当前流库)+ 胜者元组有界支持
  (RECALL_SUPPORT_CAP=0.15,经 extra_stage3_supports 入复现阶段)。
  强翻转实例:苹果很新——公司史后归公司簇(0.466),水果史后归
  水果簇(0.512)。弱翻转方向合理:苹果很重/很大 在公司史下诚实
  弃权。免疫回归:42 句流 73 槽,支持开火 14 次,胜者零翻转。
  盲探针(无史)必弃权——翻转来自活过的流。混合史落点观测落档。
- **M4c 真实语料流:微澜第一次读真实中文**。感官换装(空格预切分
  规则+标点入闭类);Leipzig 确定性切片 1000 句(4-15 字,CC BY
  署名,~60KB 入 git)流式摄入,42 句考题双过续流。
  **三数(裁决口径)**:批量(全知画像)30/36 | 前缀诚实冷过
  28/36(观测,非失败:两题失分均为画像依赖裸定语,判分时刻
  红 的谓词经验未到;召回开/关对照定罪无罪)| **原文复读 30/36
  ← 判分线**。真实语料未腐蚀受控判断。
  **发现(如实,非预期内)**:开放词表下槽弃权率 0.000——先天
  规则层对词表外内容词满信心做句法,5484 沉积 / 208 过门 /
  类型表面 292;OOV 折扣按裁决推迟(待 M5 血统/M6 规模证明噪声
  实际误导再建)。M6 基线:token 覆盖率 0.148、标记率 0.222、
  零槽句 0.001、吞吐 1.3 帧/秒、单次重聚峰值 57.8s(绊线 120s 未触发)。
- **M4d 性能(用户激活:回归总时长不可接受)**:三项语义不变
  优化——增量画像(加法计数,数字逐位同)、检查点持久化
  (PERSIST_INTERVAL=10,契约修订:崩溃重活 ≤9 帧且重活确定)、
  增量重聚(表面级缓存,出现数不变即复用)。等价实证:M4a 四锚
  全绿且批流分歧三数与优化前逐位相同(297/13/9);18/18 绿。
  **run_all 总时长 ~50 分钟 → 817 秒(13.6 分钟)**;
  200 句尺度每帧净成本 0.11s → 0.065s。PERF-1b 未动(内核步
  非本墙,留给真撞墙日)。

**M4 帧流站收官**(a 调度器 / b 召回闭环 / c 真实语料 / d 性能,
全绿)。通过线兑现:前文改变后文理解(同句异史实测);微澜可
连续地活、读真实中文、断流可恢复、被记忆改变。

## M5 言语站(进行中,2026-06-13)

- **M5a 结构化读出:12/12 满分——微澜第一次开口**。嘴器官
  weilan/speech:答案 = 检索不生成,每答携带完整血统(来源句/槽/
  边际)+ 强度 + 来源句数 + 复现门状态;排序全局申报(来源句数 >
  强度 > 词序);零命中显式弃权。**血统即查询**:同句 join =
  血统句集交集(谁咬了人→狗,正确排除人咬狗的反向)。12 题含
  双向施受集合、两道 join、否定存在(苹果不红)、两道强制弃权
  (全部命中);血统自证(引用句必含答案词与查询词)全过;
  盲 join/伪造血统/空库作答 四自测全被拒。考卷免嵌入模型,秒级。
- **M5b 自然语言问句:10/10 满分(ROADMAP 问答线在活过的语料上
  兑现)**。问号即占位:疑问词(谁/什么/哪个/吗 入闭类+词表)
  替换为词表外占位符,问句走**既有规则层**解析——占位候选定
  问位,同解析最强非占位元组自动成为同句 join 条件(谁咬人 →
  agent_of(?,咬) ∧ 同句 patient_of(人,咬),join 从问句结构
  长出,零手工问句规则)。10 题含两道强制弃权(谁咬羊/谁检查
  苹果);非问句显式拒绝;四自测全拒(含盲 join 必错)。
- **M5c 噪声触发观测:裁决项 2 判决 CONFIRMED-DEFERRED**。微澜活过
  1000 句真实新闻后(污染库 5450 条 vs 净库 61 条),22 道受控问答
  (M5a 12 + M5b 10)逐题答案不变——噪声一字未改写。证据:146 条
  噪声元组过了复现门(新闻模板重复),但与受控问题**同位竞争 = 0**;
  复现门按来源句数排序把单源噪声压在多源受控答案之下。
  **诚实补充**:同位竞争为 0 一部分因门、一部分因新闻词汇(经济/
  体育/时政)不碰受控词(红/咬/苹果)——词汇重叠的压力测试属 M6。
  结论:当前语料无证据要建 OOV 折扣,维持推迟正确。
  架构:M4c 流一次,在 1042 帧冷过点留 M5c 只读快照(复读强化前),
  再继续复读判 M4c 地板;M5c 缺快照则提示先跑 M4c,不重流。
  血统前端见 QA-1(已验收)。
  **M5 言语站收官**(a 读出 12/12 / b 问句 10/10 / c 噪声 confirmed-
  deferred)。微澜能开口、能答问、答案带血统、噪声不误导。

## TYPE-FORMATION-ONLINE(M6 前置,进行中,2026-06-13)

- **ONLINE-1 在线类型形成 candidate:5/5 硬检查 + 6/6 自测绿**。在线归簇
  (质心存 (向量和,计数) 非迭代均值;阈值复用 0.46;numpy 在则向量化、
  缺则纯 Python,同口径)。受控 42 句与批量**逐项相同**(苹果 [17,3]
  分对水果/公司,咬/狗/红 单簇);同序逐位确定;子进程冷读续算逐位一致;
  numpy 开关同结果;乱序类型数容差内。**不切主链(candidate vs batch)**,
  三四层未建只预留事件名。
- **ONLINE-2 暂停(误判纠偏)**:对抗炉 `separated=False` 经严格逐句复测
  推翻——先水果后公司对抗序 = batch/自然序逐句一致,两个 M2a 歧义词
  (苹果公司/苹果股价上涨)留水果簇 batch 亦然,非 lock-in。红测试不红 ⇒
  不建器官(regroup 代码未提交已回退);流程自纠,无赘生物。触发位保留,
  条件改准为"清晰义项多顺序稳定错放且不随语料收敛"。
- **ORDER-AUDIT-1:顺序敏感性归因(薄,不建器官)**。已证基础事实:
  batch=自然序=对抗序(先水果后公司)苹果聚类逐句一致。8 seed 乱序归因:
  歧义换边 4 / 清晰错放 watch 2 / 清晰孤簇 watch 3(清晰类 ~3%,多数 seed
  零分歧)。watch 不判死,M6a 千级观察其是否随语料收敛。
- **ONLINE-ADOPT:scheduler 切在线类型形成,M4c 拆墙 735s→142s**。
  每帧 occurrence ingest 进在线 former(近线性,取代批量 O(k³) recluster);
  recluster 退化为快照落 type_store;former 不序列化(384维向量重编码曾
  占 50/71s),像 profiles 一样冷启动从已持久化 texts 重建(确定性,
  resume 逐位一致)。M4a 四锚 + M4b 同句异史 + M4c 地板 30/36 + M5c 全绿。
  受控 42 句在线=批量(苹果 [17,3])。**规模悬崖已拆**:在线近线性,
  千级/百万级不爆炸。全套 run_all 1588s→909s。
  残留(常数因子,非悬崖):doc_check 冗余 ablation 112s;42 句世界多套件
  重演(B 类);符号项 O(k²)(M6a 实测再定)。
- 待做(用户裁定顺序):REGRESSION-PERF-1(doc_check 去重)→
  REGRESSION-SNAPSHOT-1(42 句世界共享快照试点)→ M6a-SCALE-PROBE-1
  (2k/5k/10k 真实斜率)→ M6B-GATE-POLICY(10⁶ 不进日常 run_all,
  独立规模门禁;"回归网只增不减但分层")。ONLINE-2 仍待触发。

## M6a 规模探针(2026-06-14,10k full run)

- **M6a-SCALE-PROBE-1 completed,但 M6a quality gate failed**。正式命令
  `python -m weilan.lab.m6a_scale_probe` 等价于
  `--milestones 2000,5000,10000 --bucket 1000`;10k full run completed in
  **8004.6s**。Dashboard valid:10 个 1k bucket,2k/5k/10k 三个 scale point,
  Zipf provenance matched。
- **RSS peak 1.33GB**(1,327,190,016 bytes;约 1.24GiB)。10k
  `rss_bytes=939,704,320`;10k cold rebuild 按探针设计跳过,2k/5k 已采样。
- **Quality floor = 29/36 < 30**,低于预注册 QUALITY_FLOOR=30,因此
  M6a 质量门失败。2k floor=30/36;5k floor 按设计跳过;10k floor=29/36。
- **Main slope walls:store,recall,online**。每 1k wall 从 107.61s 增至
  1378.29s;10k bucket 分相 store=562.71s,recall=479.15s,online=163.50s。
  六票触发:incremental_persistence / stream_history_externalization /
  symbol_o1 / numpy_hot_path。**M6b direct path blocked**。
- **PROFILE-DRIFT-1:首次实测腐蚀,已修复(形态C,SVO 不硬排除交竞争)**。
  29/36 唯一失分 = attr_mod_001「红苹果放在桌上」(期望 modifies),**5k 即翻**
  (0/2k=30,5k/10k=29;探针漏测 5k 地板故表面记成 10k)。根因(消融证死):
  真实新闻把 property_score(红)=后谓率 0.60 稀释**越过 SVO_LEFT_PROPERTY_CAP=0.4**,
  SVO 误升「苹果」为谓语吃掉它,裸定语 modifies 槽不生(词对门 0.2 未跳)。三证:
  records-only 复现 29;胜者 recall_sup=0;冻结画像即恢复 30。系 M1「经验补全先天」
  的对偶。**修复(用户裁定方向二)**:词对规则 type_of 分支尊重 SVO 排除、modifies
  分支豁免——property-like head 仍成定语,谓语词不造 type_of 噪声。形态A(全不排除)
  曾被 run_all 否决(type_of 噪声破 m5a/m5c/overmerge),收敛形态C。实测:0/5k/10k
  真实流地板**全恢复 30/36**,attr_mod_001 复正;**M1 零位移**(profile_strict 0/4、
  few_shot 4/4);run_all 24/24。可证伪检查 weilan/lab/profile_drift_m6a_check.py
  (入 run_all)+ 端到端诊断 weilan/lab/m6a_profile_drift_probe.py;详
  specs/M6a_profile_drift_design.md。

## M6a-PERF-WALL 性能墙换代(进行中,2026-06-14)

总纲 specs/M6a_perf_wall_design.md(六站 WALL-0..5,sqlite-first,接缝+影子双写,
八红线)。目标=架构跨 2-3 数量级到 10⁶-10⁷,非常数提速。

- **WALL-0 算力画像(完成,只测不改,不入 run_all)**:热稳态 1200 帧真实流
  cProfile 四类 self-time——**io_store 35.2% / python_loop 36.3% / vector_numpy
  (浮点)18.1% / kernel 10.4%**(TOTAL 159.76s;RSS peak 768MB,主要模型常驻;
  cold_encodes=0 全热;numpy 可用;UHD620 不参与)。**实测论断:微澜非 FLOPS
  受限**——I/O + Python 对象/结构占 71.5%,浮点仅 18.1%;瓶颈在序列化/对象/索引/
  复杂度,与 LLM(浮点/显存)互补,更像数据库+稀疏结构生命体。**UHD620 优先级低**
  (只加速那 18% 浮点小块且本身弱),仅作 WALL-5 对照;16GB+4C8T 足够支撑下一轮
  结构优化验证。检查 profile_nonvacuous/share_consistent + 两变异自测全绿。
  探针 weilan/lab/m6a_compute_profile.py。
- **WALL-1a 存储接缝 + sqlite 影子 + 逐位等价(完成)**:StorageBackend 接缝
  (json 主 / sqlite 影子 / dual 双写),store.py 公开 save/load 分派(默认 json
  **行为逐位不变**,import 无循环)。sqlite 单 .db 多表、主索引字段关系化、确定
  ORDER BY 复刻 json sorted、REAL 浮点往返。**逐位等价三证**:真实 5k 快照往返
  smoke + storage_backends_agree(受控流 dual 双读 7 字段,入 run_all 24→25)+
  sqlite resume 逐位等价(backend-load 比较);防篡改(sqlite checksum 抓手改)+
  对比器变异。延迟基准(5k):**sqlite 全量写 ≈ json**(semantic 1.22x、type/stream
  持平,文件小 20%)——**故 sqlite 接缝本身未拆 store 墙**(全量写仍 O(N)/次,累计
  仍 O(N²));真拆墙的 **O(delta) 增量写 + active window 内存有界 归 WALL-1b**。
  诚实发现:M4a check 的 resume/no-future-leak 锚用 raw-.json 文件 diff(绕过接缝),
  sqlite-only 跑会因此失败(check 文件耦合,非 resume 坏;sqlite resume 真等价已
  实证),切主链前(1b)改其走 backend。
- **WALL-1b-1 sqlite delta checkpoint(完成,非 active window)**:scheduler 维护
  dirty semantic keys / frame indices / recurrence refs,sqlite backend 在 dirty 存在时
  只 UPSERT/append 脏记录并保留 checksum;dirty=None 或 delta 失败退回 full-write。
  JSON 默认主链仍 full save,行为逐位不变。三库冷读逐位等价(json full / sqlite full /
  sqlite delta),sqlite-only resume bit-equal,no-future-leak 不退,recurrence_refs 空
  flush 不自证。结构计数:受控 42 句 semantic+stream 写入 full=892 行级操作 vs
  delta=275;同一帧增量在 N=13 与 N=37 均为 semantic=7 / stream=6。检查
  weilan/lab/storage_delta_wall1b_check.py 入 run_all(25→26)。
- **WALL-1b-1-PERF-SMOKE 完成(只测性能,不入 run_all)**:新增
  weilan/lab/storage_delta_perf_smoke.py,默认 2k 真实 Leipzig 流,比较 json full /
  sqlite full / sqlite delta。实测 PASS:total_frames=2000,checkpoint_interval=10,
  checkpoint_count=201,resume_equivalent=True,quality_floor 三路均 30/36。sqlite
  semantic+stream checkpoint rows:full=3,629,312 vs delta=37,073(1.02%);p95 rows/
  checkpoint:full=34,077 vs delta=211。early/mid/late rows mean:sqlite full =
  6,034/17,862/29,916,sqlite delta = 184/187/183,说明写入行数不再随历史 N 线性涨。
  checkpoint-core seconds:sqlite full=74.7597s vs delta=42.9311s(57.4%);all-store
  seconds(含 type 周期全写):87.2640s vs 57.7426s。结论:delta 已开始拆 store 墙,
  可以进入 WALL-1b-2;但 delta late checkpoint seconds 仍从 0.0708/0.1899/0.3754s
  上升,怀疑 checksum 全表扫描、事务频率与 type 周期全写仍在拖累。
- **WALL-1b-1.5 checkpoint hidden O(N) cleanup 完成(2026-06-14)**:SqliteBackend
  semantic/stream 数据表(records/lineage/frames/recurrence)加 `row_hash`,meta
  维护每表 `row_count` + `keys_xor`;默认 checkpoint 不再写全量 semantic/stream
  checksum,退路模式仍可走 full-checksum-per-checkpoint。冷读逐行重算 row_hash 并重算
  manifest,防篡改不退。`storage_delta_wall1b_check` PASS:三路冷读等价、resume、
  no-future-leak、recurrence 不自证均绿;四变异全抓(field→row_hash,delete→count,
  insert→count,equal replace→keys_xor);semantic+stream row writes full=912 vs
  delta=285,one-frame delta 在 N=13/N=37 均 sem=8 / stream=7。`storage_delta_perf_smoke`
  PASS(2k):sqlite checkpoint rows full=3,630,116 vs delta=37,475(1.03%);
  checkpoint checksum seconds full=96.369733 vs delta=0.850244(0.88%);checksum
  share 0.512482 vs 0.067550;delta checksum early/mid/late =
  0.005008/0.003830/0.003869s;checkpoint trend late/early delta=1.168048 vs
  full=4.008360。run_all 26/26(506.3s)。
- **WALL-1b-2b M4a 四锚 backend-level 化完成(2026-06-14)**:只重构
  `frame_stream_m4a_check` 的观测口径,把 replay/resume/no-future-leak 与
  scale divergence 从 raw-json 文件读取/文本 diff 改为 StorageBackend load 后的
  semantic/type/stream 对象比较;引用审计也从 backend-loaded lineage /
  recurrence_refs / type occurrences 走。新增 sqlite backend 同流双跑 smoke,不切
  主链、不做 active window、不外部化。`frame_stream_m4a_check` PASS:四锚全绿,
  sqlite_backend_smoke 绿,四个变异自测全抓(comparator_can_fail,
  tamper_detected,ghost_reference_detected,backend_comparator_can_fail)。
  `storage_delta_wall1b_check` PASS,`doc_check` PASS,run_all 26/26(594.3s)。
- **WALL-1b-2c texts/token_layers active window 完成(2026-06-14)**:
  `ACTIVE_WINDOW_FRAMES = PERSIST_INTERVAL = 10`,不另加 safety margin;仅 sqlite
  backend 启用 active window,JSON 保持全历史退路。新增 frame query/iter 接口且
  `load_stream_state` 仍完整读;active scheduler 运行时只保留最近 W 帧,global/local
  index 分离,老帧由 SQLite query 取回。cold resume 不全量装入 RAM,而是 iter 全历史
  replay 重建 `_profiles`/`_online`,只装最后 W 帧。`wall1b2c_active_window_check`
  PASS:65 帧流 full-history sqlite baseline vs active one-shot vs active cold resume
  backend loads 逐位等价;成熟窗口满足 cursor>W 且 len(texts)=len(token_layers)=W;
  sqlite-only 启用被验证;三变异全抓(old-frame query disabled,full-history resident
  lists,missing dirty frame_rows)。M4a 四锚、storage_delta_wall1b、doc_check 仍绿;
  run_all 27/27(601.5s)。recurrence_refs 外部化未完成,留 1b-2d。
- **WALL-1b-2d recurrence_refs 外部化完成(2026-06-14)**:仅 sqlite backend
  启用;默认主链不变。scheduler 不再全量常驻 recurrence_refs,externalized 模式
  只保留 pending delta;`_recurrence_table(candidates)` 改候选感知,只 query 当前
  候选 content_key 的 backend recurrence count + pending。当前帧比赛后才写入
  pending/dirty,保持过去帧 +1 语义,不自证。semantic records 不外部化,recall
  eligibility 仍按 distinct source lineage,不改复现门语义、不改 type_store。
  `wall1b2d_recurrence_externalization_check` PASS:65 帧 full-memory sqlite baseline
  vs recurrence-externalized one-shot vs externalized cold resume backend loads 逐位等价;
  cold resume 不加载全量 recurrence_refs;五变异全抓(query empty,same-source
  self-prove,bad lineage_source_count,missing dirty recurrence,tampered recurrence row)。2c/M4a/storage_delta/
  doc_check 均绿;run_all 28/28(830.5s)。
- **WALL-2-probe recall 成本拆解完成(2026-06-15)**:只测不改,不入 run_all。
  默认 2k Leipzig probe PASS,包装零位移(backend-loaded semantic/type/stream 逐位等价),
  deterministic_counts 绿,坏 similarity counter 自测被抓。measured recall frames=1950;
  三子路径 seconds share: type_scoring 79.31% / winner_scan 19.15% /
  cluster_filter 1.53%。相似度调用/帧 early/mid/late =
  70.389/201.705/345.538,late/early=4.908977;numpy 标为 candidate_for_2b,
  但 2b 去留仍待 exact index 后用户裁定。
- **WALL-2a recall exact index 完成(2026-06-15)**:working_frame 增加派生
  TypeRecallIndex(surface bucket,多 surface 查询按原始 type_records global rank
  排序)与 WinnerRecallIndex(term bucket,eligible gate + 去重 + record_id 排序);
  scheduler 默认 indexed recall,full scan seam 保留。`wall2a_recall_exact_index_check`
  PASS:working_frame / scheduler / backend-loaded stores 与 full scan 逐位等价,
  scan 计数下降且 similarity_calls 不变;四变异全抓(missing surface bucket,
  missing winner bucket,dirty eligible update,order/dedup)。2k probe after index:
  winner_scan 19.15%→0.34%,cluster_filter 1.53%→0.49%,type_scoring 99.17%;
  similarity calls/frame 仍 70.389/201.705/345.538。补修 noise_probe 并行快照依赖后,
  run_all --all --jobs 4 29/29。
- **WALL-2b numpy hot path 完成(2026-06-15)**:新增
  `occurrence_similarities_to_members`,recall type_scoring 的 embedding cosine
  改为 numpy 批量带 norm 计算,jaccard 仍逐 member Python;缺 numpy/异常降级纯
  Python。`wall2b_numpy_hot_path_check` PASS:controlled 762 pairs + Leipzig 501
  pairs 对 scalar oracle / numpy / pure Python 等价,贴阈值/贴 tie 无翻转,
  fallback 路径实测,四变异全抓(missing member,skipped norm,over tolerance,
  jaccard zero)。2k probe after 2b:type_scoring 32.4095s/98.91%,
  cluster_filter 0.2150s/0.66%,winner_scan 0.1435s/0.44%;
  member pairs/frame 仍 70.389/201.705/345.538(late/early=4.908977)。
  结论:2b 常数刀完成,member-explosion 复杂度墙仍登记为 WALL-2c(recall→centroid,
  动语义,另立强护栏)。
- **WALL-2c3 地形复测完成(2026-06-15,诊断不入 run_all)**:在 WALL-1 配置
  (sqlite delta + active window + recurrence externalized;默认 JSON 会测到 WALL-1 前的
  store 墙)下 1k/2k/5k 实测。**@5k 当前墙排序 recall 225.6s > online 208.7s >
  store 156.7s > kernel 90.2s**(前三 per-1k superlinear,kernel linear);旧 10k
  (JSON 全量写)为 store 3161 > recall 2443 > online 925 > kernel 238。WALL-1 把
  store 挤下榜首、RSS/句 528k→100k 递减(内存封顶);store 残余 superlinear =
  type_store recluster 周期全写(已知暂缓项)。**Q3 实测反预期:online centroid 侧
  51.2s ≫ jaccard 12.6s(jaccard 仅占 online 6%)——online 墙非符号 jaccard。**
  自证(零位移 / 确定性 / 双变异牙)全绿。2c/3 顺序与 WALL-3 重框见 DECISIONS。
- **WALL-2c-shadow 完成(2026-06-15,诊断不入 run_all,未切主链)**:新增
  `wall2c_shadow_check`,影子比较 current member-avg vs centroid V1(centroid cosine +
  精确 avg-jaccard,零新参数)。默认 2k PASS:centroid 下 M3d LOO **9/10**(线 8/10),
  M4b **4/4 strong / 4 nonfail**,三库 backend-load 零位移,确定性与两变异牙全绿。
  偏移:total assignments=13,716;same_type=13,249;abstain→assign=337;assign→异簇=130;
  score delta mean=0.004606631,p95=0.039570428,max=0.142470591。Adopt gate preview:
  m3d/m4b/semantic_zero 均达标,但 **requires_flip_review=True**;2c-shadow 只证明
  centroid 候选值得进入翻转审查,不等于可直接 adopt。
  WALL-3 / 4 kernel perf watch / 5 并行+硬件对照待建。
- **WALL-2c-adopt-gate-review 完成(2026-06-15,诊断不入 run_all,未切主链)**:四段门禁
  (centroid O(1)/resume 试杀 + consumer poison + same-channel positive control + 迁移矩阵)
  判 V1 是否够格 adopt。默认 500 帧 PASS:段0 type_record→centroid 映射 missing=0/1305、
  resume 逐位;段1 abstain/scramble 两毒三库逐位不变(解耦投毒证明);段2 同一 poison 令
  原生 M3d transfer 7→0、M4b strong 4→0(消费者敏感性证实);段3 M3d member-avg 8→centroid
  9、M4b 4/4→4/4。`machine_gate_passed=True` 但 **`eligible_after_review=False`**:段3
  迁移矩阵显 8→9 含一个 centroid 大簇偏向暗坏(perturb_type_apple_company,far-boundary
  清晰义项乱翻,被 structural 兜底未掉分),V1 不获直接 adopt 绿灯,裁决见 DECISIONS。
- **WALL-2c-v2-hybrid-review 完成(2026-06-15,诊断不入 run_all,未切主链)**:真实流(2k)翻转
  归因,A=assign→异簇(n=129)走 member-avg winner 在 centroid 的 rank,B=abstain→assign(n=335)
  走 threshold_gap。两反预期:① gate-review 的 far-boundary 暗坏是少数派——129 个 A 仅 15.5%
  far-boundary、84.5% near-boundary(大簇偏向坐实:96.9% 翻向更大簇,但多为边界不自信翻),
  机器裁决 `hybrid_candidate`(winner-rank top3=82.9%/top5=94.6%);② 翻转几乎全落噪声 surface
  (受控词 A=1/B=4),recall assignment 无消费者故 V1 真实能力面近乎无害(诚实标注:部分因
  Leipzig 不碰受控词,同 M5c 口径)。adopt 裁决重开(三路 adopt / hybrid / V2),见 DECISIONS。
- **WALL-2c-adopt 完成(2026-06-15,切主链)**:V1 centroid 切 recall 主链(用户裁 A)。
  `recall_type_assignment` embedding 聚合 member-avg→centroid、centroid 持久化进 type_store
  (recall 冷启只读、不读活 former)、保留 member-avg seam。**只拆 embedding 侧**(symbolic
  avg-jaccard 仍遍历 member,残留待 probe)。护栏 wall2c_adopt_check 入 run_all fast 层:
  m3d_centroid_floor 9/8、**三库零位移 PASS(切 recall 动语义 13/1034 翻但 sem/stream/type
  backend-load 逐位不变)**、centroid 真切 PASS、member-avg seam 逐位、篡改 centroid 抓。
  `run_all --all` **31/31**(27 fast + 4 perf)。口径钉死:当前 consumer boundary 下性能优先
  裁决、非语义优越;重开门约定立约(将来消费 assignment 须复审),见 DECISIONS。
  **WALL-2c 系列(shadow→gate-review→v2-hybrid-review→adopt)收官。**
- **WALL-3a online vector churn probe 完成(2026-06-16,诊断不入 run_all,只读未切主链)**:
  online ingest 成本拆三层账 + provider。**2k 三层 seconds:occ-无关 centroid 重建 19.94s ≫ occ-相关
  per-cluster cosine 6.48s ≫ occ-相关 per-member jaccard 1.35s**;centroid `ideal_cache_hit_ratio`
  **0.9825**(每次失效被重算 57.1×,98.2% 纯重复),smoke→2k hit_ratio 0.939→0.982、重复 16.4×→57.1×
  (簇数涨,缓存价值规模化更扎实)。**裁决:biggest=occ-无关 centroid 重建 → 开 WALL-3b-centroid-cache**;
  per-cluster cosine(322113=簇数)留 M6b 心电图不拆,per-member jaccard(415079)登记 symbolic 休眠
  候选,provider.vector 线性归 provider。自证:smoke 全牙绿(零位移/确定性/三 check + 两篡改牙),
  2k counts 跨进程两趟逐位一致。本机 3 趟串跑 2k 两次被 OS 杀,加 `--seconds-only` 单趟规模模式收口
  (详 DECISIONS、spec 交付记录)。下一刀 WALL-3b-centroid-cache(occ-无关 centroid 缓存)。
- **WALL-3b centroid cache 完成(2026-06-16,切主链)**:`OnlineCluster.centroid()` lazy memoize +
  `absorb` 失效,former `use_centroid_cache` seam(默认开)。**逐位等价**——`run_all --all` **32/32**
  (28 fast + 4 perf,1195.5s),online_type_t1 / recall_loop_m4b / wall2c_adopt / real_stream_m4c 全绿,
  缓存值与重算 bit-identical;新 `wall3b_centroid_cache_check` 入 fast(逐位等价 + cosine 比较数 /
  cluster_count trace 不变 + 确定性 + 冷读 + 三变异牙)。**硬规则守住**:cosine 比较数(= M6b 簇数)未动。
  **perf**:复跑 wall3a smoke,centroid_rebuild **0.4825s→0.0606s**(↓~8×)、`biggest_layer` 从 centroid
  翻转为 cosine(= M6b 信号、不拆);2k 预期 19.94s→~0.3s(hit_ratio 0.9825)。**WALL-3 结构刀到此为止**
  ——余下最大层 per-cluster cosine 是 M6b 簇数心电图,归 M6b 不拆。
- **WALL-4a post-3b geography watch 完成(2026-06-16,诊断不入 run_all,只测不改)**:WALL-1/2/3 后地形
  重排。**1k/2k 实测排序:store 167s ≫ recall 36 > kernel 32 > online 12(@2k,store 为次名 4.6×)**;
  对照 WALL-2c3 旧序@5k(recall 225 > online 208 > store 156 > kernel 90)**彻底翻盘**——WALL-2c/3b 砍掉
  recall/online 后,**store 的 type_store recluster 周期全写暴露成跑赢全场的超线性墙**(边际 per-1k 65→102);
  kernel 边际反降(21→10.6)= linear、非墙。audit runtime≈0(static 无引用 + sentinel 0 双层)→ audit-light
  挂起。M6b 心电图首帧:cluster_count 均值 11.06→11.63(基本平)、max 255→459。**裁决路由:store → WALL-1c
  (type_store / recluster delta)**。5k 未达(本机随机杀单进程长跑 ~1.5–2.5k,非 OOM、偶发;路由由 1k/2k
  决定,5k 翻不动)。smoke 全牙绿。详 DECISIONS、spec 交付记录。
- **WALL-1c occurrence reuse + dirty-surface delta 完成(2026-06-17,切主链)**:recluster 复用已持久化
  occurrence,仅新增 member 回查旧帧;SQLite 按整 dirty surface 批量清旧/重插,JSON 全写与全量 checksum
  保留。2k WALL-1 实流 `_frame_text` **896.3→40.1s**、type row mutations **830482→481402**、
  backend write **75.9→51.6s**;full/reuse/delta、resume、member-avg seam 逐位一致,七变异牙全抓。
  `run_all --all` **33/33**。当前 store 下一可疑项转为 type checksum(48.1s,见 WALL-1d 边界)。
- **POST-WALL-1C-GEOGRAPHY-1 地形复测完成(2026-06-17,1k/2k/5k,诊断不入 run_all,只测不改)**:WALL-1c 后
  六相 + store 内部细分重排(三层嵌套复用 wall4a/m6a/wall1c probe)。**store 仍第一墙(633s@5k superlinear),
  占总 72% 且优势扩大(store/recall 4.0→4.5x),较 1c 前降(x0.59@2k / x0.39@1k)**;主刀 B 验证成功
  (`_frame_text` per-1k x1.48 全程 linear)。**store 内 checksum 与 backend_write 同源双头(dirty-surface
  整体重写随累积 member);checksum 斜率最陡(per-1k x6.77 > write x5.18),2k→5k 间反超——@5k checksum 314.6 >
  write 286.7**。recall 第二(139.5@5k superlinear)、kernel linear、online 头=簇数=M6b、audit suspended。
  **裁决:出口 A 成立 → WALL-1d(checksum manifest)立案;但 store 双头,WALL-1d 后 write 286.7 仍 superlinear
  为第二刀**。详 DECISIONS、spec 交付记录。
- **WALL-1d type_store checksum manifest 完成(2026-06-17,切主链)**:type 三表加 row_hash 列 + per-table
  manifest(row_count + keys_xor),delta 增量维护、manifest 模式跳过 O(全量)checksum;load 两层强校验
  (逐行 row_hash① + manifest②),旧库降级走 checksum。逐位等价 + resume + fallback + 四牙(隔离两层)全绿,
  wall1c 适配后全绿。**perf(mini-geography):checksum @5k 314.6→184.6(降 41%、省 130s)、@2k 48.6→32.5,
  退位为 store 内第二**;checksum 仍 superlinear(高频脏行 ≈ 高频全量,降幅结构性受限)。**store 主头转
  backend_write(301@5k superlinear)→ WALL-1f 立案**。`run_all --all` **34/34**。详 DECISIONS、spec 交付记录。
- **WALL-1f write-amplification probe 完成(2026-06-18,诊断不入 run_all,只测不改)**:wrapper 在每次
  type save 前直接读 SQLite raw rows(不走 `load_type_store`),old/new 分别按各自 type_id set 构 relation
  scope,canonical 重算 row_hash 后逐 surface 做 row-level diff+A==B,再调用原 surface rewrite。smoke
  零位移/确定性/scope/hash 两牙全绿。1k→2k 总 current rows `119129→481362`,三表 potential
  `25407→144512`,潜在减写 `78.7%→70.0%`;occ 单表减写 `91.8%→95.2%`且 stability=1,但 occ-only
  总减写仅 `31.8%→33.7%`、只覆盖 full savings `40%→48%`;type_id churn `15.1%→9.4%`,
  relation churn `51.6%→70.5%`。**路由:另开 WALL-1f 正刀做三表 row-level diff**,不砍高频簇;
  秒数收益须正刀后 mini-geography 实测,probe 不承诺。既有全门禁 **34/34 PASS**。
- **WALL-1f 三表 row-level diff 实验实现完成但未切主链(2026-06-18)**:raw old row canonical
  sanity、old/new relation target-type 双 scope、skip/upsert/insert/delete、三 manifest 同 transaction、
  capability-only fallback + consistency fail-closed 均落地;专用 perf 考卷覆盖逐位/resume/真 skip/
  type_id 重排/scope/hash/rollback/fallback/非脏/确定性并全绿。2k paired 只切 seam:
  mutations `481402→144315`(减 **70.0%**,结构闸过),但 type-save `83.1→106.5s`
  (反慢 **28%**,秒数闸失败)。故 `type_row_diff_enabled` 默认 **False**,现有 surface rewrite 主链不动;
  row-diff 仅保留实验 seam。下一步转 SQL batch/transaction/index 诊断,不以行数替秒数宣胜。
  新考卷入 perf tier,全门禁 **35/35 PASS**。
- **WALL-1g SQL write-path probe 完成(2026-06-18,诊断不入 run_all,未切主链)**:一次真实流生成
  41 个 @2k type-save snapshots,A/B/C1/C2/E/D1/D2/index clone 重放同一事件,独立两趟取中位。
  A surface rewrite `73.24s`;B safe row-diff `100.55s`;C1 full-safe plan-only `89.26s`,
  C2 stored-hash lower bound `53.40s`;E TEMP set merge `73.35s`;D1 `100.35s`;D2 `101.55s`;
  E 去四次级索引 `72.40s`。**主犯=old full-row decode+canonical sanity约 35.86s**
  (hash 23.53 + decode 12.76),非 diff map(~0.30s)、ON CONFLICT(D1不胜)、index(仅~1.3%)。
  E 与 A ratio 1.002、两趟跨 A 两侧,未越抖动带且缺 write-time old sanity。裁决:
  **无安全 SQL shape 胜 A,不立 WALL-1g 正刀;surface rewrite 保持默认,WALL-1f/1g 存档收口,
  停止磨 SQLite write shape,重排地形转 M6b/WALL-2d。**

## M6b-ENTRY-1 高频层入场探针(2026-06-19,诊断不入 run_all,只测不改)

**10k official baseline 完成**(sqlite WALL-1 backend,脱离会话 exit 0)。资格三层(is_marker + Unicode 标点 +
预注册语法闭类 `PROBE_LOCAL_CLOSED_CLASS_V1_PRE10K`,只排结构闭类、不挑内容词、不确定默认保留、fingerprint
冻结)锁 top-50 non-structural surface;四面板(主 cohort lexical-candidate / structural_exclusion_audit /
marker_null_sentinel 护栏 / rank_band_all)+ churn 三口径(L1 first-member-ref 锚避 type_id 排名翻涌 / L2 raw
persisted row / L3 window write)+ verdict checkpoint(2k/5k 救命绳)/official(10k 锁正式 cohort)子序列,≤30k 不判
collapse_confirmed。**10k 四件事 PASS**:cohort top-20 零标点/闭类、候选 50≥20、floor 30/36 held、
marker_null_sentinel passed;verdict inconclusive_baseline_only;`cohort types=4580 members=6712 per_occ=0.68236`
(趋势锚:smoke 500 句 0.94→10k 0.68)。14 self-test(两矛盾曲线 + 污染牙 + 候选不足 + fingerprint + checkpoint-only)
全绿。**关键纠偏**(裁决见 DECISIONS):只排 is_marker 不够(真实 Zipf 顶部是标点+虚词,smoke 抓假阳性)→资格三层 +
V1_PRE10K 闭类;marker_null_sentinel 降为"守 is_marker 不进 type_store 契约";default json 全量写 O(N²) 是慢/被杀
放大器→切 sqlite WALL-1(delta+occurrence reuse+checksum manifest,非 active window,smoke 逐位等价证不洗口径);
长跑被杀根因=进程绑 agent 会话(非 OS/OOM)→WMI 脱离会话启动器(另单)+ checkpoint 切片 + resume。
**30k official 已跑(2026-06-19)**:verdict=quality_corruption_blocks_interpretation(**floor 27/36<30**,真实流
腐蚀受控判断,PROFILE-DRIFT 类);但 content_forecast 副审计(预注册、不进 verdict)显**域词收敛苗头**——per_occ
0.682→0.535、24 词全降、类均 **A 域锚 0.421 < C 0.488 < B 泛化 0.504**(预测被逐词印证:记者 0.187/中国 0.195
强收敛,泛词慢但不碎裂)。caveat:floor 破 confound + symbolic context 污染(收敛靠 embedding)+ L1 birth 1.39、
opos=1(churn 真趋势要 100k)。**规模实测**:store ~N^1.5(10k→30k 13298s=3.7h、比预估温和)、RSS peak 3.46GB;
**100k 仍不可行**(store ~50×→天级)、坍缩救内存不救时间(收回"坍缩救 store"说)。
详 specs/M6b_entry1_high_freq_collapse_probe_design.md content_forecast/规模节、DECISIONS。

**M6B-FAILURE-ATTRIBUTION-0 首轮完成（2026-06-20，裁定 blocked）**：
30k 同案补证精确复现 27/36 与同 9 失败项；attribute 4 项定罪层 1，
polysemy 中 3 项定罪层 6、1 项定罪层 3、`poly_company_002` 因单层 topology
干预未恢复而 inconclusive。按预注册规则存在任一 inconclusive 即不得报
serial/merged；FLOOR-REPAIR 与 OVERMERGE 暂停，先补该题层 3/4 分闸证据。
详 `specs/M6B_failure_attribution_0_design.md` 与 DECISIONS。

**M6B 第 0 站窄补证完成（2026-06-20，裁定更新为 merged）**：
正式 sealed 30k forensic snapshot 精确复现 27/36，同案保存 14 个运行时
`苹果` occurrences、6 个 online clusters、逐簇 assignment score、002/003
signal trace 和 12 个 cache-locked 诊断向量；离线归因未访问 Leipzig、未请求
provider、未修改信号侧或 0.46/0.125。`poly_company_002` 在保持原
topology/assignment 时，仅把既有 eligible、assignment-bound company evidence
投影进共同 readout 即恢复，严格定罪层 4；冻结 T2 重构不恢复 002/003，
故 `poly_company_003` 的旧层 3代理承重降级。局部/承重/全局分别为
`layer4 / downgraded / merged`。下一步范围由 SCOPE-AUDIT 实测定(串行,
非双向实验——`merged` 仅 blocked 解除,见下段与 DECISIONS 词义纠正)。

**M6B-FLOOR-REPAIR-SCOPE-AUDIT-1 完成(2026-06-20,诊断不跑帧流、不改信号侧)**：
复用第 0 站 trace 定 FLOOR-REPAIR 范围。layer6 三题确认 coverage(winner 已闭合,
仅 scorer map 未收录 head);attribute 四题候选未生成(前置门控,红 30k
`property_score 0.1395 < 词对门 0.2`)。**死刑线实测未触发**——存在降门到 0.1395
的不动-M1 修法(红苹果恢复;M1 marker 14/14·strict 0/4·few_shot 4/4 不动),
verdict=`competition_weight_fixable`(治标降门、会复发;根治动 M1,上交与否用户裁
——推翻"几乎注定触发"前预判,详 DECISIONS)。**FLOOR/OVERMERGE 串行**:范围=
layer4 兑现链 + layer6 补 map(防洗分)+ attribute 治标降门。run_all 31→32。

**M6B-FLOOR-REPAIR-1 机制落地(2026-06-21,首个含信号侧修改的修复站;floor 端到端归 VERIFY)**：
按"评测世界分层"判据(DECISIONS)scoped 修。**layer6**(评测侧)`eval_20_8d` 加
`POLYSEMY_CONTEXT_CUE_MAP`(direction-strict signature,与 head map 分离)+ `accept_context_cues`
默认关 → 受控 LOO/RESUB 30/36 逐位不变、cue 开才救三题(汁水/果园/甜 winner);**attribute**(信号侧)
词对门 0.2→0.1395(治标、刻字会复发),受控涟漪=0、M1 零位移、安全窗(红 0.1395 救/边缘 0.10 挡/零样本 0 挡);
**锚迁移** SCOPE-AUDIT redline 解耦为历史锚(gate=0.2)、live 守护移交新 `m6b_floor_repair_1_check`;
**layer4** 薄设计裁定**留缺口**(产品兑现是 M4b 召回闭环实质扩展、非小接线)。floor≥30 由 layer6+attribute
保证、不依赖 layer4;端到端 floor + 四件事归 VERIFY 站(不自验自夸)。`run_all` 33/33、`--all` 40/40(网 32→33)。

**M6B-FLOOR-REPAIR-1-VERIFY 完成(2026-06-21,独立法医复核,只读、不重跑帧流)**：
artifact 盘点确认工件只封 9 failed(无 27 passing winners),故 floor 声称**降档两层**。**A failed-set
repair gain 硬验**:baseline sealed 27/36 → `repaired_floor_under_non_regression=32/36`(certified_gain=5:
layer6 3 cue 翻 + attribute 2);**`full_36_exact=unverified`**(pass 项负涟漪工件不足未复核,风险低非证伪)。
attribute 治标**只救 2/4**(attr_mod_002/003 词 30k score<0.1395 未救,治标复发活证据)。**B** 默认 cue 关
受控 30/36·多义 5/10 锚不变 + cue-on positive control 8/10(标注非能力分);**E** 历史锚读 declared scene、
live 守护属本站 check、三世界不混;**C/D** 引用 `m6b_floor_repair_1_check` 在网。结论:30k floor confound
**practically cleared 可继续观测**,非"36 题 floor 硬验 ≥30"。run_all 33→34、`--all` 41/41。

**M6B-CROSSDOMAIN-CORPUS-1 完成(2026-06-21,只造真实跨域桥压,不接信号侧)**：
真实来源为 Leipzig `zho_news_2007-2009_1M`、`zho_wikipedia_2018_100K` 与
Wikimedia API 定向/宽检索中文 Wikipedia 页面原文；无 LLM 造句、无模板改写。目标 surface =
压力/波动/结构/力，各分 physical/abstract 两个 lab verification bucket，**8 桶各 100 条
(75 learning + 25 held-out probe)，四个 surface 双侧均 1:1**；另取 400 条 tokenizer 复验
不含目标 token 的真实背景句，合计 **1200 = 1000 learning + 200 held-out**。学习/探针文件
仅 `sentence_id/text/source_ref`，verification bucket 只在 lab ledger，零标签泄露。候选扫描
1,100,107 句；去重前 10,739、保留 10,358，拒绝精确重复 380、近重复 1。四种顺序成员集合
逐位一致；source/revision/许可/校验和入 `source_inventory.json` 与 Wikimedia receipt。
`python -m weilan.lab.crossdomain_corpus_m6b_check` PASS。**本站只证明桥压材料充足，不产生
overmerge verdict**；其后已按 PREFLIGHT→OBSERVATION→COUNTERFACTUAL 分站。

**M6B-OVERMERGE-PREFLIGHT-0 完成(2026-06-21,只冻结考场、不观察病理)**：
`m6b_overmerge_preflight_0` 冷读 CROSSDOMAIN 1200/1000/200 工件并复验四 order；聚类常量只从
`weilan.memory.type_clusters` production authority 读取，AST 唯一定义、导入路径、export、源码值、
运行时值与 declared expected 全部一致，禁止别名猜测；real embedding provider 及 tokenizer/lexicon/
scheduler/scorer/source hashes 已封入 scene。四 order 各做两次有界 smoke，持久化仅含 path receipt；
临时 cluster/type/deposition 状态全在已删除 throwaway namespace，`observation_inputs=[]`。完整 42 题
cold+replay 两次确定重放，保存两套各 36 行逐题 winner 档案；`full_36_baseline` 明示
`scene_baseline_only`、不参与 overmerge verdict、禁止解释能力变化。五类 OBSERVATION schema 与
四 order × 100/250/500/750/1000 exposure matrix 已冻结。输出仅 `preflight_ready`；
`python -m weilan.lab.m6b_overmerge_preflight_0_check` PASS。OBSERVATION/COUNTERFACTUAL 均未运行。

## 开放缺口

- FLOOR-REPAIR-1 + VERIFY 完成(layer6 scoped cue + attribute 降门 + 锚迁移;floor **32/36 救题侧硬验**、
  full-36 exact unverified、confound practically cleared,41/41)。**layer4(002)缺口**:产品兑现待 M4b 召回
  闭环扩展或单独站。**attribute 治标只救 2/4**(attr_mod_002/003 已没救到),会复发、根治动 M1(上交 M7 待裁)。
  **CROSSDOMAIN-CORPUS-1 + OVERMERGE-PREFLIGHT-0 已完成；下一步 =
  M6B-OVERMERGE-OBSERVATION-1**。只能按冻结 scene 跑四顺序观察，不得提前选嫌疑或干预；
  floor artifact 已补全 36 winners，身份仅为 scene baseline。
- M6b 规模墙:WALL-1/2/3 已拆 store(delta + occurrence reuse)/ recall(index+numpy+centroid)/
  online(centroid cache);**WALL-1d 已拆 checksum(manifest,@5k 314→185 退位为第二);store 仍第一墙
  (~503s@5k,store/recall ~3.5x),主头 backend_write(301@5k superlinear);WALL-1f/1g 已证
  row-diff 结构省写但无安全 SQL形态胜 surface rewrite,存储写形态路线收口,待重排地形**;
  recall 第二、kernel linear、per-cluster cosine = 簇数归 M6b 不拆。
- 输出边界:已有检索式嘴(M5),但尚无生成式复述/多轮对话层;答案仍以
  结构化读出和血统为中心。
- OOV 零弃权:先天规则层对词表外内容词满信心做句法,噪声沉积
  未被任何判分线咬到;折扣机制按裁决推迟(M5 血统/M6 规模触发)。
- 能力归因:现有分数主要来自先天规则与外借嵌入几何;"结构沉积
  产生能力"的核心赌注仅有零星正向证据(复读修复 28→30),
  系统性验证在 M6(预言已预注册,见 CORPUS-2)。
- 嵌入断奶曲线未开测:沉积结构何时能在已活词上接管相似度判断,
  无测量(M6 观测候选)。
- 自调节为零:全部校准参数人工设定(M7)。
