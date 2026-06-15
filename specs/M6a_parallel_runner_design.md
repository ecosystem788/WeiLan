# M6a-PARALLEL-RUNNER 设计(run_all 套件级并行:墙钟根治)

状态:**考前申报(2026-06-14,用户裁定"并行现在就做"。先于 probe 运行)**。
归属:REGRESSION 性能 / WALL-5 parallel probe harness 的前置。承 REGRESSION-TIER-1
(分层已止血,本站做墙钟根治)。**只做测试 runner 的套件间并行,不碰任何 check
逻辑、不碰主帧循环、不改语义。**

## 问题

分层后日常快层仍 ~650s(m4c 85s / m4a 66s 等嵌入重套件),全网 ~830s,串行。日常
迭代太长。真正的墙钟杠杆是并行(本机 4 物理核 / 8 线程)。

## 关键事实:套件级并行对结果/确定性安全(读 embedding_provider 实证)

- 每套件是独立子进程(`subprocess.run`),各自 `tempfile.mkdtemp`,内部确定性不变。
- 唯一跨进程共享可变态 = `memory_store/embedding_cache.json`。其写路径(读源码):
  整本快照 → `.{pid}.tmp`(pid 隔离,无 tmp 冲突)→ `os.replace`(同盘原子重命名);
  向量是 text 的纯函数,JSON float 精确往返;`_load_cache` 对坏文件 try/except 降级。
- 故并行的**唯一**后果是缓存条目竞争丢失(last-writer-wins → 重算,效率损失),
  **绝不损坏文件、绝不改任一套件 PASS/FAIL、绝不改 bit 级向量**。
- **结论:套件级并行对每套件判定与 bit 级结果安全;只影响缓存命中率。**

## 红线

1. **并行不进主帧循环**(宪法红线 5)。这里并行的是 runner 的**套件之间**(独立子
   进程),不是帧内调度 / 浮点归约顺序——属"确定性安全旁路"。
2. **并行判定集 ≡ 串行判定集**(逐套件 PASS/FAIL 不因并发改变)——可证伪主张,
   probe 必证。
3. 默认 `--jobs 1` = 串行,**行为逐位不变**;并行是显式 opt-in。
4. 缓存原子写不退;并行跑后缓存仍可加载、`model_ref` 匹配(非损坏)。

## 设计

- `run_all` 加 `--jobs N`:线程池启 N 个套件子进程并发(线程仅等子进程,无 GIL
  瓶颈);抽出 `run_modules(checks, jobs)` 供 `main` 与 probe 复用(probe 测的就是
  run_all 真正走的并行路径)。默认 `--jobs 1`。
- 内存:每子进程载 MiniLM ~数百 MB;N=4 ≈ 3GB,16G 足够。默认 jobs 候选 = 物理核
  数 4(probe 后定)。
- 预热(可选,probe 定是否值得):并行前串行编码共享语料,压缩缓存竞争面。

## probe(测先于建,诊断不入 run_all)

`weilan/lab/parallel_runner_probe.py`:代表性嵌入重套件子集,串行 vs `--jobs 4`:

- 断言**判定集逐套件一致**(安全主张);
- 测加速比 = serial_wall / parallel_wall;
- 验 `embedding_cache.json` 并行后仍可加载(`model_ref` 匹配,非损坏);
- 自测有牙:判定集比较器对错位输入必报不一致。

输出落 `memory_store/parallel_runner_probe.json` + 控制台摘要。

## 通过线(probe,可证伪)

1. **判定集 ≡**:并行不改任一套件结果(serial verdicts == parallel verdicts)。
2. **加速比 > 1**:实测倍数记录(不设绝对秒数硬线;受机器/缓存温度影响)。
3. **缓存不坏**:并行后 cache 可加载、`model_ref` 匹配。
4. **比较器有牙**:对错位判定集必报不一致(否则 probe 空洞)。

## 待拍(probe 后,用户裁)

1. 默认 `jobs` 值(候选 = 4)。
2. 是否做预热。
3. `run_all` 是否给快层设默认并行,还是保持显式 `--jobs`(默认串行最安全)。

## 不做(刀口)

不碰 check 逻辑 / 语义 / 帧循环;不引入 GPU;不把并行下放进 kernel / scheduler;
probe 不入 run_all(诊断);默认仍串行,不擅自改默认门禁行为。
