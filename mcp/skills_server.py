#!/usr/bin/env python3
"""Serve this repo's Agent Skills over MCP (stdio, no dependencies).

Implements the MCP Skills extension (SEP-2640, `io.modelcontextprotocol/skills`):
  - every file in a skill is a resource at skill://<name>/<path>
  - skills/list and skills/get return entries with frontmatter, SHA-256 digests and sizes
Also exposes two tools, list_skills and get_skill, for clients that don't read
MCP resources yet.

Usage:
  python3 mcp/skills_server.py                      # serve every skill in this repo
  python3 mcp/skills_server.py --only think-well    # serve a subset
  python3 mcp/skills_server.py --exclude code-well
  python3 mcp/skills_server.py --skills-dir ~/my-skills   # add <dir>/<name>/SKILL.md skills

Without cloning:
  uvx --from git+https://github.com/thaithienvanid/skills skills-mcp

Claude Code:
  claude mcp add skills -- uvx --from git+https://github.com/thaithienvanid/skills skills-mcp
"""

import argparse
import hashlib
import json
import mimetypes
import re
import sys
from pathlib import Path

SERVER_NAME = "skills"
SERVER_VERSION = "1.0.0"
EXTENSION = "io.modelcontextprotocol/skills"
DEFAULT_PROTOCOL = "2025-06-18"
_HERE = Path(__file__).resolve().parent
# In the repo this file is mcp/skills_server.py; installed with uvx it sits next to a bundled plugins/.
REPO_ROOT = _HERE if (_HERE / "plugins").is_dir() else _HERE.parent
SKIP_PARTS = {".git", "__pycache__", ".pytest_cache", ".DS_Store"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_FILES, MAX_BYTES = 512, 16 * 1024 * 1024  # per-skill limits from SEP-2640


# ---------------------------------------------------------------- skills

def parse_frontmatter(text):
    """Return the SKILL.md YAML frontmatter as a dict (PyYAML if present, else a flat parser)."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    if not m:
        raise ValueError("SKILL.md must start with YAML frontmatter")
    block = m.group(1)
    try:
        import yaml  # optional
        data = yaml.safe_load(block) or {}
    except ImportError:
        data = {}
        for line in block.splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            key, sep, value = line.partition(":")
            if not sep or line[0].isspace():
                raise ValueError(f"unsupported frontmatter line (install PyYAML): {line!r}")
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            data[key.strip()] = value
    if not isinstance(data, dict) or not data.get("name") or not data.get("description"):
        raise ValueError("frontmatter needs name and description")
    return data


def mime_for(path):
    if path.suffix.lower() in (".md", ".markdown"):
        return "text/markdown"
    return mimetypes.guess_type(path.name)[0] or "text/plain"


class Skill:
    def __init__(self, directory):
        self.dir = directory
        text = (directory / "SKILL.md").read_text(encoding="utf-8")
        self.frontmatter = parse_frontmatter(text)
        self.name = str(self.frontmatter["name"])
        if self.name != directory.name or not NAME_RE.match(self.name):
            raise ValueError(f"skill name {self.name!r} must match its folder and be kebab-case")
        self.files = {}  # uri -> Path
        for p in sorted(directory.rglob("*")):
            if p.is_file() and not (set(p.relative_to(directory).parts) & SKIP_PARTS):
                self.files[f"skill://{self.name}/{p.relative_to(directory).as_posix()}"] = p
        sizes = [p.stat().st_size for p in self.files.values()]
        if len(sizes) > MAX_FILES or sum(sizes) > MAX_BYTES:
            raise ValueError("skill exceeds SEP-2640 limits (512 files / 16 MiB)")

    @property
    def uri(self):
        return f"skill://{self.name}/SKILL.md"

    def entry(self):
        resources = []
        for uri, p in self.files.items():
            data = p.read_bytes()
            resources.append({"uri": uri, "digest": "sha256:" + hashlib.sha256(data).hexdigest(), "size": len(data)})
        return {"uri": self.uri, "frontmatter": self.frontmatter, "resources": resources}


def discover(root, extra_dirs, only, exclude):
    candidates = list(root.glob("plugins/*/skills/*/SKILL.md")) + list(root.glob("skills/*/SKILL.md"))
    for d in extra_dirs:
        candidates += list(Path(d).expanduser().glob("*/SKILL.md"))
    skills = {}
    for md in sorted(candidates):
        try:
            s = Skill(md.parent)
        except (OSError, ValueError) as e:
            print(f"[skills-mcp] skipping {md.parent}: {e}", file=sys.stderr)
            continue
        if (only and s.name not in only) or s.name in exclude:
            continue
        if s.name in skills:
            print(f"[skills-mcp] duplicate skill {s.name!r} at {md.parent}, keeping the first", file=sys.stderr)
            continue
        skills[s.name] = s
    return skills


# ---------------------------------------------------------------- protocol

class RpcError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class Server:
    def __init__(self, skills):
        self.skills = skills

    def _skill_for_uri(self, uri):
        for s in self.skills.values():
            if uri in s.files:
                return s
        raise RpcError(-32602, f"Unknown resource: {uri}")

    def _instructions(self):
        lines = ["This server serves Agent Skills. Load one when a task matches its description:"]
        for s in self.skills.values():
            lines.append(f"- {s.name} ({s.uri}): {s.frontmatter['description']}")
        lines.append("Read a skill's SKILL.md (resource or get_skill tool) before acting on it.")
        return "\n".join(lines)

    def handle(self, method, params):
        if method == "initialize":
            return {
                "protocolVersion": params.get("protocolVersion", DEFAULT_PROTOCOL),
                "capabilities": {"resources": {}, "tools": {}, "extensions": {EXTENSION: {}}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                "instructions": self._instructions(),
            }
        if method == "ping":
            return {}
        if method == "resources/list":
            res = []
            for s in self.skills.values():
                for uri, p in s.files.items():
                    item = {"uri": uri, "name": f"{s.name}/{uri.split('/', 3)[3]}", "mimeType": mime_for(p)}
                    if uri == s.uri:
                        item.update(name=s.name, description=str(s.frontmatter["description"]))
                    res.append(item)
            return {"resources": res}
        if method == "resources/templates/list":
            return {"resourceTemplates": []}
        if method == "resources/read":
            uri = params.get("uri", "")
            p = self._skill_for_uri(uri).files[uri]
            return {"contents": [{"uri": uri, "mimeType": mime_for(p), "text": p.read_text(encoding="utf-8")}]}
        if method == "skills/list":
            return {"resultType": "complete", "skills": [s.entry() for s in self.skills.values()]}
        if method == "skills/get":
            uri = params.get("uri", "")
            for s in self.skills.values():
                if s.uri == uri:
                    return {"skill": s.entry()}
            raise RpcError(-32602, f"Unknown skill: {uri}")
        if method == "tools/list":
            return {"tools": TOOLS}
        if method == "tools/call":
            return self._call_tool(params.get("name"), params.get("arguments") or {})
        raise RpcError(-32601, f"Method not found: {method}")

    def _call_tool(self, name, args):
        if name == "list_skills":
            text = "\n".join(f"- {s.name}: {s.frontmatter['description']}" for s in self.skills.values())
            return {"content": [{"type": "text", "text": text or "No skills served."}]}
        if name == "get_skill":
            s = self.skills.get(str(args.get("name", "")))
            if not s:
                return {"isError": True, "content": [{"type": "text", "text": f"No skill named {args.get('name')!r}. Call list_skills."}]}
            rel = str(args.get("file") or "SKILL.md")
            uri = f"skill://{s.name}/{rel}"
            if uri not in s.files:
                files = ", ".join(u.split("/", 3)[3] for u in s.files)
                return {"isError": True, "content": [{"type": "text", "text": f"{rel!r} is not in {s.name}. Files: {files}"}]}
            body = s.files[uri].read_text(encoding="utf-8")
            note = f"[{uri} — relative paths in this skill resolve against skill://{s.name}/]\n\n" if rel == "SKILL.md" else ""
            return {"content": [{"type": "text", "text": note + body}]}
        raise RpcError(-32602, f"Unknown tool: {name}")


TOOLS = [
    {
        "name": "list_skills",
        "description": "List the Agent Skills this server provides, with when to use each.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "get_skill",
        "description": "Load a skill's instructions (SKILL.md) by name, or one of its supporting files. Load a skill before doing a task that matches its description.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Skill name, e.g. think-well"},
                "file": {"type": "string", "description": "Optional path inside the skill; defaults to SKILL.md"},
            },
            "required": ["name"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True},
    },
]


def serve(server, stdin=sys.stdin, stdout=sys.stdout):
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}) + "\n")
            stdout.flush()
            continue
        if "id" not in msg:  # notification
            continue
        try:
            reply = {"jsonrpc": "2.0", "id": msg["id"], "result": server.handle(msg.get("method"), msg.get("params") or {})}
        except RpcError as e:
            reply = {"jsonrpc": "2.0", "id": msg["id"], "error": {"code": e.code, "message": str(e)}}
        except Exception as e:  # keep serving after unexpected errors
            reply = {"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32603, "message": f"Internal error: {e}"}}
        stdout.write(json.dumps(reply) + "\n")
        stdout.flush()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root", default=str(REPO_ROOT), help="repo root to search (default: this repo)")
    p.add_argument("--skills-dir", action="append", default=[], help="extra folder of <name>/SKILL.md skills")
    p.add_argument("--only", default="", help="comma-separated skill names to serve")
    p.add_argument("--exclude", default="", help="comma-separated skill names to hide")
    a = p.parse_args(argv)
    split = lambda s: {x.strip() for x in s.split(",") if x.strip()}
    skills = discover(Path(a.root).expanduser(), a.skills_dir, split(a.only), split(a.exclude))
    print(f"[skills-mcp] serving {len(skills)} skill(s): {', '.join(skills) or 'none'}", file=sys.stderr)
    serve(Server(skills))


if __name__ == "__main__":
    main()
