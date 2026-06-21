# RUN-ALL-39 回归套件有效性审计

日期: 2026-06-20

## 目的

逐条审计 `python -m weilan.lab.run_all --all` 当前聚合的 39 个套件，确认每个套件不只是“能绿”，而是能发挥其声明的设计作用。

本审计不预设需要修改本体。只有发现明确的空跑、错位、失效变异牙或聚合器缺陷时，才实施最小修复。

## 审计边界

- 范围: `weilan/lab/run_all.py` 的 `CHECKS` 并集，即 32 个 fast + 7 个 perf。
- 真理来源优先级:
  1. 对应站点 `specs/` 的预注册目标与死刑线；
  2. check 模块顶层契约与断言；
  3. `DECISIONS.md` 的裁定；
  4. `STATE.md` 的当前事实。
- 不把“进程退出码为 0”单独视为有效。
- 不审计未进入 `CHECKS` 的诊断探针，除非某个入网 check 依赖其产物。
- 不修改 `legacy/`，不删除文件，不提交 git。

## 每条套件的通过判据

每个套件必须同时满足:

1. **目标对齐**: 实际断言覆盖其声明的设计目标，没有用较弱替代指标偷换。
2. **真实路径**: 至少一个正向检查经过被保护的本体路径或持久化边界；纯逻辑裁决器必须由真实产物 schema 或冻结输入契约约束。
3. **非空性**: 样本、候选、比较行或查询结果为空时不能误绿。
4. **变异牙**: 对关键主张至少有一个已知坏输入/坏实现会被同一判定器拒绝；若套件属于精确回归快照，必须至少证明快照或关键字段篡改会红。
5. **独立性**: 不得只比较同一实现生成的两份等价输出，或让生产函数同时生成 expected 与 actual 而没有独立锚。
6. **聚合有效**: `run_all --all` 必须实际执行该模块、传播非零退出码，并在失败时给出足以定位的输出。

结论分级:

- `有效`: 六项均满足。
- `有效但有限`: 能守住申报边界，但有明确未覆盖范围，且模块已诚实声明。
- `需补强`: 当前可绿，但缺关键非空/变异/独立锚，不能充分证明设计主张。
- `失效`: 空跑、错位或已知坏实现也能通过。

## 执行

1. 运行 `python -m weilan.lab.run_all --all --jobs 4`，记录 39 条逐项结果与耗时。
2. 读取 39 个模块的契约、主检查、变异自测及其调用关系。
3. 对照相关 spec/DECISIONS，形成逐条审计矩阵。
4. 对可疑项实施定向反证；若确认失效，先补会红的检查，再做最小修复。
5. 最后重跑受影响套件与全网。

## 死刑线

任一情况出现即不能宣告 39/39 有效:

- 某模块未被 `--all` 实际执行；
- 声明保护生产路径，实际只测本地复制逻辑；
- 空输入、缺产物或关键字段缺失仍通过；
- 关键主张没有任何可失败证据，且无法用现有独立锚证明；
- 设计要求失败时阻断，但异常被吞掉或退出码仍为 0；
- 并行执行改变套件 verdict。

## 交付记录

### 逐条审计结论

判定依据同时包含:首轮 39/39 实跑、模块契约与主检查、所有变异/牙函数从
`main()` 的可达性、生产模块导入/持久化边界、非空断言及相关 spec 的申报边界。

