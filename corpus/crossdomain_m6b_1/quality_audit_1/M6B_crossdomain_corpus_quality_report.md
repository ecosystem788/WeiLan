# M6B Crossdomain Corpus Quality Report

## 结论

- 当前语料对 COUNTERFACTUAL-1 的支持结论：**不足**。
- 全量审计 1200 条：target 800 条、background 400 条； clean=1021， contaminated=169， uncertain=10。
- 19 个 sealed overmerge suspects 中，全量判读后 triable=2；只覆盖 力, 压力。
- 口径：逐句整句审阅 sense/domain；既有 38 条人工判读作为不可覆盖校准锚，本次全量结果与其零冲突。当前仍是单审阅者账本，重造后的正式语料需独立复核。

## 1. 每个 surface / sense / domain 的质量

| surface | sense | domain | clean | contaminated | uncertain | total |
|---|---|---|---:|---:|---:|---:|
| 力 | abstract | economic_capacity | 34 | 0 | 0 | 34 |
| 力 | abstract | human_cognitive | 33 | 0 | 0 | 33 |
| 力 | abstract | social_influence | 33 | 0 | 0 | 33 |
| 力 | physical | biomechanics_sport | 18 | 21 | 0 | 39 |
| 力 | physical | fundamental_physics | 9 | 13 | 1 | 23 |
| 力 | physical | mechanics | 16 | 20 | 2 | 38 |
| 压力 | abstract | economic_market | 34 | 0 | 0 | 34 |
| 压力 | abstract | institutional_social | 33 | 0 | 0 | 33 |
| 压力 | abstract | psychological_education | 33 | 0 | 0 | 33 |
| 压力 | physical | atmospheric_fluid | 20 | 5 | 0 | 25 |
| 压力 | physical | engineering | 6 | 62 | 0 | 68 |
| 压力 | physical | medical | 3 | 3 | 1 | 7 |
| 波动 | abstract | economic_operation | 33 | 0 | 0 | 33 |
| 波动 | abstract | financial_market | 34 | 0 | 0 | 34 |
| 波动 | abstract | psychological_social | 33 | 0 | 0 | 33 |
| 波动 | physical | electrical_signal | 26 | 32 | 3 | 61 |
| 波动 | physical | environmental_measurement | 19 | 6 | 1 | 26 |
| 波动 | physical | medical_biological | 12 | 0 | 1 | 13 |
| 结构 | abstract | economic_industrial | 34 | 0 | 0 | 34 |
| 结构 | abstract | language_knowledge | 33 | 0 | 0 | 33 |
| 结构 | abstract | organization_society | 33 | 0 | 0 | 33 |
| 结构 | physical | engineering_material | 44 | 7 | 1 | 52 |
| 结构 | physical | geological_natural | 8 | 0 | 0 | 8 |
| 结构 | physical | molecular_biological | 40 | 0 | 0 | 40 |

背景控制：400/400 clean；没有任何 exact target surface token。

## 2. Learning 与 probe 分布

| bucket | learning clean/total | probe clean/total |
|---|---:|---:|
| 力:abstract:economic_capacity | 25/25 | 9/9 |
| 力:abstract:human_cognitive | 28/28 | 5/5 |
| 力:abstract:social_influence | 22/22 | 11/11 |
| 力:physical:biomechanics_sport | 14/27 | 4/12 |
| 力:physical:fundamental_physics | 7/20 | 2/3 |
| 力:physical:mechanics | 12/28 | 4/10 |
| 压力:abstract:economic_market | 27/27 | 7/7 |
| 压力:abstract:institutional_social | 26/26 | 7/7 |
| 压力:abstract:psychological_education | 22/22 | 11/11 |
| 压力:physical:atmospheric_fluid | 12/16 | 8/9 |
| 压力:physical:engineering | 4/52 | 2/16 |
| 压力:physical:medical | 3/7 | 0/0 |
| 波动:abstract:economic_operation | 25/25 | 8/8 |
| 波动:abstract:financial_market | 26/26 | 8/8 |
| 波动:abstract:psychological_social | 24/24 | 9/9 |
| 波动:physical:electrical_signal | 19/45 | 7/16 |
| 波动:physical:environmental_measurement | 14/20 | 5/6 |
| 波动:physical:medical_biological | 10/10 | 2/3 |
| 结构:abstract:economic_industrial | 24/24 | 10/10 |
| 结构:abstract:language_knowledge | 26/26 | 7/7 |
| 结构:abstract:organization_society | 25/25 | 8/8 |
| 结构:physical:engineering_material | 34/39 | 10/13 |
| 结构:physical:geological_natural | 8/8 | 0/0 |
| 结构:physical:molecular_biological | 28/28 | 12/12 |

判定：数量配比固定为 75/25，但**质量分布并不等价**。污染集中在 physical 桶，且 learning/probe 的 clean 比例在若干桶明显不同；因此原始 1:1 数量平衡不能作为语义分布一致的证明。

## 3. 是否足以支持 COUNTERFACTUAL-1

结论：**不足**。

CROSSDOMAIN 原始规格要求每个 sense 至少 64 条真实核验样本。清洗后 physical：压力=29、波动=57、结构=92、力=43；只有结构达到 64。19 个 sealed overmerge suspects 也只有压力与力各 1 个 triable。因此可做两个探索性 pilot（试验个案），但不足以支撑四 surface 的正式 COUNTERFACTUAL-1 判决。

## 4. 重造语料的最小规格

- 不必推倒重来：保留 1021 条 clean，最少替换 **179** 条 contaminated/uncertain，并保持原有 1000 learning / 200 probe 和每 sense 75/25 的槽位不变。
- 替换只发生在 physical 桶；每个替换句必须与原槽位的 `(surface, sense, domain, split)` 相同。
- 每条必须整句人工核标 `surface / sense / domain`；双义共现、截断、隐喻边界不清一律进入 uncertain 隔离集，不进入 learning 或 probe。
- learning 与 probe 按 `(surface, sense, domain, source_collection)` 分层拆分；不得先按关键词取样后随机切分。
- 同一 source document 只能进入 learning 或 probe 一侧；近重复句跨侧禁止。
- 正式开庭前要求：每桶 contaminated=0、uncertain=0，且独立复核抽查无冲突。
- 重造后重新检查原预注册线：每个 surface × sense clean 总数均 ≥64；四个 surface 均至少有一个 clean sealed candidate，或重跑 Observation 重新封存。

最小替换清单：

| surface | sense | domain | learning replace | probe replace | total |
|---|---|---|---:|---:|---:|
| 力 | physical | biomechanics_sport | 13 | 8 | 21 |
| 力 | physical | fundamental_physics | 13 | 1 | 14 |
| 力 | physical | mechanics | 16 | 6 | 22 |
| 压力 | physical | atmospheric_fluid | 4 | 1 | 5 |
| 压力 | physical | engineering | 48 | 14 | 62 |
| 压力 | physical | medical | 4 | 0 | 4 |
| 波动 | physical | electrical_signal | 26 | 9 | 35 |
| 波动 | physical | environmental_measurement | 6 | 1 | 7 |
| 波动 | physical | medical_biological | 0 | 1 | 1 |
| 结构 | physical | engineering_material | 5 | 3 | 8 |

证据文件：`quality_audit_1/row_audit.jsonl`、`quality_audit_1/summary.json`。
