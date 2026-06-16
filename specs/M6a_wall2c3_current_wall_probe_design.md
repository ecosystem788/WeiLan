# M6a-PERF-WALL-2c3 current-wall reprobe 设计(post-WALL-1/2 地形复测)

状态:**考前申报(2026-06-15;诊断站,只测不改,不入 run_all)**。
归属:WALL-2 收尾 → WALL-2c / WALL-3 之间的定向探针。承
`specs/M6a_perf_wall_design.md`(总纲)、`memory_store/m6a_scale_probe.json`
(SCALE-PROBE 10k 旧地形)、`weilan/lab/wall2_recall_cost_probe.py`、WALL-2b 完成。

## 为什么(旧地形已过期)

SCALE-PROBE 的 10k 地形表(store 3161s / recall 2443s / online 925s / kernel 238s /
内存 ~53GiB 上限)是 **WALL-1/2 之前**的。其后:WALL-1 拆 store 整库重写(O(delta)
增量 + active window + recurrence 外部化)、WALL-2a 拆 recall full-store scan、
WALL-2b 削 recall type_scoring 常数(**实测仅 ~10%,反证 recall 热不在浮点 cosine,
而在 member 数 + symbolic jaccard + Python 对象开销**)。该表现在只能说明"病灶类型",
不能说明"当前最大杠杆"。在过期地形上盲建 2c/3 违宪法"测到墙再动";WALL-2b 又刚
演示"凭直觉判断热点能差一个量级"。故先复测,再选下一刀。

## 要回答(三问,gate 2c-vs-3 顺序)

1. **当前最大墙是谁**:store / recall / online / kernel / memory?各相对 10k 旧值
   移动多少(WALL-1/2 实际买了多少 headroom)?
2. **recall member_pairs/frame 斜率**是否仍是 WALL-2c 主触发(O(member) 未拆,
   2a/2b 都没动 member 数)?
3. **online 是否仍是 WALL-3 主触发**——把 online 成本拆成 **symbolic-jaccard 秒 +
   比较次数** vs **centroid embedding 秒**,定有界签名该先打符号侧还是嵌入侧。

## 怎么测(复用为先,不重造)

- **宏观地形 = 复用 SCALE-PROBE**(`weilan/lab/m6a_scale_probe.py`)跑 **1k/2k/5k**
  (非 10k):取其 store / recall / online / kernel phase seconds + RSS 峰值 +
  checkpoint floor 抽样——与旧 10k 表**同口径直接可比**。不重造 phase timing
  (防定义漂移)。10k 仅当 5k 斜率仍模糊时再补。
- **recall 子路径 = 复用 `wall2_recall_cost_probe`**(post-2b):member_pairs/frame
  early/mid/late + type_scoring seconds。
- **online 子路径 = 唯一新增**:在 online ingest 打分路径上加**只读**拆分,
  measure `_blended` 的 symbolic jaccard seconds + comparison 次数 vs centroid
  embedding seconds,随 N(1k/2k/5k)给斜率。
- **房规自证(强制,承 WALL-0 / wall2-probe)**:① 包装/instrument 零位移——真实流
  backend-loaded semantic/type/stream 冷读逐位一致;② 确定性——同流同种子同输出;
  ③ 空探针变异自测——人为错置/放大一个计数必被抓。
- **quality**:只读不改,floor 由零位移保证不变,**不重做大考卷**(SCALE-PROBE
  checkpoint 抽样足够);30/36 强护栏属 WALL-2c 实现,不在本探针。
- 输出 `memory_store/wall2c3_geography.json` + 控制台摘要:三问各有答案 +
  当前墙排序。**外推只排序,不报绝对秒数承诺**(红线 7)。

## 通过线(诊断站:问得到答案 + 探针有牙)

1. 三问各有非空答案;当前墙排序成立;phase seconds 与旧 10k 同口径可比。
2. 变异自证有牙:错置/放大计数、空探针必被抓,否则空洞。
3. 零位移:真实流 records / stream / type 冷读逐位一致(只读拦截不改值)。
4. 确定性:同流同种子同输出。
5. 落 json + 摘要,供 2c/3 顺序与"合一签名站"去留裁定。

