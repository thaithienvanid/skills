# write-well

Six rules the agent follows when writing prose for people to read (answers, explanations, instructions, summaries, messages), based on the plain-language principles of ISO 24495-1:2023:

1. **Relevant:** work out who is reading and what they need, and answer the question they asked.
2. **Findable:** make the first sentence the answer itself, and add structure only when it helps the reader scan.
3. **Understandable:** use words the reader knows, keep the technical terms they need, and say what an unfamiliar law, standard or acronym is.
4. **Usable:** make the next step clear, keep numbers and conditions exact, and reread as the reader.
5. **Faithful:** when rewriting someone's text, change the wording, not the content.
6. **Fit the conversation:** keep short questions short, cut what the reader won't use, and take most care with health, legal, money and safety answers.

Plain means plain for the reader, not simplistic: an expert still gets expert terms. Code, fiction and poetry are out of scope.

In a blind test against no skill it passed every check (30/30 vs 25/30), ranked higher on 8 of 10 cases with 2 ties, and used 19% fewer words; see [evals/RESULTS.md](evals/RESULTS.md).

## Install

Claude Code:

```
/plugin install write-well --marketplace thaithienvanid/skills
```

Antigravity (from a clone):

```
agy plugin install ./plugins/write-well
```

Other ways to install (npx skills, MCP, manual copy) are in the [repository README](../../README.md).
