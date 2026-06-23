# CORPUS-3 流 核标 — Codex 第二判读（interrater）

权威工单：`specs/M6B_crossdomain_corpus_3_design.md`（§4 核标纪律）。
站点：`M6B-CROSSDOMAIN-CORPUS-3`（surface-swap 重建，target surfaces = 力 / 流，char 级生文本）。

## 你的任务

对 `liu_codex_review.jsonl` 的 280 条 `流` 候选做**独立第二判读**。Claude 第一遍已判
（`claude_judged_sense` 可见）；你可**遮住该列盲判**以保独立性，也可对其复核/异议。每条填：

```text
codex_judged_sense : physical | abstract | reject
codex_rationale    : 一句话理由
agreement          : true | false   （= codex_judged_sense == claude_judged_sense）
```

整句判据，`matched` 仅检索线索、不作判据（宪法第 3 条）。

## 判据（spec §4）

- **physical**：`流` 承担**具体物理流**——水流/河流/气流/电流/对流/洋流/急流/涡流/血流/流速 等
  真实流动（含气象 寒流/暖气流 的物理冷暖气团）。
- **abstract**：`流` 承担**可解释的抽象流**——主流/潮流/物流/流通/资金流/现金流/信息流/客流/流向
  等趋势·流通·资本·物流义。
- **reject**：比喻（经济寒流、爱的暖流、生活是河流、踏进同一条河流）、成语（似水流年、行云流水）、
  误匹配（`对流媒体`=对+流媒体）、`流` 黏着于非流义词（流氓/流浪/流泪/流行/交流）、露骨或暴力内容、
  歧义（如 `人流`）。

## 第一遍结果（供对照，非定论）

```text
physical 116 / abstract 116 / reject 48（总 280）
```

每义只需 **75 learning + 25 probe = 100 clean**；两义各 116，留有余量供你否决 + 多样性挑选。

## 重点复核（Claude 自认最不稳处）

1. **`流程` 判 abstract**（约 15 条）：流程=工作流/流程，是最弱的“抽象流”（`流`偏序列义）；
   请判其是否可解释为抽象流，还是退化“程序”应 reject。
2. **`客流 / 车流` 判 abstract**：人/车流量度量；Claude 收了 客流/车流、否了 `人流`（歧义）。请统一口径。
3. **边界 physical**：网瘾电击“电流通过脑部”、喜剧天气“暖气流相遇”、印度“寒流”冷潮——是否算干净物理。
4. **reject 列**：确认比喻/暴力/露骨各条无误杀。

## 产出与下一步

填完即为 interrater 证据。零冲突（或冲突经同槽替换解决）后：
`build` 升 provisional→final → `crossdomain_corpus_m6b_3_check` 绿 → 重冻 PREFLIGHT-1 → OBSERVATION-2 续。
力 + background 沿用 CORPUS-2 不变，本轮只换入 `流`。
