# M6a-PERF-WALL 设计(性能墙换代:从"能跑"到"能扩")

状态:**总纲预注册(2026-06-14,用户裁定)**。WALL-0 考前申报随附本文件;
WALL-1..5 各站实现前依次补申报(修订留痕,指向 DECISIONS)。
归属:M6a 末、M6b 前的性能换代站群。**目标 = 架构能跨 2-3 个数量级到
10⁶-10⁷,不是常数提速**。发包/实现:Claude 自留。
证据指针:M6a-SCALE-PROBE-1(memory_store/m6a_scale_probe.json 的 10k 实测)、
DECISIONS.md 2026-06-14、STATE.md M6a 节。

## 立站理由:质量门已修回,墙从"能跑"切到"能扩"

PROFILE-DRIFT-1 已把规模后质量地板修回(0/5k/10k 真实流 30/36,M1 零位移,
run_all 24/24)。继续小修小补"像拿牙签修水坝"。下一步是把"能跑 10k"换成
"能扩 10⁶-10⁷"——这需要换地基(存储/索引/局部更新),不是加线程。

## 墙的地形(M6a-SCALE-PROBE 10k 实测)

| 墙 | 10k 累计 | 性质 | 决定 |
|---|---|---|---|
| store 整库重写 | 3161.18s | **算法 O(N²)** | 当下最大墙 |
| recall 两两相似度 | 2443.62s | **算法 O(k²)** | 高频簇随规模必爆 |
| online 高频簇 jaccard | 925.07s | **算法 O(k²)** | 同上 |
| kernel competition | 237.85s | 常数(暂非墙) | 前三墙拆后才浮上来 |
| 内存全握 RAM | ~17KB/句 → 10⁶ ≈ 53GiB | **规模上限(线性但越界)** | 能不能上 10⁶ |

分野:**store/recall/online 是复杂度墙**(拆了变线性/近线性);**内存是上限墙**
(线性但 16G 撑不住 10⁶)。type_store.json 到 10k 已 ~40MB、stream_state ~11MB。

## 五站划分与顺序(用户裁定)

- **WALL-0 — compute profile / 硬件画像**(基线仪表,非拆墙主体)。薄,只测不改。
  钉死"微澜稳态非 FLOPS 受限,而是 I/O/内存/索引/Python 对象/复杂度受限",
  给 WALL-1..5 立 before 基准,为 UHD620 优先级定性。
- **WALL-1 — sqlite storage backend / store + stream 外部化**(真正第一墙,最大杠杆)。
  store 累计 O(N²) → 近线性(增量写,不每 10 帧重写整库);RAM 全握历史 →
  active window + index + on-demand。**sqlite-first,但先接缝 + 影子双写,不换心**。
- **WALL-2 — recall index / numpy hot path**。recall 从全库扫 → **确定性 exact
  index**(surface / role / content_key / type_id / source_count 分桶)取有界候选;
  相似度 numpy 批量化。**先 exact index,不跳 ANN/HNSW**(ANN 是后手)。
- **WALL-3 — online symbol O(1) / context signature**。高频簇上下文比较从
  O(member) → O(1) 摘要(确定性 context counter / top feature / centroid context);
  新 occurrence 只比簇摘要,必要时小范围精查。**不急 MinHash-LSH**。
  **(2026-06-15 修订留痕:上述"symbol O(1) / context signature"框架被 WALL-2c3
  probe 部分证伪——symbolic jaccard 仅占 online 6%,非主墙;已测主成分是 centroid
  embedding(comparison 数 superlinear),另约 70% online 成本未细分(384 维向量
  churn / centroid 重建 / vector_sum 更新)。WALL-3 重框:先发 online churn 细分探针,
  再定 centroid cache / mutable accumulator / bounded signature / top-k,弃"符号签名
  优先"。原文留痕。见 DECISIONS 2026-06-15、specs/M6a_wall2c3_current_wall_probe_design.md。
  **WALL-3a 已立站(2026-06-15)**:online churn 三层账 + provider——occ-无关 centroid/norm 重建
  (WALL-3b-cache 候选)/ occ-相关 per-cluster cosine(= 簇数 = M6b 心电图,只标记不拆)/ occ-相关
  per-member jaccard(簇内 member-explosion,symbolic 休眠候选)/ provider.vector(线性,归 provider)。
  硬规则:可 cache occ-independent、将来可压 per-member,但不减/近似 per-cluster cosine(M6b 簇数)。
  见 specs/M6a_wall3a_online_vector_churn_probe_design.md。)**
  **(WALL-3a 已完成 2026-06-16:2k 三层 seconds centroid 重建 19.94s ≫ cosine 6.48s ≫ jaccard 1.35s,
  hit_ratio 0.9825[98.2% 重建纯重复]→ 裁决开 WALL-3b。**WALL-3b-centroid-cache 已立站 2026-06-16**:
  occ-无关 centroid lazy memoize + 失效于变更,逐位等价[seam 关缓存对照]+ 簇数/cosine 比较数不变[M6b
  心电图]+ 三变异牙,切主链入 run_all。见 specs/M6a_wall3b_centroid_cache_design.md。)**
