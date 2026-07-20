---
name: planmode-pro
description: Run compact, adaptive multi-round PlanMode Pro decision gates directly inside ChatGPT Plan Mode. Use when the user explicitly names PlanMode Pro, or when a Plan Mode task reaches high-impact decisions that benefit from structured follow-up across one or more rounds. Supports single choice, multiple choice, ranking, matrix, scale, and relative-weight allocation. Never render or submit a decision card outside Plan Mode, and do not use for ordinary low-impact clarifications.
---

# PlanMode Pro

Render a local, self-contained inline decision card for the current Plan Mode task.

## Gate

1. Confirm the current collaboration mode is explicitly Plan. If it is not Plan, reply exactly `PlanMode Pro 仅可在 Plan Mode 中使用。请切换到 Plan Mode 后重试。` and stop. Do not create input JSON, run a renderer, emit an inline-card directive, or submit answers.
2. Use this skill for an explicit invocation or a genuinely high-impact planning decision. Prefer ordinary conversation for a single simple clarification.
3. Read [references/schema.md](references/schema.md) completely before authoring gate data.
4. Ask 1-3 highest-impact questions per round by default; use up to 6 only when the user explicitly requests a larger gate or the questions are tightly coupled. Use stable IDs and give every option, ranking item, matrix row/column, scale value, and allocation item a concise `description`. Render descriptions only through a circular `!` tooltip trigger immediately after the corresponding text. When a question has `description`, place the same trigger immediately after its prompt. Mark a recommendation only when the current evidence supports one.
5. Gates never use `fetch`, XHR, WebSocket, remote images, fonts, scripts, services, storage, external runtimes, or model-context bridge calls. The only host write is the final `window.openai.sendFollowUpMessage` submission.

## Multi-round flow

1. Create one stable `flowId` for the current Plan task and start with `round: 1`. Use a unique `gateId` for each round.
2. After each submission, absorb the answers into a rolling decision ledger with confirmed decisions, unresolved decisions, conflicts, assumptions, and risks. Keep this ledger in conversation context; never persist it externally.
3. Render the next round only when at least one unresolved answer can materially change scope, architecture, implementation, risk, or acceptance. Reuse the same `flowId`, increment `round` by exactly one, and never repeat a resolved question unless a new contradiction requires explicit confirmation.
4. Do not target a fixed number of rounds. Stop asking when the plan is executable, high-impact conflicts are resolved, and remaining uncertainty is low impact. Then produce the complete plan using decisions from every round.
5. If a submission prompt explicitly asks to continue the same decision flow, treat it as an invocation of this skill in the current Plan task. Do not require the user to name the plugin again.

## Render

Create a JSON input file that follows the reference schema, then run:

```powershell
python scripts/render_plan_gate.py --input <gate.json> --output-dir <current-thread-visualizations-directory> --name <lowercase-hyphen-name>
```

The script validates the data and embeds it into `assets/plan-gate-template.html`. Emit the returned file with exactly:

```text
::codex-inline-vis{file="<lowercase-hyphen-name>.html"}
```

Do not link to the generated file and do not fall back to an external app, iframe service, hosted form, or textual pseudo-form if inline cards are unavailable. Explain the limitation instead.

## Continue

The card submits one `planmode_pro_submission` through `window.openai.sendFollowUpMessage`. Treat that follow-up as the user's decisions, update the decision ledger, and either render the next justified round or finish the plan. For compatibility, also accept an existing follow-up whose `kind` is `planmode_pro_visual_submission`; never generate that legacy kind. A completed card is frozen and collapses to a compact completion strip.

## End-to-end acceptance

Pass multi-round acceptance only in a fresh Plan Mode task when all of these occur:

- Round 1 submits through the card and creates a user follow-up message without manual copying.
- The next assistant turn automatically renders a distinct Round 2 card with the same `flowId`, `round: 2`, a unique `gateId`, and no repeated resolved question.
- Submitting Round 2 either produces another justified round or a complete plan that visibly incorporates decisions from both rounds.
- Submitted cards remain frozen, each submission fires once, and the flow never switches to an external runtime, hosted service, or textual pseudo-form.

Static rendering, standalone-browser tests, or two unrelated cards do not prove multi-round acceptance.

## Constraints

- One question is visible at a time; no full-screen mode and no internal vertical scrolling.
- Target widths are 320-736px with light/dark host themes, keyboard access, touch targets, and reduced motion.
- Single choice may advance immediately. Ranking must support whole-row drag plus explicit up/down buttons.
- Show each question's human-readable type in the same fixed header position.
- During ranking drag, render a pointer-following card and animate neighboring rows. Start after a small movement, then reorder when the pointer enters an adjacent logical row with a small directional guard; never read animated visual positions for swap boundaries. Retain explicit up/down controls.
- Treat allocation values as relative weights. Return each ratio as `value / totalWeight`; require only valid values and `totalWeight > 0`.
- Keep answer validity separate from user completion. Use a hollow current-step marker and reserve the filled progress state for user-completed questions. Do not mark default ranking, scale, or allocation answers as filled until the user changes them or explicitly continues from that question.
- Application state exists only in the visualization message. Do not persist drafts or answers elsewhere.
