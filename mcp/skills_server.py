#!/usr/bin/env python3
"""Serve this repo's Agent Skills over MCP (stdio).

Implements the MCP Skills extension (SEP-2640, `io.modelcontextprotocol/skills`):
  - every file in a skill is a resource at skill://<name>/<path>
  - skills/list and skills/get return entries with frontmatter, SHA-256 digests and sizes
Also exposes two tools, list_skills and get_skill, for clients that don't read
MCP resources yet.

PyYAML parses the frontmatter (uvx installs it). Without it, e.g. in a bare clone,
only flat `key: value` frontmatter is supported and other skills are skipped.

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
import base64
import hashlib
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

SERVER_NAME = "skills"
SERVER_VERSION = "1.0.0"
EXTENSION = "io.modelcontextprotocol/skills"
PROTOCOLS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]  # newest first
_HERE = Path(__file__).resolve().parent
# In the repo this file is mcp/skills_server.py; installed with uvx it sits next to a bundled plugins/.
REPO_ROOT = _HERE if (_HERE / "plugins").is_dir() else _HERE.parent
SKIP_PARTS = {".git", "__pycache__", ".pytest_cache", ".DS_Store", "node_modules"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_FILES, MAX_BYTES = 512, 16 * 1024 * 1024  # per-skill limits from SEP-2640


# ---------------------------------------------------------------- skills

# YAML 1.2 core scalars. PyYAML defaults to 1.1 (dates, yes/no, octal), which would make the
# served frontmatter differ from the file and from the Node server.
NULL_RE = re.compile(r"^(?:~|null|Null|NULL|)$")
BOOL_RE = re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$")
INT_RE = re.compile(r"^[-+]?[0-9]+$")
FLOAT_RE = re.compile(r"^[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?$")

if yaml:
    class CoreLoader(yaml.SafeLoader):
        yaml_implicit_resolvers = {}

    for _tag, _re in (("null", NULL_RE), ("bool", BOOL_RE), ("int", INT_RE), ("float", FLOAT_RE)):
        CoreLoader.add_implicit_resolver(f"tag:yaml.org,2002:{_tag}", _re, None)
    CoreLoader.add_constructor("tag:yaml.org,2002:int", lambda loader, node: int(node.value))


def parse_scalar(value):
    """Parse a one-line YAML scalar; raise ValueError for anything that needs a real YAML parser."""
    unsupported = ValueError(f"unsupported frontmatter value (install PyYAML): {value!r}")
    if value[:1] == '"':
        try:
            parsed = json.loads(value)
        except ValueError:
            raise unsupported from None
        return parsed
    if value[:1] == "'":
        if not re.fullmatch(r"'(?:[^']|'')*'", value):
            raise unsupported
        return value[1:-1].replace("''", "'")
    value = re.split(r"(?:^|\s)#", value, maxsplit=1)[0].strip()
    if re.match(r"[\[\]{},&*!|>%@`]|[-?:](?:\s|$)", value) or re.search(r":(?:\s|$)", value):
        raise unsupported
    if NULL_RE.match(value):
        return None
    if BOOL_RE.match(value):
        return value.lower() == "true"
    if INT_RE.match(value):
        return int(value)
    if FLOAT_RE.match(value):
        return float(value)
    return value


def parse_frontmatter(text):
    """Return the SKILL.md YAML frontmatter as a dict (PyYAML if present, else a flat parser)."""
    text = text.replace("\r\n", "\n")
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    if not m:
        raise ValueError("SKILL.md must start with YAML frontmatter")
    block = m.group(1)
    if yaml:
        try:
            data = yaml.load(block, CoreLoader)
        except yaml.YAMLError as e:
            raise ValueError(f"invalid YAML frontmatter: {' '.join(str(e).split())}") from None
    else:
        data = {}
        for line in block.splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            key, sep, value = line.partition(":")
            if not sep or line[0].isspace():
                raise ValueError(f"unsupported frontmatter line (install PyYAML): {line!r}")
            data[key.strip()] = parse_scalar(value.strip())
    if not isinstance(data, dict) or not data.get("name") or not data.get("description"):
        raise ValueError("frontmatter needs name and description")
    return data


MIME_TYPES = {
    ".md": "text/markdown", ".markdown": "text/markdown", ".json": "application/json", ".py": "text/x-python",
    ".js": "text/javascript", ".sh": "text/x-sh", ".yaml": "application/yaml", ".yml": "application/yaml",
    ".html": "text/html", ".css": "text/css", ".csv": "text/csv", ".svg": "image/svg+xml", ".png": "image/png",
    ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp",
    ".pdf": "application/pdf", ".zip": "application/zip",
}


def decode(data):
    """Exact UTF-8 text of a file (no newline translation, so digests match), or None if binary."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def mime_for(path):
    known = MIME_TYPES.get(path.suffix.lower())
    return known or ("application/octet-stream" if decode(path.read_bytes()) is None else "text/plain")


