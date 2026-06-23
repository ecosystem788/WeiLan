# M6B-CROSSDOMAIN-CORPUS-3 设计（surface-swap 重建：力 / 流，char 级生文本）

状态：**completed / final double-reviewed（2026-06-23）**。

归属：

```text
M6B-CROSSDOMAIN-CORPUS-2（final）
→ M6B-OVERMERGE-PREFLIGHT-1（preflight_ready）
→ M6B-OVERMERGE-OBSERVATION-2（blocked：target surface 结构 不可观察）
→ M6B-CROSSDOMAIN-CORPUS-3（本站，surface-swap 重建）
→ 重冻 PREFLIGHT-1 → OBSERVATION-2 续
```

## 0. 为什么重建（裁决见 DECISIONS 2026-06-23）

OBSERVATION-2 动工时撞 blocker：CORPUS-2 文本是无空格生文本、char 级分词，多字面 `结构`
碎成 `结`/`构`，系统建不出 `结构` 簇（力 单字正常）。route A（jieba 重切）被证伪——jieba 把
`力` 溶进复合词（physical 18/75、abstract 14/75 才独立），且 CORPUS-1 的 力 可观察靠的是
Leipzig 源预切（非 jieba）。深层事实：`力`（黏着单字语素）与 `结构`（自由词）不是一类，
**没有 label-clean 可复现的分词器能同时把两者当干净同形 surface**。

采纳路线：**保 char 级生文本 + 力，退役 结构，换单字同形词 `流`**。供给预检（只读，token 级）：
`场` 不过（physical 245 raw，几乎全是 磁场=气场比喻/风电场/场强误匹配，波动型枯竭）；
**`流` 通过**（去重 token 级 physical 840 / abstract 9347，抽检 ~80% 真物理）。

## 1. 一句话目标

在不改 tokenizer/lexicon/scheduler/online former 的前提下，重建 char 级生文本同形语料：
target surfaces = **力 / 流**，每 surface×sense 75 learning + 25 probe，整句核标 + Codex 双审，
使 `力` 与 `流` 在当前 char 级管道下**都能成系统簇**；`结构` 退役、`压力`/`波动` 续 deferred。

## 2. surface 口径

```text
target surfaces = [力, 流]
retired this round = [结构]          # 不进语料，仅诊断历史
deferred (source-blocked) = [压力, 波动]
quota axis = surface_x_sense
tokenization = char-level raw text（无空格，与 CORPUS-2 同；不引入分词器）
domain role = lab_side_subdomain_hint_only
```

ledger 目标桶仅允许：`力:physical`、`力:abstract`、`流:physical`、`流:abstract`、`background`。

## 3. 构成与守恒

```text
力（两义）   : 沿用 CORPUS-2 力 桶整批（kept+new），sentence_id / text / source_ref / checksum 不变
流（两义）   : 本站新建，整句核标 + 双审，75L+25P/义
background   : 沿用 CORPUS-2 的 400 background
结构         : 退役（移除其 200 条）
totals       : learning 700 / probe 100 / 总 800（与 CORPUS-2 同量级）
```

`力` 不重采、不重切——它在 char 级生文本上已可观察（实测 65 簇）。本站只换掉 `结构` 那 200 条为 `流`。

## 4. 流 候选与核标纪律（宪法第 3 条）

- 候选来源只允许 `corpus/external/` 既有 source（Leipzig news + wiki），token 级匹配定**检索线索**，
  `matched=关键词` 仅线索、**不作判据**；
- physical 真义：水流/河流/气流/电流/对流/洋流/湍流… 的**具体物理流**；abstract 真义：潮流/主流/物流/
  资金流/客流… 的**抽象流**；逐句整句核标判 physical / abstract / 弃，滤掉 经济寒流、似水流年、
  对流浪者、似水流年 等比喻/成语/误匹配；
- abstract 收紧：`交流 / 流行` 类句子**默认不收**，除非整句核标能明确证明 `流` 仍承担可解释的抽象流义
  ——防止 abstract 桶退化成“有此字即收”的松网；稳收线：主流 / 潮流 / 物流 / 信息流 / 资金流 / 客流 / 数据流；
- 与 CORPUS-1 / CORPUS-2 全量交叉去重（sentence_id 与整句文本双重）；同源不跨 learning/probe 侧；
- 宁小不脏：不外采新句、不降线、不收比喻；physical 不足则停下记 deferred，不灌水；
- **Codex 全量双审**为第二判读者，零冲突方可升 final（同 CORPUS-2 interrater 机制）。

## 5. 可观察性守卫（本站新增、必须红的牙）

CORPUS-2 的洞正是 PREFLIGHT-1 不验 surface 成簇。CORPUS-3 check 必须断言：

```text
- 力:* 句经当前 tokenizer 后含完整单 token "力"；流:* 句含完整单 token "流"；
- 空 namespace ingest/recluster 后 online clusters 出现 surface=="力" 与 surface=="流"；
- 结构 不作为 target surface 出现（退役）；压力/波动 deferred 零进入；
- 上述任一不成立 → check 必红。
```

