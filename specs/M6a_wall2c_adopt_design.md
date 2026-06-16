# M6a-PERF-WALL-2c-adopt 设计(V1 centroid 切主链:动 recall 语义,带强护栏)

状态:**考前申报(2026-06-15;先于实现/运行,用户授权设计)**。
归属:WALL-2c 第四步(终):**shadow → adopt-gate-review → v2-hybrid-review → adopt**。承
v2-hybrid-review(用户裁决 **A:adopt V1**)、gate-review、shadow。
**本站是 WALL-2c 第一次切主链,动 recall 打分语义,故带最强护栏。**

## 做什么

把 `recall_type_assignment` 的嵌入聚合从"逐 member cosine 再平均"改为"对 cluster centroid
一次 cosine"(V1,零新校准参数):

```text
旧(member-avg): score = mean_m [ W_EMB·max(0,cos(occ, m)) + W_SYM·jaccard(occ.ctx, m.ctx) ]
新(V1 centroid): score = W_EMB·max(0,cos(occ, centroid)) + W_SYM·mean_m jaccard(occ.ctx, m.ctx)
                 centroid = mean_m(member vectors) = OnlineCluster.vector_sum/count
```

W_EMB/W_SYM/阈值 0.46 全沿用,**不引入任何新参数**。

## 裁决口径(钉死,验收照此读)

> **V1 adopt 是当前 consumer boundary 下的性能优先裁决,不是 centroid 语义优于 member-avg 的
> 理论结论。** 本次只切 embedding recall scoring(member-avg embedding → centroid embedding);
> symbolic avg-jaccard 保留;member-avg seam 保留;**未来 assignment 被消费者读取时,必须重开
> adopt gate。**

## 为什么 adopt V1(承裁决,不复议)

- **历史链条(不漂)**:gate-review **机器门过**(M3d 9 / M4b 4 / 三库解耦投毒牙)**但因受控
  far-boundary 暗坏 `eligible_after_review=False`、未直接 eligible**;**v2-hybrid-review** 后续把
  真实流风险重新归因——far-boundary 暗坏是少数派、翻坏几乎全落无消费者噪声 surface(受控词
  A=1/B=4),用户**据此**裁 adopt V1。**勿读成 gate-review 本身允许 direct adopt。**
- v2-review 实测:129 A 翻坏 84.5% near-boundary,recall assignment 不进三库故噪声翻转**无消费者**;
  B/C(hybrid/V2)罩住的几乎是无害噪声翻转,为之建双路径/shortlist 属过度设计(宪法二)。**V1 拆
  embedding 墙最彻底,用户裁 A。**
- **重开门约定(立约,不可丢)**:`assignment flips are harmless only under the current consumer
  boundary; if future readout/output/self-observation consumes FrameResult.assignments, this
  adoption must be re-reviewed`。adopt 后此约定入 DECISIONS,投毒牙留在回归网作哨兵。

## 拆墙范围(诚实界定:拆 embedding 主体,symbolic 残留待 probe)

V1 公式 **symbolic 项保持精确 avg-jaccard(仍遍历 member)**,只 embedding 项变 centroid。故:

- **拆掉**:recall 的 embedding cosine member-explosion(per member → per centroid,O(1)/cluster)。
  WALL-2c3 实测 embedding(centroid 侧)是 recall/online 热的大头、jaccard 是支流(~6%)。
- **未拆(诚实)**:symbolic jaccard 仍 O(member)。**adopt 后用 `wall2_recall_cost_probe` 复测**:
  若 jaccard 残留升为新瓶颈,另立 symbolic 有界签名站(WALL-2c3 已留此口);本站不假装全拆、
  不做 symbolic 签名。
- **硬边界(验收照此读)**:本站 adopt 的性能收益**只对 embedding cosine 成立**;若 symbolic
  avg-jaccard 在 adopt 后浮成 recall 主墙,**不视为本次失败**,而是进入 symbolic bounded
  signature 后站。**勿读成"member-explosion 已完全消失"**——是 embedding 主干爆炸被切、
  symbolic 残留待 probe。

## centroid 来源:持久化进 type_store(不读活 former)

gate-review 段0 证明 former 的 `vector_sum/count` O(1) 可达且 resume 逐位一致、每个 type_record
经 member_refs[0] O(1) 映射到 centroid(missing=0)。但 `recall_type_assignment` 是独立函数、
冷启动只读 type_store(former 是 scheduler 运行时对象)。故 **recluster 落盘时把每簇 centroid
写进 type_store**(type_store schema 升级):

