# PlanMode Pro repository guidance

## Source of truth

- The publishable plugin lives in `plugins/planmode-pro`.
- Keep the plugin folder name, manifest `name`, skill folder, and skill frontmatter name equal to `planmode-pro`.
- Keep `.agents/plugins/marketplace.json` installable as the `planmode-pro` Git marketplace.

## Product boundaries

- Render cards in any collaboration mode only when PlanMode Pro is explicitly requested for an already-framed gate.
- Never invoke implicitly, select decision timing, generate decision strategy, recommend an answer, maintain a decision ledger, or continue into another card automatically.
- Keep `gateId` as required submission identity. Treat optional `flowId` and `sequence` as non-controlling correlation metadata; do not support `round`.
- Use inline cards plus `window.openai.sendFollowUpMessage`; do not claim native `request_user_input` behavior.
- Do not add MCP, Apps SDK, desktop runtimes, hosted services, network requests, remote assets, or persistence.
- Generate only `planmode_pro_submission`. Accept `planmode_pro_visual_submission` solely for existing-card compatibility.

## Validation

- Run `python -m unittest discover -s tests -v` after every behavior or schema change.
- Run Codex `skill-creator` quick validation and `plugin-creator` plugin validation before release when those bundled tools are available.
- UI changes require fresh browser checks at 320px and 736px in light and dark themes, plus a real new-task explicit-invocation submission test.
- Update `README.md`, `CHANGELOG.md`, schema docs, fixtures, and screenshots when their described behavior changes.

## Release hygiene

- Use semantic versions in the public plugin manifest; do not publish local Codex cachebuster suffixes.
- Do not commit `__pycache__`, Playwright session data, generated previews, local marketplace config, credentials, or user-specific paths.
