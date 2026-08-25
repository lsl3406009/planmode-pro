---
name: planmode-pro
description: Render compact, caller-authored PlanMode Pro advisory decision cards inside supported ChatGPT and Codex conversations. Start only from an explicit one-card request or an explicitly authorized bounded decision session; while that session remains active, later mature cards in the same scope do not require the user to repeat the skill name. Supports single choice, multiple choice, ranking, matrix, scale, and relative-weight allocation. Never invent decision strategy, silently preselect an answer, or treat a submission as automatic continuation.
---

# PlanMode Pro

Render a local, self-contained inline advisory decision card. PlanMode Pro displays caller-authored questions, option explanations, non-binding advice, validates local input, and returns structured answers. The caller still owns decision timing, option generation, the substance of every recommendation, interpretation, and any decision ledger. A bounded session lets that caller continue with later mature cards in the same authorized scope; the card renderer itself never decides to continue.

## Invocation boundary

1. Start only when the user or current task explicitly requests either one PlanMode Pro card or a bounded PlanMode Pro decision session. Merely encountering an unresolved, high-impact, interdependent, aesthetic, spatial, experiential, or prototype-dependent decision does not start one.
2. A bounded-session authorization must identify a meaningful planning scope. It remains active only for that scope until the objective is resolved, the user pauses or ends it, the topic materially changes, or the next decision would expand the authorized scope.
3. The caller must decide that each question is mature, author its questions, explanations, and advice, and choose whether another card is useful. If analysis, evidence, references, or prototypes are still needed, do that work outside PlanMode Pro first.
4. Treat a `planmode_pro_submission` as structured user input, never as an automatic invocation. After interpreting it, the caller may render one later mature card without another mention of `$planmode-pro` only when the same bounded session is still active. Render at most one card per assistant turn.
5. Do not infer session authorization or continuation from `flowId`, `sequence`, a previous card, or the existence of another unresolved decision. A one-card request ends after that card unless the user or current task separately authorizes a bounded session.
6. Read [references/schema.md](references/schema.md) completely before authoring gate data.

## Advisory gate rules

1. Render only the questions, choices, explanations, and advice supplied by the caller. Do not add, remove, reorder, reinterpret, or fabricate any of them.
2. Schema 2.1 advice is explicit and non-binding. Show the recommended answer, rationale, reconsideration condition, and confidence separately from the answer controls. Never preselect, highlight, or mark an answer complete because it was recommended.
3. When evidence does not support a responsible recommendation, use `recommendation: null`, explain the missing basis, and state what would permit a later recommendation. Do not manufacture certainty to satisfy the field.
4. In schema 2.1, every option, ranking item, matrix row/column, scale value, and allocation item has a concise `description` (what it means), `rationale` (why it belongs in the comparison), and `tradeoffs` (its main benefit and cost). Expose all three through the circular `!` trigger immediately after the corresponding text. The trigger must be independently focusable and open a visible, closable inline explanation on click or tap; hover-capable hosts may also show a concise tooltip. Schema 2.0 cards retain their description-only behavior.
5. Question authors may make a question optional with `required: false` and may enable a free-text Other choice with `allowOther: true`. Schema 2.1 Other choices also require their inclusion rationale and tradeoffs.
6. When the user needs explicit refusal paths such as “都不合适” or “证据不足”, the caller should include them as ordinary fully described choices. PlanMode Pro does not inject them automatically.
7. Use stable question and choice IDs. When a question has `description`, place the same circular explanation trigger immediately after its prompt.
8. A gate contains 1-6 related, mature questions. Choose the question type that matches the decision semantics; do not force type variety for its own sake.

## Correlation metadata

- `gateId` is required and identifies one card and its submission.
- `flowId` is optional grouping metadata. It does not authorize, start, or continue a session.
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

Each explicit submit or retry action delivers one `planmode_pro_submission` through `window.openai.sendFollowUpMessage` when that host method exists. The follow-up contains only a short identification prefix and the structured submission; it carries no instruction to update a ledger, continue a flow, or render another card. Treat resolution of the host call as confirmation that the send UI was opened, not proof that the user confirmed its dialog.

