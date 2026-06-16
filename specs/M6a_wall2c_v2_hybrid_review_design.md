# M6a-PERF-WALL-2c-v2-hybrid-review 设计(真实流翻转归因 + v2 形态裁决,只读)

状态:**考前申报(2026-06-15;先于实现/运行,用户授权设计;
2026-06-15 修订:据用户复盘分 A/B 两类归因、rank 牙分子域、裁决降级为"形态候选"不承诺拆墙)**。
归属:WALL-2c 第三步(**shadow → adopt-gate-review → v2-hybrid-review → v2-adopt**)。承
`specs/M6a_wall2c_adopt_gate_review_design.md`(V1 硬门全过但 `eligible_after_review=False`:
段3 受控世界抓到一个 **far-boundary 清晰义项乱翻**,机制=centroid 系统性抬高大簇分)、
shadow(`memory_store/wall2c_shadow.json`:真实流 130 个 `assign→异簇` + 337 个
`abstain→assign`,未归因)。本站**只读归因 + 形态裁决,不切主链、不入 run_all、不实现 V2**。

## 只问一个问题

> V1 的 centroid **大簇偏向**在真实流有多普遍?据此 v2 走哪种**形态候选**——
> **V2(centroid shortlist + exact refine)** / **hybrid(centroid 主判 + 边界兜底)** /
> **推翻"同源"假设**?

不实现任何 v2 主链;**不做 per-k 全成本曲线**(那是选定形态后 v2-adopt 的事)。只采集**裁决
形态候选所需的最小量**,让数据在三者间裁。

## 为什么这样做(房规:测先于建,不在错误假设上建 v2)

gate-review 在受控世界抓到**一个** far-boundary 大簇偏向暗坏(perturb_type_apple_company:
member-avg 正确归公司簇 苹果:1/0.481 → centroid 误归水果簇 苹果:0/0.555)。shadow 真实流
有 130 个 `assign→异簇`,**疑似同源但未证**。直接挑 v2 形态 = 在"130 个都是大簇偏向"的
**假设**上建造,违宪法二。先用 shadow 已有的真实流(零重跑流)归因,坐实或证否,再定形态候选。

**形态与 boundary 的硬约束(gate-review 已揭示)**:暗坏是 **far-boundary**(centroid 自信
翻错,margin 大)。**hybrid 的近边界兜底罩不住 far-boundary 暗坏**——若真实流翻坏多为
far-boundary,hybrid 出局,指向 V2 shortlist(靠 rank 把正确 winner 簇 recover 进 exact
refine)。这条约束让裁决不是口味问题,是数据问题。

## 两类翻转,两套归因(不可混用 rank)

真实流非 `same_type` assignment 分两类,**性质不同、归因量不同**:

### A. `assign→异簇`(member-avg 有 winner,centroid 翻到别簇)

member-avg 有明确 winner → 可问"member-avg winner 簇在 centroid 排序里第几名"。这正是
**V2 shortlist 能否 recover 原 winner** 的关键。每个采:

```text
member_avg_winner_cluster, member_avg_winner_count
centroid_winner_cluster,   centroid_winner_count
member_avg_winner_rank_in_centroid   # member-avg winner 在 centroid 打分排序的名次
centroid_margin = centroid top1 - top2   # near/far boundary
翻向更大簇? (centroid_winner_count > member_avg_winner_count)
surface 后果分层 (受控 42 句词表 vs Leipzig 噪声)
```

服务:① far-boundary 暗坏是否同源大簇偏向;② member-avg winner 在 centroid top-k 覆盖率
(= V2(k) shortlist + exact refine 能逐位 recover 正确 winner 的比例)。

### B. `abstain→assign`(member-avg 无 winner,centroid 抬某簇过 0.46 门)

member-avg **弃权,没有 winner → rank 不存在**。这不是"正确 winner 掉到第几名",而是
"centroid 把某簇抬过 0.46 弃权门,member-avg 原本没过门"。每个采:

```text
centroid_assigned_cluster, centroid_score, assigned_cluster_member_count
member_avg_best_cluster,    member_avg_best_score, best_member_avg_cluster_member_count
threshold_gap = 0.46 - member_avg_best_score   # member-avg 离门差多少
翻向更大簇? (assigned_cluster_member_count > best_member_avg_cluster_member_count)
surface 后果分层
```

