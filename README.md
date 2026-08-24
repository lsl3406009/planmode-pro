# PlanMode Pro

> 按需呈现紧凑、可校验、保持中立的内嵌决策题卡。

![PlanMode Pro 六题型示例](docs/assets/planmode-pro-demo.png)

PlanMode Pro 是一个纯技能 Codex 插件。它只在被明确调用时，把调用方已经设计好的问题渲染成消息内题卡，再通过 `window.openai.sendFollowUpMessage` 将结构化答案送回同一会话。它不判断决策时机，不生成或推荐选项，也不自动进入下一张题卡。

它可在包括 Plan Mode 在内的各种协作模式中被显式调用，但底层仍是“内嵌题卡 + follow-up 消息”，不是平台原生 `request_user_input`。

## 特性

- 支持所有协作模式，但只接受显式调用；高影响或相互依赖的决策也不会自动触发。
- 题卡内容完全由调用方提供；插件不添加、删改、排序或推荐选项。
- 支持单选、多选、排序、矩阵、量表和相对权值分配六种题型。
- “其他”与题目必答性均由调用方配置；可选题可以明确跳过。
- 一次显示一题，适配 320–736px、亮暗主题、键盘、触控和减少动画偏好。
- 使用必填 `gateId` 标识单张题卡；可选 `flowId` 和 `sequence` 只作关联元数据，不控制工作流。
- 每个题目和选项都支持紧跟文本的 `!` 说明；说明入口可通过键盘、鼠标点击或移动端轻触打开。
- 排序同时支持整行拖动与上下移动按钮；相对权值按 `value / totalWeight` 自动归一化。
- 新卡提交 `planmode_pro_submission`，同时识别历史卡片的 `planmode_pro_visual_submission`。
- 宿主支持会话发送时打开确认界面；不支持时从“我填好了”动作复制同一份结构化结果到剪贴板。
- 提交后的紧凑结果条可重新打开并恢复全部答案，也可再次发送或复制；未重新提交的修改会明确标记。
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
使用 PlanMode Pro 呈现下面这组已经设计好的决策题。
```

只有用户或当前任务明确要求使用 PlanMode Pro 时才会渲染题卡。单纯出现高影响、相互依赖或尚未解决的决策不会触发插件。调用前应由主 Agent 或专业流程完成事实核验、方案生成、参考图或原型等必要工作，并确认问题已经适合让用户判断。

每张卡支持 1–6 个调用方已经准备好的问题。Plan Mode 是常见用法之一，但不是使用前提。

提交后，题卡收起为可恢复的紧凑结果条。答案继续保留在当前可视化消息中，可重新打开查看或修改，也可显式再次发送；没有直接发送能力的宿主则可再次复制。重新打开或收起本身不会发送、复制或触发另一张题卡。若之后还需要另一张卡，必须由用户或当前任务再次明确调用；`flowId` 和 `sequence` 不会触发连续提问。

## 六种题型

| 题型 | 数据类型 | 核心校验 |
| --- | --- | --- |
| 单选 | `single_choice` | 选择一个稳定选项 ID；“其他”由调用方按需启用 |
| 多选 | `multi_choice` | 最少/最多选择数量 |
| 排序 | `ranking` | 唯一、完整的项目排列 |
| 矩阵 | `matrix_choice` | 每行恰好选择一列 |
| 量表 | `scale_choice` | 选择一个稳定量表值 ID |
| 相对权值 | `allocation` | 总权值大于 0，比例自动归一化 |

完整输入和提交结构见 [schema 参考](plugins/planmode-pro/skills/planmode-pro/references/schema.md)。

## 数据与安全边界

- 题目数据直接嵌入生成的 HTML 片段，不调用 `fetch`、XHR、WebSocket 或远程资源。
- 草稿只存在于当前可视化消息，不写入本地或云端数据库。
- 宿主支持时，唯一的会话写操作是用户提交时调用 `window.openai.sendFollowUpMessage`；宿主不支持该方法时，只允许由同一用户动作将完整结果写入剪贴板。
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
