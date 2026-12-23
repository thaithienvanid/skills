# research-well

Six rules the agent follows when researching a topic, comparing options, or verifying claims:

1. Check primary sources or provided documents instead of relying on memory; say plainly what couldn't be verified.
2. Prefer official docs, original studies and firsthand data over secondary blogs; note dates when recency matters.
3. Look for counter-evidence, limitations and opposing views before concluding.
4. Separate what a source states from inference and unknowns; call out conflicting sources.
5. Compare options on the same criteria and cut generic filler.
6. Lead with the bottom line, cite specific sources inline, and keep simple checks to one line without padding.

**Evals:** 18/18 checks with the skill and 18/18 without; 5 wins, 0 losses and 2 ties in blind comparison. It loaded correctly on 20/20 trigger prompts. Each case ran once, so these are provisional: see [the results](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install research-well@thaithienvanid
```

Antigravity:

```
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/research-well
```

Other ways to install (`npx skills`, MCP, copying by hand) are in the [repository README](../../README.md).