- recall 读 type_store 即得 centroid,O(1),**不在热路径现算、不遍历 member 重 embed**(否则假拆墙)。
- 确定性:centroid = vector_sum/count,REAL 往返;冷读逐位一致(沿用 store checksum 防篡改)。
- 盘开销:每簇一个 384 维向量,**簇数 << member 数**(former member 向量本就不序列化),增量可控。
- member_occurrences 仍保留(member-avg 精确复算 seam 需要,见红线 6)。

## 强护栏(切主链,最强一档)

| 护栏 | 判据 | 防 |
|---|---|---|
| M3d 召回 LOO | centroid 下 ≥ 8/10(gate 已 9) | 多义召回不塌 |
| M4b 同句异史 | centroid 下 4/4 非失败 + ≥2 强 | 前文改变后文不塌 |
| 30/36 考卷 | 逐题不变(竞争驱动、不读 assignment) | 受控能力地板 |
| M5 问答 | 22 题逐题不变(读沉积胜者) | 言语面不变 |
| sem/stream 两库 | 切主链后 backend-load 逐位不变 | 解耦实证(非声明) |
| type_store | member/cluster 结构逐位不变,**仅新增 centroid 字段**;centroid 冷读一致 | 持久化不腐蚀类型 |
| member-avg seam | `recall_use_member_avg=True` 精确复刻旧 member-avg(逐位) | 红线 6 可复算 |
| **真实流地板(`--profile`,不入默认 run_all)** | 0/5k/10k 真实流 30/36(member-avg 与 centroid 各跑) | PROFILE-DRIFT-1 式规模腐蚀 |

**分层(防回归网泥沼)**:前 7 条轻量护栏入默认 `run_all`;**第 8 条 5k/10k 真实流地板 + 拆墙
观测由 `wall2c_adopt_check --profile` 单独触发,不入默认 run_all**。

## 范围(只此)

允许改动:

- `weilan/memory/working_frame.py`:`recall_type_assignment` 改打 centroid(默认),保留
  member-avg seam;读 type_store 的 centroid。
- `weilan/memory/type_clusters.py` / `store.py` / `storage_backend.py`:type_store schema 加
  centroid 持久化(确定性 + 冷读 + 防篡改)。
- `weilan/runtime/scheduler.py`:recluster 落 centroid 进 type_store。
- 新增 `weilan/lab/wall2c_adopt_check.py`:**前 7 条轻量护栏入 run_all**;**5k/10k 真实流地板 +
  拆墙观测由 `--profile` 触发,不入默认 run_all**。更新受影响检查。
- 交付记录;实测后 `STATE.md`/`DECISIONS.md`/`logs/<当日>.md`。

禁止改动:

- **不碰** `kernel` 动力学 / `role_rules` / 沉积 / 复现门 / 竞争 / `online_type` 聚类算法 /
  校准参数 / 聚类判据 0.46。只动 recall 取数(centroid)与持久化。
- 不做 V2 shortlist / hybrid / symbolic 签名 / numpy 新刀(symbolic 残留另站);不报绝对秒数。

## 通过线(切主链:等价/偏移证 + 拆墙观测 + 强护栏 + 变异)

1. 前 7 条护栏入 `run_all` 全绿(M3d/M4b/30-36/M5/sem-stream 零位移/type_store 仅加 centroid/
   member-avg seam 逐位);**真实流地板 0/5k/10k 由 `--profile` 跑**。
2. centroid 持久化冷读逐位一致、防篡改(篡改 centroid 行被 checksum 抓)。
3. 拆墙观测(`--profile`):adopt 后 `wall2_recall_cost_probe` 显示 embedding 相似度调用/帧从
   member 数级降到 cluster 数级(不报绝对秒,只证复杂度降);jaccard 残留如实记录。
4. `run_all --all` 全绿(回归网只增:wall2c_adopt_check 轻量护栏层);5k/10k 地板不入默认 run_all。
5. 变异:把 centroid 退化成 member-avg 克隆 → 等价检查须能分辨(否则白切);篡改持久化 centroid
   → 冷读防篡改必抓;关掉 member-avg seam → 复算检查必失效(证 seam 承重)。

## 待拍(adopt 后)

1. symbolic jaccard 残留若成新瓶颈 → symbolic 有界签名站(WALL-2c3 已留口)。
2. WALL-3(online centroid/向量算术 churn)按 WALL-2c3 重框推进。
3. 重开门哨兵长驻:任何将来消费 `FrameResult.assignments` 的输出/自观察层,触发本 adopt 复审。

## 交付记录(实现后补)
