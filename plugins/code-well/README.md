# code-well

Six rules the agent follows when writing, editing, refactoring or fixing code:

1. Clarify only when a wrong guess is hard to reverse; otherwise pick the simplest default, state it in one line, and proceed.
2. Write the smallest change that solves it, with no speculative features.
3. Stay in scope: every changed line traces to the request.
4. Reuse what's already there; don't guess at APIs or add dependencies silently.
5. Verify with real signals, and never weaken tests or checks to make them pass.
6. Report honestly what was run, what passed and what wasn't checked.

In live blind A/B evals against no skill it passed **31/31** checks with zero pairwise losses (**1–0–9**), and scored **20/20** on 7-plugin cross-skill trigger routing; see [evals/RESULTS.md](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install code-well@thaithienvanid
```

Antigravity:

```
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/code-well
```

Other ways to install (npx skills, MCP, manual copy) are in the [repository README](../../README.md).
