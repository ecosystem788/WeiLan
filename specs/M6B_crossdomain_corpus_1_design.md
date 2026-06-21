# M6B-CROSSDOMAIN-CORPUS-1 设计（真实跨域同形词压力语料）

状态：**完成（2026-06-21）；真实语料与账本已构建并通过独立校验，OVERMERGE 未运行**

## 1. 边界

本站只构建真实学习语料、held-out probe（留出探针）、lab ledger（实验室账本）、
manifest（清单）与 audit summary（审计摘要）。

本站不接入信号侧，不修改 tokenizer/lexicon，不运行 OVERMERGE，不实现
collapse/regroup。verification bucket（验证桶）只用于 lab 侧采样、平衡和审计，
不是语义标签，不得进入学习文件。

## 2. 真实来源

第一版使用 Leipzig 与 Wikimedia API 真实来源：

- `zho_news_2007-2009_1M`：100 万条真实中文新闻/网页句子；
- `zho_wikipedia_2018_100K`：10 万条中文 Wikipedia 句子，用于补足新闻中稀缺的
  物理/科学语境；
- Wikimedia API：按预注册定向查询与 `"波动"` 宽查询采集中文 Wikipedia 页面原文，
  保存 page URL、revision timestamp、查询配置与 receipt；用于补足物理波动桥压；
- 来源文件提供逐句 URL 与日期；
- 旧新闻包使用来源自带分词；Wikipedia 原文统一用 jieba 0.42.1、`HMM=False`
  通用切分，不加目标词专用词典、不定向插空；
- 当前 tokenizer 对切分后的真实文本复算并验证独立 surface；
- 原始数据位于 gitignored 的 `corpus/external/`，输出只保存 source_ref 与校验和。

不使用 LLM 生成句子，不做模板造句，不对目标词定向插空或改写原句。

## 3. 目标与硬线

目标 surface：

- 压力
- 波动
- 结构
- 力

每个 surface 两个主 sense bucket（义项验证桶）；每桶构建：

- learning：75 条；
- held-out probe：25 条；
- 合计：100 条。

另从相同真实来源确定性抽取 400 条不含四个目标 token 的 source-diverse
background（来源多样背景句）。全站合计 1200 条，其中学习集 1000 条（600 条
目标句 + 400 条背景句）、留出探针 200 条。每个目标桶实际 occurrence 必须由
`weilan.language_ingress.tokenizer.tokenize` 复算并精确命中独立 token；背景句必须
复算确认四个目标 token 全部不存在。

同一 surface 两侧比例必须在 `1:1–1:2`；本站固定目标为 1:1。每个主桶至少覆盖
2 个 domain bucket（领域验证桶），第二大领域至少 20 条；至少覆盖 5 个不同来源
document URL。held-out 每主桶固定 25 条，不进入任一学习顺序文件。

## 4. 验证桶

具体关键词与领域分桶全部预注册在
`corpus/crossdomain_m6b_1/config.json`。规则只在 lab 侧筛选真实句子：

- 压力：physical（物理/生理压力） vs abstract（心理/经济/制度压力）；
- 波动：physical（物理/生理可测变化） vs abstract（金融/情绪/经营变化）；
- 结构：physical（实体/生物构造） vs abstract（经济/组织/文本组织）；
- 力：physical（物理作用） vs abstract（能力/影响/组织效能）。

同 surface、同义项、不同领域由主桶内 domain bucket 覆盖。不同 surface、近似意义
由 manifest 中的 cross-surface control（跨表面控制）预注册：

- physical_load：压力 physical ↔ 力 physical；
- market_stress_variation：压力 abstract/economic ↔ 波动 abstract/financial；
- systemic_capacity：结构 abstract/organization ↔ 力 abstract/organizational。

这些关系只用于 lab 审计，不进入学习集。

## 5. 去重、选择与切分

候选先做：

