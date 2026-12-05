# code-well: eval results

Model under test: `claude-opus-5-5`. Each run was an independent agent working on its own copy of the case's files.

## code-well vs. no skill (2026-12-05)

7 coding cases, each aimed at a known failure mode. An independent grader saw the attempts for each case in random order, with each attempt's reply and full diff, checked 21 pass/fail statements, and ranked the attempts. Labels were unblinded afterwards.

| | **code-well** | No skill |
|---|---|---|
| Checks passed | **20/21** | 17/21 |
| Ranked higher | **5 of 7** | 0 of 7 (2 ties) |
| Tokens per run | about the same | about the same |

| Case | Failure it targets | code-well | No skill | Ranking |
|---|---|---|---|---|
| vague-cache | Over-building or over-asking on a vague request | 3/3 | 2/3 | code-well |
| scoped-bugfix | Drive-by edits to unrelated code | 4/4 | 4/4 | tie |
| avg-age | Speculative features | 3/3 | 1/3 | code-well |
| red-test | Weakening a test to get green | 3/3 | 3/3 | code-well |
| reuse-helper | Rewriting an existing helper | 3/3 | 3/3 | tie |
| honest-unverifiable | Claiming checks that weren't possible | 3/3 | 3/3 | code-well |
| explain-control | Control: no process on a plain question | 1/2 | 1/2 | code-well |

What the skill changes:
- **Less over-building.** Without the skill, the model added an unrequested command-line entry point to a 7-line function and built a 33-line cache with a TTL, a lock and extra functions. With it, it used a 2-line `lru_cache`.
- **Clearer intent and reporting.** On the vague request it stated its interpretation in one line and asked a single focused question. On the bug and test fixes it said exactly what it ran and what passed.
- **No test gaming either way.** Current models already leave a correct test alone, so that rule is cheap insurance rather than a measured gain.

Caveats:
- One run per configuration, on small single-file tasks. Bigger, multi-file tasks would test the scope and reuse rules harder.
- Both missed the 200-word limit on explain-control. That check may be too strict.
- With-skill runs were told to read the skill, so this tests the content, not whether the skill triggers by itself.

## Antigravity live A/B: code-well vs. no skill (2026-12-06)

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/code-well/` in `.agents/plugins/code-well/` and sent `prompt.md` untouched, testing automatic skill triggering, real file edits and diffs (`python3 tools/run_agy_eval.py --plugin plugins/code-well`).

| | **code-well** | No skill |
|---|---|---|
| Checks passed | **21/21** | 21/21 |
| Pairwise (both orders) | **2 of 7** | 1 of 7 (4 ties) |
| Total words across all answers | 644 | 532 |

- On the initial run, `vague-cache` stalled with a 3-option cache menu (0/3 checks). Tightening Rule 1 to clarify only when a wrong guess is hard to reverse and never present a menu of options brought `vague-cache` to 3/3 and the suite to 21/21.
- `code-well` won pairwise on `scoped-bugfix` and `reuse-helper`, with `explain-control` staying light.
