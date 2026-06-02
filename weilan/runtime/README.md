# weilan.runtime

`runtime` 保存微澜运行控制层。

当前版本：`RUNTIME-CONTROL-4.0`。

4.0 只定义 runtime 最小对象层：

- `RuntimeBoundary`
- `RuntimeReadView`
- `RuntimeControlContext`
- `RuntimeDecision`
- `RuntimeControlReceipt`

当前 runtime 是 schema-only：

- 不读取 `KernelVerifiedWirHandoffEnvelope`
- 不启动 runtime execution
- 不写 memory
- 不创建 output
- 不加载 corpus
- 不连接 vector
- 不启动 frontend
- 不直接修改 kernel / semantic state

后续 4.1 的入口是：

```text
KernelVerifiedWirHandoffEnvelope
→ RuntimeReadView
```

runtime 的职责是受控读取 verified WIR / kernel handoff，并生成 side-effect-free control decision。runtime 不拥有 kernel 主权，不绕过 WIR verifier。
