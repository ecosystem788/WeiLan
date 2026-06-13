# M6a-SCALE-PROBE-1 设计(规模斜率全息探针)

状态:考前申报(2026-06-13,写于任何运行之前)
归属:M6a 站首件;为 M6b 六张入场票排优先级,非性能 benchmark
发包/实现:Claude 自留

## 目的:照出斜率,排出票序,不报时刻表

不是"跑一圈看多久",是给微澜装一块**时间 + I/O + 内存 + 质量**四联
仪表盘,在 2k → 5k → 10k 真实语料上**实测斜率**,用数据决定 M6b 的
六张潜在入场票哪张先咬人、按什么顺序建。

**纪律(测先于建)**:不为外推建器官。探针只照妖,触发器命中才回收
对应解法。今天回归 476s,开发门禁已恢复,无理由盲建。

## M6b 六张潜在入场票(预注册,不现建)

已知五张:
1. **符号项 O(1)**:在线 former 的符号相似度对簇成员求平均 jaccard,
   O(成员)/次 → O(k²)/表面;改上下文频率袋为 O(1)。
2. **批量嵌入**:provider.vector 逐句编码;改一次编码一批。
3. **numpy 热路径**:批量 cluster_surface 与召回的两两 cosine 纯 Python;
   改 E·Eᵀ 矩阵乘(有 numpy 走、缺则降级,1e-6 容差)。
4. **PERF-1b kernel local update**:run_kernel_step 每步完整重建小状态机
   (pre/post state + field + transition + guard summary);改局部可变更新。
   **复用旧项目的模式重新实现,非复制粘贴**(当前内核是重写版)。
   正交轻刀:**audit-light**——规模下不记完整 StepRecord(q_map/breakdowns/
   transition 每帧每步全留),只留聚合指标 + 异常样本;小规模审计仍完整。
5. **增量持久化 / delta store**:`save_type_store` 每次重序列化全部
   types/relations/occurrences;`save_stream_state` 每次重序列化全部
   texts/token_layers/recurrence_refs。单次 O(N) × 周期写 = **累计 O(n²)**
   ——与刚拆掉的 online_type_store 同一种病。改增量/追加式。

可能第六张:
6. **stream history 外部化 / 内存有界化**:scheduler 在 RAM 里全握
   texts/token_layers/recurrence_refs;改可重放历史落盘,内存只握
   active window + 索引 + 摘要。

**预判(我赌)**:第 5 张**最可能先触发**——它不需高频词、不需冷嵌入,
只要帧数增长就必然弯头(已在 online_type_store 实测同型)。

## 四联仪表盘(每个规模点 2k/5k/10k 全采)

**时间轴**:每 1k 句总耗时;kernel competition 每 1k 句耗时;平均每句
slot 数;平均每句 kernel_step 数;run_kernel_step 平均耗时;嵌入冷/热
耗时(分开);在线类型形成耗时;store/checkpoint 耗时。

**I/O 轴**:三库 checkpoint 文件大小(type_store / stream_state /
semantic_store)随规模;单次写入耗时;冷启动 rebuild 耗时。

**内存轴**(stdlib `tracemalloc` 量 Python 对象;有 `psutil` 则补峰值
RSS,缺则降级):峰值内存;texts 条数+估算字节;token_layers 条数+
字节;recurrence_refs key 数 + ref 总数 + 最大 ref 集长度;type records /
occurrences 数;checkpoint 文件总字节。

**质量轴**(M6a 的科学本职,非附属):
- **高频层类型数收敛**:总簇数对句数的斜率——**弯平 = 收敛苗头(M6
  达峰坍缩预言的小尺度首窥)**;线性增长不平 = 结构爆炸;
- order-sensitivity watch 率(清晰错放/孤簇,复用 ORDER-AUDIT-1 归因)
  随规模升还是降;
- 42 句受控地板复读 ≥30/36 是否仍守(暴露不腐蚀);
- 结构过度收缩检测(高频词被并成单簇 = 坍缩过度)。

## "超线性"判定规则(先declare,防事后解释)

线性系统的**每千句成本应当持平**。判定:对某分量,若其每千句成本
(或单次 checkpoint 字节/耗时)从 2k → 5k → 10k **单调上升**且
10k 值 > 2k 值 ×1.5,即判该分量超线性,**触发对应票**。质量轴同理:
簇数/句数斜率若不向平缓收敛,记结构未收敛。外推到 10⁶ **仅用于票序
排序**,不承诺绝对时间(跨两数量级,中途必有新墙)。

## 触发器(命中即启动对应票,预注册)

- checkpoint/store 写入耗时或文件大小超线性 → **增量持久化(票5)**;
- RSS 或 recurrence_refs/texts/token_layers 增长不可接受 → **外部化(票6)**;
- kernel step 占比成底(>50% 或外推 10⁶ >1 天) → **PERF-1b 或 audit-light(票4)**;
- 高频 surface 符号成本弯头 → **符号 O(1)(票1)**;
- 冷嵌入占主墙 → **批量嵌入(票2)**;
- 相似度热路径咬人 → **numpy(票3)**。

## 探针自身定位(非回归套件)

- **不进日常 run_all**(10k 点单跑约十几分钟,2k+5k+10k 共约半小时;
  它是诊断,非门禁);独立 `python -m weilan.lab.m6a_scale_probe` 按需跑;
- 用**真实 Leipzig 切片**(2k/5k/10k,Zipf 结构;均匀合成语料会把高频
  敌人压平,照不出 O(k²)/内存/序列化弯头);切片确定性取自既有
  zho_news 包,出处记 manifest;
- 产出:四联仪表盘表 + 票序结论,写 logs/(编年)与 STATE 观测节;
  斜率与触发判定入 DECISIONS(作 M6b 票序的证据指针)。

## 红线

- 探针只测不改:不动本体器官,不切任何主链;
- 真实语料仍是学习语料(零标注);质量轴的 42 句锚走 lab 既有判分;
- 外推只排序不报点;触发器命中才建器官,绝不为外推盲建。

## 检查(探针随站交付,带变异自测)

1. **dashboard_nonvacuous**:四联盘每轴在 2k 点非空且数值合理;
   自测:空测量必红;
2. **superlinear_detector_has_teeth**:喂一条已知超线性曲线(如 O(n²)
   合成序列)必判超线性;喂线性曲线必判线性;
3. **quality_floor_observed**:42 句地板在真实流后复读判分被记录;
   自测:篡改判分必被识破;
4. **real_zipf_corpus**:切片确为真实 Leipzig(非合成),高频词频次
   呈 Zipf;自测:均匀合成切片必被拒。
