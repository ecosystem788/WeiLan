# DECISIONS — 裁决账本

只增不删。每条:日期、裁决、证据指针。

## 2026-06-11

- **agent_gate 弃用**,验证以可证伪检查为准(用户指示)。后由
  `weilan.lab.run_all` 接任主门禁(每个聚合检查都演示过会失败)。
- **旧链定性**:20.6 为旁路检索管道(标签即信号,嵌入由标注 one-hot 构造);
  20.4d 角色分数为按句查表;主语义链从未接触语料。证据:代码审查
  (现 legacy/semantic_deposition/、legacy/docs/ 内旧文档)。
- **方法宪法确立**:可证伪优先——不能失败的证明没有内容;先造能杀死主张
  的测试再做主张;理论证伪则停止项目(用户批准)。
- **20.8 诚实链立项并完成 a–f**:
  - a 分词/occurrence:42 句 168 token 零生词,标签隔离机器强制;
  - b 语言→差异:8 条功能词规则(源码零中文字面量),分布画像自语料归纳;
  - c 多步竞争:守恒、边际 0.23→0.89、24 步寡头必崩可归因、有界复现推不翻句法;
  - d 评测:留一法 30/36=0.83,留一=复位(无自我确认),回归地板布防;
  - e 消融:A 0.50 / B 0.83 / C 0.83,**裁决 kernel_weak_edge**(预先声明
    裁决表,阅卷人独立复刻);A 与 B/C 精确互补(A 强多义,B/C 强句法);
  - f 双向语义审计:9 对比对分开+2 同义对合并+否定位承重。
  证据:weilan/lab/ 各验证器输出。
- **20.8f 审计判据修正**:全局碰撞判据由 contrast_key 改为 expected_role。
  起因:审计开火于 狗咬人 vs 人被狗咬,调查证明系语态归一化成功而非过度
  合并(contrast_key 编码表层对比)。审计由此升级为双向(防合并+防分裂)。
- **三区重组**:本体 weilan/、实验室 weilan/lab/、阁楼 legacy/(顶层)。
  边界机器强制(layout_check);旧 wir 中引用旧链的五件入阁楼,核心保留。
  内核边界全程未破;WIR/runtime 之债记账,还款于 M3/M4。
- **死刑线设定**:内核死刑线在 M2(仲裁战),理论死刑线在 M6(规模涌现)。
  见 ROADMAP.md。

## 2026-06-14

- **M6a 质量门口径裁定:记录+标记,非硬门(对齐 spec 观测语义,不洗绿)**。
  10k full run 8004.6s,四联仪表盘有效、Zipf provenance 匹配;六票触发
  symbol_o1/numpy/incremental_persistence/stream_history_externalization,
  批量嵌入与 PERF-1b 未触发(冷嵌入转热后非主墙);主墙 store/recall/online 皆
  O(N²)。spec 检查③本意为"地板被记录+篡改自测",≥30 是仪表盘观测("是否仍守")
  ——据此 check_quality_floor 由硬 raise 改为**记录 floor + quality_gate_pass=False
  + m6b_direct_path=blocked**,失败响亮入账非静默(对齐"诊断非门禁";不违"冷过不
  洗绿"——失败更精确更响)。证据:memory_store/m6a_scale_probe.json、
  weilan/lab/m6a_scale_probe.py。
- **M6a-PROFILE-DRIFT-1:真实规模开放词表首次实测腐蚀受控判断——记录在案、
  修复预注册、不热修(用户采纳)**。29/36 唯一失分 = attr_mod_001
  「红苹果放在桌上」(期望 modifies),**5k 即翻**(0/2k=30;探针漏测 5k 地板)。
  根因消融证死:真实新闻把 property_score(红)=后谓率 0.60→0.375 稀释,越过
  **SVO_LEFT_PROPERTY_CAP=0.4**,SVO 规则误升「苹果」为谓语吃掉它,裸定语
  modifies 槽不生(词对门 0.2 未跳)。**三证**:records-only 精确复现 29;胜者
  recall_sup=0;冻结画像(records/recurrence 仍真实)恢复 30/36。**排除**:
  clone/fast-floor 假象、类型过并、recall 压偏、记录不细——均证否。系 M1
  「经验补全先天」对偶;注意 M1 的 profile_prenominal 机制是**词对门 0.2**,与
  此处翻车的 **SVO-cap 0.4** 非同一道门。**裁定**:此为规模揭示的设计弱点(比率
  被开放词表稀释),非编码 bug、亦非无害;但 role_rules 是先天层、全网涟漪、紧挨
  M1,按宪法"测到墙再动/不为概念建造"——本站只记录+预注册,**不改 role_rules**。
  原 4 点建议:#3 经代码核查**改错了层**(改词对规则,真门在 SVO 规则)且会静默
  改写 M1 零样本测量,**否决原文**;#1/#2(探针观测+诚实裁决)**采纳**。修复站
  specs/M6a_profile_drift_design.md(靶=SVO-cap 稀释鲁棒性,M1 显式受保护,带杀死
  测试),待裁决后实现。证据:weilan/lab/m6a_profile_drift_probe.py(诊断+冻结消融)。
- **M6a-PROFILE-DRIFT-1 修复落地(形态C,用户裁定方向二"不硬排除交竞争")**。
  实现:role_rules._pair_candidates 的 **type_of 分支尊重** SVO/voice 排除、
  **modifies 分支(裸定语/的连接)豁免**;generate_role_candidates 仍传
  excluded=(rel_idx,)。一处先天层改动,无中文字面量(rules_20_8b 绿)。
  **形态A→C 转折(可证伪实证)**:先试形态A(generate excluded=() 全不排除),
  run_all 当场否决——SVO 句相邻对落 type_of 分支造虚假 type_of,破 m5a(10/12)/
  m5c(噪声重写 q06/q11)/overmerge;回归网抓副作用,收敛到形态C(只豁免 modifies)。
  **杀死测试全兑现**:0/5k/10k 真实流地板恢复 30/36 且 attr_mod_001 复正;M1 零位移
  (profile_strict 0/4、few_shot 4/4,M1_PASS);6 旧失分不假修(batch 30/36 逐题
  不变);无新裸定语假阳(变异演示 head 压破词对门 0.2 则不救);不写内容词特例;
  run_all 24/24(521.3s);M5 问答/噪声不变。诊断器官随修复**反转为"修复回归"**
  (原冻结消融证据见上条与 logs)。**为何方向二非方向一**:方向二贴内核(结构提
  候选、竞争定胜负)、对 M1 零影响、不引入隐形调参(方向一平滑/下限估计 100k 可能
  复发)。回归网 23→24。证据:weilan/language_ingress/role_rules.py、
  weilan/lab/profile_drift_m6a_check.py(入网,变异=漂移破词对门则 modifies 消失)、
  weilan/lab/m6a_profile_drift_probe.py(端到端真实流 0/5k/10k=30)。
- **M6a-PERF-WALL 总纲立站(用户裁定):性能从"能跑"切到"能扩"**。依据 M6a-SCALE-PROBE
  10k 实测墙地形(store 3161.18s O(N²) 最大墙 / recall 2443.62s / online 925.07s
  复杂度墙 / 内存 ~17KB·句→10⁶ 约 53GiB 上限墙 / kernel 237.85s 暂非墙)。六站
  WALL-0..5:0 算力画像(基线仪表) / 1 sqlite 存储+stream 外部化(最大杠杆) /
  2 recall 确定性 exact index+numpy / 3 online 高频簇 O(1) 签名 / 4 audit-light+
  kernel perf watch / 5 parallel probe+硬件对照。**存储 sqlite-first**(标准库、
  事务、增量写、索引;落盘全是结构化符号、无大向量——former 向量按 ONLINE-ADOPT
  不序列化),**log/shard 仅退路**(实测延迟不达标才转,阈值留 WALL-1 基准定,不预设
  魔数)。**WALL-1 必先建 StorageBackend 接缝 + 影子双写/双读逐位等价、run_all 不动
  后再切主链**,不直接换心。**八条共享红线**:确定性+冷读一致、缺依赖降级、语义等价
  (逐位或容差证书)、run_all 不退、并行不进主帧循环、近似索引不偷可复算、外推只排
  票序不报绝对时间、不碰内核动力学。**UHD620 暂不进主路线**(微澜慢在 I/O/对象/索引,
  非大矩阵乘),只作 WALL-5 对照,WALL-0 实测浮点占比后正式定性。目标=跨 2-3 数量级
  到 10⁶-10⁷,非常数提速。四处措辞用户确认:浮点占比不判死、WALL-1 可证伪点
  (O(N)→O(delta)+active window+逐位等价)、WALL-4 kernel 每千句 >50% 触发 PERF-1b、
  sqlite 退路阈值留基准定。详单 specs/M6a_perf_wall_design.md。先做 WALL-0(薄、
  只测不改、不入 run_all)。
- **WALL-0 算力画像完成:微澜"非 FLOPS 受限"从直觉变数据;UHD620 优先级低正式
  入账**。热稳态 1200 帧 cProfile 四类 self-time:io_store 35.2% / python_loop
  36.3% / vector_numpy 18.1% / kernel 10.4%(TOTAL 159.76s;RSS 768MB,主要模型
  常驻;cold_encodes=0 全热)。**浮点仅 18.1%,I/O+Python 对象占 71.5%**——微澜
  瓶颈在序列化/对象/索引/复杂度,非大矩阵乘;与 LLM 互补,更像数据库+稀疏结构
  生命体。**裁定:UHD620 暂不进主路线**(只加速 18% 浮点小块且本身弱),仅作 WALL-5
  对照;16GB+4C8T 足够支撑下一轮结构优化验证。这给 WALL-1..5 立 before 基准:拆
  io_store(WALL-1 sqlite)与 python_loop(WALL-2/3 索引/签名)是主战场,kernel
  (WALL-4)暂非墙。探针 weilan/lab/m6a_compute_profile.py(只测不改、不入 run_all、
  profile_nonvacuous/share_consistent + 两变异自测绿);原始输出
  logs/wall0_compute_profile.txt(gitignored)。
- **WALL-1a 完成:存储接缝 + sqlite 影子 + 逐位等价(地基,未拆墙)**。StorageBackend
  接缝(json 主 / sqlite 影子 / dual 双写),store.py 公开 save/load 分派(默认 json
  **逐位不变**,import 无循环);sqlite 单 .db 多表、主索引关系化、确定 ORDER BY、REAL
  往返。**逐位等价三证**:5k 快照往返 smoke + storage_backends_agree(dual 双读 7 字段,
  入 run_all 24→25)+ sqlite resume bit-equal(backend-load 比较);防篡改 checksum +
  对比器变异。修单 .db 多表边界(表未建→空,等价 json 文件不存在)。**延迟基准(5k):
  sqlite 全量写 ≈ json**(semantic 1.22x、type/stream 持平,文件小 20%)。**裁定:sqlite
  路线延迟达标,不需 log/shard 退路;但全量写仍 O(N)/次,store O(N²) 墙未拆**。
  **范围诚实界定(实现后修订,留痕)**:WALL-1a = 接缝+影子+逐位等价+基准;**O(delta)
  增量写(真拆 store 墙)+ active window 内存有界 + M4a check 去 raw-file 耦合,全归
  WALL-1b**。诚实发现:M4a check 的 resume/no-future-leak 锚用原始 .json 文件 diff 绕过
  接缝,sqlite-only 跑失败(check 文件耦合,非 resume 坏;sqlite resume 真等价已实证),
  切主链前改其走 backend。证据:weilan/memory/storage_backend.py、
  weilan/lab/storage_backend_wall1a_check.py、run_all 25/25(536.8s)。回归网 24→25。

## 2026-06-13

- **M6b 入场票正式定为六张 + M6a-SCALE-PROBE-1 考前申报定稿(用户裁定,
  测先于建)**。10⁶ 时间估算经复查修正:当前代码受符号 O(k²)+冷嵌入+
  内核全量步三重影响,实际数天-数周(非线性两天);三件票(符号 O(1)/
  批量嵌入/numpy)降到约一天级(内核成新底 19-36h);+PERF-1b 局部
  更新才进一夜级(6-10h,CPU 估)。复查再补两张:**第五张增量持久化**
  (type_store/stream_state 每次重序列化全部 = 累计 O(n²),与刚拆的
  online_type_store 同病,**预判最先触发**);**第六张 stream history
  外部化/内存有界**(scheduler 全握 texts/recurrence_refs)。裁定:不盲建,
  M6a-SCALE-PROBE-1 装"时间+I/O+内存+质量"四联仪表盘,真实 Zipf 语料
  2k/5k/10k 实测斜率,六触发器命中才回收对应解法;探针不进日常 run_all
  (诊断非门禁);外推只排票序不报绝对时间。PERF-1b 是"复用模式重写"非
  复制粘贴;audit-light(规模下不记完整 StepRecord)为正交轻刀。
  详单:specs/M6a_scale_probe_design.md。**仍待实现,先落申报。**

- **ONLINE-ADOPT 通过:scheduler 切在线类型形成,M4c 735s→142s,
  规模悬崖拆除**。批量 O(k³) recluster 退役(build_type_clusters 保留为
  小语料先知 + M3c/M3d 调用);scheduler 每帧 ingest 进在线 former,
  recluster 退化为快照。**性能教训(再次:先 profile 再下结论)**:
  M4c 首切仍 735s,profile 揭示 50/71s 在 JSON 序列化在线库的 384 维
  浮点向量(非聚类!),非我先疑的符号项 O(k²)。解法:former 不落盘,
  冷启动从已持久化 texts 重建(O(n) 一次,确定性,resume 逐位一致)。
  等价实证:M4a 四锚+M4b 同句异史+M4c 地板 30/36+M5c 全绿,受控 42 句
  在线=批量。全套 1588s→909s,23/23。
- **回归网分层策略裁定(用户)**:"回归网只增不减,但回归网分层"。
  run_all 保持日常主门禁(验机制+小切片不塌);M6b 10⁶ 不进日常 run_all,
  设独立规模门禁(scale command/spec/receipt),全量结果归 STATE/DECISIONS/
  logs 不每次重跑。不建复杂 run_fast/full/scale 脚手架(防先造管理)。
  优化顺序:REGRESSION-PERF-1(doc_check 去重,目标~800s)→
  REGRESSION-SNAPSHOT-1(42 句世界站内共享快照,下游保留各自变异自测,
  不熔成一坨)→ M6a-SCALE-PROBE-1(真实斜率)→ M6B-GATE-POLICY。

- **ONLINE-2 暂停,转为待触发——误判纠偏(用户裁决)**。ONLINE-1 对抗炉
  报 `separated=False`,曾据此注册 ONLINE-2 触发并实现 regroup-on-emergence。
  **严格逐句复测推翻该触发**:先水果后公司的对抗序聚类与 batch / 自然序
  **逐句一致**(水果簇含全部水果 + 苹果公司 + 苹果股价上涨 两个 M2a 硬币局
  歧义词;产品簇含三个清晰产品句)。`separated=False` 仅因两歧义词留水果
  ——batch 自身亦然,**不构成 lock-in**。既然红测试不红,**不为不存在的
  病建器官**(宪法第 2 条);regroup 实现代码未提交、已回退,ONLINE-1
  (973655c)保留。这不是"ONLINE-2 失败",是流程自纠:红测试被复查、
  错误触发被撤销、器官未乱建。真实发现(多 shuffle 下顺序敏感性:歧义换边
  可接受 / 清晰义项错放·孤簇为 watch,n=42 罕见)转入 order-sensitivity
  审计。**ONLINE-2 触发位保留**,触发条件改准为"清晰义项在多顺序/真实流
  稳定错放且非歧义硬币局且不随语料收敛"。下一步 ORDER-AUDIT-1(薄,只升级
  测试归因不建器官)+ ONLINE-ADOPT(让 M4c 停 batch recluster)。
  详见 specs/TYPE-FORMATION-ONLINE_design.md。
- **(已撤销)ONLINE-2 改向申报 / 考前申报**(commit 69a82ac, d63f309):
  内容保留作过程记录,但器官不实现;以上"暂停"裁决为最终口径。

- **TYPE-FORMATION-ONLINE-1 交付 + 对抗炉触发 ONLINE-2**。在线类型
  形成 candidate 5/5 硬检查 + 6/6 自测绿:受控 42 句与批量逐项相同
  (苹果 [17,3] 分对、控制单簇);确定性(质心存和+计数,非迭代均值)、
  持久化(子进程冷读续算逐位一致)、numpy 同口径、乱序容差内。
  **不切主链**(candidate vs batch),三四层未建只预留事件名。
  **科学发现**:对抗炉(先水果后公司最坏序)证明 lock-in 真实——
  公司义被部分吸入早期水果簇,自然序 oracle 过而对抗序失败。这是
  预先注册的红测试,**逼出 ONLINE-2**(压力/分裂/重组),目标让对抗炉
  separated 且不破回归网。检查入回归网(22 套件)。判据:第三四层是
  失败诱导器官,现由实测红测试正式触发——非预防性建造,符合宪法。
- **性能墙定位 + TYPE-FORMATION-ONLINE 立项(M6 前置)**。profile 确认
  墙在类型聚类(recluster 占 76%,核心 cluster_surface 两两 cosine);
  两病:A 复杂度(每 50 帧全量重聚 O(k²~k³)/表面,10⁶ 必死)、B 常数
  (纯 Python cosine)。裁决(用户):批量重聚改**在线沉淀+有界复议+
  坍缩重组**;numpy 重新界定(零强制依赖=可导入+fallback,非禁用;
  治 B 不治 A)。M6 规模口径校准:原"千级"与 CORPUS-2(10⁶-10⁷)漂移,
  分层为 M6a(千级,涌现苗头)/ M6b(10⁶,坍缩死刑线)。
  实现纪律(用户裁决):**第三四层(压力/分裂)不预防性建,是失败诱导
  器官**——ONLINE-1 先建一二层(provisional→stable,复用 MIN_OCCURRENCES=4
  /RECALL_MIN_SOURCES=2 雏形)+ 对抗炉(水果苹果后灌公司苹果);对抗炉
  红了才进 ONLINE-2 建 split/regroup。三样预写:事件词表(type_pressure_
  observed/type_split_required/type_regroup_event)、失败触发条件、
  禁止 silent history rewrite(只追加不偷改,在线化的魂)。确定性
  (质心存和+计数非迭代均值)与持久化(在线状态升 type_store v3)
  为硬约束。设计详单:specs/TYPE-FORMATION-ONLINE_design.md(待实现)。
- **文档系统两日试运行后校准(本窗口收尾)**:CLAUDE.md 三区地图补
  memory/runtime/speech 三器官 + wir 改为"M3b 已审计采用";资源节
  纠正冷启动谎言(嵌入由"未安装"改为"已安装 M2 起在用",provider
  接缝指向 embedding_provider.py,补持久缓存与 memory_store 说明);
  启动协议补 run_all 时长与每站工作法;STATE 顶部加"当前进度"指针
  (M1–M5 通过,下一站 M6)并标注能力表为基线非现状。doc_check 绿。
- **嵌入持久缓存(基础设施)**:向量按文本落盘
  memory_store/embedding_cache.json(gitignored 可重建),跨考卷/
  跨重跑复用。语义不变(JSON 浮点往返无损,命中与现算逐位相同),
  M4a 逐位锚不破由回归证明;run_all 817→573 秒(叠加 M5c 快照复用)。
- **外聘第二批验收(本窗口)**:OBS-2(观察舱 v1,并 M1/M2)有条件
  验收→补交付记录转正;OBS-3(观察舱 v2,并 M3)同;QA-1(问答舱
  v0,血统问答前端)验收通过(实操 谁咬人→狗血统可见 / 谁飞→弃权)。
  三单零越权、数字只来自被调返回值;制度成熟,交付记录已立为前置项
  (AGENTS.md 固化)。验收细节见各 specs/。
- **M5c 证据口径补强**:M5c 改读 M4c 的 1042 帧冷过快照
  (1000 新闻 + 42 考题首遍,复读强化前),M4c 另留 1084 帧复读后
  快照供自身审计。补强理由:避免"噪声不改写问答"结论吃考题复读
  强化红利。同步补强:M5c 血统自证覆盖 M5a+M5b 全 22 题,同位竞争
  统计纳入 M5b 解析出的主查询与 join 条件,同位定义收紧为同角色+
  同侧位+同词(反侧同词不构成实际 ask 竞争);空统计坏路改为真实
  `trigger_stats({}, ...)` 被拒;run_all 输出逐项耗时并按 M4c→M5a→
  M5b→M5c 表达依赖。
- **M5c 通过,M5 言语站收官。裁决项 2 判决:CONFIRMED-DEFERRED**
  (复现门足以防噪声误导问答,OOV 折扣维持推迟)。活过 1000 句
  真实新闻(污染库 5450 条),22 道受控问答逐题不变;146 条噪声
  元组过门但同位竞争 0。诚实记账:同位 0 部分因门、部分因新闻
  词汇不碰受控词,词汇重叠压力测试留 M6。架构(用户裁定):M4c
  流一次留快照(memory_store/m4c_real_snapshot,gitignored),
  M5c 只读复用、缺快照提示先跑 M4c 不重流——回归网只增几秒非几
  分钟。noise_probe_m5c 为纯函数库。检查入回归网(21 套件)。
- **M5b 通过:NL 问答 10/10——ROADMAP 问答线在活过的语料上兑现**。
  机制裁决:问号即占位,零新解析器——疑问词替换为词表外占位符
  后走既有规则层(M4c"规则层对未知内容照常做句法"的发现在此
  变成正资产);join 条件从问句自身解析长出,非手工规则。
  疑问词入闭类(谁/什么/哪个/吗);非问句显式拒绝;弃权照旧
  合法。M4c 观测数字允许小幅移动已申报(疑问词不再算内容词)。
  检查入回归网(20 套件)。
- **M5a 通过:微澜第一次开口,12/12 满分**。嘴 = 检索不生成;
  每答带血统;血统即查询(同句 join = 血统句集交集,盲 join 自测
  证明承重);无据弃权为合法答案;血统自证(弱形式)机器看守。
  问题表定于仪器空跑清册之后、考卷运行之前(测嘴的忠实,非重考
  解析器,出题对准真实库存系正确方法论)。读出考卷免嵌入模型。
  检查入回归网(19 套件)。
- **M4d 通过,M4 帧流站收官**。用户激活(回归总时长不可接受,
  绊线指标未触发但总量级触发裁决)。三项语义不变优化(增量画像/
  检查点持久化/增量重聚),等价由 18 套件+M4a 四锚+批流分歧三数
  逐位不变实证;唯一契约修订(逐帧落盘→检查点 K=10,崩溃重活
  ≤K-1 帧且确定)申报先行留痕。run_all ~50 分钟→817 秒。
  不做清单同样留痕:numpy 违零依赖红线;PERF-1b 此墙非彼墙不动。
  开放缺口章节同步换血(清五条陈账,立四条实账:M5 嘴/OOV 弃权/
  能力归因/断奶曲线)。
- **M4c 通过(首考红后用户裁决,口径从窄)**。首遍 28/36 归类
  prefix-honest cold pass(前缀诚实冷启动观测,非失败);判分线
  修订为 raw exam replay 后 ≥30/36(实测 30/36)。三数并存留档:
  批量 30 / 冷过 28 / 复读 30;失分两题系画像依赖(判分时刻
  红 谓词画像为 0),非真实语料腐蚀,召回通道对照定罪无罪。
  **OOV 零弃权裁决:推迟**——重要发现但未咬判分线,立刻建折扣
  会新增校准参数并扩大本站为"无知建模";5484/208/0.000 作 M6
  规模基线落档,待 M5 答案血统或 M6 规模证明噪声实际误导召回/
  问答再建。执行口径:冷过不洗绿,零弃权不洗预期。感官换装两件
  (空格预切分+标点闭类)与 Leipzig 千句切片随站交付;检查入
  回归网(18 套件)。
- **M4b 通过:闭环闭合——前文改变后文理解(ROADMAP M4 通过线)**。
  同句异史考试 4/4 非失败 + 2 强翻转(申报线 ≥3 非失败 + ≥2 强,
  踩线过)。苹果很新 在公司史/水果史下分别归属两簇;重/大 探针
  在公司史下诚实弃权(弱翻转,方向合理)。胜者元组通道有界
  (cap 0.15 对齐复现,审计零越界,42 句流开火 14 次零翻转——
  结构免疫回归成立);盲探针必弃权(理解来自活过的流,非机器)。
  M4a 四锚在新调度器下由回归网持续覆盖。检查入回归网(17 套件)。

## 2026-06-12

- **语料扩量来源议定(M3 末,用户授权)**:200-500 句阶段由 Claude
  自产受控语料(具象场景,五组结构延伸,考/学永久分家,带 manifest
  与出处记录)。corpus/ 内旧 12.x 语料(weilan_corpus_growth_*、
  growth_2_*、controlled_corpus_12_0 等)与旧生成器
  (CONTROLLED-CORPUS-GENERATOR-12.0.2)经审查判定**不可用于新链**:
  内容为自指元语言(谈论微澜自身的模板句,无施受/因果/多义等可测
  语义结构);模板冲压会制造假吸引子(复现统计被模板重复污染);
  自带 tokens 字段属于伴生标注且切分破损;schema 面向旧 record/shard
  链。列为 legacy 回收候选。现役语料不变:20_6(42 句考试)与
  generalization_probe_m1。扩量期分词策略:先维持受控词表
  (零外部依赖),千级再按进场表上 jieba。
