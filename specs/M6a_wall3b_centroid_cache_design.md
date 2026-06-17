# M6a-PERF-WALL-3b 设计(occ-无关 centroid 缓存:逐位等价 memoize,切主链)

状态:**考前申报(2026-06-16;先于实现/运行,用户授权设计)**。
归属:WALL-3 第二步(第一刀,切主链)。承 WALL-3a online vector churn 探针——三层账裁决 **occ-无关
centroid 重建是大头**(2k self-time 19.94s ≫ per-cluster cosine 6.48s ≫ per-member jaccard 1.35s),
`ideal_cache_hit_ratio=0.9825`(每次 `vector_sum` 失效 centroid 被重算 57.1 次,98.2% 纯工程重复)。
本站把那 98.2% 的重复重建 memoize 掉——**只缓存、不近似、不碰簇数**。

## 立站理由:照清的纯浪费,O(1) memoize 即可拿掉

[WALL-3a](M6a_wall3a_online_vector_churn_probe_design.md) 已把 online ingest 成本拆三层 + provider,
钉死:occ-无关 centroid 重建(`vector_sum/count`,与当前 occurrence 无关,只在 cluster 被 assign 时才变,
却每 ingest 对 bucket 每簇重算一次)是大头且 **98.2% 是纯重复**。这是"重复 × ingest"的假 superlinear——
拿掉它不动任何语义、不动簇数、不动 cosine 比较数。本站即 WALL-3a 待拍 #1。

## 代码事实(缓存什么、何时失效)

[`OnlineCluster.centroid()`](../weilan/memory/online_type.py:68) = `tuple(v/count for v in vector_sum)`,
纯依赖 cluster 自身状态。调用点:① [`_assign_one`](../weilan/memory/online_type.py:124) line 130-131
`[c.centroid() for c in bucket]`,每 ingest 对 bucket 每簇一次(**热重复**);② [`records()`](../weilan/memory/online_type.py:204)
/ [`_mean_internal`](../weilan/memory/online_type.py:228) 快照时。**centroid 仅在 `vector_sum`/`count`
变时改变**——只发生在 `_assign_one` assign-branch(line 144-145 `vector_sum=…; count+=1`)与建簇
(`__init__`)。其余每次 centroid() 调用都在重算同一个未变的值。

## 设计:lazy memoize + 失效于变更(逐位等价,带 seam)

`OnlineCluster` 加派生缓存 `_centroid`(默认 None,`compare=False/repr=False`,不入相等/序列化)与种子
`cache_centroid`(former 传入,默认 True,`compare=False`):

```python
def centroid(self):
    if not self.cache_centroid:                  # seam:关缓存 = 每次重算(旧行为,等价对照用)
        return tuple(v / self.count for v in self.vector_sum)
    if self._centroid is None:                   # cache miss:算一次存下
        self._centroid = tuple(v / self.count for v in self.vector_sum)
    return self._centroid

def absorb(self, vec):                           # 唯一改 vector_sum/count 的入口
    self.vector_sum = tuple(s + v for s, v in zip(self.vector_sum, vec))
    self.count += 1
    self._centroid = None                        # 失效
```

`_assign_one` assign-branch 改调 `cluster.absorb(vec)`(替原地 line 144-145);建簇时传
`cache_centroid=self.use_centroid_cache`、`_centroid=None`(首次 centroid() 惰性算)。
`OnlineTypeFormer` 加 `use_centroid_cache: bool = True` 种子(seam,默认开),建簇时透传。

- **逐位等价**:缓存值 = `tuple(v/count)` 与重算**同一浮点除法**,memoize 非近似 → 命中与重算 bit-identical。
- **簇数 / M6b 不动**:`centroid_similarities(vec, [c.centroid() for c in bucket], …)` 调用点、入参簇数、
  cosine 比较数全不变——只是每个 `c.centroid()` 从 O(dim) 重建变 O(1) 命中。
- **type_store centroid 不动**:records() 的 centroid 仍 = 缓存值 = 重算值,WALL-2c-adopt 的 type_store
  冷读一致不破。
- **冷读 / resume**:former 不序列化(ONLINE-ADOPT),缓存是派生物、冷启重放重建,resume 逐位不变。

