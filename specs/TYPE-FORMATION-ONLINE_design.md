# TYPE-FORMATION-ONLINE 设计(类型形成在线化)

状态:设计定稿,待用户过目后实现(2026-06-13)
归属:本体升级线(取代"每 50 帧全量重聚"的批处理形态);M6 前置
工作名沿革:曾称 PERF-2;定名 TYPE-FORMATION-ONLINE——主题不是
cosine 优化,是类型形成的架构升级。

## 动机:墙在类型聚类,10⁶ 下不可优化只可重构

profile(500 帧热缓存)确认:recluster 占 76%,核心是 cluster_surface
的两两 cosine。两病叠加,需分治:
- **病 A 复杂度(10⁶ 杀手)**:每 50 帧全量重聚,O(k²~k³)/表面;
  10⁶ 句高频词 k~10⁵,O(10¹⁰)/表面/次,无论常数怎么压都死。
  **只能换架构(在线),不能优化。**
- **病 B 常数**:纯 Python 384 维 cosine。numpy 在(随 sentence-
  transformers)可治,但只治 B 不治 A。

## 语义模型:在线沉淀 + 有界复议 + 坍缩重组(纲领)

用户裁决(2026-06-13):四层模型成立,但**分层实现,逐层逼出**。
**纲领:第三四层不是预防性器官,是失败诱导器官**——不靠想象给微澜
装器官,让失败路径把器官逼出来。
**魂:不静默重判过去**——过去可被重新解释,但只能通过可审计的
collapse/split/regroup 事件,不能像批处理每 50 帧偷改历史。

四层语义位(全部先定义,实现分阶段):
1. **provisional type 临时义项**:新出现进候选,支持不足不成稳定 type;
2. **stable type 稳定义项**:跨句/跨源复现达门槛后沉积为 type record;
3. **conflict pressure 簇内压力**:稳定 type 内持续低相似/双中心 → 积累
   压力(不立即重判);
4. **split/regroup 显式分裂**:压力过线 → 开新/分裂旧;旧 lineage 不删,
   新 relation 记录由哪个旧 type 分裂而来。

现状映射(已有雏形,非凭空加):
- type_clusters.py 已声明 instance_of 是 provisional evidence not
  authority,可被 later symbolic competition 修订;
- MIN_OCCURRENCES=4 / RECALL_MIN_SOURCES=2 = 一二层门的雏形;
- _surface_cache 是 in-memory only → 在线状态必须升为持久 schema。
- 与 kernel 契约一致:collapse/regroup 是带 trace 的分散重生,非平均
  重置、非寡头换皮——类型分裂本就该是一次内核事件。

## 分阶段

### TYPE-FORMATION-ONLINE-1(本线:一二层 + 对抗炉)

**器官:在线归簇器**(替代 cluster_surface 的批量形态)
- 每表面维护若干簇,各持:质心累加器 `(向量和, 计数)` + 成员 refs +
  符号上下文袋 + stable 标志;
- 新出现:总出现 < MIN_OCCURRENCES 留 provisional 池(复用现门);
  否则算混合相似(0.7 质心嵌入 + 0.3 符号 Jaccard)到各簇,最高
  ≥ AVG_LINK_THRESHOLD(0.46,**复用已测几何,不新发明旋钮**)→ 归入;
  否则开新 provisional 簇;并列按簇 id 定序;
- 稳定门:簇达 ≥ 2 不同来源句 → stable(复用复现门值);否则 provisional;
- **确定性(坑 1)**:质心存 `(向量和, 计数)` 非迭代均值(后者浮点累积
  顺序敏感);同序逐位可复现,checkpoint/resume 才对得上;
- **持久(坑 2)**:在线簇状态升 type_store v3(向量和/计数/成员/上下文
  袋/stable),冷启动续算;M4a 恢复锚扩展覆盖;
- **numpy(病 B)**:有则批量矩阵乘(归一化嵌入 → 相似度 = E·质心ᵀ
  一次算完),无则纯 Python 降级;两路同口径,浮点容差 < 1e-6 申报。

**部署纪律**:先作 candidate 与 batch baseline 对照,验证通过后才切
scheduler 主链。batch cluster_surface 永久保留为**小语料先知**
(42 句受控集上 batch 仍可跑,作 online 的参照),online 是规模生产路径。

### 对抗炉(ONLINE-1 必含,是三四层的锻造炉)

顺序考卷:先连续灌 5 句水果义苹果,再灌公司义苹果。看纯在线:
- **若自己开新簇**(公司义离水果质心够远)→ M6a 暂不需三四层,
  三四层只留 spec 的 future trigger,不实现;
- **若错并入水果簇且受控先知失败** → 红测试成立 → 注册触发,进 ONLINE-2。

### TYPE-FORMATION-ONLINE-2(对抗炉已红,启动:三四层最小版)

**触发已正式发生**(2026-06-13,对抗炉 separated=False)。仅为红路径
而建,不是全面压力系统。**第一目标唯一**:让对抗炉 separated=True,
同时 ONLINE-1 五硬检查 + M3c/M3d/M4a/M4c/M5c 不破;仍 candidate 不切主链。

#### ONLINE-2 考前申报(2026-06-13,写于器官前;零新旋钮,全复用已测几何)

**机制(最小三四层)**:
- **层 3 压力(`type_pressure_observed`)**:向一个 **stable 簇**归入新成员后,
  算该成员对质心相似度 `s`;若 `s < 簇当前平均成员凝聚 − SPLIT_DELTA`
  (即明显的错配,不是噪声),压力 +1,发 `type_pressure_observed`。
  **复用 SPLIT_DELTA=0.125**(苹果真分裂间隙与噪声间隙中点),不新发明。
