# PlanMode Pro repository guidance

## Source of truth

- The publishable plugin lives in `plugins/planmode-pro`.
- Keep the plugin folder name, manifest `name`, skill folder, and skill frontmatter name equal to `planmode-pro`.
- Keep `.agents/plugins/marketplace.json` installable as the `planmode-pro` Git marketplace.

## Product boundaries

- Start cards in any collaboration mode only from an explicit one-card request or an explicitly authorized bounded decision session. An active session may continue with one later mature card per assistant turn inside the same scope without repeating the skill name.
- Never start from an unresolved decision alone, select decision timing, generate decision strategy, fabricate advice, maintain a decision ledger, or treat a submission as automatic continuation.
- Render caller-authored, non-binding recommendations separately from answer controls. Never preselect, highlight, or submit an answer because it was recommended.
- Keep `gateId` as required submission identity. Treat optional `flowId` and `sequence` as non-controlling correlation metadata that cannot authorize or continue a session; do not support `round`.
- New cards use schema 2.1 structured option explanations and per-question advice. Continue rendering legacy schema 2.0 cards without silently inventing missing advice.
- Use inline cards plus `window.openai.sendFollowUpMessage`; do not claim native `request_user_input` behavior.
- Do not add MCP, Apps SDK, desktop runtimes, hosted services, network requests, remote assets, or persistence.
- Generate only `planmode_pro_submission`. Advice remains display metadata and is not copied into answers. Accept `planmode_pro_visual_submission` solely for existing-card compatibility.

## Validation

- Run `python -m unittest discover -s tests -v` after every behavior or schema change.
- Run Codex `skill-creator` quick validation and `plugin-creator` plugin validation before release when those bundled tools are available.
- UI changes require fresh browser checks at 320px and 736px in light and dark themes, plus a real new-task explicit-invocation submission test.
- Update `README.md`, `CHANGELOG.md`, schema docs, fixtures, and screenshots when their described behavior changes.

## Release hygiene

- Use semantic versions in the public plugin manifest; do not publish local Codex cachebuster suffixes.
- Do not commit `__pycache__`, Playwright session data, generated previews, local marketplace config, credentials, or user-specific paths.