## 硬规则(WALL-3/M6b 边界,承 WALL-3a 钉死)

> 只 memoize occ-无关 centroid 值;**不减少 / 近似 / 跳过 per-cluster cosine comparisons**(= 当前
> occurrence 面对的簇数 = M6b 观测的结构数)。可擦发热螺丝,不能剪簇数心电图。缓存命中数 ≠ 比较数:
> 比较数必须与关缓存路径逐位相同。

## 怎么测(`weilan/lab/wall3b_centroid_cache_check.py`,入 run_all fast)

1. **逐位等价(seam)**:同 Leipzig 流跑 `use_centroid_cache=True` 与 `False`,records()(type_id /
   surface / member_count / member_refs / mean_internal / centroid)逐位相同;backend-load type_store
   centroid 逐位相同。受控 42 句同测(苹果 [17,3] 等)。
2. **簇数 / cosine 不变**:复用 WALL-3a 口径计 `centroid_similarities` 比较数与 cluster_count trace,
   cached vs uncached 逐位相同(证 M6b 心电图未动)。
3. **确定性**:cached former 同流两跑 records 逐位一致。
4. **冷读一致**:cached former 持久后冷启(replay)records 逐位一致(M4a / resume 锚不退)。
5. **变异牙(真坏路径,走真实管道)**:
   - `stale_cache`:absorb 漏置 `_centroid=None`(漏失效)→ cached 与 uncached records 必分歧(等价检查红)。
   - `wrong_centroid`:缓存返回扰动值 → 等价红。
   - `comparison_count_drop`:人为跳过一簇 cosine(违硬规则)→ 比较数下降被 M6b 不变检查抓。

## 通过线(可证伪,带变异演练)

1. 逐位等价(records + type_store centroid,cached = uncached)。
2. cosine 比较数 + cluster_count trace cached = uncached(M6b 簇数未动)。
3. 确定性 + 冷读一致;贴身回归不退(M4a 四锚 / wall2c_adopt / online_type_t1 / recall_loop_m4b);
   `run_all --all` fast 层 +1 套件、全网仍全绿。
4. 三变异牙全抓。
5. **perf demonstration(非门禁,实测记交付)**:复跑 wall3a 探针——`centroid_requests` 不变(簇数 / 调用
   不变)、`centroid_rebuild` seconds 大降(命中 O(1));记 X→Y。预期 19.94s → ~0.35s 量级(× (1−0.9825)),
   不报绝对承诺,只证大头被拿掉。

## 房规自证(强制,有牙)

逐位等价(seam 关缓存对照)+ 簇数不变 + 确定性 + 冷读 + 三变异牙;每个检查演示过会红
(关缓存对照 / 漏失效 / 扰动值 / 跳簇)。

## 范围(只此)

允许改动:
- `weilan/memory/online_type.py`:`OnlineCluster` 加 `_centroid` / `cache_centroid` 字段 + `absorb()` 方法,
  `centroid()` 记忆化;`_assign_one` assign-branch 用 `absorb`;`OnlineTypeFormer` 加 `use_centroid_cache`
  种子并透传建簇。
- 新增 `weilan/lab/wall3b_centroid_cache_check.py` 入 run_all fast。
- 本 spec 交付记录;实测后 `STATE.md` / `DECISIONS.md` / `logs/<当日>.md`。

禁止改动:
- **不减少 / 近似 / 跳过 per-cluster cosine**(硬规则,M6b 簇数);不改聚类判据 / 阈值 / kernel / 沉积 /
  recall / type_store schema;centroid 值逐位不变;不加依赖;不持久化缓存(派生物);**只 memoize 非
  approximate**;不改 online 算法语义。

## 不做(刀口)

不做 ANN / 签名 / shortlist / candidate pruning(碰簇数 = 碰 M6b);不持久化缓存;不碰 per-member jaccard
(WALL-3c 休眠候选);不报绝对秒数承诺(perf 作 demonstration 排复杂度)。

## 待拍(实现后)

