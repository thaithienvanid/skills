#!/usr/bin/env node
// Serve this repo's Agent Skills over MCP (stdio, no dependencies). Node twin of skills_server.py.
//
// Implements the MCP Skills extension (SEP-2640, io.modelcontextprotocol/skills):
//   - every file in a skill is a resource at skill://<name>/<path>
//   - skills/list and skills/get return entries with frontmatter, SHA-256 digests and sizes
// Also exposes list_skills and get_skill tools for clients that don't read MCP resources yet.
//
// Usage:
//   npx -y github:thaithienvanid/skills [--only a,b] [--exclude c] [--skills-dir DIR] [--root DIR]
//   bunx github:thaithienvanid/skills
//   node mcp/skills-server.mjs

import { createHash } from "node:crypto";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { homedir } from "node:os";
import { basename, dirname, extname, join, relative, resolve, sep } from "node:path";
import { createInterface } from "node:readline";
import { fileURLToPath } from "node:url";

const SERVER_NAME = "skills";
const SERVER_VERSION = "1.0.0";
const EXTENSION = "io.modelcontextprotocol/skills";
const DEFAULT_PROTOCOL = "2025-06-18";
const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SKIP_PARTS = new Set([".git", "__pycache__", ".pytest_cache", ".DS_Store", "node_modules"]);
const NAME_RE = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const MAX_FILES = 512;
const MAX_BYTES = 16 * 1024 * 1024;
const log = (msg) => process.stderr.write(`[skills-mcp] ${msg}\n`);

// ------------------------------------------------------------ skills

function parseFrontmatter(text) {
  const m = text.match(/^---\s*\n([\s\S]*?)\n---\s*(\n|$)/);
  if (!m) throw new Error("SKILL.md must start with YAML frontmatter");
  const data = {};
  for (const line of m[1].split("\n")) {
    if (!line.trim() || line.trimStart().startsWith("#")) continue;
    const i = line.indexOf(":");
    if (i < 0 || /^\s/.test(line)) throw new Error(`unsupported frontmatter line: ${JSON.stringify(line)}`);
    let value = line.slice(i + 1).trim();
    if (value.length >= 2 && value[0] === value.at(-1) && `"'`.includes(value[0])) value = value.slice(1, -1);
    data[line.slice(0, i).trim()] = value;
  }
  if (!data.name || !data.description) throw new Error("frontmatter needs name and description");
  return data;
}

function mimeFor(path) {
  const ext = extname(path).toLowerCase();
  if (ext === ".md" || ext === ".markdown") return "text/markdown";
  return { ".json": "application/json", ".py": "text/x-python", ".js": "text/javascript", ".sh": "text/x-sh",
    ".yaml": "application/yaml", ".yml": "application/yaml", ".html": "text/html", ".csv": "text/csv" }[ext] || "text/plain";
}

function walk(dir) {
  const out = [];
  for (const e of readdirSync(dir, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1))) {
    if (SKIP_PARTS.has(e.name)) continue;
    const p = join(dir, e.name);
    if (e.isDirectory()) out.push(...walk(p));
    else if (e.isFile()) out.push(p);
  }
  return out;
}

class Skill {
  constructor(dir) {
    this.dir = dir;
    this.frontmatter = parseFrontmatter(readFileSync(join(dir, "SKILL.md"), "utf8"));
    this.name = String(this.frontmatter.name);
    if (this.name !== basename(dir) || !NAME_RE.test(this.name)) {
      throw new Error(`skill name ${JSON.stringify(this.name)} must match its folder and be kebab-case`);
    }
    this.files = new Map(); // uri -> path
    for (const p of walk(dir).sort()) this.files.set(`skill://${this.name}/${relative(dir, p).split(sep).join("/")}`, p);
    const sizes = [...this.files.values()].map((p) => statSync(p).size);
    if (sizes.length > MAX_FILES || sizes.reduce((a, b) => a + b, 0) > MAX_BYTES) {
      throw new Error("skill exceeds SEP-2640 limits (512 files / 16 MiB)");
    }
  }
  get uri() { return `skill://${this.name}/SKILL.md`; }
  entry() {
    const resources = [...this.files].map(([uri, p]) => {
      const data = readFileSync(p);
      return { uri, digest: "sha256:" + createHash("sha256").update(data).digest("hex"), size: data.length };
    });
    return { uri: this.uri, frontmatter: this.frontmatter, resources };
  }
}

