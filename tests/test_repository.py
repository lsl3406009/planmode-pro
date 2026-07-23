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


def load_renderer():
    spec = importlib.util.spec_from_file_location("planmode_pro_renderer", RENDERER)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load renderer")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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
        self.assertEqual(manifest["version"], "0.3.0")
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

    def test_single_choice_requires_other(self) -> None:
        renderer = load_renderer()
        fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        invalid = copy.deepcopy(fixture)
        invalid["questions"][0].pop("allowOther")
        with self.assertRaisesRegex(ValueError, r"allowOther must be true for single_choice"):
            renderer.validate_gate(invalid)

    def test_template_security_and_protocol_boundary(self) -> None:
        template = TEMPLATE.read_text(encoding="utf-8")
        self.assertEqual(template.count("__PLANMODE_GATE_DATA__"), 1)
        self.assertIn('kind: "planmode_pro_submission"', template)
        self.assertNotIn("planmode_pro_visual_submission", template)
        self.assertIn("window.openai.sendFollowUpMessage", template)
        self.assertEqual(template.count("refreshCompletionControls(question);"), 2)
        self.assertIn("请继续当前任务中的同一 PlanMode Pro 决策流程", template)
        self.assertNotIn("请继续当前 Plan Mode", template)
        for token in ("fetch(", "XMLHttpRequest", "new WebSocket", "localStorage", "sessionStorage", "ui/update-model-context"):
            self.assertNotIn(token, template)

    def test_mode_independent_trigger_is_explicit(self) -> None:
        instructions = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("regardless of the current collaboration mode", instructions)
        self.assertIn("Invoke automatically only when unresolved choices can materially change", instructions)
        self.assertIn("Do not auto-trigger for fact lookup", instructions)
        self.assertNotIn("current collaboration mode is explicitly Plan", instructions)
        self.assertNotIn("PlanMode Pro 仅可在 Plan Mode 中使用", instructions)
        self.assertIn("planmode_pro_visual_submission", instructions)


if __name__ == "__main__":
    unittest.main()
