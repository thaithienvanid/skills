# code-well

Six rules the agent follows when writing, editing, refactoring or fixing code:

1. Clarify only when a wrong guess is hard to reverse; otherwise pick the simplest default, state it in one line, and proceed.
2. Write the smallest change that solves it, with no speculative features.
3. Stay in scope: every changed line traces to the request.
4. Reuse what's already there; don't guess at APIs or add dependencies silently.
5. Verify with real signals, and never weaken tests or checks to make them pass.
6. Report honestly what was run, what passed and what wasn't checked.

**Evals:** 31/31 checks with the skill and 31/31 without; 1 win, 0 losses and 9 ties in blind comparison. It loaded correctly on 20/20 trigger prompts. Each case ran once, so these are provisional: see [the results](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install code-well@thaithienvanid
```

Antigravity:

```
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/code-well
```

Other ways to install (`npx skills`, MCP, copying by hand) are in the [repository README](../../README.md).