- **总体规划确立**:目标形态"结构语义生物",器官图,M1–M7。见 ROADMAP.md。
- **WIR/感知帧概念定位**:目的保留、旧形式废弃;WIR 于 M3 作记忆 schema
  回归,帧于 M3(召回共在边界)/M4(帧流主循环)回归。理论仅供参考,
  取件须经工程验证(用户确认)。
- **文档系统重建**:新五件套(CLAUDE/STATE/ROADMAP/DECISIONS/logs)+
  theory/ + 文档可证伪(lab/doc_check)。旧 WEILAN_* 文档与旧模块 README
  随旧代码入 legacy/docs/;README 形式退役,契约下沉至模块 docstring;
  例外:corpus(数据)、legacy(门牌)、KERNEL-PRINCIPLE-CONTRACT(内核
  长期契约)。机器能回答的,文档不写,只指。
- **工程策略四项议定**(性能/语料注入/LLM 库/前端),全文见 ROADMAP.md
  工程策略节。要点:性能测到墙再动,PERF-1b 旧方案 M3/M4 启用,留一法
  规模化后改 k 折;大规模注入排 M3 后,学习/考试语料永久分家,弃权率为
  扩量指标;LLM 按角色进场(出题人 M1 → 嵌入 M2 → 分词随扩量 → 解析
  M2 后 → 嘴 M5 后),红线澄清:LLM 标注学习语料 = 标签洗白,违宪法
  第 3 条(已写入 CLAUDE.md);对话前端绑 M5 并围绕答案血统设计,观察舱
  (lab 静态 HTML)随 M2 交付(用户授权 Claude 裁量,已定)。
  用户批准:M2 网络安装放行;语料来源 M3 末再议(树库转考题路线已记录)。
- **外聘执行者制度建立**:AGENTS.md(Codex 守则,三禁:不设计检查/不定
  参数/不自行发挥)+ specs/ 工单制;首单 OBS-1 观察舱。信任放在制度里:
  外聘代码过同一道门(run_all+边界+红线扫描),验收三件套由 Claude 执行。
- **doc_check 首次实战裁定**:用户提交流程的 generate_repo_tree.py 自动
  重生成 REPOSITORY_TREE.md 于根目录,触发文档检查。裁定:自动生成物 =
  机器在回答,合法;白名单放行并入契约表(不许手改,不作真理来源)。
- **OBS-1 验收通过**:Codex 首单(观察舱 v0)交付合格——守单、零越权、
  本体零触碰、run_all 属实、8 项实物抽查全中。外聘制度首次完整闭环
  (工单→实现→交付记录→三件套验收)。试用期通过,可发后续工单。
  验收细节见 specs/OBS-1_observatory.md。
- **M4a 通过:帧流调度器 v0,微澜第一次连续地活**。weilan/runtime
  重生为调度器;前缀诚实语义申报后实现(实现前修正:原"流批等价"
  申报作废,数学上不可能且与通过线矛盾;诚实锚改为重放确定性/
  断流恢复等价/无未来泄漏/批流分歧观测,全绿)。批流分歧首测:
  297 共享 / 13 流独有 / 9 批独有。帧流状态库 stream_state.v1;
  原子替换加 Windows 重试(实测杀毒占用)。附带修补 layout_check
  边界缺口(memory 未扫描+重生器官误列阁楼名单),本体 6 包全
  覆盖。检查入回归网(16 套件)。
- **CORPUS-2 真实语料纲领立项 + 达峰-坍缩-收敛预言预注册**(用户
  裁定免讨论直接执行)。预言在微澜见到任何大规模真实语料之前注册:
  用户原始表述(不择语料,足够多则结构达峰后坍缩收敛)+ Zipf/Heaps
  约束下的分层修正(高频层先收敛;**死刑形态 = 高频层结构数线性
  增长不衰减**,即 M6 死刑线的真实语料形态)。第一轮证伪量程
  10^6-10^7 句(100MB-1GB),TB 不必要也不可行。选型:Leipzig
  中文新闻 1M 句包(规模主力)+ CHILDES 中文(M4 切片来源)。
  数据 gitignored,出处/校验/审计入 git;只采购不喂,首次摄入在
  M4 带检查进。详单:specs/CORPUS-2_real_corpus_program.md。
- **M3f 收官(检查⑤判分线修订,用户批准选项 A)**:接受带间隙证书的
  框架分裂为合法类型结构(类型 = 上下文模式束,可含框架型;口径
  沿用至 M6 涌现观)。修订线:控制簇数 ∈[1,3] 且每簇 ≥2 成员
  (无证书碎裂不可能伪装通过);米/光 ≥2、苹果 ≤5、地板 ≥30/36 不变。
  修订系看过 v2 二考结果后作出,完整留痕于 M3f spec;防再犯条款:
  控制簇超 3 即红,不得再次就地放宽。终考 5/5 绿+8 自测;检查入
  回归网(15 套件)。**M3 全站收官(a-f)**。
- **聚类判据 v2 落地与二考(申报 d1df0f7 先行)**:天花板 0.46 +
  凝聚间隙 0.125 + 2+2 规则(孤点吸附)。回归护栏全守:M3c 9/10
  (敏感性 0.05→9 / 0.125→9 / 0.25→8,坐平台),M3d 8/10 一分不欠;
  苹果旧世界并为 2 簇(产品组分出,股价上涨失救、fruit_002 获救,
  净分不变)。扩量二考:碎裂自 鱼4/鸟7/树7/桥7/船7 收敛至 鱼2/树2,
  其余全绿。语料交付缺陷修复:A 族 3 处语态命题重复(违自家申报)
  替换为新命题,生成器加命题级去重断言(该断言首跑即抓到全部 3 处)。
  残余分裂均带间隙证书(鱼 0.185 猫框架簇 / 树 0.177 因果对),与
  苹果真义项信号 0.213 同量级——"框架子结构 vs 义项分裂"纯几何
  不可分,系测量结论;检查⑤判分线裁决上交用户。
- **M3f 首考:4/5 绿,检查⑤红——如实记录,不调参救分**。绿:零标注、
  零 OOV(276 句学习语料,44+2 新词)、318 句规模完整(q 守恒+血统
  闭包+防篡改)、**考试地板守住(联合世界复位 30/36,积累未损害判断)**;
  弃权 0/441(观测)。红:新单态控制全碎(鱼4/鸟7/树7/桥7/船7 簇),
  米/光 过碎(7/8 簇);苹果保持 4 簇。根因实测:各表面同义对相似度
  基线天然不同(咬 0.687 / 苹果 0.476 / 鸟 0.318 中位数),绝对阈值
  0.46 系苹果几何的派生物,不跨表面迁移——机制性发现,非仪器误差。
  理论(20.4a)早有预言并开方:双峰/相对间隙判据。M3c 聚类判据
  v2(相对化)需新申报新考,待裁决;本检查暂不入 run_all(红检查
  不入门禁;回归网只增原则在裁决后兑现)。
- **M3e 通过,M3 沉积站收官**。复现门 RECALL_MIN_SOURCES=2(不同来源
  句数,考前申报于 commit cd2b75d):60 条记录 7 条入召回,孤证留库
  不入共在集。门槛变量裁决理由实测兑现:重放免疫(同语料二次沉积
  推不开门)成立,而 win_count 冒牌门在重放下会放行弱记录——
  不同来源数是承重选择。M3d 回归护栏 8/10 不动。过程中自测抓到
  考卷自身缺陷一处(删库演练被检查内部的存库动作复活),修复后
  全绿——变异演练看门的实证。附带修订(申报内声明):M3d 检查⑤
  非空判据改为全语料存在性。检查入回归网(14 套件)。
- **M3d 通过:召回 LOO 8/10,踩线过申报线(≥8/10,不另立新线)**。
  Working Frame v0 上岗:帧=句内出现+召回类型+召回胜者元组+provisional
  归属;归属规则零新参数(复用 0.7/0.3 混合相似度与 0.46 全局门)。
  评分比 M3c 更严苛:被考句整体移出聚类世界(41 句建库)后仅凭库召回。
  如实记录:M3c 批量聚类中股价上涨的双人簇获救在 LOO 召回下不可复现
  (公司簇失去该句后证据不足),perturb 组 4/4 由召回转移命中。
  弃权诚实:库无此表面零归属;阈值门承重(变异演练:禁用门即假阳性)。
  类型库 v2(携带成员出现上下文)——召回仅凭库,不回读语料,
  子进程冷读实测一致。帧不持久:过夜的只有沉积库与类型库。
  检查入回归网(13 套件)。申报先于考卷运行入库(commit 3705238)。
- **M3c 通过:多义 5/10 → 9/10**(申报线 ≥8/10)。聚类=0.7嵌入+0.3符号,
  阈值 0.46(量纲修正后);四旧失分由簇标签转移获救,股价上涨与苹果公司
  直接配对获救(质心硬币局的局部解);唯余汁水孤点。敏感性 0.40/0.46
  →9、0.55→7,裁决在平台不在刀尖。单态控制零虚假分裂;instance_of
  经 WirVerifier 闭包验证(WIR 新链首战+首次变异演练);类型库持久
  防篡改。检查入回归网(12 套件)。
- **M3c 聚类阈值量纲修正**(考前,未跑任何判分):申报 0.55 系原始
  余弦刻度误用于混合刻度(0.7emb+0.3sym,等效余弦门槛 ~0.79)。仪器
  空跑证据:单态控制组完美(咬/狗/红 各一簇),苹果过碎为 7 簇含
  4 单例。按申报意图重导出:亚型内 ≥0.7 与亚型间 ≤0.6 的余弦中点
  0.65 × W_EMB(0.7)= 0.46。判分规则与通过线(≥8/10)未动;考试
  附阈值敏感性扫描以示全景。与 M2 量程修正同族,同等透明。
- **M3b WIR 核心审计裁定:采用**。WirVerifier 做真验证(引用闭包逐条
  检查、悬空引用计数、键-id 对齐,坏输入会红),WirObject/WirRelation
  为干净最小 schema——旧代码中罕见的交租户。采用 object/relation/
  verifier/state/dump;semantic_spine 系与 kernel_projection 暂置。
- **M3a 完成:微澜首次拥有持久记忆**。60 条沉积记录(身份=内容元组,
  血统=句+槽+边际且强度可由血统重算,强度=边际加权累积)落盘
  memory_store/(gitignored 可重建)。五检查+三自测绿:血统闭包、
  往返、标签隔离、**跨进程持久**(新进程冷读一致)、累积算术;
  篡改即被校验和拒收。检查入回归网(11 套件)。
- **M2 仲裁战裁决:kernel_wins_wider_safe_range(内核跨过死刑线)**。
  扩程扫描:B 断于 cap 2.0 并随剂量崩解(8.0 时 14/26);C 全量程
  25/26 不破,断点右删失。cap*_B=1.2 vs cap*_C≥8.0。机制=结构免疫
  (转移只从负优势方流出),与考前申报预测一致。边界如实:现实
  cap(≤0.3)双臂均安,所胜为鲁棒边际。检查入回归网(10 套件)。
  证据:lab/arbitration_m2_check.py 全检查+自测绿。
- **M2 考试量程修正**:首轮扫描(cap≤1.2)两臂均无断裂点(句法 25/26
  全程不动,毒票实存已证)——量程小于被测物,未测得任何差分。扩展
  网格至 {2.0, 3.0, 5.0, 8.0},决定作于观察扩展结果之前;裁决规则
  不变。首轮原始数据:全档双臂 25/26 + 30/36 平局。
- **M2 裁决表实现前修正**(未跑任何结果,修正合法):原表要求多义≥7/10,
  推演发现该收益通道在投票机制下不可达(投票只能加强已存在候选,多义
  失分句缺候选本身;类型归属属 M3)。M2 重定标为毒票稳健性考试:
  cap*_C vs cap*_B 安全上限对比,C 胜=严格更宽。修正版裁决表见
  specs/M2_arbitration_design.md。多义 4/5 收益兑现点改记 M3。
- **M2a 完成,M2 考题定型**:sentence-transformers 装载(384 维真模型)。
  实测三发现:①嵌入在角色/因果结构上反向失明(反义对相似度高于同义
  语态对)——毒票实存;②多义 4/5 命中(恰为 B/C 全失分项)——收益实存;
  ③嵌入独用 0.56,仍远低于 B/C 0.83。据此 M2 机制定为"嵌入加权跨句
  胜者投票"(标签自由),考试定为剂量-响应扫描,裁决表已预先钉死
  (specs/M2_arbitration_design.md):C 胜=存在 cap 档同时保句法≥0.96
  且多义≥7/10 而 B 不存在;C 败=反之,死刑线触发。测量仪:
  lab/embedding_signal_m2a.py。
- **M1 泛化考试裁决:M1_PASS**(预先declare的通过线 0.85/死刑线 0.60/
  少样本线 0.75)。零样本:标记驱动 14/14 满分迁移,画像依赖 0/4 如预言;
  少样本(仅原文暴露,无标签):4/4 修复。先天/经验边界第一次被测量:
  标记+语序=先天可迁移,性质画像=经验依赖且可由暴露习得。规则层未记忆
  样本,免于回炉。词表扩 20 个探针词(纯切分);probe 入
  corpus/generalization_probe_m1/;检查入 run_all(现 9 套件)。

## 2026-06-14（后续追加段,历史留痕）

- **M6a-SCALE-PROBE-1 completed;M6b direct path blocked**。10k full run
  completed in 8004.6s;dashboard valid;RSS peak 1.33GB。Quality floor =
  29/36 < 30,触发 M6a quality gate failed,因此不得直接进入 M6b 建器官路径。
  Main slope walls:store,recall,online。证据:
  `memory_store/m6a_scale_probe.json`, `logs/20260614.md`,
  `weilan/lab/m6a_scale_probe.py`。
- **WALL-1b-1 完成:sqlite delta checkpoint,不是 active window / stream 外部化**。
  裁定口径落地:① type recluster 暂时周期全写;② delta 由 scheduler 传 dirty,
  backend 不做全量 diff;③ active window W 与 stream history externalization 留给
  WALL-1b-2;④ sqlite 仍不决定语义,只存储和恢复痕迹。实现:StorageBackend 增
  `dirty` 透明参数,JSON 忽略并保持 full save;SQLite 在 dirty 存在时只写 dirty
  semantic records、append 新 lineage、append 新 frames / recurrence refs,checksum
  保持,失败或禁用退回 full-write。验证:`python -m weilan.lab.storage_delta_wall1b_check`
  PASS;三库(json full / sqlite full / sqlite delta)冷读逐位等价,sqlite-only resume
  bit-equal,no-future-leak 不退,空 delta flush 不改变 recurrence/lineage eligibility,
  手改 sqlite semantic 行被 checksum 抓住。结构计数:42 句 semantic+stream full=892
  vs delta=275;同一帧增量 N=13 与 N=37 均 semantic=7 / stream=6,说明已拆写入
  行数墙,但尚未声明 active window 或内存有界。证据:
  `weilan/memory/storage_backend.py`, `weilan/runtime/scheduler.py`,
  `weilan/lab/storage_delta_wall1b_check.py`, `python -m weilan.lab.run_all`
  26/26(448.9s)。
- **WALL-1b-1-PERF-SMOKE 裁定:delta 开始拆 store 墙,下一步进 WALL-1b-2**。
  `python -m weilan.lab.storage_delta_perf_smoke` 在 2k 真实 Leipzig 流上 PASS:
  json full / sqlite full / sqlite delta 冷读与 resume 等价,quality_floor 均 30/36。
  sqlite checkpoint rows full=3,629,312 vs delta=37,073(1.02%);p95 rows/checkpoint
  full=34,077 vs delta=211;early/mid/late rows mean full=6,034/17,862/29,916,
  delta=184/187/183。checkpoint-core seconds full=74.7597s vs delta=42.9311s,
  all-store seconds(含 type 周期全写)87.2640s vs 57.7426s。判定:结构行数证据
  充分,delta 路径已经开始拆 store 墙;时间收益仍被 checksum 全表扫描、事务频率、
  type 周期全写等残项钝化,这些不是 1b-1 的语义问题,留给 1b-2/后续墙项继续拆。
- **WALL-1b-1.5 裁定:剪掉每 checkpoint 全量 checksum 暗 O(N),改为 row_hash +
  manifest 增量校验;冷读/审计仍全量验**。实现范围收窄在 storage backend 的
  semantic/stream checkpoint 表:records/lineage/frames/recurrence 每行写 row_hash,
  meta 存 row_count + keys_xor;常规 delta checkpoint 只维护 touched row_hash 与
  增量 manifest。退路仍在:full-checksum-per-checkpoint 模式可回 1b-1 行为。防篡改
  裁定不退:四变异 field/delete/insert/equal replace 分别由 row_hash/count/count/
  keys_xor 抓住。2k perf smoke:checkpoint checksum seconds full=96.369733 vs
  delta=0.850244(0.88%),checksum share 0.512482 vs 0.067550,delta checksum
  early/mid/late 0.005008/0.003830/0.003869s;checkpoint trend late/early
  delta=1.168048 vs full=4.008360。验证:
  `python -m weilan.lab.storage_delta_wall1b_check` PASS,
  `python -m weilan.lab.storage_delta_perf_smoke` PASS,
  `python -m weilan.lab.run_all` 26/26(506.3s)。证据:
  `weilan/memory/storage_backend.py`,
  `weilan/lab/storage_delta_wall1b_check.py`,
  `weilan/lab/storage_delta_perf_smoke.py`,
  `specs/M6a_wall1b15_checkpoint_cleanup_design.md`。
- **WALL-1b-2b 裁定:M4a 四锚改 backend-level,只还 raw-json diff 旧债**。
  M4a 检查的 replay/resume/no-future-leak/scale divergence 不再以
  `semantic_store.json` / `stream_state.json` 文本为比较对象,统一改为
  StorageBackend load 后的 semantic/type/stream 对象比较;scale divergence 的
  stream_keys 也从 backend-loaded semantic records 取。引用审计改读
  backend-loaded lineage / recurrence_refs / type occurrences。sqlite smoke 只做
  `SqliteBackend(delta_enabled=True)` 同流双跑,不靠默认 json。验证:
  `python -m weilan.lab.frame_stream_m4a_check` PASS,
  `python -m weilan.lab.storage_delta_wall1b_check` PASS,
  `python -m weilan.lab.run_all` 26/26(594.3s),
  `python -m weilan.lab.doc_check` PASS。证据:
  `weilan/lab/frame_stream_m4a_check.py`,
  `specs/M6a_wall1b2b_backend_four_anchors_design.md`。
- **WALL-1b-2c 裁定:texts/token_layers 外部化 + active window,只做 sqlite
  active 目标**。W 取现有工程节律:`ACTIVE_WINDOW_FRAMES = PERSIST_INTERVAL = 10`;
  证据口径为 observed_max_depth_resident=0,minimum_floor=PERSIST_INTERVAL,不另加
  safety margin。JSON backend 保持全历史退路;`load_stream_state` 默认完整语义
  不改,新增 query/iter 接口供 active scheduler 使用。全局 index 与窗口局部 index
  分离,active cold resume 不得全量 load 后裁剪。实现后 `wall1b2c_active_window_check`
  PASS:full sqlite / active sqlite / active cold resume 三路 backend loads 等价,
  成熟窗口 cursor>W 且 len(texts)=W,old-frame query / window bound / dirty frame_rows
  三变异全抓。验证:`python -m weilan.lab.wall1b2c_active_window_check` PASS,
  `python -m weilan.lab.frame_stream_m4a_check` PASS,
  `python -m weilan.lab.storage_delta_wall1b_check` PASS,
  `python -m weilan.lab.run_all` 27/27(601.5s),
  `python -m weilan.lab.doc_check` PASS。证据:
  `weilan/runtime/scheduler.py`,
  `weilan/memory/storage_backend.py`,
  `weilan/memory/store.py`,
  `weilan/lab/wall1b2c_active_window_check.py`,
  `specs/M6a_wall1b2c_active_window_design.md`。
- **WALL-1b-2d 裁定:recurrence_refs 外部化,不改复现门语义**。
  `_recurrence_table(candidates)` 改为候选感知,只 query 当前候选 keys;externalized
  模式下 scheduler 不全量加载 `recurrence_refs`,只保留 pending delta。pending
  delta 维持"过去帧 +1"语义:当前帧比赛后才写入,不自证。semantic records 不在
  本站外部化;recall eligibility 仍按 distinct-source lineage,不得改为 win_count。
  变异自测包含恶意 `lineage_source_count -> 2`,防止 externalized 路径退化为
  win_count / 总 lineage count。
  recurrence query 防篡改口径:命中行 row_hash 保护,集合级由 cold read/manifest
  保护。验证:`python -m weilan.lab.wall1b2d_recurrence_externalization_check` PASS,
  `python -m weilan.lab.wall1b2c_active_window_check` PASS,
  `python -m weilan.lab.frame_stream_m4a_check` PASS,
  `python -m weilan.lab.storage_delta_wall1b_check` PASS,
  `python -m weilan.lab.run_all` 28/28(830.5s),
  `python -m weilan.lab.doc_check` PASS。证据:
  `weilan/runtime/scheduler.py`,
  `weilan/memory/storage_backend.py`,
  `weilan/memory/store.py`,
  `weilan/lab/wall1b2d_recurrence_externalization_check.py`,
  `specs/M6a_wall1b2d_recurrence_externalization_design.md`。
- **REGRESSION-TIER-1 裁定:回归网只增不减但分层(2026-06-14)**。run_all 增至 28
  套件后热缓存约 830s,日常迭代过长。兑现预注册的"回归网只增不减但分层"
  (M6B-GATE-POLICY):`run_all` 默认只跑快层(24 能力/语义/边界套件);4 个存储
  基建套件(storage_backend_wall1a / storage_delta_wall1b / wall1b2c_active_window /
  wall1b2d_recurrence_externalization)归性能层,`--perf` 单跑;**全网
  `run_all --all` = 快层+性能层,提交/推送前必跑(主门禁)**。套件 union
  (CHECKS = FAST_CHECKS + PERF_CHECKS)只增不减、无删除;`--list` 看分层构成。
  快层较全网省约 177s(存储层耗时)。墙钟根治(并行 runner)留后续 probe,
  本裁定只做零风险分层,不改任何 check 逻辑。证据:`weilan/lab/run_all.py`。
- **DOC-CONTRACT-2 裁定:文档契约校准——各司其职、信息不重复(2026-06-14)**。
  同一组验收输出曾被复制进 specs 交付记录 / DECISIONS / STATE / logs 四处,一次
  分层改动要动 4 个文档。重申并收紧各归其位:CLAUDE 不写站点细节;STATE 每站至多
  一小段、裁决只指不复述、不贴验收输出;DECISIONS 只写裁决 + 为什么 + 证据指针,
  不复述完整验收输出;logs 收纳详细命令输出(可详细,不作真理来源);specs 为单站
  档案,交付记录是策展摘要 + 指针、raw dump 归 logs;ROADMAP 不追每站完成细节;
  REPOSITORY_TREE 只作快照不参与解释;AGENTS 交付格式随之改(交付记录入 spec)。
  机器化防漂移:doc_check 新增"CLAUDE 行数上限"与"STATE/DECISIONS 禁贴 run_all
  验收块"两颗牙(均带变异自测)。既有冗余按只增不删不追溯重写,规则与牙齿向前
  生效。证据:`CLAUDE.md` 文档契约表、`weilan/lab/doc_check.py`。
- **DOC-CONTRACT-3 裁定:取消 agent 身份等级,合一为单一规则书(2026-06-14)**。
  旧 AGENTS.md 把执行者框为"外聘(Codex 等)",隐含 Claude=架构者 / 他者=外包的等级。
  实则不管 Claude 还是 Codex,做的是同一种工作、守同一套规则。裁定:**删除 AGENTS.md,
  执行守则并入 CLAUDE.md**——规则只有一套、一个文件;按**工作模式**分(执行 spec 工单
  vs 被授权设计),不按身份分;任何 agent 都可能处于任一模式。文件名不再承载等级:
  Codex 执行时由项目方明确指其读 CLAUDE.md 启动(关键在指令,不在自动加载入口)。
  既有 specs 里"守 AGENTS.md"的历史指针视为指向 CLAUDE 执行守则,不追溯重写。
  证据:`CLAUDE.md` 执行守则 + 文档契约表。
- **WALL-2-DECOMP 裁定:recall 墙分三步,probe → exact index → numpy(2026-06-14)**。
  WALL-1 拆完 store/内存墙后,recall O(k²)(SCALE-PROBE 10k=2443s)是当前最大算法墙。
  裁定多步而非一刀:exact index(精确、逐位一致、拆墙)与 numpy 批量(近似、1e-6 容差、
  常数提速)是两种等价制度——混一刀则等价对比分不清漏桶 bug 与浮点;且 index 必做拆墙、
  numpy 条件性(打分仍热才做)。故 probe 瞄准 → 2a 精确 index → 2b 按需 numpy。
  证据:`specs/M6a_wall2_recall_index_design.md`。

