# M6a-PERF-WALL-1b-2a 设计(回看深度探针:用数据定 active window W)

状态:**考前申报(2026-06-14,用户裁定三小步路线。先于代码。待过目)**。
归属:WALL-1b-2 的**第一小步(测先于建)**。总纲 specs/M6a_perf_wall_design.md;
承 specs/M6a_wall1b_delta_stream_design.md 的 WALL-1b-2 节(active window W 标"待拍")。
**只测不改,不入 run_all,不动 scheduler / 不外部化 / 不碰任何主链。**

## 路线确认(用户裁定,2026-06-14)

WALL-1b-2 拆四小步,刀口清楚,不缠毛线兽:

- **1b-2a(本站)**:回看深度探针,先量 W。
- **1b-2b**:M4a 四锚改 backend-level,纯重构、零行为变化(还 raw-json diff 旧债)。
- **1b-2c**:texts/token_layers 外部化 + active window,保守只动最大 RAM 占用。
- **1b-2d**:recurrence 外部化(单独成站,直接碰 M3e 复现门,不与 texts 绑死)。

## 为什么先测 W:W 是安全边界,不是调参

active window W = runtime RAM 常驻的最近帧数。**浅了会漏历史**(召回/复现/恢复缺数据,
破语义);**深了只是保守**(不破语义,但省不下内存)。所以 W 的下界由"机制实际需要
回看多深"硬约束,不能拍脑袋。spec(wall1b_delta_stream)已写明 W 按 M4b 召回 / M4c
复现门 / M4a resume 回看深度定,当前"待拍"——本站就是把"待拍"换成"实测"。

## 探针要回答的四问(用户给定)

1. **M4a resume / no-future-leak 实际需要回看多少帧**(冷启重建 + 无未来泄漏)。
2. **M4b 同句异史的召回翻转需要多远历史**(翻转证据最老到第几帧)。
3. **M4c / M3e distinct source recurrence 需要访问哪些老引用**(复现门按 distinct
   source count 算,跨多深历史)。
4. **若只保留 texts/token_layers 最近 W 帧、其余按需 query,哪些路径会缺数据**。

## 测量框架:每次 history-reach 记 (当前帧 n, 访问的老 index/ref, 机制标签),分两类

探针对真实流逐帧 instrument,**拦截一切对历史的访问**,每次记 `当前帧 n`、`被访问的
旧 index 或 ref`、`回看距离 = n - old_index`、`机制标签`、以及**分类**:

- **resident(需常驻 window)**:前向、recency 敏感、必须在 RAM 才能即时跑的访问。
- **on-demand(可按需 query)**:冷启重建(顺序流式)、recluster(随机老 index)、
  recurrence-by-key(按 key 取全集)——这些可由 sqlite query 满足,不必常驻。

**W 只由 resident 类的 observed_max_depth 约束**;on-demand 类深度只决定 1b-2c
必须提供的 query 接口形状,不进 W。

## 代码读出的假设(探针须实证 / 可证伪,不预判死)

读 scheduler.py 得到以下**待验证假设**(探针若实测推翻任一条,如实记录,W 口径随之改):

| 路径 | 代码事实(scheduler.py) | 预期分类 |
|---|---|---|
| 前向 `step()` | 用 `_profiles`(增量)/`_recurrence_table`(计数)/`records`/`type_records`/`member_occurrences`,**不索引 `self.texts[past]`/`token_layers[past]`** | resident 深度≈0(只当前帧) |
| 冷启重建 | `__init__` 顺序重放全 `token_layers` 重建 `_profiles`+`_online`(行 140–152) | on-demand,顺序流式全历史 |
| `recluster()` | 读 `self.texts[i]` 任意老 i(行 354) | on-demand,随机老 index |
| M4b 召回 | `build_working_frame(...member_occurrences...)`,member 自带 `sentence_text`,不读 `self.texts` | 经 type_store,非 texts 目标 |
| M3e/recurrence | `_recurrence_table` + `distinct_source_count(record)` 走 `recurrence_refs[key]`+lineage | on-demand,按 key 全集(1b-2d) |

**核心可证伪点**:若前向路径实测真去读了 past texts/token_layers(假设 1 被推翻),
W 必须按那个实测深度抬高——探针的价值正在于咬死这一条,不靠人嘴。

## 探针怎么跑

- **语料**:默认真实 Leipzig 确定性切片(同 perf_smoke 口径,可 `--frames` 调规模),
  叠加受控 M4b 同句异史场景 + M4c/M3e 复现场景(复用既有 check 的场景源,保证翻转/
  过门真的发生,否则深度测不出)。
- **手段**:instrument 包装 `self.texts` / `self.token_layers` / `self.recurrence_refs`
  / `member_occurrences` 的读取(只读拦截,不改值;语义逐位不变,带"包装前后结果
  逐位一致"自证),逐帧累计访问轨迹。冷启重建、recluster、step、召回、recurrence
  四条路径分别打标签。
- **输出**:`memory_store/wall1b2a_lookback.json`(gitignored 诊断物)+ 控制台摘要:
  每机制 `observed_max_depth`、`resident/on-demand` 分类、四问各自答案、是否出现
  "无界/全历史"判定。

## W 口径(用户裁定,本站只产 observed_max_depth,不定最终 W)

`W = max(observed_max_depth_resident, minimum_floor)`,安全余量另加。

- `observed_max_depth_resident` 由探针实测(resident 类回看最深帧距)。
- `minimum_floor`:保守地板,**待拍**(探针后用户裁;候选口径 = 对齐
  PERSIST_INTERVAL=10 / RECLUSTER_INTERVAL=50 这类已有节律,不引入新魔数)。
- **不在本站拍固定 W**;本站只交 observed_max_depth + 分类证据,W 与 minimum_floor
  留 1b-2c 开站前用户裁定。

## 通过线(可证伪;诊断站,判据看"问得到答案 + 探针有牙",非回归绿)

1. **四问各有答案**:每问给一个 `observed_max_depth`(或显式"无界/全历史"判定)
   + resident/on-demand 分类,非空。
2. **探针有牙(变异自证)**:注入一条"前向路径读 past texts[n-k]"的坏路径,探针
   **必须抓到并把 resident 深度抬到 k**;不抓到 = 探针空洞,判失败。
3. **包装语义零位移**:instrument 包装前后,真实流的 records/stream/type 冷读逐位
   一致(只读拦截不得改值);否则探针污染被测对象,判失败。
4. **确定性**:同流同种子,`observed_max_depth` 与轨迹逐次一致。
5. **诊断物落盘**:json + 摘要可复读,供 1b-2c 引用。

## 不做(刀口)

不改 scheduler;不外部化任何 store;不动 run_all;不碰 M3e 复现门语义 / role_rules /
WIR / kernel / online_type;**不在本站定最终 W 与 minimum_floor**(数据先行,裁决留
1b-2c 开站)。不顺手起完整 WALL-1b-2 大 spec(用户明令)。

## 待拍残点(交 1b-2c 开站前)

1. `minimum_floor` 口径与数值(对齐既有节律,探针后裁)。
2. W 安全余量倍数。
3. on-demand 类的 sqlite query 接口形状(由探针实测的 recluster / 冷启 / recurrence
   访问模式定,归 1b-2c/1b-2d 设计,不在本站建)。
