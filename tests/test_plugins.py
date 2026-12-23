"""Validate plugin manifests across supported harnesses (Claude Code, Antigravity, skills.sh).

Run: python3 -m unittest discover -s tests
"""

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))
from skills_server import parse_frontmatter  # noqa: E402

PLUGINS_DIR = ROOT / "plugins"
AGY_SCHEMA = "https://antigravity.google/schemas/v1/plugin.json"


def plugin_dirs():
    return sorted(p for p in PLUGINS_DIR.iterdir() if p.is_dir() and not p.name.startswith("."))


class PluginManifestTest(unittest.TestCase):
    def test_plugins_have_claude_and_antigravity_manifests(self):
        dirs = plugin_dirs()
        self.assertTrue(dirs, "expected at least one plugin under plugins/")
        marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        mp_names = {p["name"] for p in marketplace["plugins"]}
        skills_sh = set(json.loads((ROOT / "skills.sh.json").read_text(encoding="utf-8"))["paths"])

        for d in dirs:
            with self.subTest(plugin=d.name):
                claude_path = d / ".claude-plugin" / "plugin.json"
                agy_path = d / ".antigravity-plugin" / "plugin.json"
                skill_md = d / "skills" / d.name / "SKILL.md"

                self.assertTrue(claude_path.is_file(), f"missing {claude_path}")
                self.assertTrue(agy_path.is_file(), f"missing {agy_path}")
                self.assertTrue(skill_md.is_file(), f"missing {skill_md}")

                fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
                self.assertEqual(fm["name"], d.name)
                self.assertTrue(fm["description"])

                claude_manifest = json.loads(claude_path.read_text(encoding="utf-8"))
                agy_manifest = json.loads(agy_path.read_text(encoding="utf-8"))

                self.assertEqual(claude_manifest["name"], d.name)
                self.assertEqual(agy_manifest["name"], d.name)
                self.assertEqual(agy_manifest.get("$schema"), AGY_SCHEMA)
                self.assertTrue(agy_manifest.get("displayName"))
                self.assertTrue(agy_manifest.get("version"))
                self.assertTrue(agy_manifest.get("description"))

                self.assertIn(d.name, mp_names)
                self.assertIn(f"./plugins/{d.name}/skills", skills_sh)

        dir_names = {d.name for d in dirs}
        self.assertEqual(mp_names, dir_names, "marketplace.json plugins must match plugins/ folders")
        self.assertEqual(skills_sh, {f"./plugins/{n}/skills" for n in dir_names}, "skills.sh.json must match plugins/ folders")

    def test_plugins_have_readme_and_eval_suites(self):
        sys.path.insert(0, str(ROOT / "tools"))
        from run_agy_eval import load_cases  # noqa: E402

        for d in plugin_dirs():
            with self.subTest(plugin=d.name):
                self.assertTrue((d / "README.md").is_file(), f"missing README.md in {d}")
                trig = d / "evals" / "trigger-eval.json"
                self.assertTrue(trig.is_file(), f"missing {trig}")
                items = json.loads(trig.read_text(encoding="utf-8"))
                self.assertGreaterEqual(len(items), 10)
                self.assertTrue(any(x.get("should_trigger") for x in items))
                self.assertTrue(any(not x.get("should_trigger") for x in items))

                cases = load_cases(d)
                self.assertGreaterEqual(len(cases), 3, f"expected eval cases in {d}")
                for c in cases:
                    self.assertTrue(c["prompt"], f"empty prompt in {d.name}/{c['id']}")
                    self.assertTrue(c["expected"], f"empty expected_outcome in {d.name}/{c['id']}")
                    self.assertGreaterEqual(len(c["assertions"]), 1, f"missing graders in {d.name}/{c['id']}")

    def test_agy_cli_strict_validation(self):
        if not shutil.which("agy"):
            self.skipTest("agy CLI not installed")
        for d in plugin_dirs():
            with self.subTest(plugin=d.name):
                res = subprocess.run(
                    ["agy", "plugin", "validate", "--strict", "--json", str(d)],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(res.returncode, 0, f"agy plugin validate failed:\n{res.stdout}\n{res.stderr}")
                report = json.loads(res.stdout)
                self.assertEqual(report["name"], d.name)
                self.assertEqual(report["manifest"], ".antigravity-plugin/plugin.json")
                self.assertGreaterEqual(report["components"]["skills"], 1)


if __name__ == "__main__":
    unittest.main()