## 2026-06-15

- **WALL-2-PROBE 测量结论:recall 当前主热在 type scoring,但 2a/2b 仍分步(2026-06-15)**。
  `python -m weilan.lab.wall2_recall_cost_probe` 默认 2k Leipzig PASS;包装前后
  backend-loaded semantic/type/stream 逐位一致,deterministic_counts 绿,坏 similarity
  counter 自测被拒。measured recall frames=1950(前 50 帧 type store 为空);
  子路径 share:type_scoring 79.31%,winner_scan 19.15%,cluster_filter 1.53%。
  相似度调用/帧 early/mid/late=70.389/201.705/345.538,late/early=4.908977;
  matched surface clusters=63.083/161.143/254.802,member candidates 同相似度调用,
  deposition scan=2075.535/5563.748/8989.762。结论:2a 必须先拆候选/扫描墙;
  numpy 标记为 candidate_for_2b,但按 WALL-2-DECOMP 裁定,是否进入 2b 等 exact
  index 后复测再由用户裁。证据:`weilan/lab/wall2_recall_cost_probe.py`,
  `memory_store/wall2_recall_cost.json`,`specs/M6a_wall2_recall_index_design.md`。
- **WALL-2a 裁定:exact index 清白,只拆 full-store scan,不宣称拆完主热区(2026-06-15)**。
  TypeRecallIndex 按 surface 建桶,但多 surface 查询必须恢复原始 `type_records`
  global rank,不得按 surface 顺序拼接;WinnerRecallIndex 按 term 建桶,只收
  recall-eligible records,查询后去重并按 `record.record_id` 排序。实现为派生 RAM
  index,不落 sqlite 持久表、不做 numpy、不改复现门/沉积/kernel/role_rules/online_type。
  验证:`wall2a_recall_exact_index_check` PASS,working_frame/scheduler/backend loads
  与 full scan 逐位等价,dirty record 从 single-source 变 eligible 后会进入 index,
  四变异全抓。2k probe after index:cluster_filter 0.49%,winner_scan 0.34%,
  type_scoring 99.17%;similarity calls/frame 仍 70.389/201.705/345.538。结论:
  2a 完成 exact-index 地基刀;WALL-2 是否进入 2b 由用户按复测裁定。验证:
  `python -m weilan.lab.recall_m3d_check` PASS,
  `python -m weilan.lab.recall_loop_m4b_check` PASS,
  `python -m weilan.lab.frame_stream_m4a_check` PASS,
  `python -m weilan.lab.wall2_recall_cost_probe` PASS,
  `python -m weilan.lab.run_all --all` 29/29(645.5s)。证据:
  `weilan/memory/working_frame.py`,`weilan/runtime/scheduler.py`,
  `weilan/lab/wall2a_recall_exact_index_check.py`,
  `specs/M6a_wall2a_recall_exact_index_design.md`。
- **RUN-ALL-PARALLEL-2 裁定:noise_probe 不再依赖 M4c 副产物顺序(2026-06-15)**。
  `noise_probe_m5c_check` 原先缺 `memory_store/m4c_real_cold_snapshot` 即失败,
  在 `run_all --all --jobs 4` 中可能先于 `real_stream_m4c_check` 启动而误红。
  修复:优先读取共享 cold snapshot;若缺失,在私有 temp 目录生成同口径 1000 news +
  42 exam cold-pass snapshot 并只读检查,不写 M4c 共享副产物,避免并行写冲突。
  M5c 判据不变。验证:缺共享快照路径 PASS(source=private),共享路径 PASS(source=shared),
  `python -m weilan.lab.run_all --all --jobs 4` 29/29(504.6s)。证据:
  `weilan/lab/noise_probe_m5c_check.py`,`weilan/lab/run_all.py`。
- **WALL-2b 立站裁定:numpy 常数刀,口径收窄;member-explosion 另立 WALL-2c(2026-06-15)**。
  2a 实测 `type_scoring` 99.17%(similarity calls/frame 70/202/346,late/early 4.9)触发
  母纲 2b 条件门。**2b 定性=常数刀**:把 recall type_scoring 的逐 member Python cosine
  批量化(照 `online_type.centroid_similarities` 形状:numpy 批量 + 带 norm 完整 cosine +
  try/except 降级 + 1e-6),jaccard 留 Python;**明确不解决 O(member) 增长**。口径三项收窄
  (讨论纠偏):① 通过线=被比较 (occurrence,member) **pair 集合不变**,不是 similarity
  calls 不变(批量化本就减少函数调用);② 离散归属(`type_id`/`reason`/`abstained`)
  scalar vs numpy **逐位相等**,1e-6 只对连续 blended 值,测试须含贴阈值/贴 tie 样本断言
  无翻转;③ numpy **复刻带 norm cosine**,不假设向量归一化只做 dot(fallback/未来换
  provider 会破,且偏离 house style)——跳 norm 快刀留 provider `normalized` 契约另议。
  **护栏定位**:embedding 热路径只在 `_recall_assignments`;`_recall_supports`(喂竞争)
  纯符号 content-key 匹配无嵌入(2a 已索引),2b 不碰竞争支持通道——贴身护栏=recall 等价 +
  `recall_m3d`(8/10)+ `recall_loop_m4b`(4/4+2),30/36 强护栏属 2c 非 2b。
  **member-explosion 登记为 WALL-2c**(或并入 WALL-3):终局解=recall 改打 cluster
  centroid/signature(O(member)→O(cluster));`online_type` 的 `OnlineCluster` 已存 centroid
  (`vector_sum`/`count`)但 recall 未用、且 centroid 当前不序列化(ONLINE-ADOPT)——动
  recall 语义、踩 WALL-2 红线,必单独立站 + 强 30/36 护栏 + 等价/容差证书,不进 2b。
  热链已核实:`weilan/runtime/scheduler.py:333`、`weilan/memory/working_frame.py:147`、
  `weilan/memory/online_type.py:83`。详单 `specs/M6a_wall2b_numpy_hot_path_design.md`;
  探针证据 `memory_store/wall2_recall_cost.json`。**先落申报,后实现。**
- **WALL-2b 完成裁定:numpy hot path 清白,但只治常数不治 member-explosion(2026-06-15)**。
  实现把 recall type_scoring 的逐 member embedding cosine 批量化为
  `occurrence_similarities_to_members`:numpy 路径复刻带 norm cosine,缺 numpy/异常
  降级 scalar,公式仍为 `0.7 * max(0, cosine) + 0.3 * jaccard`。验证:
  `wall2b_numpy_hot_path_check` PASS,controlled 762 pairs + Leipzig 501 pairs
  对 scalar oracle / numpy / pure Python 等价,离散归属逐位一致,贴阈值/贴 tie
  无翻转,fallback 路径实测;四变异 missing member / skipped norm / over tolerance /
  jaccard zero 全抓。2k probe after 2b:type_scoring 32.4095s/98.91%,
  cluster_filter 0.2150s/0.66%,winner_scan 0.1435s/0.44%;member pairs/frame
  仍 70.389/201.705/345.538(late/early=4.908977)。裁定:2b 常数刀完成,
  WALL-2 仍不得宣称拆完;下一复杂度墙仍是 WALL-2c centroid/signature 语义站。
  验证:`python -m weilan.lab.recall_m3d_check` PASS,
  `python -m weilan.lab.recall_loop_m4b_check` PASS,
  `python -m weilan.lab.frame_stream_m4a_check` PASS,
  `python -m weilan.lab.wall2_recall_cost_probe` PASS,
  `python -m weilan.lab.run_all --all --jobs 4` 30/30(414.1s)。证据:
  `weilan/memory/type_clusters.py`,`weilan/memory/working_frame.py`,
  `weilan/lab/wall2b_numpy_hot_path_check.py`,
  `specs/M6a_wall2b_numpy_hot_path_design.md`。
- **WALL-2c3 地形复测立站:复测先于结构刀(2026-06-15)**。WALL-2b 核验干净(commit
  7ed216f 改动范围未越禁区,`wall2b_numpy_hot_path_check` 复跑首手 PASS,762/501 pairs,
  承重"跳 norm"牙用非归一化 provider 真翻簇)。但 2b 实测仅削 ~10%,反证 recall 热不在
  浮点 cosine 而在 member 数 + symbolic jaccard + 对象开销。**下一步不直接进 WALL-2c/3**:
  SCALE-PROBE 的 10k 地形(store 3161 / recall 2443 / online 925)是 WALL-1/2 之前的,
  已过期——只表病灶类型,不表当前杠杆;在过期地形上盲建违"测到墙再动",且 2b 刚演示
  直觉判热点能差一个量级。**裁定先立定向复测探针**(诊断,不入 run_all):宏观地形
  **复用 SCALE-PROBE 跑 1k/2k/5k**(同口径可比,不重造 phase timing)+ 复用
  `wall2_recall_cost_probe` 取 recall member_pairs 斜率 + **新增 online symbolic-jaccard
  vs centroid-embedding 拆分**,答三问(当前最大墙 / 2c 触发是否仍在 / WALL-3 触发是否
  仍在)定 2c-vs-3 顺序;带房规自证(零位移 + 确定性 + 空探针变异牙),加 RSS 采样验
  WALL-1 内存封顶,quality 只读不重考。**2c 与 WALL-3 同原语**(bounded cluster
  signature:centroid 已有 + 新增 symbolic context 签名),倾向合一站防 recall 打分器与
  online 归簇器两套簇代表漂移(Codex 框架,采纳);2c 属语义改写,护栏=shadow scoring +
  翻转清单 + 30/36 + 容差证书,留 2c 申报。详单
  `specs/M6a_wall2c3_current_wall_probe_design.md`。先落申报,后实现。
- **WALL-2c3 地形复测结果:WALL-1 把 store 挤下榜首,recall/online 成新双峰;Q3 反预期
  ——online 墙不在符号 jaccard(2026-06-15)**。探针 `wall2c3_current_wall_probe`(诊断,
  不入 run_all)在 **WALL-1 配置(sqlite delta + active window + recurrence externalized)**
  下跑 1k/2k/5k——关键:默认 JSON 会测到 WALL-1 前的 store 墙,故必须显式驱动 sqlite 配置。
  自证全绿(零位移 / 确定性 / 两变异牙)。**@5k 当前墙排序**:recall 225.6s > online 208.7s
  > store 156.7s > kernel 90.2s,前三 per-1k superlinear、kernel linear;**旧 10k(JSON 全量写)
  为 store 3161 > recall 2443 > online 925 > kernel 238**。**裁决性事实**:① WALL-1 把 store
  从 #1 挤到 #3(语义/流 delta 生效),RSS/句 528k→100k 递减(active window 封顶,内存墙关闭);
  ② store 残余 superlinear = `type_store` recluster 周期全写(WALL-1b-1 明示暂缓项),非语义/流;
  ③ recall #1 superlinear,member_pairs 4.9×(wall2),**WALL-2c 触发坐实**;④ **Q3 反预期**:
  online 拆分 centroid 51.2s ≫ jaccard 12.6s(jaccard 仅占 online 总 208s 的 6%),且拆分只覆盖
  online ~30%、其余 ~70% 为每帧 384 维向量 churn(centroid 重建 + vector_sum 更新);
  centroid_comparisons 87k→1.74M superlinear。**故 WALL-3 不能再框为"symbolic O(1) 签名"**
  ——online 墙在 centroid/384 维向量算术与簇数,符号 jaccard 是支流。**共享原语是 centroid
  (非符号签名)**:recall 改打 centroid(2c)、online 已用但 comparison 数超线性涨。
  **建议(顺序待用户裁)**:先 2c(recall→centroid,#1 墙,杠杆最清晰,且把 centroid 提为
  可共享/持久原语,顺带为 online 探路),再 WALL-3 按本探针重框为"online centroid/向量算术 +
  簇数",弃"符号签名"。证据:`memory_store/wall2c3_geography.json`、
  `weilan/lab/wall2c3_current_wall_probe.py`、`specs/M6a_wall2c3_current_wall_probe_design.md`。
- **WALL-2c-shadow 立站:recall→centroid 影子先行,贴身护栏=M3d/M4b、沉积 30-36 结构性绝缘
  (2026-06-15)**。WALL-2c3 定 recall 为 #1 墙后,2c 拆 member-explosion = 改打 cluster
  centroid(O(member)→O(cluster)),属动 recall 语义。按房规(WALL-1a 影子先行)分
  shadow→adopt:**2c-shadow 只读对照**——同份 members 上同时算 member-avg(现行)与候选
  **V1(centroid cosine + 精确 avg-jaccard,零新参数,只换嵌入聚合)**,量化偏移(翻转分类 /
  分差分布 / 近边界翻转)+ centroid 下复算 M3d/M4b,不切主链。**承重核实**:scheduler.step
  里 `assignments` 只进 FrameResult、不喂竞争(喂竞争的是纯符号 `supports`),故 2c 爆炸半径
  **只在 M3d(8/10)+ M4b(4/4+2)两张观测卷,沉积/竞争/30-36/M5 结构性绝缘**(shadow 须实证
  三库逐位不变)——比上轮"强 30/36 护栏"更准,30/36 是外层网非主看门狗(母纲 WALL-2c bullet
  已同步校准)。symbolic 有界签名暂缓(WALL-2c3 证符号侧是支流);centroid 持久 vs 读活
  former、是否提为 online 共享代表(等 WALL-3 churn 探针)留 adopt/待拍,**不为 online 想象
  过度设计**。**预注册 adopt 门槛**:M3d≥8/10 + M4b 4/4+2 + 三库逐位不变 + 翻转可解释,四者
  全达才切主链。详单 `specs/M6a_wall2c_shadow_design.md`。先落申报,后实现。
- **WALL-2c-shadow 完成裁决:centroid V1 通过硬门但不能直接 adopt,须先翻转审查
  (2026-06-15)**。实现 `wall2c_shadow_check`(诊断不入 run_all,主链一字不动):
  scheduler recall 点只读影子计算 centroid V1,返回原 assignments 不变;同时复算 M3d/M4b
  与 Leipzig 2k 偏移。默认 2k PASS:**M3d centroid LOO 9/10**(线 8/10),
  **M4b centroid 4/4 strong / 4 nonfail**,三库 backend-load 逐位等价(沉积/类型/流
  绝缘实证),确定性 PASS,两变异牙 PASS(clone scorer / flip count tamper)。偏移事实:
  13,716 assignments 中 same_type=13,249,abstain→assign=337,assign→异簇=130;
  score delta mean=0.004606631,p95=0.039570428,max=0.142470591;Leipzig 子集
  13,671 assignments 中翻转 464,near-boundary flips=335。裁决:centroid V1 值得进入
  WALL-2c-adopt 前审查,但 **requires_flip_review=True**,尤其 `assign_to_other=130`
  必须确认是否集中于标点/噪声 surface 而非清晰义项乱翻;未审前不得切主链。若翻转
  不干净,下一候选应为 V2(top-k 精查 / centroid shortlist + exact refine / symbolic
  代表),而非强行 adopt。证据:`memory_store/wall2c_shadow.json`,
  `weilan/lab/wall2c_shadow_check.py`,`specs/M6a_wall2c_shadow_design.md`。
- **WALL-2c-adopt-gate-review 立站:收窄为只判 V1 生死,不预建 V2/hybrid 账(2026-06-15)**。
  承 shadow(`requires_flip_review=True`)。讨论中一度把下一步设计成 rank-cost-review 五本账
  (V1 语义 + V2 等价 + V1/V2 成本 + hybrid 兜底全路线总账),裁定收窄:那是为"V1 万一不行"
  预建器官,违宪法二;**ONLINE-2 先例(红了才建,regroup 未提交即回退)**为据。V2/hybrid 降级
  **待触发**,V1 真倒下才开 `WALL-2c-v2-hybrid-review`。**结构=一个工单内部四段(三步测试 +
  一步裁决),不拆四版本**:第 0 步 centroid O(1)/resume 试杀(先验性能动机,拿不到 former
  centroid 或冷读不一致即出局,最便宜);第 1 步 backend poison(投毒 assignments 后三库逐位
  不变 → 解耦从代码审计**升为投毒证明**);第 2 步 M3d/M4b positive control(同一毒必须令消费
  测试变红 → 毒真 + 消费者边界被测,注入点须为 M3d/M4b 实际读取点否则假绿);第 3 步迁移矩阵
  (逐题 member-avg→centroid,**重点拆解 M3d 8→9 那一分**是纯赚还是救一道+暗坏一道,M4b
  strong/nonfail 有无暗迁移)。**关键口径:adopt 门第四项认"可解释"不认"分更高"——M3d 9/10
  是红旗不是绿灯;最坏结局不是 V1 死,是靠没解释的 9/10 蒙混过门(PROFILE-DRIFT-1 温床:规模下
  净分看不出的隐藏腐蚀)**。路线:四段全过→写 `WALL-2c-adopt`;第 0 不过→无性能动机停;第 1/2
  不过→consumer boundary 不闭合停;第 3 不过→即使 9/10 也不 adopt → 转 `WALL-2c-v2-hybrid-review`。
  三句措辞入账(原样):`semantic_zero_displacement PASS proves shadow instrumentation has no
  side effect; it does not prove centroid V1 is semantically correct.` / `Assignment flips are
  harmless only under the current consumer boundary. If future readout/output/self-observation
  consumes FrameResult.assignments, this gate must be reopened.` / `Consumer boundary is guarded
  by poison tests: backend poison must keep deposition/type/stream loads unchanged, while M3d/M4b
  positive control must fail.` 诊断站,不切主链、不入 run_all。**先落申报,后实现。**证据:
  `specs/M6a_wall2c_adopt_gate_review_design.md`、`specs/M6a_wall2_recall_index_design.md`
  (母纲 WALL-2c 改三段)。
- **WALL-2c-adopt-gate-review 完成:四段硬门全过,但 V1 不获直接 adopt——centroid 大簇
  偏向暗坏(2026-06-15)**。实现 `wall2c_adopt_gate_review_check`(诊断不入 run_all,主链
  一字不动)。**same-channel poison** 注入 `working_frame.recall_type_assignment`(流/M3d/M4b
  共享通道),默认 500 帧 PASS:段0 centroid O(1) 可达 + type_record→centroid 映射 missing=
  0/1305 + resume 逐位(V1 性能动机可兑现,former vector_sum/count 已维护);段1 abstain/
  scramble 两毒后三库 backend-load 逐位不变(**解耦从代码审计升为投毒证明**);段2 同一
  poison 令原生 `recall_loo_scoring`/`scheduler.step` 变红(M3d transfer 7→0、M4b strong
  4→0,**毒真 + 消费者边界被测**);段3 迁移矩阵 member-avg 8→centroid 9。两颗牙绿。
  **裁决性发现**:8→9 净 +1 不是纯赚——迁移矩阵拆出两个反向 transfer flip:水果义
  poly_fruit_002 真救回(member-avg 0.437 弃权→centroid 0.505),公司义 perturb_type_apple_
  company **翻坏**(member-avg 正确归公司簇→centroid 误归水果簇,0.555 far-boundary,仅
  structural 兜底未掉分)。同机制:**centroid 系统性抬高大簇(水果)分**,一体两面;与真实
  流 130 assign→异簇 疑似同源。**据此 V1 不获直接 adopt 绿灯**(`eligible_after_review=
  False`):该暗坏是 **far-boundary 清晰义项乱翻**,命中 shadow 预注册 adopt 门槛④否决条件
  "非清晰义项乱翻"。**推荐转 `WALL-2c-v2-hybrid-review`**(或先轻验"真实流 130 异簇是否
  即大簇偏向")。最终 adopt/v2 由用户拍板。三建议(same-channel / type_record→centroid
  映射牙 / verdict 三字段口径)由用户复盘补强,均已实现。并发 OOM 教训(诊断站勿与常驻模型
  进程并发)入 logs。证据:`memory_store/wall2c_adopt_gate_review.json`、
  `weilan/lab/wall2c_adopt_gate_review_check.py`、`specs/M6a_wall2c_adopt_gate_review_design.md`。
- **WALL-2c-v2-hybrid-review 立站:真实流翻转归因定 v2 形态,far-boundary 暗坏指向 V2 shortlist
  (2026-06-15)**。承 gate-review(V1 不获直接 adopt)。只读归因(复用 shadow 真实流,零重跑流):
  对 130 `assign→异簇` + 337 `abstain→assign` 采四量——簇大小方向(坐实大簇偏向)/ member-avg
  winner 在 centroid 排序的 rank(定 V2 shortlist 的 k)/ near-far boundary(定 hybrid 可行性)/
  surface 后果分层(受控词 vs 噪声)。**硬约束**:gate-review 暗坏是 far-boundary,**hybrid 近边界
  兜底罩不住 far-boundary 暗坏**;故若真实流翻坏多为 far-boundary 大簇偏向 → 指向 **V2(centroid
  shortlist top-k + exact member-avg refine)**:winner 在 shortlist 内则对 winner 簇逐位等价、
  救回暗坏,非 winner 簇被 shortlist 拆掉(房规干净,不赌语义)。三路裁决:V2 / hybrid / 推翻同源。
  不实现 V2 主链、不入 run_all、不切主链、不做 per-k 全成本曲线(留 v2-adopt)。先落申报,后实现。
  证据:`specs/M6a_wall2c_v2_hybrid_review_design.md`、`specs/M6a_wall2_recall_index_design.md`
  (母纲 WALL-2c 三段→四段)。
- **WALL-2c-v2-hybrid-review 完成:机器裁决 hybrid,但 surface 后果揭示 V1 真实面近乎无害,
  adopt 决策重开(2026-06-15)**。实现 `wall2c_v2_hybrid_review_check`(诊断不入 run_all,只读,
  复用 shadow per-cluster 打分自组装 rank)。默认 2k PASS:A=assign→异簇 n=129、B=abstain→assign
  n=335,A/B 分采(B 无 winner 不入 rank,走 threshold_gap),rank 牙分子域。**两反预期**:① **gate-
  review 的 far-boundary 暗坏是少数派**——129 A 仅 15.5% far-boundary、84.5% near-boundary;大簇
  偏向坐实(96.9% 翻向更大簇)但多为边界不自信翻,故机器裁决 `hybrid_candidate`(near-boundary
  兜底正好罩 84.5%;winner-rank top3=82.9%/top5=94.6%,V2 要 k=5 才够,偏重);② **翻转几乎全落
  噪声 surface**——受控词 A=1/B=4,余皆 Leipzig 噪声;recall assignment 不进三库(gate-review
  投毒牙已证)故噪声翻转无消费者,**V1 真实能力面近乎无害**(诚实标注:部分因 Leipzig 不碰受控词,
  同 M5c 口径;受控词大量出现的压力测试属 M6)。**裁决:adopt 决策重开,三路待用户拍板**——
  A. adopt V1(后果论:几乎只翻无人读噪声,受控面 M3d 9/M4b 4/4 已过)/ B. hybrid(centroid +
  near-boundary 兜底,罩 84.5%,比 A 保守)/ C. V2 shortlist(top-5 覆盖 94.6%,k 偏大、成本待
  v2-adopt per-k 证)。推荐先在 A/B 间定。三建议(A/B 分类、rank 牙分子域、裁决降级不承诺拆墙)
  已并入 spec。证据:`memory_store/wall2c_v2_hybrid_review.json`、
  `weilan/lab/wall2c_v2_hybrid_review_check.py`、`specs/M6a_wall2c_v2_hybrid_review_design.md`。
- **WALL-2c-adopt 立站:用户裁 A——V1 centroid 切主链(2026-06-15)**。承 v2-hybrid-review(翻坏几乎
  全落无消费者噪声 surface、V1 真实面近乎无害)。用户在 adopt/hybrid/V2 三路裁 **A:adopt V1**——
  B/C 罩的 84.5% near 翻坏几乎全是无害噪声,为之建双路径/shortlist 属过度设计;V1 拆 embedding 墙
  最彻底。**口径钉死**:这是当前 consumer boundary 下的**性能优先**裁决,**非 centroid 语义优于
  member-avg** 的理论结论;历史链条不漂——gate-review 机器门过但 `eligible_after_review=False`
  未直接 eligible,是 v2-review 归因真实流风险落无消费者噪声后用户才裁 A。**切主链方案**:`recall_type_assignment` embedding 聚合 member-avg → centroid(零新参数,
  shadow 预注册公式);**centroid 持久化进 type_store**(recall 独立函数冷启只读 type_store,不读活
  former;recluster 落每簇 vector_sum/count,确定性 + 冷读 + 防篡改);保留 member-avg 精确复算 seam
  (红线 6)。**诚实范围**:V1 公式 symbolic 项仍精确 avg-jaccard(遍历 member),只拆 embedding 侧
  (WALL-2c3 实测大头);jaccard 残留 adopt 后 probe,成瓶颈再立 symbolic 签名站,本站不假装全拆。
  **最强护栏(均入 run_all)**:M3d≥8/M4b 4/4+2/30-36 逐题不变/M5 22 题不变/sem-stream 两库零位移/
  type_store 仅加 centroid 且冷读一致/真实流 0/5k/10k 30/36/member-avg seam 逐位。**重开门约定
  立约**:assignment 当前无消费者故噪声翻转无害;将来 readout/output/自观察消费
  `FrameResult.assignments` 须复审本 adopt,投毒牙留回归网作哨兵。不碰 kernel/role_rules/沉积/
  复现门/竞争/online 聚类算法。先落申报,后实现。证据:`specs/M6a_wall2c_adopt_design.md`、
  `specs/M6a_wall2_recall_index_design.md`(母纲四段补 adopt)。
