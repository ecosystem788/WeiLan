# M6b-ENTRY-1 脱离会话运行启动器(工单 · Codex 执行)

状态:**执行 spec 工单(2026-06-18;运行编排层,不碰探针科学口径)**。
归属:M6b-ENTRY-1 运行基础设施。由 Codex 实测诊断(10k 被杀根因 = 进程绑 agent 会话、随会话回收
被连带杀,非 OS/OOM)路由而来。审查修订见本工单各节加粗"必改/收紧"项。

**工作模式 = 执行 spec 工单**:设计已在本工单定;只动工单列出的文件;工单未写明的设计决定,
停下在本工单"未决问题"留问题,不自行发挥。

## 目的(一句话)

给 M6b-ENTRY-1 探针补一个**探针外**的启动器,让 `python -u -m weilan.lab.m6b_entry1_probe …`
**脱离 agent 的 Bash/PowerShell 会话(job 树)运行**,父会话回收后探针仍继续;stdout/stderr 直写日志
(不用 `| tail`),被杀可 `--resume`。**只做运行编排,绝不改探针测什么、口径对不对。**

## 当前状态(已核,Codex 勿重做)

- `weilan/lab/m6b_entry1_probe.py` **已有数据恢复层**:`--resume`、2k/5k/10k checkpoint 切片、
  cursor 严格校验(==最新完成里程碑)、`closed_class_version/fingerprint` + `cohort_filter_fingerprint`、
  `resume_fingerprint_teeth`(13 条 self-test 之一)。**恢复数据层已就绪,本工单不重造它。**
- cohort 资格(is_marker + Unicode 标点 + `COHORT_CLOSED_CLASS` V1_PRE10K)、verdict 判据
  (checkpoint/official 子序列)、所有 fingerprint **已锁定**。
- **可能已有一个 10k 进程在跑**(prefix `bz0ekw3v7`,绑当前会话)。**不要启动第二个抢
  同一 `m6b_entry1_work` / `memory_store/m6b_entry1_probe.json`。**

## 边界(钉死,违一即工单失败)

```text
只新增探针外启动器 + (严格受限的) probe CLI 透传兼容 · 不入 run_all ·
不改 probe 判据 / cohort eligibility / COHORT_CLOSED_CLASS / marker_null_sentinel /
  verdict / 任何 fingerprint 计算 · 不清理/不覆盖现有 work_dir 与 partial(交给 probe 的 resume 规则) ·
不改 STATE/DECISIONS(等 10k 结果出来另补) · 不并发同 work_dir(除非显式 --force)
```

## 1. 新增文件

`weilan/lab/m6b_entry1_detached_launcher.py`(探针外启动器,不入 run_all)。

## 2. 启动器职责

- 脱离当前 agent 会话启动 `python -u -m weilan.lab.m6b_entry1_probe <透传参数>`。
- stdout/stderr **直接写日志文件,不用 pipe / tail**。
- 写 run manifest(见 §4)记录 pid / start_time / command / work_dir / output_path /
  log_path / err_log_path / exit_code_path / probe fingerprints(从 probe 读,见 §6)。
- 子命令:`start`(默认)/ `--dry-run` / `status` / `stop-check`(轻量,只查不杀)。
- 透传 `--resume`、`--milestones`、`--bucket`、`--lock-at` 给 probe。
- **不修改** probe 内部判据 / `COHORT_CLOSED_CLASS` / cohort eligibility / marker_null_sentinel /
  verdict / fingerprint。**不入 run_all。**

## 3. 脱离机制(**必改:优先级反转 + 强制验证**)

原清单把 `Popen(DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP)` 放第一是**错的**:
这两个 flag 只脱离**控制台**,**不脱离 job object**——agent 按 job 杀全树时,DETACHED 进程仍在 job 内、
照样被杀。`CREATE_BREAKAWAY_FROM_JOB` 才脱 job,但**仅当 agent 的 job 设了 `BREAKAWAY_OK` 才成功,
否则 CreateProcess 直接失败**,赌不得。