function skillDirsIn(container) {
  if (!existsSync(container)) return [];
  return readdirSync(container, { withFileTypes: true })
    .filter((e) => e.isDirectory() && existsSync(join(container, e.name, "SKILL.md")))
    .map((e) => join(container, e.name));
}

function discover(root, extraDirs, only, exclude) {
  const candidates = [];
  const plugins = join(root, "plugins");
  if (existsSync(plugins)) {
    for (const e of readdirSync(plugins, { withFileTypes: true })) {
      if (e.isDirectory()) candidates.push(...skillDirsIn(join(plugins, e.name, "skills")));
    }
  }
  candidates.push(...skillDirsIn(join(root, "skills")));
  for (const d of extraDirs) candidates.push(...skillDirsIn(d.replace(/^~(?=$|\/)/, homedir())));
  const skills = new Map();
  for (const dir of candidates.sort()) {
    let s;
    try { s = new Skill(dir); } catch (e) { log(`skipping ${dir}: ${e.message}`); continue; }
    if ((only.size && !only.has(s.name)) || exclude.has(s.name)) continue;
    if (skills.has(s.name)) { log(`duplicate skill ${JSON.stringify(s.name)} at ${dir}, keeping the first`); continue; }
    skills.set(s.name, s);
  }
  return new Map([...skills].sort(([a], [b]) => (a < b ? -1 : 1)));
}

// ------------------------------------------------------------ protocol

class RpcError extends Error {
  constructor(code, message) { super(message); this.code = code; }
}

const TOOLS = [
  {
    name: "list_skills",
    description: "List the Agent Skills this server provides, with when to use each.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false },
    annotations: { readOnlyHint: true },
  },
  {
    name: "get_skill",
    description: "Load a skill's instructions (SKILL.md) by name, or one of its supporting files. Load a skill before doing a task that matches its description.",
    inputSchema: {
      type: "object",
      properties: {
        name: { type: "string", description: "Skill name, e.g. think-well" },
        file: { type: "string", description: "Optional path inside the skill; defaults to SKILL.md" },
      },
      required: ["name"],
      additionalProperties: false,
    },
    annotations: { readOnlyHint: true },
  },
];

class Server {
  constructor(skills) { this.skills = skills; }

  skillForUri(uri) {
    for (const s of this.skills.values()) if (s.files.has(uri)) return s;
    throw new RpcError(-32602, `Unknown resource: ${uri}`);
  }

  instructions() {
    const lines = ["This server serves Agent Skills. Load one when a task matches its description:"];
    for (const s of this.skills.values()) lines.push(`- ${s.name} (${s.uri}): ${s.frontmatter.description}`);
    lines.push("Read a skill's SKILL.md (resource or get_skill tool) before acting on it.");
    return lines.join("\n");
  }

  handle(method, params) {
    switch (method) {
      case "initialize":
        return {
          protocolVersion: params.protocolVersion || DEFAULT_PROTOCOL,
          capabilities: { resources: {}, tools: {}, extensions: { [EXTENSION]: {} } },
          serverInfo: { name: SERVER_NAME, version: SERVER_VERSION },
          instructions: this.instructions(),
        };
      case "ping":
        return {};
      case "resources/list": {
        const resources = [];
        for (const s of this.skills.values()) {
          for (const [uri, p] of s.files) {
            const item = { uri, name: `${s.name}/${uri.split("/").slice(3).join("/")}`, mimeType: mimeFor(p) };
            if (uri === s.uri) Object.assign(item, { name: s.name, description: String(s.frontmatter.description) });
            resources.push(item);
          }
        }
        return { resources };
      }
      case "resources/templates/list":
        return { resourceTemplates: [] };
      case "resources/read": {
        const uri = params.uri || "";
        const p = this.skillForUri(uri).files.get(uri);
        return { contents: [{ uri, mimeType: mimeFor(p), text: readFileSync(p, "utf8") }] };
      }
      case "skills/list":
        return { resultType: "complete", skills: [...this.skills.values()].map((s) => s.entry()) };
      case "skills/get": {
        for (const s of this.skills.values()) if (s.uri === params.uri) return { skill: s.entry() };
        throw new RpcError(-32602, `Unknown skill: ${params.uri}`);
      }
      case "tools/list":
        return { tools: TOOLS };
      case "tools/call":
        return this.callTool(params.name, params.arguments || {});
      default:
        throw new RpcError(-32601, `Method not found: ${method}`);
    }
  }

