"""Tests for the eval runners' grading and diff capture. A stub `agy` stands in for the real CLI.

Run: python3 -m unittest discover -s tests
"""

import argparse
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import grading  # noqa: E402
import run_agy_eval  # noqa: E402

# Edits and commits app.py like an agent would, and answers in agy's output formats.
STUB_AGY = '''#!{python}
import json, os, subprocess, sys
from pathlib import Path
prompt = sys.argv[sys.argv.index("-p") + 1]
if "stream-json" not in sys.argv:
    if "Attempt A" in prompt:
        print(json.dumps({{"winner": "tie", "reason": "same"}}))
    else:
        print(json.dumps({{"results": [{{"n": 1, "passed": "x = 2" in prompt}}]}}))
    sys.exit()
Path("app.py").write_text("x = 2\\n")
subprocess.run(["git", "add", "-A"], check=True)
subprocess.run(["git", "commit", "-qm", "agent"], check=True)
print(json.dumps({{"event": "init", "cwd": os.getcwd()}}))
if Path(".agents/plugins/code-well").is_dir() or os.environ.get("STUB_LEAK"):
    print(json.dumps({{"event": "step_update", "path": "/x/skills/code-well/SKILL.md"}}))
print(json.dumps({{"event": "result", "status": "SUCCESS", "response": "done"}}))
'''


def reply(*results):
    return json.dumps({"results": list(results)})


class GradingTest(unittest.TestCase):
    def test_results_are_matched_by_number(self):
        checks = grading.match_results(["a", "b"], reply({"n": 2, "passed": True}, {"n": 1, "passed": False}))
        self.assertEqual([(c["text"], c["passed"]) for c in checks], [("a", False), ("b", True)])

    def test_malformed_replies_are_rejected(self):
        ok = {"n": 1, "passed": True}
        for name, text in {
            "missing": reply(ok),
            "duplicate": reply(ok, ok),
            "string verdict": reply(ok, {"n": 2, "passed": "false"}),
            "no number": reply(ok, {"passed": True}),
            "not a list": '{"results": null}',
            "no json": "All good!",
        }.items():
            with self.subTest(name), self.assertRaises(ValueError):
                grading.match_results(["a", "b"], text)
        with self.assertRaises(ValueError):
            grading.parse_verdict('{"winner": "skill"}')

    def test_malformed_reply_is_asked_again(self):
        replies = iter(["nope", reply({"n": 1, "passed": True})])
        checks = grading.ask_until_valid(lambda: next(replies), lambda out: grading.match_results(["a"], out))
        self.assertTrue(checks[0]["passed"])
        with self.assertRaises(ValueError):
            grading.ask_until_valid(lambda: "nope", grading.parse_verdict)


class CaptureTest(unittest.TestCase):
    def test_unstaged_staged_and_committed_edits_are_all_captured(self):
        def git(*args):
            return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                                  cwd=ws, check=True, capture_output=True, text=True).stdout.strip()

        for mode in ("unstaged", "staged", "committed"):
            with self.subTest(mode), tempfile.TemporaryDirectory() as tmp:
                ws = Path(tmp)
                git("init", "-q")
                (ws / "app.py").write_text("x = 1\n")
                git("add", "-A")
                git("commit", "-qm", "init")
                base = git("rev-parse", "HEAD")
                (ws / ".agents").mkdir()
                (ws / ".agents" / "SKILL.md").write_text("secret arm marker\n")
                (ws / "app.py").write_text("x = 2\n")
                (ws / "new.py").write_text("y = 3\n")
                if mode != "unstaged":
                    git("add", "-A")
                if mode == "committed":
                    git("commit", "-qm", "agent")
                changes = run_agy_eval.capture_workspace_changes(ws, base)
                self.assertIn("+x = 2", changes)
                self.assertIn("y = 3", changes)
                self.assertNotIn("secret arm marker", changes, "the grader must stay blind to the arm")


class AgyRunnerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        agy = self.tmp / "bin" / "agy"
        agy.parent.mkdir()
        agy.write_text(STUB_AGY.format(python=sys.executable))
        agy.chmod(agy.stat().st_mode | stat.S_IXUSR)
        env = mock.patch.dict(os.environ, {"PATH": f"{agy.parent}{os.pathsep}{os.environ['PATH']}"})
        env.start()
        self.addCleanup(env.stop)
        (self.tmp / "case" / "files").mkdir(parents=True)
        (self.tmp / "case" / "files" / "app.py").write_text("x = 1\n")
        self.case = {"id": "demo", "dir": self.tmp / "case", "prompt": "fix it", "has_files": True,
                     "expected": "x is 2", "assertions": ["x is 2"]}
        self.args = argparse.Namespace(seed=0, model="m", grader="g", timeout=30)

    def test_row_grades_committed_edits_and_records_loaded_skills(self):
        row = run_agy_eval.eval_case(ROOT / "plugins" / "code-well", self.case, 0, self.args)
        self.assertEqual((row["skill"]["passed"], row["base"]["passed"]), (1, 1))
        self.assertEqual((row["skill"]["skills"], row["base"]["skills"]), (["code-well"], []))
        self.assertEqual(row["skill"]["answer"], "done")

    def test_base_arm_that_loads_a_repo_skill_is_an_error(self):
        with mock.patch.dict(os.environ, {"STUB_LEAK": "1"}), self.assertRaisesRegex(RuntimeError, "base arm loaded code-well"):
            run_agy_eval.run_arm(ROOT / "plugins" / "code-well", self.case, False, "m", 30)

    def test_unusable_transcripts_are_errors(self):
        for stream in ("", '{"event": "init"}', '{"event": "result", "status": "ERROR", "error": "boom"}',
                       '{"event": "result", "status": "SUCCESS", "response": ""}'):
            with self.subTest(stream), self.assertRaises(RuntimeError):
                run_agy_eval.final_response(stream)


if __name__ == "__main__":
    unittest.main()
