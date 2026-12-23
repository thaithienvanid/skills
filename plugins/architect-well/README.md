# architect-well

Guides the agent when structuring or reviewing software architecture and code design. Every design decision is evaluated in priority order: **Sufficient → Clear → Easy to change → Necessary.**

1. **Priorities:** meet and verify requirements at system boundaries, communicate intent through domain-based names, isolate decisions and external services for changeability, and cut anything speculative.
2. **Structure & red flags:** prefer deep, focused modules with minimal state and explicit I/O; flag shallow pass-through layers, scattered decisions, premature abstractions, unhandled boundary failures and leaked vendor calls.
3. **Workflow:** clarify only hard-to-reverse ambiguities, compare at least two alternatives for non-trivial designs, answer narrow questions directly, and deliver impact-ranked architecture reviews without inventing findings on clean code.

It complements [code-well](../code-well) (small, verified changes), [debug-well](../debug-well) (root-cause debugging) and [review-well](../review-well) (bug, security and PR diff review). Sources: *The Pragmatic Programmer* (Easier To Change), Kent Beck's rules of simple design, John Ousterhout's *A Philosophy of Software Design* (deep modules, design it twice, red flags) and Dan North's CUPID properties.

**Evals:** 27/27 checks with the skill and 27/27 without; 2 wins, 1 loss and 5 ties in blind comparison. It loaded correctly on 24/24 trigger prompts. Each case ran once, so these are provisional: see [the results](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install architect-well@thaithienvanid
```

Antigravity:

```
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/architect-well
```

Other ways to install (`npx skills`, MCP, copying by hand) are in the [repository README](../../README.md).
