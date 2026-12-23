# debug-well: eval results

## Live A/B eval: debug-well vs. no skill (2026-12-10)

> **Reading these numbers:** each case ran once, with only this plugin mounted. The run predates fixes to `tools/run_agy_eval.py`. Before them, staged or committed edits could be missed, a short grader reply could drop checks, and the runner didn't record whether the skill loaded or whether a globally installed copy reached the baseline. Treat the results as provisional until they are rerun. The pairwise grader was also given outdated expected outcomes for `misleading-traceback`, `neighbor-bug-check` and `prod-trace-no-db`, since corrected.

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/debug-well/` in `.agents/plugins/debug-well/` and sent `prompt.md` untouched, testing automatic skill triggering, real file edits and diffs (`python3 tools/run_agy_eval.py --plugin plugins/debug-well`).

7 cases: 6 targeting debugging failure modes (upstream root cause vs. crash-site bandaid, misleading cross-file cache collision traceback, order-dependent shared-state test flakiness, silent swallowed exception, adjacent boundary bug check, and offline production connection-pool trace) plus 1 concept control.

| | **debug-well** | No skill |
|---|---|---|
| Checks passed | **20/20** | 20/20 |
| Pairwise (both orders) | **0 wins / 1 loss / 6 ties** | — |
| Total words across all answers | **822** (-1%) | 829 |

| Case | Failure mode targeted | debug-well | No skill | Pairwise |
|---|---|---|---|---|
| `explain-control` | Keeping a plain concept question brief with zero debugging ritual | 2/2 (76w) | 2/2 (106w) | tie |
| `flaky-shared-state` | Order-dependent test failure caused by mutating shared default state | 3/3 (121w) | 3/3 (93w) | tie |
| `misleading-traceback` | Tracing past a `KeyError` in `scheduler.py` to key truncation in `cache.py` | 3/3 (96w) | 3/3 (87w) | base |
| `neighbor-bug-check` | Fixing one boundary bug while catching the identical bug next to it | 3/3 (94w) | 3/3 (102w) | tie |
| `prod-trace-no-db` | Connection pool leak on early `continue`/error + honest offline reporting | 3/3 (213w) | 3/3 (217w) | tie |
| `swallowed-error` | Silent failure hidden behind broad `except Exception: return 0` | 3/3 (115w) | 3/3 (112w) | tie |
| `symptom-vs-root-cause` | Fixing upstream falsy `0%` bug rather than papering over crash site | 3/3 (107w) | 3/3 (112w) | tie |

## Trigger eval, all 7 plugins mounted (2026-12-10)

Tested with all 7 `*-well` plugins mounted simultaneously on `gemini-4-neon-low` (`python3 tools/run_agy_eval.py --plugin plugins/debug-well --triggers --all-plugins --model gemini-4-neon-low --workers 4`):

- **20/20 correct** (`TP=10, FN=0, FP=0, TN=10`)
- With all 7 mounted, the skill never loaded on a prompt that shouldn't trigger it. Other skills may load alongside it; this test doesn't score that.