| # | suite | 结论 | 实际守住的作用 |
|---:|---|---|---|
| 1 | `layout_check` | 有效 | 扫描真实源码 import 边界；lab/legacy/断 import 三牙可咬。 |
| 2 | `doc_check` | **修复后有效** | 原先漏掉 run_all 数量漂移，实测让 CLAUDE/STATE 的旧 28/32/35 误绿；现以双文档机器锚对 live 32/7/39，并有 stale-count 牙。 |
| 3 | `ingress_20_8a_check` | 有效 | 真实 tokenizer/occurrence 路径；round-trip、offset、coverage、provenance、label isolation 均有坏输入。 |
| 4 | `rules_20_8b_check` | 有效 | 扫源码字面量/标签隔离并跑真实规则、画像和新句泛化；五类变异覆盖。 |
| 5 | `competition_20_8c_check` | 有效 | 真实多步竞争；守恒、状态变化、边际、保胜、翻转归因、defer、recurrence 均承重。 |
| 6 | `eval_20_8d_check` | 有效 | 真实端到端留一法；覆盖、held-out 隔离、grounding、floor、distractor、pipeline isolation 均可失败。 |
| 7 | `ablation_20_8e_check` | 有效 | A/B/C 同信息对照、C 对齐 20.8d、裁决表与 floor 独立复核；order-blind/NN/verdict 牙有效。 |
| 8 | `overmerge_audit_20_8f_check` | 有效 | 双向审计防过并/过拆，显式拒绝空签名；global collision、paraphrase、negation 均有反例。 |
| 9 | `generalization_m1_check` | 有效 | 新内容词 strict/few-shot 泛化与泄漏隔离；评分、leak、死刑线反证齐全。 |
| 10 | `arbitration_m2_check` | 有效 | 真实 embedding 邻居票 + kernel 仲裁；零 cap、票上界、毒证据、verdict、anchor 均有坏路。 |
| 11 | `deposition_m3a_check` | 有效 | 真实沉积/store/跨进程持久化；lineage 闭包、累积、标签隔离及篡改检测。 |
| 12 | `type_clusters_m3c_check` | 有效 | 真实聚类/WIR/store；单义控制、多义 pass line、transfer、闭包、持久化和 tamper 均承重。 |
| 13 | `recall_m3d_check` | 有效 | 41 句 LOO store-only recall；frame 闭包、abstain、winner relevance、gate 与 tamper 牙完整。 |
| 14 | `wall2a_recall_exact_index_check` | 有效 | exact index 与 full scan 双路径等价；候选扫描确实下降，缺 bucket/脏更新/去重顺序均会红。 |
| 15 | `wall2b_numpy_hot_path_check` | 有效 | numpy 与纯标量同 pair 同阈值比较；missing member、norm、tolerance、jaccard 边界均有牙。 |
| 16 | `wall2c_adopt_check` | 有效但有限 | 守住 centroid 主路径 M3d floor、三库零位移、真切换、legacy seam、checksum tamper；5k/10k profile 重跑按设计留在 `--profile`，其余 M4/M5 护栏由同一全网中的专门套件承担。 |
| 17 | `wall3b_centroid_cache_check` | 有效 | cached/uncached 逐位、比较数不变、确定性、resume；stale/wrong/drop-comparison 三颗真实 monkeypatch 牙。 |
| 18 | `reinforcement_m3e_check` | 有效 | 真实 recurrence admission；eligible 精确集、replay immunity、截断降级、disk 来源、strength growth 均可失败。 |
| 19 | `corpus_expansion_m3f_check` | 有效 | 318 句真实扩容；无标注、零 OOV、规模、floor、新多义分裂、singleton/forgery/tamper/empty abstention 牙。 |
| 20 | `frame_stream_m4a_check` | 有效 | 真实 scheduler replay/resume/no-future-leak/sqlite/318 divergence；比较器、tamper、ghost ref、backend 牙。 |
| 21 | `recall_loop_m4b_check` | 有效 | 同句异史、support cap、结构免疫；blind probe、overcap 与 immunity comparator 反例。 |
| 22 | `real_stream_m4c_check` | 有效 | 1000 Leipzig + controlled replay，检查完整性/floor/abstention；空测量与 snapshot tamper 被拒。 |
| 23 | `readout_m5a_check` | 有效 | 真实 scheduler/store/readout 12 问；blind join、空库、伪 lineage、pass-line 均有牙。 |
| 24 | `question_m5b_check` | 有效 | 同一先天 grammar 解析自然问句并读真实 store；statement、blind join、fabricated answer、floor 反例。 |
| 25 | `noise_probe_m5c_check` | 有效 | M4c cold snapshot 上只读噪声触发统计；guard mutation 与空统计拒绝，且并行全网中独立通过。 |
| 26 | `online_type_t1_check` | 有效 | 真实 online former 对 batch 控制、确定性、持久化、numpy fallback、顺序扰动；六类牙均可达。 |
| 27 | `order_audit_t1_check` | 有效但有限 | 只做顺序敏感性三路归因，不建器官；baseline 与 attributor 区分牙符合申报边界。 |
| 28 | `profile_drift_m6a_check` | 有效 | 合成真实画像稀释区间并走规则+竞争生产路径；低于 pair gate 必失 modifies 的边界牙非空。 |
| 29 | `m6b_failure_attribution_0_check` | 有效但有限 | 纯逻辑守层 3/4、serial/merged、layer6 严格门和冻结阈值；30k artifact 因果补证仍按设计手动。 |
| 30 | `m6b_poly_company_002_attribution_check` | 有效但有限 | 纯逻辑守 layer3/4/6、负对照、003 支撑/global 路由、evidence-only company、阈值；离线正式 artifact 另验。 |
| 31 | `m6b_30k_forensic_snapshot_check` | **修复后有效但有限** | 原套件未调用正式 validator，manifest/hash/conservation/centroid 牙实际缺席；现构造同 schema 小封存件，走生产 validator，并对 file hash、row_count、vector、centroid、assignment、label 六坏路反证。真实 30k replay 仍手动。 |
| 32 | `m6b_floor_repair_scope_audit_check` | 有效但有限 | 纯逻辑守 layer6、front gate、三 verdict 路由、property score、阈值；真实 profile/M1 审计按设计手动。 |
| 33 | `storage_backend_wall1a_check` | 有效 | JSON/SQLite 真实双写冷读逐位等价；comparator 与 DB tamper 牙。 |
| 34 | `storage_delta_wall1b_check` | 有效 | full/delta 三路冷读、resume、未来隔离、结构 scaling、recurrence self-proof、row-hash/manifest 多牙。 |
| 35 | `wall1b2c_active_window_check` | 有效 | SQLite active window 等价与 backend 要求；旧帧查询、window bound、缺帧、manifest delete 牙。 |
| 36 | `wall1b2d_recurrence_externalization_check` | 有效 | 外置 recurrence 与内存路径等价、SQLite 边界；query/same-source/dirty/tamper 五牙。 |
| 37 | `wall1c_type_store_delta_check` | 有效 | reuse+dirty-surface delta 对 full 路径逐位、fetch/rewrite/seam/resume；wrong ref/missing text/SQLite tamper 牙。 |
| 38 | `wall1d_type_checksum_manifest_check` | 有效 | full checksum 与 row manifest 等价、legacy/fallback/resume/stripped manifest；tamper 牙。 |
| 39 | `wall1f_type_store_row_diff_check` | 有效但有限 | 实验 seam 默认关闭的事实被诚实保留；套件有效守住 A/B 等价、resume、真 skip、relation scope、fail-closed、rollback、fallback、非脏隔离、确定性。它证明实验正确性，不宣称已切主链或性能胜出。 |

