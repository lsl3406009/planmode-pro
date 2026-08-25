# PlanMode Pro

> 用紧凑、可校验、带非强制建议的内嵌题卡推进有界决策会话。

![PlanMode Pro 六题型示例](docs/assets/planmode-pro-demo.png)

PlanMode Pro 是一个纯技能 Codex 插件。它从一次明确的单卡请求或有范围的会话授权开始，把调用方已经设计好的问题、选项解释和非强制建议渲染成消息内题卡，再通过 `window.openai.sendFollowUpMessage` 将结构化答案送回同一会话。它不判断决策时机，也不生成选项或建议；有界会话中的后续题卡仍由上层调用方在解释提交后逐张决定。

它可在包括 Plan Mode 在内的各种协作模式中被显式调用，但底层仍是“内嵌题卡 + follow-up 消息”，不是平台原生 `request_user_input`。

## 特性

- 支持所有协作模式；首次题卡必须来自明确的单卡请求或有范围的会话授权，高影响或相互依赖的决策本身不会自动触发。
- 在有界会话内，上层调用方解释一次提交后，可以继续呈现同范围内的一张成熟题卡，无需用户重复点名；提交事件和 `flowId` 都不会机械续接。
- 题卡内容完全由调用方提供；插件不添加、删改、排序或自行生成建议。
- schema 2.1 为每个选项分别呈现含义、为何纳入、收益与代价，并为每题显示推荐答案、理由、改选条件和置信度。
- 建议与答案控件分离，不会预选、突出、标记完成或进入用户提交；证据不足时可以明确显示暂不推荐。
- 支持单选、多选、排序、矩阵、量表和相对权值分配六种题型。
- “其他”与题目必答性均由调用方配置；可选题可以明确跳过。
- 一次显示一题，适配 320–736px、亮暗主题、键盘、触控和减少动画偏好。
- 使用必填 `gateId` 标识单张题卡；可选 `flowId` 和 `sequence` 只作关联元数据，不授权或控制会话。
- 每个题目和选项都支持紧跟文本的 `!` 说明；schema 2.1 的选项说明分为含义、为何纳入、收益与代价，并可通过键盘、鼠标点击或移动端轻触打开。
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

在任意协作模式中显式请求单卡：

```text
使用 PlanMode Pro 呈现下面这组已经设计好的决策题。
```

也可以一次授权一段有范围的讨论：

```text
使用 PlanMode Pro 开始“首版玩法闭环”的有界决策会话，直到该范围完成或我说暂停。
```

只有用户或当前任务明确请求单卡，或明确授权有界会话时，才会出现首张题卡。单纯出现高影响、相互依赖或尚未解决的决策不会触发插件。调用前应由主 Agent 或专业流程完成事实核验、方案生成、参考图或原型等必要工作，并确认问题已经适合让用户判断。

每张卡支持 1–6 个调用方已经准备好的问题。Plan Mode 是常见用法之一，但不是使用前提。

提交后，题卡收起为可恢复的紧凑结果条。答案继续保留在当前可视化消息中，可重新打开查看或修改，也可显式再次发送；没有直接发送能力的宿主则可再次复制。重新打开或收起本身不会发送、复制或触发另一张题卡。

单卡请求在提交后结束。有界会话中，上层调用方先解释结果，再判断同一范围内是否已有另一张成熟题卡；如果有，每个 assistant turn 最多继续一张，无需重复点名。用户暂停、目标完成、主题发生实质变化或下一问题扩大授权范围时，会话停止。`flowId` 和 `sequence` 永远不能代替该授权判断。

## 建议与选项解释

新卡使用 schema `2.1.0`。每个可选项包含：

- `description`：选择它具体意味着什么；
- `rationale`：为什么它值得进入本次比较；
- `tradeoffs`：它的主要收益，以及对应成本或风险。

每题的 `advice` 使用与该题型相同的结构化答案表示推荐，并附带 `rationale`、`reconsiderWhen` 和 `confidence`。推荐只作为透明的专业判断显示，不改变用户答案。证据不足时使用 `recommendation: null`，不能为了填字段制造结论。

完整结构与 schema 2.0 兼容规则见 [schema 参考](plugins/planmode-pro/skills/planmode-pro/references/schema.md)。

## 六种题型

| 题型 | 数据类型 | 核心校验 |
| --- | --- | --- |
| 单选 | `single_choice` | 选择一个稳定选项 ID；“其他”由调用方按需启用 |
| 多选 | `multi_choice` | 最少/最多选择数量 |
| 排序 | `ranking` | 唯一、完整的项目排列 |
| 矩阵 | `matrix_choice` | 每行恰好选择一列 |
| 量表 | `scale_choice` | 选择一个稳定量表值 ID |
| 相对权值 | `allocation` | 总权值大于 0，比例自动归一化 |

六种题型都支持 schema 2.1 建议；题型应该匹配决策语义，而不是为了展示功能强行混用。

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
