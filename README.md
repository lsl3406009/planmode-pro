# PlanMode Pro

> 在对话中呈现紧凑、可校验、可连续追问的内嵌决策题卡。

![PlanMode Pro 六题型示例](docs/assets/planmode-pro-demo.png)

PlanMode Pro 是一个纯技能 Codex 插件。它把高影响或相互依赖的决策组织成消息内题卡，通过 `window.openai.sendFollowUpMessage` 将结构化答案送回同一会话，并按剩余不确定性继续下一轮或恢复当前任务。

它在包括 Plan Mode 在内的各种协作模式中提供同一会话多轮提问体验，但底层仍是“内嵌题卡 + follow-up 消息”，不是平台原生 `request_user_input`。

## 特性

- 支持所有协作模式：显式点名时触发，也可在高影响或相互依赖的决策出现时自动触发。
- 自动触发保持克制；事实查询、简单是非题和普通单项澄清仍使用自然对话。
- 支持单选、多选、排序、矩阵、量表和相对权值分配六种题型。
- 每道单选题固定提供“其他”选项；填写说明后会即时更新继续或提交状态。
- 一次显示一题，适配 320–736px、亮暗主题、键盘、触控和减少动画偏好。
- 使用稳定 `flowId`、递增 `round` 和唯一 `gateId` 组织自适应多轮决策。
- 每个选项都支持紧跟文本的 `!` 说明；题目也可提供同样的说明入口。
- 排序同时支持整行拖动与上下移动按钮；相对权值按 `value / totalWeight` 自动归一化。
- 新卡提交 `planmode_pro_submission`，同时识别历史卡片的 `planmode_pro_visual_submission`。
- 无后端、无外部网络请求、无持久化存储，不包含 MCP、Apps SDK 或桌面运行时。

## 安装

需要支持插件和内嵌可视化的 Codex/ChatGPT 宿主。推荐将本仓库直接添加为 Git marketplace：

```powershell
codex plugin marketplace add lsl3406009/planmode-pro
codex plugin add planmode-pro@planmode-pro
```

安装后新建任务，使宿主加载最新技能；无需切换到特定协作模式。

本地开发安装：

```powershell
git clone https://github.com/lsl3406009/planmode-pro.git
cd planmode-pro
codex plugin marketplace add .
codex plugin add planmode-pro@planmode-pro
```

卸载：

```powershell
codex plugin remove planmode-pro@planmode-pro
codex plugin marketplace remove planmode-pro
```

## 使用

在任意协作模式中显式调用：

```text
使用 PlanMode Pro 帮我梳理这个功能的高影响决策。
```

技能也允许在任务中遇到会实质改变范围、架构、实施、工作流、风险、优先级或验收的决策时自动触发。多个相互依赖的选择适合用题卡集中处理。事实查询、简单是非题、普通单项澄清，或可以安全假设并直接推进的事项，不会自动触发。

默认每轮询问 1–3 个最高影响问题；只有问题紧密耦合或用户明确要求时才扩展到 6 个。Plan Mode 是常见用法之一，但不是使用前提。

提交后，旧卡会冻结，答案作为结构化 follow-up 进入对话。模型随后使用相同 `flowId` 和 `round + 1` 继续必要的下一轮，或在决策充分时依据全部轮次结果继续完成当前请求。

## 六种题型

| 题型 | 数据类型 | 核心校验 |
| --- | --- | --- |
| 单选 | `single_choice` | 必选一个稳定选项 ID，并始终提供“其他”文本选项 |
| 多选 | `multi_choice` | 最少/最多选择数量 |
| 排序 | `ranking` | 唯一、完整的项目排列 |
| 矩阵 | `matrix_choice` | 每行恰好选择一列 |
| 量表 | `scale_choice` | 选择一个稳定量表值 ID |
| 相对权值 | `allocation` | 总权值大于 0，比例自动归一化 |

完整输入和提交结构见 [schema 参考](plugins/planmode-pro/skills/planmode-pro/references/schema.md)。

## 数据与安全边界

- 题目数据直接嵌入生成的 HTML 片段，不调用 `fetch`、XHR、WebSocket 或远程资源。
- 草稿只存在于当前可视化消息，不写入本地或云端数据库。
- 唯一的宿主写操作是用户最终提交时调用 `window.openai.sendFollowUpMessage`。
- 生成脚本会转义嵌入 JSON 中可能破坏 HTML/脚本边界的字符。
- 当内嵌能力不可用时，技能明确说明限制，不回退到外部应用、托管表单或文本伪表单。

## 项目结构

```text
.
├── .agents/plugins/marketplace.json
├── plugins/planmode-pro/
│   ├── .codex-plugin/plugin.json
│   └── skills/planmode-pro/
│       ├── SKILL.md
│       ├── agents/openai.yaml
│       ├── assets/
│       ├── references/schema.md
│       └── scripts/render_plan_gate.py
├── tests/
└── .github/workflows/validate.yml
```

## 开发与验证

项目只依赖 Python 标准库。修改后运行：

```powershell
python -m unittest discover -s tests -v
python C:\path\to\plugin-creator\scripts\validate_plugin.py plugins/planmode-pro
python C:\path\to\skill-creator\scripts\quick_validate.py plugins/planmode-pro/skills/planmode-pro
```

后两项使用 Codex 内置的 `plugin-creator` 和 `skill-creator` 校验脚本；仓库 CI 会独立执行无需 Codex 安装的结构、schema 和渲染回归。

贡献方式见 [CONTRIBUTING.md](CONTRIBUTING.md)，安全问题请遵循 [SECURITY.md](SECURITY.md)。

## 许可证

[MIT](LICENSE) © 2026 PlanMode Pro contributors
