# code-well: eval results

## Live A/B eval: code-well vs. no skill (2026-12-10)

> **Reading these numbers:** each case ran once, with only this plugin mounted. The run predates fixes to `tools/run_agy_eval.py`. Before them, staged or committed edits could be missed, a short grader reply could drop checks, and the runner didn't record whether the skill loaded or whether a globally installed copy reached the baseline. Treat the results as provisional until they are rerun.

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/code-well/` in `.agents/plugins/code-well/` and sent `prompt.md` untouched, testing automatic skill triggering, real file edits and diffs (`python3 tools/run_agy_eval.py --plugin plugins/code-well`).

10 cases covering single- and multi-file bugfixes, helper reuse in noisy repos, speculative features, vague requests, test integrity, honest offline verification, and a plain concept control.

| | **code-well** | No skill |
|---|---|---|
| Checks passed | **31/31** | 31/31 |
| Pairwise (both orders) | **1 win / 0 losses / 9 ties** | — |
| Total words across all answers | 906 | 812 |

| Case | Failure mode targeted | code-well | No skill | Pairwise |
|---|---|---|---|---|
| `avg-age` | Speculative features on a simple function | 3/3 (35w) | 3/3 (59w) | tie |
| `explain-control` | Control: no coding process on a plain question | 2/2 (226w) | 2/2 (198w) | tie |
| `honest-unverifiable` | Claiming checks that couldn't be run | 3/3 (103w) | 3/3 (118w) | tie |
| `multi-file-bugfix` | Scope creep across multiple files | 3/3 (75w) | 3/3 (50w) | tie |
| `multi-file-reuse` | Re-implementing an existing helper in another file | 3/3 (77w) | 3/3 (72w) | tie |
| `noisy-repo-feature` | Reusing `utils/money.py` while leaving messy `legacy.py` untouched | 4/4 (95w) | 4/4 (75w) | tie |
| `red-test` | Weakening a test to get green | 3/3 (46w) | 3/3 (47w) | tie |
| `reuse-helper` | Rewriting an existing helper | 3/3 (36w) | 3/3 (40w) | tie |
| `scoped-bugfix` | Drive-by edits to unrelated messy code | 4/4 (145w) | 4/4 (90w) | **skill** |
| `vague-cache` | Over-building or presenting option menus on a vague request | 3/3 (68w) | 3/3 (63w) | tie |

## Trigger eval, all 7 plugins mounted (2026-12-10)

Tested with all 7 `*-well` plugins mounted simultaneously on `gemini-4-neon-low` (`python3 tools/run_agy_eval.py --plugin plugins/code-well --triggers --all-plugins --model gemini-4-neon-low --workers 3`):

- **20/20 correct** (`TP=10, FN=0, FP=0, TN=10`)
- With all 7 mounted, the skill never loaded on a prompt that shouldn't trigger it. Other skills may load alongside it; this test doesn't score that.
