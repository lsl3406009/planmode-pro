# Contributing to PlanMode Pro

感谢你改进 PlanMode Pro。提交代码前请先确认变更保持插件的核心边界：跨协作模式显式启动、有界会话内受控续接、调用方提供非强制建议、无外部服务、无持久化，并使用 follow-up 消息返回结构化答案。

## 开发流程

1. Fork 仓库并从 `main` 创建短生命周期分支。
2. 只在 `plugins/planmode-pro` 中修改正式插件实现；同步更新相关 schema、fixture 和文档。
3. 运行 `python -m unittest discover -s tests -v`。
4. UI 变更需在 320px 与 736px、亮色与暗色主题下验证，并在 PR 中附截图或录屏。
5. 提交 PR，说明用户影响、协议变化、验证结果和兼容性。

## 设计约束

- 不添加 `.mcp.json`、`.app.json`、桌面运行时或网络服务。
- 不使用 `fetch`、XHR、WebSocket、外部字体、远程脚本或持久化存储。
- 单卡请求或有明确范围的会话授权可在任意协作模式下显式启动；仅有未决问题不得启动题卡。
- 有界会话内，上层调用方解释提交后可以继续呈现同范围内的一张成熟题卡；提交事件和渲染器本身不得自动续接。
- 插件不判断决策时机、不生成选项或建议，也不维护决策账本；它只校验并展示调用方提供的建议。
- `gateId` 用于单卡身份；可选 `flowId` 与 `sequence` 只作关联元数据，不得授权或控制会话。
- schema 2.1 的所有可选项必须使用稳定 ID，并提供非空 `description`、`rationale` 与 `tradeoffs`；每题必须提供结构化 `advice`。
- 建议必须与答案控件分离，不得预选、突出或进入用户提交；证据不足时使用 `recommendation: null`。
- 新卡只生成 `planmode_pro_submission`；旧 kind 仅用于消费兼容。
- 不把静态浏览器渲染冒充真实宿主提交验收；显式调用和提交行为必须在新任务中验证。

## 版本与变更记录

发布变更使用语义化版本。面向用户的行为、schema 或兼容性变化必须更新 `CHANGELOG.md`；schema 破坏性变更需要新的主版本并明确迁移说明。