1. tokenizer 精确 token 校验；
2. 规范化文本 SHA-256 精确去重；
3. 字符 3-gram SimHash、Hamming distance ≤3 且长度比 ≥0.8 的近重复过滤；
4. 多 surface 或同时命中两个主义项的歧义句拒绝；
5. 按 domain 与 source document 稀缺度做确定性平衡选择；
6. 背景句按固定哈希采样，只从无目标 token 的真实句子进入，并单独去重。

选择结果按固定 SHA-256 排序确定 held-out，不依据运行结果调参。

学习集生成四种顺序：

- `a_then_b`：四个 surface 的 A 桶先于 B 桶；
- `b_then_a`：B 桶先于 A 桶；
- `interleaved`：按 surface 与 A/B 桶轮转；
- `original_source_order`：恢复来源原始句序。

四份学习文件必须具有完全相同的 sentence_id 集合，只允许顺序不同。

## 6. Artifact-first 预检

构建脚本必须先生成 `artifact_precheck.json`，并在任何学习文件写出前检查：

- 每个 surface / 主桶 tokenizer-verified candidate occurrence；
- 每个 surface 的潜在平衡比例；
- 每桶 domain 与 source host 多样性；
- 每桶 held-out 容量；
- 精确/近重复过滤率；
- 配置和输出 schema 的标签隔离。

任一硬线不足时停止，不生成学习集，不得把“桥压不足”伪装成健康结果。

## 7. 输出

目录：`corpus/crossdomain_m6b_1/`

- `learning_corpus.json`
- `heldout_probes.json`
- `orders/*.json`
- `lab_ledger.jsonl`
- `source_inventory.json`
- `artifact_precheck.json`
- `manifest.json`
- `audit_summary.json`

学习集、留出文本和顺序文件每条只允许：

`sentence_id`, `text`, `source_ref`

lab ledger 每条只允许：

`sentence_id`, `target_surface`, `verification_bucket`, `source`,
`inclusion_reason`, `tokenization_verified`, `split`, `checksum`

背景账本使用 `target_surface="__background__"` 与
`verification_bucket="background:non_target:diverse_source"`；这只是 lab 侧控制身份。

## 8. 交付记录（2026-06-21）

### 实际产出

- `learning_corpus.json`：1000 条，其中目标句 600、真实背景句 400；
- `heldout_probes.json`：200 条；
- 8 个主义项桶各 100 条，均为 75 learning + 25 held-out；
- 压力、波动、结构、力的两侧比例均为 1.0；
- 四种顺序文件具有完全相同的 1000 个 sentence_id，只改变顺序；
- lab ledger 共 1200 行，学习/探针文件无 verification bucket、split 等字段。

### 来源与审计

- 扫描真实句子 1,100,107 条；
- tokenizer 可见目标句 18,544 条，分类候选 5,353 条；
- 背景 reservoir 5,386 条；
- 去重输入 10,739，保留 10,358；精确重复拒绝 380，近重复拒绝 1；
- 各主义项桶实际 tokenizer-verified occurrence 均为 100；
- `source_inventory.json` 保存全部原始文件大小、SHA-256、分词方式和许可说明；
- Wikimedia API 两次采集均保存 query、page/revision、URL、选择规则和 receipt。

### 校验

```text
python -m weilan.lab.crossdomain_corpus_m6b_check
PASS crossdomain_corpus_m6b_check total=1200 learning=1000 heldout=200
```

校验覆盖：tokenizer occurrence 复算、held-out 隔离、schema 零泄露、精确去重、
桶计数与比例、来源多样性、四顺序成员守恒、ledger checksum、原始来源 checksum。

### 本站裁定边界

本站完成的是“真实跨域桥压材料已具备”。它不证明系统已经健康分岛，也不证明发生
overmerge；四类 verdict 与反事实定罪只允许在 `M6B-OVERMERGE-FALSIFICATION-1` 产生。
