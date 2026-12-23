# Contributing

## Layout

```
plugins/<name>/
  skills/<name>/SKILL.md            the skill, the only file agents load
  .claude-plugin/plugin.json        Claude Code manifest
  .antigravity-plugin/plugin.json   Antigravity manifest
  README.md
  evals/<case>/                     test cases, in the layout `claude plugin eval` reads
  evals/trigger-eval.json           prompts that should and shouldn't load the skill
  evals/RESULTS.md                  latest results
.claude-plugin/marketplace.json     Claude Code marketplace
skills.sh.json                      skill folders for `npx skills`
mcp/                                the MCP server, in Python and in Node
tools/                              eval runners and the grading code they share
tests/                              tests for the servers, manifests and eval tools
```

## Tests

```bash
pip install pyyaml
npm install
python3 -m unittest discover -s tests
claude plugin validate .
```

The two MCP servers must behave the same: change both, and add the test to `ServerChecks` so it runs against each. PyYAML and the `yaml` package are optional in a clone. Without them, a server reads only flat `key: value` frontmatter and skips other skills.

## Evals

An eval answers each case with and without the skill, grades both answers against the case's statements, then compares them blind in both orders. If the two orders disagree, it is a tie.

| Runner | Tests | Command |
|---|---|---|
| `claude plugin eval` | Loading and content in Claude Code | `claude plugin eval plugins/code-well --allow-tools Write,Edit,Bash --scaffold` |
| `tools/run_eval.py` | Content only, through the Claude API | `python3 tools/run_eval.py --plugin plugins/think-well --runs 3` |
| `tools/run_agy_eval.py` | Loading, content and file edits in Antigravity | `python3 tools/run_agy_eval.py --plugin plugins/code-well --runs 3` |

- `run_eval.py` needs `pip install anthropic` and `ANTHROPIC_API_KEY`.
- `--scaffold` copies a case's `files/` into the workspace by running its `place-files.sh`.
- Both `agy` arms see your global Antigravity config, so uninstall these skills there first. A run fails if its no-skill arm loads one of them.
- `run_agy_eval.py` runs `agy` with `--dangerously-skip-permissions`. Use only cases you trust.
- If some runs fail, repeat the command with `--resume` to run only those.

To check that the right skill loads with all seven installed:

```bash
python3 tools/run_agy_eval.py --all-triggers --model gemini-4-neon-low
```

When you publish results, include the baseline, the losses and the number of runs. If the baseline passes every check, the cases are too easy to show whether the skill helps.

## Add a skill

1. Create `plugins/<name>/` with the files shown under [Layout](#layout). `SKILL.md` needs `name` and `description` frontmatter, and `name` must match its folder.
2. Add the plugin to `.claude-plugin/marketplace.json` and its `skills/` folder to `skills.sh.json`.
3. Write at least three eval cases, including one the skill should leave alone, and about 20 trigger prompts, half of which should not load it. Check that each case's `expected_outcome` matches its files, because the grader sees it.
4. Run the tests above, plus `agy plugin validate --strict plugins/<name>` if you have `agy`.
5. Add the skill to the tables in `README.md`. The MCP servers find it automatically.