**主手段(优先,确定脱离 job 树)**:

- **Windows 计划任务 `schtasks`**:注册一次性任务由 Task Scheduler 服务跑(不在 agent job 内),
  或
- **WMI `Win32_Process.Create`**:由 WMI Provider Host 创建进程(不继承调用者 job)。

**次选(仅当实测 job 允许 breakaway)**:`Popen(... CREATE_BREAKAWAY_FROM_JOB | DETACHED_PROCESS |
CREATE_NEW_PROCESS_GROUP, stdout=log, stderr=err)`;breakaway 失败必须回退主手段,不得静默降级成
"假脱离"。

目标硬指标:**父 agent 会话/进程树结束后,probe 进程仍存活、日志继续增长。**

## 4. 日志(**必改:别进 git**)

- **不要 `| tail`**(缓冲致"停在某处突然死"假象)。
- stdout → `memory_store/m6b_entry1_<timestamp>.out.log`;stderr →
  `memory_store/m6b_entry1_<timestamp>.err.log`。**放 `memory_store/`(已 gitignored 生成物)**,
  不放 `logs/`(那是编年日志 `logs/<date>.md`,且大日志不该入 git)。若坚持放 `logs/`,**必须先确认
  `logs/*.log` 在 .gitignore,否则改 memory_store**。
- run manifest → `memory_store/m6b_entry1_run_manifest.json`(gitignored)。

## 5. 保护(**进程检测必改为按命令行**)

- 启动前检查是否已有探针进程:**按命令行 `CommandLine` 含 `m6b_entry1_probe` 匹配**(WMI 查),
  **不能只匹配 `python.exe` 进程名**(会误判其他 python,令 `--force` 形同虚设)。
- 已有进程 → **默认拒绝启动**,只报告其 pid + 建议(等它/`--resume`/`--force`)。
- **除非显式 `--force`,不并发同一 work_dir / output_path**。
- **不清理当前 work_dir**(resume 需要它)。
- **不覆盖已有 partial / report**——是否覆盖完全交给 probe 自己的 resume 规则。

## 6. probe CLI 兼容(**收紧:只许透传,不许动口径**)

原清单"允许必要的命令行兼容小修"太松。**钉死**:

- 只允许给 probe 加它当前**没有**的 CLI flag 透传(如启动器要传 fingerprint 给 manifest 时,
  可在 probe 加一个只读 `--print-fingerprints` 打印 `closed_class_fingerprint` /
  `cohort_filter_fingerprint` 后退出——纯只读,不跑探针)。
- **绝不许改** default milestones / `lock_at` / `COHORT_CLOSED_CLASS` / verdict / 任何 fingerprint 计算。
- 任何 fingerprint 计算变更都会触发 probe 的 `resume_fingerprint_teeth`(正确地)拒绝续跑——
  启动器**不得**为了"接旧命"去绕过或改写它。

## 7. exit_code 捕获(实现提示)

脱离进程父拿不到子 exit code。用 **wrapper**:`cmd /c "python -u -m weilan.lab.m6b_entry1_probe … &
echo %errorlevel% > <exit_code_path>"`(schtasks/WMI 跑这个 cmd),或让 probe 结束时写 done-marker
(注意被杀时不写,故 wrapper 更可靠)。manifest 记 exit_code_path,`status` 读它判完成/失败。

## 验收(**必含实测脱离**)

1. 启动器 `import` / `--dry-run` 通过(打印将执行的脱离命令 + 路径,不真启动)。
2. `status` 能按命令行正确显示当前是否有 `m6b_entry1_probe` 进程及其 pid。
3. **实测脱离(硬验收,不可省)**:启动一个**短任务**(`--smoke` 或 60s 假 sleep 探针),启动器返回后
   **结束当前 agent 会话/进程树**(或等该回合结束),再查该进程**是否仍存活、日志是否继续增长**。
   存活 = 真脱离;被杀 = 机制无效,回退 schtasks/WMI 重做。**只过 import/dry-run/status、不实测脱离 =
   验收不通过。**