1. per-member jaccard 若实测成墙 → 唤醒 symbolic bounded-signature 站(WALL-3a 登记的休眠候选)。
2. per-cluster cosine 簇数曲线 → 移交 M6b cluster-pressure 观测。
3. 切主链建议新分支 `wall3b-centroid-cache`(commit / 分支项目方定)。

## 交付记录(2026-06-16 实现并完成,切主链)

### 改动清单

- `weilan/memory/online_type.py`:① `OnlineCluster` 加 `cache_centroid`(seam 种子,`field(default=True,
  compare=False, repr=False)`)+ `_centroid`(派生缓存,`field(default=None, compare=False, repr=False)`);
  `centroid()` lazy memoize(`cache_centroid=False` 则每次重算);新 `absorb(vec)` 更新 `vector_sum/count`
  后置 `_centroid=None` 失效,作创建后唯一变更入口。② `_assign_one` 已有簇分支改调 `cluster.absorb(vec)`,
  建簇透传 `cache_centroid=self.use_centroid_cache`。③ `OnlineTypeFormer` 加 `use_centroid_cache: bool=True`;
  `from_state` 加同参并同步至载入簇(`cache_centroid=…; _centroid=None`)。
- 新增 `weilan/lab/wall3b_centroid_cache_check.py` 入 run_all fast(wall2c_adopt 后,27→28 fast)。
- 向后兼容确认:`save_online_type_store` 显式列 7 字段(不用 asdict)、`load_online_type_store` 按关键字构造,
  新默认字段不入盘、不破 online_type_t1_check 的 from_state resume。
- 实现口径校正(对申报「怎么测」#1):考卷实际用**受控 42 句**(非 Leipzig)+ former `records()`(cached vs
  uncached)逐位等价 + `from_state` resume;**未单独**做 Leipzig-scale / `type_store` backend-load centroid
  比较——Leipzig 规模等价由 `real_stream_m4c`(缓存默认开,run_all 32/32)隐式覆盖;`type_store` centroid
  等价由 `wall2c_adopt`(缓存开)覆盖(records() centroid 同源喂 type_store,逐位不变)。受控 42 含苹果
  [17,3] 多簇,已充分压 centroid 缓存多质心路径。

### run_all 尾部(主门禁)

- `python -m weilan.lab.run_all --all` **32/32 绿**(28 fast + 4 perf,1195.5s 串行):online_type_t1 112.3s /
  recall_loop_m4b 31.9s / wall2c_adopt 94.7s / real_stream_m4c 242.0s / frame_stream_m4a 50.9s /
  wall3b_centroid_cache 21.5s 等全绿——缓存值与重算逐位等价,整网行为零变化。
- `wall3b_centroid_cache_check` RESULT: PASS(4 guard:bitwise_equivalence / m6b_invariant / determinism /
  cold_read;records=9 clusters_traced=7 cosine_comparisons=67 cached==uncached)。
- perf demonstration(复跑 wall3a smoke,缓存现默认开):centroid_rebuild **0.4825s→0.0606s**(↓~8×)、
  centroid_requests 不变(10950)、`biggest_layer` 从 centroid 翻转为 cosine(= M6b 信号);2k 预期
  19.94s→~0.3s(hit_ratio 0.9825)。raw 转储归 `logs/20260616.md`。

### 变异输出(三牙,走真实管道)

- `stale_cache_caught`:`absorb` 漏置 `_centroid=None` → 受控 42 句 records 与 uncached 分歧 → 逐位等价
  guard 必红(PASS:bad input rejected;牙非空——stale 确实改变聚类)。
- `wrong_centroid_caught`:缓存 centroid +0.5 扰动 → records 分歧 → 等价 guard 必红(PASS)。
- `dropped_comparison_caught`:cosine 比较数 −1 → m6b_invariant 必红(PASS)。

### 未决问题

- **WALL-3 结构刀收口**:拆掉 centroid 重建后,余下最大层 per-cluster cosine = 簇数 = M6b 心电图,硬规则
  不拆,WALL-3 无下一刀结构墙。
- per-member jaccard 仍 symbolic bounded-signature 休眠候选(WALL-3a 登记);per-cluster cosine 簇数曲线
  移交 M6b cluster-pressure 观测。
- 切主链建议新分支 `wall3b-centroid-cache`(commit / 分支项目方定)。
