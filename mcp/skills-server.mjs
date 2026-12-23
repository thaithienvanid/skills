#!/usr/bin/env node
// Serve this repo's Agent Skills over MCP (stdio). Node twin of skills_server.py.
//
// Implements the MCP Skills extension (SEP-2640, io.modelcontextprotocol/skills):
//   - every file in a skill is a resource at skill://<name>/<path>
//   - skills/list and skills/get return entries with frontmatter, SHA-256 digests and sizes
// Also exposes list_skills and get_skill tools for clients that don't read MCP resources yet.
//
// The `yaml` package parses the frontmatter (npx and bunx install it). Without it, e.g. in a bare
// clone, only flat `key: value` frontmatter is supported and other skills are skipped.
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

const yaml = await import("yaml").catch(() => null);

const SERVER_NAME = "skills";
const SERVER_VERSION = "1.0.0";
const EXTENSION = "io.modelcontextprotocol/skills";
const PROTOCOLS = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]; // newest first
const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SKIP_PARTS = new Set([".git", "__pycache__", ".pytest_cache", ".DS_Store", "node_modules"]);
const NAME_RE = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const MAX_FILES = 512;
const MAX_BYTES = 16 * 1024 * 1024;
const log = (msg) => process.stderr.write(`[skills-mcp] ${msg}\n`);

// ------------------------------------------------------------ skills

const isObject = (v) => v !== null && typeof v === "object" && !Array.isArray(v);

// Parse a one-line YAML scalar; throw for anything that needs a real YAML parser.
function parseScalar(value) {
  const unsupported = () => new Error(`unsupported frontmatter value (install the yaml package): ${JSON.stringify(value)}`);
  if (value[0] === '"') {
    try { return JSON.parse(value); } catch { throw unsupported(); }
  }
  if (value[0] === "'") {
    if (!/^'([^']|'')*'$/.test(value)) throw unsupported();
    return value.slice(1, -1).replaceAll("''", "'");
  }
  value = value.split(/(?:^|\s)#/)[0].trim();
  if (/^(?:[\[\]{},&*!|>%@`]|[-?:](?:\s|$))/.test(value) || /:(?:\s|$)/.test(value)) throw unsupported();
  if (/^(?:~|null|Null|NULL|)$/.test(value)) return null;
  if (/^(?:true|True|TRUE|false|False|FALSE)$/.test(value)) return value.toLowerCase() === "true";
  if (/^[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?$/.test(value)) return Number(value);
  return value;
}

function parseFrontmatter(text) {
  text = text.replaceAll("\r\n", "\n");
  const m = text.match(/^---\s*\n([\s\S]*?)\n---\s*(\n|$)/);
  if (!m) throw new Error("SKILL.md must start with YAML frontmatter");
  const data = yaml ? parseYaml(m[1]) : parseFlat(m[1]);
  if (!isObject(data) || !data.name || !data.description) throw new Error("frontmatter needs name and description");
  return data;
}

function parseYaml(block) {
  try { return yaml.parse(block, { logLevel: "error" }); } catch (e) { throw new Error(`invalid YAML frontmatter: ${e.message.replace(/\s+/g, " ")}`); }
}

function parseFlat(block) {
  const data = {};
  for (const line of block.split("\n")) {
    if (!line.trim() || line.trimStart().startsWith("#")) continue;
    const i = line.indexOf(":");
    if (i < 0 || /^\s/.test(line)) throw new Error(`unsupported frontmatter line (install the yaml package): ${JSON.stringify(line)}`);
    data[line.slice(0, i).trim()] = parseScalar(line.slice(i + 1).trim());
  }
  return data;
}

const MIME_TYPES = {
  ".md": "text/markdown", ".markdown": "text/markdown", ".json": "application/json", ".py": "text/x-python",
  ".js": "text/javascript", ".sh": "text/x-sh", ".yaml": "application/yaml", ".yml": "application/yaml",
  ".html": "text/html", ".css": "text/css", ".csv": "text/csv", ".svg": "image/svg+xml", ".png": "image/png",
  ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp",
  ".pdf": "application/pdf", ".zip": "application/zip",
};

// Exact UTF-8 text of a file (BOM kept, so digests match), or null if binary.
function decode(data) {
  try { return new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(data); } catch { return null; }
}

function mimeFor(path) {
  return MIME_TYPES[extname(path).toLowerCase()] || (decode(readFileSync(path)) === null ? "application/octet-stream" : "text/plain");
}

function walk(dir) {
  const out = [];
  for (const e of readdirSync(dir, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1))) {
    if (SKIP_PARTS.has(e.name)) continue;
    const p = join(dir, e.name);
    if (e.isDirectory()) out.push(...walk(p));
    else if (e.isFile()) out.push(p); // not symlinks: they could expose files outside the skill
  }
  return out;
}

class Skill {
  constructor(dir) {
    this.dir = dir;
    const text = decode(readFileSync(join(dir, "SKILL.md")));
    if (text === null) throw new Error("SKILL.md is not valid UTF-8");
    this.frontmatter = parseFrontmatter(text);
    this.name = String(this.frontmatter.name);
    if (this.name !== basename(dir) || !NAME_RE.test(this.name)) {
      throw new Error(`skill name ${JSON.stringify(this.name)} must match its folder and be kebab-case`);
    }
    this.files = new Map(); // uri -> path
    for (const p of walk(dir).sort()) this.files.set(`skill://${this.name}/${relative(dir, p).split(sep).join("/")}`, p);
    if (!this.files.has(this.uri)) throw new Error("SKILL.md must be a regular file, not a symlink");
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
  // A skill folder may itself be a symlink; `npx skills` installs them that way.
  return readdirSync(container).map((n) => join(container, n)).filter((d) => existsSync(join(d, "SKILL.md")));
}

function discover(root, extraDirs) {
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
    if (skills.has(s.name)) { log(`duplicate skill ${JSON.stringify(s.name)} at ${dir}, keeping the first`); continue; }
    skills.set(s.name, s);
  }
  return new Map([...skills].sort(([a], [b]) => (a < b ? -1 : 1)));
}

// Apply --only / --exclude. Exits if --only names a skill that isn't available.
function select(skills, only, exclude) {
  const unknown = [...only].filter((n) => !skills.has(n)).sort();
  if (unknown.length) {
    log(`--only: no skill named ${unknown.join(", ")} (available: ${[...skills.keys()].join(", ") || "none"})`);
    process.exit(2);
  }
  for (const n of exclude) if (!skills.has(n)) log(`--exclude: no skill named ${n}`);
  return new Map([...skills].filter(([n]) => (!only.size || only.has(n)) && !exclude.has(n)));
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
          protocolVersion: PROTOCOLS.includes(params.protocolVersion) ? params.protocolVersion : PROTOCOLS[0],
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
        const data = readFileSync(p);
        const text = decode(data);
        return { contents: [{ uri, mimeType: mimeFor(p), ...(text === null ? { blob: data.toString("base64") } : { text }) }] };
      }
      case "skills/list":
        return { resultType: "complete", skills: [...this.skills.values()].map((s) => s.entry()) };
      case "skills/get": {
        for (const s of this.skills.values()) if (s.uri === params.uri) return { resultType: "complete", skill: s.entry() };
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
      const body = decode(readFileSync(s.files.get(uri)));
      if (body === null) return text(`${rel} is a binary file. Read it as the resource ${uri}.`, true);
      const note = rel === "SKILL.md" ? `[${uri} — relative paths in this skill resolve against skill://${s.name}/]\n\n` : "";
      return text(note + body);
    }
    throw new RpcError(-32602, `Unknown tool: ${name}`);
  }
}

