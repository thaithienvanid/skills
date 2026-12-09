# pragmatic-software-design

Guides the agent when it designs or reviews how code is structured. It asks four questions of every design decision, in priority order: is it sufficient, is it clear, is it easy to change, and is it necessary?

1. **Values:** meet and verify every requirement, make the intent readable, keep decisions easy to reverse, and remove what no requirement depends on.
2. **Structure:** modules are deep, focused, composable, predictable, idiomatic and named after the problem domain.
3. **Warning signs:** shallow modules, pass-through methods, repeated design decisions, single-use options, premature abstractions, unhandled failures and scattered vendor calls. SOLID, YAGNI and DRY are applied only to fix a specific warning sign.
4. **Workflow:** compare at least two alternatives for a non-trivial design, build a thin end-to-end version first, and report reviews in a fixed format.

It complements [code-well](../code-well), which keeps individual changes small, in scope and verified. Sources: *The Pragmatic Programmer* (Easier To Change), Kent Beck's rules of simple design, John Ousterhout's *A Philosophy of Software Design* (deep modules, design it twice, red flags) and Dan North's CUPID properties.

In a blind test against no skill it passed more checks (13/14 vs 11/14) and was preferred on 3 of 4 cases, with a tie on the control; see [evals/RESULTS.md](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install pragmatic-software-design --marketplace thaithienvanid/skills
```

Antigravity (from a clone):

```
agy plugin install ./plugins/pragmatic-software-design
```

Other ways to install (npx skills, MCP, manual copy) are in the [repository README](../../README.md).
