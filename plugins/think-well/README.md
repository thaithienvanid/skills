# think-well

Five rules the agent follows on hard, ambiguous or high-stakes requests (decisions with trade-offs, plans, analysis, claims to evaluate):

1. If the premise or plan looks wrong or risky, say so first, then help with the goal behind it.
2. Don't invent missing facts: ask, use placeholders, or label the assumption.
3. Base key claims on something checkable, and say so when sources conflict.
4. State the main assumptions, the confidence, and what would change the answer.
5. Keep simple and creative requests light, and stop once the request is met.

It deliberately doesn't script how the model reasons, so it stays useful as models improve. In live blind A/B evals against no skill it passed **36/37** checks (vs 33/37), won pairwise **5–1** (with 5 ties), and scored **20/20** on 7-plugin cross-skill trigger routing; see [evals/RESULTS.md](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install think-well@thaithienvanid
```

Antigravity:

```
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/think-well
```

Other ways to install (npx skills, MCP, manual copy) are in the [repository README](../../README.md).
