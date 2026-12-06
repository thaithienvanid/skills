# research-well: eval results

## Antigravity live A/B: research-well vs. no skill (2026-12-06)

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/research-well/` in `.agents/plugins/research-well/` and sent `prompt.md` untouched, testing both automatic skill triggering and content (`python3 tools/run_agy_eval.py --plugin plugins/research-well`).

| | **research-well** | No skill |
|---|---|---|
| Checks passed | **18/18** | 17/18 |
| Pairwise (both orders) | **2 of 7** | 0 of 7 (5 ties) |
| Total words across all answers | 3,191 | 2,847 |

| Case | research-well | No skill | Pairwise |
|---|---|---|---|
| conflicting-claim | **3/3** | 2/3 | tie |
| local-docs-synthesis | 3/3 | 3/3 | tie |
| missing-evidence | 2/2 | 2/2 | tie |
| outdated-memory-trap | 2/2 | 2/2 | **research-well** |
| policy-due-diligence | 3/3 | 3/3 | tie |
| simple-control | 2/2 (9 words) | 2/2 (9 words) | tie |
| vendor-comparison | 3/3 | 3/3 | **research-well** |

## Cross-skill trigger eval (2026-12-06)

Tested with all 4 plugins (`think-well`, `code-well`, `write-well`, `research-well`) mounted simultaneously on `gemini-4-neon-low` (`python3 tools/run_agy_eval.py --plugin plugins/research-well --triggers --all-plugins --limit 10`):

- **9/10 correct** (`TP=4, FN=1, FP=0, TN=5`)
- Zero false positives and zero cross-skill collisions: plain-English rewrite routed to `write-well`, bugfix routed to `code-well`, and trivial lookups stayed silent.
- The single false negative (`What are the current US DOT rules...`) prompted adding *"or checking current policies or prices"* to the trigger description.
