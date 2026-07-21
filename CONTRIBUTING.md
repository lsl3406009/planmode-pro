# Contributing to PlanMode Pro

感谢你改进 PlanMode Pro。提交代码前请先确认变更保持插件的核心边界：跨协作模式运行、保守自动触发、无外部服务、无持久化，并使用 follow-up 消息返回结构化答案。

## 开发流程

1. Fork 仓库并从 `main` 创建短生命周期分支。
2. 只在 `plugins/planmode-pro` 中修改正式插件实现；同步更新相关 schema、fixture 和文档。
3. 运行 `python -m unittest discover -s tests -v`。
4. UI 变更需在 320px 与 736px、亮色与暗色主题下验证，并在 PR 中附截图或录屏。
5. 提交 PR，说明用户影响、协议变化、验证结果和兼容性。

## 设计约束

- 不添加 `.mcp.json`、`.app.json`、桌面运行时或网络服务。
- 不使用 `fetch`、XHR、WebSocket、外部字体、远程脚本或持久化存储。
- 显式点名在任意协作模式下均可触发；自动触发只用于会实质影响后续工作的高影响或相互依赖决策。
- 事实查询、简单是非题和普通单项澄清不得自动触发题卡。
- 所有可选项必须使用稳定 ID，并提供非空 `description`。
- 新卡只生成 `planmode_pro_submission`；旧 kind 仅用于消费兼容。
- 不把静态浏览器渲染冒充真实多轮验收；多轮流程必须分别在新的非 Plan Mode 和 Plan Mode 任务中验证。

## 版本与变更记录

发布变更使用语义化版本。面向用户的行为、schema 或兼容性变化必须更新 `CHANGELOG.md`；schema 破坏性变更需要新的主版本并明确迁移说明。
