# PlanMode Pro schema 1.3

The renderer accepts one UTF-8 JSON object. All user-visible data is embedded into the output fragment.

## Envelope

```json
{
  "schemaVersion": "1.3.0",
  "flowId": "stable-decision-flow-id",
  "round": 1,
  "gateId": "unique-round-gate-id",
  "stage": "optional concise round label",
  "brief": "optional concise context",
  "questions": []
}
```

- `schemaVersion`, `flowId`, `round`, `gateId`, and `questions` are required.
- `flowId` stays unchanged across all rounds in one task. `round` is a positive integer, starts at 1, and increments by exactly one. `gateId` is unique per round.
- `stage` is an optional concise user-visible label such as `目标与边界` or `技术取舍`.
- `questions` contains 1-6 unique question IDs.
- Every question requires `id`, `type`, and `prompt`; `description` is optional.
- Every selectable option, ranking item, matrix row/column, scale value, and allocation item requires stable `id`, `label`, and non-empty `description` strings.
- Strings are plain local content. The template performs no network requests.

## Question union

### `single_choice`

Requires `options` with 1-6 `{ "id", "label", "description", "recommended?" }` entries, `allowOther: true`, and a non-empty `otherDescription`. Every single-choice question therefore renders one additional “其他” option after its declared options. At most one declared option should be recommended.

### `multi_choice`

Uses the same option-entry rules. `allowOther` defaults to false; when it is true, non-empty `otherDescription` is required. `minSelections` defaults to 1; `maxSelections` defaults to the option count plus Other when enabled. The bounds must be attainable.

### `ranking`

Requires 2-6 `items` with `id`, `label`, and `description`. The initial array order is the initial answer and must remain a unique permutation.

### `matrix_choice`

Requires 1-6 `rows` and 2-4 `columns`. Both use required `{ "id", "label", "description" }` entries. Every row requires exactly one column answer.

### `scale_choice`

Requires 3-7 `values` with `id`, `label`, and `description`. `defaultValueId` must reference one of those stable value IDs.

### `allocation`

Requires 2-6 `items`, numeric `min`, numeric `max` greater than `min`, and positive `step`. Each item requires `id`, `label`, `description`, and a finite aligned `defaultValue` from `min` through `max`. The sum of current values only needs to be greater than zero; it is not locked to 100.

The effective ratio of each item is calculated as `itemValue / totalWeight`, where `totalWeight` is the sum of all current item values. Submissions include the original values, `totalWeight`, and normalized ratios.

## Submission

```json
{
  "kind": "planmode_pro_submission",
  "schemaVersion": "1.3.0",
  "flowId": "stable-decision-flow-id",
  "round": 2,
  "gateId": "unique-round-gate-id",
  "stage": "技术取舍",
  "status": "completed",
  "answers": [
    {
      "questionId": "question-id",
      "type": "allocation",
      "value": {
        "type": "allocation",
        "values": { "ux": 4, "quality": 6 },
        "totalWeight": 10,
        "ratios": { "ux": 0.4, "quality": 0.6 }
      }
    }
  ]
}
```

The follow-up prompt tells the host to continue the same decision flow in the current task, update the decision ledger, and either render the next justified round with the same `flowId` and `round + 1`, or stop questioning and continue the user's request with the accumulated decisions. It then includes the complete JSON object. The card sends only once, freezes after success, and does not persist a copy. Consumers also accept the legacy `planmode_pro_visual_submission` kind from cards that already exist in older conversation history, but renderers never generate it.
