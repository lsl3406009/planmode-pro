from __future__ import annotations

import importlib.util
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "planmode-pro"
SKILL = PLUGIN / "skills" / "planmode-pro"
RENDERER = SKILL / "scripts" / "render_plan_gate.py"
FIXTURE = SKILL / "assets" / "six-type-fixture.json"
TEMPLATE = SKILL / "assets" / "plan-gate-template.html"
SCHEMA = SKILL / "references" / "schema.md"


def load_renderer():
    spec = importlib.util.spec_from_file_location("planmode_pro_renderer", RENDERER)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load renderer")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def as_legacy_schema_2_0(fixture: dict) -> dict:
    legacy = copy.deepcopy(fixture)
    legacy["schemaVersion"] = "2.0.0"
    for question in legacy["questions"]:
        question.pop("advice", None)
        question.pop("otherRationale", None)
        question.pop("otherTradeoffs", None)
        for collection in ("options", "items", "rows", "columns", "values"):
            for item in question.get(collection, []):
                item.pop("rationale", None)
                item.pop("tradeoffs", None)
    return legacy


class RepositoryTests(unittest.TestCase):
    def test_release_community_files_exist(self) -> None:
        required = (
            "README.md",
            "LICENSE",
            "CHANGELOG.md",
            "CONTRIBUTING.md",
            "SECURITY.md",
            "CODE_OF_CONDUCT.md",
            ".github/workflows/validate.yml",
            ".github/pull_request_template.md",
            "docs/assets/planmode-pro-demo.png",
        )
        self.assertEqual([path for path in required if not (ROOT / path).is_file()], [])

    def test_marketplace_and_plugin_identity(self) -> None:
        marketplace = json.loads((ROOT / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(marketplace["name"], "planmode-pro")
        self.assertEqual(len(marketplace["plugins"]), 1)
        entry = marketplace["plugins"][0]
        self.assertEqual(entry["name"], "planmode-pro")
        self.assertEqual(entry["source"]["path"], "./plugins/planmode-pro")
        self.assertEqual(entry["policy"]["authentication"], "ON_USE")

        manifest = json.loads((PLUGIN / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "planmode-pro")
        self.assertEqual(manifest["version"], "0.5.0")
        self.assertEqual(manifest["interface"]["displayName"], "PlanMode Pro")
        self.assertNotIn("+codex.", manifest["version"])
        self.assertNotIn("mcpServers", manifest)
        self.assertNotIn("apps", manifest)

    def test_forbidden_runtime_artifacts_are_absent(self) -> None:
        forbidden_names = {
            ".mcp.json",
            ".app.json",
            "src-tauri",
            "context-bridge-poc.html",
            "render_context_bridge_poc.py",
        }
        found = [path for path in PLUGIN.rglob("*") if path.name in forbidden_names]
        self.assertEqual(found, [])

    def test_fixture_and_renderer(self) -> None:
        renderer = load_renderer()
        fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        renderer.validate_gate(fixture)

        with tempfile.TemporaryDirectory() as output_dir:
            subprocess.run(
                [
                    sys.executable,
                    str(RENDERER),
                    "--input",
                    str(FIXTURE),
                    "--output-dir",
                    output_dir,
                    "--name",
                    "planmode-pro-six-type-demo",
                ],
                check=True,
                env={**dict(__import__("os").environ), "PYTHONDONTWRITEBYTECODE": "1"},
            )
            output = Path(output_dir) / "planmode-pro-six-type-demo.html"
            self.assertTrue(output.is_file())
            self.assertIn('kind: "planmode_pro_submission"', output.read_text(encoding="utf-8"))

    def test_correlation_metadata_is_optional_and_round_is_rejected(self) -> None:
        renderer = load_renderer()
        fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        minimal = copy.deepcopy(fixture)
        minimal.pop("flowId")
        minimal.pop("sequence")
        renderer.validate_gate(minimal)

        invalid = copy.deepcopy(fixture)
        invalid["round"] = 2
        with self.assertRaisesRegex(ValueError, r"round is not supported"):
            renderer.validate_gate(invalid)

    def test_advice_explanations_and_legacy_schema(self) -> None:
        renderer = load_renderer()
        fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        without_other = copy.deepcopy(fixture)
        without_other["questions"][0].pop("allowOther")
        without_other["questions"][0].pop("otherDescription")
        without_other["questions"][0].pop("otherRationale")
        without_other["questions"][0].pop("otherTradeoffs")
        renderer.validate_gate(without_other)

        missing_rationale = copy.deepcopy(fixture)
        missing_rationale["questions"][0]["options"][0].pop("rationale")
        with self.assertRaisesRegex(ValueError, r"rationale must be a non-empty string"):
            renderer.validate_gate(missing_rationale)

        invalid_recommendation = copy.deepcopy(fixture)
        invalid_recommendation["questions"][0]["advice"]["recommendation"]["optionId"] = "missing"
        with self.assertRaisesRegex(ValueError, r"must reference an available option"):
            renderer.validate_gate(invalid_recommendation)

        no_recommendation = copy.deepcopy(fixture)
        no_recommendation["questions"][0]["advice"]["recommendation"] = None
        renderer.validate_gate(no_recommendation)

        renderer.validate_gate(as_legacy_schema_2_0(fixture))

        legacy_with_advice = as_legacy_schema_2_0(fixture)
        legacy_with_advice["questions"][0]["advice"] = fixture["questions"][0]["advice"]
        with self.assertRaisesRegex(ValueError, r"advice requires schemaVersion 2.1.0"):
            renderer.validate_gate(legacy_with_advice)

    def test_optional_question_flag_is_boolean(self) -> None:
        renderer = load_renderer()
        fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        invalid = copy.deepcopy(fixture)
        invalid["questions"][0]["required"] = "false"
        with self.assertRaisesRegex(ValueError, r"required must be a boolean"):
            renderer.validate_gate(invalid)

    def test_template_security_and_protocol_boundary(self) -> None:
        template = TEMPLATE.read_text(encoding="utf-8")
        self.assertEqual(template.count("__PLANMODE_GATE_DATA__"), 1)
        self.assertIn('kind: "planmode_pro_submission"', template)
        self.assertNotIn("planmode_pro_visual_submission", template)
        self.assertIn("window.openai.sendFollowUpMessage", template)
        self.assertIn("copyTextToClipboard", template)
        self.assertIn("navigator.clipboard.writeText", template)
        self.assertIn('document.execCommand("copy")', template)
        self.assertIn('data-action="edit-result"', template)
        self.assertIn('data-action="redeliver"', template)
        self.assertIn('data-action="collapse-result"', template)
        self.assertIn("state.lastSubmission", template)
        self.assertNotIn("state.submitted", template)
        self.assertEqual(template.count("refreshCompletionControls(question);"), 2)
        self.assertIn("PlanMode Pro 结构化提交", template)
        self.assertNotIn("自动生成下一轮", template)
        self.assertNotIn("gate.round", template)
        self.assertNotIn("pmv-recommended", template)
        self.assertIn("pmv-advice", template)
        self.assertIn("不会替你预选", template)
        self.assertIn("为何纳入", template)
        self.assertIn("收益与代价", template)
        initialization = template[template.index("const state ="):template.index("function escapeHtml")]
        submission_builder = template[template.index("function buildSubmission"):template.index("function renderSummary")]
        self.assertNotIn("advice", initialization)
        self.assertNotIn("advice", submission_builder)
        self.assertNotIn("recommendation", submission_builder)
        self.assertIn("skippedQuestionIds", template)
        self.assertIn("incompleteIndex", template)
        for token in ("fetch(", "XMLHttpRequest", "new WebSocket", "localStorage", "sessionStorage", "ui/update-model-context"):
            self.assertNotIn(token, template)

    def test_explicit_start_and_bounded_session_continuation(self) -> None:
        instructions = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        agent_metadata = (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
        schema = SCHEMA.read_text(encoding="utf-8")
        self.assertIn("Start only when the user or current task explicitly requests", instructions)
        self.assertIn("same bounded session is still active", instructions)
        self.assertIn("Render at most one card per assistant turn", instructions)
        self.assertIn("caller still owns decision timing", instructions)
        self.assertIn("without discarding its in-message state", instructions)
        self.assertIn("再次复制", instructions)
        self.assertIn("recoverable result strip", schema)
        self.assertIn("recommendation: null", instructions)
        self.assertNotIn("freezes after", schema)
        self.assertIn("allow_implicit_invocation: true", agent_metadata)
        self.assertNotIn("Do not render another card unless", instructions)
        self.assertIn("planmode_pro_visual_submission", instructions)


if __name__ == "__main__":
    unittest.main()
