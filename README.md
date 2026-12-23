# Skills

Seven small [Agent Skills](https://agentskills.io) for Claude Code, Antigravity and other agents. Each one is a short list of rules (13–16 lines) for one kind of work, in its own plugin, so you can install only the ones you want.

| Skill | Use it for | What it asks of the agent |
|---|---|---|
| [think-well](plugins/think-well) | Hard, ambiguous or high-stakes problems | Challenge wrong premises first, don't invent facts, state assumptions and confidence |
| [research-well](plugins/research-well) | Research, comparisons, fact-checking | Check primary sources and dates, look for counter-evidence, separate fact from inference |
| [write-well](plugins/write-well) | Prose for people to read | Plain language based on ISO 24495-1: answer first, familiar words, exact numbers and conditions |
| [architect-well](plugins/architect-well) | Software design and design reviews | Sufficient → clear → easy to change → necessary, with no speculative abstractions |
| [code-well](plugins/code-well) | Writing and changing code | Small, in-scope changes that reuse what exists and are honestly verified |
| [debug-well](plugins/debug-well) | Bugs, flaky tests, crashes | Read the real signal, reproduce, fix the root cause, add a regression test |
| [review-well](plugins/review-well) | Code and PR reviews | Real risks over nitpicks, verdict first, concrete fixes, brief on clean code |

## Install

| You use | Run |
|---|---|
| Claude Code | `/plugin marketplace add thaithienvanid/skills`, then `/plugin install think-well@thaithienvanid` |
| Antigravity | `agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/think-well` |
| Cursor, Codex, OpenCode and others | `npx skills add thaithienvanid/skills` |
| Any MCP client | See [MCP server](#mcp-server) |

Replace `think-well` with the skill you want.

### Install all seven

Claude Code:

```bash
claude plugin marketplace add thaithienvanid/skills
for s in think research write architect code debug review; do
  claude plugin install "$s-well@thaithienvanid"
done
```

Antigravity:

```bash
for s in think research write architect code debug review; do
  agy plugin install "https://github.com/thaithienvanid/skills/tree/main/plugins/$s-well"
done
```

`npx skills`, for every project (use `-a antigravity` for Antigravity):

```bash
npx skills add thaithienvanid/skills -g -a claude-code
```

### Share with your team (Claude Code)

Run these in the project folder, then commit the `.claude/settings.json` they write:

```bash
claude plugin marketplace add thaithienvanid/skills --scope project
claude plugin install think-well@thaithienvanid --scope project
```

### Copy by hand

Copy `plugins/<name>/skills/<name>/` to one of these folders:

| Agent | All projects | One project |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Antigravity | `~/.gemini/config/skills/` | `.agents/skills/` |

For the Claude apps, zip that folder and upload it as a skill in settings.

## Turn a skill off

| Installed with | Off | On again |
|---|---|---|
| Claude Code | `claude plugin disable think-well@thaithienvanid` | `claude plugin enable think-well@thaithienvanid` |
| Antigravity | `agy plugin disable think-well` | `agy plugin enable think-well` |
| `npx skills` | `npx skills remove think-well` | `npx skills add thaithienvanid/skills --skill think-well` |
| MCP | add `--exclude think-well` to the server command | remove the flag |

In Claude Code, to keep a skill but run it only when you type `/think-well`, copy it by hand and add `disable-model-invocation: true` to its frontmatter.

## MCP server

The repo is also an MCP server for the [Skills extension](https://modelcontextprotocol.io/seps/2640-skills-extension) (SEP-2640). It serves each skill file as a `skill://<name>/<path>` resource. Clients that don't support the extension can use its `list_skills` and `get_skill` tools.

```bash
claude mcp add skills -- npx -y github:thaithienvanid/skills
```

For Antigravity, use `agy mcp add` with the same arguments. For other clients, add this to the MCP config:

```json
{
  "mcpServers": {
    "skills": { "command": "npx", "args": ["-y", "github:thaithienvanid/skills"] }
  }
}
```

To run it with Python instead, use `uvx --from git+https://github.com/thaithienvanid/skills skills-mcp`. With Bun, use `bunx github:thaithienvanid/skills`.

| Option | Effect |
|---|---|
| `--only think-well,code-well` | Serve only these skills. An unknown name is an error. |
| `--exclude code-well` | Serve everything except these skills. |
| `--skills-dir ~/my-skills` | Also serve your own `<name>/SKILL.md` folders. Repeatable. |

Files that are symlinks, and skills with invalid frontmatter, are not served. Skipped skills are listed on stderr.

## Do they help?

There is early evidence for some of them, and none yet for others. Each skill was compared with no skill on 7–11 cases, run once each through Antigravity. *Checks* are graded statements about the answer. *Pairwise* is a blind comparison of the two answers, judged in both orders.

| Skill | Checks with skill | Checks without | Pairwise wins–losses–ties |
|---|---|---|---|
| [think-well](plugins/think-well/evals/RESULTS.md) | 36/37 | 33/37 | 5–1–5 |
| [research-well](plugins/research-well/evals/RESULTS.md) | 18/18 | 18/18 | 5–0–2 |
| [write-well](plugins/write-well/evals/RESULTS.md) | 30/30 | 27/30 | 5–4–1 |
| [architect-well](plugins/architect-well/evals/RESULTS.md) | 27/27 | 27/27 | 2–1–5 |
| [code-well](plugins/code-well/evals/RESULTS.md) | 31/31 | 31/31 | 1–0–9 |
| [debug-well](plugins/debug-well/evals/RESULTS.md) | 20/20 | 20/20 | 0–1–6 |
| [review-well](plugins/review-well/evals/RESULTS.md) | 22/22 | 22/22 | 0–1–6 |
| **Total** | **184/185** | **178/185** | **18–8–34** |

- 18 wins to 8 losses could still be chance (sign test, p ≈ 0.08).
- Except for think-well and write-well, both sides passed every check, so those checks are too easy to show a difference.
- These runs predate fixes to the eval runner, so treat the numbers as provisional until they are rerun.

In a separate test with all seven plugins installed together, the right skill loaded, or correctly stayed out, on 144 of 144 prompts.

## Contributing

[CONTRIBUTING.md](CONTRIBUTING.md) covers the repo layout, running the evals and adding a skill.

## License

[MIT](LICENSE)
