# weilan.runtime

`runtime` 保存微澜运行控制层。

当前版本：`RUNTIME-CONTROL-4.1`。

## 4.0

4.0 只定义 runtime 最小对象层：

- `RuntimeBoundary`
- `RuntimeReadView`
- `RuntimeControlContext`
- `RuntimeDecision`
- `RuntimeControlReceipt`

4.0 是 schema-only：

- 不读取 `KernelVerifiedWirHandoffEnvelope`
- 不启动 runtime execution
- 不写 memory
- 不创建 output
- 不加载 corpus
- 不连接 vector
- 不启动 frontend
- 不直接修改 kernel / semantic state

## 4.1

4.1 建立第一条真实 runtime 读取路径：

```text
KernelVerifiedWirHandoffEnvelope
→ RuntimeReadView
```

4.1 只读取 verified handoff 并生成 read-only view：

- 保留 `handoff_id`
- 保留 `projection_ref`
- 保留 `verification_ref`
- 统计 object / relation / event / guard refs
- 读取 verified WIR ready
- 读取 kernel authority ready
- 读取 q conservation
- 读取 collapse / trace / regroup chain ready
- 继承 payload-ref-only / kernel-state-not-copied / observation-not-mutated 边界

4.1 仍然不执行 runtime decision，不写 memory，不创建 output，不加载 corpus，不连接 vector，不启动 frontend。

后续 4.2 的入口是：

```text
RuntimeReadView
→ RuntimeControlContext
→ RuntimeDecision
```

runtime 的职责是受控读取 verified WIR / kernel handoff，并生成 side-effect-free control decision。runtime 不拥有 kernel 主权，不绕过 WIR verifier。
