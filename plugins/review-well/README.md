# review-well

Five rules the agent follows when reviewing code, pull requests, or diffs for bugs, security risks, regressions, and test gaps:

1. **Check context before flagging:** inspect callers, types and existing tests (and run tests when available) so findings are real—never flag impossible internal states.
2. **Prioritize real risk over nitpicks:** focus on correctness, data loss, security/auth, concurrency, boundary errors, broken contracts and critical test gaps; skip cosmetic chatter unless asked.
3. **Lead with the verdict, then rank by impact:** open with a one-sentence ship/block verdict and list findings highest severity first—no praise sandwiches, empty checklist headings or repetitive summaries.
4. **Make every finding actionable:** cite exact file and symbol/lines, name the concrete failure scenario, and give the minimal fix without new abstractions.
5. **Stay honest on clean code:** when a change has no meaningful issues, say so briefly and note verification limits rather than inventing minor nitpicks.

It complements [architect-well](../architect-well) (structural architecture & boundaries), [code-well](../code-well) (small, verified edits) and [debug-well](../debug-well) (root-cause debugging).

**Evals:** 22/22 checks with the skill and 22/22 without; 0 wins, 1 loss and 6 ties in blind comparison. It loaded correctly on 20/20 trigger prompts. Each case ran once, so these are provisional: see [the results](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install review-well@thaithienvanid
```

Antigravity:

```
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/review-well
```

Other ways to install (`npx skills`, MCP, copying by hand) are in the [repository README](../../README.md).
