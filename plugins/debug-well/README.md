# debug-well

Five rules the agent follows when debugging errors, failing or flaky tests, regressions, crashes, or unexpected behavior:

1. **Read the real signal first:** inspect the exact traceback, failing input, logs or recent diff before guessing, and fix obvious one-line bugs without ceremony.
2. **Reproduce before patching:** trigger the failure with a minimal test or command (or trace backward honestly when local execution isn't possible).
3. **Test one hypothesis at a time:** confirm or falsify the likeliest root cause first, and revert failed experiments instead of stacking speculative patches.
4. **Fix the root cause, not the symptom:** repair where bad state enters rather than swallowing errors, adding blind timeouts/retries, loosening tests or scattering null checks.
5. **Lock it in and clean up:** verify with a regression test, check nearby code for the same bug pattern, and remove temporary debug logging.

It complements [code-well](../code-well) (keeping patches small and in scope), [architect-well](../architect-well) (module boundaries and design) and [review-well](../review-well) (code and PR review).

In live blind A/B evals against no skill it passed **20/20** checks in slightly fewer words (`822` vs `829`), and scored **20/20** on 7-plugin cross-skill trigger routing; see [evals/RESULTS.md](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install debug-well@thaithienvanid
```

Antigravity:

```
agy plugin install https://github.com/thaithienvanid/skills/tree/main/plugins/debug-well
```

Other ways to install (npx skills, MCP, manual copy) are in the [repository README](../../README.md).