// Answer one JSON-RPC message; undefined if it needs no reply.
function respond(server, msg) {
  if (!isObject(msg)) return { jsonrpc: "2.0", id: null, error: { code: -32600, message: "Invalid Request" } };
  if (!("id" in msg)) return undefined; // notification
  if (!("method" in msg) && ("result" in msg || "error" in msg)) return undefined; // response; we never send requests
  const { id, method, params } = msg;
  try {
    if (typeof method !== "string") throw new RpcError(-32600, "Invalid Request");
    if (params != null && !isObject(params)) throw new RpcError(-32602, "params must be an object");
    if (params?.arguments && !isObject(params.arguments)) throw new RpcError(-32602, "arguments must be an object");
    return { jsonrpc: "2.0", id, result: server.handle(method, params || {}) };
  } catch (e) {
    const known = e instanceof RpcError;
    return { jsonrpc: "2.0", id, error: { code: known ? e.code : -32603, message: known ? e.message : `Internal error: ${e.message}` } };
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
    if (Array.isArray(msg) && msg.length) { // batch (protocol 2025-03-26)
      const replies = msg.map((m) => respond(server, m)).filter(Boolean);
      if (replies.length) send(replies);
      return;
    }
    const reply = respond(server, msg);
    if (reply) send(reply);
  });
}

function parseArgs(argv) {
  const opts = { root: REPO_ROOT, skillsDirs: [], only: new Set(), exclude: new Set() };
  const split = (v) => new Set(String(v || "").split(",").map((x) => x.trim()).filter(Boolean));
  for (let i = 0; i < argv.length; i++) {
    const [flag, inline] = argv[i].split(/=(.*)/s);
    const val = () => {
      const v = inline !== undefined ? inline : argv[++i];
      if (v === undefined) { log(`${flag} needs a value`); process.exit(2); }
      return v;
    };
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
const skills = select(discover(opts.root, opts.skillsDirs), opts.only, opts.exclude);
log(`serving ${skills.size} skill(s): ${[...skills.keys()].join(", ") || "none"}`);
serve(new Server(skills));