- **WALL-2c-adopt 完成:V1 centroid 切 recall 主链,31/31(2026-06-15)**。两步落地:① centroid
  持久化(`TypeClusterRecord` +centroid 字段、online `records()` 填、json/sqlite 序列化 + checksum;
  第一步单独 `run_all --all` 30/30 证行为零变化);② recall 切 centroid(`working_frame.recall_type_assignment`
  embedding 对 centroid O(1)、symbolic mean-jaccard 仍遍历 member;`scheduler.recall_use_member_avg`
  seam;第二步单独 30/30)。护栏 `wall2c_adopt_check` 入 run_all fast 层:m3d_centroid_floor 9/8、
  **三库零位移 PASS(切 recall 动语义 13/1034 assignment 翻但 sem/stream/type backend-load 逐位
  不变——解耦从架构论断变实测)**、centroid_truly_cut PASS、member-avg seam 逐位、篡改 centroid 被
  type-store checksum 抓。`run_all --all` **31/31**(27 fast + 4 perf,660.6s)。**诚实范围**:只拆
  embedding member-explosion(centroid O(1)),symbolic jaccard 残留遍历 member、待 probe,成瓶颈
  再立 symbolic 签名站——不假装全拆。**口径钉死(立约)**:当前 consumer boundary 下性能优先裁决、
  非 centroid 语义优于 member-avg;将来 readout/output/自观察消费 `FrameResult.assignments` 须复审
  本 adopt,投毒牙(gate-review)留回归网作哨兵。过程修:wall2a 因 probe instrument wrapper 未透传
  新参数红(非语义,已补 + centroid 路径)。证据:`weilan/memory/{type_clusters,online_type,store,
  storage_backend,working_frame}.py`、`weilan/runtime/scheduler.py`、`weilan/lab/{wall2c_adopt_check,
  wall2_recall_cost_probe,run_all}.py`、`specs/M6a_wall2c_adopt_design.md`。**WALL-2c 系列
  (shadow→gate-review→v2-hybrid-review→adopt)收官。**
- **WALL-2c-adopt 后 symbolic 残留 probe:jaccard 非墙(5.1%),不立 symbolic 站,转 WALL-3
  (2026-06-15)**。`wall2_recall_cost_probe` 加 embedding/jaccard 分离计时,2k centroid 主链
  type_scoring split **embedding 22.69s / jaccard 1.32s(jaccard 仅 5.1%;500 帧同口径 4.6%)**——
  symbolic avg-jaccard 残留极小、**未浮成 recall 主墙,不立 symbolic bounded signature 站**。
  embedding 仍大头但 centroid 在 2k 只拆 ~22%(type_scoring 25.6s vs member-avg 基线 32.4s),因
  **2k 下 matched clusters 63/161/254 ≈ member_pairs 70/202/346**(高频簇 member-explosion 未充分
  显现,5k/10k+ 才爆;centroid 拆墙价值在规模化兑现,符合拆 member-explosion 初衷)。recall 残留主热
  是 embedding(centroid cosine,向量算术),与 WALL-2c3 实测 online 主墙(centroid 51s)同源。
  **裁决:转 WALL-3 online/recall vector churn**(按 WALL-2c3 重框:online centroid/384 维向量算术 +
  簇数,弃符号签名优先)。顺带修 probe counter_consistency(centroid 下 similarity_calls(embedding/
  cluster)≤ member_pairs(jaccard/member),旧检查假设相等过时——不等式正是拆墙体现)+ split 入
  report。probe PASS(2k + 500)。证据:`memory_store/wall2_recall_cost.json`、
  `weilan/lab/wall2_recall_cost_probe.py`。
