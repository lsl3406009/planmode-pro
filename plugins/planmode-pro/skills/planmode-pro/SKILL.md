---
name: planmode-pro
description: Render compact, caller-authored PlanMode Pro decision cards inside supported ChatGPT and Codex conversations. Invoke only when the user or current task explicitly requests PlanMode Pro for an already-framed decision gate. Supports single choice, multiple choice, ranking, matrix, scale, and relative-weight allocation. Never auto-trigger, invent decision strategy, recommend an answer, or continue into another card on its own.
---

# PlanMode Pro

Render a local, self-contained inline decision card. PlanMode Pro is a passive interaction tool: it displays caller-authored questions, validates local input, and returns structured answers. It does not own decision timing, option generation, interpretation, a decision ledger, or workflow continuation.

## Invocation boundary

1. Invoke only when the user or the current task explicitly requests PlanMode Pro. Mentioning an unresolved or high-impact decision is not sufficient.
2. Never invoke implicitly, including for high-impact, interdependent, aesthetic, spatial, experiential, or prototype-dependent decisions.
3. The caller must decide that the question is ready, author the questions and options, and choose whether another card is needed. If analysis, evidence, references, or prototypes are still needed, do that work outside PlanMode Pro first.
4. A `planmode_pro_submission` is structured user input, not an automatic invocation. Do not render another card unless the user or current task explicitly invokes PlanMode Pro again.
5. Read [references/schema.md](references/schema.md) completely before authoring gate data.

## Neutral gate rules

1. Render only the questions and choices supplied by the caller. Do not add, remove, reorder, reinterpret, or recommend choices.
2. Do not use recommendation badges or hidden defaults intended to steer the user.
3. Question authors may make a question optional with `required: false` and may enable a free-text Other choice with `allowOther: true`.
4. When the user needs explicit refusal paths such as “都不合适” or “证据不足”, the caller should include them as ordinary described choices. PlanMode Pro does not inject them automatically.
5. Use stable question and choice IDs. Give every option, ranking item, matrix row/column, scale value, and allocation item a concise `description`. Render descriptions only through the circular `!` tooltip trigger immediately after the corresponding text. When a question has `description`, place the same trigger immediately after its prompt.
6. A gate contains 1-6 questions. The caller, not PlanMode Pro, decides how many belong together.

## Correlation metadata

- `gateId` is required and identifies one card and its submission.
- `flowId` is optional grouping metadata. It does not start or continue a workflow.
- `sequence` is optional positive display/correlation metadata. It need not start at 1, remain contiguous, or increase by one.
- Never generate or require `round`. Never infer that another gate should exist from `flowId` or `sequence`.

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

## Submission

The card submits one `planmode_pro_submission` through `window.openai.sendFollowUpMessage`. The follow-up contains only a short identification prefix and the structured submission; it carries no instruction to update a ledger, continue a flow, or render another card.

Treat the returned answers as ordinary user input in the current task. The caller owns all interpretation and any later invocation. For compatibility, understand existing submissions that contain schema 1.3 `round` metadata or use `planmode_pro_visual_submission`, but never generate those formats and never treat them as automatic invocation.

A completed card is frozen and collapses to a compact completion strip.

## End-to-end acceptance

Pass acceptance in a fresh task only when all of these occur:

- Explicit invocation works in any collaboration mode.
- Without explicit invocation, PlanMode Pro does not appear, even when the task contains high-impact unresolved decisions.
- A schema 2.0 gate renders with required `gateId` and without `flowId` or `sequence`.
- Optional `flowId` and `sequence` are echoed without controlling workflow.
- Optional questions can be skipped and required questions block incomplete submission.
- The card submits once, freezes, and returns only structured answers without requesting another card.
- The host does not automatically render a follow-up card after submission.
- The flow never switches to an external runtime, hosted service, persistence layer, or textual pseudo-form.

Static rendering or standalone-browser tests do not prove host submission behavior.

## Constraints

- Gates never use `fetch`, XHR, WebSocket, remote images, fonts, scripts, services, storage, external runtimes, or model-context bridge calls. The only host write is the final `window.openai.sendFollowUpMessage` submission.
- One question is visible at a time; no full-screen mode and no internal vertical scrolling.
- Target widths are 320-736px with light/dark host themes, keyboard access, touch targets, and reduced motion.
- Single choice may advance immediately. Ranking must support whole-row drag plus explicit up/down buttons.
- Show each question's human-readable type in the same fixed header position.
- During ranking drag, render a pointer-following card and animate neighboring rows. Start after a small movement, then reorder when the pointer enters an adjacent logical row with a small directional guard; never read animated visual positions for swap boundaries. Retain explicit up/down controls.
- Treat allocation values as relative weights. Return each ratio as `value / totalWeight`; require only valid values and `totalWeight > 0`.
- Keep answer validity separate from user completion. Use a hollow current-step marker and reserve the filled progress state for user-completed questions. Do not mark default ranking, scale, or allocation answers as filled until the user changes them or explicitly continues from that question.
- Application state exists only in the visualization message. Do not persist drafts or answers elsewhere.
