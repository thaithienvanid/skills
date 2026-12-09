# write-well: eval results

## Live A/B eval: write-well vs. no skill (2026-12-10)

Model under test: `gemini-4-neon-medium` via `agy` (blind position-swapped grader: `gemini-4-neon-low`). The skill arm mounted `plugins/write-well/` in `.agents/plugins/write-well/` and sent `prompt.md` untouched, testing automatic skill triggering and plain-language prose quality (`python3 tools/run_agy_eval.py --plugin plugins/write-well --workers 3 --timeout 240`).

10 cases: a buried answer (`flight-cancelled`), novice reader (`novice-cholesterol`), expert reader (`expert-postgres`), faithful rewrite (`refund-rewrite`), setup steps (`ssh-setup`), UX error copy (`upload-error`), team email (`release-email`), non-native reader (`deposit-non-native`), and two controls (`simple-control`, `poem-control`).

| | **write-well** | No skill |
|---|---|---|
| Checks passed | **30/30** | 27/30 |
| Pairwise (both orders) | **5 wins / 4 losses / 1 tie** | — |
| Total words across all answers | **1,938** (-11%) | 2,172 |

| Case | write-well | No skill | Pairwise |
|---|---|---|---|
| `deposit-non-native` | **3/3** (239w) | 2/3 (179w) | base |
| `expert-postgres` | 3/3 (415w) | 3/3 (464w) | **skill** |
| `flight-cancelled` | **3/3** (413w) | 1/3 (489w) | **skill** |
| `novice-cholesterol` | 3/3 (334w) | 3/3 (362w) | **skill** |
| `poem-control` | 2/2 (28w) | 2/2 (27w) | base |
| `refund-rewrite` | 3/3 (27w) | 3/3 (28w) | base |
| `release-email` | 4/4 (24w) | 4/4 (58w) | **skill** |
| `simple-control` | 2/2 (26w) | 2/2 (19w) | tie |
| `ssh-setup` | 3/3 (411w) | 3/3 (440w) | base |
| `upload-error` | 4/4 (21w) | 4/4 (106w) | **skill** |

Key observations:
- **100% check pass rate (`30/30` vs `27/30`) in 11% fewer words:** Won `flight-cancelled` (`3/3` vs `1/3`), `expert-postgres`, `novice-cholesterol`, `release-email` (`24w` vs `58w`), and `upload-error` (`21w` vs `106w`, 5x tighter and ready to ship).
- **Clean controls:** `simple-control` stayed 26 words and `poem-control` stayed 28 words with no commentary.

## Cross-skill trigger eval (2026-12-10)

Tested with all 7 `*-well` plugins mounted simultaneously on `gemini-4-neon-low` (`python3 tools/run_agy_eval.py --plugin plugins/write-well --triggers --all-plugins --model gemini-4-neon-low --workers 3`):

- **20/20 correct** (`TP=10, FN=0, FP=0, TN=10`)
- Zero false positives and zero cross-skill collisions across all 7 plugins; code/debugging prompts routed to `code-well` + `debug-well` while creative fiction/poetry and trivial lookups stayed silent.