When the host does not expose `sendFollowUpMessage`, the same complete follow-up text is copied to the clipboard from the user's “我填好了” action. The completion strip must say that the content was copied and tell the user to paste it into the conversation. Do not silently treat a copied value as conversation input, and do not copy after an available send method rejects because the host may already have accepted the message.

Treat the returned answers as ordinary user input in the current task. The caller owns all interpretation. In an active bounded session, it may later render another independently mature card in the same scope; outside such a session, another card needs a new explicit request. For compatibility, understand existing submissions that contain schema 1.3 `round` metadata or use `planmode_pro_visual_submission`, but never generate those formats and never treat them as automatic invocation.

After the host send UI opens or a clipboard copy succeeds, the card collapses to a compact result strip without discarding its in-message state. The strip must provide both `查看 / 修改` and an explicit retry action (`再次发送` or `再次复制`). Reopening restores every answer for review or editing, and the user can collapse the card again without redelivery. If reopened answers differ from the last delivered snapshot, the result strip must visibly identify those changes as not yet redelivered.

## End-to-end acceptance

Pass acceptance in a fresh task only when all of these occur:

- Explicit invocation works in any collaboration mode.
- A single-card request stops after that card; an explicitly authorized bounded session can continue within its stated scope without repeating the skill name.
- Without an explicit initial request or an active bounded session, PlanMode Pro does not appear, even when the task contains high-impact unresolved decisions.
- A schema 2.1 gate renders with required `gateId`, structured option explanations, per-question advice, and without `flowId` or `sequence`.
- A legacy schema 2.0 gate still renders with description-only items and no advice.
- Optional `flowId` and `sequence` are echoed without controlling workflow.
- Optional questions can be skipped and required questions block incomplete submission.
- Every circular `!` trigger exposes meaning, inclusion rationale, and tradeoffs by tap at mobile widths without changing the associated answer.
- Advice is readable at 320px and 736px in light and dark themes, is never copied into the user's answer, and never completes or preselects an input.
- With host send support, the first submit action opens the send confirmation once, preserves all answers, and allows the user to reopen, modify, or explicitly retry after cancelling the host dialog.
- Without host send support, “我填好了” copies the exact structured follow-up text once, preserves all answers, and allows the user to reopen, modify, or explicitly copy again if the clipboard is overwritten.
- Reopening and re-collapsing never sends or copies by itself; only the explicit submit or retry action performs delivery.
- The host and card do not automatically render a follow-up card after submission. Only the caller may later render one after interpreting the answer and confirming that an authorized bounded session remains active.
- The flow never switches to an external runtime, hosted service, persistence layer, or textual pseudo-form.

Static rendering or standalone-browser tests do not prove host submission behavior.

## Constraints

- Gates never use `fetch`, XHR, WebSocket, remote images, fonts, scripts, services, storage, external runtimes, or model-context bridge calls. Host writes occur only from an explicit submit or retry action: use `window.openai.sendFollowUpMessage` when available, otherwise write the same follow-up text to the clipboard. Never repeat either write automatically.
- One question is visible at a time; no full-screen mode and no internal vertical scrolling.
- Target widths are 320-736px with light/dark host themes, keyboard access, touch targets, and reduced motion.
- Recommendations are caller-authored display data. Keep them visually distinct from answer controls and never use them as defaults, answer state, or submission content.
- Single choice may advance immediately. Ranking must support whole-row drag plus explicit up/down buttons.
- Show each question's human-readable type in the same fixed header position.
- During ranking drag, render a pointer-following card and animate neighboring rows. Start after a small movement, then reorder when the pointer enters an adjacent logical row with a small directional guard; never read animated visual positions for swap boundaries. Retain explicit up/down controls.
- Treat allocation values as relative weights. Return each ratio as `value / totalWeight`; require only valid values and `totalWeight > 0`.
- Keep answer validity separate from user completion. Use a hollow current-step marker and reserve the filled progress state for user-completed questions. Do not mark default ranking, scale, or allocation answers as filled until the user changes them or explicitly continues from that question.
- Application state exists only in the visualization message. Do not persist drafts or answers elsewhere.