4. **不实际启动新的 10k 长跑**,除非用户明确下令。
5. **不改** `weilan/lab/m6b_entry1_probe.py` 的科学口径(只允许 §6 的只读透传小修)。
6. **不改** STATE/DECISIONS。

## 红线(钉死)

不入 run_all · 不碰 probe 判据/cohort/闭类/marker_null_sentinel/verdict/fingerprint ·
不清理/覆盖 work_dir 与 partial · 不并发同 work_dir(除 --force)· 日志不进 git · 不用 `| tail` ·
脱离不靠"赌 job 配置"的 DETACHED-only(必须 schtasks/WMI 或验证过的 breakaway)· 验收必实测脱离。

## 范围(只此)

允许:新增 `weilan/lab/m6b_entry1_detached_launcher.py`;§6 限定的 probe 只读 CLI 透传小修;
日志 + manifest 写 `memory_store/`;本工单交付记录。

禁止:改 probe 科学口径/判据/闭类/fingerprint;入 run_all;清理/覆盖 work_dir/partial;改 STATE/DECISIONS;
启动第二个抢同 work_dir 的进程(除 --force);DETACHED-only 假脱离。

## 交付记录(Codex 实现后补)

### 改动清单

- 新增 `weilan/lab/m6b_entry1_detached_launcher.py`,不入 `run_all`。
- `start`(默认)通过 WMI `Win32_Process.Create` 启动带 BOM 的 PowerShell wrapper;
  wrapper 用 `Start-Process` 把 probe stdout/stderr 直接重定向到
  `memory_store/m6b_entry1_<timestamp>.{out,err}.log`,并写 exit-code 文件。
- run manifest 写 `memory_store/m6b_entry1_run_manifest.json`,记录 probe/wrapper pid、
  start time、完整命令、work/output/log/exit-code/wrapper 路径及 probe 两项 fingerprint。
- `status` / `stop-check` 按 Python 进程 `CommandLine` 中的
  `-m weilan.lab.m6b_entry1_probe` 匹配;`stop-check` 只查不杀。
- 启动前若已有匹配 probe,默认拒绝;`--dry-run` 只报告将执行内容和拒绝原因;
  只有显式 `--force` 才允许越过并发保护。
- 只透传 `--resume`、`--milestones`、`--bucket`、`--lock-at`;
  未修改 `m6b_entry1_probe.py`。

### 脱离机制实测(必含:短任务跨会话存活证据)

- WMI heartbeat 短任务:创建调用 Python PID `48188` 返回并退出后,worker PID `13148`
  仍存活;其父 PID `25348` 为 `WmiPrvSE.exe`,不是 agent/Bash/PowerShell 调用树。
  heartbeat 在创建者退出后继续从 10 行增长到 12 行,然后正常结束。
- wrapper 短任务:WMI wrapper PID `5752` 的父 PID 同为 `WmiPrvSE.exe`;
  创建调用返回后 wrapper 仍存活,并持有 `python.exe` PID `14244`。
  stdout 得到 `wrapper-out-start`/`wrapper-out-end`,stderr 得到 `wrapper-err`,
  子进程以 7 退出后 exit-code 文件准确为 `7`。
- 验收生成物均在 gitignored 的 `memory_store/`;未启动第二个 10k probe。

### 验收输出(import/dry-run/status)

- `python -m py_compile weilan/lab/m6b_entry1_detached_launcher.py`:PASS。
- import:PASS;读到既有 fingerprints
  `closed_class=35608d22da74377b`,
  `cohort_filter=9dacea457b5cdf49`。
- `status`:识别当前唯一 probe PID `16132`,命令行为
  `python.exe -u -m weilan.lab.m6b_entry1_probe`。
- `--dry-run --resume --milestones 2000,5000,10000 --bucket 1000 --lock-at 10000`:
  打印 WMI/probe 命令及所有路径;发现 PID `16132` 后报告真实启动将被拒绝;
  未写文件、未启动进程。