- **层 4 分裂(`type_split_required`→`type_regroup_event`)**:压力达
  **STABLE_MIN_SOURCES=2**(复用复现门:两次错配=真第二中心,非偶然)→
  对该簇成员跑**批量既有切割判据 `_cut`**(天花板 0.46+间隙 0.125+2+2,
  全复用)。若切出 ≥2 部分 → 发 `type_split_required`,再 `type_regroup_event`:
  用两部分替换原簇,压力清零。

**性能不破近线性**:压力是 O(1)/成员;切割仅在压力达标时对**单个**受压簇
跑 O(m²)(m=该簇成员,有界且分裂后更小),罕见触发,摊还仍近线性。

**魂——不静默重判过去(硬约束)**:`type_regroup_event` 必须带 trace
记录(parent 簇 id、children 簇 id、触发帧、原因);旧 occurrence 的
lineage **不删**;归属变更只经此事件发生并被记录,绝不偷改。事件日志
随在线状态持久化(online_type_store 升 v2)。

**新增检查(ONLINE-2,各带变异自测)**:
1. **adversarial_forge 转硬**:对抗序 separated=True(公司义被分裂救回);
   自测:关闭分裂则必红(证明是分裂救的,非别的);
2. **regroup_audit**:每个 regroup 事件带完整 trace,旧 lineage 可查、
   未被删改;自测:伪造一个无 trace 的静默改写必被抓;
3. **no_spurious_split**:自然顺序受控 42 句**不**触发任何分裂
   (在线本就分对,不该有压力);自测:把压力线降到 0 则误分裂必现;
4. **回归不破**:ONLINE-1 五硬检查 + M3c/M3d/M4a/M4c/M5c 全绿。

**部署纪律**:仍 candidate vs batch;ONLINE-2 绿后 online 才有资格在
后续线切 scheduler 主链(替代批量重聚)。

## 三样预写(spec 先定,器官后补)

**1. 事件词表预留**(先定名 + 语义边界,先不产生正式事件):
- `type_pressure_observed`:稳定 type 内分歧累积到可观测(未过线);
- `type_split_required`:压力过线,需分裂;
- `type_regroup_event`:分裂/重组发生,带 trace,旧 lineage 保留。

**2. 失败触发条件预注册**(满足任一 → 允许进 ONLINE-2):
- 对抗顺序下苹果不能稳定分出 fruit/company;
- 控制组(咬/狗/红/鱼/鸟/树/桥/船)碎裂超 3 簇;
- 42 句地板动(复位 < 30/36)。

**触发实况(2026-06-13,ONLINE-1 对抗炉)**:第一条**已触发**。
纯在线在"先灌 5 句水果苹果、再灌公司苹果"下,公司义被部分吸入
早期水果簇(company 落 {苹果:0, 苹果:1},苹果:0 即水果簇)。
自然顺序 oracle 通过、对抗顺序 lock-in——正是四层模型要破的琥珀。
**ONLINE-2 由此获得红测试,目标:让对抗炉 separated=True 且不破
M3c/M3d/M4a/M4c/M5c。**

**3. 禁止 silent history rewrite**(在线化的魂):即使未来实现 split/
regroup,也不改旧 occurrence 归属;只追加 lineage / relation / split
event。旧历史保留,新解释追加。**batch ghost 不许从后门钻回。**

## 验证口径

- **受控 42 句 = 精确先知(pass/fail)**:在线聚类必须仍把苹果分对、
  控制组 ≤ 3 簇、M3c ≥ 8/10、M3d ≥ 8/10。差一分都不行(我们知道答案);
- **真实流 = 分歧观测(无判分)**:在线 vs 批量类型分歧度落档,
  像 M4a 批流分歧那样;
- **order-perturbation = 生命性边界(定量容差预先申报)**:同一小语料
  打乱 N 种顺序,苹果恒可分、控制恒不碎、42 地板不动、类型数 ± 容差内。
  容差先于运行写死,不许事后"看着像在范围内"。

## 红线

- 不静默重判过去(batch ghost 不许回);provisional 是证据非权威;
- 全局单一配置;阈值复用已测几何(0.46 / 复现门 2),不新发明旋钮;
- numpy 可选有 fallback,判定同口径(浮点容差申报);
- 在线状态必须持久化,resume/replay 逐位对上。

## 检查(ONLINE-1 交付,各带变异自测)

1. **online_vs_batch_controlled**:受控 42 句在线聚类 = 批量结果
   (苹果分对、控制不碎);自测:伪造错并必红;
2. **determinism**:同序两次在线,簇状态逐位一致;自测:迭代均值式
   累积会漂(证明坑 1 守住);
3. **persistence**:子进程冷读在线状态续算一致;自测:篡改必红;
4. **numpy_fallback_same**:有/无 numpy 两路判定同口径(< 1e-6);
   自测:超容差必红;
5. **adversarial_forge**:对抗顺序结果落档 + 先知判定(绿 = 三四层暂不需;
   红 = 注册触发,进 ONLINE-2);
6. **order_perturbation**:N 序打乱,容差内;自测:容差收紧到 0 必红。

## 顺序

写本 spec(已)→ 用户过目 → 实现 ONLINE-1 器官 → 考卷(6 检查带自测)
→ 对抗炉判定 → 入回归网 → 验证通过后切 scheduler 主链 → 文档同步。
ONLINE-2 仅在对抗炉红后启动。
