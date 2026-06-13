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

### TYPE-FORMATION-ONLINE-2(暂停,转为待触发——误判纠偏 2026-06-13)

**状态:暂停,不建器官。** 触发前提经复查推翻,科学纠偏留档。

**纠偏(用户裁决,2026-06-13,实测后)**:原 adversarial_forge 的
`separated=False` 被重新解释为**过严判据造成的误读**。严格逐句复测:
先水果后公司的对抗序聚类与 batch / 自然序**逐句一致**(水果簇含全部
水果 + 苹果公司 + 苹果股价上涨 两个 M2a 硬币局歧义词;产品簇含三个清晰
产品句)。`separated=False` 只是因为两个歧义词留在水果簇——而 batch
**自己也这样**。**不构成 lock-in,红测试不红。** 既然病不存在,就不为
不存在的病建 pressure / split / regroup 器官(宪法第 2 条:不为概念建造)。

regroup-on-emergence 实现代码(member_texts/orphan_refs/迁移逻辑/事件)
**未提交,已回退**,ONLINE-1(commit 973655c)保留。

**真实发现转入 order-sensitivity(顺序扰动边界)**:多 shuffle 下分歧
分三类——① 歧义词换边(允许,生命性);② 清晰义项错放(警报,如
"桌上有一个红色苹果"进产品簇);③ 清晰义项孤簇(警报,如"这种苹果
汁水很多"被甩单簇)。②③ 在 n=42 罕见(各 ~1/20),非已定位机制病灶。
下一步是薄的 **TYPE-FORMATION-ORDER-AUDIT-1**(只升级测试归因,不建器官),
非 ONLINE-2。

**ONLINE-2 触发位保留,触发条件改准**(取代旧"先水果后公司 separated=False"):
> 明确清晰义项在多顺序或真实流中**稳定**错放,且非歧义硬币局,
> 且不能随语料增长自然收敛(M6a 千级观察 watch 率是否下降)。
只有满足此条件,才配建三四层(pressure/split/regroup)。事件名
type_pressure_observed / type_split_required / type_regroup_event 继续
预留(见下"三样预写"),不发射。

### TYPE-FORMATION-ORDER-AUDIT-1(薄,只升级测试归因,不建器官)

替代 ONLINE-2 成为下一步。**不造器官**,只把"顺序扰动"从"类型数容差"
升级成"分歧类型归因"。考前申报(2026-06-13,写于检查前):

**已证基础事实(硬检查)**:batch / 自然序 / 对抗序(先水果后公司)三者
苹果聚类**逐句一致**(文本集相等)。自测:伪造一处分歧必被抓。

**多 shuffle 分歧归因(观测,不判死)**:对 N 个固定 seed 的乱序,逐
苹果出现项与 batch 对比所属簇的多数锚:
- **歧义换边 ambiguous_switch**:该项在 batch 中所属簇多数锚 ≠ 自身锚
  (即 batch 自己就放它到对面,硬币局),换边记录不判死;
- **清晰错放 clear_sense_displacement_watch**:清晰项(batch 中归本锚簇)
  在乱序里落入异锚多数簇;
- **清晰孤簇 clear_sense_isolation_watch**:清晰项在乱序里成单簇。
三类计数落档为 M6a 观测基线;**watch 在 n=42 不阻塞 ONLINE-ADOPT**。
归因器非空且分类正确(自测:构造一例清晰错放,必归 displacement 非
ambiguous)。

**判分边界**:仅"三者逐句一致"与"归因正确"为硬;watch 计数只记录。
M6a 千级若 clear watch 率随语料不降,才回 ONLINE-2 触发位。

### TYPE-FORMATION-ONLINE-ADOPT(切主链:M4c 停批量重聚)

ONLINE-1 + ORDER-AUDIT-1 已证候选与批量在受控 42 句逐句一致、同序确定、
顺序不变性基线成立 ⇒ 满足部署纪律"对照通过后才切主链"。本站把
scheduler 的批量 recluster 换成在线类型形成,拆 M4c 那道 ~700s 墙。

**考前申报(2026-06-13,写于器官前)**:

**机制**:scheduler 持有一个 OnlineTypeFormer(随 online_type_store 持久化)。
- 每帧:把该句的 TypeOccurrence(occ:s{cursor}:{surface},含 text+context)
  ingest 进 former(增量 O(簇数)/出现,非全量重扫);
- `recluster()` 退化为**快照**:把 former.records() 落 type_store,不再
  重算;成员 occurrence(text+context,M3d 召回要读)由 scheduler 的
  逐帧 occurrence 登记重建(ref 编码句号,可回查 texts[i]);
- `_recall_assignments` / type_records / member_occurrences 接口不变。

**等价依据(为何安全)**:
- M4a 锚要的是**同序逐位确定**——ONLINE-1 determinism 已证在线同序逐位
  一致 ⇒ 重放/恢复锚不破(在线 ≠ 批量是另一根轴,早作观测落档);
- M3c/M3d 直接调 batch build_type_clusters,**不经 scheduler**,不受影响
  (batch 永久保留为小语料先知);
- 受切换影响的是 M4a/M4b/M4c/M5c(都过 scheduler)——必须逐一重验通过。

**type_id 变更**:在线簇 id 为 `online:{surface}:{k}`(批量是
`type:{surface}:{k}`);M3d 召回/M4b 用的是成员相似度与 ref,非 type_id
字面,应不受影响——但作为风险点,验收必查 M4b 同句异史与 M5c 仍绿。

**性能目标(观测,非判分线)**:M4c 单卷 ~700s → 目标 < 200s;全套
run_all 显著下降。撞不到则如实记录。

**红线**:仍单一全局配置;在线状态持久化,resume/replay 逐位对上;
batch 不删(小语料先知 + M3c/M3d 调用);标注零进通路。

**检查(各带变异自测)**:
1. **scheduler_online_parity**:42 句流式建的 type_store,苹果聚类
   (文本集)= 批量;自测:伪造分歧必红;
2. **M4a/M4b/M4c/M5c 全绿**:回归网内自动覆盖(切换后这些套件跑在线);
3. **type_store_recall_intact**:在线 type_store 经 load_type_store 读出,
   M3d 召回工作帧正常(成员 occurrence text+context 齐全);自测:缺成员
   上下文必红;
4. **性能落档**:M4c 前后吞吐对比写入 logs(观测)。

**部署纪律**:切换后 batch recluster 代码路径退役但 build_type_clusters
保留;若任一 M4 套件破,回退不切,记录原因。

## 三样预写(spec 先定,器官后补)

**1. 事件词表预留**(先定名 + 语义边界,先不产生正式事件):
- `type_pressure_observed`:稳定 type 内分歧累积到可观测(未过线);
- `type_split_required`:压力过线,需分裂;
- `type_regroup_event`:分裂/重组发生,带 trace,旧 lineage 保留。

**2. 失败触发条件预注册**(满足任一 → 允许进 ONLINE-2):
- 对抗顺序下苹果不能稳定分出 fruit/company;
- 控制组(咬/狗/红/鱼/鸟/树/桥/船)碎裂超 3 簇;
- 42 句地板动(复位 < 30/36)。

**触发实况(2026-06-13,纠偏后)**:第一条**曾被误判为触发,经复查撤销**。
严格逐句复测显示先水果后公司对抗序 = batch / 自然序;`separated=False`
是过严判据误读(歧义词留水果,batch 亦然),非 lock-in。**触发位空置**,
触发条件改为"清晰义项在多顺序/真实流中稳定错放且不随语料收敛"
(见上 ONLINE-2 暂停节)。真实顺序敏感性转 ORDER-AUDIT-1 归因观察。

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