- **WALL-4 — audit-light + kernel perf watch**。规模下审计只留聚合 + 异常样本
  (小规模仍完整);kernel 加 perf watch(每千句 slot / step / 均时 / 候选分布)。
  **kernel 先监控不开刀**;前三墙拆后若占比浮上来再 PERF-1b。
  **(2026-06-16 重框:WALL-4 入口先做 WALL-4a / post-3b-geography-watch——WALL-1/2/3 改了地形、
  WALL-2c3 旧图过期,先 1k/2k/5k 重排 store/recall/online/kernel/audit/provider 六相,kernel/audit 只
  watch 不开刀;audit 经 grep 实证 scheduler/memory 流路零审计调用,缩成 runtime≈0 确认账、audit-light
  默认挂起;kernel 触发拆架构类[superlinear]/ 可行性类[linear 但实验跑不完,不当架构墙],仅占比上升不触发。
  下一刀按地形裁决路由[WALL-1c / WALL-2d / 移交 M6b / PERF-1b / audit-light / WALL-5]。见
  specs/M6a_wall4a_post3b_geography_watch_design.md。)**
  **(2026-06-16:WALL-4a 路由 → WALL-1c。**段1 拆账两轮实测靶心重定**:store 真墙 = recluster 的
  `_frame_text` 回查不变旧文本 **896s**(非 SQLite 写 76s、非纯建账 6.9s)。WALL-1c **主刀 = recluster
  occurrence 复用**(已持久化 ref 复用 `member_occurrences`、不重查 `_frame_text`,只补新增 member),**配刀 =
  dirty-surface delta write**(非单簇,罩 type_id 重排)。不删 sentence_text / 不弃 member-avg seam(=C,另开)/
  不动 recluster 频率 / recall 新鲜度;checksum 全量安全模式(成墙 → WALL-1d);纯建账非墙(WALL-1e 不开)。
  见 specs/M6a_wall1c_type_store_dirty_surface_delta_design.md。)**
- **WALL-5 — parallel probe harness / hardware contrast**。并行只在确定性安全处
  (独立 probe / floor 复查 / 分片 rebuild / 批嵌入);UHD620 向量批处理**对照实验**,
  不进主承诺。**多核要建立在可分片、可批量、可复现之上**。

## 共享红线(全程;机器门禁 + 人守)

1. **确定性 + 冷读一致**:M4a 四锚(重放确定 / 断流恢复逐位一致 / 无未来泄漏 /
   完整)全程不破。任何换代后冷读两/三库逐位一致。
2. **缺依赖可降级**:sqlite 在 stdlib(零依赖红线安全);numpy / 任何索引库
   "有则用、缺则降级精确",降级路径同样测。
3. **语义等价**:每站交付 before/after 基准 + 等价证明——精确路径**逐位等价**,
   近似路径**容差证书**(如 numpy 1e-6)。不等价不入主链。
4. **run_all 不退**:全网回归只增不减;每站新增可证伪检查 + 变异演练。
5. **并行不进主帧循环**:主帧是顺序敏感的"活",并行会从调度/浮点归约顺序
   偷走逐位复现。并行只用于确定性安全的旁路。
6. **近似索引不偷可复算**:ANN / LSH 等近似手段不得成为主依赖;主链结果必须
   可由精确路径复算(近似仅作加速候选,带容差证书 + 精确降级)。
