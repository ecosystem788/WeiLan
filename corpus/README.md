# corpus — 数据出处与构成

语料数据目录。学习语料(无标注)与考试语料(有标注,只进 lab)永久分家。

## 现役

| 数据集 | 内容 | 角色 |
|---|---|---|
| `controlled_small_semantic_corpus_20_6/` | 42 句,五组对比,带判分标注 | 考试语料(留一法/复位主数字) |
| `generalization_probe_m1/` | 18 句全新内容词探针 | M1 泛化考试 |
| `learning_276_m3f/` | 276 句受控学习语料,六族构成,零标注;generator.py 固定产出+三道断言(零 OOV/全库去重/命题去重);manifest.json 记构成与新词 | 学习语料(M3f 扩量,42→318) |
| `crossdomain_m6b_1/` | 真实跨域同形词压力语料；学习文本与 held-out probe 零标签，lab ledger 独立；四种顺序切分 | M6B CROSSDOMAIN-CORPUS-1，只造桥、不跑 OVERMERGE |

已知限制(M3f 申报):受控生成语料的复现与聚类结构是设计产物,
不作 M6 涌现证据。

## 旧料(legacy 回收候选,勿用于新链)

`weilan_corpus_growth_*`、`growth_2_*`、`controlled_corpus_12_0` 等
12.x 时代文件与 `CONTROLLED-*.py` 生成器:自指元语言、模板冲压、
伴生标注切分破损(裁决见 DECISIONS 2026-06-12)。仅供考古。

## 红线

- 学习语料永不携带判分字段(机器扫描,corpus_expansion_m3f_check);
- LLM 可生成原文,不得为学习语料生成标注(标签洗白,宪法第 3 条);
- 本目录不是内核权威、不是理论证明。
