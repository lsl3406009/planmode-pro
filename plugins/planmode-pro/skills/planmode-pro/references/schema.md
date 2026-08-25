# PlanMode Pro schema 2.1

The renderer accepts one UTF-8 JSON object. All user-visible data is embedded into the output fragment. New cards use schema 2.1, which adds structured option explanations and caller-authored, non-binding advice. Legacy schema 2.0 cards remain renderable. Neither version lets correlation metadata authorize or continue a bounded decision session.

## Envelope

```json
{
  "schemaVersion": "2.1.0",
  "gateId": "unique-card-id",
  "flowId": "optional-related-card-group",
  "sequence": 23,
  "stage": "optional concise card label",
  "brief": "optional concise context",
  "questions": []
}
```

- `schemaVersion`, `gateId`, and `questions` are required. New cards use `2.1.0`; `2.0.0` is accepted only for backward-compatible rendering.
- `gateId` is a non-empty caller-supplied card identifier. The stateless renderer echoes it but cannot verify uniqueness across conversation history.
- `flowId` is optional non-empty grouping metadata. It never authorizes, starts, or continues a bounded session.
- `sequence` is optional positive-integer correlation metadata. It may contain gaps and has no increment rule.
- `round` is not supported.
- `stage` and `brief` are optional non-empty user-visible strings.
- `questions` contains 1-6 unique question IDs.
- Every question requires `id`, `type`, `prompt`, and—under schema 2.1—`advice`; `description` is optional.
- `required` is an optional boolean and defaults to `true`. An unanswered question with `required: false` may be skipped.
- Every schema 2.1 selectable option, ranking item, matrix row/column, scale value, and allocation item requires stable `id`, `label`, and non-empty `description`, `rationale`, and `tradeoffs` strings.
- Legacy schema 2.0 named items require only `id`, `label`, and `description`.
- Strings are plain local content. The template performs no network requests.
- Item-level `recommended` flags are not supported. Recommendations belong in the question-level `advice` object and never preselect an answer.

## Named item explanations

Schema 2.1 uses this shape wherever the user can inspect a selectable item:

```json
{
  "id": "stable-id",
  "label": "Concise visible label",
  "description": "What selecting or using this item means.",
  "rationale": "Why this item is a meaningful member of the comparison.",
  "tradeoffs": "Its primary benefit and its primary cost or risk."
}
```

The visible label stays compact. The circular `!` trigger exposes the three explanations as “含义”, “为何纳入”, and “收益与代价”.

## Per-question advice

Every schema 2.1 question requires:

```json
{
  "advice": {
    "recommendation": {
      "type": "single_choice",
      "optionId": "stable-id"
    },
    "rationale": "Why this answer is currently recommended.",
    "reconsiderWhen": "The condition under which another answer should be chosen or the recommendation revisited.",
    "confidence": "high"
  }
}
```

- `confidence` is one of `low`, `medium`, or `high`.
- `recommendation` uses the same type-specific answer shape as a submission answer and must reference available IDs. It is display-only: the template does not copy it into answer state, preselect controls, mark the question complete, or include it in the submission.
- `recommendation` may be `null` when the evidence does not support a responsible answer. In that case, `rationale` explains the missing basis and `reconsiderWhen` states what evidence or condition would permit a recommendation.
- Advice is authored by the caller. PlanMode Pro validates and displays it but does not invent its substance.

Recommendation answer shapes are:

| Question type | `recommendation` shape |
| --- | --- |
| `single_choice` | `{ "type": "single_choice", "optionId": "...", "otherText": "only when recommending Other" }` |
| `multi_choice` | `{ "type": "multi_choice", "optionIds": ["..."], "otherText": "only when recommending Other" }` |
| `ranking` | `{ "type": "ranking", "itemIds": ["complete", "unique", "order"] }` |
| `matrix_choice` | `{ "type": "matrix_choice", "selections": { "row-id": "column-id" } }` |
| `scale_choice` | `{ "type": "scale_choice", "valueId": "..." }` |
| `allocation` | `{ "type": "allocation", "values": { "item-id": 4, "other-item": 6 } }` |

