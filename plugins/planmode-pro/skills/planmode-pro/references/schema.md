# PlanMode Pro schema 2.0

The renderer accepts one UTF-8 JSON object. All user-visible data is embedded into the output fragment. Schema 2.0 makes PlanMode Pro a passive card renderer: correlation metadata never controls whether another card is created.

## Envelope

```json
{
  "schemaVersion": "2.0.0",
  "gateId": "unique-card-id",
  "flowId": "optional-related-card-group",
  "sequence": 23,
  "stage": "optional concise card label",
  "brief": "optional concise context",
  "questions": []
}
```

- `schemaVersion`, `gateId`, and `questions` are required.
- `gateId` is a non-empty caller-supplied card identifier. The stateless renderer echoes it but cannot verify uniqueness across conversation history.
- `flowId` is optional non-empty grouping metadata. It never starts or continues a workflow.
- `sequence` is optional positive-integer correlation metadata. It may contain gaps and has no increment rule.
- `round` is not supported.
- `stage` and `brief` are optional non-empty user-visible strings.
- `questions` contains 1-6 unique question IDs.
- Every question requires `id`, `type`, and `prompt`; `description` is optional.
- `required` is an optional boolean and defaults to `true`. An unanswered question with `required: false` may be skipped.
- Every selectable option, ranking item, matrix row/column, scale value, and allocation item requires stable `id`, `label`, and non-empty `description` strings.
- Strings are plain local content. The template performs no network requests.
- `recommended` is not supported. PlanMode Pro renders neutral choices only.

## Question union

### `single_choice`

Requires `options` with 1-6 `{ "id", "label", "description" }` entries. `allowOther` defaults to `false`; when it is `true`, non-empty `otherDescription` is required and the card adds one free-text Other choice.

### `multi_choice`

Uses the same option-entry rules. `allowOther` defaults to `false`; when it is `true`, non-empty `otherDescription` is required. `minSelections` defaults to 1; `maxSelections` defaults to the option count plus Other when enabled. The bounds must be attainable.

### `ranking`

Requires 2-6 `items` with `id`, `label`, and `description`. The initial array order is the initial answer and must remain a unique permutation.

### `matrix_choice`

Requires 1-6 `rows` and 2-4 `columns`. Both use required `{ "id", "label", "description" }` entries. Every row requires exactly one column answer when the question is answered.

### `scale_choice`

Requires 3-7 `values` with `id`, `label`, and `description`. `defaultValueId` must reference one of those stable value IDs. A default is valid input but does not count as user completion until the user changes it or explicitly continues.

### `allocation`

Requires 2-6 `items`, numeric `min`, numeric `max` greater than `min`, and positive `step`. Each item requires `id`, `label`, `description`, and a finite aligned `defaultValue` from `min` through `max`. The sum of current values only needs to be greater than zero; it is not locked to 100.

The effective ratio of each item is calculated as `itemValue / totalWeight`, where `totalWeight` is the sum of all current values. Submissions include the original values, `totalWeight`, and normalized ratios.

## Submission

```json
{
  "kind": "planmode_pro_submission",
  "schemaVersion": "2.0.0",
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

Consumers may understand existing schema 1.3 submissions and the legacy `planmode_pro_visual_submission` kind for conversation compatibility. New cards never generate them.