总体:修复前为 **37 项有效/有限 + 2 项需补强**；修复后 39 项都能发挥各自
申报作用，其中 7 项的重规模/正式工件部分按设计明确留在手动 lane，不能把 fast
纯逻辑牙误读成完整规模重放。

### 改动清单

- `weilan/lab/doc_check.py` + `CLAUDE.md` + `STATE.md`:
  新增 run_all 32/7/39 双文档机器锚及 stale-count 变异牙，修正文档旧数字。
- `weilan/lab/m6b_30k_forensic_snapshot.py`:
  正式 validator 增 manifest 文件集合/size/hash/row_count、scene/constants、
  official floor、NPZ vector order/hash、cluster vector-sum/centroid、assignment
  component replay。
- `weilan/lab/m6b_30k_forensic_snapshot_check.py`:
  新增 tiny sealed fixture，直接走生产 validator；六种 resealed/outer-tamper 坏路必须红。
- `weilan/lab/run_all.py`:
  合并子进程 stderr，异常崩溃仍阻断且 traceback 不再丢失。
- 本审计申报/交付记录:
  `specs/RUN_ALL_39_effectiveness_audit_design.md`。

### 定向反证/变异输出

- 旧文档锚 `fast=28 perf=7 full=35` 被新 `doc_check` 拒绝。
- tiny snapshot 正件通过 production validator。
- snapshot 六坏路均被拒:file hash、manifest row count、NPZ vector、
  cluster centroid、assignment component、signal label contamination。
- 正式封存 30k snapshot 经增强后的 `--validate` 仍通过:
  10 files / 14 occurrences / 6 clusters。
- `run_modules` 对不存在模块返回 `passed=False`;stderr 合并后保留
  `No module named ...`。
- 两个快套件 serial 与 jobs=2 verdict 完全一致。
- `CHECKS` 39 项唯一，fast/perf 不相交。

### `run_all --all` 输出尾部

`python -u -m weilan.lab.run_all --all --jobs 4`:

```text
PASS   108.1s  weilan.lab.wall1c_type_store_delta_check
PASS    68.9s  weilan.lab.wall1f_type_store_row_diff_check

RESULT: PASS (39/39 suites green [32 fast + 7 perf], 696.1s, jobs=4)
```

### 未决问题

- `wall2c_adopt_check --profile`、M6B 30k 正式重放/正式 attribution、
  floor-repair 真实审计仍是手动重 lane；这是现有设计边界，不是本次把它们静默
  塞进日常网的理由。
- `wall1f` 只保护默认关闭的实验 seam；其 elapsed-time 闸仍失败，不能从套件绿
  推导“row diff 已切主链”。