  callTool(name, args) {
    const text = (t, isError) => ({ ...(isError ? { isError: true } : {}), content: [{ type: "text", text: t }] });
    if (name === "list_skills") {
      const t = [...this.skills.values()].map((s) => `- ${s.name}: ${s.frontmatter.description}`).join("\n");
      return text(t || "No skills served.");
    }
    if (name === "get_skill") {
      const s = this.skills.get(String(args.name ?? ""));
      if (!s) return text(`No skill named ${JSON.stringify(args.name)}. Call list_skills.`, true);
      const rel = String(args.file || "SKILL.md");
      const uri = `skill://${s.name}/${rel}`;
      if (!s.files.has(uri)) {
        const files = [...s.files.keys()].map((u) => u.split("/").slice(3).join("/")).join(", ");
        return text(`${JSON.stringify(rel)} is not in ${s.name}. Files: ${files}`, true);
      }
      const body = readFileSync(s.files.get(uri), "utf8");
      const note = rel === "SKILL.md" ? `[${uri} — relative paths in this skill resolve against skill://${s.name}/]\n\n` : "";
      return text(note + body);
    }
    throw new RpcError(-32602, `Unknown tool: ${name}`);
  }
}

function serve(server) {
  const rl = createInterface({ input: process.stdin });
  const send = (obj) => process.stdout.write(JSON.stringify(obj) + "\n");
  rl.on("line", (line) => {
    line = line.trim();
    if (!line) return;
    let msg;
    try { msg = JSON.parse(line); } catch { send({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } }); return; }
    if (!("id" in msg)) return; // notification
    try {
      send({ jsonrpc: "2.0", id: msg.id, result: server.handle(msg.method, msg.params || {}) });
    } catch (e) {
      const code = e instanceof RpcError ? e.code : -32603;
      send({ jsonrpc: "2.0", id: msg.id, error: { code, message: e instanceof RpcError ? e.message : `Internal error: ${e.message}` } });
    }
  });
}

function parseArgs(argv) {
  const opts = { root: REPO_ROOT, skillsDirs: [], only: new Set(), exclude: new Set() };
  const split = (v) => new Set(String(v || "").split(",").map((x) => x.trim()).filter(Boolean));
  for (let i = 0; i < argv.length; i++) {
    const [flag, inline] = argv[i].split(/=(.*)/s);
    const val = () => (inline !== undefined ? inline : argv[++i]);
    if (flag === "--root") opts.root = resolve(val());
    else if (flag === "--skills-dir") opts.skillsDirs.push(val());
    else if (flag === "--only") opts.only = split(val());
    else if (flag === "--exclude") opts.exclude = split(val());
    else if (flag === "-h" || flag === "--help") {
      process.stdout.write("Usage: skills-mcp [--only a,b] [--exclude c] [--skills-dir DIR] [--root DIR]\n");
      process.exit(0);
    } else { log(`unknown argument ${flag}`); process.exit(2); }
  }
  return opts;
}

const opts = parseArgs(process.argv.slice(2));
const skills = discover(opts.root, opts.skillsDirs, opts.only, opts.exclude);
log(`serving ${skills.size} skill(s): ${[...skills.keys()].join(", ") || "none"}`);
serve(new Server(skills));