- **WALL-3a-online-vector-churn-probe 立站:online churn 三层账,WALL-3/M6b 边界钉死(2026-06-15)**。
  承 WALL-2c3 重框(online #2 墙,弃符号签名优先)+ symbolic probe(符号两头非墙)。讨论收口判据从
  "constant/pressure"精化为 **occ-无关/occ-相关,且 occ-相关再劈 cluster/member**(读 online_type:
  `centroid()` occ-无关、cosine per-cluster、`_blended` jaccard per-member)。**三层账 + provider**:
  ① occ-independent centroid/norm 重建(工程重复,大头则开 WALL-3b-centroid-cache);② occ-dependent
  per-cluster cosine(= 簇数 = **M6b 结构数心电图,只标记不拆**);③ occ-dependent per-member jaccard
  (簇内 member-explosion,非 M6b 簇数信号,登记 symbolic 休眠候选);④ provider.vector(per-occurrence
  线性,归 provider/WALL-5,非结构刀)。**硬规则钉死**:`WALL-3 可缓存 occ-independent cluster state、
  将来可压 per-member work,但不能减少/近似/跳过 per-cluster cosine comparisons(= M6b 观测的簇数)`
  ——可擦发热螺丝,不能剪簇数心电图。**WALL-3 结构刀候选仅第①类(centroid cache)**。**symbolic 站
  口径微调**:之前"不立"过死,准确为 **休眠候选**——jaccard recall 5%/online 6% 当前非墙(2k 簇内
  member 小)、superlinear 规模化才涨,触发条件"per-member jaccard 实测成墙",拆它不碰簇数/M6b。
  探针只读、不优化、不入 run_all、不碰簇数。先落申报,后实现。证据:
  `specs/M6a_wall3a_online_vector_churn_probe_design.md`。

## 2026-06-16

- **WALL-3a online vector churn probe 完成:三层账坐实 centroid 重建是大头,开 WALL-3b-centroid-cache
  (2026-06-16)**。只读 instrument(patch `OnlineCluster.centroid`/`centroid_similarities`/`_blended`/
  `__init__`/`_assign_one`,复用 WALL-1 配置真实流,不改聚类、不入 run_all)。**2k 三层 seconds:occ-无关
  centroid 重建 19.94s ≫ occ-相关 per-cluster cosine 6.48s ≫ occ-相关 per-member jaccard 1.35s**——
  centroid 重建绝对大头。**ideal_cache_hit_ratio=0.9825**(每次 vector_sum 失效,centroid 被重算 57.1 次,
  98.2% 纯重复);smoke(300)→2k:hit_ratio 0.9389→0.9825、重复 16.4×→57.1×(簇越多重复越狠,拆墙价值
  规模化更扎实)。**四岔裁决**:① centroid 重建大头 → **开 WALL-3b-centroid-cache**(逐位等价 + 簇数
  trace 不变);② per-cluster cosine(322113 比较 = 簇数 = M6b 心电图)只标记不拆;③ per-member jaccard
  (415079,簇内 member,当前小)登记 symbolic 休眠候选;④ provider.vector per-occurrence 线性归 provider。
  自证:smoke 全牙绿(zero_displacement/determinism/nonvacuous/centroid_requests_cover_cosine/
  invalidation_partition + centroid_tamper/partition_tamper);2k counts 与独立另一趟逐位一致(跨进程
  determinism:8212/469149/322113/415079/6886)。**过程裁决**:3 趟串跑 2k 本机两次被 OS 杀(无 traceback、
  内存 <70%、Defender 实时扫 + C: 95% 满,疑跨趟 RAM 尖峰)→ 加 `--seconds-only` 单趟规模模式(correctness
  三牙尺度无关、smoke 已证,满尺度只跑 1 趟取 seconds,zero_displacement/determinism 标 SKIP)。**恒真检查
  记账**:`invalidation_partition` 在真实数据上恒真(`existing=assign−new` 反推,互斥单一真相源的正确后果),
  牙在 `partition_tamper`;真正横向牙是 `centroid_requests≥cosine_comparisons`。证据:
  `memory_store/wall3a_online_churn.json`(mode=seconds_only)、`weilan/lab/wall3a_online_churn_probe.py`、
  spec 交付记录、`logs/20260616.md`。
- **WALL-3a 检查加固:`invalidation_partition` 补 `existing ≥ 0` 真护栏(2026-06-16,用户授权)**。承上条
  "partition sum 分支恒真"记账——加 `existing ≥ 0` 交叉护栏(`new_creations`[__init__] ≤ `assign_one_calls`
  [_assign_one],两独立计数器真交叉,catch cold-resume 经 `__init__` 在 `_assign_one` 外误充簇数)+
  `selftest_negative_existing_tamper`,自测牙 2→3。纯函数测试 PASS(check 真数据不误拒 + 直接拒 existing<0 +
  3 牙开火);check 逻辑 stream-无关,2k seconds/counts/verdict 不变、未重跑流。证据:
  `weilan/lab/wall3a_online_churn_probe.py`、spec 交付记录。
- **WALL-3b-centroid-cache 立站:occ-无关 centroid lazy memoize,逐位等价 + 簇数不变(2026-06-16,用户授权)**。
  承 WALL-3a 裁决(centroid 重建大头,98.2% 纯重复)。WALL-3 第一刀、**切主链**(`online_type.py` 本体)。
  设计:`OnlineCluster` 加派生缓存 `_centroid`(失效于 `absorb` 改 `vector_sum/count`)+ `cache_centroid`
  种子;`centroid()` 记忆化(命中 = 重算 bit-identical,memoize 非近似);former `use_centroid_cache` seam
  默认开、关则每次重算(等价对照)。**硬规则承 WALL-3a**:只 memoize centroid 值,不减 / 近似 / 跳过
  per-cluster cosine 比较(= 簇数 = M6b 心电图);type_store centroid 逐位不变(WALL-2c-adopt 不破);缓存
  派生物不序列化、冷启重放重建。考卷 `wall3b_centroid_cache_check` 入 run_all fast:逐位等价(seam True/False
  records + type_store centroid)+ cosine 比较数 / cluster_count trace 不变 + 确定性 + 冷读 + 三变异牙
  (漏失效 / 扰动值 / 跳簇)。perf 作 demonstration(复跑 wall3a,centroid_requests 不变、rebuild seconds
  大降,非门禁、不报绝对承诺)。先落申报,后实现(留实现站)。证据:
  `specs/M6a_wall3b_centroid_cache_design.md`。
- **WALL-3b centroid cache 完成:逐位等价切主链,32/32;WALL-3 结构刀收口(2026-06-16,用户授权实现)**。
  `OnlineCluster` 加 `_centroid` lazy 缓存 + `absorb()`(创建后唯一 `vector_sum/count` 变更入口,改完即失效)+
  `cache_centroid` 种子;`centroid()` 记忆化;former `use_centroid_cache=True` seam,`from_state` 同步种子至
  载入簇。**逐位等价实证**:缓存值 = 重算同一浮点除法 bit-identical → `run_all --all` **32/32**(28 fast +
  4 perf,1195.5s)整网不变(online_type_t1 / recall_loop_m4b / wall2c_adopt / real_stream_m4c / frame_stream_m4a
  全绿);新 `wall3b_centroid_cache_check` 入 fast——逐位等价(seam True/False)+ cosine 比较数 / cluster_count
  trace 不变 + 确定性 + 冷读(from_state resume)+ 三变异牙(stale_cache 漏失效 / wrong_centroid 扰动 /
  dropped_comparison 跳簇)全抓。**硬规则守住**(承 WALL-3a):cosine 比较数 = 簇数 = M6b 心电图未动,缓存只
  memoize centroid 值。**perf demonstration**(复跑 wall3a smoke):centroid_requests 不变(10950)、
  centroid_rebuild **0.4825s→0.0606s**(↓~8×),`biggest_layer` 从 occ-无关 centroid 翻转为 per-cluster cosine
  → routing "register M6b cluster-count signal (do not cut)";2k 预期 19.94s→~0.3s(hit_ratio 0.9825)。
  **裁决:WALL-3 结构刀收口**——拆掉 centroid 重建后,余下最大层是 per-cluster cosine(M6b 簇数,硬规则不拆),
  WALL-3 无下一刀结构墙;per-member jaccard 仍 symbolic 休眠候选。证据:`weilan/memory/online_type.py`、
  `weilan/lab/wall3b_centroid_cache_check.py`、spec 交付记录、`logs/20260616.md`。
- **WALL-4a / post-3b-geography-watch 立站:后 3b 地形重排 + kernel/audit runtime watch,只测不改
  (2026-06-16,用户授权设计)**。WALL-4 入口诊断站——母纲 WALL-4(audit-light + kernel watch)及其顺序
  拍于拆墙前,WALL-1/2/3 改了成本结构、WALL-2c3 地形图过期,故先重排地形(测到墙再动,承 3a→3b 探针先行
  纪律),**不直接开 audit-light / PERF-1b**。性质钉死:只测不改 / 不入 run_all / 不开 audit-light / 不开
  PERF-1b / 不减 cosine / 不碰 M6b 簇数。复用 m6a_scale_probe 非侵入 instrument,1k/2k/5k WALL-1 配置真实流,
  输出**六组账**:① 宏观相位地形(store/recall/online/kernel/provider/other 排序 + superlinear 分类,对照
  WALL-2c3 旧序)② kernel watch(slot/step/均时/候选分布)③ **audit runtime≈0 确认账**(负证明:已 grep
  实证 scheduler/memory 流路零 WIR-verify/guard/overmerge 调用;≈0 则 audit-light 挂起)④ store 残留
  (type_store recluster 全写)⑤ recall 残留(symbolic member jaccard)⑥ online M6b 信号(cosine/cluster_count
  = M6b 死刑线第一帧心电图,登记不裁)。**触发条件分两类(守红线 #7)**:kernel→PERF-1b 仅在【架构类】
  per-1k superlinear 或内部结构爆炸;kernel linear 但致 M6b 实验跑不完属【可行性类】,记录另议、**不当架构墙**;
  **仅占比上升不触发**(份额相对数,拆墙后机械升)。裁决路由:store 残→WALL-1c / recall member 残→WALL-2d /
  cosine→移交 M6b 不拆 / kernel superlinear→PERF-1b / audit≈0→audit-light 挂起 / provider→WALL-5。尺度甲
  (1k/2k/5k,模糊再补 10k seconds-only 单趟)。四变异牙(植入 runtime audit / 错分 linear / 漏计相位 / 确定性)。
  先落申报,后实现。证据:`specs/M6a_wall4a_post3b_geography_watch_design.md`。
- **WALL-4a post-3b geography watch 完成:地形翻盘,store recluster 全写是当前最大墙 → 路由 WALL-1c
  (2026-06-16,诊断不入 run_all)**。新增 `weilan/lab/wall4a_post3b_geography_watch.py`(只读,复用
  m6a_scale_probe instrument,WALL-1 配置;`--measure-only` 单趟 + 增量落盘加固本机长跑)。**1k/2k 实测排序:
  store 167s ≫ recall 36 > kernel 32 > online 12(@2k,store 4.6× 次名);边际 per-1k:store 65→102
  superlinear、kernel 21→10.6 降=linear、recall/online 轻**。对照 WALL-2c3 旧序@5k(recall 225 > online
  208 > store 156 > kernel 90)**彻底翻盘**:WALL-2c/3b 砍掉 recall/online 后,store 的 type_store recluster
  周期全写暴露成跑赢全场超线性墙。audit runtime≈0(static 无引用 + sentinel 0 双层负证明)→ **audit-light
  挂起**;kernel linear 且非最大 → 可行性闸都不触发;per-cluster cosine = 簇数 → M6b 不拆。M6b 心电图首帧:
  cluster_count 均值 11.06→11.63(基本平,好兆头)、max 255→459。**裁决:store 最大 + superlinear → 下一站
  WALL-1c(type_store / recluster delta)**;决定性(store 4.6× 领先 + 边际超线性,5k 翻不动)。**5k 未达**:
  本机 3 次随机杀单进程长跑 ~1.5–2.5k,**非 OOM**(实测内存<60%;m6a 此前单进程跑过 10k,判偶发非架构);
  superlinear 按边际判(2 点累积均值会欠判),秒数跨趟抖~24%,按红线 #7 只认排序/类——结论稳。smoke 全牙绿
  (五 check + 三牙)。证据:`memory_store/wall4a_geography.json`、`weilan/lab/wall4a_post3b_geography_watch.py`、
  spec 交付记录、`logs/20260616.md`。
- **WALL-1c 立站:type_store dirty-surface delta,probe-first(2026-06-16,用户授权设计)**。承 WALL-4a 路由
  (store 全写是后 WALL-1/2/3 暴露的跑赢全场超线性墙)。WALL-1 存储家族第 3 刀。**已核代码事实**:
  `SqliteBackend.save_type_store` 每 recluster `DELETE + 全量 INSERT + 全量 checksum`(O(store)/次);
  types/occ/rel 无 row_hash;`records()` 按 (-count, first_ref) 重排 + `type_id=online:{surface}:{index}`;
  `_ingest_online` 逐 surface ingest;recall 读 recluster 快照。**probe-first**:段1 store 内部拆账(type_store
  全写 / checksum / semantic·stream delta / active-window 回查 / recluster 频率)现证主犯;段2 若确认 → SQLite
  **dirty-surface delta**(scheduler 按 surface 标脏,backend 只重写脏 surface 的 types/occ/rel,JSON 全写不变,
  fallback 全写)。**delta 粒度 = dirty surface 非 dirty cluster**(用户关键补充:单簇 delta 会漏 surface 内
  type_id 重排致旧 relation / 幽灵 occurrence;surface 整体重写刚好罩住)。**checksum 第一刀全量安全模式 + 单独
  计账**,成新墙再开 WALL-1d type checksum manifest(不在 1c 同改写入 + 校验)。**选 A 非 B**:不动
  RECLUSTER_INTERVAL / recall 新鲜度(碰频率 = 碰语义时间结构)。逐位等价(冷读 full==delta 含 centroid /
  checksum / 排序)入 run_all + 变异牙(漏删旧 relation/occurrence、单簇错粒度、type_id 重排、checksum mismatch
  必红)。先落申报,后实现。证据:`specs/M6a_wall1c_type_store_dirty_surface_delta_design.md`。
- **WALL-1c 段1 实测 → 靶心重定:真墙是 `_frame_text` 回查不变旧文本(896s),非 SQLite 写;主刀改
  occurrence 复用(2026-06-16,probe-first 两轮,用户拍 B)**。段1 store 内部拆账(`wall1c_store_breakdown_probe`,
  2k)实测:**type_store_frame_text_query 896.3s ≫ backend_write 75.9s > checksum 47.6s > pure_rebuild 6.9s**。
  **推翻原假设**(SQLite 全写是主犯):写仅 76s、纯 Python 建账仅 6.9s;真墙 = recluster 每次给每个 member 建
  occurrence 时 `sentence_text=_frame_text(i)` 回查老帧(active-window 外部化后走 sqlite),帧文本不变、重查纯
  浪费(高频 surface 几乎每 recluster 全量重查 → O(k²))。**裁决(用户拍 B)**:主刀从"backend dirty-surface
  delta"改为 **recluster occurrence 复用**——已持久化 ref 复用内存 `self.member_occurrences[ref]`、不调
  `_frame_text`,只对新增 ref 补查;**不删 sentence_text、不弃 member-avg seam(=C,未来另开)、不把文本塞回
  OnlineCluster**(免把 active-window 外部化掉的文本拉回内存)。dirty-surface delta write 降为**配刀**(砍 76s
  写 + 非脏 checksum)。**dirty-skip 单独不够**:高频 surface 占多数 member 且几乎每 recluster 都脏 → 仍全量
  重查;复用才对症(不重查不变数据,与频率分布无关)。验收用 counters(new_text_fetch ≪ member_total、
  frame_text_query_s 大降、full vs reuse 逐位等价),不另 measure。WALL-1e(纯建账 6.9s)非墙不开。spec 已
  整体重定靶。证据:`memory_store/wall1c_store_breakdown.json`、`weilan/lab/wall1c_store_breakdown_probe.py`、
  spec 段1 实测结果。

## 2026-06-17

- **WALL-1c 完成:先 B occurrence reuse、再 A dirty-surface delta,主墙拆除(2026-06-17,用户授权实现)**。
  B 按 ref 复用 scheduler 已冷读的 `TypeOccurrence`,仅新增 member 调 `_frame_text`,不把文本塞回
  `OnlineCluster`;A 在 online ingest 真入簇后标脏,SQLite 用临时 dirty surface 集合批量删除旧 type/occ,
  relation 按 source/target 两端清理并整 surface 重插,成功后才清脏;缺表/异常 fallback full,JSON 与全量
  checksum 不变。逐 surface SQL 初版虽正确但 relation 反复扫描使 backend write 仍 71.4s,收口为集合式删除 +
  relation 两端索引后降至 51.6s。2k 同机实测 `_frame_text` 896.3→40.1s、row mutations
  830482→481402;full/reuse/delta、resume、member-avg seam 逐位,非脏 rows 不动,七变异牙全抓;
  `run_all --all` 33/33。裁决:WALL-1c 收官,下一 store 候选仅 checksum→WALL-1d,须重新排地形后再开。
  证据:`weilan/lab/wall1c_type_store_delta_check.py`、`memory_store/wall1c_store_breakdown.json`、spec 交付记录、
  `logs/20260617.md`。
- **POST-WALL-1C-GEOGRAPHY-1:WALL-1c 后地形重测(1k/2k/5k),checksum 5k 反超 write、出口 A 成立
  (2026-06-17,用户授权设计+实现)**。复用 wall4a 六组账 + 加 store 内部细分(三层嵌套 instrument,不重造);
  只读 probe,不入 run_all,只路由不开刀。实测(wall1c 主链,1k/2k/5k):主刀 B 验证成功——`_frame_text`
  per-1k x1.48 全程 **linear**(5k 仍 116s)。store 仍跑赢全场(**633s@5k**,superlinear),占总 **72%** 且
  优势扩大(store/recall 4.0→4.1→4.5x),较 1c 前 wall4a 降(x0.59@2k / x0.39@1k)。store 内 checksum 与
  backend_write 同源双头(dirty-surface 整体重写随累积 member:write 写脏 surface 全行、checksum 全量重算),
  **checksum 斜率最陡(per-1k x6.77 > write x5.18),2k→5k 间反超:@5k checksum 314.6 > write 286.7**。
  裁决:**出口 A 成立**——checksum 多点确认 store 内第一 + superlinear → **WALL-1d(type checksum manifest,
  row_hash+keys_xor)立案**;手法 WALL-1b-1.5 已在 semantic/stream 验证,硬约束 不削冷启一致 / 不放篡改 /
  保 type·relation·occurrence 逐位等价(换算盘不关账本)。但 store 双头:WALL-1d 砍 checksum 后 write 286.7
  仍 superlinear、为第二刀(更细 delta 有 WALL-1c 论证的 cluster-level 正确性风险:漏 type_id 重排/幽灵
  relation,需新设计)。recall(139.5@5k superlinear,WALL-2d 备用)/online(头=簇数=M6b)/kernel(linear 非墙)/
  audit(suspended)登记不动。证据:`weilan/lab/post_wall1c_geography_watch.py`、
  `memory_store/post_wall1c_geography.json`、spec 交付记录、`logs/20260617.md`。
- **WALL-1d 完成:type_store checksum 全量→row_hash manifest 增量,checksum 退位、store 主头转 write
  (2026-06-17,用户授权设计+实现)**。type 三表加 row_hash 列 + per-table manifest(row_count + keys_xor,
  复用 1b-1.5);delta 从临时表旧 pk `_manifest_remove`、新行 `_manifest_add`,manifest 模式跳过 O(全量)
  payload + checksum;load 两层强校验(逐行 row_hash① 内容 + 重建 manifest② 集合,keys_xor 仅键级、内容只由
  row_hash 承担),旧库无 manifest 降级走 checksum,缺 manifest delta → fallback full 重建。新 `wall1d` 考卷
  入 run_all(逐位等价 full-path vs delta-path + resume + fallback + 四牙隔离两层);连带适配 wall1c tamper
  牙(6/7 列 + checksum→field_tamper)。**perf(mini-geography):checksum @5k 314.6→184.6(降 41%、省 130s)、
  @2k 48.6→32.5,从 store 内居首/双头退为第二;store @5k 约 633→503 仍第一(store/recall ~3.5x)**。
  **checksum 仍 superlinear**:高频 surface 几乎每 recluster 都脏,脏行 ≈ 高频全量,manifest 省的是非脏低频
  部分(故 33–41% 非 90%,与 spec"不承诺转 linear"一致)。裁决:**WALL-1d 收官(安全算盘增量化+退位);store
  主头转 backend_write(301@5k superlinear)→ WALL-1f 立案**(只改写入机制、不砍高频簇=M6b 观测对象,更细
  delta 有 WALL-1c 论证的正确性风险);store 仍显著第一未达 M6b 条件。`run_all --all` 34/34。证据:
  `weilan/lab/wall1d_type_checksum_manifest_check.py`、`memory_store/post_wall1c_geography.json`、
  spec 交付记录、`logs/20260617.md`。

## 2026-06-18

- **WALL-1f probe 裁定:三表 row-level diff 值得开正刀,不采用 occ-only 先行
  (2026-06-18,用户授权实现;只测不改)**。probe 不经 `load_type_store`,save 前直接读 SQLite type/occ/rel
  raw rows并 canonical 重算 stored row_hash;old/new relation scope 分别由 old/new type_id set 构造,
  逐 surface outer diff 后 A==B,再调用原 surface rewrite。写量口径固定为 current=`old delete+new insert`,
  potential=`upsert+insert+delete`,skip=0。1k→2k full potential reduction `78.67%→69.98%`;
  occurrence 单表 `91.77%→95.18%`且 stability=1,但 occ-only 对总写量只减 `31.79%→33.72%`,
  仅覆盖 full savings `40.41%→48.19%`,故不能用“风险最低”替代主要收益。types 仍可减 `68.18%@2k`,
  relations 可减 `46.25%`;type_id identity churn 已降到 `9.36%`,虽 relation churn `70.49%`,row-level
  最终行集 diff 可承受而 cluster-level 推断不可承受。裁定:**另开 WALL-1f 正刀为三表 row-level diff**;
  manifest 与 mutation 同 transaction、old/new relation scope 双集合钉死;不改 type_id、不砍高频簇。
  probe 只证结构写量,elapsed-time 必须正刀后 mini-geography 实测。证据:
  `weilan/lab/wall1f_write_amplification_probe.py`、
  `memory_store/wall1f_write_amplification.json`、spec 交付记录、`logs/20260618.md`。
- **WALL-1f 正刀实验裁定:结构闸过、秒数闸败,不切主链,转 SQL write-path probe
  (2026-06-18,用户授权实现)**。三表 row-level diff 已按 spec 落地:raw old canonical sanity;
  old/new relation 分别按各自 target type_id set;skip 不写、upsert 非 REPLACE;rows + 三 manifest 同一
  `BEGIN IMMEDIATE` transaction;same-PK manifest 不作内容证明;A==B 仅 debug;fallback 仅能力缺失,
  consistency 一律 rollback/fail-closed。专用 perf 考卷逐位/resume/skip trigger/type_id 重排/
  relation scope 坏牙/hash 污染/late rollback/legacy-vs-partial manifest/非脏/确定性全绿。
  正式 2k paired A/B 只切 `type_row_diff_enabled`:mutations `481402→144315`(减 70.0%,probe 预测兑现),
  但 type-save `83.13→106.51s`(反慢 28%)。裁定依预注册出口:**默认 seam 保持 False,现有
  surface rewrite 主链不动;row-diff 代码+考卷保留为实验资产;不跑切后 geography、不宣布 WALL-1f
  性能成功**。下一站另开 SQL batch/transaction/index probe,拆 raw sanity/JSON materialization/
  executemany/index/txn 固定开销。证据:`weilan/memory/storage_backend.py`、
  `weilan/lab/wall1f_type_store_row_diff_check.py`、
  `specs/M6a_wall1f_type_store_row_diff_design.md`、`logs/20260618.md`。
- **WALL-1g probe 裁定:无安全 SQL write shape 胜过 surface rewrite,存储写形态路线收口
  (2026-06-18,用户授权设计+实现;只测不改)**。用一次真实流 capture 41 个 @2k type-save snapshots,
  A/B/C1/C2/E/D1/D2/index-clone 全重放同一事件,两次独立 capture+replay取中位。A surface rewrite
  `73.24s`;B safe row-diff `100.55s`;C1 full-safe plan-only `89.26s`;C2 lower bound `53.40s`;
  E TEMP set-based merge `73.35s`;D1 direct UPDATE `100.35s`;D2 changed delete+insert `101.55s`;
  E 无次级索引 `72.40s`。C1-B 表明 SQL mutation只约 11.29s,C1-C2 表明 old content safety 税
  `35.86s`(old canonical hash 23.53 + JSON decode 12.76;fetch约2.01、diff map约0.30)才是 row-diff
  反慢主犯。D1/D2 均不胜B→非 conflict path;index clone仅约1.3%→非 index 主犯;E/A=1.002且两趟
  跨 A 两侧→set merge 未越抖动带,且E只证 final set、不证 write-time old integrity。
  裁定按预注册出口:**不开 WALL-1g 正刀,不继续 safe planner/set merge/index/transaction 小刀;
  surface rewrite 默认保持,WALL-1f/1g 实验资产存档;停止磨 SQLite write shape,下一步先重排地形,
  转 M6b 或 WALL-2d。** 证据:`weilan/lab/wall1g_sql_write_path_probe.py`、
  `memory_store/wall1g_sql_write_path_probe.json`、
  `specs/M6a_wall1g_sql_write_path_probe_design.md`、`logs/20260618.md`。

## 2026-06-19

- **M6b-ENTRY-1 高频层入场探针完成 + 10k baseline(用户授权设计;诊断不入 run_all;M6b 第一个真实科学点)**。
  由 WALL-1g 收口路由(store 残余 O(N²) 由科学结果而非工程小刀决定是否继续拆),对齐 CORPUS-2 达峰-坍缩-收敛
  预言。**10k official baseline 四件事 PASS**:cohort 50 内容词零污染、候选≥20、floor 30/36、
  marker_null_sentinel passed;per_occ baseline 0.68236(趋势锚)。设计多轮共定:cohort 资格三层(is_marker +
  Unicode 标点 + 预注册语法闭类 V1_PRE10K,**只排结构闭类、不挑内容词、不确定默认保留、fingerprint 冻结、
  10k 后不得追加**)、四面板、churn 三口径(L1 用 first-member-ref 锚避 type_id 排名翻涌)、verdict checkpoint/
  official 子序列(≤30k 不判 collapse_confirmed)。
  **四处关键纠偏(均可证伪现场)**:① 只排 is_marker 不够——真实 Zipf 顶部是标点+虚词(is_marker 仅 63 词,漏
  `，？我也和于个`),smoke 实测假阳性 positive_signal,升级资格三层 + V1_PRE10K;② marker_null_sentinel 经代码
  实证 marker 零进 type_store(`_ingest_online` is_marker continue),从"测 marker store pain"降为"守 is_marker
  契约"的 null 护栏;③ resume 在里程碑间被杀续不上(work_store 每帧 persist 领先里程碑),放宽 cursor 校验为
  ≥ 最后完成里程碑;④ 长跑被杀根因经 Codex 实测=进程绑 agent 会话(非 OS/OOM,无崩溃/OOM 日志、PID 存活),
  解法 WMI 脱离会话启动器(`specs/M6b_entry1_detached_launcher_design.md`)+ checkpoint 切片。
  **性能(用户激活"感觉还很慢")**:probe 默认 json backend 全量写 O(N²),根本没用 WALL-1 store 优化(它们 sqlite-
  only);切 sqlite backend 启用 delta + occurrence reuse + checksum manifest(**非 active window**——入场尺度内存
  可接受 + active 与母体 floor clone `texts[index]` 冲突),smoke 200/350/500 逐位等价 json 证 backend 切换不洗
  口径。10k 仅 sqlite 结果(json 那趟被会话回收杀、未到 official),正确性靠 smoke 等价 + WALL-1 架构"逐位等价"
  红线,不假称有 10k 的 json 直接对照。下一步 30k/100k 趋势(churn 首判要第 3 official 点)。证据:
  `specs/M6b_entry1_high_freq_collapse_probe_design.md`、`specs/M6b_entry1_detached_launcher_design.md`、
  `weilan/lab/m6b_entry1_probe.py`、`weilan/lab/m6b_entry1_detached_launcher.py`、
  `memory_store/m6b_entry1_probe.json`、`logs/20260619.md`。
- **M6b store O(N²) 耗时约束实测 + 两个论点收回(2026-06-19;语料扫描 + 10k 实测)**。10k sqlite 跑 81 分钟,
  store backend_write(5k→10k 窗口)`3092s` 占 ~63%。机制:每 50 帧 recluster 整 dirty surface 删旧重插,高频
  surface 的 occurrence(member)随语料线性涨(实扫 cohort-50 member 10k=6836→30k=20911,×3.06),每次写 O(N) ×
  N/50 次 = **O(N²),与 type 坍缩无关**。**收回两处前说**:① "sqlite 比 json 快一个数量级"——实测 81min vs
  m6a json 133min,仅 **1.65×**(store 只占总时间一部分,delta 优化它但 backend_write 仍 superlinear);
  ② "高频层坍缩 → store member 封顶 → store 自愈"(WALL-1g 收口 + 转 M6b 多处说过)——**错**:store 写 occurrence、
  member 不随坍缩封顶,故坍缩只救**内存**(former cluster 数 → 384 质心,sublinear ~gated)、**不救时间**
  (store occurrence 写 O(N²))。外推 30k ~6–10h、100k 天级;**M6b 真趋势要 100k(第 3 official),当前
  FrameStreamScheduler 全帧流(写 type_store 给 recall)架构走不到**——store O(N²) 即 WALL-1g 已证拆不动的墙。
  方向(未决,不在本站做):M6b 观测不需 type_store 写(store 为下游 recall),可另开绕过 store 的观测探针,
  须证与全帧流口径一致。证据:`logs/20260619.md`、`memory_store/m6b_entry1_probe.json`(10k store_write_s=3092)、
  `specs/M6b_entry1_high_freq_collapse_probe_design.md` 预估节。
- **M6b-ENTRY content_forecast_audit 预注册 + symbolic context 污染发现(2026-06-19;用户共定;落 spec 两节)**。
  ① **content_forecast_audit**:预注册只读副审计——只用 raw corpus 内容邻居统计,**30k 机制结果前冻结(防作弊
  封条)**;按 top 邻居分 A 域锚词(记者/市场/公司/中国/年/天/后)/ B 泛化枢纽(人/说/好/没有/到/来/去/看/多/大/最/
  做/想)/ C 中间(问题/知道/现在/如何)三类,30k 后用现有 `cohort.per_surface` 的 per-word per_occ(type/member)
  按四象限对照(A 易→收敛=正向;A 易→碎裂=承压;B 难→碎裂=内容复杂非失败;B 难→强收敛=过度合并警惕);**不进
  verdict、不改 cohort/闭类/信号通路、分类冻结不改、不新写探针**。② **symbolic_context_pollution**:symbolic
  聚类 context 用 `not is_marker`,而 `，？""我他` 不在 is_marker(63 词)、污染 context,**0.3 symbolic overlap
  区分度被稀释、收敛靠 0.7 embedding 扛**——per_occ 0.68 上限部分源于此。**红线:不在 M6b-ENTRY-1 修**(改
  `_ingest_online`/is_marker/closed-class/symbolic weight = 换实验、10k/30k 无法对照);登记后续机制站候选(动
  信号通路须另立 spec + 证不破 M1–M5)。证据:`specs/M6b_entry1_high_freq_collapse_probe_design.md` 两节、
  `logs/20260619.md`。
- **M6b-ENTRY-1 30k official 趋势点实测(2026-06-19;sqlite 脱离会话 exit 0)**。verdict=
  **quality_corruption_blocks_interpretation**(floor 10k 30/36 → 30k **27/36<30**,真实流大尺度腐蚀受控判断,
  PROFILE-DRIFT 类,verdict 正确阻断、不洗绿)。但 **content_forecast 副审计(预注册、不进 verdict)被实测印证**:
  per_occ 10k 0.682→30k **0.535**,24 个 cohort 词 per-word per_occ **全部下降**,类均 **A 域锚 0.421 < C 中间
  0.488 < B 泛化 0.504**,完全符合预注册分层(记者 0.187/中国 0.195 强收敛=域词正向证据;泛词到 0.612/最 0.658
  收敛慢但不碎裂=内容复杂非失败);**无 A 碎裂(承压)、无 B 过度合并**。**记为"域词收敛苗头",非坍缩裁决**,因三
  caveat:① floor 破 confound;② symbolic context 污染(收敛靠 embedding 单眼);③ L1 birth=1.39(新簇仍大量开出)、
  30k opos=1 churn 趋势要 100k。**规模实测**:store 10k→30k 13298s=3.7h,指数 **~N^1.5(<预估 N²)**、比预估温和,
  但 100k 仍不可行(~50×→天级);RSS peak 3.46GB(内存非瓶颈)。下一步:查 floor 27/36 哪几题失分(归因)。证据:
  `memory_store/m6b_entry1_probe.json`、`specs/M6b_entry1_high_freq_collapse_probe_design.md`(content_forecast/
  规模节实测)、`logs/20260619.md`。
- **M6B 断桥路线立项:谨慎机制派 + 诊断先行(2026-06-19;用户委托设计,本窗口收敛;落 spec 一份)**。
  起于一次底层逻辑校验(对照 theory/元寂计划.md):实测**主语义/帧流主链全程关闭 collapse**
  (`slot_competition.py:50` `allow_collapse_apply=False`、step.py:232 gated;runtime 不直接调 kernel),
  **类型层第三四层 pressure/split/regroup 未建**(`online_type.py` 事件名 reserved 从不 emit)——kernel
  寡头环 collapse/regroup 已实现且 kernel_smoke 覆盖,但**无任一高层投影调用**,语义层只用了"竞争"半环;
  元寂全局环(归零→重启)整个缺失。**裁定不热修**(宪法第 1、2 条 + ONLINE-2 精神):先证明 append-only
  到底需不需要 collapse,不直接建。**六条共识**:① 谨慎机制派 ② 探针先行 ③ 只能 kernel 投影、禁 type 层
  第二套 collapse(KERNEL-PRINCIPLE-CONTRACT 第 11 条;projection adapter 只 carrier 化/映射证据,不持
  collapse 裁决权)④ near-zero 先 readout(非全局重启、非 M7)⑤ 跨域同形词语料须真实造桥(否则 overmerge
  探针假阴性;兑现 M5c 推迟的词汇重叠压力测试)⑥ **FLOOR-REPAIR 与 OVERMERGE 独立性是假设非事实**——
  polysemy 欠分裂与 overmerge 过合并疑同一判据旋钮(`type_clusters.py` 0.46/0.125),固化前先诊断,绝不
  测量前调被测旋钮。**纠偏**:`eval_20_8d.py:218` "cross-sentence type machinery not built yet" 系 20.8d
  历史兜底字符串(机制 M3c/M3d/M4b 已建过),反复出现 ≠ 根因。**路线**:M6B-FAILURE-ATTRIBUTION-0(逐题
  反事实归因→串/合裁定)→ CROSSDOMAIN-CORPUS-1(真实造桥)→ OVERMERGE-FALSIFICATION-1(四类 verdict
  双面可亮 + 反事实定罪)→[假收敛]KERNEL-PROJECTED-TYPE-REGROUP-1 /[不咬]不建器官;NEAR-ZERO-READOUT-1
  正交并行。**全路线待实现,先落申报**(每站工作法)。证据:
  `specs/M6B_failure_attribution_and_overmerge_falsification_design.md`。

## 2026-06-20

- **M6B-FAILURE-ATTRIBUTION-0 完成首轮反事实定罪，但串/合裁定保持 blocked
  (2026-06-20;artifact-first + 显式 30k 同案补证)**。默认入口只审计既有
  `m6b_entry1_probe.json` / floor breakdown，不复跑 30k；既有工件缺候选/
  assignment/recall 闭合 trace 后才显式补证，WMI 脱离 run exit 0 且精确复现
  **27/36、6/10+10/10+6/6+5/10、同 9 失败项**，判据仍 `0.46/0.125`。
  逐题定罪：attribute 四项均层 1（正确 attr candidate channel 缺失，lab
  candidate bypass 单独恢复）；poly_fruit_002/003 与
  perturb_type_apple_sweet 均层 6（正确 M3c/M3d type evidence + closed winner
  已存在，仅 scorer map 未覆盖，严格禁止把无 winner 偷塞评分器）；
  poly_company_003 层 3（baseline assignment abstain/wrong，topology replacement
  后在同一 fixed projection readout 恢复）；**poly_company_002 不可定罪**：
  baseline 被 fruit-majority type 吞并(5 fruit/2 company)，但现有 topology-only
  替换未恢复，层 3/4/1/6 均不足。故虽已出现“应合并”的层 3 信号，也因一项
  inconclusive 按预注册规则输出 **blocked，而非抢报 merged**；FLOOR-REPAIR
  与 OVERMERGE 均不得开工，先补 company_002 单层 topology/assignment 干预。
  新 fast check 机器化 wrong-layer、层3/4、scorer theft、serial/merged、
  threshold tamper，回归网 28→29。证据：
  `specs/M6B_failure_attribution_0_design.md`、
  `memory_store/m6b_failure_attribution_0.json`、
  `memory_store/m6b_failure_attribution_0_trace.json`、`logs/20260620.md`。
- **M6B-FAILURE-ATTRIBUTION-0 窄补证解除 blocked，路线裁定 merged
  (2026-06-20;正式 sealed 30k forensic snapshot + provider-free 离线反事实)**。
  仅新增 lab-side 取证/归因工具，信号侧、scorer map、语料与冻结判据
  `AVG_LINK_THRESHOLD=0.46` / `SPLIT_DELTA=0.125` 均未改。正式 snapshot
  精确复现 27/36、同四组分数和同 9 失败，封存 14 个 runtime-tokenized
  `苹果` occurrences、6 clusters、实际向量与逐簇 score；后续 attribution
  只消费 sealed artifact 和 manifest-locked cache augmentation，不再跑 30k，
  不请求 provider。裁决：
  `poly_company_002=layer4`——原 assignment 保持不变，eligible company
  deposition lineage 与当前 occurrence 在同 cluster 绑定且最高 frozen
  relevance `0.485071>=0.46`，共同 projection readout 单独恢复 canonical
  scorer；T2 topology rebuild 不恢复，层 3拒绝；无 closed company winner，
  层 6拒绝。`poly_company_003` 原/T2 assignment 均 abstain，首轮 layer 3
  proxy 降级。三字段为 `local_verdict_002=layer4`、
  `support_verdict_003=downgraded`、
  `updated_failure_attribution_0_verdict=merged`。路线后续必须把
  under-split（欠分裂）与 overmerge（过合并）作为同一判据的双向实验，
  不得先修一面再审另一面。证据：
  `specs/M6B_30k_forensic_snapshot_design.md`、
  `specs/M6B_poly_company_002_attribution_design.md`、
  `memory_store/m6b_poly_company_002_attribution.json`。
- **M6B merged 词义纠正 + FLOOR/OVERMERGE 串行裁定(2026-06-20;Claude+用户复核 Codex 第 0 站/attribution 交付)**。
  复核上两条交付:反事实定罪干净(002=layer4 由 C 臂单独恢复、relevance `0.485>=0.46`、B/D 不恢复、负对照全过;
  003 降级),守红线(0.46/0.125 冻结、provider-free、signal/lab 隔离、不复跑 30k、seal 防 p-hacking),工单执行合格。
  **但纠正其一处路线越界**:
  **① merged 词义**:`updated_failure_attribution_0_verdict=merged`(attribution.py `updated_global_verdict`:local∈
  layer3/4 即 merged)**仅表示第 0 站 blocked 解除**,**不表示** FLOOR-REPAIR 与 OVERMERGE 路线合并。上条结尾
  "必须把 under-split 与 overmerge 作为同一判据双向实验"系 merged 词义滑移(程序 verdict 滑成路线策略),
  **本条推翻该句**(attribution spec 末尾同步改)。
  **② 串行裁定**:30k 逐题归因**未证明** polysemy 主因在 type topology/聚类判据——polysemy 5 失分 = 3×layer6
  (scorer 覆盖,winner 已闭合)+ 002 layer4(兑现链)+ 003 layer3 **降级**,**无干净 layer3**。故 FLOOR-REPAIR 与
  OVERMERGE **暂按串行**;OVERMERGE 仍等 CROSSDOMAIN-CORPUS-1 后另审。理论同源("静态统计不得在竞争前替竞争
  拍板";红苹果前置门控 / overmerge 聚类门 / 关闭的 collapse 同根)**不等于**工程合并站点(防 merged 从另一门滑回)。
  **③ attribute=static-gate 复发,几乎注定触发 PROFILE-DRIFT 死刑线(预注册待核)**:attr_mod_001 等四题层 1 =
  M6a-PROFILE-DRIFT-1 老战场 30k 复发。**待核假设非"红被带偏"**(红本兼类,全局画像变复杂是长见识)**而是"全局
  画像/静态门在竞争前压制了局部上下文候选"**。FLOOR-REPAIR 前先薄核**关键切分**:`attr:红:苹果` 候选是**未生成
  (前置门控,违宪)还是生成后竞争输(advantage 权重)**——两路完全不同。机理预判(PROFILE-DRIFT 根因=SVO-cap 前置
  门致候选不生成 + 形态C 留词对门 0.2 + 红画像真实语料下必然渐兼类跌破任意固定阈值):大概率"未生成",且彻底修
  (让局部上下文而非全局画像生成候选 = 拆词对门 0.2)恰拆 M1 赖以成立机制(M1"裸定语零样本全灭"=词对门 0.2 产物),
  **故几乎确定触发 PROFILE-DRIFT 死刑线 → 上交架构/自调节层,不在候选规则层修**。死刑线实际触发仍待薄核确认+用户裁。
  **④ layer6 防洗分红线**:scorer coverage 只补系统**已闭合、方向正确**的 winner head;**不得**放宽 scorer map
  替系统生成答案(同 PROFILE-DRIFT 否决建议#3 的"静默改写测量"陷阱)。
  **FLOOR-REPAIR 真实范围待两薄核(layer6 coverage / attribute static-gate)后定;attribute layer1 先不默认纳入修复。**
  证据:`logs/20260620.md`、本账本上两条、`specs/M6B_poly_company_002_attribution_design.md`、
  `specs/M6a_profile_drift_design.md`(死刑线)。
- **M6B-FLOOR-REPAIR-SCOPE-AUDIT-1:attribute 死刑线实测【未触发】= competition_weight_fixable(治标)——
  上条"几乎注定触发"预判被自己的探针推翻(2026-06-20;Claude 执行,Codex 额度耗尽)**。
  artifact-first 复用第 0 站 trace(候选/30k 画像/layer6 facts 全在),**不跑帧流、不改信号侧**,
  0.46/0.125 + 词对门 0.2 冻结(跑后 redline 复检)。
  **薄核 A**:layer6 三题(poly_fruit_002/003 + perturb_type_apple_sweet)全确认 coverage(winner 已闭合、
  方向对、仅 scorer map 未收录 head);本站只审计、不补 map。
  **薄核 B**:attribute 四题全 `not_generated_front_gate`(候选未生成、前置门控坐实);红 30k
  `property_score=6/43=0.1395 < 词对门 0.2`,prenominal 候选被前置门枪毙——**切分=未生成,非竞争输**。
  **死刑线判定(实测推翻上条预判)**:candidate_fix_hypothesis=降词对门到 0.1395;m1_zero_displacement_check
  实测——降门后红苹果**恢复** ∧ M1 三项(marker 14/14、profile_strict 0/4、few_shot 4/4)**一格不动**
  (零样本词 score=0<0.1395 仍被挡)→ **存在不动-M1 修法 → 死刑线不触发 → `competition_weight_fixable`**。
  **上条押的"几乎注定触发"被本站实测推翻**——spec"不因预判跳过实测、triggered 须穷尽证明"红线兑现
  (预判可被自己探针杀死)。途中实测暴露并修正器官一处 bug(`gate=round(red,6)` 抬高门致红假"未恢复")。
  **治标 caveat(预判精神仍在)**:该降门正是 PROFILE-DRIFT 否决的魔数,红 score 真实语料持续稀释、更大尺度
  跌至 0 时降门=放行零样本=才真撞 M1;根治(局部上下文生成候选)仍动 M1。**接受治标补丁 vs 上交架构层是
  用户工程决策,本站不替裁;triggered 留待穷尽证明**。
  **FLOOR-REPAIR 范围(实测定)**:layer4(poly_company_002 兑现链)+ layer6(补 map,逐题证四条件、禁洗分)
  + attribute(治标降门,带 M1 零位移保护,标注会复发);**串行,不合并 OVERMERGE**(再次确认上条串行裁定)。
  护栏 `m6b_floor_repair_scope_audit_check` 入 fast(6 check + 4 牙:verdict 三路由/layer6 gate/threshold
  tamper),`run_all --jobs 4` 32/32(457.5s,网 31→32)。证据:`specs/M6B_floor_repair_scope_audit_design.md`
  (交付记录)、`memory_store/m6b_floor_repair_scope_audit.json`、`logs/20260620.md`。
- **RUN-ALL-39 有效性审计:39 项逐条复核后全数达到各自申报作用,其中两项先补强再放行
  (2026-06-20)**。首轮全网虽 39/39 绿,但审计发现:① `doc_check` 未守 run_all 套件数量,
  CLAUDE/STATE 的旧 28/32/35 可误绿;② `m6b_30k_forensic_snapshot_check` 未走 production
  validator,manifest/hash/conservation/centroid 牙没有真正入网。现补 live 32/7/39 双文档锚 +
  stale-count 牙;快照 check 改以 tiny sealed fixture 走正式 validator并植入 file/row-count/vector/
  centroid/assignment/label 六坏路。validator 同步补 file set/size/hash/row-count、scene/constants、
  NPZ vector、cluster vector-sum/centroid、assignment component replay;正式 30k 封存件仍验证通过。
  `run_all` 另合并子进程 stderr,异常失败不再丢 traceback。最终
  `run_all --all --jobs 4` **39/39**(32 fast + 7 perf,696.1s)。7 项重 lane/纯逻辑套件只在其
  明示边界内有效,不得误读成已自动重放 30k/profile 或已切 WALL-1f 主链。证据:
  `specs/RUN_ALL_39_effectiveness_audit_design.md`、`logs/20260620.md`。
- **M6B-FLOOR-REPAIR-1 立"评测世界分层"统一判据 + attribute 受控涟漪实测通过 + 不转 store(2026-06-20;
  用户/ChatGPT 共定,Claude 实测)**。FLOOR-REPAIR 第一次动信号/评测侧,旧回归锚逐个报警暴露根源:评测层
  与信号常量被**三个语义不同的世界**耦合共用(受控 42 句 baseline / 30k 真实流 / 历史诊断快照),一动即互串。
  **裁定不重构**(为概念建造违宪法第 2 条,且 100k 仍被 store O(N²) 墙挡),只立轻统筹原则:**评测/锚必须
  标明所属世界,一个世界的修复不许污染另一个**。三块按此分层——layer6 cue **可 scoped**(评测侧
  `accept_context_cues` 默认关,只 30k floor/forensic/VERIFY 开;否则静默污染受控 5/10 baseline、ablation
  A/B/C、M3c"5→9"提升故事——floor 是下限抓不到涨,属洗绿极端形式);attribute 降门**不可 scoped**(信号侧
  全局);SCOPE-AUDIT redline **解耦保留历史锚 + live 守护移交新 check**(不退役、不偷改 0.2→0.1395,回归网
  只增不减)。**attribute 受控涟漪实测(补 SCOPE-AUDIT 真空)**:降门 0.2→0.1395 后受控 42 句 LOO/RESUB
  30/36 逐组逐位不变、0 翻转,M1 marker 14/14·strict 0/4·few_shot 4/4 零位移→按裁定规则 attribute 留 scope;
  机理=降门只动 (0.1395,0.2) 区间词,受控无词落区间、30k 红才被救。**裁定不转 store 线**:FLOOR-REPAIR
  收成诚实断点优先于留半开口 confound。证据:`specs/M6B_floor_repair_1_design.md` §2/§3.2/§5、本窗口受控
  涟漪实测。**待实现**:scoped layer6 + attribute 降门 + layer4 薄设计 + 锚迁移 + 新 check。

## 2026-06-21

- **M6B-FLOOR-REPAIR-1 机制落地:scoped 三块 + 锚迁移,fast 33 / full 40 全绿(2026-06-21;Claude 执行)**。
  按上条"评测世界分层"判据实现。**layer6**(评测侧):`eval_20_8d` `POLYSEMY_CONTEXT_CUE_MAP`(direction-strict
  `(role_type,source,target)` signature、与 head map 分离)+ `accept_context_cues=False` 两路;cue 默认关 →
  受控 LOO/RESUB 30/36 逐组逐位不变,cue 开才救三题 winner(汁水/果园/甜),防漏斗五条坏路全拒。**attribute**
  (信号侧):`role_rules` 词对门 0.2→0.1395 + 硬边界刻字;受控涟漪=0、M1 零位移;安全窗——红 0.1395 救 modifies、
  边缘 0.10 被 gate 挡(type_of)、零样本 0 挡。**锚迁移**:`declared_scene_redline` 解耦 live(历史锚 gate=0.2
  不随降门变、篡改历史声明被抓)、live 守护移交 `m6b_floor_repair_1_check`(不删牙、不偷改 0.2→0.1395,回归网
  只增不减)。**layer4 留缺口**(薄设计裁定):`diagnostic_projection` 绕过竞争从 assignment+eligible evidence
  (relevance 0.485)构造 winner 是 lab 函数,产品兑现要在本体 winner 生成链(M4b 召回闭环/readout)新增闭合
  路径=M4b 实质扩展、非小接线、最小改动面不清晰,按非必达降级。floor≥30 由 layer6(3)+attribute(红苹果)保证、
  不依赖 layer4。**文档漂移修**:profile_drift DRIFT 注释标降门后值。**套件数锚** 32/7/39→33/7/40。途中 selftest
  抓到自身设计漏洞(gate=0 测零样本因 `x>y` 双重保险失效、非 gate 挡,改边缘词 0.10 测纯 gate 边界)已修。
  **floor 端到端 + 四件事 → M6B-FLOOR-REPAIR-1-VERIFY 独立站(不自验自夸)**。`run_all --jobs 4` 33/33、
  `--all` 40/40。证据:`specs/M6B_floor_repair_1_design.md` 交付记录、`logs/20260621.md`。
- **M6B-FLOOR-REPAIR-1-VERIFY 完成:floor confound practically cleared(救题侧硬验 32/36),full-36 exact
  unverified;独立法医复核、只读、不重跑帧流(2026-06-21;Claude 执行,用户/ChatGPT 共定降档口径)**。artifact
  盘点确认 trace/breakdown 只封 9 failed(无 27 passing winners、全 36 不在任何工件),故 floor 声称**降档两层**:
  **① failed-set repair gain 硬验**——baseline sealed 27/36,policy 后 `certified_gain=5`(layer6 3 cue 翻 +
  attribute 2),`repaired_floor_under_non_regression=32/36`≥30 → confound 解除可继续观测;**② `full_36_exact_
  repaired_floor=unverified`**——27 pass winner 未封存、30k 重放禁,降门对 pass 项负涟漪无法复核(风险低:30k
  稀释让 score 降、受控 0 负翻、M1 零位移——低≠已证伪)。**法医不能"没看到伤口就说没伤"**。**关键实测纠正**:
  attribute 治标**只救 2/4**(attr_mod_001+perturb_red_apple 翻,**attr_mod_002/003 仍 fail**——词 30k score
  <0.1395 降门没够到),是治标**当下**复发活证据、非更大尺度才显。**B** 默认 cue 关受控 30/36·多义 5/10 锚不变
  + cue-on positive control 8/10(标 `not a capability score`、绝不进 STATE 能力表);**E** historical redline
  读 declared scene·live 动锚不动、live 守护属 `floor_repair_1_check`、三世界不混;**C/D** 引用在 FAST_CHECKS ∧
  全网非孤立。器官 A/B/E/CD + check 4 check/5 牙;`run_all` 33→34 fast、`--all` **41/41**。**follow-up(非本站)**:
  下一站起 floor artifact schema 存全 36 winners,免未来 VERIFY 被"只封失败项"卡住。证据:
  `specs/M6B_floor_repair_1_verify_design.md` 交付记录、`memory_store/m6b_floor_repair_1_verify.json`、
  `logs/20260621.md`。
- **M6B-CROSSDOMAIN-CORPUS-1 收官裁定:真实桥压已具备，OVERMERGE 可以另站开审；
  语料通过不等于 overmerge 定罪(2026-06-21)**。第一版只用真实来源原文：
  Leipzig `zho_news_2007-2009_1M`、`zho_wikipedia_2018_100K`，以及 Wikimedia API
  预注册查询取得的中文 Wikipedia 页面原文；不允许 LLM 造句、模板冲压、目标词定向改写。
  **规模裁定**:压力/波动/结构/力各分 physical/abstract 两个 lab verification bucket，
  每桶固定 100 条(75 learning + 25 held-out)，双侧 1:1；另加 400 条无目标 token 的真实背景句，
  总计 1200(1000 learning + 200 held-out)。该 100/桶口径满足原要求“最低 64、目标约 100”，
  不再为追求 125 learning 事后放宽义项定义。**隔离裁定**:learning/probe 只含
  `sentence_id/text/source_ref`；verification bucket、split、inclusion reason 只活在 lab ledger，
  是验证/追溯控制，不是系统预知语义。**采集裁定**:Leipzig source map 必须经 `inv_so.txt`
  解析，不得把 sentence_id 冒充 source_id；Wikipedia 用 jieba 0.42.1 `HMM=False` 通用切分，
  不加目标词专用词典；Wikimedia API 保存查询、page/revision、URL、许可与 receipt。
  **下一步边界**:`crossdomain_corpus_m6b_check` PASS 只解除“桥压不足”前置，不输出健康收敛/
  假收敛/发散/不可判定任何 verdict；四类判决及反事实定罪仍归
  `M6B-OVERMERGE-FALSIFICATION-1`。证据:`specs/M6B_crossdomain_corpus_1_design.md`、
  `corpus/crossdomain_m6b_1/{manifest,audit_summary,source_inventory,artifact_precheck}.json`。
- **OVERMERGE 大站拆为 PREFLIGHT→OBSERVATION→COUNTERFACTUAL；先申报、不立即实现
  observation/counterfactual(2026-06-21,用户裁定)**。原因不是流程美化，而是隔离观察与定罪：
  禁止先看到混簇后围绕它设计必然恢复的干预。`OVERMERGE-PREFLIGHT-0` 只验 CROSSDOMAIN 工件、
  冻结 tokenizer/provider/0.46/0.125、四 order runner、完整 36 题 floor 可重跑性与五类输出 schema；
  只输出 ready/blocked。`OBSERVATION-1` 跑四顺序 × 100/250/500/750/1000 里程碑，必须记录每点
  bucket exposure profile，只给嫌疑不干预。`COUNTERFACTUAL-1` 只对观察站封存嫌疑做 freeze
  absorption / temporary split / lineage isolation；只有 held-out probe 改善 ∧ 同义项跨领域控制不伤 ∧
  full-36 floor 不降，才可定罪。主 verdict 固定四类
  `healthy_convergence/false_convergence/divergent_expansion/inconclusive`；顺序敏感作为
  `order_sensitive` modifier，不升第五类。verification bucket 仍只是 lab 验证/追溯控制，混桶只构成
  嫌疑。证据:`specs/M6B_overmerge_preflight_0_design.md` 与路线总纲第 2 段。
- **M6B-OVERMERGE-PREFLIGHT-0 实现并 ready；三条边界升级为机器阻断
  (2026-06-21,用户裁定/Codex 执行)**。① `full_36_baseline` 身份固定为
  `scene_baseline_only`，只供后续同一现场的 floor 前后比较，`participates_in_overmerge_verdict=false`
  且 `capability_interpretation_forbidden=true`；逐题数值不得解释能力变化。② 冻结常量只读显式
  production authority `weilan.memory.type_clusters`：AST 要求每名恰一处定义，导入路径、`__all__`、
  源码值、运行时值与 declared expected 全同；缺名、多候选、来源不明或值漂移一律 blocked，
  禁止跨模块别名/近似名/按值猜测。③ 四 order smoke 各重放两次，落盘只准 path receipt；
  cluster/type/deposition 临时状态只活在已删除 throwaway namespace，且
  `observation_inputs=[]`。CROSSDOMAIN 工件、real provider、四 order、20 点 exposure matrix、
  两套完整 36 行 floor 档案和五类 schema contract 全通过；输出仅 `preflight_ready`，
  OBSERVATION/COUNTERFACTUAL 未运行。下一站只能开 `M6B-OVERMERGE-OBSERVATION-1`。
  证据:`weilan/lab/m6b_overmerge_preflight_0{,_check}.py`、
  `memory_store/m6b_overmerge_preflight_0/`（本地 gitignored 运行工件）。
- **PROJECT-CONTROL-1:新增当前行动路由指路牌 + 机器守卫(2026-06-21,用户裁定/Claude 执行)**。
  动机不是流程美化,而是机械漂移已咬人:多 agent 长路线下,本轮另一 agent 把审判链总站名
  `M6B-OVERMERGE-FALSIFICATION-1` 当成下一具体站名。新增根目录薄 JSON `PROJECT_CONTROL.json`
  (当前站/状态/上下站/受限名/入口检查)+ `weilan/lab/project_control_check.py`(入 FAST 层,
  快层 34→35 / 全网 41→42)。**经三轮 review 砍到 MVP**:5 项检查(well_formed / current 非空 /
  spec 路径安全且按状态强制工单 / entry-check 可定位 / STATE 锚一致);去掉复杂生命周期状态机、
  agent 行为(allowed/forbidden)列表、强制路由不变量——后两类机器无法真验,留着即空转、违宪法第 1 条。
  **两条实测现实锚**:① entry-check 用 `importlib.util.find_spec`(定位、不执行),故 preflight 这类
  执行时读 gitignored 工件的一次性闸可被验证而无须入网、不在 fresh clone 上误红;② 套件数取
  35/7/42 而非 36/7/43——preflight check 读 gitignored `memory_store/`,结构性不入回归网。
  **定位**:只装路由、不做第二真相源(数字归 STATE、裁决归 DECISIONS、设计归 specs);**不替代定期
  人工校准**——机械漂移归它,判断漂移(STATE 是否膨胀、文档职责是否失衡)仍归人。**日落条款**:
  连续两站发现维护成本 > 拦下的错误即删除或降级为纯人工指路牌。分支基点取当前 HEAD 而非 master
  (preflight check 尚未合 master,off-master 会令 entry-check find_spec 失配)。
  证据:`specs/PROJECT_CONTROL_1_design.md`、`PROJECT_CONTROL.json`、`weilan/lab/project_control_check.py`。
- **文档系统采用人工定期校准，不立 STATE-SLIM-1 工程站(2026-06-21,用户裁定/Codex 执行)**。
  STATE 膨胀属于判断漂移，不适合再造行数预算、段落上限或自动“瘦身站”；这些 proxy（代理指标）
  会把“各司其职”误化成格式合规。处理方式固定为人工复核职责后直接整理：STATE 只留当前可依赖事实、
  承重基线、开放缺口和证据入口；逐站过程退回 specs 交付记录、DECISIONS 与 logs。未实施的
  `STATE_SLIM_1_design.md` 删除，不进入路线、不进入回归网。PROJECT-CONTROL 只拦机械路由漂移，
  不替代这类人工校准。
- **M6B-OVERMERGE-OBSERVATION-1 已完成设计与实现，状态为 verification_pending；
  正式 Observation 未运行、无 verdict(2026-06-21,用户授权/Codex 执行)**。
  病理主边界冻结为 sense 而非 domain：同 surface 同簇 physical/abstract 各至少
  `MIN_SIDE=2` 才是 overmerge 嫌疑；oversplit 只看同 surface+sense+domain 的多簇 2+2。
  身份拆为 `cluster_tracking_key` 与 `snapshot_digest`；创建时首成员通过独立 origin registry
  固定。verification labels 只进 lab sidecar；probe 走只读 working-frame 路径，floor 走
  namespace 副本。fixture-based production validator check 入 FAST，正式四顺序 × 1000 长跑
  不入日常回归。当前没有 suspect queue，也不得开 COUNTERFACTUAL-1。
  证据:`specs/M6B_overmerge_observation_1_design.md`、
  `weilan/lab/m6b_overmerge_observation_1{,_check}.py`、`PROJECT_CONTROL.json`。
- **M6B-OVERMERGE-OBSERVATION-1 正式运行完成：三类嫌疑均出现，但不升级为最终 verdict
  (2026-06-21,Codex 执行)**。在干净提交 `9d0b93e` 上重建 PREFLIGHT 并通过专站检查；
  四 order × 1000 learning 正式运行约 2329.9s，production validator 验收
  80 growth / 4580 snapshots / 4000 probes / 144 floor rows。封存 137 suspects：
  19 overmerge、80 oversplit、38 order-sensitivity；顺序差异由 3 mixed-island presence、
  4 sense-island count、31 probe classification 构成。四 order scene floor 均 33/36，
  主 namespace 均未变化。**裁定边界不变**：这是嫌疑封存，不是
  `false_convergence` 或任何最终判决；`counterfactual_executed=false`、
  `final_verdict_emitted=false`。后续 COUNTERFACTUAL-1 只能消费已封存对象。
  证据：`memory_store/m6b_overmerge_observation_1/`、
  `specs/M6B_overmerge_observation_1_design.md`。

## 2026-06-22

- **OBSERVATION-1 sealed surface 勘误：证据连接可恢复，按 affected probe 回填并加机器守卫
  (2026-06-22,用户裁定/Codex 执行)**。38 条 order-sensitivity 中 31 条逐 probe 分类记录
  `surface=null`；每条均由唯一 `affected_probe_id` 在 `probe_confusion.jsonl` 中无歧义恢复
  （压力 12、力 8、波动 7、结构 4）。裁定为封存字段完整性缺陷，非证据丢失、非嫌疑变化。
  生成器改为 join 回填；validator 强制非空及 probe-surface 一致；正式工件显式回填 31 条，
  sealed 总数仍 137，所有分类与 suspect_id 不变。证据：
  `specs/M6B_overmerge_observation_1_design.md` 运行后勘误、
  `logs/20260622.md`。
- **选甲：开 `M6B-OVERMERGE-LABEL-AUDIT-0` 审卷资格站，COUNTERFACTUAL-1 暂缓
  (2026-06-22,用户裁定)**。本地全覆盖只读审计读取 `lab_ledger` 原文与 `matched=` 字段后确认，
  OBSERVATION-1 的 overmerge 嫌疑大面积来自关键词 sense 标签污染：19 个 overmerge 嫌疑清洗后
  预期仅 2 个 clean（`压力/b_then_a/online:压力:2`、`力/interleaved/online:力:0`），其余多为抽象
  语境被误标为 physical。200 条 held-out probe 同源，physical probe 亦存在污染，且两幸存面
  `压力`/`力` 的 probe 最脏；`波动` learning 侧真物理为 0、probe 侧含真物理，属训练/测试分布错位，
  标为 untriable。裁定：不拿脏卷子审系统；先开只读审卷站，不动系统、不重跑 observation、不改
  sealed suspects。本站按整句语义判 label clean/contaminated/uncertain 与 probe 充分性，输出
  COUNTERFACTUAL-1 admissibility rule。暂不走乙（修语料）或丙（结构内证定罪）：乙待本站证明 clean
  子集不足后再裁定；丙绕开 probe，可能重开“按标签拆完再宣布更好”的自证入口。证据：
  `specs/M6B_overmerge_label_audit_0_design.md`、`specs/M6B_overmerge_observation_1_design.md`。
- **LABEL-AUDIT-0 收口：verdict = `corpus_quality_failure` / `counterfactual_not_ready`；正式
  COUNTERFACTUAL-1 暂缓，下一步 `M6B-CROSSDOMAIN-CORPUS-2`（2026-06-22,用户裁定/Codex 全量审）**。
  Codex 全量审 1200 条 corpus + 38 条人工锚（零冲突）：clean 1021 / contaminated 169 /
  uncertain 10，背景 400/400 clean；污染集中 physical 桶。**纠正上条预判**：`波动` 非 `untriable`
  ——只看 overmerge 簇内 17 条得“波动真物理=0”是错的，全桶 physical clean=57，**无 surface
  untriable**。suspect 侧 19 overmerge → 2 triable（压力/力）/ 17 contaminated，与初判及人工锚一致。
  两套“足够”尺子分清：实验门槛 clean probe 两侧 ≥ MIN_SIDE=2（压力/力达标 → pilot 可行），
  正式语料规格每 sense clean ≥ 64（仅结构达标，压力29/波动57/力43 不足 → 正式判决不成立）。
  **裁定**：`counterfactual_formal_ready=false`、`pilot_possible=true`、`corpus_repair_required=true`；
  **不跑探索性 pilot**（避免把焦点拉回“能否判 append-only”，当前硬结论是“卷子不达标”）；先丙收口、
  再走甲。新站取名 `M6B-CROSSDOMAIN-CORPUS-2` 而非 repair：内容替换后旧 PREFLIGHT scene /
  OBSERVATION / sealed suspects 仅作诊断历史，新语料须重新冻结、重跑 Observation 才能承接正式判决；
  最小修料保留 1021 clean、按原 `(surface,sense,domain,split)` 槽位替换 179 条 physical 污染。
  `m6b_overmerge_label_audit_0_check` 入 FAST（快层 36→37 / 全网 43→44）。本站一句话结论：
  **不是 append-only 被定罪或洗清，而是当前语料不足以审它。** 证据：
  `specs/M6B_overmerge_label_audit_0_design.md` §9/§12、
  `corpus/crossdomain_m6b_1/quality_audit_1/M6B_crossdomain_corpus_quality_report.md`、
  `corpus/crossdomain_m6b_1/label_audit_0/label_audit_0_verdict.json`。
- **开 `M6B-CROSSDOMAIN-CORPUS-2`：整句核标重造干净语料（2026-06-22,用户裁定）**。考前申报落地
  `specs/M6B_crossdomain_corpus_2_design.md`；PROJECT_CONTROL 切到本站 `in_progress`。核心修正：
  sense/domain 由**整句语义**核标，`matched=关键词`降为纯检索线索、绝不作判据（CORPUS-1 污染病根）。
  口径：保留 1021 clean、按原 `(surface,sense,domain,split)` 槽位替换 179 条 physical 污染，结构/规模
  不变，隐喻/双义/截断进 uncertain 隔离不入桶。新增三道纪律：①双审第二判读者定为 **Codex 全量审**
  （补单审阅者弱点）；②artifact-first 逐槽位**供给预检**，不足不写语料、不 disguise；③新句与 1021
  交叉去重、同 source doc 不跨 learning/probe。**身份红线**：CORPUS-2 是新语料（新 manifest/scene），
  CORPUS-1 的 PREFLIGHT/OBSERVATION/137 suspects 仅作诊断历史，须 `M6B-OVERMERGE-PREFLIGHT-1`
  重新冻结、新 Observation 重新封存再 counterfactual。**供给阶梯裁定**：`压力:physical:engineering`
  需替换 62/68，若 precheck 卡住先加采 Wikipedia/Wikimedia 真实工程压力（种子:压力容器/液压/气压/
  油压/水压/管道压力/压力传感器/压力表/锅炉压力/储罐压力/泵站压力/流体压力，仍须整句核标），
  **不降线、不用新闻硬凑、不模板造句、不收比喻句**；加采仍不足才由项目方裁定是否并入更宽
  `physical_pressure` domain。证据：`specs/M6B_crossdomain_corpus_2_design.md`。
- **CORPUS-2 按“乙”合并窄 physical 子域（2026-06-22,用户裁定）**。precheck 域供给反实测：窄 physical
  子域在新闻源近零供给——`压力:engineering` 真物理 ~46/62、`波动:electrical_signal` ~3/35（重墙）、
  `波动:env` ~6/7（紧）；力/结构供给够。因 domain 在 overmerge 判决里**只是次级审计、非定罪主轴**
  （OBSERVATION §7.1：同 sense 跨 domain 混合不构成 overmerge 主嫌疑），合并窄域不削弱实验、只解供给墙。
  裁定：压力 physical 三子域 → `physical_pressure`；波动 physical 三子域 → `physical_fluctuation`；
  力/结构暂不合并；**domain 降为 lab-side `subdomain_hint`/provenance**，配额与通过线改按 **surface×sense**
  （clean ≥ 64，合并域内保 subdomain 与来源多样性）；**不优先外部加采**，合并后 precheck 仍不足再回报裁定；
  **绝不收“压力测试/施加压力/发力/周期性/金融波动”等比喻句入 physical**。证据：
  `specs/M6B_crossdomain_corpus_2_design.md` §3/§4/§7/§9。
- **CORPUS-2 按“甲”缩到 力 + 结构，压力 / 波动 deferred（2026-06-22,用户裁定）**。artifact-first
  precheck 实测：合并 physical 子域后仍解不了供给——**去重既有语料后 raw 仅余 NEW 真物理 压力 13 /
  波动 0**，物理上限 ~42 / ~57 < 64。新闻里 压力≈社会·心理、波动≈金融，真物理义枯竭、CORPUS-1 已挖走；
  “保留 1021、原源补 179”对 压力 / 波动 物理侧走不通。裁定：CORPUS-2 只覆盖 **力 + 结构**
  （replace 力 57 + 结构 8 = 65）；压力 / 波动 标 `source_supply_blocked` / `deferred`，不入本站语料，
  另立 source-balanced 新站（换物理义富集源或重选 surface）。**宁小不脏**：不外采、不降线、不收比喻句。
  precheck 在建任何假语料前就抓住这堵墙（机制起作用）。证据：
  `corpus/crossdomain_m6b_2/artifact_precheck.json`、`specs/M6B_crossdomain_corpus_2_design.md` §3/§13。
- **CORPUS-2 力 + 结构 provisional clean corpus 已建（2026-06-22,用户裁定 / Claude 执行）**。整句核标采集
  **65 条 NEW 真物理**（力 57 + 结构 8，65 个不同 source，带 source_ref / subdomain_hint / rationale）+
  kept 735 clean → corpus2：learning 700（300 target + 400 bg）/ probe 100 / 总 800，力 / 结构 各
  physical 75L25P、abstract 75L25P。builder `crossdomain_corpus_m6b_2.py` + check `..._check.py`
  （入 FAST 37→38 / 44→45，6 检查 + 6 变异）均通过：零标签泄露、75/25 槽位守恒、deferred（压力 / 波动）
  零进入、四顺序 id 一致、与全 CORPUS-1 交叉去重（换掉 1 条 CORPUS-1 已有的 L150820）。surface occurrence
  按 tokenizer 连续 token 复算（力→力；结构→结,构，匹配 CORPUS-1 口径，非单 token）。**状态铁律**：第二
  判读（Codex 全量）未完成，全 `second_review_pending` / `not_final_double_reviewed`，**不得称 final**。
  证据：`specs/M6B_crossdomain_corpus_2_design.md` §14、`corpus/crossdomain_m6b_2/`。
- **CORPUS-2 力 + 结构 final clean corpus（双审完成 → 站 completed，2026-06-22,Codex 第二判读）**。Codex
  两轮独立第二判读：round-1 65 NEW → 62 confirmed / 3 uncertain（91622 民科、116098/174740 推力×能力双义）+
  kept 抽样 50 → 46 clean / 4 反悔（公司名 / 民科 / 截断）= **7 条同槽替换**；Claude 采 7 条整句核标替换
  （全 力:physical，3 NEW 删、4 kept 入 builder `KEPT_DENYLIST`，加更强过滤躲公司名 / 双义 / 截断）；
  round-2 7 条全 confirmed。interrater 69 条全 `double_reviewed_passed`，manifest
  **`final_clean_corpus / final_double_reviewed_passed`**。check `interrater_status_consistent` 升级为
  **双向守卫**（provisional 不准称 final；final 须全过且 manifest 一致）。CORPUS-2 `completed`，下一站
  `M6B-OVERMERGE-PREFLIGHT-1` 在 corpus2 重新冻结现场。证据：
  `corpus/crossdomain_m6b_2/interrater_summary.json`、`specs/M6B_crossdomain_corpus_2_design.md` §14。
- **开 `M6B-OVERMERGE-PREFLIGHT-1`：在 CORPUS-2 final 上重新冻结，不继承旧 scene/suspects
  （2026-06-22，用户裁定/Codex 考前申报）**。本站唯一正式输入改为
  `corpus/crossdomain_m6b_2/`：力+结构 2 surface、700 learning / 100 probe、四个 surface×sense
  桶各 75L+25P、background 400；manifest 须为
  `final_clean_corpus / final_double_reviewed_passed`，69 条 interrater 须全
  `double_reviewed_passed`。压力/波动 deferred 不在场；domain 降为 lab-side
  `subdomain_hint`，不作配额、probe 主判定或 overmerge 定罪轴。旧 1000 帧里程碑不可伪复用，
  新 scene 固定五等分 `140/280/420/560/700`；下一观察站另建
  `M6B-OVERMERGE-OBSERVATION-2`，旧 PREFLIGHT-0 / OBSERVATION-1 / 137 suspects 仅诊断历史。
  PREFLIGHT-1 仍只输出 ready/blocked，复用有牙的 production constant/provider/smoke/full-36
  冻结机制，并新增 corpus finality、deferred exclusion、2-surface exposure、scene non-inheritance
  守卫。证据：`specs/M6B_overmerge_preflight_1_design.md`。
- **M6B-OVERMERGE-PREFLIGHT-1 实现并 ready，路由到 OBSERVATION-2
  （2026-06-22，Codex 执行）**。复用 PREFLIGHT-0 已验证的 production constants、real provider、
  四 order smoke 与 full-36 冻结机制；新写 CORPUS-2 final 冷读、69 条 interrater/7 替换回执、
  deferred 排除、700 帧五等分 exposure 与 2-surface schema 守卫。正式 scene fingerprint =
  `4157c8668a2b26af531d7f33e2637b652c9ba8c4242d6272ad09e82d305c6d2e`；20 行 exposure endpoint
  为 background 400 + 四个 surface×sense 桶各 75；full-36 controlled reference 30/36、
  scene baseline 33/36（只作同 scene 前后比较，禁止能力解释）。专站 check 复验 live provider/
  constants/corpus/artifact hashes，并拒绝旧 scene 继承、旧 1000 里程碑、subdomain 进入 probe 判定和
  domain-bearing oversplit 轴。本站未运行 Observation、未生成新嫌疑或 verdict；下一站
  `M6B-OVERMERGE-OBSERVATION-2 / ready_for_design`。证据：
  `weilan/lab/m6b_overmerge_preflight_1{,_check}.py`、
  `memory_store/m6b_overmerge_preflight_1/`、`specs/M6B_overmerge_preflight_1_design.md`。
  后续入口复核补强：exposure 前缀 hash 字段统一为 spec 的
  `consumed_sentence_ids_sha256`；专站 check 逐项重算 design/tokenizer/lexicon/scheduler/
  live-gate/scorer 源码 hash；scene mutation 从真实 `scene.json` 深拷贝后定点篡改并重算 fingerprint，
  确保杀死测试咬中目标守卫而非缺字段。
- **M6B-OVERMERGE-OBSERVATION-2 考前申报冻结（2026-06-22，用户授权，Codex 起草）**。
  新站只消费 CORPUS-2 / PREFLIGHT-1 新 scene：四 order 独立空状态消费 700 learning，
  里程碑 `140/280/420/560/700`，正式矩阵固定 40 growth / 2000 read-only probe /
  144 post-floor rows。病理主轴为 surface×sense，`MIN_SIDE=2`；overmerge 仍为同簇
  physical/abstract 各至少 2，oversplit 改为同 surface+sense 在至少两个簇中各有 2；
  `subdomain_hint` 只记录 island 组成，不触发、不豁免、不自动定罪。明确禁止旧
  `prefix_sentence_ids_sha256`、1000 endpoint、domain parser、PREFLIGHT-0 / OBSERVATION-1
  scene 与 137 suspects 进入新站。实现采用独立 runner/check，先 fixture/FAST，clean commit
  后重冻 PREFLIGHT-1，再运行正式四顺序；Observation 仍不执行反事实、不输出最终 verdict。
  权威工单：`specs/M6B_overmerge_observation_2_design.md`；PROJECT_CONTROL 切到 `in_progress`。
- **M6B-OVERMERGE-OBSERVATION-2 第一阶段实现完成，但正式观察未开跑（2026-06-22，Codex）**。
  新增独立 `m6b_overmerge_observation_2{,_check}.py`：正式入口当前只开放
  `--verify-preflight-only`，冷读 PREFLIGHT-1 六件工件并复用 live scene gate；production
  validator 冻结 700 endpoint、`consumed_sentence_ids_sha256`、system/lab label 隔离、
  probe state before/after、144 full-floor、sealed evidence 与 predecessor isolation。
  tiny fixture 走同一 validator，并以不同 subdomain 的两个结构 physical 岛证明 oversplit
  仍按 surface+sense 触发。七颗牙逐项杀死：旧 1000 milestone、旧 prefix hash、三段 domain
  parser、subdomain 豁免、probe 写状态、final verdict/action、读取 OBSERVATION-1 suspect。
  fixture check 入 FAST（39 fast / 7 perf / 46 full）。未实现四 order×700 runner，未生成正式
  suspects，未运行 Counterfactual，PROJECT_CONTROL 保持 `in_progress`。新增后快层
  `python -m weilan.lab.run_all --jobs 4` 39/39 PASS（718.1s）；perf 7 留到提交前全网。
- **M6B-OVERMERGE-OBSERVATION-2 被 target surface 可观察性挡停；裁定 CORPUS-2 文本丢空格分词为
  blocker，OBSERVATION-2 转 `blocked`（2026-06-22，用户裁决，读码定论）**。动工正式四 order×700
  runner 前只读核验发现：CORPUS-2 final 的 learning/probe `text` 全部**无空格**，而 tokenizer
  对无空格文本走 lexicon 贪心最大匹配、对含空格文本按空白预分词（`weilan/language_ingress/tokenizer.py`
  :38–85）；`结构`（及 物理/抽象/压力/波动）均**不在 lexicon `WORDS`**。⇒ `结构` 在 CORPUS-2 上碎成
  `结`/`构`，永不成为单 token；在线类型器按 token 字面量建簇（`weilan/runtime/scheduler.py`
  `_ingest_online`），故 **surface=结构 不成系统簇**，而 surface=`力`（单字）正常。对照：CORPUS-1 旧料
  **全空格分词**，故 OBSERVATION-1 当时 结构/压力/波动 能成簇；CORPUS-2 重建时丢了空格分词（同句 id
  `…0000350`：C1 有空格、C2 无），属 builder 回归。裁决：结构 目标轴在当前 CORPUS-2 **不可观察**，
  OBSERVATION-2 暂停——此为 surface 可观察性失败，**非过合并证据**。修复属 CORPUS-2（按 CORPUS-1 同法
  重做空格分词）+ 重冻 PREFLIGHT-1，另行开站；本站不改 corpus/tokenizer/scheduler。结论以读码为准，
  曾建的临时 tokenization-audit 站（spec/runner/check/report）按用户指示撤除、不入网。证据：
  `weilan/language_ingress/tokenizer.py`、`weilan/language_ingress/lexicon_zh.py`（`WORDS`）、
  `weilan/runtime/scheduler.py`、`corpus/crossdomain_m6b_2/learning_corpus.json`（无空格）、
  `corpus/crossdomain_m6b_1/learning_corpus.json`（空格）。

## 2026-06-23

- **OVERMERGE 目标 surface 由 力/结构 改为 力/流；jieba-repair（route A）枪毙，采纳 surface-swap；
  开 `M6B-CROSSDOMAIN-CORPUS-3`（2026-06-23，用户裁决）**。route A 证伪：仓库 jieba（HMM=False）
  把 `力` 溶进复合词（CORPUS-2 力 句 physical 仅 18/75、abstract 14/75 独立为 token，其余化进
  用力/动力/执行力/领导力，且复合词分义项→把同形词拆成不同词）；CORPUS-1 力 可观察靠的是
  **Leipzig 源预切**（`source_presegmented`），row_audit 里 力 独立 143/143，可仓库 jieba 重切只剩
  40/143、103 条不符——非 jieba 可复现。深层裁决：`力`（黏着单字语素）与 `结构`（自由词）不是一类，
  **无 label-clean 可复现分词器能同时把两者当干净同形 surface**（char 级 力✓结构✗；jieba 力✗结构~✓）。
- **采纳：保 char 级生文本 + 力，退役 结构，换单字同形词 `流`**。只读供给预检（token 级、去重）：
  `场` 不过（physical 245 raw 几乎全是 磁场=气场比喻 / 风电场 / 场强误匹配，波动型枯竭）；
  `流` 通过（physical 840、abstract 9347 干净候选，抽检约 80% 真物理）。`根` 弱（physical 325、
  abstract 被 根本/根据 语法化主导）。
- 开 `M6B-CROSSDOMAIN-CORPUS-3`：力 + background 沿用 CORPUS-2（id/text/checksum 不变）、结构 退役、
  流 整句核标 + Codex 双审 75L+25P/义；新增**可观察性守卫**（力 与 流 char 级都须成系统簇，正是
  PREFLIGHT-1 漏掉的那道缝）。本轮只落 spec + 路由 + 自动化骨架：流 候选抽取器（去重后 physical 821 /
  abstract 9336）、builder/check 骨架（未入 FAST，counts 维持 39/7/46，build 在核标输入缺失时明确
  blocked）。核标 / Codex 双审 / 升 final / 重冻 PREFLIGHT-1 留后续。OBSERVATION-2 维持 blocked。
  证据：`specs/M6B_crossdomain_corpus_3_design.md`、`weilan/lab/crossdomain_corpus_m6b_3.py`、
  `weilan/lab/crossdomain_corpus_m6b_3_check.py`、`corpus/crossdomain_m6b_3/liu_candidate_pool.json`、
  `corpus/crossdomain_m6b_1/config.json`（sources：zho_news `source_presegmented`）。
- **M6B-CROSSDOMAIN-CORPUS-3 收口 final（2026-06-23，用户授权 Codex 实现 / Claude round-2）**。
  `流` 第一遍整句核标 280 条（116 physical / 116 abstract / 48 reject）；Codex 全量第二判读
  272 一致 / 8 冲突。冲突句不迁就、不改判，全部移除并同槽替换（1 abstract + 7 physical），
  Claude 对替换句 round-2 8/8 `double_reviewed_passed`。正式 builder 装配 CORPUS-2 原样
  `力` 200 + background 400 与新 `流` 200，产出 learning 700 / probe 100 / 总 800；
  `结构` 退役、`压力`/`波动` deferred，manifest=`final_clean_corpus /
  final_double_reviewed_passed`。`interrater_audit.jsonl` 为当前有效 280 条全通过回执，8 条带
  `replaces`；原冲突另留在 first-review/replacement-map 证据，不伪装成一致。正式专站 check 全绿：
  槽位、public label isolation、id/text dedup、四 order、CORPUS-2 carry identity、新 `流` 与
  CORPUS-1/2 交叉去重、finality、mutation teeth 全过；新增空 namespace 真实 ingest 守卫以当前
  tokenizer/provider/online former 证成 `力`/`流` 均形成系统簇，补上 PREFLIGHT-1 原漏牙。
  本站 `completed`，未入 FAST（39/7/46 不变）；下一站必须以 CORPUS-3 重冻 PREFLIGHT-1，旧
  力/结构 scene `4157c8…` 不得沿用，OBSERVATION-2 仍未运行。
- **PREFLIGHT-1 已在 CORPUS-3 力/流现场重冻并 ready（2026-06-23，用户授权 Codex）**。
  先修正 CORPUS-3 spec 残留矛盾：通过线改为“builder + 专站 check 通过（不入 FAST）”，与
  §10 和 `run_all.py` 一致，回归计数仍 39/7/46。PREFLIGHT-1 的 corpus identity、formal hashes、
  target buckets、interrater 门从 CORPUS-2/力+结构/69/7 全部迁移为
  CORPUS-3/力+流/280/8；exposure endpoint 为 background 400 + 力/流四桶各 75。新增 scene 级
  surface-observability receipt：fresh namespace 各取 4 条 learning，使用当前
  tokenizer/provider/online former 实际 ingest，`力`/`流` 均形成系统簇、`结构` 零出现。
  preflight run + check、OBSERVATION-2 phase-1 fixture、CORPUS-3 专站 check 全绿。
  **封存边界**：`memory_store/` scene 与 fingerprint 是按 clean HEAD 生成的运行时回执，gitignored，
  不进入 master、也不在 tracked 文档中充当永久权威。master 只封存 final corpus、spec、代码与
  gate 规则。OBSERVATION-2 正式长跑仍未运行；开跑前必须在当时的 clean HEAD 重新生成 scene，
  并要求 `scene.environment.git_commit == HEAD`、`dirty_paths=[]` 后才可使用。
- **M6B-OVERMERGE-OBSERVATION-2 正式完成（2026-06-23，Codex 执行）**。在
  `ac559c6` clean HEAD 重冻 PREFLIGHT-1 后运行四 order × 700 帧 observation，正式 summary 为
  `observation_complete`，scene fingerprint =
  `787813b1aca515205cee5ca0a86bd92a1996ebdb6b054b5479ecd9af1fb7f072`。
  `formal_observation_executed=true`；`counterfactual_executed=false`；
  `final_verdict_emitted=false`；`suspect_overmerge=0`。production artifact validator 复验通过：
  4 orders / 5 milestones / 40 growth rows / 3828 cluster snapshot rows / 2000 read-only probe rows /
  144 post-floor rows / 23 sealed suspects。观察到的 suspicion 为
  `suspect_order_sensitivity` 与 `suspect_oversplit`；未输出最终 overmerge verdict。
- **OBSERVATION-2 封存 23 条 suspects，作为 COUNTERFACTUAL-1 唯一输入案卷**。`sealed_suspects.jsonl`
  独立成件，23 条中 `suspect_oversplit=16`、`suspect_order_sensitivity=7`；按 surface 分布为
  力：8 oversplit + 1 order-sensitivity；流：8 oversplit + 6 order-sensitivity。正式证物路径与
  SHA-256：
  `memory_store/m6b_overmerge_observation_2/observation_summary.json`
  `89b1b30b184c311a82b8dd48e954196f5a57cfbaebaca5b570713e239a3ec852`；
  `memory_store/m6b_overmerge_observation_2/order_sensitivity.json`
  `90a9864ddc5af4bf1868178a7a59effe6200c4ec42f040957567316f03d9e7cb`；
  `memory_store/m6b_overmerge_observation_2/sealed_suspects.jsonl`
  `14db4e369b6b4a00cedff74a6cd6711ddaf5e6d9485bcb534b8badc22da94ba5`。
  下一站路由为 `M6B-OVERMERGE-COUNTERFACTUAL-1`；不得消费 PREFLIGHT-0、OBSERVATION-1 的
  137 suspects，亦不得消费首次 blocked scene。
- **首次 blocked cross-surface label 现场定性为非权威诊断现场**。第一次正式长跑在 production validator
  处因“member surface moved”挡停，根因是 CORPUS-3 有句子同时含 `力` 与 `流`，ledger label 只适用于
  主 target surface；系统则会摄入同句里的另一个 surface occurrence。旧 validator 把 incidental
  cross-surface occurrence 错当标签冲突。该输出已归档为
  `memory_store/m6b_overmerge_observation_2_blocked_20260623_member_surface`，只作 blocker 诊断，不作正式
  observation 证物。`ac559c6` 修正 `label_applicable_to_surface` 与
  `incidental_cross_surface_occurrence`：sense counts 只统计适用于当前 surface 的 ledger label，
  旁路 surface occurrence 只作为 trace 记录；随后 clean HEAD 重冻 PREFLIGHT-1 并重跑 OBSERVATION-2 成功。

## 2026-06-24

- **OBSERVATION-2 复核裁定：结果可靠，封一条 `detect_oversplit` 潜伏缺陷，推迟修复并入下次重跑
  （2026-06-24，独立复核）**。不借 runner 函数、按 spec 定义从原始工件独立重算并逐项对账 Codex 封存：
  overmerge 过滤/不过滤两路均 0、oversplit 两路均 16、四 order 真独立空起且消费同一 700 集合（endpoint
  exposure_profile 与 target id 集合四 order 全等）、probe 2000 行零状态变动、floor 144 行主态未变——
  头条数字独立复算成立，**观测结果可靠**。复核同时发现：`detect_oversplit`
  （`weilan/lab/m6b_overmerge_observation_2.py:277`）未按 `label_applicable_to_surface` 过滤，与 spec §7.3
  及同模块 `sense_counts`（`:233`，喂 overmerge / island_counts / probe）口径不一致——跨表层旁路成员的
  sense 会被误计入另一表层 oversplit 桶。本次现场 68 个旁路成员未在任何错误表层凑出新 ≥2 岛，故过滤/
  不过滤 oversplit 同为 16、嫌疑集合与裁决不受影响，缺陷**潜伏**；validator 与 runner 同源共用
  `detect_oversplit`，结构上抓不到此偏差，须独立重算方暴露。**裁定**：不为潜伏缺陷单独触发 §4 重冻+重跑
  （runner 一改即须重新生成 PREFLIGHT-1、从空重跑，对不改变本次结论的缺陷不划算）；已记入 spec §18 未决
  问题，待下次本就强制重跑的时机（oversplit 归因探针 / CORPUS 分词）一并给 `detect_oversplit` 补 label
  过滤。证据：本条复核重算与 `specs/M6B_overmerge_observation_2_design.md` §7.3 / §18。
- **M6B-OVERSPLIT-ATTRIBUTION-0 完成：oversplit 归因 = `symbolic_is_sense_wall`（2026-06-24，只读探针）**。
  在 OBSERVATION-2 同一冻结现场（scene `787813b1...`）只读重放在线类型形成，只改三旋钮
  `(W_EMBEDDING, W_SYMBOLIC, threshold)`、不改任何器官、不重跑 OBSERVATION-2、不触发 §4 重冻；lab 侧
  `ReplayFormer` 子类把 blend 权重做成实例属性，器官全局常量未动；capture-once（每 order 捕获一次
  occurrence 流再裸跑各臂）+ 按 order 断点续跑（关机中断后从 checkpoint 续完）。fidelity gate 通过：
  baseline（0.7/0.3）逐位复现 OBSERVATION-2 已登记摘要（`oversplit_like_total=16`、`mixed_island_total=0`），
  crossref 对上本地 sealed 16 oversplit + 7 order-sensitivity。**裁决证据**：归一 sweep（symbolic
  0.3/0.2/0.1/0、embedding=1−symbolic、阈值 0.46 不动）下 `singleton_rate_mean` 单调
  0.904→0.820→0.726→0.690、簇总 1222→997→794→632（碎片确随 symbolic 下降而消解），**但 mixed island
  单调升 0→2→2→5**——symbolic 项是当前“防混义的墙”，oversplit 与 overmerge 是同一旋钮两端，sweep 全程
  无单一权重兼得“同义聚得起”与“异义不混”；sense-wall 主在 力（renorm 下 力 mixed 4 / 流 1，流两义嵌入
  本可分）。对照臂 `0.7/0.0`（未归一）反而最碎（singleton 0.936 > baseline 0.904），证明“只置
  `W_SYMBOLIC=0` 不归一”= `cosine≥0.657` 抬门槛的错误实验，已被第三臂钉死。**本站只标
  `strongest_attribution_hint=symbolic_is_sense_wall`，不裁决、不建 merge/collapse、不进 COUNTERFACTUAL
  verdict**；A/B/C/D 由下一站设计裁定。证据指向下一站宜为“聚而不混”二层反事实（C：同义强聚 + 异义硬隔），
  而非简单重校准（A/B）或旧 overmerge 解焊动作集。实现
  `weilan/lab/m6b_oversplit_attribution_0.py`（+`_check` 入 FAST，回归网 40/7/47）；设计与交付见
  `specs/M6B_oversplit_attribution_0_design.md`；报告 `attribution_report.json` SHA-256
  `23a063fc3b2e12f2bf10f5353bc18364ea5d48e2f6e9d2250acb53f1b3ed6d43`（gitignored 运行物，可重放重建）。

## 2026-06-25

- **M6B-OVERMERGE 伞改名 M6B-SENSE-WALL；新增 M6B-SENSE-WALL-REACHABILITY-1 可达性反事实（2026-06-25）**。
  ATTRIBUTION 证明 oversplit 与 overmerge 是同一 symbolic 旋钮两端、无单一标量权重兼得"同义聚/异义不混"后，
  主线问题从"append-only 要不要 collapse"改写为"有没有可达的 label-free 分义信号能聚而不混"。伞改名
  `M6B-SENSE-WALL`，旧 `M6B-OVERMERGE-COUNTERFACTUAL-1`（overmerge 解焊框架）superseded；详 ROADMAP。
  REACHABILITY-1 设计要点（spec `specs/M6B_sense_wall_reachability_1_design.md`）：只读、不建器官、零标签泄露
  （特征层 / 选择层 / 阈值层；含 ChatGPT 复核所指 multiplicity 红线——禁多候选按 label-score 挑赢家）、
  预注册单一 primary `label_free_recurrence_neighborhood`（`PrimarySignalProfile` 固定 feature 契约）、
  leave-one-order-out 四折留出、cluster/family 双层指标、四出口（A found / B needs_guard /
  C signal_insufficient / D inconclusive），order-invariance 为 found 必要条件。
- **REACHABILITY-1 完成：exit C = `signal_insufficient_under_preregistered_primary_heldout`（2026-06-25）**。
  在 OBSERVATION-2 冻结现场（scene `787813b1...`）重放 baseline 簇，用预注册 label-free recurrence-neighborhood
  信号 + `mutual_nearest(k=1)+development_median_gate` 无标签门做四折"聚而不混"。**裁决证据**：四折全
  `cluster_oversplit_like 4 → family 4`（同义岛未聚）、`mixed 0 → 1`（merge 跨义项），order 完全一致 →
  `folds_clean=0 / folds_aggregated=0 / folds_with_new_mixed=4`。即首个预注册 label-free 信号**不足以**聚而
  不混。出口 C = `append_only_not_convicted` + `counterfactual_not_ready` + `upstream_representation_debt_opened`：
  **不给 append-only 定罪**（未审其不回头重估 / 无 family 层等别的缺陷），问题移交上游感觉器官（当前嵌入 +
  char 上下文分不开 力 的两义）。本站只标出口、不建器官、不裁路线。**运行整流**：首跑因跨-order 边匹配实现
  缺陷（`_profile_identity` 含 order-specific source 签名、跨 order 不可传递 → 边交集恒空 → 0 family 规则）
  产出"伪 C"；盯 `rule_edges=0` 红旗、用 checkpoint profile 诊断定位、改为 development-median 相似度门（dev
  派生、held-out 应用、label-free、不调阈值，合 §6 本意）重跑得真 C；spec §5 注修订。实现
  `weilan/lab/m6b_sense_wall_reachability_1.py`（+`_check` 入 FAST，回归网 41/7/48）；报告
  `reachability_report.json` SHA-256 `6eaf6d8d40b11978e0e8bf497235f5625efb1aa0e993bc6b36c3a7019924e84a`
  （gitignored，可重放重建）。下一步开放（项目方裁）：上游表示升级，或把 exploratory 信号预注册为新 primary
  复验（§3.2 红线下不挑赢家）；`next_station` 暂空。
- **REACHABILITY-2 完成：exit C（clean，cache 缺陷已修），M6B-SENSE-WALL 线终结（2026-06-25）**。第二个、且按
  §9 最后一个预注册 primary `label_free_structural_role_distribution`（`PrimarySignalProfileV2`：role_rules 真
  句法角色 + distribution_profile 生态位 + 谓词-论元关系；字段级 diff 见 spec §3，理论非 label-score 预注册见
  §4；profiles 由冻结全 700 句无监督 build，因四 order 同句集故 == 每折 dev-only，已披露）。四折全
  `cluster_oversplit_like 4 → family 4`（同义岛未聚）、`mixed 0 → 0`、`folds_clean=0`，order 一致 → exit C。
  **运行整流（reviewer/ChatGPT 复核捕获）**：runner 初版 `role_cache` 仅按 `sentence_index` 缓存，但
  `_role_features` 是 surface-specific——同句含 力/流 时复用错 surface 的角色，污染结构信号并伪造 `mixed 0→1`；
  已修 key 为 `(sentence_index, surface)` + 加 `cross_surface_cache_isolation` 牙，受污染 exit + checkpoint 作废，
  clean 重跑得 `mixed 0→0` 的真 C（verdict 不因 bug 改变，但 mixed 计数由污染伪造）。**关键 caveat（钉子2 top
  predicate-argument 审计揭出）**：结构信号在 char 级 CORPUS-3 上退化为噪声——top 关系绝大多数指向标点/单字
  碎片（`modifies/type_of -> ，/通/和/量/程/控`），真句法角色只稀疏成形。**裁定**：exit C = `append_only_not_convicted`
  + `counterfactual_not_ready` + `upstream_representation_debt_opened`；含义为**两个预注册 primary 都不足**（R1
  嵌入混义 + R2 结构信号被 char 级分词喂废），**上游表示债坐实并锁定到 char 级分词**，**非给 append-only 定罪、
  非"结构原理上不行"**。按 §9 终止规则，R2 是最后一发，**M6B-SENSE-WALL 线就此终结，不开 R3/R4**。实现
  `weilan/lab/m6b_sense_wall_reachability_2.py`（+`_check` 9 牙入 FAST，回归网 42/7/49）；报告 SHA-256
  `a5d49080f1df24c162983cd4494799b63b6350384576d735b5a09962bbeb9f55`（gitignored，可重放重建）。下一步开放
  （项目方裁，已不属 SENSE-WALL）：上游分词/分段升级（修了既让结构信号变真、也能重做干净 OBSERVATION），或回
  M6b 尺度大目标；`next_station` 暂空。

## 2026-06-26

- **M6B-SENSE-WALL 线正式终结：主病灶=upstream unit debt（绑定语素×字级追踪单元放大的假硬墙）；转向回 M6b
  10⁶ 死刑线（2026-06-26，只读审计后裁定）**。R2 落定后做了一轮**只读现场审计**（不改代码、不开站），证据链：
  ① top30 谓词-论元关系 93% 单字碎片 / 7% 标点 / **0% 词级**；② 力/流 per-surface 真句法角色（agent+patient）
  ≈2%、modifies/type_of≈93%、词级 target 0–1%；③ 12 句追踪显示 力/流 多为复合词第二字（推**力**/执行**力**/
  河**流**/主**流**），被字级 tokenizer 劈成裸字；④ tokenizer 本身尊重空格（喂分段就吐词级 token），瓶颈是
  **语料未分词 + 单元选择**，非 tokenizer 坏；⑤ jieba 对照：力/流 **100% 被复合词吞**（绑定语素，从不独立成词）；
  ⑥ 分段后 role_rules 真角色（agent_of/patient_of）涌现、trivial 锐减。**裁定（措辞克制）**：当前这次 sense-wall
  **很大部分是错误追踪单元放大出来的实验性硬墙，不是微澜必然跨不过的本体墙**；力 或仍有真多义，但本案卷的墙主要由
  "拿绑定语素当字级单元"撑起。**append-only 仍未定罪，结构原理未证伪**，问题在上游单元/表示。**处方**：下游默认
  尊重语料原生单位、**词级优先**，raw-char 仅作已知退化基线。**UNIT-AUDIT 窄站不开**（机制已审实，再开=仪式化补证
  且仍围着 力/流 打转）；结论直接以本条裁决收口。**WIR 分层 carrier 记 ROADMAP build-later**：词级 occurrence
  （推力/执行力/影响力）先竞争沉淀，再经 `contains_morpheme` 关系连到 `力_as_morpheme` 语素级 carrier——语素受益
  于词级历史、不直接抢主结构。**转向**：回 M6b 预注册死刑线（10⁶ 高频层结构数斜率是否衰减），先 `M6B-PERF-STABLE-BASE-1`
  （纯语义无关性能地基 + 等价门，详其 spec），再规模粗语义（死刑线硬锚 + 粗分类打赢 frequency/random null + 词级
  单元默认，不做氛围地图）。证据：本条只读审计、`specs/M6B_sense_wall_reachability_2_design.md`、ROADMAP M6b 段。
- **M6B-PERF-STABLE-BASE-1 完成（2026-06-26，语义无关地基站）**。本站只落三件地基：
  ① `corpus_adapter` 只读 staging，仅产 manifest / inventory / sample preview，静态与运行时牙均禁止
  scheduler / working-frame / online_type 入口；② residual profile 输出 `storage_cost / compute_cost /
  structure_growth / mixed` 可审计归因表，只给 qualitative verdict，不伪精确百分比，且明确
  `structure_growth_not_optimized_here`；③ 长跑 checkpoint/resume/manifest helpers 以 identity、payload hash、
  checkpoint checksum、manifest hash fail-closed。按用户补充修订，回归网计数不再把 42/7/49 写成永久事实；
  新增 check 单独通过并入 FAST，当前动态计数 43/7/50。本站不改 tokenizer / role_rules / semantic scoring /
  family / collapse / online_type，不解 M6b 死刑线。证据：`weilan/language_ingress/corpus_adapter.py`、
  `weilan/lab/m6b_perf_stable_base_1.py`、`weilan/lab/m6b_perf_stable_base_1_check.py`、
  `specs/M6B_perf_stable_base_1_design.md`。
- **M6B-PERF-STABLE-BASE-1 follow-up 范围更正（2026-06-26，独立核查后降调）**。上条完成裁决中的
  profile 口径必须降调：本站完成的是语义无关地基工具，不是残余 `N^1.5` 规模归因结论。`profile_residual_cost`
  只是 single-N cProfile harness，且当前分类器覆盖太窄，实跑多数成本落入 `mixed`，归因结果
  **uninformative**；不得把 60-frame / single-N profile 报告作为死刑线前 attribution 依据，也不得暗示
  storage_cost 与 structure_growth 已在规模上分开。已要求报告自标注 `single_n_harness=true`、
  `n_scaling_attribution_done=false`、`attribution_informative=false` 与
  `no_claim_storage_structure_separated_at_scale=true`。下一站若要正式测 N-scaling，必须至少多 N 阶梯，并把
  structure_growth 保持为 M6b 死刑线信号，不得在 PERF 里抹掉；同时 scale-station profile 的前置条件是拓宽
  `classify_profile_row`，否则多 N 仍会继承 `mixed` 空表。`PROJECT_CONTROL.expected_spec` 回退到本站 spec；
  不在本 follow-up 创建下一站 spec。证据：本条 follow-up 修订、`weilan/lab/m6b_perf_stable_base_1.py`、
  `weilan/lab/m6b_perf_stable_base_1_check.py`、`specs/M6B_perf_stable_base_1_design.md`。
- **M6B-PERF-STABLE-BASE-1 follow-up 验证收口（2026-06-26）**。范围更正后，本站 check、doc/project control、
  py_compile 与 full gate 均通过；`python -m weilan.lab.run_all --all --jobs 4` 为 50/50（43 fast + 7 perf，
  605.9s）。此验证只证明范围降调、adapter/robustness/single-N harness 边界与既有回归网等价成立；仍不构成
  残余 `N^1.5` scaling attribution 结论。
- **scale-first 规划暂停，转 M6B-SENSE-COLLAPSE-PILOT-1（2026-06-26，用户裁定后转向；大胆假设·小心求证）**。
  birth-rate/规模死刑线 pilot（`specs/M6B_scale_deathline_pilot_1_design.md`，design_draft，从未冻结为
  authoritative station）暂停/废止：它跑在 append-only `OnlineTypeFormer` 上，而 append-only 缺守恒竞争与崩溃，
  既渲染不出“达峰-坍缩”（证实）、也给不出干净线性增长（证伪）——结构数线性增长本就是理论对“数目轴”的预言；故
  birth-rate-on-append-only 对“竞争-崩溃产生语义”赌注**不可判**。其语料/checkpoint/provider 工程件留存复用。
  **代码现状裁定（独立核查 `weilan/kernel/`，并以 `step0_audit` 在活体 kernel 复核）**：守恒竞争-崩溃-重组环
  **已建**——`ExistenceBudget` 守恒 q、`run_kernel_cycle_contract` 读 `CollapseGateDecision`、
  `apply_kernel_collapse_regroup_path` 应用分裂并**强制** `q_conserved / max_q_reduced /
  effective_count_not_decreased / entropy_not_decreased` + trace 弱保留（`direct_holder_allowed=False`），违则 raise。
  但 `online_type`（scaling 义项路径）与 `type_carrier`（内容分裂，`weilan/language_ingress/type_carrier.py`，本机存在、
  `step0_audit baseline_b_mode=reuse_type_carrier` 确认）均不接它。故 ROADMAP “collapse 仅由 M6b 反事实证据授权”的
  死锁化解：**缺口是接线，不是建造**。**转向**：把义项投影为 q 承载 Carrier、occurrence-match 作 `CompetitionOperator`
  support、调既有 kernel collapse 路径并补“内容相干 post-bind”，在小语料 + 已知多义 surface 上测 J1 不回弹存活 /
  J2 自读出自稳（事件归因、id 不变）/ J3 退化双 null（须严格优于 append-only 与 symbolic split 两基线）。**pilot，
  不出 terminal 理论裁决；零 kernel 改动；单 surface 竞技场；MDL / 跨 surface λ / 规模后移。M6b 死刑线措辞不变
  （不搬门柱），仅修订其操作化：机制先于规模，规模由信号挣得。** 已落 scaffold 增量（step0_audit + 守恒竞争写回 +
  kernel-routed 崩溃调用）与杀死测试，`python -m weilan.lab.m6b_sense_collapse_pilot_1_check` 单独通过；J1/J2/J3 判据、
  两基线、入 run_all 与 `PROJECT_CONTROL` 路由属后续增量，本条不冒充已完成。证据：
  `specs/M6B_sense_collapse_pilot_1_design.md`、`weilan/lab/m6b_sense_collapse_pilot_1{,_check}.py`、
  `weilan/kernel/{existence,cycle,collapse_regroup_path,operators,carrier,dynamics,guards,regroup}.py`。

## 2026-06-27

- **M6B-SENSE-COLLAPSE-PILOT-1 收口为探索性增量（未入回归网）+ 靶心校准（用户裁定）**。J1 证 collapse 非空且可
  选择性（separable 触发 + survives，homogeneous 不触发）；**J3(i) controlled-vector deflation 双 null：full（kernel
  守恒竞争+崩溃）未胜 append-only**——separable tie（1.0/1.0），diffuse confound append-only 胜（full 0.875 /
  append-only 1.0），`verdict=deflation_leaning_or_tie`。病灶 = 一次性 2-means post-bind 对歧义成员种子错误、自由竞争
  锁死（理论预警的 regroup 划分 DOF 软肋）。**靶心校准裁定**：单 surface 上 Σq=1 只是归一化、无影子价 λ、无跨域挤压，
  **结构上测不到微澜真正盈余（全局受限生成 = 跨 surface 共享预算自适应粒度）**；故 J3(i) 的 amber **不证伪理论**，只砍掉
  “单 surface collapse + 2-means 自然胜 append-only”这个弱幻想。**治理**：不扩本站（其预注册 = 单 surface pilot，纪律
  不容污染），按用户裁定**封存 amber、另开预检站**。本站 code + check（8 齿 standalone 通过）保留为 lab 工件、**不入
  run_all、不改主链、不出 terminal / 全局路线裁决**。证据：`specs/M6B_sense_collapse_pilot_1_design.md`（§5 J3 + 交付记录）、
  `weilan/lab/m6b_sense_collapse_pilot_1{,_check}.py`。
- **路由：开 M6B-CROSS-SURFACE-BUDGET-PRECHECK-0（便宜前置）**。只用真 provider 预检一小组词级、多义、粒度异质
  surface：(a) 每义嵌入可分性；(b) **是否存在“无单一全局阈值能分干净所有”的粒度困境**（B 的必要前提）。退出码：
  `representation_debt`（某义分不开，停）/ `no_granularity_dilemma`（单一 T 通吃，语料太易，B 无判别力）/
  `dilemma_present_authorize_pilot`（每义可分且无单一全局 T → 授权建 PILOT）。**不建 arena、不调 kernel、不出机制裁决。**
  通过后才开 `M6B-CROSS-SURFACE-BUDGET-PILOT-1`（全局预算 arena + 影子价 λ + 耦合探针：注入高结构 surface 看无关低
  回报 surface 是否被挤压粗化 = 守恒是否全局真实）。`PROJECT_CONTROL` current 转 PRECHECK-0（ready_for_design）。
  证据：`specs/M6B_cross_surface_budget_precheck_0_design.md`。
- **PRECHECK-0 v0 实跑 verdict = representation_debt（2026-06-27）**。72 条 synthetic_natural_fixture（6 surface × 2 义
  × 6 句：苹果/小米/资本/市场/流/bank）+ 真 MiniLM provider + 边界尺（q10 within / q90 cross）：仅 苹果（0.429/0.402）、
  bank（0.190/0.135）边界可分；小米（0.279/0.298）、资本（0.295/0.493）、市场（0.144/0.363）、流（0.147/0.214）边界
  交错（4/6 失败）。**边界尺关键作用**：小米（mean 0.403/0.170）、资本（0.471/0.364）均值可分但 q10/q90 交错，均值尺会
  误放行——证明门卫该用边界尺（用户冻结前裁定）。结论：句级嵌入对细多义有表示债，**B（跨 surface 全局预算 pilot）在此
  fixture/sensor 上不获授权**。check 6 齿 standalone 通过，暂未入 run_all（待 fork：接受债 / 表示升级 surface 窗口 v1 /
  策展）。证据：`specs/M6B_cross_surface_budget_precheck_0_design.md`（交付记录）、
  `weilan/lab/m6b_cross_surface_budget_precheck_0{,_check}.py`、
  `memory_store/m6b_cross_surface_budget_precheck_0/precheck_manifest.json`。
- **回归网分层规则修订 + 实验线下架（2026-06-27，项目方裁定）**。原“回归网只增不减”修订为：**本体-regression
  （守 weilan/ 永久能力）只增不减；实验/站验证 suite 结题即下架，findings 留 DECISIONS**。动因：堆积**主动遮蔽**——
  本编码转向段一度误判“崩溃机制未建”（实则 kernel 早建）、“嵌入退场”被埋没，证明清场是认知必需、非洁癖。依此下架两条
  已结题 M6B 探索研究线共 12 个 FAST check：线A 失败归因/地板修复（failure_attribution_0 / poly_company_002 /
  30k_forensic / floor_repair_1 / floor_repair_1_verify / floor_repair_scope_audit）；线B 过合并/sense-wall
  （overmerge_observation_1/2 / overmerge_label_audit_0 / oversplit_attribution_0 / sense_wall_reachability_1/2）。
  FAST 43→31、全网 50→38；`run_all` 快层 **31/31 通过**，doc_check 计数一致。**Phase 2 完成（2026-06-27）**：按完整
  引用图核查后，44 个模块（失败归因线 11 + 过合并/sense-wall 线 16 + 未注册 scratch 探针 17）移入
  `legacy/lab_retired/`（3 分线目录），`weilan/lab/` 105→61，移后 net 重验 **31/31 绿**、layout/doc/project_control 三门绿。
  关键核查：`m6a_scale_probe` / `wall2_recall_cost_probe` 名为 probe 实为 net 依赖 → 留；`profile_drift_m6a_check`
  自足（仅 import eval_20_8d）→ 其 `m6a_profile_drift_probe` 孤儿可移。暂留 lab/：crossdomain 语料族（可复用）、
  perf_stable_base（守 corpus_adapter 本体隔离）、profile_drift_m6a、本会话探索（sense_collapse / cross_surface_precheck，
  标注非当前）。specs/ 仍为单站档案不移。**本体 weilan/ 一字未改。** 证据：`weilan/lab/run_all.py`、`CLAUDE.md`、`STATE.md`、本条。
- **编码转向章（encoding-pivot）讨论要点封档（2026-06-27，三方交叉讨论收敛）**。
  ① kernel 守恒竞争-崩溃-重组环**已建**且强制反复活不变式（existence/cycle/collapse_regroup_path），online_type /
  type_carrier 未接它 → M6b 崩溃缺口是**接线非建造**。
  ② SENSE-COLLAPSE-PILOT-1：J1 证 collapse 非空可选择；J3(i) 受控向量 full **未胜** append-only（deflation-leaning），
  病灶 = 一次性 2-means post-bind（regroup 划分 DOF 软肋）。
  ③ 靶心校准：**单 surface 测不到 full 真盈余**（全局受限生成 = 跨 surface 共享预算自适应粒度）；PRECHECK-0 v0 =
  representation_debt（句级嵌入 4/6 多义边界分不开；边界尺抓住了均值会放走的 小米/资本）。
  ④ **表示债是反复撞的墙**（R1/R2/PRECHECK-v0）：嵌入在上游、基本决定可分性 → kernel 要么冗余要么无力；可能违背
  “结构非权重”创世。
  ⑤ **嵌入退场扳机可测**：静态 = structure-only 可分性追平 blended；动态 = 关嵌入后新 occurrence 仍靠结构正确路由；
  且是 N 的函数（交汇点 = 退场刻度，永不交汇 = 创世命题证伪）。
  ⑥ **原生编码 = 可审计的稀疏关系图（= WIR object/relation）**，相似 = 关系重叠非稠密 cosine；
  occurrence + context signature + 倒排索引 + sparse relation map + carrier；**编码与 kernel 预算是一个机制两半**
  （编码出底料、λ 定粒度，粒度是搬了家的过拆/过合两难）。
  ⑦ 干净退场 = 嵌入只提议、结构复现确认、未确认衰减。
  **下一章主线**（两站）：`M6B-STRUCTURE-ENCODING-PROBE-0`（底料 + 三档谱 N 曲线诊断，只刻画不挑粒度）→
  `M6B-GLOBAL-BUDGET-GRANULARITY-PILOT-1`（λ 定粒度 + 提议-确认退场；deflation gate 必随行）。证据：本条 + 4 条记忆
  （kernel-collapse-built / sense-collapse-j3 / representation-debt-wall / next-chapter-structural-encoding-line）、
  `specs/M6B_sense_collapse_pilot_1_design.md`、`specs/M6B_cross_surface_budget_precheck_0_design.md`。
- **M6B-STRUCTURE-ENCODING-PROBE-0 正式结题：冻结的二阶稀疏关系特征族 flat-dead，不授权全局预算 PILOT
  （2026-06-27）**。核验修订先补四个 P0：显式背景-N 回灌、lab 预分词 target token、rank-based AUC 跨尺、staged-source
  完整只读 iterator；并把 T2 降为 blended-pairwise、g3 改为 role-candidate 多重集。实现用 per-occurrence 局部锚点经
  背景 PPMI×reliability×IDF 二阶邻域重加权，再以 sparse weighted Jaccard 比较；`ProbeView` 无 sense，profiles 必须经
  `LabelFreeProfiles(provenance_fields=("tokens",))`，目标候选按唯一 target token 与 source_term/target_term 等值对齐。
  72 probe + 真 MiniLM + Leipzig 1M 句背景，original/seed17/seed43 三顺序，N={1M,2M,4M,8M,16M token}：T2 AUC median
  =0.9241（bootstrap 下界过 0.75 为 4/6）；T3 跨顺序 median 终点 g1=.4958、g2=.5125、g3=.5106。g1 因 anchor 支持仅
  1/6 合格判 `exposure_insufficient`；g2/g3 有 5/6 surface 过暴露门但 0/6 过 AUC 硬门，判 `flat_dead`。英文 bank 在中文
  背景仅 n=1，但 g2/g3 的死亡结论不依赖它。**裁决：所有粒度 `pilot_authorized=false`，不建
  M6B-GLOBAL-BUDGET-GRANULARITY-PILOT-1。** 这否定冻结特征族，不证明所有结构编码不可能；若改图传播/路径/动态确认，
  必须另开 fork 预注册，不许本站看结果后调权重翻案。16 齿 standalone 全绿，未入 run_all；receipt hash=
  `50944da009ee8e2ca85a85e11d12950fdbad07d7e6ed27b904b6eaa33996362e`。证据：
  `specs/M6B_structure_encoding_probe_0_design.md`（§11）、`weilan/lab/m6b_structure_encoding_probe_0{,_check}.py`、
  `corpus/m6b_structure_encoding_probe_0_probe_set.jsonl`、
  `memory_store/m6b_structure_encoding_probe_0/structure_encoding_probe_report.json`。

## 2026-06-28

本日为分析/审查日,无器官改动、无 run_all 变更。沿"接 kernel + 嵌入退场"转向往下探,撞到一组机制层问题,逐一查实落档。
以下为问题/发现记录,**非解决方案**(出路待项目方裁)。详细流水见 `logs/20260628.md`。

- **PROBE-0 的 flat_dead 重读为"设计/假设问题,非机制问题"。** 该站 characterize-only、零 kernel,测的是静态相似度
  分不分义,不是竞争-崩溃机制产不产语义——读成"机制不行"是范畴错误。叠加:`encode_probe` 键绑死 `local_channel`(同义换位
  即零重叠)、目标 surface 自身画像被排除、75% 质量压通用扩展;probe 合成句 vs 新闻背景域不匹配;bank/小米 语料缺席。
  证据:`logs/20260628.md`§1、`weilan/lab/m6b_structure_encoding_probe_0.py`。

- **kernel 内容盲坐实,并得到第一条可推导+经验的 kernel-as-built 死刑线。** 亲验崩溃门信号全来自 q-分布形状:六因子
  `OligarchReadout`(`weilan/kernel/operators.py:62`)的 `diversity_loss = 1 − 跨carrier熵`(carrier 间,非内部);pressure 由
  dominance+diversity 导出、**不读** occurrence 误配残差(`weilan/kernel/step.py:272`);重组产匿名等 q
  (`weilan/kernel/collapse_regroup_path.py:209`)。无 within-carrier 内聚入口,是设计(契约 §11)非 bug。**最小活体复算
  (~20 行,可重放)**:喂纯同质、恒定 support 的占优 carrier,默认 config 下 step 2-3 即 collapse,把健康同质结构炸成匿名等 q。
  => **kernel-as-built 分不清"健康占优"与"病态过合",对两者都崩;选择性治理需要一个它没有的内部内聚信号。** 证据:
  `logs/20260628.md`§3。

- **candidate-competition-0 草案的"wire-not-build"前提被证伪——"接上 kernel"是理论选择,不是接线。** 现成 kernel 实现的是
  一套特定崩溃理论(五因子触发 / 匿名等 q 重组 / 恒发 trace);转向.md 的 MDL/内容分裂/可消融 trace/残差压力在 API 层不可接
  (`KernelStepInput` 无 MDL/残差口;`apply_kernel_collapse_regroup_path` 强制五因子 ready + 匿名等 q)。Codex+ChatGPT 双验
  复现 6 阻断(匿名重组无内容身份 / 漏控 support→q 中介 / 初始化决定消融 / 缺撤过合审卷门 / dry_run 不验不回弹 / 出口不互斥)。
  **该草案 blocked、未冻结。** 五因子 vs MDL 谁是权威崩溃机制 = 契约层(`KERNEL-PRINCIPLE-CONTRACT.md`)级裁断,不该埋进 lab 站。
  证据:`specs/M6B_structure_candidate_competition_0_design.md`、`logs/20260628.md`§2。

- **病根诊断 = 维度坍缩(开放问题,未采纳、未实现)。** 把宏观义项(序参量/吸引子)直接当微观元量子(carrier),用微观规则崩它,
  嵌套(寡头环→全局环)被压成一级。推演的正确耦合 = 跨尺度涌现+役使(两级);崩溃由内部张力/失稳触发,非外部 q-垄断;
  λ = 宏微耦合影子价(并解释 ATTRIBUTION 单阈值困境)。Gemini 的 SMD(`CI=q×R_misfit×I_incoherence`)独立收敛到同一扳机
  (两路会师,方向可信),但 SMD 预设了 kernel 没有的微观内部、且 R_misfit 仍卡表示(P(x|C) 只和特征空间一样好)、CI 里 q 仍
  当乘子、含隐藏参数(CI 阈值/Ω/cooldown)、§6.3 是确认表 + 稻草人基线。**以上均为方向/记录,未采纳、未实现。** 证据:
  `theory/转向.md`、`theory/元寂计划.md`、`logs/20260628.md`§4/§6。

- **路由:`next_station` 仍空。** 下一步在 {契约层扩展 MDL/内部张力扳机、最小"同质不崩/过合崩"验证、体面停止} 间未定,
  待项目方裁。两份草案 spec(candidate-competition-0 / kernel-as-built-stream-governance-0)未冻结、带阻断问题,不得当 ready。