## 6. 工件

```text
corpus/crossdomain_m6b_3/
  learning_corpus.json / heldout_probes.json / lab_ledger.jsonl
  orders/{a_then_b,b_then_a,interleaved,original_source_order}.json
  manifest.json / audit_summary.json / provenance.json
  interrater_audit.jsonl / interrater_summary.json
  流_candidate_pool.json          # 本站自动骨架产出，供整句核标
```

`_checksum` 续按 `text.replace(" ","")`（char 级身份空格无关）。

## 7. 实现入口与复用边界

```text
weilan/lab/crossdomain_corpus_m6b_3.py        # 流 候选抽取 + builder（复用 CORPUS-2 骨架）
weilan/lab/crossdomain_corpus_m6b_3_check.py  # 结构守卫 + 可观察性牙 + interrater finality（FAST 政策见 §10）
```

命令：

```text
python -m weilan.lab.crossdomain_corpus_m6b_3 --extract-candidates   # 自动：拉 流 候选 → 候选池
python -m weilan.lab.crossdomain_corpus_m6b_3                        # 核标输入就绪后：build provisional
python -m weilan.lab.crossdomain_corpus_m6b_3_check
```

复用 CORPUS-2 的 `load_kept` / 槽位守恒 / dedup / public schema；不抽公共 builder，避免旧 domain 口径漏入。

## 8. 通过线

```text
1. 力 桶整批等于 CORPUS-2（id/text/checksum 不变）；
2. 流 两义各 75L+25P，整句核标 clean，Codex 双审零冲突，manifest=final_double_reviewed_passed；
3. 结构 退役、压力/波动 deferred 零进入；
4. 力 与 流 char 级均成系统簇（可观察性牙绿）；
5. 零标签泄露、四 order id 一致、与 CORPUS-1/2 交叉去重；
6. builder + 专站 check 通过（不入 FAST）；mutation teeth 全抓坏路。
```

## 9. 不做清单

- 不改 tokenizer / lexicon / scheduler / online former / PREFLIGHT-1 / OBSERVATION-2 判据；
- 不引入分词器（保持 char 级生文本）；
- 不复活 结构、不收 压力/波动；
- 不用关键词当判据、不让 LLM 标注进信号侧；
- 不运行 OBSERVATION-2、不出过合并/反事实/最终 verdict；
- 不为凑额降线或收比喻。

## 10. 本次交付边界（2026-06-23）

本轮只落：本 spec + 路由 + **自动化骨架**——

```text
- 流 候选抽取器（token 级，去重，provisional sense 由 matched 线索打，待核标覆盖）；
- builder 骨架：力/background 沿用 CORPUS-2、结构 退役、流 槽位待核标输入（缺则明确 blocked）；
- check 骨架：结构守卫 + 力/流 可观察性牙 + 槽位/去重/finality 守卫 + tiny fixture 变异牙。

**FAST 政策（统一，避免执行器迷糊）**：

```text
crossdomain_corpus_m6b_3_check.py 先不入 FAST。
当前只提供本地专站 check 与 tiny fixture（counts 维持 39/7/46）。
待 CORPUS-3 final 完成后，再决定是否把 fixture-only / schema-only 部分入 FAST。
正式 final 工件检查不进日常 FAST（fresh clone 无 final 工件会误红）。
```
```

不做：整句核标、Codex 双审、升 final、重冻 PREFLIGHT-1（后续站）。

任何需改系统器官 / 阈值 / 既冻判据的问题，停下记未决，不在本站扩站。

## 11. 收口实绩（2026-06-23）

- `流` 第一遍整句核标 280 条：116 physical / 116 abstract / 48 reject；Codex 全量第二判读
  272 一致 / 8 冲突。8 条冲突全部移除并同槽替换（1 abstract + 7 physical），Claude round-2
  复审 8/8 `double_reviewed_passed`。
- final corpus：700 learning / 100 heldout / 总 800；`力` 200 + `流` 200 + background 400。
  `力` 与 background 的 sentence_id / text / source_ref / split / checksum 逐条等于 CORPUS-2；
  `结构` 退役，`压力` / `波动` deferred 零进入。
- `interrater_audit.jsonl` 保存当前有效 280 条双审记录，其中 8 条带 `replaces` 回执；
  原 round-1 冲突保留在 `liu_codex_review.jsonl` 与 `liu_replacement_map.json`，不伪装为一致。
- 正式 check 全绿：槽位守恒、public schema 零标签泄露、全量 id/text 去重、新 `流` 与
  CORPUS-1/2 交叉去重、四 order 同 id 集、finality 双向一致、变异牙，以及关键的空 namespace
  实际 ingest + online formation：`力` / `流` 均形成系统簇，`结构` 不出现。
- 本站未入 FAST；正式 final 工件检查仍作为专站 gate。下一站重冻
  `M6B-OVERMERGE-PREFLIGHT-1`，不得沿用旧 `力/结构` scene。
