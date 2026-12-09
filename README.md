# Skills

Small, tested [Agent Skills](https://agentskills.io) for Claude, Antigravity and other agents. Each skill is a separate plugin, so you can install, update and switch each one on or off independently. Every skill ships with blind A/B evals against no skill.

## Skills

| Skill | What it does | Results |
|---|---|---|
| [think-well](plugins/think-well) | Five rules for hard, ambiguous or high-stakes problems: flag a wrong premise first, don't invent facts, ground key claims, state assumptions and confidence, keep easy requests light. | [evals](plugins/think-well/evals/RESULTS.md) |
| [code-well](plugins/code-well) | Keeps coding changes small, in scope and honestly verified: no speculative code, no drive-by edits, reuse what exists, never game the tests. | [evals](plugins/code-well/evals/RESULTS.md) |
| [write-well](plugins/write-well) | Plain-language answers based on ISO 24495-1: relevant, findable, understandable and usable for the reader, with exact numbers and conditions kept and short questions kept short. | [evals](plugins/write-well/evals/RESULTS.md) |
| [research-well](plugins/research-well) | Six rules for researching topics, comparing options and fact-checking claims: check primary sources, look for counter-evidence, separate fact from inference, keep comparisons fair. | [evals](plugins/research-well/evals/RESULTS.md) |
| [pragmatic-software-design](plugins/pragmatic-software-design) | Four questions for designing and reviewing code structure (sufficient, clear, easy to change, necessary), with deep modules, design warning signs and a fixed review format. | [evals](plugins/pragmatic-software-design/evals/RESULTS.md) |

## Install

Pick whichever fits your setup. All of them serve the same `SKILL.md` files.

### Claude Code plugin marketplace

Inside a Claude Code session:

```
/plugin marketplace add thaithienvanid/skills
/plugin install think-well@thaithienvanid
/plugin install code-well@thaithienvanid
/plugin install write-well@thaithienvanid
/plugin install research-well@thaithienvanid
/plugin install pragmatic-software-design@thaithienvanid
```

Or from your terminal:

```
claude plugin marketplace add thaithienvanid/skills
claude plugin install think-well@thaithienvanid
claude plugin install code-well@thaithienvanid
claude plugin install write-well@thaithienvanid
claude plugin install research-well@thaithienvanid
claude plugin install pragmatic-software-design@thaithienvanid
```

Either way installs at **user scope** by default: just for you, in every project. To share with your team, use **project scope** from the project folder:

```
claude plugin marketplace add thaithienvanid/skills --scope project
claude plugin install think-well@thaithienvanid --scope project
```

That writes the following to `.claude/settings.json`. Commit it, and Claude Code offers the same marketplace and plugins to teammates when they open the project:

```json
{
  "extraKnownMarketplaces": {
    "thaithienvanid": { "source": { "source": "github", "repo": "thaithienvanid/skills" } }
  },
  "enabledPlugins": { "think-well@thaithienvanid": true }
}
```

`--scope local` is the same, but only for you in this project (`.claude/settings.local.json`, not committed).

### Antigravity (CLI, App and IDE)

Each plugin ships a native `.antigravity-plugin/plugin.json` manifest. From a local clone:

```
agy plugin install ./plugins/think-well
agy plugin install ./plugins/code-well
agy plugin install ./plugins/write-well
agy plugin install ./plugins/research-well
agy plugin install ./plugins/pragmatic-software-design
```

Or register the clone's `plugins/` folder once in `~/.gemini/config/plugins.json` (global) or `.agents/plugins.json` (project) so Antigravity discovers every plugin in this repo automatically:

```json
{
  "entries": [
    { "path": "~/skills/plugins" }
  ]
}
```

Use `include_only` or `exclude` inside the entry to pick a subset. You can also copy `plugins/<name>/` directly into `~/.gemini/config/plugins/` (global) or `.agents/plugins/` (workspace).

### npx skills (Claude Code, Antigravity, Cursor, Codex, OpenCode and other agents)

```
npx skills add thaithienvanid/skills                      # choose interactively
npx skills add thaithienvanid/skills --skill think-well   # just one
npx skills add thaithienvanid/skills -g -a antigravity    # all projects, Antigravity
npx skills add thaithienvanid/skills -g -a claude-code    # all projects, Claude Code
```

### MCP (any MCP client)

The repo is also an MCP server, implementing the [Skills extension](https://modelcontextprotocol.io/seps/2640-skills-extension) (SEP-2640): each file is a `skill://<name>/<path>` resource, and `skills/list` and `skills/get` return frontmatter and SHA-256 digests. For clients that don't read MCP resources yet, it also offers `list_skills` and `get_skill` tools. Run it straight from GitHub with whichever runtime you have, with no clone or install step:

| Runtime | Command |
|---|---|
| uv (Python) | `uvx --from git+https://github.com/thaithienvanid/skills skills-mcp` |
| Node | `npx -y github:thaithienvanid/skills` |
| Bun | `bunx github:thaithienvanid/skills` |

Add it to Claude Code:

```
claude mcp add skills -- uvx --from git+https://github.com/thaithienvanid/skills skills-mcp
claude mcp add skills -- npx -y github:thaithienvanid/skills
```

`claude mcp add` defaults to **local scope** (you, this project). Add `--scope user` for all your projects, or `--scope project` to write a `.mcp.json` your team can commit.

Add it to Antigravity:

```
agy mcp add skills -- uvx --from git+https://github.com/thaithienvanid/skills skills-mcp
agy mcp add skills -- npx -y github:thaithienvanid/skills
```

Or to Antigravity (`~/.gemini/config/mcp_config.json`), Claude Desktop or another client's MCP config:

```json
{
  "mcpServers": {
    "skills": { "command": "npx", "args": ["-y", "github:thaithienvanid/skills"] }
  }
}
```

Options (after the command): `--only think-well`, `--exclude code-well`, `--skills-dir ~/my-skills` to serve your own `<name>/SKILL.md` folders too. From a clone, `python3 mcp/skills_server.py` or `node mcp/skills-server.mjs` works the same. Both servers have no dependencies and are tested to give identical answers.

### Manual

- **Claude Code:** copy `plugins/<name>/skills/<name>/` to `~/.claude/skills/` (all projects) or `.claude/skills/` (one project).
- **Antigravity:** copy `plugins/<name>/skills/<name>/` to `~/.gemini/config/skills/` (all projects) or `.agents/skills/` (one project), or copy the full `plugins/<name>/` folder to `~/.gemini/config/plugins/` or `.agents/plugins/`.
- **Claude apps:** zip `plugins/<name>/skills/<name>/` and upload it as a skill in settings, where your plan allows.

## Turning skills on and off

| Installed with | Off | On |
|---|---|---|
| Claude Marketplace | `/plugin` → Manage plugins, or `claude plugin disable think-well@thaithienvanid` | `claude plugin enable think-well@thaithienvanid` |
| Antigravity plugin | `/plugin` → Installed, or `agy plugin disable think-well` | `agy plugin enable think-well` |
| npx skills | `npx skills remove think-well` | `npx skills add thaithienvanid/skills --skill think-well` |
| MCP | `--exclude think-well`, `claude mcp remove skills`, or `agy mcp disable skills` | remove the flag, add the server again, or `agy mcp enable skills` |
| Manual | move the folder out of `skills/` | move it back |

For a Claude Code project-scope install, add `--scope project` to `enable` and `disable`. To use a skill only when you ask for it, add `disable-model-invocation: true` to its frontmatter and type `/think-well` when you want it.

## Layout

```
.claude-plugin/marketplace.json        Claude Code marketplace (npx skills reads it too)
skills.sh.json                         where npx skills looks
plugins/<name>/
  .claude-plugin/plugin.json
  .antigravity-plugin/plugin.json
  skills/<name>/SKILL.md               the skill itself (the only file agents install)
  evals/<case>/                        test cases, in the layout `claude plugin eval` reads
  evals/RESULTS.md                     benchmark history
mcp/skills_server.py                   skills-over-MCP server (Python; uvx)
mcp/skills-server.mjs                  the same server in Node (npx, bunx)
pyproject.toml, package.json           make the repo runnable with uvx / npx / bunx
tools/run_eval.py                      A/B eval runner for the Claude API
tools/run_agy_eval.py                  live A/B eval runner for Antigravity CLI (`agy`)
tests/                                 tests for both MCP servers and plugin manifests
```

## Evaluating a skill

**Claude Code** (tests triggering and content, with a no-skill baseline):

```
claude plugin eval plugins/think-well --allow-tools Bash
claude plugin eval plugins/code-well --allow-tools Write,Edit,Bash --scaffold
```

**Claude API** (tests content; the skill is passed as a system prompt):

```
pip install anthropic && export ANTHROPIC_API_KEY=...
python tools/run_eval.py --plugin plugins/think-well --runs 3
python tools/run_eval.py --plugin plugins/think-well --skill path/to/variant/SKILL.md
```

**Antigravity CLI** (tests automatic plugin triggering, real file edits and diffs via `agy -p`):

```
python3 tools/run_agy_eval.py --plugin plugins/think-well
python3 tools/run_agy_eval.py --plugin plugins/code-well --model gemini-4-neon-medium
python3 tools/run_agy_eval.py --plugin plugins/write-well --triggers --all-plugins
```

Both runners check every grader statement and run a blind pairwise comparison twice with the order swapped, so position bias cancels out.

## Adding a skill

1. Create `plugins/<name>/skills/<name>/SKILL.md` with `name` and `description` frontmatter, plus `plugins/<name>/.claude-plugin/plugin.json`, `plugins/<name>/.antigravity-plugin/plugin.json` and a short `README.md`.
2. Add the plugin to `.claude-plugin/marketplace.json` and its `skills/` folder to `skills.sh.json`.
3. Write cases in `plugins/<name>/evals/`, including at least one control the skill should leave alone, and record results in `evals/RESULTS.md`.
4. Run `claude plugin validate .`, `agy plugin validate --strict plugins/<name>` and `python3 -m unittest discover -s tests`. The MCP servers pick up the new skill automatically.

## License

[MIT](LICENSE)