7. **外推只排票序,不报绝对时间**:跨数量级中途必有新墙;通过线写复杂度/上限,
   不承诺 10⁶ 的绝对秒数。
8. **不碰内核动力学**:存储/索引/审计是器官换代,守恒竞争/压力/崩溃/重组不动。

## 存储路线:sqlite-first(log/shard 为退路)

落盘的全是**结构化符号关系**——沉积记录/血统、类型/成员上下文、recurrence 句集、
texts/tokens;**无大向量**(former 384 维向量按 ONLINE-ADOPT 不序列化、冷启从
texts 重算)。这是关系数据库的本命场。`sqlite3` 在标准库,自带事务 / B-tree 索引 /
WAL(工业级 append-only)/ 崩溃恢复 / 校验,比手写 append-only+shard+index 更稳;
手写易把"性能优化"做成"重造一个不成熟数据库"。
**退路(写明)**:若实测 sqlite 在微澜访问模式(每 10 帧小写 + 百万级行查询)
下延迟不达标,降级到 append-only log + delta checkpoint + shard 自实现;触发条件
与基准实测入 DECISIONS,不预先转向。

## WALL-1 实施纪律:接缝 + 影子双写,不直接换心

```
建 StorageBackend 接缝(provider 接缝,类比 embedding_provider)
  → JSON backend 保持现状(旧身体)
  → SQLite backend 影子接入(新器官,并联供血)
  → 双写 / 双读逐位对比(records / types / stream 冷读一致、血统一致、重放一致)
  → run_all 不动、M4a 四锚不破
  → 再逐步切主链
```
sqlite-first ≠ sqlite-replace-now:先让它在影子里活一轮证清白,再接管。

## 各站通过线(可证伪,带变异演练)

- **WALL-0**:四类时间画像四轴非空、归类不塌、硬件记录完整;浮点(纯 numpy/BLAS)
  占比作**观测论断**(低则佐证非 FLOPS 受限,不判死)。变异:全塌一类 / 占比 >100%
  必拒。不入 run_all(诊断)。
- **WALL-1**:影子下 JSON/SQLite 双读**逐位等价**(三库冷读一致 + 血统闭包一致 +
  重放确定);单次 checkpoint 写入从整库 O(N) → O(delta)(增量写实测);RAM 不再
  全握历史(active window 实测有界);M4a 四锚不破;run_all 不退。变异:故意制造
  双读分歧必被对比器抓。
- **WALL-2**:召回结果与全库扫**逐位一致**(exact index 不改语义,只缩候选);
  候选集有界(不随库线性增长);numpy 批量相似度与纯 Python 1e-6 容差。变异:
  索引漏桶导致召回缺项必被等价对比抓。
- **WALL-3**:高频簇聚类结果与全 member jaccard 在容差内等价(确定性签名则逐位);
  高频簇成本不再超线性(SCALE-PROBE 复测 online 每千句成本转平)。变异:签名碰撞
  导致错并/漏并必被审计抓。
  **(2026-06-15:本通过线随 WALL-3 重框待改——WALL-2c3 probe 实测 online 主墙非
  member jaccard;见上 WALL-3 修订留痕。)**
- **WALL-4**:大规模审计轻量化(聚合+异常样本)不丢小规模完整性;kernel perf watch
  指标入观测;若前三墙拆后 kernel 每千句占比 > 50% 或外推超阈,触发 PERF-1b。
  变异:审计漏记异常样本必被自测抓。
- **WALL-5**:并行结果与串行**逐位一致**;UHD620 向量批处理对照(CPU vs 核显
  吞吐),只对照不进主承诺。变异:并行引入非确定必被逐位对比抓。

## UHD620 / 硬件

i5-8265U(4 核 8 线程)+ 16GiB 是当前足够支撑结构优化验证的环境。多核留给 WALL-5
的确定性安全旁路。**UHD620 暂不进主路线**——微澜慢在 JSON / sqlite / dict / 字符串 /
索引 / 小批量召回,不在大矩阵乘,核显帮不上;它最多适合 WALL-5 把向量相似度压成
大批量后的对照实验。WALL-0 实测浮点占比后,"核显优先级低"正式入账(DECISIONS)。
