"""End-to-end tests for the skills MCP servers: run each over stdio like an MCP client would.

The same checks run against mcp/skills_server.py (Python, used by uvx) and
mcp/skills-server.mjs (Node, used by npx and bunx); a runtime that isn't
installed is skipped.

Run: python3 -m unittest discover -s tests
"""

import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MCP_DIR = Path(__file__).resolve().parent.parent / "mcp"
RUNTIMES = {
    "python": [sys.executable, str(MCP_DIR / "skills_server.py")],
    "node": ["node", str(MCP_DIR / "skills-server.mjs")],
    "bun": ["bun", str(MCP_DIR / "skills-server.mjs")],
}


def make_repo(tmp):
    skill = Path(tmp) / "plugins" / "demo" / "skills" / "demo-skill"
    (skill / "references").mkdir(parents=True)
    (skill / "SKILL.md").write_text('---\nname: demo-skill\ndescription: "Use for demos: testing the server."\n---\n\nSee references/guide.md.\n')
    (skill / "references" / "guide.md").write_text("# Guide\n")
    bad = Path(tmp) / "skills" / "Wrong_Name"
    bad.mkdir(parents=True)
    (bad / "SKILL.md").write_text("---\nname: other\ndescription: mismatched\n---\n")
    not_utf8 = Path(tmp) / "skills" / "latin"
    not_utf8.mkdir()
    (not_utf8 / "SKILL.md").write_bytes(b"---\nname: latin\ndescription: caf\xe9\n---\n")
    return skill


class Client:
    def __init__(self, cmd, *args):
        self.p = subprocess.Popen([*cmd, *args], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.n = 0

    def call(self, method, params=None):
        self.n += 1
        return self.send({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params or {}})

    def send(self, msg):
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())

    def notify(self, method):
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method}) + "\n")
        self.p.stdin.flush()

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=5)
        self.p.stdout.close()
        self.p.stderr.close()


class Base(unittest.TestCase):
    runtime = None

    @classmethod
    def setUpClass(cls):
        if cls.runtime is None:
            raise unittest.SkipTest("base class")
        if not shutil.which(RUNTIMES[cls.runtime][0]):
            raise unittest.SkipTest(f"{cls.runtime} not installed")
        cls.cmd = RUNTIMES[cls.runtime]