服务:判 centroid 是否**系统性抬高大簇分越过弃权门**。**不参与 winner rank / top-k 覆盖**,
另走 threshold_gap 账。

## 裁决表(形态候选;本站只裁形态候选,不实现、不承诺拆墙)

```text
A 类(assign→异簇):
  若 多为 far-boundary + 翻向更大簇,且 member-avg winner 多落 centroid top-k(小 k):
    → V2(centroid shortlist top-k + exact member-avg refine)是下一形态优先候选。
      winner 在 shortlist 内则对 winner 簇逐位等价 member-avg、救回 far-boundary 暗坏。
      **本站只裁"V2 是否下一形态候选";V2 是否足够拆墙(非 winner 簇大头是否真省)留
      v2-adopt 的 per-k 成本证书——本站不承诺。**
  若 翻坏多为 near-boundary(centroid 不自信):
    → hybrid(centroid 主判 + near-boundary 退 exact member-avg 兜底)候选。
      (但 gate-review 暗坏是 far-boundary,本路预期不成立,除非真实流与受控不同。)
  若 非大簇偏向(别的机制)或 winner rank 长尾(小 k 覆盖不住):
    → 推翻"同源"假设,V2/hybrid 均不直接适用,另诊。

B 类(abstain→assign):
  若 也主要翻向更大簇 且 threshold_gap 小:
    → 支持"centroid 大簇抬分"机制(与 A 同源)。
  若 threshold_gap 大仍越门:
    → centroid 与 member-avg 分歧更深,V1 风险加重(非单纯边界敏感)。
```

## 范围(只此,不多做)

允许改动(实现阶段):

- 新增 `weilan/lab/wall2c_v2_hybrid_review_check.py`(只读归因诊断;**复用** shadow 的
  `compare_text`/`instrument_scheduler_shadow`/真实流装载,增量 = A/B 两类量采集 + 统计 + 形态裁决)。
- 本 spec 交付记录;实测后追加 `STATE.md`/`DECISIONS.md`/`logs/<当日>.md`。

禁止改动:

- **不切主链**、不改 `recall_type_assignment`/`working_frame`/`scheduler`/`kernel`/
  `role_rules`/`online_type`/沉积/复现门/竞争/校准参数/聚类判据。
- **不实现 V2/hybrid 主链**(本站只裁形态候选);不入 run_all;不引入主链新参数;
  不 numpy/ANN;不持久化 centroid;**不做 per-k 全成本曲线、不承诺"非 winner 簇大头已拆"**(留 v2-adopt)。

## 通过线(诊断站:问得到答案 + 有牙)

1. A 类四量(rank / 簇大小方向 / near-far boundary / surface 后果)与 B 类五量(threshold_gap /
   两簇 best score / 簇大小方向 / surface)对 130 / 337 翻转非空,统计出账。
2. 形态候选裁决依据明确(A 三路 + B 机制支持/加重),带数据支撑。
3. 落 `memory_store/wall2c_v2_hybrid_review.json` + 摘要,供 v2 形态拍板。
4. 自证有牙(见下)。

## 房规自证(强制,有牙;rank 牙分子域,不误咬)

- **归因不空洞**:存在 A 类翻转使 member-avg winner 簇 ≠ centroid winner 簇且簇大小可比。
- **rank 自洽(分子域)**:
  - 对 `assign→异簇`:`member_avg_winner_rank_in_centroid > 1`(必须;翻了才异簇)。
  - 对 `same_type` assign:rank 应为 1,**除非 tie / threshold 特例被显式记录**。
  - 对 `abstain→assign`:`winner_rank = null`,**不参与 top-k coverage**,只走 threshold_gap 账。
- **确定性**:同流同种子同归因输出。
- **变异牙**:伪造一个 A 类翻转的簇大小方向(大↔小对调)→ 大簇偏向占比统计必变,一致性检查必抓;
  把一个 `abstain→assign` 误塞进 winner-rank top-k 账 → 子域检查必抓。

## 不做(刀口)

不切主链、不实现 V2/hybrid、不改任何器官语义、不入 run_all、不引入主链新参数、不持久化
centroid、**不做 per-k 全成本曲线、不承诺拆墙比例**、不报绝对秒数承诺。

## 待拍(本站后,用户裁)

1. 据形态候选裁决立下一站:`WALL-2c-v2-adopt`(若 V2 shortlist;含 k 选定 + 逐位等价证书 +
   **per-k 成本证书证明拆墙** + centroid 持久化 vs 读活 former)或 hybrid 实现或另诊。
