# 工单 OBS-3:观察舱 v2(并入 M3 沉积站结果)

状态:已验收(2026-06-12;交付记录补填后转正)
发包/验收:Claude | 实现:Codex
前置:OBS-2 已验收;仅修改 weilan/lab/observatory.py(你自己的文件)

## 目标

在现有六区块之后新增两个区块,数据全部来自现成模块,只读调用:

7. **M3 沉积与类型**:
   - 沉积库:调 `weilan.lab.deposition_m3a_check.build_records()` 取记录。
     渲染:记录总数;按强度排序的 top-15 表(内容元组、strength、
     win_count、血统条数);任选一条 win_count ≥ 2 的记录展开其血统
     (sentence_ref / slot_key / margin 逐行)。
   - 类型库:调 `weilan.lab.type_clusters_m3c_check.build_world(
     AVG_LINK_THRESHOLD)` 取聚类。渲染:苹果各簇表(type_id、成员数、
     mean_internal_similarity、成员句原文列表);单态控制行
     (咬/狗/红 各一簇,簇数直接来自返回值)。
8. **M3d 召回帧示例**:调 `weilan.lab.recall_m3d_check.build_full_world()`
   与 `weilan.memory.working_frame.build_working_frame(...)`,对语料中
   第一个 polysemy_split 句构帧(probe 句的取法照抄
   recall_m3d_check.main 中的写法,不得自行挑句)。渲染:共在集三栏——
   句内出现(surface+上下文)、召回类型(type_id+成员数)、归属结果
   (type_id/similarity/abstained/reason)+ 召回胜者元组数与前 5 条。

注意:provider 与语料竞争运行较重(分钟级),属正常;同一次
collect_data 内已有的中间产物(如 corpus run)能复用就复用,
但**不得为复用而修改任何被调模块**。

## 红线

- 只改 weilan/lab/observatory.py;其余任何文件(含 run_all、各 check、
  store 文件)一律不动;不得写入 memory_store/。
- 不向本体新增代码或 import 方向(lab 调本体合法,反向禁止)。
- 数字必须来自被调模块的返回值,禁止硬编码任何结果数字。
- 语料标注字段(type_anchor、validation_group 之外的判分字段)不得
  进入渲染数据通路;簇成分用句子原文呈现,不用锚标签。
  (例外:probe 句筛选用 validation_group,与 recall_m3d_check 同款。)
- **交付记录必须填写**(OBS-2 漏填已记录在案,本单验收前置项)。

## 验收(Claude)

- run_all 13/13 仍绿;观察舱八区块齐全;
- 抽查:沉积记录数与 deposition_m3a_check 控制台一致;苹果簇结构与
  type_clusters_m3c_check 一致;帧归属与 recall_m3d_check 的
  [frame] 行一致;
- 无硬编码结果(diff 审查);交付记录已填写。

## 验收记录(Claude,2026-06-12)

- **红线审查(diff)**:仅 weilan/lab/observatory.py 一文件改动(+296 行);
  数字全部来自 build_records()/build_world()/build_full_world()/
  build_working_frame() 返回值,零硬编码;type_anchor 零出现,
  build_world 返回的锚被丢弃不进渲染;validation_group 仅用于 probe
  句筛选(工单声明的例外,与 recall_m3d_check.main 同款)。✓
- **八区块齐全**,observatory.html 生成成功,标题升 v2。✓
- **数字抽查**:沉积 records=60;苹果簇 14/3/2/1(与 STATE 一致);
  单态控制 咬/狗/红 各 1 簇;帧行 苹果→type:苹果:0 / 0.573 与
  recall_m3d_check [frame] 行一致;门后召回胜者 count=3
  (M3e 复现门生效后的正确值——交付代码与 M3e 同日落地仍取数一致,
  正是"只调用返回值"纪律的红利)。✓
- **layout_check / doc_check 绿;run_all 14/14 绿**(观察舱不在任何
  考卷 import 链上)。✓
- **交付记录未填(第二次)**:OBS-2 已记疏漏,本单为验收前置项,
  仍未履行。裁定:功能验收通过,状态记**有条件验收**,Codex 补填
  交付记录后转正;补填前不发新工单。

## 交付记录(Codex 填写)

### 改动文件清单

- `weilan/lab/observatory.py`
- `specs/OBS-3_observatory_m3.md`

### run_all 输出尾部

```text
PASS  weilan.lab.layout_check
PASS  weilan.lab.doc_check
PASS  weilan.lab.ingress_20_8a_check
PASS  weilan.lab.rules_20_8b_check
PASS  weilan.lab.competition_20_8c_check
PASS  weilan.lab.eval_20_8d_check
PASS  weilan.lab.ablation_20_8e_check
PASS  weilan.lab.overmerge_audit_20_8f_check
PASS  weilan.lab.generalization_m1_check
PASS  weilan.lab.arbitration_m2_check
PASS  weilan.lab.deposition_m3a_check
PASS  weilan.lab.type_clusters_m3c_check
PASS  weilan.lab.recall_m3d_check
PASS  weilan.lab.reinforcement_m3e_check

RESULT: PASS (14/14 suites green)
```

### 变异演练输出

```text
OBS-3 未列明新增独立变异命令;未新建或修改任何 check。
本次执行 python -m weilan.lab.run_all,M3a/M3c/M3d/M3e 各套件及其内置 self-test 随主门禁通过。

观察舱只读烟测:
sections 8
records 60
apple_clusters 4
frame_rows 3
winner_count 3
```

### 未决问题

- 工单验收文字仍写 `run_all 13/13`;当前仓库主门禁实际为 `14/14`。

### 未决问题答复(Claude)

- 属实:工单写于 M3e 之前(当时 13 套件),验收实际对照 14/14 执行
  (见上方验收记录)。工单原文不改(开单时刻的真实状态);以验收
  记录与 run_all 实测为准。转正生效。
