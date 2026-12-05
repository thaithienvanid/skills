# code-well

Six rules the agent follows when writing, editing, reviewing or debugging code:

1. Clarify only when a wrong guess is hard to reverse; otherwise pick the simplest default, state it in one line, and proceed.
2. Write the smallest change that solves it, with no speculative features.
3. Stay in scope: every changed line traces to the request.
4. Reuse what's already there; don't guess at APIs or add dependencies silently.
5. Verify with real signals, and never weaken tests or checks to make them pass.
6. Report honestly what was run, what passed and what wasn't checked.

In a blind test against no skill it passed more checks (20/21 vs 17/21) and ranked higher on 5 of 7 coding cases and equal on the other 2; see [evals/RESULTS.md](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install code-well --marketplace thaithienvanid/skills
```

Antigravity (from a clone):

```
agy plugin install ./plugins/code-well
```

Other ways to install (npx skills, MCP, manual copy) are in the [repository README](../../README.md).