class ServerChecks:
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.skill = make_repo(self.tmp.name)
        self.c = Client(self.cmd, "--root", self.tmp.name)
        init = self.c.call("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
        self.init = init["result"]
        self.c.notify("notifications/initialized")

    def tearDown(self):
        self.c.close()
        self.tmp.cleanup()

    def test_initialize_declares_extension_and_resources(self):
        caps = self.init["capabilities"]
        self.assertIn("io.modelcontextprotocol/skills", caps["extensions"])
        self.assertIn("resources", caps)
        self.assertIn("skill://demo-skill/SKILL.md", self.init["instructions"])

    def test_skills_list_has_digests_and_skips_invalid(self):
        skills = self.c.call("skills/list")["result"]["skills"]
        self.assertEqual([s["uri"] for s in skills], ["skill://demo-skill/SKILL.md"])
        entry = skills[0]
        self.assertEqual(entry["frontmatter"]["description"], "Use for demos: testing the server.")
        by_uri = {r["uri"]: r for r in entry["resources"]}
        self.assertEqual(set(by_uri), {"skill://demo-skill/SKILL.md", "skill://demo-skill/references/guide.md"})
        raw = (self.skill / "SKILL.md").read_bytes()
        self.assertEqual(by_uri["skill://demo-skill/SKILL.md"]["digest"], "sha256:" + hashlib.sha256(raw).hexdigest())
        self.assertEqual(by_uri["skill://demo-skill/SKILL.md"]["size"], len(raw))

    def test_skills_get_and_unknown(self):
        ok = self.c.call("skills/get", {"uri": "skill://demo-skill/SKILL.md"})
        self.assertEqual(ok["result"]["skill"]["frontmatter"]["name"], "demo-skill")
        bad = self.c.call("skills/get", {"uri": "skill://nope/SKILL.md"})
        self.assertEqual(bad["error"]["code"], -32602)

    def test_resources_read_matches_file(self):
        res = self.c.call("resources/read", {"uri": "skill://demo-skill/references/guide.md"})["result"]
        self.assertEqual(res["contents"][0]["text"], "# Guide\n")
        self.assertEqual(res["contents"][0]["mimeType"], "text/markdown")
        self.assertEqual(self.c.call("resources/read", {"uri": "skill://demo-skill/../x"})["error"]["code"], -32602)

    def test_tools_fallback(self):
        names = [t["name"] for t in self.c.call("tools/list")["result"]["tools"]]
        self.assertEqual(names, ["list_skills", "get_skill"])
        listed = self.c.call("tools/call", {"name": "list_skills", "arguments": {}})["result"]
        self.assertIn("demo-skill", listed["content"][0]["text"])
        got = self.c.call("tools/call", {"name": "get_skill", "arguments": {"name": "demo-skill"}})["result"]
        self.assertIn("See references/guide.md.", got["content"][0]["text"])
        sub = self.c.call("tools/call", {"name": "get_skill", "arguments": {"name": "demo-skill", "file": "references/guide.md"}})["result"]
        self.assertEqual(sub["content"][0]["text"], "# Guide\n")
        missing = self.c.call("tools/call", {"name": "get_skill", "arguments": {"name": "zzz"}})["result"]
        self.assertTrue(missing["isError"])

    def test_unknown_method(self):
        self.assertEqual(self.c.call("bogus/method")["error"]["code"], -32601)


    def test_unsupported_protocol_version_is_not_echoed(self):
        self.assertEqual(self.init["protocolVersion"], "2025-06-18")
        for version in ("1999-01-01", None, 5):
            got = self.c.call("initialize", {"protocolVersion": version})["result"]["protocolVersion"]
            self.assertEqual(got, "2025-11-25")

    def test_bad_messages_get_errors_and_do_not_stop_the_server(self):
        for msg in (5, None, "x", []):
            self.assertEqual(self.c.send(msg)["error"]["code"], -32600)
        self.assertEqual(self.c.send({"jsonrpc": "2.0", "id": 9})["error"]["code"], -32600)
        self.assertEqual(self.c.send({"jsonrpc": "2.0", "id": 9, "method": "ping", "params": [1]})["error"]["code"], -32602)
        batch = self.c.send([{"jsonrpc": "2.0", "id": 1, "method": "ping"}, {"jsonrpc": "2.0", "method": "x"}, 5])
        self.assertEqual([m["id"] for m in batch], [1, None])
        self.assertEqual(self.c.call("ping")["result"], {})

    def test_file_contents_match_their_digests(self):
        """Binary files, CRLF line endings and a BOM must all survive a read."""
        with tempfile.TemporaryDirectory() as tmp:
            skill = make_repo(tmp)
            files = {"a.png": b"\x89PNG\xff\x00", "crlf.txt": b"a\r\nb\r\n", "bom.txt": b"\xef\xbb\xbfhi", "blob": b"\xff"}
            for name, data in files.items():
                (skill / name).write_bytes(data)
            c = Client(self.cmd, "--root", tmp)
            self.addCleanup(c.close)
            digests = {r["uri"]: r["digest"] for r in c.call("skills/list")["result"]["skills"][0]["resources"]}
            types = {}
            for name in files:
                uri = f"skill://demo-skill/{name}"
                item = c.call("resources/read", {"uri": uri})["result"]["contents"][0]
                data = base64.b64decode(item["blob"]) if "blob" in item else item["text"].encode()
                self.assertEqual("sha256:" + hashlib.sha256(data).hexdigest(), digests[uri], name)
                types[name] = item["mimeType"]
            self.assertEqual(types, {"a.png": "image/png", "crlf.txt": "text/plain", "bom.txt": "text/plain",
                                     "blob": "application/octet-stream"})
            tool = c.call("tools/call", {"name": "get_skill", "arguments": {"name": "demo-skill", "file": "a.png"}})["result"]
            self.assertTrue(tool["isError"])

    def test_symlinked_skill_folders_are_served_but_symlinked_files_are_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = make_repo(tmp)
            secret = Path(tmp) / "secret.txt"
            secret.write_text("secret")
            os.symlink(secret, skill / "link.txt")
            linked = Path(tmp) / "linked"
            linked.mkdir()
            os.symlink(skill, linked / "demo-skill")
            c = Client(self.cmd, "--root", str(linked), "--skills-dir", str(linked))
            self.addCleanup(c.close)
            uris = {r["uri"] for r in c.call("resources/list")["result"]["resources"]}
            self.assertEqual(uris, {"skill://demo-skill/SKILL.md", "skill://demo-skill/references/guide.md"})

    def test_only_with_unknown_skill_fails(self):
        res = subprocess.run([*self.cmd, "--root", self.tmp.name, "--only", "demo-skil"],
                             stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        self.assertEqual(res.returncode, 2)
        self.assertIn("no skill named demo-skil (available: demo-skill)", res.stderr)

    def test_exclude_hides_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_repo(tmp)
            c = Client(self.cmd, "--root", tmp, "--exclude", "demo-skill")
            c.call("initialize", {"protocolVersion": "2025-06-18"})
            self.assertEqual(c.call("skills/list")["result"]["skills"], [])
            c.close()


class PythonServerTest(ServerChecks, Base):
    runtime = "python"


class NodeServerTest(ServerChecks, Base):
    runtime = "node"


class BunServerTest(ServerChecks, Base):
    runtime = "bun"


FLAT = """name: {name}
description: 'it''s "fine"'  
license: MIT # comment
disable-model-invocation: true
count: 010
ratio: 1.5
yes-word: yes
date: 2026-01-02
time: 12:30
empty:
url: https://example.com/#a
"""
FLAT_VALUES = {"description": 'it\'s "fine"', "license": "MIT", "disable-model-invocation": True, "count": 10, "ratio": 1.5,
               "yes-word": "yes", "date": "2026-01-02", "time": "12:30", "empty": None, "url": "https://example.com/#a"}
NESTED = """name: {name}
description: >
  Folded
  text.
metadata:
  version: 1
  tags: [a, b]
"""
NESTED_VALUES = {"description": "Folded text.\n", "metadata": {"version": 1, "tags": ["a", "b"]}}


class FrontmatterTest(unittest.TestCase):
    """SEP-2640: the served frontmatter must be identical in content to the file's."""

    def serve(self, cmd):
        with tempfile.TemporaryDirectory() as tmp:
            for name, block in {"flat": FLAT, "nested": NESTED, "broken": "name: {name}\ndescription: a: b\n"}.items():
                (Path(tmp) / name).mkdir()
                (Path(tmp) / name / "SKILL.md").write_bytes(f"---\n{block.format(name=name)}---\nhi\n".replace("\n", "\r\n").encode())
            c = Client(cmd, "--root", tmp, "--skills-dir", tmp)
            skills = c.call("skills/list")["result"]["skills"]
            c.close()
        return {s["frontmatter"].pop("name"): s["frontmatter"] for s in skills}

    def test_with_yaml_parser(self):
        try:
            import yaml  # noqa: F401
            have = ["python"]
        except ImportError:
            have = []
        if shutil.which("node") and (MCP_DIR.parent / "node_modules" / "yaml").is_dir():
            have.append("node")
        if not have:
            self.skipTest("no YAML parser installed")
        for rt in have:
            with self.subTest(rt):
                self.assertEqual(self.serve(RUNTIMES[rt]), {"flat": FLAT_VALUES, "nested": NESTED_VALUES})

    def test_without_yaml_parser(self):
        """Flat frontmatter parses the same; anything else is skipped, never served wrong."""
        with tempfile.TemporaryDirectory() as tmp:
            cmds = {"python": [sys.executable, "-S", str(MCP_DIR / "skills_server.py")]}
            if shutil.which("node"):
                cmds["node"] = ["node", shutil.copy(MCP_DIR / "skills-server.mjs", tmp)]
            for rt, cmd in cmds.items():
                with self.subTest(rt):
                    self.assertEqual(self.serve(cmd), {"flat": FLAT_VALUES})


class SameOutputTest(unittest.TestCase):
    """Both implementations must answer skills/list identically."""

    def test_python_and_node_agree(self):
        if not shutil.which("node"):
            self.skipTest("node not installed")
        with tempfile.TemporaryDirectory() as tmp:
            make_repo(tmp)
            out = []
            for rt in ("python", "node"):
                c = Client(RUNTIMES[rt], "--root", tmp)
                c.call("initialize", {"protocolVersion": "2025-06-18"})
                out.append((c.call("skills/list")["result"], c.call("resources/list")["result"], c.call("tools/list")["result"]))
                c.close()
            self.assertEqual(out[0], out[1])

    def test_real_repo_python_and_node_agree(self):
        if not shutil.which("node"):
            self.skipTest("node not installed")
        repo_root = MCP_DIR.parent
        expected = sorted(p.name for p in (repo_root / "plugins").iterdir() if p.is_dir() and not p.name.startswith("."))
        out = []
        for rt in ("python", "node"):
            c = Client(RUNTIMES[rt], "--root", str(repo_root))
            c.call("initialize", {"protocolVersion": "2025-06-18"})
            listed = c.call("skills/list")["result"]
            names = [s["frontmatter"]["name"] for s in listed["skills"]]
            self.assertEqual(names, expected)
            out.append((listed, c.call("resources/list")["result"], c.call("tools/list")["result"]))
            c.close()
        self.assertEqual(out[0], out[1])


if __name__ == "__main__":
    unittest.main()