## Question union

### `single_choice`

Requires `options` with 1-6 named-item entries. `allowOther` defaults to `false`; when it is `true`, the card adds one free-text Other choice. Schema 2.1 then requires non-empty `otherDescription`, `otherRationale`, and `otherTradeoffs`; schema 2.0 requires only `otherDescription`.

### `multi_choice`

Uses the same option-entry and Other-explanation rules. `minSelections` defaults to 1; `maxSelections` defaults to the option count plus Other when enabled. The bounds must be attainable, and a structured recommendation must satisfy them.

### `ranking`

Requires 2-6 named `items`. The initial array order is the initial answer and must remain a unique permutation. Advice may recommend a different complete permutation without changing that initial answer.

### `matrix_choice`

Requires 1-6 named `rows` and 2-4 named `columns`. Every row requires exactly one column answer when the question is answered or structurally recommended.

### `scale_choice`

Requires 3-7 named `values`. `defaultValueId` must reference one of those stable value IDs. A default is valid input but does not count as user completion until the user changes it or explicitly continues. Advice remains separate from the default.

### `allocation`

Requires 2-6 named `items`, numeric `min`, numeric `max` greater than `min`, and positive `step`. Each item also requires a finite aligned `defaultValue` from `min` through `max`. The sum of current values only needs to be greater than zero; it is not locked to 100. Advice allocation values follow the same range, alignment, completeness, and positive-total rules without replacing the defaults.

The effective ratio of each item is calculated as `itemValue / totalWeight`, where `totalWeight` is the sum of all current values. Submissions include the original values, `totalWeight`, and normalized ratios.

## Submission

```json
{
  "kind": "planmode_pro_submission",
  "schemaVersion": "2.1.0",
  "gateId": "unique-card-id",
  "flowId": "optional-related-card-group",
  "sequence": 23,
  "stage": "空间方案体验反馈",
  "status": "completed",
  "answers": [
    {
      "questionId": "effort-allocation",
      "type": "allocation",
      "value": {
        "type": "allocation",
        "values": { "ux": 4, "quality": 6 },
        "totalWeight": 10,
        "ratios": { "ux": 0.4, "quality": 0.6 }
      }
    }
  ],
  "skippedQuestionIds": ["optional-comment"]
}
```

- The submission always echoes `schemaVersion` and `gateId`.
- `flowId`, `sequence`, and `stage` are echoed only when supplied.
- `answers` contains completed questions only.
- `skippedQuestionIds` is included only when one or more optional questions were left unanswered or explicitly skipped.
- When `window.openai.sendFollowUpMessage` exists, each explicit submit or retry action invokes it once. Resolution means the host send UI opened; it does not prove that the user confirmed that UI.
- When that host method is unavailable, each explicit submit or retry action copies the exact follow-up message once and tells the user to paste it into the conversation. Clipboard copy does not itself create conversation input.
- After the send UI opens or a copy succeeds, the card collapses to a recoverable result strip while retaining answers in the visualization message. The user can reopen, edit, re-collapse without delivery, or explicitly retry delivery; changed but not redelivered answers are visibly identified.
- An available send method that rejects remains an observable submission error; the card does not also copy because the host may already have accepted the message.
- The card does not persist a copy in storage.
- The follow-up message is `PlanMode Pro 结构化提交：<JSON>`. It contains no instruction to continue, update a ledger, or render another card.
- Question advice and option explanation metadata are not included in `answers`; only the user's completed answer state is returned.

The renderer accepts schema 2.0 input for existing cards and echoes `2.0.0` in their submissions. New cards use schema 2.1. Consumers may also understand existing schema 1.3 submissions and the legacy `planmode_pro_visual_submission` kind for conversation compatibility. New cards never generate those older formats.