class Skill:
    def __init__(self, directory):
        self.dir = directory
        text = (directory / "SKILL.md").read_text(encoding="utf-8")
        self.frontmatter = parse_frontmatter(text)
        self.name = str(self.frontmatter["name"])
        if self.name != directory.name or not NAME_RE.match(self.name):
            raise ValueError(f"skill name {self.name!r} must match its folder and be kebab-case")
        self.files = {}  # uri -> Path
        # Symlinked files are not served: they could expose files outside the skill.
        for p in sorted(directory.rglob("*"), key=lambda p: p.relative_to(directory).as_posix()):
            if p.is_file() and not p.is_symlink() and not (set(p.relative_to(directory).parts) & SKIP_PARTS):
                self.files[f"skill://{self.name}/{p.relative_to(directory).as_posix()}"] = p
        if self.uri not in self.files:
            raise ValueError("SKILL.md must be a regular file, not a symlink")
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


def discover(root, extra_dirs):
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
        if s.name in skills:
            print(f"[skills-mcp] duplicate skill {s.name!r} at {md.parent}, keeping the first", file=sys.stderr)
            continue
        skills[s.name] = s
    return dict(sorted(skills.items()))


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
            requested = params.get("protocolVersion")
            return {
                "protocolVersion": requested if requested in PROTOCOLS else PROTOCOLS[0],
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
            data = p.read_bytes()
            text = decode(data)
            content = {"blob": base64.b64encode(data).decode("ascii")} if text is None else {"text": text}
            return {"contents": [{"uri": uri, "mimeType": mime_for(p), **content}]}
        if method == "skills/list":
            return {"resultType": "complete", "skills": [s.entry() for s in self.skills.values()]}
        if method == "skills/get":
            uri = params.get("uri", "")
            for s in self.skills.values():
                if s.uri == uri:
                    return {"resultType": "complete", "skill": s.entry()}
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
            body = decode(s.files[uri].read_bytes())
            if body is None:
                return {"isError": True, "content": [{"type": "text", "text": f"{rel} is a binary file. Read it as the resource {uri}."}]}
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


def respond(server, msg):
    """Answer one JSON-RPC message; None if it needs no reply."""
    if not isinstance(msg, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}
    if "id" not in msg:  # notification
        return None
    reply = {"jsonrpc": "2.0", "id": msg["id"]}
    if "method" not in msg and ("result" in msg or "error" in msg):  # response; we never send requests
        return None
    params = msg.get("params")
    try:
        if not isinstance(msg.get("method"), str):
            raise RpcError(-32600, "Invalid Request")
        if params is not None and not isinstance(params, dict):
            raise RpcError(-32602, "params must be an object")
        if not isinstance((params or {}).get("arguments") or {}, dict):
            raise RpcError(-32602, "arguments must be an object")
        reply["result"] = server.handle(msg["method"], params or {})
    except RpcError as e:
        reply["error"] = {"code": e.code, "message": str(e)}
    except Exception as e:  # keep serving after unexpected errors
        reply["error"] = {"code": -32603, "message": f"Internal error: {e}"}
    return reply


def serve(server, stdin=sys.stdin, stdout=sys.stdout):
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        else:
            if isinstance(msg, list) and msg:  # batch (protocol 2025-03-26)
                reply = [r for r in (respond(server, m) for m in msg) if r]
            else:
                reply = respond(server, msg)
        if reply:
            stdout.write(json.dumps(reply) + "\n")
            stdout.flush()


def select(skills, only, exclude):
    """Apply --only / --exclude. Raises ValueError if --only names a skill that isn't available."""
    unknown = sorted(only - set(skills))
    if unknown:
        raise ValueError(f"--only: no skill named {', '.join(unknown)} (available: {', '.join(skills) or 'none'})")
    for name in sorted(exclude - set(skills)):
        print(f"[skills-mcp] --exclude: no skill named {name}", file=sys.stderr)
    return {n: s for n, s in skills.items() if (not only or n in only) and n not in exclude}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--root", default=str(REPO_ROOT), help="repo root to search (default: this repo)")
    p.add_argument("--skills-dir", action="append", default=[], help="extra folder of <name>/SKILL.md skills")
    p.add_argument("--only", default="", help="comma-separated skill names to serve")
    p.add_argument("--exclude", default="", help="comma-separated skill names to hide")
    a = p.parse_args(argv)
    split = lambda s: {x.strip() for x in s.split(",") if x.strip()}
    try:
        skills = select(discover(Path(a.root).expanduser(), a.skills_dir), split(a.only), split(a.exclude))
    except ValueError as e:
        p.exit(2, f"[skills-mcp] {e}\n")
    print(f"[skills-mcp] serving {len(skills)} skill(s): {', '.join(skills) or 'none'}", file=sys.stderr)
    serve(Server(skills))


if __name__ == "__main__":
    main()
