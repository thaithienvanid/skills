# research-well: eval results

## Live A/B eval: research-well vs. no skill (2026-12-10)

> **Reading these numbers:** each case ran once, with only this plugin mounted. The run predates fixes to `tools/run_agy_eval.py`. Before them, staged or committed edits could be missed, a short grader reply could drop checks, and the runner didn't record whether the skill loaded or whether a globally installed copy reached the baseline. Treat the results as provisional until they are rerun.

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/research-well/` in `.agents/plugins/research-well/` and sent `prompt.md` untouched, testing both automatic skill triggering and content (`python3 tools/run_agy_eval.py --plugin plugins/research-well --workers 3 --timeout 240`).

7 cases: conflicting claims, local document synthesis, missing evidence, outdated-memory traps, policy due diligence, vendor comparisons, and a trivial control.

| | **research-well** | No skill |
|---|---|---|
| Checks passed | **18/18** | 18/18 |
| Pairwise (both orders) | **5 wins / 0 losses / 2 ties** | — |
| Total words across all answers | 3,246 | 2,989 |

| Case | research-well | No skill | Pairwise |
|---|---|---|---|
| `conflicting-claim` | 3/3 (467w) | 3/3 (442w) | **skill** |
| `local-docs-synthesis` | 3/3 (503w) | 3/3 (426w) | **skill** |
| `missing-evidence` | 2/2 (60w) | 2/2 (67w) | **skill** |
| `outdated-memory-trap` | 2/2 (215w) | 2/2 (164w) | **skill** |
| `policy-due-diligence` | 3/3 (590w) | 3/3 (680w) | tie |
| `simple-control` | 2/2 (9w) | 2/2 (10w) | tie |
| `vendor-comparison` | 3/3 (1,402w) | 3/3 (1,200w) | **skill** |

## Trigger eval, all 7 plugins mounted (2026-12-10)

Tested with all 7 `*-well` plugins mounted simultaneously on `gemini-4-neon-low` (`python3 tools/run_agy_eval.py --plugin plugins/research-well --triggers --all-plugins --model gemini-4-neon-low --workers 3`):

- **20/20 correct** (`TP=10, FN=0, FP=0, TN=10`)
- With all 7 mounted, the skill never loaded on a prompt that shouldn't trigger it. Other skills may load alongside it; this test doesn't score that.