2. surface 后果分层若显示受控词翻转为零(全落噪声),则 V1 在真实能力面**实际无害**这一
   可能性须如实记录——可能反过来松动"V1 不 adopt"(留拍,不在本站定)。

## 交付记录(2026-06-15)

### 改动文件清单

- `weilan/lab/wall2c_v2_hybrid_review_check.py`:新增只读归因诊断(不入 run_all)。复用
  shadow 的 `current_score`/`centroid_score`/`decide`/`flip_category`,自组装 scored 列表算
  member-avg winner 在 centroid 排序的 rank。A/B 两类分采(A=assign→异簇 走 rank + 簇大小方向
  + near/far boundary;B=abstain→assign 走 threshold_gap + 簇大小方向);A 类牙条件化(小样本
  SKIP、full≥2k 无 A 则 FAIL)。
- `memory_store/wall2c_v2_hybrid_review.json`:默认 2k 输出(gitignored)。
- 本 spec 交付记录;`STATE.md`/`DECISIONS.md`/`logs/20260615.md` 补测量与裁决。

### run 命令与摘要(诊断站,不入 run_all)

`python -u -m weilan.lab.wall2c_v2_hybrid_review_check`(默认 2k,**单独跑**)PASS。A 类
assign→异簇 n=129:**to_larger=0.969**、**far_boundary=0.155**、**controlled=1**、winner_rank
top2=0.659/top3=0.829/top5=0.946。B 类 abstain→assign n=335:to_larger=0.400、controlled=4、
gap_mean=0.026。机器裁决 **`hybrid_candidate`**。三牙 + 两自测绿,determinism PASS。

### 变异演练输出

- `size_direction_tooth`:对调一个 A 翻转的簇大小方向 → `to_larger_ratio` 必变。
- `subdomain_tooth`:把 abstain→assign 塞进 winner-rank 账(rank=1)→ 子域检查必抓。
- `rank_subdomain`:assign→异簇 rank 必 >1、abstain→assign 不带 rank,实测全合。

### 核心发现(两个反预期)

1. **gate-review 的 far-boundary 暗坏是少数派**。受控抓到的 perturb_type_apple_company 是
   far-boundary,据此曾预期真实流 far-boundary 主导。实测**反**:129 个 assign→异簇 仅 15.5%
   far-boundary,**84.5% near-boundary**。大簇偏向坐实(96.9% 翻向更大簇),但绝大多数是
   centroid 在边界**不自信**地翻——**hybrid 的 near-boundary 兜底正好罩这 84.5%**,
   far-boundary 暗坏只占 15.5%。winner-rank:top-3 覆盖 82.9%、top-5 才 94.6%(V2 shortlist
   要 k=5 才够,故机器裁决落 hybrid 而非 V2)。
2. **翻转几乎全落噪声 surface,V1 真实能力面近乎无害**。129 A 仅 1 个受控词、335 B 仅 4 个,
   其余全是 Leipzig 噪声 surface。recall assignment 不进三库(gate-review 投毒牙已证),噪声
   surface 翻转**无消费者**。**诚实标注**:受控词翻转少**部分因 Leipzig 新闻词汇不碰受控词**
   (红/咬/苹果),非纯因门——与 M5c "同位竞争 0 部分因词汇不重叠"同口径;受控词在真实流大量
   出现的压力测试属 M6。

### 未决问题(adopt 裁决重开,用户拍板)

机器裁决 hybrid_candidate,但 surface 后果分层把局面**翻回 adopt 决策本身**。三路:

- **A. adopt V1(后果论)**:大簇偏向虽真,几乎只翻无人读的噪声 surface;受控面 M3d 9/M4b 4/4
  已过。接受噪声翻转(无消费者)。**风险**:Leipzig 不碰受控词的局限未消(M6 才测)。
- **B. hybrid**:centroid 主判 + near-boundary 退 exact member-avg 兜底,罩 84.5% near 翻坏;
  剩 15.5% far-boundary 仍可能漏(但几乎全噪声)。比 A 保守。
- **C. V2 shortlist**:top-5 覆盖 94.6%(top-3 仅 82.9%),k 偏大、exact refine 成本待 v2-adopt
  per-k 证。最稳最重。

推荐先在 A/B 间定(C 的 k=5 偏重);最终用户拍板。
