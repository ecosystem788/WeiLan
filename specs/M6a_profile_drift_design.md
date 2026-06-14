# M6a-PROFILE-DRIFT-1 设计(规模后画像漂移腐蚀裸定语)

状态:**已实现并通过(2026-06-14,形态C,用户裁定方向二)**;run_all 24/24。
归属:M6a 站发现的规模后质量退化;修复另立此站(已落地)。
发包/实现:Claude 自留。
证据指针:weilan/language_ingress/role_rules.py(形态C diff),
weilan/lab/profile_drift_m6a_check.py(入 run_all,带变异),
weilan/lab/m6a_profile_drift_probe.py(端到端真实流 0/5k/10k=30),
DECISIONS.md 2026-06-14,STATE.md M6a 节。

## 现象(已测,记录在案)

真实规模、开放词表第一次实测**腐蚀受控判断**:微澜活过 N 千句真实 Leipzig
新闻后,42 句受控地板从 30/36 跌到 29/36,唯一失分 = **attr_mod_001
「红苹果放在桌上」**(属性组,期望 `modifies`:红 修饰 苹果),**5k 即翻**
(0/2k=30;5k/10k=29)。

## 根因(消融证死,非猜测)

`property_score(word) = after_predicative_count / occurrence_count`。真实新闻
在非定语语境大量出现「红」,把 `property_score(红)` 从 6/10=**0.60** 稀释到
6/16=**0.375**,**越过 `SVO_LEFT_PROPERTY_CAP=0.4`**:`_svo_candidates` 用该 cap
排除"过于属性化的词"当施事;红 一旦跌破 cap,SVO 规则就把「苹果」误升为关系词
(谓语)、红=施事、放=受事,**吃掉苹果**,于是 `_pair_candidates` 永远形不出
裸定语 `attr:红:苹果` 的 `modifies` 槽。词对门 `PROPERTY_PAIR_THRESHOLD=0.2`
**未跳**(红两尺度均在其上)。

三证(weilan/lab/m6a_profile_drift_probe.py 复算):
1. records-only 忠实复现 → 精确得 29(排除 clone/fast-floor 假象);
2. 翻车槽胜者 `recall_sup=0`,且真实新闻单独对「苹果」**零条**召回合格记录
   (排除"recall 证据压偏");
3. **冻结画像(records/recurrence 仍真实)→ 恢复 30/36**(铁证 = 画像通道,
   非 recall、非类型聚类、非记录不细)。

定性:这是**规模揭示的设计弱点**——比率型画像被开放词表稀释——不是编码 bug,
亦非无害。系 M1「经验补全先天」的**对偶**(经验从非代表分布漂走判断)。

## 方案(已收敛:候选方向二"不硬排除交竞争"——用户裁定 2026-06-14)

**让 SVO/被动选中的谓语词不再把其相邻词对从词对竞争里排除**——即
`generate_role_candidates` 的 `excluded = (rel_idx,)` 改为 `excluded = ()`
(**形态 A**)。这样即便 SVO 在画像漂移下误把名词选作谓语,词对规则仍能为
"x 修饰 y"生成 `attr:x:y` 的 `modifies` 槽,与 `agent:y/patient:y` 各自竞争,
evaluate 取结构最强解析——呼应"候选由结构提、胜负由竞争定"的内核哲学。

**为何选方向二而非方向一(用户裁定理由)**:方向一(平滑/下限估计替代裸比率)
更易沦为隐形调参,且 100k 时可能换一种方式复发;方向二更贴内核哲学,且因不动
任何 property 阈值,**对 M1 的 profile_prenominal 机制零影响**(裸定语 2 词不触发
SVO,`rel_idx=None`、`excluded` 本就空)。**不调 cap 魔数**(治标,复发)。

**实测预证(探索,先于正式实现)**:形态 A 下,受控 42 句 batch 逐题零变化
(仍 30/36);真实流 0-real 30/36(attr 对)、5k-real **30/36(attr_mod_001
恢复)**。SVO_LEFT_PROPERTY_CAP 保留(仍用于选 rel),只去除其经 excluded 对
词对竞争的屏蔽。源码改动:role_rules.py 一行(excluded=()),无中文字面量。

## 红线(M1 显式受保护)

- **不动 M1 的机制**:M1 `profile_prenominal`(裸定语零样本全灭→暴露修复)
  靠的是**词对门 `PROPERTY_PAIR_THRESHOLD=0.2`**,与本站翻车的 **SVO-cap 0.4**
  非同一道门。修复**只动 SVO 施事资格那条**,不得改词对门。
- 原 4 点建议 #3(在词对规则里让 `modifies` 无条件出生)**否决**:改错了层
  (真门在 SVO,且 5k 时苹果已被 SVO 吃掉、根本进不了词对规则),又会把 M1
  零样本测量从"全灭"静默改成"结构直接过"。若修复后 M1 任一测量发生位移,
  **必须先 DECISIONS 裁决**,不得静默改写里程碑。
- **标签不进信号通路**(宪法第3条):**禁止**写「红/苹果/放」等内容词特例;
  全局单一配置,参数实现前申报。
- 探针只测不改的红线不适用于本站(本站就是修器官);但仍走同一道门
  (run_all + layout + 红线扫描)。

## 杀死测试(随站交付,带变异演练;实现前钉死)

修复**通过**当且仅当全部成立:
1. 5k 与 10k 受控地板**恢复 30/36**,attr_mod_001 复正
   (m6a_profile_drift_probe 的 corruption_reproduced 反转为"已修复");
2. **M1 不被假修复/不被破坏**:generalization_m1_check 仍绿;profile_strict
   (零样本)与 profile_few_shot 测量**不位移**(若位移→裁决,见红线);
3. 原 **6 个已知失分**(attr_mod_002 + 5 个多义)**不被假修复**(它们的失分
   是别的结构原因,修 SVO 不该顺手洗绿);
4. **不新增裸定语假阳性**(受控+M1 探针里本不该 modifies 的对不被误判);
5. `run_all` **仍 23/23**(role_rules 全网涟漪,必须整网过),且本站**新增**
   一个可证伪检查 + 变异演练(回归网只增不减);
6. M5 问答/M5c 噪声测试**不变**。

死刑线:若修复无法同时满足 1 与 2(即"修好这题必然动 M1"),则该弱点上交
**M6/M7 架构层**(局部句法 vs 全局画像的权重之争),不在 M6a 强修。

## 不做清单(留痕)

- 不在 M6a 探针站热修 role_rules(宪法:测到墙再动/不为概念建造;墙已碰到、
  未撞穿,机制已明,故记录+预注册,不反应式打补丁)。
- 不调 cap 魔数当"修复"(治标,100k 复发)。