- 非 dry-run 并发保护:在 PID `16132` 存活时返回 exit code 2,未启动第二个 probe。
- `stop-check`:报告 PID `16132`,明确不终止进程。

### 运行交接 / runbook

#### 已验证事实

- 脱离机制为 WMI `Win32_Process.Create`:
  `WmiPrvSE.exe → powershell wrapper → python probe`,不依赖
  `DETACHED_PROCESS` 假脱离。
- wrapper 将 stdout/stderr 直接写入 `memory_store/`,正常结束时写
  `<timestamp>.exit_code.txt`;manifest 记录 probe pid、wrapper pid、命令、路径和 fingerprints。
- `status` 的判断顺序:
  1. 按 Python `CommandLine` 查 `-m weilan.lab.m6b_entry1_probe`;
  2. 读 manifest 的 pid;
  3. 读 exit-code 文件判断 completed/failed。
- `stop-check` **只查不杀**;任何终止操作都不属于启动器职责。

#### 2026-06-18 运行现场

- 最近一次 manifest:
  `memory_store/m6b_entry1_run_manifest.json`;
  probe PID `35788`,命令含 `--resume --milestones 2000,5000,10000
  --bucket 1000 --lock-at 10000`。
- 该 PID 已不存在;manifest 显示 `not-running-no-exit-code`;
  stdout 到 9k,stderr 为空,exit-code 文件缺失。含义是**未正常收尾**,
  不是 completed/failed 的可判定退出。
- 旧 JSON work_dir 仍在 `memory_store/m6b_entry1_work`,盘上 cursor `9400`;
  official artifact 仍只到 5k。不要删除、覆盖或拿 SQLite 原地 resume。
- Claude 后续已把 probe 运行 backend 改为 SQLite,但未启动新任务、未产生 `store.db`;
  因而当前只有 JSON 中断基线,没有 SQLite 对照数据。

#### 下个 agent 的安全起手式

```powershell
python -m weilan.lab.m6b_entry1_detached_launcher status
Get-Content memory_store\m6b_entry1_run_manifest.json -Raw
Get-Content memory_store\m6b_entry1_20260618_195737_583680.out.log -Tail 30
```

然后必须先做路径隔离:

```text
旧 JSON:
  work_dir     = memory_store/m6b_entry1_work
  artifact     = memory_store/m6b_entry1_probe.json
  manifest/log = 现有文件,只读保留

新 SQLite:
  work_dir     = 新目录
  artifact     = 新文件
  manifest/log = 新前缀
  start        = 从 0,不得 --resume 旧 JSON
```

当前 probe/launcher 尚未暴露独立 `--work-dir` / `--output-path` / manifest-prefix 参数。
因此**下一步应先补受限路径透传和路径级并发检测**,再启动 SQLite 10k;
不得通过手工移动/删除旧目录来“腾位置”。

#### 交接判断表

```text
有匹配 probe PID                         → 正在运行,默认不再启动
无 PID + exit-code=0                     → 正常完成
无 PID + exit-code!=0                    → 正常捕获的失败
无 PID + 无 exit-code                    → 外部终止/异常失联,查 stdout、stderr、work cursor
backend/config 改变                      → 不得 resume 旧生命
work_dir/output_path 与已有对照重合       → 不得启动
```

### 未决问题

- 启动器 manifest 当前只有科学 fingerprints,尚未记录 backend/config fingerprint。
  SQLite 对照前应加入 backend、active-window、recurrence-externalized 等运行配置。
- manifest 当前是单固定文件,会被下一次正式启动覆盖;对照运行应保留 per-run manifest,
  固定 manifest 只作为 latest 指针或复制一份历史快照。
- 当前 launcher 只能检测同模块命令行,不能区分不同 work_dir。路径透传落地后,
  并发保护必须按 `work_dir + output_path` 判断,不能简单放宽为任意 `--force`。
