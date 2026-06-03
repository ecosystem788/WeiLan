# Logs 目录说明

本目录采用一日一志模式，记录微澜项目的每日开发日志。

## 日志规则

- **一日一文件**：每天一个独立的日志文件
- **文件名格式**：`YYYYMMDD.md`（例如：20260529.md、20260530.md、20260531.md、20260601.md、20260602.md、20260603.md）
- **内容组织**：当天所有阶段记录都写入同一个日期文件
- **阶段标识**：阶段名写在日期文件内部的小节标题中
- **根目录清理**：根目录不再维护 `PROJECT_LOG.md`
- **状态记录**：当前状态、下一阶段、路线判断都写入当天日志

## 信息分工

- 代码保存实现逻辑
- receipt 保存可运行事实证明
- 日志保存当天变更、运行结果和路线判断
- README 保存当前结构、职责和接口边界
- 各处信息各司其职，原则上不重复、不赘述

## 阅读顺序

建议按以下顺序阅读项目文档：

1. `logs/README.md` - 了解日志规则
2. 最新日期日志（例如 `logs/20260601.md`）- 了解最新进展
3. `weilan/README.md` - 了解工程结构和模块职责
4. 当前工作目录的 README - 了解具体模块细节
5. `weilan/receipts/README.md` - 了解 receipt 验证体系
6. `REPOSITORY_TREE.md` - 查看完整目录树和文件清单

## 历史日志

- [20260529.md](20260529.md) - ARCH-RESET、WIR-KERNEL、SEMANTIC-DYNAMICS 第一阶段
- [20260530.md](20260530.md) - SEMANTIC-DYNAMICS-1.close、WIR-SEMANTIC-SPINE-2.close
- [20260531.md](20260531.md) - KERNEL-DYNAMICS-CORE-3.close、Kernel 1.1.close–1.8.close 主链推进
- [20260601.md](20260601.md) - KERNEL-SPINE-READINESS-1.8.close 字段映射修复与代码—日志—目录树对齐
- [20260602.md](20260602.md) - Runtime 4 close、Memory 5 close、Runtime Bias 6 close
- [20260603.md](20260603.md) - Runtime Bias 7.0–7.1

## 注意事项

- 窗口小结只补充下一窗口的临时接续信息
- 前期规划若被修正或废止，在当天日志中说明，不倒回改写旧日志
