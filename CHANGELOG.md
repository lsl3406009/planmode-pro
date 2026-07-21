# Changelog

本项目遵循语义化版本，用户可见变更记录在此文件中。

## [0.2.0] - 2026-07-21

### Changed

- 移除 Plan Mode 门禁，显式调用现在可在任意协作模式中运行。
- 允许在高影响或相互依赖的决策出现时保守自动触发，同时排除普通事实查询与低影响澄清。
- 多轮结束后恢复并完成当前请求，不再默认要求输出计划。
- 将题卡错误、续接消息、schema、fixture 和宿主元数据改为模式无关表述。

### Compatibility

- 提交结构仍为 `planmode_pro_submission`，schema 保持 `1.2.0`。
- 继续消费历史题卡中的 `planmode_pro_visual_submission`，但不生成该旧类型。

## [0.1.0] - 2026-07-20

### Added

- 最初面向 Plan Mode 的内嵌多轮决策题卡流程。
- 单选、多选、排序、矩阵、量表和相对权值分配六种题型。
- 响应式、亮暗主题、键盘、触控和减少动画支持。
- `planmode_pro_submission` 结构化 follow-up 协议。
- 对旧 `planmode_pro_visual_submission` 的消费兼容。
- 无后端、无网络、无持久化的纯技能插件结构。
