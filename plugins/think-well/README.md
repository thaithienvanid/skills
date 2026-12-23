# think-well

Five rules the agent follows on hard, ambiguous or high-stakes requests (decisions with trade-offs, plans, analysis, claims to evaluate):

1. If the premise or plan looks wrong or risky, say so first, then help with the goal behind it.
2. Don't invent missing facts: ask, use placeholders, or label the assumption.
3. Base key claims on something checkable, and say so when sources conflict.
4. State the main assumptions, the confidence, and what would change the answer.
5. Keep simple and creative requests light, and stop once the request is met.

It deliberately doesn't script how the model reasons, so it stays useful as models improve.

**Evals:** 36/37 checks with the skill and 33/37 without; 5 wins, 1 loss and 5 ties in blind comparison. It loaded correctly on 20/20 trigger prompts. Each case ran once, so these are provisional: see [the results](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install think-well@thaithienvanid
```

Antigravity:

```
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/think-well
```

Other ways to install (`npx skills`, MCP, copying by hand) are in the [repository README](../../README.md).