## 不做(刀口)

不建 2c / WALL-3、不改 recall / online 语义、不动任何 signature 实现、不入 run_all、
不报绝对时间(只排序)、不碰 kernel / 沉积 / 复现门 / 校准参数。

## 待拍(probe 后,用户裁)

1. **2c 与 WALL-3 谁先**(按实测杠杆,而非旧表)。
2. **是否合一为单一"有界簇签名"站**:embedding 端 centroid 已有
   (`OnlineCluster.vector_sum`/`count`),symbolic 端新增有界 context 签名
   (top-k counter 等),**供 online 归簇与 recall 打分共用**——防 recall 打分器与
   online 归簇器各持一套簇代表、日后漂移难查(Codex 框架,采纳)。
3. **2c 语义改写护栏清单(预置,留 2c 申报输入)**:member-avg → centroid/signature
   是语义制度改写,非 2b 式近恒等;须配 shadow scoring + 翻转清单 + 30/36 强护栏 +
   容差证书。

## 交付记录(2026-06-15,Claude)

### 改动文件清单

- 新增 `weilan/lab/wall2c3_current_wall_probe.py`:诊断探针。import 复用
  `m6a_scale_probe` 的 `Meters` / `instrument` / `wrap_online_ingest` /
  `classify_per_thousand` / `process_rss_sample`(零口径漂移),用 **WALL-1 配置**
  (`SqliteBackend(delta_enabled=True)` + `active_window_frames=PERSIST_INTERVAL`
  + `recurrence_externalized=True`)的 scheduler 驱动;新增 online jaccard-vs-centroid
  只读拆分;零位移 + 确定性 + 两变异自证。
- 生成物 `memory_store/wall2c3_geography.json`(gitignored,可重建)。
- 文档:本 spec 交付记录、`STATE.md`、`DECISIONS.md`、`logs/20260615.md`。
- **未改任何器官/禁区文件**:对 `online_type` / `scheduler` 仅运行期只读插桩
  (monkeypatch + 还原),不入主链、不改语义。

### run 命令与摘要(诊断站,不入 run_all)

```text
python -m weilan.lab.wall2c3_current_wall_probe --smoke              # 100/200/300 机器校验
python -m weilan.lab.wall2c3_current_wall_probe --milestones 1000,2000,5000
```

@5k 当前墙排序:recall 225.6s > online 208.7s > store 156.7s > kernel 90.2s
(前三 per-1k superlinear,kernel linear);旧 10k(JSON 全量写)= store 3161 >
recall 2443 > online 925 > kernel 238。online 拆分:jaccard 12.6s / centroid 51.2s
(jaccard_share 0.20)。RSS peak 765MB;RSS/句 528k→282k→100k(递减,active window
封顶)。完整控制台尾与 JSON 见 `logs/20260615.md` 与 `memory_store/wall2c3_geography.json`。

### 变异演练输出

- `wrapper_semantic_zero_displacement`:baseline vs instrumented 同流 backend-load
  逐位等价(插桩只读)。
- `deterministic_counts`:150 帧 counts-only 指纹两跑一致。
- `ranking_tamper_rejected`:把 biggest 改成与 ranking head 不符 → 被抓。
- `split_count_tamper_rejected`:online jaccard 比较计数置 0 → 被抓。

### 未决问题

1. **2c-vs-3 顺序**(用户裁):recall 为 #1 墙,建议先 2c。
2. **WALL-3 重框**:Q3 实测 online 墙非符号 jaccard(仅占 online 6%),应弃
   "symbolic O(1) 签名"框,转 centroid / 384 维向量算术 + 簇数;**共享原语 = centroid,
   非符号签名**。
3. **store 残余 superlinear** = `type_store` recluster 周期全写(WALL-1b-1 暂缓项),
   非语义/流 delta;若需可立 WALL-1c。
4. **online 拆分只覆盖 ~30%**(jaccard + centroid cosine);其余 ~70% 为每帧 384 维
   向量 churn(centroid 重建 + vector_sum 更新)未细分。结论"jaccard 非 online 墙"
   不受影响(jaccard 仅 6%),但若 WALL-3 要精确归因 online,需再拆这 70%。
