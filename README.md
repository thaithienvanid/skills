# Skills

Small, tested [Agent Skills](https://agentskills.io) for Claude, Antigravity and other agents—organized as an orthogonal **`*-well` skills box**. Each skill is 13–16 lines, lives in its own plugin so you can install or toggle any subset independently, and ships with blind A/B evals and trigger tests.

## The `*-well` Skills Box

All 7 skills are evaluated live against no skill (`gemini-4-neon-medium`, blind position-swapped `gemini-4-neon-low` grader) and tested together with all 7 plugins mounted simultaneously (**184/185 checks** vs 178/185 baseline; **144/144 cross-skill triggers**, 0 false positives).

### Thinking, Research & Writing

| Skill | What it does | Evals (checks · 7-plugin triggers) |
|---|---|---|
| [think-well](plugins/think-well) | Five rules for hard, ambiguous or high-stakes problems: flag a wrong premise first, don't invent facts, ground key claims, state assumptions and confidence, keep easy requests light. | [36/37 · 5–1 · 20/20](plugins/think-well/evals/RESULTS.md) |
| [research-well](plugins/research-well) | Six rules for researching topics, comparing options and fact-checking claims: check primary sources and dates, look for counter-evidence, separate fact from inference, keep comparisons fair and compact. | [18/18 · 5–0 · 20/20](plugins/research-well/evals/RESULTS.md) |
| [write-well](plugins/write-well) | Plain-language answers based on ISO 24495-1: relevant, findable, understandable and usable for the reader, with exact numbers and conditions kept and short questions kept short. | [30/30 · 5–4 · 20/20](plugins/write-well/evals/RESULTS.md) |

### Software Engineering (`architect → code → debug → review`)

| Skill | What it does | Evals (checks · 7-plugin triggers) |
|---|---|---|
| [architect-well](plugins/architect-well) | Evaluates software architecture and code structure in priority order (`Sufficient → Clear → Easy to change → Necessary`), favoring deep modules, explicit boundaries and impact-ranked design reviews without speculative abstractions. | [27/27 · 2–1 · 24/24](plugins/architect-well/evals/RESULTS.md) |
| [code-well](plugins/code-well) | Keeps code changes small, in scope and honestly verified: clarify only hard-to-reverse choices, no speculative code, no drive-by edits, reuse what exists, never game the tests. | [31/31 · 1–0 · 20/20](plugins/code-well/evals/RESULTS.md) |
| [debug-well](plugins/debug-well) | Five rules for root-cause debugging: read the real signal, reproduce before patching, test one hypothesis at a time, fix the root cause rather than papering over symptoms, and lock it in with a regression check. | [20/20 · 20/20](plugins/debug-well/evals/RESULTS.md) |
| [review-well](plugins/review-well) | Five rules for high-signal code and PR reviews: check surrounding callers and tests first, prioritize real bugs and security risks over style nitpicks, lead with a verdict, rank actionable findings by impact, and stay brief on clean code. | [22/22 · -12%w · 20/20](plugins/review-well/evals/RESULTS.md) |

## Install

Pick whichever fits your setup. All of them serve the same `SKILL.md` files.

### npx skills (1-command install for Claude Code, Antigravity, Cursor, Codex, OpenCode and others)

```
npx skills add thaithienvanid/skills -g -a antigravity    # full box, all projects (Antigravity)
npx skills add thaithienvanid/skills -g -a claude-code    # full box, all projects (Claude Code)
npx skills add thaithienvanid/skills                      # choose interactively
npx skills add thaithienvanid/skills --skill think-well   # install just one
```

### Antigravity (CLI, App and IDE)

Install directly from GitHub (pick the ones you want, or paste all):

```
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/think-well
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/research-well
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/write-well
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/architect-well
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/code-well
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/debug-well
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/review-well
```

Or install all seven in a loop (bash/zsh):

```
for s in think-well research-well write-well architect-well code-well debug-well review-well; do
  agy plugin install "https://github.com/thaithienvanid/skills/tree/main/plugins/$s"
done
```

From a local clone, you can also run `agy plugin install ./plugins/<name>`, or register the `plugins/` folder once in `~/.gemini/config/plugins.json` (global) or `.agents/plugins.json` (project) so Antigravity discovers every plugin automatically:

```json
{
  "entries": [
    { "path": "~/skills/plugins" }
  ]
}
```

Use `include_only` or `exclude` inside the entry to pick a subset.

### Claude Code plugin marketplace

Inside a Claude Code session:

```
/plugin marketplace add thaithienvanid/skills
/plugin install think-well@thaithienvanid
/plugin install research-well@thaithienvanid
/plugin install write-well@thaithienvanid
/plugin install architect-well@thaithienvanid
/plugin install code-well@thaithienvanid
/plugin install debug-well@thaithienvanid
/plugin install review-well@thaithienvanid
```

Or from your terminal (pick the ones you want, or paste all):

```
claude plugin marketplace add thaithienvanid/skills
claude plugin install think-well@thaithienvanid
claude plugin install research-well@thaithienvanid
claude plugin install write-well@thaithienvanid
claude plugin install architect-well@thaithienvanid
claude plugin install code-well@thaithienvanid
claude plugin install debug-well@thaithienvanid
claude plugin install review-well@thaithienvanid
```

Or install all seven in a loop (bash/zsh):

```
claude plugin marketplace add thaithienvanid/skills
for s in think-well research-well write-well architect-well code-well debug-well review-well; do
  claude plugin install "$s@thaithienvanid"
done
```

Either way installs at **user scope** by default: just for you, in every project. To share with your team, use **project scope** from the project folder:

```
claude plugin marketplace add thaithienvanid/skills --scope project
claude plugin install think-well@thaithienvanid --scope project
```

That writes `.claude/settings.json`; commit it so Claude Code offers the same marketplace and plugins to teammates. `--scope local` writes `.claude/settings.local.json` (just for you in that project, not committed).

### MCP (any MCP client, zero clone required)

The repo is also an MCP server implementing the [Skills extension](https://modelcontextprotocol.io/seps/2640-skills-extension) (SEP-2640): each file is a `skill://<name>/<path>` resource, `skills/list` and `skills/get` return frontmatter and SHA-256 digests, and `list_skills` / `get_skill` tools support clients without MCP resource support:

| Runtime | Command |
|---|---|
| uv (Python) | `uvx --from git+https://github.com/thaithienvanid/skills skills-mcp` |
| Node | `npx -y github:thaithienvanid/skills` |
| Bun | `bunx github:thaithienvanid/skills` |

Add to Claude Code or Antigravity:

```
claude mcp add skills -- npx -y github:thaithienvanid/skills
claude mcp add skills -- uvx --from git+https://github.com/thaithienvanid/skills skills-mcp
agy mcp add skills -- npx -y github:thaithienvanid/skills
agy mcp add skills -- uvx --from git+https://github.com/thaithienvanid/skills skills-mcp
```

Or add to `~/.gemini/config/mcp_config.json`, Claude Desktop or another MCP client config:

```json
{
  "mcpServers": {
    "skills": { "command": "npx", "args": ["-y", "github:thaithienvanid/skills"] }
  }
}
```

Options (after the command): `--only think-well`, `--exclude code-well`, `--skills-dir ~/my-skills` to serve your own `<name>/SKILL.md` folders too. From a clone, `python3 mcp/skills_server.py` or `node mcp/skills-server.mjs` works identically with zero external dependencies.

### Manual

- **Claude Code:** copy `plugins/<name>/skills/<name>/` to `~/.claude/skills/` (all projects) or `.claude/skills/` (one project).
- **Antigravity:** copy `plugins/<name>/skills/<name>/` to `~/.gemini/config/skills/` (all projects) or `.agents/skills/` (one project), or copy `plugins/<name>/` to `~/.gemini/config/plugins/` or `.agents/plugins/`.
- **Claude apps:** zip `plugins/<name>/skills/<name>/` and upload it as a skill in settings.

## Turning skills on and off

| Installed with | Off | On |
|---|---|---|
| Claude Marketplace | `/plugin` → Manage plugins, or `claude plugin disable think-well@thaithienvanid` | `claude plugin enable think-well@thaithienvanid` |
| Antigravity plugin | `/plugin` → Installed, or `agy plugin disable think-well` | `agy plugin enable think-well` |
| npx skills | `npx skills remove think-well` | `npx skills add thaithienvanid/skills --skill think-well` |
| MCP | `--exclude think-well`, `claude mcp remove skills`, or `agy mcp disable skills` | remove the flag, add the server again, or `agy mcp enable skills` |
| Manual | move the folder out of `skills/` | move it back |

To invoke a skill only manually via slash command (e.g. `/think-well`), add `disable-model-invocation: true` to its frontmatter.

## Layout

```
.claude-plugin/marketplace.json        Claude Code marketplace (npx skills reads it too)
skills.sh.json                         where npx skills looks
plugins/<name>/
  .claude-plugin/plugin.json
  .antigravity-plugin/plugin.json
  skills/<name>/SKILL.md               the skill itself (the only file agents install)
  evals/<case>/                        test cases, in the layout `claude plugin eval` reads
  evals/trigger-eval.json              positive + negative trigger routing prompts
  evals/RESULTS.md                     benchmark history & suite summary
mcp/skills_server.py                   skills-over-MCP server (Python; uvx)
mcp/skills-server.mjs                  the same server in Node (npx, bunx)
pyproject.toml, package.json           make the repo runnable with uvx / npx / bunx
tools/run_eval.py                      A/B eval runner for the Claude API
tools/run_agy_eval.py                  live A/B & cross-skill trigger runner for Antigravity (`agy`)
tests/                                 tests for both MCP servers and all plugin manifests
```

## Evaluating skills

**Claude Code** (tests triggering and content against a no-skill baseline):

```
claude plugin eval plugins/think-well --allow-tools Bash
claude plugin eval plugins/code-well --allow-tools Write,Edit,Bash --scaffold
```

**Claude API** (tests content with the skill passed as system prompt):

```
pip install anthropic && export ANTHROPIC_API_KEY=...
python tools/run_eval.py --plugin plugins/think-well --runs 3
```

**Antigravity CLI** (tests automatic plugin triggering, real file edits/diffs, and full-box cross-skill routing via `agy -p`):

```
python3 tools/run_agy_eval.py --plugin plugins/architect-well
python3 tools/run_agy_eval.py --plugin plugins/review-well --triggers --all-plugins
python3 tools/run_agy_eval.py --all-triggers --model gemini-4-neon-low
```

Both runners check every grader statement and run a blind pairwise comparison twice with the order swapped so position bias cancels out.

## Adding a skill

1. Create `plugins/<name>/skills/<name>/SKILL.md` with `name` and `description` frontmatter, plus `.claude-plugin/plugin.json`, `.antigravity-plugin/plugin.json` and `README.md`.
2. Add the plugin to `.claude-plugin/marketplace.json` and its `skills/` folder to `skills.sh.json`.
3. Write cases in `plugins/<name>/evals/` (including at least one control the skill should leave alone) and 20 trigger prompts in `evals/trigger-eval.json`.
4. Run `claude plugin validate .`, `agy plugin validate --strict plugins/<name>` and `python3 -m unittest discover -s tests`. The MCP servers pick up the new skill automatically.

## License

[MIT](LICENSE)
