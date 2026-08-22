# Changelog

本项目遵循语义化版本，用户可见变更记录在此文件中。

## [0.4.0] - 2026-08-23

### Changed

- 将 PlanMode Pro 收敛为仅在明确调用时运行的被动题卡渲染器；移除高影响决策自动触发、自动续轮、决策账本和推荐答案职责。
- 输入 schema 升级为 `2.0.0`：`gateId` 保持必填，`flowId` 与 `sequence` 改为可选非控制元数据，移除 `round` 及连续递增约束。
- 单选题不再强制注入“其他”；`allowOther` 和题目 `required` 均由调用方配置，可选题可以跳过。
- follow-up 只返回结构化提交，不再要求模型更新账本、判断剩余不确定性或自动生成下一张题卡。
- 移除推荐标记与推荐徽章，保证渲染层不为选项背书。

### Compatibility

- 新卡只生成 schema `2.0.0` 的 `planmode_pro_submission`。
- 对话消费者仍可理解已有 schema `1.3.0` 提交以及历史 `planmode_pro_visual_submission`，但它们不会触发新题卡。

## [0.3.0] - 2026-07-23

### Fixed

- 修复选择“其他”后输入文本时，继续或提交按钮未即时启用的问题；清空文本时按钮会重新禁用。

### Changed

- 所有单选题现在必须设置 `allowOther: true` 和非空 `otherDescription`，确保固定提供“其他”选项。
- 输入 schema 更新为 `1.3.0`；提交协议 kind 保持 `planmode_pro_submission`。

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
