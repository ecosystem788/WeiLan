# CORPUS-3 流 同槽替换 — Claude round-2 复审

权威判据仍为 `specs/M6B_crossdomain_corpus_3_design.md` §4。

Codex 第二判读发现 8 个冲突：1 条 abstract、7 条 physical。原句已从
`liu_labeled.jsonl` 移除，并以候选池中未使用句子按原槽同槽替换。第一轮 280 条审计证据
保留在 `liu_codex_review.jsonl`，不回写或掩盖。

## 你的任务

只审：

```text
corpus/crossdomain_m6b_3/liu_claude_round2_review.jsonl
```

共 8 条。请按整句语义独立填写：

```text
claude_judged_sense : physical | abstract | reject
claude_rationale    : 一句话整句理由
agreement           : true | false
status              : double_reviewed_passed | disputed
```

其中 `agreement = (claude_judged_sense == codex_judged_sense)`。不得以 `matched` 作为判据。
若任一条 disputed，继续同槽替换，不降线；8 条全通过后才允许把 replacement map 和当前
语料状态升为 final double-reviewed。
